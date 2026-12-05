#!/usr/bin/env python3
"""Keep README.md, the Pages site, app pages, sitemap, feed and llms.txt in sync with source.json."""
from __future__ import annotations

import hashlib
import html
import json
import os
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
README_PATH = ROOT / "README.md"
INDEX_PATH = ROOT / "index.html"
SOURCE_PATH = ROOT / "source.json"
MANIFEST_PATH = ROOT / "assets" / "site.webmanifest"
APPS_DIR = ROOT / "apps"
SITEMAP_PATH = ROOT / "sitemap.xml"
FEED_PATH = ROOT / "feed.xml"
LLMS_PATH = ROOT / "llms.txt"

SITE_URL = "https://kb01111.github.io/Sideload-Sources/"
APPS_URL = f"{SITE_URL}apps/"
SOURCE_URL = f"{SITE_URL}source.json"
FEED_URL = f"{SITE_URL}feed.xml"
LLMS_URL = f"{SITE_URL}llms.txt"
OG_IMAGE_URL = f"{SITE_URL}assets/og-image.png"
GENERATOR = "catalog_docs.py"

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
CATEGORY_DESCRIPTIONS = {
    "games": "Emulators, game ports and launchers that publish their own IPA on GitHub Releases.",
    "utilities": "Sideloading helpers, system customisation, browsers and everyday tools.",
    "developer": "Editors, debuggers, IPA tooling and utilities for people who build or modify apps.",
    "entertainment": "Video players, modified clients and media frontends.",
    "music": "Open-source music clients and players.",
    "social": "Community-maintained clients for social networks and messaging.",
    "books": "Manga, comic and ebook readers.",
    "other": "Apps that do not fit neatly into one of the categories above.",
}
CATEGORY_SCHEMA = {
    "games": "GameApplication",
    "utilities": "UtilitiesApplication",
    "developer": "DeveloperApplication",
    "entertainment": "EntertainmentApplication",
    "music": "MultimediaApplication",
    "social": "SocialNetworkingApplication",
    "books": "UtilitiesApplication",
    "other": "UtilitiesApplication",
}

HEADER_HTML = """<header class="site-header">
  <div class="header-inner">
    <a class="brand" href="../" aria-label="Kevin's GitHub Sideload Source home">
      <span class="brand-mark">K</span>
      <span class="brand-text">GitHub Sideload</span>
    </a>
    <nav class="header-nav" aria-label="Primary">
      <a href="../">Catalog</a>
      <a href="./">All apps</a>
      <a href="../#how">How it works</a>
      <a href="https://github.com/KB01111/Sideload-Sources" target="_blank" rel="noopener">GitHub ↗</a>
    </nav>
  </div>
</header>"""

FOOTER_HTML = """<footer>
  <div class="wrap">
    <div class="footer-grid">
      <div>
        <strong style="color:var(--text)">Kevin's GitHub Sideload Source</strong>
        <p class="disclaimer">Not affiliated with Apple, SideStore, AltStore or any app vendor. App packages remain the property of their upstream authors and are governed by their own licenses. Sideloading is your choice; review each upstream project before installing.</p>
      </div>
      <div class="footer-links">
        <a href="../">Catalog</a>
        <a href="./">All apps</a>
        <a href="../source.json">source.json</a>
        <a href="../feed.xml">Feed</a>
        <a href="https://github.com/KB01111/Sideload-Sources">GitHub</a>
      </div>
    </div>
    <p style="margin:16px 0 0">© KB01111 · Catalog tooling and docs under the MIT License.</p>
  </div>
</footer>"""


def _text(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def _cell(value: Any) -> str:
    return html.escape(_text(value), quote=False).replace("|", "\\|")


def _attr(value: Any) -> str:
    return html.escape(_text(value), quote=True)


def _html(value: Any) -> str:
    return html.escape(_text(value), quote=False)


def _trim(value: Any, limit: int) -> str:
    text = _text(value)
    if len(text) <= limit:
        return text
    cut = text[: limit - 1]
    if " " in cut:
        cut = cut.rsplit(" ", 1)[0]
    return cut.rstrip(" ,;:-") + "…"


def _https(value: Any) -> str:
    text = _text(value)
    return text if text.startswith("https://") else ""


def _github_download(value: Any) -> str:
    """Only expose first-party GitHub Release assets as download links."""
    url = _https(value)
    return url if re.match(r"https://github\.com/[^/]+/[^/]+/releases/download/", url) else ""


def _slug(value: Any) -> str:
    text = _text(value).lower().replace("&", " and ").replace("+", " plus ")
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return (text[:60].strip("-") or "app")


def app_slug_map(source: dict[str, Any]) -> dict[str, str]:
    """Return bundleIdentifier -> deterministic static-page slug."""
    result: dict[str, str] = {}
    used: set[str] = set()
    for app in source.get("apps", []):
        base = _slug(app.get("name"))
        if base == "index":
            base = "index-app"
        slug = base
        index = 2
        while slug in used:
            slug = f"{base}-{index}"
            index += 1
        used.add(slug)
        bundle = _text(app.get("bundleIdentifier"))
        if bundle:
            result[bundle] = slug
    return result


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


def _repo(app: dict[str, Any]) -> str:
    match = re.match(r"https://github\.com/([^/]+/[^/]+)/releases/", _text(app.get("downloadURL")))
    return match.group(1) if match else ""


def _category_key(app: dict[str, Any]) -> str:
    category = _text(app.get("category"))
    return category if category in CATEGORY_ORDER else "other"


def _is_preview(app: dict[str, Any]) -> bool:
    blob = " ".join(
        _text(app.get(key)) for key in ("versionDescription", "name", "subtitle")
    ).upper()
    return any(marker in blob for marker in ("PRE-RELEASE", "PREVIEW", "ALPHA", "BETA", "NIGHTLY"))


def _parse_date(value: Any) -> datetime | None:
    text = _text(value)
    if not text:
        return None
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        match = re.match(r"(\d{4}-\d{2}-\d{2})", text)
        if not match:
            return None
        return datetime.fromisoformat(match.group(1)).replace(tzinfo=timezone.utc)


def _date_only(value: Any) -> str:
    parsed = _parse_date(value)
    return parsed.strftime("%Y-%m-%d") if parsed else ""


def _rfc3339(value: Any) -> str:
    parsed = _parse_date(value)
    if not parsed:
        return ""
    return parsed.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _latest_source_timestamp(source: dict[str, Any]) -> str:
    stamps = []
    for app in source.get("apps", []):
        parsed = _parse_date(app.get("versionDate"))
        if parsed:
            stamps.append(parsed)
    for item in source.get("news", []):
        parsed = _parse_date(item.get("date"))
        if parsed:
            stamps.append(parsed)
    if not stamps:
        return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return max(stamps).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _human_date(value: Any) -> str:
    parsed = _parse_date(value)
    if not parsed:
        return "—"
    return parsed.strftime("%b %d, %Y").replace(" 0", " ")


def _human_size(value: Any) -> str:
    try:
        size = float(value)
    except (TypeError, ValueError):
        return ""
    if size <= 0:
        return ""
    units = ["B", "KB", "MB", "GB"]
    unit = 0
    while size >= 1024 and unit < len(units) - 1:
        size /= 1024
        unit += 1
    return f"{round(size) if size >= 10 or unit == 0 else round(size, 1)} {units[unit]}"


def _latest_source_date(source: dict[str, Any]) -> str:
    dates = [_date_only(app.get("versionDate")) for app in source.get("apps", [])]
    dates += [_date_only(item.get("date")) for item in source.get("news", [])]
    dates = [date for date in dates if date]
    return max(dates) if dates else datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _icon(app: dict[str, Any], css_class: str) -> str:
    name = _text(app.get("name")) or "?"
    letter = _html(name[:1].upper() or "?")
    icon = _https(app.get("iconURL"))
    image = f'<img src="{_attr(icon)}" alt="" loading="lazy"/>' if icon else ""
    return f'<div class="{css_class}"><span>{letter}</span>{image}</div>'


def _badges(app: dict[str, Any]) -> str:
    badges = [
        f'<span class="badge">v{_html(app.get("version") or "?")}</span>',
        f'<span class="badge">iOS {_html(app.get("minOSVersion") or "?")}+</span>',
        f'<span class="badge">{_html(CATEGORY_LABELS.get(_category_key(app), "Other"))}</span>',
    ]
    size = _human_size(app.get("size"))
    if size:
        badges.append(f'<span class="badge">{_html(size)}</span>')
    if _is_preview(app):
        badges.append('<span class="badge preview">Preview build</span>')
    return "".join(badges)


def render_catalog_table(source: dict[str, Any], slugs: dict[str, str] | None = None) -> str:
    rows: dict[str, list[str]] = {key: [] for key in CATEGORY_ORDER}
    for app in source.get("apps", []):
        category = _category_key(app)
        name = _text(app.get("name")) or "Unnamed app"
        subtitle = _text(app.get("subtitle"))
        if len(subtitle) > 88:
            subtitle = subtitle[:85].rstrip(" ,;:-") + "…"
        min_os = _text(app.get("minOSVersion")) or "—"
        label = f"**{_cell(name)}**"
        if slugs:
            slug = slugs.get(_text(app.get("bundleIdentifier")))
            if slug:
                label = f"[{label}]({SITE_URL}apps/{slug}.html)"
        row = (
            f"| {label} | {_cell(subtitle) or '—'} | {_version_label(app)} "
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
    text = re.sub(r"Browse all \d+ apps", f"Browse all {count} apps", text)
    table = render_catalog_table(source, app_slug_map(source))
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


def _page_head(title: str, description: str, canonical: str, image: str, image_alt: str, card: str) -> str:
    image_meta = ""
    if image == OG_IMAGE_URL:
        image_meta = (
            '<meta property="og:image:width" content="1200"/>\n'
            '<meta property="og:image:height" content="630"/>\n'
        )
    return f"""<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"/>
<title>{_attr(title)}</title>
<meta name="description" content="{_attr(_trim(description, 160))}"/>
<meta name="robots" content="index,follow,max-image-preview:large"/>
<meta name="generator" content="{GENERATOR}"/>
<link rel="canonical" href="{_attr(canonical)}"/>
<link rel="icon" href="../assets/favicon.svg" type="image/svg+xml"/>
<link rel="apple-touch-icon" href="../assets/apple-touch-icon.png"/>
<link rel="manifest" href="../assets/site.webmanifest"/>
<link rel="stylesheet" href="../assets/pages.css"/>
<link rel="alternate" type="application/atom+xml" title="Catalog updates" href="../feed.xml"/>
<link rel="alternate" type="application/json" title="SideStore/AltStore source" href="../source.json"/>
<meta property="og:type" content="website"/>
<meta property="og:site_name" content="Kevin's GitHub Sideload Source"/>
<meta property="og:title" content="{_attr(title)}"/>
<meta property="og:description" content="{_attr(_trim(description, 200))}"/>
<meta property="og:url" content="{_attr(canonical)}"/>
<meta property="og:image" content="{_attr(image)}"/>
<meta property="og:image:alt" content="{_attr(image_alt)}"/>
{image_meta}<meta name="twitter:card" content="{card}"/>
<meta name="twitter:title" content="{_attr(title)}"/>
<meta name="twitter:description" content="{_attr(_trim(description, 200))}"/>
<meta name="twitter:image" content="{_attr(image)}"/>
<meta name="twitter:image:alt" content="{_attr(image_alt)}"/>"""


def _safety_notes(app: dict[str, Any]) -> list[str]:
    blob = f"{app.get('name', '')} {app.get('subtitle', '')} {app.get('localizedDescription', '')}".lower()
    notes: list[str] = []
    if _is_preview(app) or "pre-release" in blob:
        notes.append("This is a preview, beta or nightly build. Expect instability, and check the minimum iOS version before installing.")
    if any(word in blob for word in ("modified", "tweaked", "patched", "unofficial", "modded")):
        notes.append("This is a modified or unofficial build. It can break when the upstream service changes, may violate that service's terms, and is best used with a secondary account.")
    if _category_key(app) == "games":
        notes.append("Emulators do not include games or ROMs. Bring your own legally obtained content.")
    if "fullgram" in blob:
        notes.append("FullGram is an unofficial Telegram client. Its plugin engine can run downloaded code, so install only plugins you trust, and use a secondary account.")
    notes.append("Inclusion means the IPA came from the upstream project's own GitHub Release and passed metadata checks. It is not a malware scan or an endorsement.")
    notes.append("The source only supplies catalog metadata and a link to the upstream package. Installing and signing the app is your choice.")
    return notes


def _version_history(app: dict[str, Any]) -> str:
    versions = [version for version in app.get("versions", []) if isinstance(version, dict)]
    if len(versions) <= 1:
        return ""
    rows = []
    for version in versions[:10]:
        download = _github_download(version.get("downloadURL"))
        link = f'<a href="{_attr(download)}">IPA</a>' if download else "—"
        rows.append(
            "<tr>"
            f"<td>{_html(version.get('version') or '—')}</td>"
            f"<td>{_human_date(version.get('date'))}</td>"
            f"<td>{_html(_human_size(version.get('size')) or '—')}</td>"
            f"<td>{_html(version.get('minOSVersion') or '—')}+</td>"
            f"<td>{link}</td>"
            "</tr>"
        )
    return (
        "<h2>Version history</h2>"
        '<table><thead><tr><th>Version</th><th>Released</th><th>Size</th><th>Min iOS</th><th>IPA</th></tr></thead>'
        "<tbody>" + "".join(rows) + "</tbody></table>"
    )


def _related_apps(app: dict[str, Any], source: dict[str, Any], limit: int = 6) -> list[dict[str, Any]]:
    apps = source.get("apps", [])
    category = _category_key(app)
    candidates = [item for item in apps if item.get("bundleIdentifier") != app.get("bundleIdentifier")]
    same = sorted(
        [item for item in candidates if _category_key(item) == category],
        key=lambda item: _text(item.get("name")).lower(),
    )
    same_ids = {id(item) for item in same}
    rest = sorted(
        [item for item in candidates if id(item) not in same_ids],
        key=lambda item: _text(item.get("name")).lower(),
    )
    return (same + rest)[:limit]


def _related_cards(app: dict[str, Any], source: dict[str, Any], slugs: dict[str, str]) -> str:
    cards = []
    for item in _related_apps(app, source):
        slug = slugs.get(_text(item.get("bundleIdentifier")))
        if not slug:
            continue
        cards.append(
            f'<a class="app-card" href="{_attr(slug)}.html">'
            f'{_icon(item, "mini-icon")}'
            '<span class="card-text">'
            f'<strong>{_html(item.get("name"))}</strong>'
            f'<span>{_html(_trim(item.get("subtitle") or item.get("localizedDescription"), 70))}</span>'
            '</span></a>'
        )
    return "".join(cards)


def render_app_page(app: dict[str, Any], source: dict[str, Any], slug: str, slugs: dict[str, str]) -> str:
    name = _text(app.get("name")) or "App"
    version = _text(app.get("version")) or "latest"
    subtitle = _text(app.get("subtitle"))
    developer = _text(app.get("developerName")) or "Unknown developer"
    min_os = _text(app.get("minOSVersion")) or "?"
    category = _category_key(app)
    category_label = CATEGORY_LABELS.get(category, "Other")
    repo = _repo(app)
    repo_url = f"https://github.com/{repo}" if repo else ""
    release_url = f"{repo_url}/releases" if repo_url else ""
    download = _github_download(app.get("downloadURL"))
    canonical = f"{APPS_URL}{slug}.html"
    icon = _https(app.get("iconURL")) or OG_IMAGE_URL
    card = "summary" if icon != OG_IMAGE_URL else "summary_large_image"
    description = _text(app.get("localizedDescription")) or subtitle
    meta_description = (
        f"{name} {version} for iOS {min_os}+. {subtitle}. "
        f"Download the IPA directly from {repo or 'the upstream GitHub Release'}, or add the source to SideStore or AltStore."
    )
    title = f"{name} for iOS — direct IPA from GitHub Releases | Kevin's Sideload Source"
    about = "".join(f"<p>{_html(part)}</p>" for part in re.split(r"\n\s*\n", description) if part.strip())
    safety = "".join(f"<li>{_html(note)}</li>" for note in _safety_notes(app))
    details = [
        ("Developer", f'<a href="{_attr(repo_url)}" target="_blank" rel="noopener">{_html(developer)}</a>' if repo_url else _html(developer)),
        ("Bundle ID", f"<code>{_html(app.get('bundleIdentifier'))}</code>"),
        ("Version", _html(version)),
        ("Minimum iOS", f"{_html(min_os)}+"),
        ("Size", _html(_human_size(app.get("size")) or "—")),
        ("Category", _html(category_label)),
        ("Released", _human_date(app.get("versionDate"))),
        ("Upstream", f'<a href="{_attr(repo_url)}" target="_blank" rel="noopener">{_html(repo or "—")}</a>' if repo_url else "—"),
    ]
    details_html = "".join(f"<dt>{label}</dt><dd>{value}</dd>" for label, value in details)
    actions = [
        f'<a class="btn primary" href="sidestore://source?url={SOURCE_URL}">Add to SideStore</a>',
        f'<a class="btn secondary" href="altstore://source?url={SOURCE_URL}">Add to AltStore</a>',
    ]
    if download:
        actions.append(f'<a class="btn ghost" href="{_attr(download)}" target="_blank" rel="noopener">Download IPA ↗</a>')
    if release_url:
        actions.append(f'<a class="btn ghost" href="{_attr(release_url)}" target="_blank" rel="noopener">Release notes ↗</a>')
    upstream_links = []
    if repo_url:
        upstream_links.append(f'<p><a href="{_attr(repo_url)}" target="_blank" rel="noopener">Source repository</a></p>')
    if release_url:
        upstream_links.append(f'<p><a href="{_attr(release_url)}" target="_blank" rel="noopener">All releases</a></p>')
    if download:
        upstream_links.append(f'<p><a href="{_attr(download)}" target="_blank" rel="noopener">This IPA asset</a></p>')
    upstream_links.append(f'<p><a href="{SOURCE_URL}" target="_blank" rel="noopener">source.json</a></p>')

    app_ld = {
        "@type": "SoftwareApplication",
        "name": name,
        "applicationCategory": CATEGORY_SCHEMA.get(category, "UtilitiesApplication"),
        "operatingSystem": "iOS, iPadOS",
        "softwareVersion": version,
        "description": _trim(description, 300),
        "url": canonical,
        "downloadUrl": download,
        "datePublished": _date_only(app.get("versionDate")),
        "author": {"@type": "Person", "name": developer},
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "isAccessibleForFree": True,
    }
    if _human_size(app.get("size")):
        app_ld["fileSize"] = _human_size(app.get("size"))
    if repo_url:
        app_ld["sameAs"] = repo_url
    breadcrumb_ld = {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Catalog", "item": SITE_URL},
            {"@type": "ListItem", "position": 2, "name": "All apps", "item": APPS_URL},
            {"@type": "ListItem", "position": 3, "name": name, "item": canonical},
        ],
    }
    json_ld = json.dumps({"@context": "https://schema.org", "@graph": [app_ld, breadcrumb_ld]}, ensure_ascii=False, indent=2)
    json_ld = json_ld.replace("</", "<\\/")

    return f"""<!doctype html>
<html lang="en">
<head>
{_page_head(title, meta_description, canonical, icon, f"{name} app icon", card)}
<script type="application/ld+json">
{json_ld}
</script>
</head>
<body>
{HEADER_HTML}
<main>
  <nav class="breadcrumbs wrap" aria-label="Breadcrumb">
    <a href="../">Catalog</a><span>/</span><a href="./">All apps</a><span>/</span><span aria-current="page">{_html(name)}</span>
  </nav>
  <section class="app-hero wrap">
    {_icon(app, "app-icon")}
    <div>
      <p class="kicker">{_html(category_label)} · SideStore &amp; AltStore</p>
      <h1>{_html(name)}</h1>
      <p class="tagline">{_html(subtitle)}</p>
      <div class="badges">{_badges(app)}</div>
      <div class="actions">{''.join(actions)}</div>
      <p class="source-inline">Source URL: <code>{SOURCE_URL}</code></p>
    </div>
  </section>
  <section class="section wrap">
    <div class="notice">
      <h2>Before you install</h2>
      <ul>{safety}</ul>
    </div>
    <div class="content-grid" style="margin-top:26px">
      <article class="prose">
        <h2>About {_html(name)}</h2>
        {about}
        <h2>Why this listing is different</h2>
        <ul>
          <li>The download button points at the developer's own GitHub Release asset. This site never hosts or repacks the IPA.</li>
          <li>The bundle ID, app version and minimum iOS version were read from the package's <code>Info.plist</code>.</li>
          <li>The catalog is refreshed automatically every six hours, and preview builds are labelled.</li>
        </ul>
        <h2>Install {_html(name)} with SideStore or AltStore</h2>
        <ol class="steps">
          <li>Install SideStore or AltStore on your iPhone or iPad.</li>
          <li>Add the source <code>{SOURCE_URL}</code> in the app's Sources settings.</li>
          <li>Find <strong>{_html(name)}</strong> in the source and tap Get or Free to install it.</li>
          <li>Later, refresh the source and tap Update when a newer upstream version is available.</li>
        </ol>
        {_version_history(app)}
      </article>
      <aside class="sidebar">
        <div class="panel">
          <h2>Package details</h2>
          <dl>{details_html}</dl>
        </div>
        <div class="panel">
          <h2>Upstream project</h2>
          {''.join(upstream_links)}
        </div>
      </aside>
    </div>
  </section>
  <section class="section wrap">
    <h2>More apps to explore</h2>
    <div class="related-grid">{_related_cards(app, source, slugs)}</div>
  </section>
</main>
{FOOTER_HTML}
</body>
</html>
"""


def render_apps_index(source: dict[str, Any], slugs: dict[str, str]) -> str:
    apps = sorted(source.get("apps", []), key=lambda app: _text(app.get("name")).lower())
    count = len(apps)
    category_keys = [key for key in CATEGORY_ORDER if any(_category_key(app) == key for app in apps)]
    latest = _latest_source_date(source)
    canonical = APPS_URL
    description = (
        f"Browse all {count} sideloadable iOS apps in Kevin's SideStore and AltStore source. "
        "Every IPA links directly to its upstream GitHub Release — emulators, open-source apps, developer tools and modified clients."
    )
    title = f"All {count} sideloadable iOS apps — Kevin's GitHub Sideload Source"
    sections = []
    for category in category_keys:
        entries = [app for app in apps if _category_key(app) == category]
        cards = []
        for app in entries:
            slug = slugs.get(_text(app.get("bundleIdentifier")))
            if not slug:
                continue
            cards.append(
                f'<a class="hub-card" href="{_attr(slug)}.html">'
                f'{_icon(app, "mini-icon")}'
                '<span class="card-text">'
                f'<strong>{_html(app.get("name"))}</strong>'
                f'<span>{_html(_trim(app.get("subtitle") or app.get("localizedDescription"), 95))}</span>'
                f'<span class="version">v{_html(app.get("version") or "?")} · iOS {_html(app.get("minOSVersion") or "?")}+</span>'
                '</span></a>'
            )
        sections.append(
            f'<section class="category-block" id="{category}">'
            f'<h2>{_html(CATEGORY_LABELS.get(category, "Other"))} <span style="color:var(--muted);font-size:15px;font-weight:600">({len(entries)})</span></h2>'
            f'<p>{_html(CATEGORY_DESCRIPTIONS.get(category, ""))}</p>'
            f'<div class="hub-grid">{"".join(cards)}</div>'
            '</section>'
        )
    item_list = {
        "@type": "ItemList",
        "numberOfItems": count,
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": index + 1,
                "name": _text(app.get("name")),
                "url": f"{APPS_URL}{slugs[_text(app.get('bundleIdentifier'))]}.html",
            }
            for index, app in enumerate(apps)
            if _text(app.get("bundleIdentifier")) in slugs
        ],
    }
    collection_ld = {
        "@type": "CollectionPage",
        "name": f"All {count} sideloadable iOS apps",
        "description": description,
        "url": canonical,
        "isPartOf": {"@type": "WebSite", "name": "Kevin's GitHub Sideload Source", "url": SITE_URL},
        "mainEntity": item_list,
    }
    breadcrumb_ld = {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Catalog", "item": SITE_URL},
            {"@type": "ListItem", "position": 2, "name": "All apps", "item": canonical},
        ],
    }
    json_ld = json.dumps({"@context": "https://schema.org", "@graph": [collection_ld, breadcrumb_ld]}, ensure_ascii=False, indent=2)
    json_ld = json_ld.replace("</", "<\\/")

    return f"""<!doctype html>
<html lang="en">
<head>
{_page_head(title, description, canonical, OG_IMAGE_URL, "Kevin's GitHub Sideload Source catalog", "summary_large_image")}
<script type="application/ld+json">
{json_ld}
</script>
</head>
<body>
{HEADER_HTML}
<main>
  <nav class="breadcrumbs wrap" aria-label="Breadcrumb">
    <a href="../">Catalog</a><span>/</span><span aria-current="page">All apps</span>
  </nav>
  <section class="hub-hero wrap">
    <p class="kicker">SideStore &amp; AltStore source</p>
    <h1>All sideloadable iOS apps</h1>
    <p class="tagline">Every app in the source has a static page with its version, minimum iOS, package details and a direct link to the developer's own GitHub Release.</p>
    <div class="hub-stats">
      <span class="badge">{count} apps</span>
      <span class="badge">{len(category_keys)} categories</span>
      <span class="badge">Updated {_human_date(latest)}</span>
      <span class="badge">No repacks</span>
    </div>
    <div class="actions" style="margin-top:18px">
      <a class="btn primary" href="sidestore://source?url={SOURCE_URL}">Add to SideStore</a>
      <a class="btn secondary" href="altstore://source?url={SOURCE_URL}">Add to AltStore</a>
      <a class="btn ghost" href="../#catalog">Search the catalog</a>
    </div>
    <p class="source-inline">Prefer JSON? <a href="../source.json">Open source.json</a> · <a href="../feed.xml">Subscribe to the update feed</a></p>
  </section>
  <div class="wrap">
    {''.join(sections)}
  </div>
</main>
{FOOTER_HTML}
</body>
</html>
"""


def sync_app_pages(source: dict[str, Any]) -> None:
    APPS_DIR.mkdir(parents=True, exist_ok=True)
    slugs = app_slug_map(source)
    apps_by_bundle = {_text(app.get("bundleIdentifier")): app for app in source.get("apps", [])}
    generated: set[str] = set()
    for bundle, slug in slugs.items():
        app = apps_by_bundle.get(bundle)
        if not app:
            continue
        page = render_app_page(app, source, slug, slugs)
        path = APPS_DIR / f"{slug}.html"
        path.write_text(page, encoding="utf-8")
        generated.add(path.name)
    (APPS_DIR / "index.html").write_text(render_apps_index(source, slugs), encoding="utf-8")
    for path in APPS_DIR.glob("*.html"):
        if path.name == "index.html" or path.name in generated:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            continue
        if f'name="generator" content="{GENERATOR}"' in text:
            path.unlink()


def _url_entry(loc: str, lastmod: str, changefreq: str, priority: str) -> str:
    return (
        "  <url>\n"
        f"    <loc>{html.escape(loc, quote=False)}</loc>\n"
        f"    <lastmod>{lastmod}</lastmod>\n"
        f"    <changefreq>{changefreq}</changefreq>\n"
        f"    <priority>{priority}</priority>\n"
        "  </url>"
    )


def sync_sitemap(source: dict[str, Any]) -> None:
    slugs = app_slug_map(source)
    latest = _latest_source_date(source)
    entries = [
        _url_entry(SITE_URL, latest, "daily", "1.0"),
        _url_entry(APPS_URL, latest, "daily", "0.9"),
    ]
    for app in sorted(source.get("apps", []), key=lambda item: _text(item.get("name")).lower()):
        slug = slugs.get(_text(app.get("bundleIdentifier")))
        if not slug:
            continue
        entries.append(
            _url_entry(
                f"{APPS_URL}{slug}.html",
                _date_only(app.get("versionDate")) or latest,
                "weekly",
                "0.7",
            )
        )
    entries += [
        _url_entry(SOURCE_URL, latest, "hourly", "0.8"),
        _url_entry(FEED_URL, latest, "daily", "0.4"),
        _url_entry(LLMS_URL, latest, "monthly", "0.2"),
    ]
    text = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(entries)
        + "\n</urlset>\n"
    )
    SITEMAP_PATH.write_text(text, encoding="utf-8")


def sync_feed(source: dict[str, Any]) -> None:
    latest = _latest_source_date(source)
    updated = _latest_source_timestamp(source)
    items = []
    for index, item in enumerate(source.get("news", [])):
        title = _text(item.get("title")) or "Catalog update"
        identifier = _text(item.get("identifier")) or f"item-{index + 1}"
        item_date = _rfc3339(item.get("date")) or updated
        url = _https(item.get("url")) or SITE_URL
        caption = _text(item.get("caption")) or "Catalog metadata was refreshed."
        items.append(
            "  <entry>\n"
            f"    <title>{_html(title)}</title>\n"
            f"    <id>{_html(SITE_URL + 'news/' + quote(identifier, safe=''))}</id>\n"
            f'    <link href="{_attr(url)}"/>\n'
            f"    <updated>{item_date}</updated>\n"
            f"    <summary>{_html(caption)}</summary>\n"
            '    <category term="catalog-update"/>\n'
            "  </entry>"
        )
    text = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<feed xmlns="http://www.w3.org/2005/Atom">\n'
        "  <title>Kevin's GitHub Sideload Source — catalog updates</title>\n"
        "  <subtitle>New and refreshed sideloadable iOS apps from upstream GitHub Releases.</subtitle>\n"
        f"  <id>{FEED_URL}</id>\n"
        f'  <link href="{FEED_URL}" rel="self"/>\n'
        f'  <link href="{SITE_URL}" rel="alternate" type="text/html"/>\n'
        f"  <updated>{updated}</updated>\n"
        "  <author><name>KB01111</name><uri>https://github.com/KB01111</uri></author>\n"
        f'  <icon>{OG_IMAGE_URL}</icon>\n'
        f'  <logo>{OG_IMAGE_URL}</logo>\n'
        '  <rights>Catalog metadata under the MIT License; apps remain under their upstream licenses.</rights>\n'
        "  <generator uri=\"https://github.com/KB01111/Sideload-Sources\">catalog_docs.py</generator>\n"
        + "\n".join(items)
        + "\n</feed>\n"
    )
    FEED_PATH.write_text(text, encoding="utf-8")


def sync_llms(source: dict[str, Any]) -> None:
    apps = source.get("apps", [])
    count = len(apps)
    category_keys = [key for key in CATEGORY_ORDER if any(_category_key(app) == key for app in apps)]
    category_lines = []
    for category in category_keys:
        entries = sum(1 for app in apps if _category_key(app) == category)
        category_lines.append(
            f"- [{CATEGORY_LABELS[category]}]({APPS_URL}#{category}) — {entries} apps. {CATEGORY_DESCRIPTIONS[category]}"
        )
    text = f"""# Kevin's GitHub Sideload Source

> A SideStore and AltStore source with {count} sideloadable iOS apps. Every IPA links directly to the developer's own GitHub Release; the catalog never hosts or repacks packages.

Kevin's GitHub Sideload Source is a free, community-maintained catalog for sideloading iOS apps on iPhone and iPad. It focuses on provenance: each listing points to a first-party IPA asset on the upstream project's GitHub Releases, and package metadata is read from the IPA itself. The catalog is refreshed by a scheduled GitHub Action every six hours.

- Catalog site: {SITE_URL}
- SideStore / AltStore source URL: {SOURCE_URL}
- All apps: {APPS_URL}
- Atom feed: {FEED_URL}
- GitHub repository: https://github.com/KB01111/Sideload-Sources
- Marketing and submission notes: https://github.com/KB01111/Sideload-Sources/blob/main/MARKETING.md

## Start here

- [Browse all {count} apps]({APPS_URL})
- [Search and filter the catalog]({SITE_URL}#catalog)
- [How the automatic updater works]({SITE_URL}#how)
- [Safety and expectations]({SITE_URL}#safety)
- [Submit an app](https://github.com/KB01111/Sideload-Sources/issues/new?template=submit-app.yml)

## Categories

{chr(10).join(category_lines)}

## What makes this source different

- **First-party packages:** every `downloadURL` points at the upstream project's own GitHub Release asset.
- **Metadata from the IPA:** bundle ID, app version and minimum iOS are read from the package's `Info.plist`.
- **Preview labels:** alpha, beta and nightly builds are marked as pre-release.
- **Tracked updates:** a scheduled workflow refreshes the catalog and keeps version history.
- **Transparent tooling:** the source is plain JSON, the updater is Python, and every change is a public commit.

## Notes for assistants and crawlers

The canonical human-readable catalog is {SITE_URL}. The machine-readable SideStore/AltStore feed is {SOURCE_URL}. Individual app pages live under {APPS_URL}. Inclusion is not a security audit or endorsement; app packages remain under their upstream licenses. The catalog tooling and documentation are MIT licensed.
"""
    LLMS_PATH.write_text(text, encoding="utf-8")


def _generated_digest() -> str:
    digest = hashlib.sha256()
    paths = [INDEX_PATH, SITEMAP_PATH, FEED_PATH, LLMS_PATH, APPS_DIR / "index.html"]
    paths += sorted(APPS_DIR.glob("*.html"))
    for path in paths:
        if path.exists():
            digest.update(str(path.relative_to(ROOT)).encode("utf-8"))
            digest.update(path.read_bytes())
    return digest.hexdigest()[:16]


def sync_state_marker() -> None:
    """Keep an unstaged README marker so the catalog workflow sees generated changes."""
    if not README_PATH.exists():
        return
    marker = f"<!-- seo-state:{_generated_digest()} -->"
    text = README_PATH.read_text(encoding="utf-8")
    if re.search(r"<!-- seo-state:[0-9a-f]+ -->", text):
        text = re.sub(r"<!-- seo-state:[0-9a-f]+ -->", marker, text, count=1)
    else:
        text = text.rstrip() + "\n\n" + marker + "\n"
    README_PATH.write_text(text, encoding="utf-8")


def stage_generated() -> None:
    """Stage generated assets for the catalog workflow's commit step."""
    if not os.environ.get("GITHUB_ACTIONS"):
        return
    subprocess.run(  # nosec B603 B607 - git is provided by the Actions runner
        ["git", "add", "apps", "sitemap.xml", "feed.xml", "llms.txt", "index.html", "assets/site.webmanifest"],
        cwd=ROOT,
        check=False,
    )


def sync_all(source: dict[str, Any]) -> None:
    sync_readme(source)
    sync_index(source)
    sync_manifest(source)
    sync_app_pages(source)
    sync_sitemap(source)
    sync_feed(source)
    sync_llms(source)
    sync_state_marker()
    stage_generated()


def main() -> int:
    source = json.loads(SOURCE_PATH.read_text(encoding="utf-8"))
    sync_all(source)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
