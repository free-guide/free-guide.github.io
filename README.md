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
│   ├── discover.py                   # Step 2: scan curated lists for brand-new candidates
│   └── verify.py                     # Step 3: verify all entries & auto-retire persistent 404/410s
└── .github/
    ├── workflows/
    │   └── free-ai-guide.yml         # Single daily 01:30 UTC pipeline (triage -> discover -> verify -> deploy)
    └── ISSUE_TEMPLATE/
        ├── submit-resource.yml
        └── report-change.yml
```

## How Automation Works (1 Single Workflow)

Every morning at **7:00 AM IST (`01:30 UTC`)**, [`.github/workflows/free-ai-guide.yml`](.github/workflows/free-ai-guide.yml) runs four sequential stages (pushes to `main` skip straight to Stage 4 for fast deploys):

1. **Triage open issues (`scripts/triage_issues.py`):** Evaluates open candidate/`[Add]` issues and automatically promotes any structured `[Add]` submission labeled **`approved`** into `data/items.json` + `data/changelog.json`.
2. **Discover new resources (`scripts/discover.py`):** Scans curated free-AI lists (`awesome-free-llm-apis`, `free-ai-apis`, `awesome-cli-coding-agents`) and opens/updates a single `new-candidate` review issue only when new domains appear.
3. **Verify & handle expired entries (`scripts/verify.py`):** Queries OpenRouter's live `:free` catalog, npm/GitHub Releases, and official docs hashes. Entries returning hard `HTTP 404`/`410` for **5 consecutive days** are safely auto-moved to **Changed & Retired** (never on transient `403`/`429`/`503`).
4. **Deploy to GitHub Pages:** Publishes the refreshed site live to https://free-guide.github.io/.

## Local Preview

Because `index.html` fetches `./data/*.json`, serve the folder over HTTP when previewing locally:

```bash
python3 -m http.server 8000
# then open http://localhost:8000
```

## Contributing

- Found a new free AI API or terminal tool? Open a [Submit Resource issue](https://github.com/free-guide/free-guide.github.io/issues/new?template=submit-resource.yml).
- Noticed a quota cut or shutdown? Open a [Report Change issue](https://github.com/free-guide/free-guide.github.io/issues/new?template=report-change.yml).
