# Free AI Guide

A clean, daily-verified directory of **free-tier AI API keys** and **free terminal / CLI AI tools** — organized by access type and modality (Text, Coding, Image, Audio STT/TTS, Indic & Translation, Search & Web, OCR & Docs, Embeddings/RAG, Video/Multimodal, and Local/Offline).

- **Live Site:** https://free-guide.github.io/
- **Daily Check Schedule:** Every morning at **7:00 AM IST (`01:30 UTC`)** via GitHub Actions
- **Policy:** No shared/leaked keys are ever published — every entry links directly to official signup consoles, pricing docs, or install commands.

## What's Inside (51 Active + 6 Warnings)

- **API Keys Space (37)** — Google AI Studio (Gemini), Sarvam AI, BHASHINI (India / 22 languages), OpenRouter (`:free`), Groq, Cloudflare Workers AI, OVHcloud AI Endpoints, Z.ai (GLM Flash), NVIDIA NIM, OpenAI Moderation, Cohere, Voyage AI (200M free tokens), Jina AI (10M tokens + keyless Reader), Mixedbread, Pinecone, Qdrant Cloud, Tavily, Exa, Firecrawl, Serper, AssemblyAI, ElevenLabs, Deepgram, Cartesia, Speechmatics, Gladia, Unreal Speech, Pollinations.ai, Clipdrop, Leonardo.Ai, Stability AI, Kling AI, LlamaParse, OCR.space, DeepL, LibreTranslate / MyMemory, SambaNova Cloud
- **Terminal & CLI Tools Space (14)** — OpenCode CLI, Gemini CLI, Kilo Code CLI, Cline CLI, Charm Crush, Aider, Goose, `simonw/llm`, Ollama, `llama.cpp`, `whisper.cpp`, Piper TTS, OpenAI Whisper (Local), Surya OCR
- **Changed & Retired Tracker (6)** — Mistral API, Hugging Face Inference Providers, Cerebras (card required), Qwen Code free OAuth tier, Charmbracelet Mods (archived), Brave Search API (card required)

## Architecture

```text
free-guide.github.io/
├── index.html                        # Static UI (loads data/*.json dynamically)
├── data/
│   ├── items.json                    # Source of truth (APIs, CLI tools, retired warnings)
│   ├── status.json                   # Daily verification timestamps, hashes & live counts
│   ├── changelog.json                # Notable tier changes, additions & auto-retirements
│   ├── candidates.json               # Candidate discovery scan results pending review
│   └── issue-triage.json             # Daily open-issue readiness report
├── scripts/
│   ├── triage_issues.py              # Step 1: check open issues & auto-promote approved [Add] items
│   ├── discover.py                   # Step 2: scan curated lists for brand-new candidates (URLs only)
│   └── verify.py                     # Step 3: verify all entries & auto-retire persistent 404/410s
├── .github/
│   ├── workflows/
│   │   └── free-ai-guide.yml         # Single daily 01:30 UTC pipeline (triage -> discover -> verify -> deploy)
│   └── ISSUE_TEMPLATE/
│       ├── submit-resource.yml
│       └── report-change.yml
├── LICENSE                           # MIT License (original code, layout & original text)
├── NOTICE.md                         # Third-party attribution, upstream license statuses & takedown policy
├── CONTRIBUTING.md                   # Contribution rules & MIT licensing agreement
└── ISSUE_GUIDE.md                    # Exact [Add]/[Change] issue format & auto-promotion guide
```

## How Automation Works (1 Single Workflow)

Every morning at **7:00 AM IST (`01:30 UTC`)**, [`.github/workflows/free-ai-guide.yml`](.github/workflows/free-ai-guide.yml) runs four sequential stages (pushes to `main` skip straight to Stage 4 for fast deploys):

1. **Triage open issues (`scripts/triage_issues.py`):** Evaluates open candidate/`[Add]` issues and automatically promotes any structured `[Add]` submission labeled **`approved`** into `data/items.json` + `data/changelog.json`. Reviewers should confirm official provider terms & write original descriptions before approving.
2. **Discover new resources (`scripts/discover.py`):** Reads public URLs only from upstream community watchlists (see **Upstream Sources & Licensing Notices** below) and opens/updates a single `new-candidate` review issue only when new domains appear. Nothing is auto-published from these lists.
3. **Verify & handle expired entries (`scripts/verify.py`):** Queries OpenRouter's live `:free` catalog, npm/GitHub Releases, and official docs hashes (no third-party page content is redistributed). Entries returning hard `HTTP 404`/`410` for **5 consecutive days** are safely auto-moved to **Changed & Retired** (never on transient `403`/`429`/`503`).
4. **Deploy to GitHub Pages:** Publishes the refreshed site live to https://free-guide.github.io/.

## Upstream Sources & Licensing Notices

`scripts/discover.py` uses the community repositories below **only to discover candidate public URLs for human review** — it never copies README prose, tables, or code into the live directory.

> **Important licensing note:** Upstream repositories have different licenses (and one has **no license file**, meaning all rights reserved by default). Do **not** copy text, descriptions, or code from those repositories into PRs or issues. See [NOTICE.md](NOTICE.md) for full details.

| Upstream Repository | License Status | How Used |
|---|---|---|
| [`mnfst/awesome-free-llm-apis`](https://github.com/mnfst/awesome-free-llm-apis) | `CC0-1.0` | Public URL discovery only |
| [`OuterSpacee/free-ai-apis`](https://github.com/OuterSpacee/free-ai-apis) | `CC0-1.0` *(text-only `LICENSE`, GitHub shows `NOASSERTION`)* | Public URL discovery only |
| [`bradAGI/awesome-cli-coding-agents`](https://github.com/bradAGI/awesome-cli-coding-agents) | **No license** *(all rights reserved by default)* | Public URL discovery only — **do not copy README text** |

## Local Preview

Because `index.html` fetches `./data/*.json`, serve the folder over HTTP when previewing locally:

```bash
python3 -m http.server 8000
# then open http://localhost:8000
```

## Contributing

Please read [ISSUE_GUIDE.md](ISSUE_GUIDE.md) for the exact copy-ready format and [CONTRIBUTING.md](CONTRIBUTING.md) before submitting (all original contributions are licensed under MIT; no copied text or leaked keys).

- Found a new free AI API or terminal tool? Open a [Submit Resource issue](https://github.com/free-guide/free-guide.github.io/issues/new?template=submit-resource.yml).
- Noticed a quota cut or shutdown? Open a [Report Change issue](https://github.com/free-guide/free-guide.github.io/issues/new?template=report-change.yml).

## License

This repository's original code, site layout, automation scripts, and original descriptions are licensed under the **[MIT License](LICENSE)**. Third-party APIs, tools, documentation, and upstream watchlists remain under their respective licenses — see **[NOTICE.md](NOTICE.md)**.

## Disclaimer & Takedown Policy

- **No warranty ("AS IS"):** Free-tier limits, pricing, rate limits, and availability change frequently without notice. Always verify current terms directly in each provider's official console before relying on any service.
- **No affiliation / Trademarks:** Free AI Guide is an independent community directory and is **not** affiliated with, endorsed by, or sponsored by any listed provider. All product names and trademarks belong to their respective owners.
- **Terms of Service & Privacy:** You are solely responsible for complying with each provider's Terms of Service, Acceptable Use Policy, and data-training/privacy policies when using any listed API or CLI tool.
- **No legal advice:** Nothing in this repository constitutes legal advice.
- **Takedown / Removal / Attribution:** If you own a listed website, repository, or mark and want an entry corrected, re-attributed, or removed (including removal from `scripts/discover.py`), please [open an issue](https://github.com/free-guide/free-guide.github.io/issues/new) and it will be addressed promptly.
