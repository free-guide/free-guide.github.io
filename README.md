# Free Guide

A daily-verified directory of free developer resources organized into tabs: **AI**, **Hosting**, **Database**, **API**, **Alerting**, **Converters**, **Design & Assets**, **Network**, **MCP**, and **Skills**.

- **Live Site:** https://free-guide.github.io/
- **Daily Check:** Automatically checked every morning at **7:00 AM IST (`01:30 UTC`)**
- **Policy:** Official signup links, docs, and install commands only — no leaked or shared keys.

If it saved you time, **star the repo**!

## What's Inside

Live counts are displayed dynamically on https://free-guide.github.io/ from `data/items.json` and `data/resources.json`.

- **AI** — **Free APIs**, **Terminal & CLI Tools**, **MCP Tools**, and **Changed & Retired** warnings
- **Hosting** — Static & Frontend, Backend / PaaS, and Cloud Always Free VMs (card-required tiers clearly flagged)
- **Database** — SQL / Postgres, NoSQL & Redis caches, and Object Storage / BaaS
- **API** — API clients, localhost tunnels & webhooks, and quick dev utilities
- **Alerting** — Transactional Email APIs, Telegram / Discord / ntfy bots, and uptime / error monitoring
- **Converters** — PDF & docs, image/audio/video tools, and Base64 / JSON / YAML / code encoders
- **Design & Assets** — Open-source icons, free fonts, color palettes, diagrams, and stock media
- **Network** — Globalping, multi-region ping/MTR, DNS propagation, MX/SPF/DMARC, SSL Labs, and HTTP echo tools
- **MCP** — Official reference servers, video-editing/FFmpeg MCPs, browser/web tools, databases, and official SDKs
- **Skills** — Top AI agent skills & rules (`obra/superpowers`, Anthropic, Vercel, Google Stitch, `awesome-cursorrules`, video skills)

## How Automation Works

One workflow ([`.github/workflows/free-ai-guide.yml`](.github/workflows/free-ai-guide.yml)) runs daily at **7:00 AM IST (`01:30 UTC`)**:

1. **Triage (`scripts/triage_issues.py`)** — Checks open candidate/`[Add]` issues and auto-promotes `[Add]` submissions labeled **`approved`**.
2. **Discover (`scripts/discover.py`)** — Scans `CC0-1.0` watchlists for new public URLs and updates 1 review issue only when candidates change.
3. **Verify (`scripts/verify.py`)** — Checks OpenRouter `:free` models, npm/GitHub CLI versions, and docs hashes; auto-retires entries returning `404`/`410` for 5 consecutive days.
4. **Deploy** — Publishes directly to GitHub Pages (pushes to `main` skip steps 1–3 and deploy immediately).

## Upstream Discovery Sources (`CC0-1.0`)

Only public URLs are read for candidate review — no README prose, tables, or code are copied. See [NOTICE.md](NOTICE.md).

- [`mnfst/awesome-free-llm-apis`](https://github.com/mnfst/awesome-free-llm-apis) (`CC0-1.0`)
- [`OuterSpacee/free-ai-apis`](https://github.com/OuterSpacee/free-ai-apis) (`CC0-1.0`)

## Contributing

- Read [ISSUE_GUIDE.md](ISSUE_GUIDE.md) for the exact auto-parseable `[Add]` / `[Change]` format (also available on the site's **Submit Guide** tab).
- Read [CONTRIBUTING.md](CONTRIBUTING.md) before submitting (contributions are licensed under MIT).
- [Submit a Resource](https://github.com/free-guide/free-guide.github.io/issues/new?template=submit-resource.yml) · [Report a Change](https://github.com/free-guide/free-guide.github.io/issues/new?template=report-change.yml)

## Local Preview

```bash
python3 -m http.server 8000
# open http://localhost:8000
```

## License & Disclaimer

Original code, layout, scripts, and descriptions are licensed under the **[MIT License](LICENSE)**. Third-party services, trademarks, and repos remain under their respective licenses — see **[NOTICE.md](NOTICE.md)**.

- Provided **"AS IS"** with no warranty; always verify current limits and Terms of Service directly in each provider's console.
- Not affiliated with or endorsed by any listed provider.
- Need a correction, attribution update, or takedown? [Open an issue](https://github.com/free-guide/free-guide.github.io/issues/new).
