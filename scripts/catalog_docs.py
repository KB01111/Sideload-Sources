#!/usr/bin/env python3
"""Keep the human-readable catalog in README.md and the Pages site in sync with source.json."""
from __future__ import annotations

import html
import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
README_PATH = ROOT / "README.md"
INDEX_PATH = ROOT / "index.html"
MANIFEST_PATH = ROOT / "assets" / "site.webmanifest"

CATEGORY_ORDER = [
    "games",
    "utilities",
    "developer",
    "entertainment",
    "music",
    "social",
    "books",
    "other",
]
CATEGORY_LABELS = {
    "games": "Games & emulators",
    "utilities": "Utilities",
    "developer": "Developer tools",
    "entertainment": "Entertainment",
    "music": "Music",
    "social": "Social",
    "books": "Books & reading",
    "other": "Other",
}


def _text(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def _cell(value: Any) -> str:
    return html.escape(_text(value), quote=False).replace("|", "\\|")


def _version_label(app: dict[str, Any]) -> str:
    version = _text(app.get("version")) or "latest"
    description = _text(app.get("versionDescription") or app.get("localizedDescription"))
    if "PRE-RELEASE" in description.upper():
        return f"`{html.escape(version, quote=False)}` · preview"
    return f"`{html.escape(version, quote=False)}`"


def _upstream_link(app: dict[str, Any]) -> str:
    url = _text(app.get("downloadURL"))
    match = re.match(r"https://github\.com/([^/]+/[^/]+)/releases/", url)
    if match:
        repo = match.group(1)
        return f"[{html.escape(repo, quote=False)}](https://github.com/{repo}/releases)"
    return "—"


def render_catalog_table(source: dict[str, Any]) -> str:
    rows: dict[str, list[str]] = {key: [] for key in CATEGORY_ORDER}
    for app in source.get("apps", []):
        category = str(app.get("category") or "other")
        if category not in rows:
            category = "other"
        name = _text(app.get("name")) or "Unnamed app"
        subtitle = _text(app.get("subtitle"))
        if len(subtitle) > 88:
            subtitle = subtitle[:85].rstrip(" ,;:-") + "…"
        min_os = _text(app.get("minOSVersion")) or "—"
        row = (
            f"| **{_cell(name)}** | {_cell(subtitle) or '—'} | {_version_label(app)} "
            f"| {html.escape(min_os, quote=False)}+ | {_upstream_link(app)} |"
        )
        rows[category].append(row)

    lines = [
        "| App | What it is | Version | Min iOS | Upstream |",
        "|---|---|---|---|---|",
    ]
    for category in CATEGORY_ORDER:
        entries = sorted(rows.get(category, []), key=lambda line: line.lower())
        if not entries:
            continue
        lines.append(f"| **{CATEGORY_LABELS.get(category, 'Other')}** | | | | |")
        lines.extend(entries)
    return "\n".join(lines)


def sync_readme(source: dict[str, Any]) -> None:
    if not README_PATH.exists():
        return
    count = len(source.get("apps", []))
    text = README_PATH.read_text(encoding="utf-8")
    text = re.sub(r"contains \*\*\d+ entries\*\*", f"contains **{count} entries**", text, count=1)
    text = re.sub(r"\*\*\d+ sideloadable iOS apps\.", f"**{count} sideloadable iOS apps.", text, count=1)
    text = re.sub(r"badge/apps-\d+-0A84FF", f"badge/apps-{count}-0A84FF", text, count=1)
    text = re.sub(r"All \d+ listings", f"All {count} listings", text, count=1)
    table = render_catalog_table(source)
    text = re.sub(
        r"<!-- CATALOG:START -->.*?<!-- CATALOG:END -->",
        "<!-- CATALOG:START -->\n" + table + "\n<!-- CATALOG:END -->",
        text,
        count=1,
        flags=re.DOTALL,
    )
    README_PATH.write_text(text.rstrip() + "\n", encoding="utf-8")


def sync_index(source: dict[str, Any]) -> None:
    if not INDEX_PATH.exists():
        return
    count = len(source.get("apps", []))
    text = INDEX_PATH.read_text(encoding="utf-8")
    text = re.sub(
        r"<title>.*?</title>",
        f"<title>Kevin's GitHub Sideload Source — {count} apps, every IPA from GitHub Releases</title>",
        text,
        count=1,
    )
    description = (
        f"A SideStore and AltStore source with {count} sideloadable iOS apps. Every IPA links directly "
        "to the developer's own GitHub Release. Emulators, open-source apps, tweaked clients and "
        "developer tools — auto-updated every six hours."
    )
    short = f"{count} sideloadable iOS apps. Every IPA comes directly from its upstream GitHub Release."
    text = re.sub(
        r'<meta name="description" content="[^"]*"/>',
        f'<meta name="description" content="{description}"/>',
        text,
        count=1,
    )
    text = re.sub(
        r'<meta property="og:description" content="[^"]*"/>',
        f'<meta property="og:description" content="{short} Auto-updated every six hours."/>',
        text,
        count=1,
    )
    text = re.sub(
        r'<meta name="twitter:description" content="[^"]*"/>',
        f'<meta name="twitter:description" content="{short}"/>',
        text,
        count=1,
    )
    text = re.sub(r'<strong id="heroAppCount">\d+</strong>', f'<strong id="heroAppCount">{count}</strong>', text, count=1)
    text = re.sub(r'<strong id="statApps">\d+</strong>', f'<strong id="statApps">{count}</strong>', text, count=1)
    INDEX_PATH.write_text(text, encoding="utf-8")


def sync_manifest(source: dict[str, Any]) -> None:
    if not MANIFEST_PATH.exists():
        return
    try:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return
    count = len(source.get("apps", []))
    manifest["description"] = f"{count} sideloadable iOS apps. Every IPA links directly to its upstream GitHub Release."
    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sync_all(source: dict[str, Any]) -> None:
    sync_readme(source)
    sync_index(source)
    sync_manifest(source)
