#!/usr/bin/env python3
"""Check sitemap.xml and robots.txt (standard library only).

Every <loc> in sitemap.xml must point to a page in this repository, and
robots.txt must name the sitemap. Exit 1 on a problem.
Written by an AI assistant.
"""
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://physical-edge-native.github.io/"
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9", "x": "http://www.w3.org/1999/xhtml"}


def page_for(url: str) -> Path:
    rel = url[len(SITE):]
    return ROOT / (rel + "index.html" if rel == "" or rel.endswith("/") else rel)


def main() -> int:
    errors = []
    try:
        tree = ET.parse(ROOT / "sitemap.xml")
    except (OSError, ET.ParseError) as e:
        print(f"ERROR sitemap.xml: {e}")
        return 1
    urls = [u.text.strip() for u in tree.getroot().findall("s:url/s:loc", NS)]
    alts = [a.get("href") for a in tree.getroot().findall("s:url/x:link", NS)]
    for url in urls + alts:
        if not url.startswith(SITE):
            errors.append(f"sitemap.xml: {url} is not under {SITE}")
        elif not page_for(url).exists():
            errors.append(f"sitemap.xml: {url} has no page {page_for(url).relative_to(ROOT)}")
    robots = (ROOT / "robots.txt").read_text(encoding="utf-8") if (ROOT / "robots.txt").exists() else ""
    if f"Sitemap: {SITE}sitemap.xml" not in robots:
        errors.append("robots.txt does not name the sitemap")
    for e in errors:
        print("ERROR " + e)
    print(f"sitemap.xml: {len(urls)} page(s); {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
