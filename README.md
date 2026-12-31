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
│   ├── changelog.json                # Notable tier changes & additions
│   └── candidates.json               # Weekly discovery scan results pending review
├── scripts/
│   ├── verify.py                     # Daily 3-tier checker (Python stdlib only)
│   └── discover.py                   # Weekly awesome-list candidate scanner (stdlib only)
└── .github/
    ├── workflows/
    │   ├── daily-check.yml           # Runs 01:30 UTC daily -> updates JSON -> deploys Pages
    │   ├── deploy-pages.yml          # Deploys Pages on push to main
    │   └── weekly-discover.yml       # Scans curated lists weekly -> opens candidate Issue
    └── ISSUE_TEMPLATE/
        ├── submit-resource.yml
        └── report-change.yml
```

## How Automation Works

1. **Checking existing entries (`scripts/verify.py`):**
   - Queries OpenRouter's public `/api/v1/models` to verify live `:free` models and counts.
   - Checks npm registry & GitHub Releases for latest CLI tool versions.
   - Computes normalized text hashes of official pricing/docs pages and opens a `needs-review` GitHub Issue when a tracked page changes or fails two consecutive runs (never falsely flips active badges on a single 403/timeout).
2. **Discovering new free APIs/tools (`scripts/discover.py`):**
   - Weekly scan compares curated community lists (`awesome-free-llm-apis`, `free-ai-apis`, `awesome-cli-coding-agents`) against `data/items.json`.
   - Opens a `new-candidate` Issue for quick human review instead of blindly auto-publishing unverified URLs.

## Local Preview

Because `index.html` fetches `./data/*.json`, serve the folder over HTTP when previewing locally:

```bash
python3 -m http.server 8000
# then open http://localhost:8000
```

## Contributing

- Found a new free AI API or terminal tool? Open a [Submit Resource issue](https://github.com/free-guide/free-guide.github.io/issues/new?template=submit-resource.yml).
- Noticed a quota cut or shutdown? Open a [Report Change issue](https://github.com/free-guide/free-guide.github.io/issues/new?template=report-change.yml).
