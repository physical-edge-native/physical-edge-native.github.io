#!/usr/bin/env python3
"""Check that every English page has a Japanese page under ja/ that is linked
both ways and states the English version it is based on.

English is canonical (pena-meta decisions/2026-11-29-japanese-pages.md). This
script lets a person or the coordinator's nightly run see, without reading the
pages, whether the Japanese pages are complete and whether the English page
has changed since the translation was made.

Usage (from the repository root):

    python3 tools/check_ja.py            # report; exit 1 on a missing or broken link
    python3 tools/check_ja.py --strict   # also exit 1 when a Japanese page is out of date

Only the Python standard library and git are used.
Written by an AI assistant.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://physical-edge-native.github.io/"
# Elements whose counts must match between the two languages.
COUNTED = ("section", "h1", "h2", "h3", "table", "tr", "li", "img", "figure", "svg")


class Page(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.lang = None
        self.meta: dict[str, str] = {}
        self.alternates: dict[str, str] = {}
        self.links: list[tuple[str, str | None]] = []  # (href, hreflang)
        self.counts: Counter[str] = Counter()
        self.ids: list[str] = []
        self.text: list[str] = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "meta" and "name" in a:
            self.meta[a["name"]] = a.get("content") or ""
        if tag == "link" and a.get("rel") == "alternate" and "hreflang" in a:
            self.alternates[a["hreflang"]] = a.get("href") or ""
        if tag == "a" and "href" in a:
            self.links.append((a["href"], a.get("hreflang")))
        if tag in COUNTED:
            self.counts[tag] += 1
        if "id" in a:
            self.ids.append(a["id"])

    def handle_data(self, data):
        self.text.append(data)


def parse(path: Path) -> Page:
    p = Page()
    p.feed(path.read_text(encoding="utf-8"))
    return p


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def url_for(rel: Path) -> str:
    s = rel.as_posix()
    if s.endswith("index.html"):
        s = s[: -len("index.html")]
    return SITE + s


def english_pages() -> list[Path]:
    out = []
    for p in sorted(ROOT.rglob("*.html")):
        rel = p.relative_to(ROOT)
        if rel.parts[0] in ("ja", "tools", "node_modules") or rel.parts[0].startswith("."):
            continue
        out.append(rel)
    return out


def check(strict: bool) -> int:
    errors: list[str] = []
    stale: list[str] = []
    for rel in english_pages():
        ja_rel = Path("ja") / rel
        en_url, ja_url = url_for(rel), url_for(ja_rel)
        print(f"{rel}  <->  {ja_rel}")
        if not (ROOT / ja_rel).exists():
            errors.append(f"{ja_rel}: missing")
            continue
        en, ja = parse(ROOT / rel), parse(ROOT / ja_rel)

        if en.lang != "en":
            errors.append(f"{rel}: <html lang> is {en.lang!r}, expected 'en'")
        if ja.lang != "ja":
            errors.append(f"{ja_rel}: <html lang> is {ja.lang!r}, expected 'ja'")

        want = {"en": en_url, "ja": ja_url, "x-default": en_url}
        for name, page in ((rel, en), (ja_rel, ja)):
            for hl, href in want.items():
                if page.alternates.get(hl) != href:
                    errors.append(f"{name}: hreflang={hl} is {page.alternates.get(hl)!r}, expected {href!r}")
        if not any(hl == "ja" for _, hl in en.links):
            errors.append(f"{rel}: no language switch to Japanese (<a hreflang=\"ja\">)")
        if not any(hl == "en" for _, hl in ja.links):
            errors.append(f"{ja_rel}: no language switch to English (<a hreflang=\"en\">)")

        base = ja.meta.get("pena-en-base", "")
        if not base:
            errors.append(f"{ja_rel}: no <meta name=\"pena-en-base\">")
        elif git("cat-file", "-e", f"{base}^{{commit}}").returncode != 0:
            errors.append(f"{ja_rel}: pena-en-base {base} is not a commit in this repository")
        else:
            if git("merge-base", "--is-ancestor", base, "HEAD").returncode != 0:
                print(f"  WARNING {ja_rel}: pena-en-base {base} is not in the history of HEAD "
                      "(for example after a squash merge); point it to a commit on main")
            if base not in "".join(ja.text):
                errors.append(f"{ja_rel}: the visible base-version line does not name commit {base}")
            diff = git("diff", "--stat", base, "HEAD", "--", rel.as_posix()).stdout.strip()
            work = git("diff", "--stat", "HEAD", "--", rel.as_posix()).stdout.strip()
            if diff or work:
                stale.append(f"{ja_rel}: {rel} changed since {base}\n    " + (diff or work).replace("\n", "\n    "))
            else:
                print(f"  up to date with {base}")

        for tag in COUNTED:
            if en.counts[tag] != ja.counts[tag]:
                errors.append(f"{ja_rel}: {tag} count {ja.counts[tag]} differs from English {en.counts[tag]}")
        missing_ids = [i for i in en.ids if i not in set(ja.ids)]
        if missing_ids:
            errors.append(f"{ja_rel}: ids missing from the Japanese page: {', '.join(missing_ids)}")

    for ja_page in sorted((ROOT / "ja").rglob("*.html")) if (ROOT / "ja").exists() else []:
        rel = ja_page.relative_to(ROOT / "ja")
        if not (ROOT / rel).exists():
            errors.append(f"ja/{rel}: no English page {rel}")

    for s in stale:
        print("OUT OF DATE " + s)
    for e in errors:
        print("ERROR " + e)
    print(f"{len(errors)} error(s), {len(stale)} out-of-date page(s)")
    return 1 if errors or (strict and stale) else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--strict", action="store_true", help="exit 1 when a Japanese page is out of date")
    sys.exit(check(ap.parse_args().strict))
