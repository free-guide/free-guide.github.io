#!/usr/bin/env python3
"""Daily candidate discovery script for Free AI Guide (Python stdlib only).

Scans maintained community awesome-lists for public URLs not yet tracked in
data/items.json and saves candidates to data/candidates.json so the owner can
quickly review and promote legitimate free AI APIs/CLI tools via Issue/PR.

Licensing note: Upstream watchlists carry different licenses (including repos
with no license file / all rights reserved by default). This script extracts
only factual public URLs and short anchor labels — never README prose, tables,
or code — and never auto-publishes unverified third-party links. See NOTICE.md.
"""

from __future__ import annotations

import argparse
import json
import re
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ITEMS_PATH = ROOT / "data" / "items.json"
CANDIDATES_PATH = ROOT / "data" / "candidates.json"

USER_AGENT = "Free-AI-Guide-Discover/1.0 (+https://github.com/free-guide/free-guide.github.io)"
WATCHLISTS = [
    ("awesome-free-llm-apis", "https://raw.githubusercontent.com/mnfst/awesome-free-llm-apis/main/README.md"),
    ("free-ai-apis", "https://raw.githubusercontent.com/OuterSpacee/free-ai-apis/main/README.md"),
    ("awesome-cli-coding-agents", "https://raw.githubusercontent.com/bradAGI/awesome-cli-coding-agents/main/README.md"),
]

IGNORED_DOMAINS = {
    "github.com", "githubusercontent.com", "codeberg.org", "img.shields.io",
    "shields.io", "badge.fury.io", "awesome.re", "arxiv.org", "twitter.com",
    "x.com", "discord.gg", "discord.com", "youtube.com", "youtu.be",
    "reddit.com", "linkedin.com", "medium.com", "wikipedia.org",
    "opensource.org", "creativecommons.org", "star-history.com",
    "bigmodel.cn", "google.dev",
}

NOISE_LABELS = {
    "pricing", "registration faq", "billing docs", "models page",
    "free models page", "docs", "available regions", "codeberg",
    "free use", "free plan page",
}

LINK_RE = re.compile(r"(?<!\!)\[([^\]]{2,60})\]\((https://[^)\s]+)\)")


def fetch_text(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            if resp.status == 200:
                return resp.read(1_000_000).decode("utf-8", errors="replace")
    except Exception:
        pass
    return ""


def root_domain(url: str) -> str:
    host = urllib.parse.urlparse(url).netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    parts = host.split(".")
    if len(parts) >= 3 and parts[-2] in {"co", "org", "ac", "gov", "com"} and len(parts[-1]) == 2:
        return ".".join(parts[-3:])
    if len(parts) >= 2:
        return ".".join(parts[-2:])
    return host


def main() -> int:
    ap = argparse.ArgumentParser(description="Discover new free AI API/CLI candidates.")
    ap.add_argument("--report", type=Path, help="Optional markdown report output path.")
    args = ap.parse_args()

    items = json.loads(ITEMS_PATH.read_text(encoding="utf-8"))
    known_domains = set()
    for it in items:
        for key in ("primaryUrl", "docsUrl", "extraUrl"):
            if it.get(key):
                d = root_domain(it[key])
                if d and d != "github.com":
                    known_domains.add(d)

    seen_new: dict[str, dict] = {}
    for source_name, url in WATCHLISTS:
        md = fetch_text(url)
        if not md:
            continue
        for label, link in LINK_RE.findall(md):
            clean_label = label.strip()
            low_link = link.lower()
            if low_link.endswith((".svg", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".md")):
                continue
            if "/faq/" in low_link or "/available-regions" in low_link or clean_label.lower() in NOISE_LABELS:
                continue
            dom = root_domain(link)
            if not dom or dom in IGNORED_DOMAINS or dom in known_domains:
                continue
            if dom not in seen_new:
                seen_new[dom] = {
                    "name": clean_label,
                    "url": link.strip(),
                    "domain": dom,
                    "source": source_name,
                }

    candidates = sorted(seen_new.values(), key=lambda x: x["domain"])[:40]
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    payload = {"lastScanned": now, "count": len(candidates), "candidates": candidates}
    CANDIDATES_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    lines = [
        f"## Daily Discovery Scan — {now[:10]}",
        "",
        f"Found **{len(candidates)}** candidate domains not yet listed in `data/items.json` (showing up to 25):",
        "",
    ]
    for c in candidates[:25]:
        lines.append(f"- **{c['name']}** (`{c['domain']}`) — {c['url']} _(via `{c['source']}`)_")
    if not candidates:
        lines.append("- No new candidates found (or watchlists were temporarily unreachable).")
    lines.extend([
        "",
        "---",
        "> **Attribution & Licensing Notice:** Public URLs only are extracted from upstream watchlists (`mnfst/awesome-free-llm-apis` [CC0-1.0], `OuterSpacee/free-ai-apis` [CC0-1.0], `bradAGI/awesome-cli-coding-agents` [no license file — all rights reserved by default]). Do not copy README prose or tables. Always verify official pricing, Terms of Service, and licenses before adding an entry. See [NOTICE.md](https://github.com/free-guide/free-guide.github.io/blob/main/NOTICE.md).",
    ])
    report = "\n".join(lines) + "\n"
    if args.report:
        args.report.write_text(report, encoding="utf-8")
    print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
