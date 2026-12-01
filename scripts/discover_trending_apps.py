#!/usr/bin/env python3
"""Discover a small number of recently active, popular iOS IPA projects on GitHub.

This is a heuristic catalog intake, not an app-security review or endorsement.
Only first-party GitHub Release IPA assets with one valid root app are accepted.
"""
from __future__ import annotations

import argparse
import base64
import html
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import update_tweaked_apps as updater

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / ".github" / "tweaked-apps.json"
STATE_PATH = ROOT / ".github" / "tweaked-apps-state.json"
SOURCE_PATH = ROOT / "source.json"
README_PATH = ROOT / "README.md"
INDEX_PATH = ROOT / "index.html"

MIN_STARS = 100
MAX_PUSH_AGE_DAYS = 60
MAX_RELEASE_AGE_DAYS = 45
MIN_REPOSITORY_AGE_DAYS = 30
MAX_REPOSITORIES_TO_CHECK = 20
MAX_IPA_INSPECTIONS = 3
MAX_ADDITIONS_PER_RUN = 2
MAX_IPA_BYTES = 250 * 1024 * 1024
SEARCH_TERMS = ("ios sideload ipa", "altstore ipa", "sidestore ipa")
BUNDLE_RE = re.compile(r"^(?=.{3,255}$)[A-Za-z0-9][A-Za-z0-9-]*(?:\.[A-Za-z0-9][A-Za-z0-9-]*)+$")

# These searches only discover candidates. Every candidate still passes the
# independent metadata, stable-release and IPA checks below.


def read_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: Any) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def parsed_date(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)
    except (TypeError, ValueError):
        return None


def clean_text(value: Any, limit: int = 240) -> str:
    text = re.sub(r"\s+", " ", str(value or "")).strip()
    if len(text) <= limit:
        return text.rstrip(" ,;:-")
    truncated = text[:limit]
    truncated = truncated.rsplit(" ", 1)[0] if " " in truncated else truncated
    return truncated.rstrip(" ,;:-")


def search_repositories(now: datetime) -> list[dict[str, Any]]:
    cutoff = (now - timedelta(days=MAX_PUSH_AGE_DAYS)).date().isoformat()
    found: dict[str, dict[str, Any]] = {}
    for term in SEARCH_TERMS:
        query = f"{term} in:readme stars:>={MIN_STARS} pushed:>={cutoff}"
        url = "https://api.github.com/search/repositories?" + urllib.parse.urlencode({
            "q": query, "sort": "stars", "order": "desc", "per_page": 100,
        })
        result = updater.get_json(url)
        for repo in result.get("items", []):
            full_name = str(repo.get("full_name", "")).lower()
            pushed = parsed_date(repo.get("pushed_at"))
            created = parsed_date(repo.get("created_at"))
            if not full_name or not pushed or not created:
                continue
            if repo.get("fork") or repo.get("archived") or int(repo.get("stargazers_count", 0)) < MIN_STARS:
                continue
            if pushed < now - timedelta(days=MAX_PUSH_AGE_DAYS):
                continue
            if created > now - timedelta(days=MIN_REPOSITORY_AGE_DAYS):
                continue
            previous = found.get(full_name)
            if previous is None or int(repo.get("stargazers_count", 0)) > int(previous.get("stargazers_count", 0)):
                found[full_name] = repo
    ranked = sorted(
        found.values(),
        key=lambda repo: (-int(repo.get("stargazers_count", 0)), -(parsed_date(repo.get("pushed_at")) or now).timestamp()),
    )
    return ranked[:MAX_REPOSITORIES_TO_CHECK]


def repo_metadata(full_name: str) -> dict[str, Any]:
    url = "https://api.github.com/repos/" + urllib.parse.quote(full_name, safe="/")
    return updater.get_json(url)


def readme_text(full_name: str) -> str:
    url = "https://api.github.com/repos/" + urllib.parse.quote(full_name, safe="/") + "/readme"
    payload = updater.get_json(url)
    if payload.get("encoding") != "base64" or not payload.get("content"):
        return ""
    try:
        return base64.b64decode(payload["content"], validate=False).decode("utf-8", "replace")[:250_000]
    except (ValueError, TypeError):
        return ""


def repo_passes_text_checks(repo: dict[str, Any], readme: str) -> tuple[bool, str]:
    description = clean_text(repo.get("description", ""), 500)
    text = (description + "\n" + readme[:250_000]).lower()
    if not any(word in text for word in ("ios", "iphone", "ipad")):
        return False, "README/repository does not identify an iOS app"
    if not any(word in text for word in ("sideload", "sidestore", "altstore")):
        return False, "README/repository does not describe sideloading"
    adult_terms = re.compile(r"\b(hentai|porn(?:ography)?|nsfw|erotic|adult\s+content)\b", re.IGNORECASE)
    if adult_terms.search(text):
        return False, "README/repository describes adult-oriented content"
    risk_terms = re.compile(
        r"\b(cracked|crack(ed|ing)?|pirac(y|ies)|pirated|premium\s+for\s+free|"
        r"bypass(?:es|ing)?(?:\s+\w+){0,3}\s+(?:subscription|paywall|payment)|"
        r"unlock(?:s|ing)?(?:\s+\w+){0,2}\s+premium|paid\s+features\s+for\s+free)\b",
        re.IGNORECASE,
    )
    if risk_terms.search(text):
        return False, "README contains language suggesting paid-feature circumvention or piracy"
    return True, ""


def newest_recent_stable_ipa(full_name: str, now: datetime) -> tuple[dict[str, Any], dict[str, Any]] | None:
    url = "https://api.github.com/repos/" + urllib.parse.quote(full_name, safe="/") + "/releases?per_page=100"
    releases = updater.get_json(url)
    candidates: list[tuple[datetime, dict[str, Any], list[dict[str, Any]]]] = []
    for release in releases:
        if release.get("draft") or release.get("prerelease"):
            continue
        published = parsed_date(release.get("published_at") or release.get("created_at"))
        if not published:
            continue
        assets = [
            asset for asset in release.get("assets", [])
            if str(asset.get("name", "")).lower().endswith(".ipa") and asset.get("state") == "uploaded"
        ]
        if assets:
            candidates.append((published, release, assets))
    if not candidates:
        return None
    published, release, assets = max(candidates, key=lambda row: row[0])
    if published < now - timedelta(days=MAX_RELEASE_AGE_DAYS) or published > now + timedelta(days=1):
        return None
    if len(assets) != 1:
        print(f"Skip {full_name}: newest stable IPA release has {len(assets)} IPA assets (ambiguous)")
        return None
    asset = assets[0]
    size = int(asset.get("size", 0))
    if size <= 0 or size > MAX_IPA_BYTES:
        print(f"Skip {full_name}: IPA asset size is outside 1..{MAX_IPA_BYTES} bytes")
        return None
    return release, asset


def category_for(repo: dict[str, Any]) -> str:
    text = (clean_text(repo.get("description", "")) + " " + " ".join(repo.get("topics", []))).lower()
    if any(word in text for word in ("music", "video", "stream", "media", "podcast")):
        return "entertainment"
    if any(word in text for word in ("social", "chat", "messaging")):
        return "social"
    if any(word in text for word in ("game", "emulator")):
        return "games"
    return "utilities"


def group_key_for(full_name: str, groups: dict[str, Any]) -> str:
    base = "auto-" + re.sub(r"[^a-z0-9]+", "-", full_name.lower()).strip("-")
    key = base
    suffix = 2
    while key in groups:
        key = f"{base}-{suffix}"
        suffix += 1
    return key


def source_bundle_ids(source: dict[str, Any]) -> set[str]:
    return {str(app.get("bundleIdentifier", "")) for app in source.get("apps", [])}


def existing_repositories(config: dict[str, Any]) -> set[str]:
    return {str(project.get("repo", "")).lower() for project in config.get("projects", [])}


def read_candidate_ipa(asset: dict[str, Any]) -> tuple[dict[str, Any], int]:
    # This workflow-specific cap is lower than the regular updater's historic
    # cap because discovery must never download arbitrarily large packages.
    original_cap = updater.MAX_IPA_BYTES
    try:
        updater.MAX_IPA_BYTES = MAX_IPA_BYTES
        return updater.ipa_info(asset["browser_download_url"], int(asset["size"]), None)
    finally:
        updater.MAX_IPA_BYTES = original_cap


def build_group_and_project(repo: dict[str, Any], release: dict[str, Any], asset: dict[str, Any], info: dict[str, Any], group_key: str) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    full_name = str(repo["full_name"])
    owner = repo.get("owner", {}).get("login") or full_name.split("/", 1)[0]
    app_name = clean_text(info.get("CFBundleDisplayName") or info.get("CFBundleName") or repo.get("name") or full_name, 64)
    if not app_name:
        app_name = full_name.split("/", 1)[-1]
    bundle = str(info.get("CFBundleIdentifier", "")).strip()
    if not BUNDLE_RE.fullmatch(bundle):
        raise ValueError(f"invalid embedded bundle identifier: {bundle!r}")
    version = clean_text(info.get("CFBundleShortVersionString"), 64)
    min_os = clean_text(info.get("MinimumOSVersion"), 32)
    if not version or not min_os:
        raise ValueError("IPA is missing its embedded app version or minimum iOS version")
    stars = int(repo.get("stargazers_count", 0))
    original_desc = clean_text(repo.get("description", ""), 1000)
    desc = clean_text(original_desc, 220)
    sentence_end = re.search(r"[.!?。](?:\s|$)", desc)
    if sentence_end and sentence_end.start() >= 50:
        desc = desc[:sentence_end.end()].strip()
    display_desc = "" if re.search(r"[\u3400-\u9fff]", desc) else desc
    subtitle = clean_text(display_desc.split(". ", 1)[0], 80) if display_desc else "Community-maintained iOS app"
    safety = (
        "Automatically discovered using GitHub popularity and recent-activity signals. "
        "The package is not security-audited or endorsed; review the upstream project before installing."
    )
    group = {
        "name": app_name,
        "bundleIdentifier": bundle,
        "developerName": clean_text(owner, 100),
        "subtitle": subtitle,
        "localizedDescription": (
            (display_desc + " " if display_desc else "A community iOS app distributed as a stable upstream IPA. ")
            + f"GitHub discovery signal: {stars} repository stars at addition; this is not a user rating. "
            + safety
        ),
        "iconURL": f"https://github.com/{urllib.parse.quote(owner, safe='')}.png",
        "tintColor": "4455AA",
        "category": category_for(repo),
        "autoDiscovered": True,
        "discoveryStars": stars,
        "upstreamRepo": full_name,
    }
    project = {
        "repo": full_name,
        "group": group_key,
        "displayName": app_name,
        "assetGlob": "*.ipa",
        "requireSingleIPA": True,
        "autoDiscovered": True,
        "expectedBundleIdentifier": bundle,
        "releasePolicy": "latest-stable-single-ipa-within-45-days",
        "description": f"Automatically tracked IPA from {full_name}, upstream release {{tag}} (embedded app version {{version}}).",
        "minimumIOSNote": "Read from the bundled app Info.plist.",
    }
    record = updater.version_record(project, release, asset, info)
    record["size"] = int(asset["size"])
    record["localizedDescription"] += " Automatically discovered; review upstream before installing."
    return group, project, record


def sync_count_and_docs(source: dict[str, Any], config: dict[str, Any]) -> None:
    count = len(source.get("apps", []))
    if README_PATH.exists():
        text = README_PATH.read_text(encoding="utf-8")
        text = re.sub(r"contains \*\*\d+ entries\*\*", f"contains **{count} entries**", text, count=1)
        projects = [p for p in config.get("projects", []) if p.get("autoDiscovered")]
        groups = config.get("groups", {})
        apps_by_bundle = {app.get("bundleIdentifier"): app for app in source.get("apps", [])}
        rows = []
        for project in projects:
            group = groups.get(project.get("group"), {})
            app = apps_by_bundle.get(group.get("bundleIdentifier"))
            if not app:
                continue
            repo = project["repo"]
            name = clean_text(group.get("name", app.get("name", "")), 64).replace("|", "\\|")
            bundle = html.escape(str(group.get("bundleIdentifier", "")), quote=False)
            rows.append(
                f"| {name} | `{bundle}` | Auto-updated | [Upstream project](https://github.com/{repo}); "
                f"{int(group.get('discoveryStars', 0)):,} GitHub stars at discovery (not a rating); see the live source feed for the current version. Not security-audited. "
                f"<!-- auto-discovered:{repo.lower()} -->"
            )
        lines = text.splitlines()
        lines = [line for line in lines if "<!-- auto-discovered:" not in line]
        if rows:
            header = next((i for i, line in enumerate(lines) if line.startswith("| App | Bundle ID | Version | Description |")), None)
            if header is not None:
                insert_at = header + 2
                while insert_at < len(lines) and lines[insert_at].startswith("|"):
                    insert_at += 1
                lines[insert_at:insert_at] = rows
        README_PATH.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    if INDEX_PATH.exists():
        text = INDEX_PATH.read_text(encoding="utf-8")
        text = re.sub(r"\b\d+ SideStore/AltStore entries", f"{count} SideStore/AltStore entries", text, count=1)
        groups = config.get("groups", {})
        projects = [p for p in config.get("projects", []) if p.get("autoDiscovered")]
        apps_by_bundle = {app.get("bundleIdentifier"): app for app in source.get("apps", [])}
        names = []
        for project in projects:
            group = groups.get(project.get("group"), {})
            app = apps_by_bundle.get(group.get("bundleIdentifier"))
            if app:
                name = html.escape(clean_text(group.get("name", app.get("name", "")), 64))
                names.append(f"{name} ({int(group.get('discoveryStars', 0)):,} stars at discovery)")
        auto_line = (
            "<li><strong>Automatically discovered and tracked:</strong> "
            + (", ".join(names) if names else "none yet")
            + " (current versions are in source.json; discovery signals are not a security endorsement).</li>"
        )
        auto_re = re.compile(r"<li><strong>Automatically discovered and tracked:</strong>.*?</li>")
        if auto_re.search(text):
            text = auto_re.sub(auto_line, text, count=1)
        else:
            text = text.replace("<li><strong>System customization:</strong>", auto_line + "\n<li><strong>System customization:</strong>", 1)
        INDEX_PATH.write_text(text, encoding="utf-8")


def add_candidate(repo_search: dict[str, Any], repo: dict[str, Any], release: dict[str, Any], asset: dict[str, Any], info: dict[str, Any], config: dict[str, Any], source: dict[str, Any], state: dict[str, Any], now: datetime) -> str:
    full_name = str(repo.get("full_name") or repo_search.get("full_name"))
    bundle = str(info.get("CFBundleIdentifier", "")).strip()
    if bundle in source_bundle_ids(source):
        raise ValueError(f"duplicate bundle identifier already in feed: {bundle}")
    group_key = group_key_for(full_name, config.setdefault("groups", {}))
    group, project, record = build_group_and_project(repo, release, asset, info, group_key)
    config["groups"][group_key] = group
    config.setdefault("projects", []).append(project)
    updater.refresh_group(source, group, [(project, record)])
    state.setdefault("projects", {})[full_name] = {
        "releaseId": release["id"],
        "tag": release["tag_name"],
        "assetId": asset["id"],
        "assetUpdatedAt": asset.get("updated_at", ""),
        "version": record["version"],
        "minOSVersion": record["minOSVersion"],
        "size": record["size"],
        "downloadURL": record["downloadURL"],
        "discoveredAt": now.isoformat().replace("+00:00", "Z"),
    }
    source.setdefault("news", []).insert(0, {
        "title": f"New automatically discovered app: {group['name']}",
        "identifier": "discovery-" + re.sub(r"[^A-Za-z0-9._-]+", "-", full_name.lower()),
        "caption": (
            f"Added from {full_name} after it met the repository and release filters "
            f"({repo.get('stargazers_count', 0)} GitHub stars). The embedded app version is {record['version']} "
            f"and requires iOS {record['minOSVersion']}. This is an automated discovery, not a security audit."
        ),
        "date": record["date"],
        "tintColor": group["tintColor"],
        "imageURL": group["iconURL"],
        "notify": False,
        "url": updater.release_url(full_name, release.get("tag_name", "")),
    })
    source["news"] = source["news"][:30]
    return f"{group['name']} ({bundle}), IPA {record['version']}, iOS {record['minOSVersion']}+, {full_name}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="Search and validate candidates without editing the catalog")
    args = parser.parse_args()

    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(days=MAX_RELEASE_AGE_DAYS)
    config = read_json(CONFIG_PATH, {"groups": {}, "projects": []})
    source = read_json(SOURCE_PATH, {})
    state = read_json(STATE_PATH, {"projects": {}})
    state.setdefault("projects", {})
    tracked_repos = existing_repositories(config)
    existing_bundles = source_bundle_ids(source)
    candidates = search_repositories(now)
    print(f"GitHub search returned {len(candidates)} distinct candidate repositories after popularity/recency filters.")

    additions: list[str] = []
    ipa_inspections = 0
    for search_repo in candidates:
        if len(additions) >= MAX_ADDITIONS_PER_RUN or ipa_inspections >= MAX_IPA_INSPECTIONS:
            break
        full_name = str(search_repo.get("full_name", ""))
        if full_name.lower() in tracked_repos:
            continue
        try:
            repo = repo_metadata(full_name)
            if repo.get("archived") or repo.get("fork"):
                print(f"Skip {full_name}: archived or forked repository")
                continue
            if int(repo.get("stargazers_count", 0)) < MIN_STARS:
                continue
            license_info = repo.get("license") or {}
            if not license_info.get("spdx_id") or license_info.get("spdx_id") in {"NOASSERTION", "Other"}:
                print(f"Skip {full_name}: no recognized SPDX license")
                continue
            readme = readme_text(full_name)
            passed, reason = repo_passes_text_checks(repo, readme)
            if not passed:
                print(f"Skip {full_name}: {reason}")
                continue
            release_pair = newest_recent_stable_ipa(full_name, now)
            if not release_pair:
                print(f"Skip {full_name}: no single recent stable GitHub IPA release")
                continue
            release, asset = release_pair
            ipa_inspections += 1
            info, actual_size = read_candidate_ipa(asset)
            if actual_size != int(asset["size"]):
                print(f"Skip {full_name}: downloaded IPA size mismatch")
                continue
            bundle = str(info.get("CFBundleIdentifier", "")).strip()
            if not BUNDLE_RE.fullmatch(bundle):
                print(f"Skip {full_name}: invalid embedded bundle identifier {bundle!r}")
                continue
            if bundle in existing_bundles:
                print(f"Skip {full_name}: duplicate embedded bundle identifier {bundle}")
                continue
            try:
                summary = add_candidate(search_repo, repo, release, asset, info, config, source, state, now)
            except ValueError as exc:
                print(f"Skip {full_name}: {exc}")
                continue
            additions.append(summary)
            tracked_repos.add(full_name.lower())
            existing_bundles.add(bundle)
            print("ACCEPT: " + summary)
        except urllib.error.HTTPError as exc:
            print(f"Skip {full_name}: GitHub response {exc.code}")
        except Exception as exc:
            print(f"Skip {full_name}: validation failed: {exc}")

    if not additions:
        print("No new apps met all discovery checks; the catalog remains unchanged.")
        return 0

    if args.dry_run:
        print(f"Dry run: would add {len(additions)} app(s); no files were changed.")
        return 0

    count = len(source.get("apps", []))
    description = str(source.get("description", ""))
    description = re.sub(
        r"\b\d+ direct upstream GitHub Release IPAs\b",
        f"{count} direct upstream GitHub Release IPAs",
        description,
        count=1,
    )
    source["description"] = description.replace("Curated SideStore/AltStore source", "SideStore/AltStore source")
    sync_count_and_docs(source, config)
    write_json(CONFIG_PATH, config)
    write_json(STATE_PATH, state)
    write_json(SOURCE_PATH, source)
    print(f"Published {len(additions)} new catalog candidate(s):")
    for item in additions:
        print(" - " + item)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
