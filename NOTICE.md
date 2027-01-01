# Third-Party Attribution & Licensing Notice

Free AI Guide is licensed under the [MIT License](LICENSE). That license covers **only the original code, layout, scripts, and original descriptions** in this repository. It does **not** grant rights over any third-party websites, repositories, APIs, documentation, logos, or trademarks referenced here.

## Upstream Discovery Watchlists

`scripts/discover.py` reads public README link lists **only** from `CC0-1.0` (public domain dedication) community repositories to surface candidate public URLs for human review. No README prose, formatting, descriptions, or code from those repositories is copied into `data/items.json` or published on the live site.

| Repository | Verified License (as of 2026-12-31) | Status | Licensing / Caution Note |
|---|---|---|---|
| [`mnfst/awesome-free-llm-apis`](https://github.com/mnfst/awesome-free-llm-apis) | `CC0-1.0` (Public Domain Dedication) | Active watchlist | Public domain dedication; attribution still provided out of courtesy. |
| [`OuterSpacee/free-ai-apis`](https://github.com/OuterSpacee/free-ai-apis) | `CC0-1.0` (Public Domain Dedication — GitHub detects `NOASSERTION` due to concise `LICENSE` file text) | Active watchlist | Public domain dedication; we only extract public URLs. |
| [`punkpeye/awesome-mcp-servers`](https://github.com/punkpeye/awesome-mcp-servers) | `MIT` | Listed MCP reference | Referenced directly as a linked directory; no README prose copied. |
| [`wong2/awesome-mcp-servers`](https://github.com/wong2/awesome-mcp-servers) | `MIT` | Listed MCP reference | Referenced directly as a linked directory; no README prose copied. |

## Provider APIs, Tools & Trademarks

- All product names, service names, package names, and trademarks mentioned in `data/items.json` and on https://free-guide.github.io/ belong to their respective owners.
- Listing a provider or tool does **not** imply endorsement, sponsorship, partnership, or affiliation.
- Each API and CLI tool is governed by its own **Terms of Service**, **Acceptable Use Policy**, **Privacy Policy**, and **open-source/commercial license**.
- `scripts/verify.py` performs lightweight read-only checks against public endpoints (e.g., OpenRouter's public `/api/v1/models`, npm registry, GitHub Releases API, and public docs pages) strictly to detect availability/version changes and computes only a short SHA-256 hash — it never redistributes third-party page content.

## Takedown, Correction, or Attribution Requests

If you own a listed repository, website, or mark and would like an entry **credited differently, corrected, or removed** (including removing a repository from `scripts/discover.py`), please open an issue at:

https://github.com/free-guide/free-guide.github.io/issues/new

Valid takedown or attribution requests will be honored promptly.
