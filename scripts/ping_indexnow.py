#!/usr/bin/env python3
"""Submit the generated sitemap URLs to IndexNow after a catalog update."""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
SITEMAP_PATH = ROOT / "sitemap.xml"
ENDPOINT = "https://api.indexnow.org/indexnow"
DEFAULT_SITE = "https://kb01111.github.io/Sideload-Sources/"
USER_AGENT = "Sideload-Sources-indexnow/1.0"


def find_key() -> tuple[str, Path]:
    env_key = os.environ.get("INDEXNOW_KEY", "").strip().lower()
    if env_key:
        if not re.fullmatch(r"[0-9a-f]{32}", env_key):
            raise SystemExit("INDEXNOW_KEY must be a 32-character hexadecimal key")
        path = ROOT / f"{env_key}.txt"
        if not path.exists():
            raise SystemExit(f"IndexNow key file is missing: {path.name}")
        if path.read_text(encoding="utf-8").strip().lower() != env_key:
            raise SystemExit(f"{path.name} must contain its own key")
        return env_key, path
    candidates = sorted(
        path for path in ROOT.glob("*.txt") if re.fullmatch(r"[0-9a-fA-F]{32}\.txt", path.name)
    )
    if not candidates:
        raise SystemExit("No 32-character IndexNow key file found in the repository root")
    path = candidates[0]
    key = path.stem.lower()
    if path.read_text(encoding="utf-8").strip().lower() != key:
        raise SystemExit(f"{path.name} must contain its own key")
    return key, path


def sitemap_urls() -> list[str]:
    try:
        text = SITEMAP_PATH.read_text(encoding="utf-8")
    except OSError as exc:
        raise SystemExit(f"Could not read {SITEMAP_PATH.name}: {exc}") from exc
    urls = re.findall(r"<loc>\s*(https://[^<\s]+)\s*</loc>", text)
    return list(dict.fromkeys(urls))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", default=DEFAULT_SITE, help="Canonical site URL")
    parser.add_argument("--dry-run", action="store_true", help="Print the request without sending it")
    args = parser.parse_args()

    site = args.site if args.site.endswith("/") else f"{args.site}/"
    key, key_path = find_key()
    urls = sitemap_urls()
    host = urlparse(site).netloc
    urls = [url for url in urls if urlparse(url).netloc == host]
    if not urls:
        print(f"IndexNow: no sitemap URLs match {host}; nothing to submit.")
        return 0
    if len(urls) > 10000:
        print(f"IndexNow: truncating {len(urls)} URLs to the 10,000 URL limit.")
        urls = urls[:10000]

    payload = {
        "host": host,
        "key": key,
        "keyLocation": f"{site}{key_path.name}",
        "urlList": urls,
    }
    if args.dry_run:
        print(json.dumps(payload, indent=2))
        return 0

    request = urllib.request.Request(
        ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json; charset=utf-8",
            "User-Agent": USER_AGENT,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read().decode("utf-8", "replace").strip()
            print(f"IndexNow: HTTP {response.status} for {len(urls)} URL(s). {body[:300]}".rstrip())
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace").strip()
        print(f"WARNING: IndexNow returned HTTP {exc.code}: {body[:500]}", file=sys.stderr)
    except Exception as exc:  # noqa: BLE001 - a ping failure must not break the catalog job
        print(f"WARNING: IndexNow request failed: {exc}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
