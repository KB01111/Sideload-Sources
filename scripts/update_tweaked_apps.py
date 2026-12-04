#!/usr/bin/env python3
"""Refresh tracked tweaked-app catalog entries from official GitHub IPA releases.

The updater only tracks projects declared in .github/tweaked-apps.json. It checks
GitHub release metadata every run and downloads an IPA only when its release or
asset fingerprint changes (or when the catalog entry is missing). The IPA's
Info.plist is authoritative for bundle ID, CFBundleShortVersionString, and
MinimumOSVersion; tweak/release tags are never substituted for app versions.
"""
from __future__ import annotations

import fnmatch
import json
import os
import re
import struct
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import zipfile
import plistlib
import zlib
from pathlib import Path
from typing import Any

import catalog_docs

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / ".github" / "tweaked-apps.json"
STATE_PATH = ROOT / ".github" / "tweaked-apps-state.json"
SOURCE_PATH = ROOT / "source.json"
USER_AGENT = "Sideload-Sources-upstream-refresh/1.0"
API_ROOT = "https://api.github.com/repos/"
MAX_IPA_BYTES = 1536 * 1024 * 1024
HISTORY_PER_REPO = 10
MAX_NEWS_ITEMS = 30


def json_read(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def api_headers() -> dict[str, str]:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": USER_AGENT,
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def get_json(url: str) -> Any:
    request = urllib.request.Request(url, headers=api_headers())
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read(1000).decode("utf-8", "replace")
        raise RuntimeError(f"GitHub API {exc.code} for {url}: {body}") from exc


def release_matches(project: dict[str, Any], release: dict[str, Any]) -> bool:
    if release.get("draft"):
        return False
    if release.get("prerelease") and not project.get("allowPrerelease"):
        return False
    tag_pattern = project.get("tagPattern")
    if tag_pattern and not re.search(str(tag_pattern), str(release.get("tag_name", ""))):
        return False
    return True


def asset_matches(project: dict[str, Any], asset: dict[str, Any]) -> bool:
    name = str(asset.get("name", ""))
    if not name.lower().endswith(".ipa") or asset.get("state") != "uploaded":
        return False
    pattern = str(project.get("assetGlob") or "*.ipa")
    if not fnmatch.fnmatchcase(name, pattern):
        return False
    for exclude in project.get("assetExcludeGlobs") or []:
        if fnmatch.fnmatchcase(name, str(exclude)):
            return False
    asset_regex = project.get("assetRegex")
    if asset_regex and not re.search(str(asset_regex), name):
        return False
    return True


def natural_key(value: str) -> tuple[tuple[int, int, str], ...]:
    parts = re.split(r"(\d+)", str(value or ""))
    return tuple((0, int(part), "") if part.isdigit() else (1, 0, part.lower()) for part in parts)


def release_sort_key(project: dict[str, Any], release: dict[str, Any]) -> Any:
    if project.get("releaseSort") == "version":
        return natural_key(str(release.get("tag_name", "")))
    return str(release.get("published_at") or release.get("created_at") or "")


def latest_release_and_asset(project: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    url = API_ROOT + urllib.parse.quote(project["repo"], safe="/") + "/releases?per_page=100"
    releases = [release for release in get_json(url) if release_matches(project, release)]
    releases.sort(key=lambda release: release_sort_key(project, release), reverse=True)
    for release in releases:
        ipa_assets = [
            asset for asset in release.get("assets", [])
            if asset.get("name", "").lower().endswith(".ipa") and asset.get("state") == "uploaded"
        ]
        if project.get("requireSingleIPA") and ipa_assets:
            if len(ipa_assets) != 1:
                raise RuntimeError(f"Ambiguous stable IPA release for {project['repo']}: expected one IPA, found {len(ipa_assets)}")
            return release, ipa_assets[0]
        matching = [asset for asset in release.get("assets", []) if asset_matches(project, asset)]
        if matching:
            matching.sort(key=lambda asset: str(asset.get("name", "")))
            return release, matching[0]
    raise RuntimeError(f"No release IPA matching {project.get('assetGlob')!r} found for {project['repo']}")


class RangeUnsupported(Exception):
    """The remote server or package cannot be inspected with HTTP ranges."""


def http_range_read(url: str, start: int, end: int, timeout: int = 60) -> tuple[bytes, Any]:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Range": f"bytes={start}-{end}"},
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        if response.status != 206:
            raise RangeUnsupported("server ignored the HTTP Range request")
        return response.read(), response.headers


def remote_ipa_infos(download_url: str) -> tuple[list[dict[str, Any]], int]:
    """Read only the zip central directory and Info.plist entries."""
    _, headers = http_range_read(download_url, 0, 0, timeout=45)
    content_range = str(headers.get("Content-Range") or "")
    if "/" not in content_range:
        raise RangeUnsupported("missing Content-Range")
    total = int(content_range.rsplit("/", 1)[1])
    if total <= 0:
        raise RangeUnsupported("unknown package size")
    tail_size = min(total, 2 * 1024 * 1024)
    tail, _ = http_range_read(download_url, total - tail_size, total - 1)
    eocd = tail.rfind(b"PK\x05\x06")
    if eocd < 0:
        raise RangeUnsupported("zip end-of-central-directory not found")
    cd_size, cd_offset = struct.unpack_from("<II", tail, eocd + 12)
    if cd_size == 0xFFFFFFFF or cd_offset == 0xFFFFFFFF:
        locator = tail.rfind(b"PK\x06\x07", 0, eocd)
        if locator < 0:
            raise RangeUnsupported("zip64 locator not found")
        zip64_offset = struct.unpack_from("<Q", tail, locator + 8)[0]
        zip64_data, _ = http_range_read(download_url, zip64_offset, zip64_offset + 55)
        if zip64_data[:4] != b"PK\x06\x06":
            raise RangeUnsupported("zip64 end-of-central-directory not found")
        cd_size, cd_offset = struct.unpack_from("<QQ", zip64_data, 40)
    if cd_size <= 0 or cd_size > 16 * 1024 * 1024:
        raise RangeUnsupported("central directory is not a reasonable size")
    directory, _ = http_range_read(download_url, cd_offset, cd_offset + cd_size - 1)

    entries: dict[str, tuple[int, int, int, int]] = {}
    position = 0
    while position < len(directory) and directory[position:position + 4] == b"PK\x01\x02":
        method = struct.unpack_from("<H", directory, position + 10)[0]
        compressed_size, uncompressed_size = struct.unpack_from("<II", directory, position + 20)
        name_length, extra_length, comment_length = struct.unpack_from("<HHH", directory, position + 28)
        local_offset = struct.unpack_from("<I", directory, position + 42)[0]
        name = directory[position + 46:position + 46 + name_length].decode("utf-8", "replace")
        extra = directory[position + 46 + name_length:position + 46 + name_length + extra_length]
        if compressed_size == 0xFFFFFFFF or uncompressed_size == 0xFFFFFFFF or local_offset == 0xFFFFFFFF:
            extra_position = 0
            while extra_position + 4 <= len(extra):
                tag, length = struct.unpack_from("<HH", extra, extra_position)
                if tag == 1:
                    values = extra[extra_position + 4:extra_position + 4 + length]
                    value_position = 0
                    if uncompressed_size == 0xFFFFFFFF:
                        uncompressed_size = struct.unpack_from("<Q", values, value_position)[0]
                        value_position += 8
                    if compressed_size == 0xFFFFFFFF:
                        compressed_size = struct.unpack_from("<Q", values, value_position)[0]
                        value_position += 8
                    if local_offset == 0xFFFFFFFF:
                        local_offset = struct.unpack_from("<Q", values, value_position)[0]
                        value_position += 8
                extra_position += 4 + length
        entries[name] = (method, compressed_size, uncompressed_size, local_offset)
        position += 46 + name_length + extra_length + comment_length

    plist_names = [
        name for name in entries
        if name.startswith("Payload/") and name.count("/") == 2 and name.endswith(".app/Info.plist")
    ]
    if not plist_names:
        raise RangeUnsupported("no root app Info.plist entries found")
    infos: list[dict[str, Any]] = []
    for name in plist_names:
        method, compressed_size, uncompressed_size, local_offset = entries[name]
        if uncompressed_size > 2 * 1024 * 1024:
            raise RuntimeError(f"IPA Info.plist exceeds 2 MiB: {name}")
        local_header, _ = http_range_read(download_url, local_offset, local_offset + 29)
        name_length, extra_length = struct.unpack_from("<HH", local_header, 26)
        data_start = local_offset + 30 + name_length + extra_length
        compressed, _ = http_range_read(download_url, data_start, data_start + compressed_size - 1)
        if method == 8:
            raw = zlib.decompress(compressed, -15)
        elif method == 0:
            raw = compressed
        else:
            raise RangeUnsupported(f"unsupported zip compression method {method}")
        infos.append(plistlib.loads(raw))
    return infos, total


def full_ipa_infos(download_url: str) -> tuple[list[dict[str, Any]], int]:
    request = urllib.request.Request(download_url, headers={"User-Agent": USER_AGENT})
    total = 0
    with tempfile.SpooledTemporaryFile(max_size=16 * 1024 * 1024, mode="w+b") as package:
        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                while True:
                    chunk = response.read(1024 * 1024)
                    if not chunk:
                        break
                    total += len(chunk)
                    if total > MAX_IPA_BYTES:
                        raise RuntimeError(f"IPA exceeds safety limit of {MAX_IPA_BYTES} bytes")
                    package.write(chunk)
        except urllib.error.HTTPError as exc:
            raise RuntimeError(f"IPA download returned HTTP {exc.code}: {download_url}") from exc
        package.seek(0)
        try:
            with zipfile.ZipFile(package) as archive:
                plist_paths = [
                    name for name in archive.namelist()
                    if name.startswith("Payload/") and name.count("/") == 2
                    and name.endswith(".app/Info.plist")
                ]
                app_infos = []
                for plist_path in plist_paths:
                    if archive.getinfo(plist_path).file_size > 2 * 1024 * 1024:
                        raise RuntimeError(f"IPA Info.plist exceeds 2 MiB: {plist_path}")
                    app_infos.append(plistlib.loads(archive.read(plist_path)))
        except (zipfile.BadZipFile, plistlib.InvalidFileException) as exc:
            raise RuntimeError(f"Could not read IPA Info.plist for {download_url}: {exc}") from exc
    return app_infos, total


def ipa_info(download_url: str, expected_size: int, expected_bundle: str | None) -> tuple[dict[str, Any], int]:
    try:
        app_infos, total = remote_ipa_infos(download_url)
    except RangeUnsupported:
        app_infos, total = full_ipa_infos(download_url)
    if expected_size and total != expected_size:
        raise RuntimeError(f"IPA size mismatch for {download_url}: expected {expected_size}, downloaded {total}")
    matches = app_infos if expected_bundle is None else [item for item in app_infos if item.get("CFBundleIdentifier") == expected_bundle]
    if len(matches) != 1:
        found = [item.get("CFBundleIdentifier") for item in matches]
        raise RuntimeError(
            f"Expected exactly one app with bundle ID {expected_bundle!r} in {download_url}; "
            f"found {len(matches)} matches {found} among {len(app_infos)} root apps"
        )
    info = matches[0]
    version = str(info.get("CFBundleShortVersionString", "")).strip()
    min_os = str(info.get("MinimumOSVersion", "")).strip()
    if not version or not min_os:
        raise RuntimeError(f"IPA is missing CFBundleShortVersionString or MinimumOSVersion: {download_url}")
    return info, total


def release_url(repo: str, tag: str) -> str:
    return "https://github.com/" + repo + "/releases/tag/" + urllib.parse.quote(tag, safe="/")


def normalized_tag_version(tag: str) -> str:
    value = str(tag or "").strip()
    if len(value) > 1 and value[0] in {"v", "V"} and value[1].isdigit():
        value = value[1:]
    return value


def release_date(release: dict[str, Any], asset: dict[str, Any]) -> str:
    published = release.get("published_at") or release.get("created_at") or ""
    asset_updated = asset.get("updated_at") or ""
    return max(published, asset_updated) if asset_updated else published


def version_record(project: dict[str, Any], release: dict[str, Any], asset: dict[str, Any], info: dict[str, Any]) -> dict[str, Any]:
    embedded_version = str(info["CFBundleShortVersionString"])
    min_os = str(info["MinimumOSVersion"])
    tag = str(release.get("tag_name", ""))
    tag_version = normalized_tag_version(tag)
    build_version = str(info.get("CFBundleVersion", ""))
    template = project.get("versionTemplate")
    if template:
        version = str(template).format(
            version=embedded_version,
            tag=tag,
            tag_version=tag_version,
            build=build_version,
        )
    elif project.get("versionFromTag"):
        version = tag_version
    else:
        version = embedded_version
    version = version.strip()
    if not version:
        raise RuntimeError(f"Empty catalog version for {project['repo']} {tag}")
    note = project["description"].format(
        tag=tag,
        version=version,
        embeddedVersion=embedded_version,
        build=build_version,
    )
    return {
        "version": version,
        "date": release_date(release, asset),
        "size": int(asset["size"]),
        "downloadURL": asset["browser_download_url"],
        "localizedDescription": note + f" Requires iOS {min_os} or later.",
        "minOSVersion": min_os,
    }


def date_key(version: dict[str, Any]) -> str:
    return str(version.get("date", ""))


def repo_download_prefix(repo: str) -> str:
    return f"https://github.com/{repo.lower()}/releases/download/"


def project_state_key(project: dict[str, Any]) -> str:
    return str(project.get("id") or project["repo"])


def project_version_present(app: dict[str, Any] | None, project: dict[str, Any], state: dict[str, Any]) -> bool:
    if not app:
        return False
    prefix = repo_download_prefix(project["repo"])
    versions = app.get("versions", [])
    desired = str((state.get("projects", {}).get(project_state_key(project), {}) or {}).get("downloadURL") or "")
    if desired:
        return any(str(v.get("downloadURL", "")).lower() == desired.lower() for v in versions)
    return any(str(v.get("downloadURL", "")).lower().startswith(prefix) for v in versions)


def make_news(project: dict[str, Any], group: dict[str, Any], release: dict[str, Any], asset: dict[str, Any], record: dict[str, Any], old_version: str | None) -> dict[str, Any]:
    new_version = record["version"]
    same_version_note = " The IPA's embedded app version is unchanged, so SideStore may not display its normal Update button even though the upstream package changed; refresh the source and reinstall manually if you need this tweak-only rebuild." if old_version == new_version else " SideStore can offer the newer version after the source refresh; you still need to tap its Update button in SideStore."
    identifier = "auto-" + re.sub(r"[^A-Za-z0-9._-]+", "-", project["repo"] + "-" + str(asset["id"]))
    return {
        "title": f"Upstream update: {project['displayName']} {new_version}",
        "identifier": identifier,
        "caption": (
            f"Detected official release {release.get('tag_name', '')} from {project['repo']}. "
            f"The IPA reports app version {new_version} and requires iOS {record['minOSVersion']}. "
            "Catalog metadata was refreshed by the scheduled GitHub Action." + same_version_note
        ),
        "date": release_date(release, asset),
        "tintColor": group["tintColor"],
        "imageURL": group["iconURL"],
        "notify": True,
        "url": release_url(project["repo"], release.get("tag_name", "")),
    }


def source_app(source: dict[str, Any], group: dict[str, Any]) -> dict[str, Any] | None:
    matches = [a for a in source.get("apps", []) if a.get("bundleIdentifier") == group["bundleIdentifier"]]
    if len(matches) > 1:
        raise RuntimeError(f"Duplicate bundleIdentifier in source: {group['bundleIdentifier']}")
    if matches and matches[0].get("name") != group["name"]:
        raise RuntimeError(
            f"Bundle ID {group['bundleIdentifier']} already belongs to {matches[0].get('name')!r}, "
            f"not configured listing {group['name']!r}; refusing to overwrite it"
        )
    return matches[0] if matches else None


def choose_latest_version(group: dict[str, Any], current_versions: list[dict[str, Any]], state: dict[str, Any]) -> dict[str, Any]:
    primary_key = str(group.get("primaryStateKey") or "")
    state_record = state.get("projects", {}).get(primary_key, {}) or {}
    desired_url = str(state_record.get("downloadURL") or "")
    desired_version = str(state_record.get("version") or "")
    if desired_url:
        exact = [
            version for version in current_versions
            if str(version.get("downloadURL", "")).lower() == desired_url.lower()
            and str(version.get("version")) == desired_version
        ]
        if exact:
            return exact[0]
        matches = [
            version for version in current_versions
            if str(version.get("downloadURL", "")).lower() == desired_url.lower()
        ]
        if matches:
            return matches[0]
    primary_repo = str(group.get("primaryRepo") or "")
    if primary_repo:
        prefix = repo_download_prefix(primary_repo)
        candidates = [
            version for version in current_versions
            if str(version.get("downloadURL", "")).lower().startswith(prefix)
        ]
        if candidates:
            if group.get("primarySort") == "version":
                return max(candidates, key=lambda version: natural_key(str(version["version"])))
            return max(candidates, key=date_key)
    return current_versions[0]


def refresh_group(source: dict[str, Any], group: dict[str, Any], project_records: list[tuple[dict[str, Any], dict[str, Any]]], state: dict[str, Any]) -> None:
    app = source_app(source, group)
    current_versions = list(app.get("versions", [])) if app else []
    for project, new_record in project_records:
        prefix = repo_download_prefix(project["repo"])
        # Replace the same repo/version record (for example an updated asset
        # under a stable loader-latest tag), otherwise preserve its history.
        current_versions = [
            old for old in current_versions
            if not (str(old.get("downloadURL", "")).lower().startswith(prefix) and old.get("version") == new_record["version"])
        ]
        current_versions.append(new_record)
    # AltStore/SideStore require unique app version strings. If two projects
    # publish identical CFBundleShortVersionString values under this shared
    # bundle ID, retain the more recent package instead of an invalid duplicate.
    current_versions.sort(key=date_key, reverse=True)
    unique: dict[str, dict[str, Any]] = {}
    for version in current_versions:
        unique.setdefault(str(version["version"]), version)
    current_versions = list(unique.values())
    # Bound the catalog history per source repository. Most apps keep the last
    # ten releases; projects with rotating or removed asset names can set
    # historyLimit=1 so old, dead download URLs are dropped automatically.
    limits: dict[str, tuple[str, int]] = {}
    for project, _ in project_records:
        repo = str(project["repo"])
        limits[repo] = (repo_download_prefix(repo), int(project.get("historyLimit", HISTORY_PER_REPO)))
    for repo, (prefix, limit) in limits.items():
        repo_versions = [v for v in current_versions if str(v.get("downloadURL", "")).lower().startswith(prefix)]
        keep = {id(v) for v in sorted(repo_versions, key=date_key, reverse=True)[: max(1, limit)]}
        current_versions = [
            v for v in current_versions
            if not str(v.get("downloadURL", "")).lower().startswith(prefix) or id(v) in keep
        ]
    current_versions.sort(key=date_key, reverse=True)
    total_limit = max(HISTORY_PER_REPO, sum(limit for _, limit in limits.values()))
    current_versions = current_versions[:total_limit]
    if not current_versions:
        return
    latest = choose_latest_version(group, current_versions, state)
    current_versions = [latest] + [version for version in current_versions if version is not latest]
    if app is None:
        app = {
            "name": group["name"],
            "bundleIdentifier": group["bundleIdentifier"],
            "developerName": group["developerName"],
            "subtitle": group["subtitle"],
            "localizedDescription": group["localizedDescription"],
            "iconURL": group["iconURL"],
            "tintColor": group["tintColor"],
            "category": group["category"],
            "appPermissions": {"entitlements": [], "privacy": []},
            "screenshots": [],
        }
        source.setdefault("apps", []).append(app)
    app.update({
        "name": group["name"],
        "bundleIdentifier": group["bundleIdentifier"],
        "developerName": group["developerName"],
        "subtitle": group["subtitle"],
        "localizedDescription": group["localizedDescription"],
        "iconURL": group["iconURL"],
        "tintColor": group["tintColor"],
        "category": group["category"],
        "version": latest["version"],
        "versionDate": latest["date"],
        "versionDescription": latest["localizedDescription"],
        "downloadURL": latest["downloadURL"],
        "size": latest["size"],
        "minOSVersion": latest["minOSVersion"],
        "versions": current_versions,
    })
    app.setdefault("appPermissions", {"entitlements": [], "privacy": []})
    app.setdefault("screenshots", [])


def main() -> int:
    config = json_read(CONFIG_PATH, {})
    source = json_read(SOURCE_PATH, {})
    state = json_read(STATE_PATH, {"projects": {}})
    state.setdefault("projects", {})
    groups = config.get("groups", {})
    projects = config.get("projects", [])
    if not projects or not groups:
        raise RuntimeError("Tracker configuration is missing groups or projects")
    initial_groups = {
        key for key, group in groups.items() if source_app(source, group) is not None
    }
    records_by_group: dict[str, list[tuple[dict[str, Any], dict[str, Any]]]] = {}
    news_items: list[dict[str, Any]] = []
    changed_repos: list[str] = []
    failures: list[str] = []

    for project in projects:
        repo = str(project.get("repo", ""))
        try:
            release, asset = latest_release_and_asset(project)
            state_key = project_state_key(project)
            old_state = state["projects"].get(state_key, {})
            identity = {
                "releaseId": release["id"],
                "tag": release["tag_name"],
                "assetId": asset["id"],
                "assetUpdatedAt": asset.get("updated_at", ""),
            }
            old_identity = {key: old_state.get(key) for key in identity}
            existing_app = source_app(source, groups[project["group"]])
            need_inspection = identity != old_identity or not project_version_present(existing_app, project, state)

            if need_inspection:
                info, downloaded_size = ipa_info(
                    asset["browser_download_url"], int(asset["size"]), project["expectedBundleIdentifier"]
                )
                record = version_record(project, release, asset, info)
                record["size"] = downloaded_size
                prior_version = old_state.get("version")
                if state_key in state["projects"] and project["group"] in initial_groups:
                    news_items.append(make_news(project, groups[project["group"]], release, asset, record, prior_version))
                state["projects"][state_key] = {
                    **identity,
                    "version": record["version"],
                    "minOSVersion": record["minOSVersion"],
                    "size": record["size"],
                    "downloadURL": record["downloadURL"],
                }
                records_by_group.setdefault(project["group"], []).append((project, record))
                changed_repos.append(repo)
                print(f"Refreshed {repo}: {release['tag_name']} -> IPA {record['version']} (iOS {record['minOSVersion']})")
            else:
                print(f"No change for {repo}: {identity['tag']} asset {identity['assetId']}")
        except Exception as exc:
            failures.append(f"{repo}: {exc}")
            print(f"WARNING: skipping {repo}: {exc}", file=sys.stderr)

    for group_key, group in groups.items():
        refresh_group(source, group, records_by_group.get(group_key, []), state)

    if news_items:
        existing_ids = {item.get("identifier") for item in source.get("news", [])}
        source["news"] = [item for item in news_items if item["identifier"] not in existing_ids] + source.get("news", [])
        source["news"] = source["news"][:MAX_NEWS_ITEMS]

    count = len(source.get("apps", []))
    description = source.get("description", "")
    description = re.sub(r"\b\d+ direct upstream GitHub Release IPAs\b", f"{count} direct upstream GitHub Release IPAs", description)
    description = description.replace("Curated SideStore/AltStore source", "SideStore/AltStore source")
    source["description"] = description
    subtitle = str(source.get("subtitle", ""))
    source["subtitle"] = re.sub(r"\b\d+ direct GitHub Release IPAs\b", f"{count} direct GitHub Release IPAs", subtitle)

    catalog_docs.sync_all(source)
    SOURCE_PATH.write_text(json.dumps(source, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    STATE_PATH.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    bundle_ids = [app.get("bundleIdentifier") for app in source.get("apps", [])]
    if len(bundle_ids) != len(set(bundle_ids)):
        raise RuntimeError("Refusing to publish source with duplicate bundleIdentifier values")
    for app in source.get("apps", []):
        versions = [str(item.get("version")) for item in app.get("versions", [])]
        if len(versions) != len(set(versions)):
            raise RuntimeError(f"Duplicate version strings for {app.get('name')}: {versions}")
        if app.get("versions") and app.get("version") != app["versions"][0]["version"]:
            raise RuntimeError(f"Root version must match first version for {app.get('name')}")
    print(f"Catalog apps: {count}; refreshed projects: {len(changed_repos)}")
    if changed_repos:
        print("Changed upstreams: " + ", ".join(changed_repos))
    if failures:
        print(f"Warnings for {len(failures)} project(s):")
        for failure in failures:
            print(" - " + failure)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)
