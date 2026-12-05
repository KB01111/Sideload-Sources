#!/usr/bin/env python3
"""Validate the catalog, tracker config and generated README."""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SOURCE_PATH = ROOT / "source.json"
CONFIG_PATH = ROOT / ".github" / "tweaked-apps.json"
STATE_PATH = ROOT / ".github" / "tweaked-apps-state.json"
README_PATH = ROOT / "README.md"
USER_AGENT = "Sideload-Sources-validator/1.0"


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"{path.name} is not valid JSON: {exc}")


def head(url: str) -> tuple[str, int | str]:
    request = urllib.request.Request(url, method="HEAD", headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return url, response.status
    except urllib.error.HTTPError as exc:
        return url, exc.code
    except Exception as exc:  # noqa: BLE001 - report the reason, do not crash the pool
        return url, str(exc)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-links", action="store_true", help="HEAD-check each root download URL")
    parser.add_argument("--check-all-links", action="store_true", help="HEAD-check every version download URL")
    args = parser.parse_args()

    source = read_json(SOURCE_PATH)
    config = read_json(CONFIG_PATH)
    state = read_json(STATE_PATH)
    if not isinstance(state.get("projects"), dict):
        fail("tracker state has no projects object")

    apps = source.get("apps")
    if not isinstance(apps, list) or not apps:
        fail("source.json has no apps")
    groups = config.get("groups")
    projects = config.get("projects")
    if not isinstance(groups, dict) or not groups:
        fail("tracker config has no groups")
    if not isinstance(projects, list) or not projects:
        fail("tracker config has no projects")

    bundle_ids: list[str] = []
    for app in apps:
        name = app.get("name") or "<unnamed>"
        bundle = app.get("bundleIdentifier")
        if not bundle:
            fail(f"{name} is missing bundleIdentifier")
        bundle_ids.append(bundle)
        if not app.get("version"):
            fail(f"{name} is missing version")
        if not app.get("minOSVersion"):
            fail(f"{name} is missing minOSVersion")
        versions = app.get("versions")
        if not isinstance(versions, list) or not versions:
            fail(f"{name} has no versions")
        version_strings = [str(version.get("version")) for version in versions]
        if len(version_strings) != len(set(version_strings)):
            fail(f"{name} has duplicate version strings: {version_strings}")
        if app.get("version") != versions[0].get("version"):
            fail(f"{name} root version does not match versions[0]")
        for version in versions:
            url = str(version.get("downloadURL") or "")
            if not url.startswith("https://github.com/"):
                fail(f"{name} has a non-GitHub download URL: {url}")
            if "/releases/download/" not in url:
                fail(f"{name} does not link to a GitHub Release asset: {url}")
            if not version.get("size"):
                fail(f"{name} version {version.get('version')} is missing size")
    if len(bundle_ids) != len(set(bundle_ids)):
        fail("duplicate bundleIdentifier values in source.json")

    project_groups = set()
    for project in projects:
        group_key = project.get("group")
        if group_key not in groups:
            fail(f"project {project.get('repo')} references unknown group {group_key!r}")
        project_groups.add(group_key)
        if not project.get("repo") or "/" not in str(project.get("repo")):
            fail(f"project {project.get('displayName')} has an invalid repo")
        if not project.get("assetGlob"):
            fail(f"project {project.get('repo')} is missing assetGlob")
        if not project.get("expectedBundleIdentifier"):
            fail(f"project {project.get('repo')} is missing expectedBundleIdentifier")
    missing_groups = set(groups) - project_groups
    if missing_groups:
        fail(f"groups without a tracked project: {sorted(missing_groups)}")

    tracked_bundles = {project["expectedBundleIdentifier"] for project in projects}
    untracked = [app["name"] for app in apps if app["bundleIdentifier"] not in tracked_bundles]
    if untracked:
        fail(f"apps without a tracker project: {untracked}")

    readme = README_PATH.read_text(encoding="utf-8") if README_PATH.exists() else ""
    if "<!-- CATALOG:START -->" not in readme or "<!-- CATALOG:END -->" not in readme:
        fail("README.md is missing CATALOG markers")
    if f"**{len(apps)} entries**" not in readme:
        fail("README.md app count is out of sync")

    apps_dir = ROOT / "apps"
    if apps_dir.exists() and (apps_dir / "index.html").exists():
        sys.path.insert(0, str(ROOT / "scripts"))
        try:
            import catalog_docs
        except ImportError as exc:
            fail(f"generated pages exist but catalog_docs.py cannot be imported: {exc}")
        slugs = catalog_docs.app_slug_map(source)
        missing_pages = sorted(
            bundle for bundle, slug in slugs.items()
            if not (apps_dir / f"{slug}.html").exists()
        )
        if missing_pages:
            fail(f"generated app pages are missing for: {missing_pages}")
        sitemap = ROOT / "sitemap.xml"
        feed = ROOT / "feed.xml"
        llms = ROOT / "llms.txt"
        for path in (sitemap, feed, llms):
            if not path.exists():
                fail(f"generated discovery file is missing: {path.name}")
        sitemap_text = sitemap.read_text(encoding="utf-8")
        missing_urls = sorted(
            slug for slug in slugs.values()
            if f"{catalog_docs.APPS_URL}{slug}.html" not in sitemap_text
        )
        if missing_urls:
            fail(f"sitemap.xml is missing generated app URLs: {missing_urls}")
        hub = (apps_dir / "index.html").read_text(encoding="utf-8")
        missing_cards = sorted(slug for slug in slugs.values() if f'href="{slug}.html"' not in hub)
        if missing_cards:
            fail(f"apps/index.html is missing app cards: {missing_cards}")
        if catalog_docs.SOURCE_URL not in llms.read_text(encoding="utf-8"):
            fail("llms.txt does not reference source.json")

    if args.check_links or args.check_all_links:
        urls: set[str] = set()
        for app in apps:
            versions = app.get("versions", []) if args.check_all_links else [app]
            for version in versions:
                url = str(version.get("downloadURL") or "")
                if url:
                    urls.add(url)
        failures: list[str] = []
        with ThreadPoolExecutor(max_workers=8) as pool:
            futures = {pool.submit(head, url): url for url in sorted(urls)}
            for future in as_completed(futures):
                url, status = future.result()
                if status != 200:
                    failures.append(f"{status}: {url}")
        if failures:
            for failure in failures:
                print(f"LINK FAILURE: {failure}", file=sys.stderr)
            fail(f"{len(failures)} download URL(s) failed")
        print(f"Checked {len(urls)} download URL(s): all returned HTTP 200.")

    print(f"OK: {len(apps)} apps, {len(groups)} groups, {len(projects)} tracked projects.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
