# physical-edge-native.github.io

Website of the Physical-Edge Native Architecture (PENA) project: https://physical-edge-native.github.io/

A single static page (index.html), served by GitHub Pages from the main branch. No build step, no custom domain.

## Japanese pages

Every page also has a Japanese version under `ja/` (for example `ja/index.html`). English is canonical: each
Japanese page names the English commit it is based on, in `<meta name="pena-en-base">` and in a line at the bottom.
`python3 tools/check_ja.py` checks that every page has its Japanese version, that both are linked with `hreflang`
and a language switch, that their structure matches, and whether the English page changed since the base commit
(`--strict` makes that an error). It needs only Python 3 and git.

`python3 tools/check_site.py` checks that every page in `sitemap.xml` exists and that `robots.txt` names the sitemap.
Both checks run in CI (`.github/workflows/check.yml`) on every pull request and on `main`.

## License

Licensed under either of

- Apache License, Version 2.0 ([LICENSE-APACHE](LICENSE-APACHE) or <https://www.apache.org/licenses/LICENSE-2.0>)
- MIT license ([LICENSE-MIT](LICENSE-MIT) or <https://opensource.org/licenses/MIT>)

at your option. This covers both the code and the text of this website.

Unless you explicitly state otherwise, any contribution intentionally submitted for inclusion in this work
by you, as defined in the Apache-2.0 license, shall be dual licensed as above, without any additional terms or conditions.
