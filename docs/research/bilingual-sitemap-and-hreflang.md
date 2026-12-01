# Sitemap and hreflang for a site in English and Japanese

Notes for #24 (titles, descriptions, sitemap) and #27 (Japanese pages). Written by an AI assistant on 2026-12-01
from Google Search Central documentation; check the linked pages before relying on a detail.

## What the two issues need together

- #27 adds `ja/index.html` next to `index.html`, linked with `<link rel="alternate" hreflang=...>` in both heads
  (en, ja, x-default → the English page). This is already done on the branch of PR #30.
- #24 adds `sitemap.xml` and `robots.txt`. #27 says the sitemap lists both languages.

## Points from the documentation

1. **hreflang can be given in the HTML head, in HTTP headers, or in the sitemap.** One method is enough; using
   two is allowed but they must agree. Source: "Tell Google about localized versions of your page",
   <https://developers.google.com/search/docs/specialty/international/localized-versions>.
2. **Links must go both ways.** If page A names B as an alternate, B must name A; otherwise the annotation may be
   ignored. Each page also lists itself. The check in `tools/check_ja.py` (PR #30) already tests this for the head.
3. **`x-default`** names the page for readers whose language matches none of the others. Here it is the English
   page, which is also the canonical language (pena-meta `decisions/2026-11-29-japanese-pages.md`).
4. **In a sitemap**, each `<url>` lists every language version with `<xhtml:link rel="alternate" hreflang="..."
   href="..."/>`, including itself, and the `urlset` declares `xmlns:xhtml="http://www.w3.org/1999/xhtml"`.
   Sitemaps in general: <https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap>.
5. **Language codes** are ISO 639-1 (`en`, `ja`); a region (`ja-JP`) is optional and not needed here.
6. **Canonical URLs**: each language page should be its own canonical (`/ja/` must not declare `/` as canonical),
   or the Japanese page can drop out of results.

## Draft for the pull request of #24 (after the maintainer confirms the wording)

Because the heads already carry hreflang, the sitemap can stay simple; adding the alternates there as well is
harmless and makes the pair visible in one file:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
        xmlns:xhtml="http://www.w3.org/1999/xhtml">
  <url>
    <loc>https://physical-edge-native.github.io/</loc>
    <xhtml:link rel="alternate" hreflang="en" href="https://physical-edge-native.github.io/"/>
    <xhtml:link rel="alternate" hreflang="ja" href="https://physical-edge-native.github.io/ja/"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="https://physical-edge-native.github.io/"/>
  </url>
  <url>
    <loc>https://physical-edge-native.github.io/ja/</loc>
    <xhtml:link rel="alternate" hreflang="en" href="https://physical-edge-native.github.io/"/>
    <xhtml:link rel="alternate" hreflang="ja" href="https://physical-edge-native.github.io/ja/"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="https://physical-edge-native.github.io/"/>
  </url>
</urlset>
```

`robots.txt`:

```
User-agent: *
Allow: /
Sitemap: https://physical-edge-native.github.io/sitemap.xml
```

## Order of work

- If #24 is merged before #30, its sitemap lists only `/`; #30 (or a follow-up) adds `/ja/`.
- If #30 is merged first, #24 uses the draft above.
- Open Graph for the Japanese page: `og:locale` `ja_JP` with `og:locale:alternate` `en_US` (and the reverse on
  the English page), using the Japanese title and description confirmed in #24/#27.
