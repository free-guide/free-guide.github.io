#!/usr/bin/env python3
"""Daily GitHub Issue triage & safe auto-promotion for Free AI Guide (stdlib only).

Runs every morning BEFORE scripts/verify.py and GitHub Pages deploy:
  1. Fetches open issues from the repository via GitHub REST API.
  2. Parses structured [Add] submissions and weekly `new-candidate` lists.
  3. Checks duplicates, obvious non-free/wrapper/doc noise, live HTTP status,
     and basic free-tier keywords on each candidate URL.
  4. If a structured [Add] issue carries the `approved` label and validates
     cleanly, promotes it straight into data/items.json + data/changelog.json,
     comments with confirmation, and closes the issue so the deploy step
     publishes it live the same morning.
  5. Writes data/issue-triage.json and a markdown report for review.

Licensing note: Reviewers must verify official provider Terms of Service and
use original descriptions (do not copy README/pricing prose from third-party
or unlicensed repositories). See NOTICE.md and CONTRIBUTING.md.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
ITEMS_PATH = DATA_DIR / "items.json"
CHANGELOG_PATH = DATA_DIR / "changelog.json"
TRIAGE_PATH = DATA_DIR / "issue-triage.json"

USER_AGENT = "Free-AI-Guide-Triage/1.0 (+https://github.com/free-guide/free-guide.github.io)"
IST = timezone(timedelta(hours=5, minutes=30))
TIMEOUT = 12
BOT_MARKER = "<!-- free-ai-guide-daily-triage:"

NOISY_LABELS = {
    "pricing", "registration faq", "billing docs", "models page",
    "free models page", "docs", "available regions", "codeberg",
}
NOISY_DOMAINS = {
    "codeberg.org", "bigmodel.cn", "google.dev", "aws.amazon.com",
}
FREE_SIGNALS = [
    "free tier", "free plan", "no credit card", "no card required",
    "free credits", "free forever", "open source", "open-source",
    "$0/month", "$0/mo", "₹100", "apache 2.0", "mit license", "free to start",
    "free api", "without a key", "no sign-up", "runs offline", "100% offline",
]
PAID_SIGNALS = [
    "no longer free", "paid only", "enterprise only", "contact sales only",
    "card required", "credit card required",
]

BULLET_RE = re.compile(
    r"^\s*-\s+\*\*(?P<name>[^*]+)\*\*\s*\(`?(?P<domain>[^`)]+)`?\)\s*[—-]\s*(?P<url>https://\S+)",
    re.MULTILINE,
)


class TextStripper(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._skip = False
        self._parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() in {"script", "style", "noscript", "svg"}:
            self._skip = True

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in {"script", "style", "noscript", "svg"}:
            self._skip = False

    def handle_data(self, data: str) -> None:
        if not self._skip and data.strip():
            self._parts.append(data.strip())

    def text(self) -> str:
        return re.sub(r"\s+", " ", " ".join(self._parts)).lower()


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


def slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug[:40] or "entry"


def gh_request(method: str, path: str, repo: str, token: str | None, payload: dict | None = None):
    url = f"https://api.github.com/repos/{repo}{path}"
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/vnd.github+json",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    if data:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        raw = resp.read().decode("utf-8", errors="replace")
        return json.loads(raw) if raw else None


def probe_url(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 " + USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            raw = resp.read(250_000).decode("utf-8", errors="replace")
            stripper = TextStripper()
            try:
                stripper.feed(raw)
                txt = stripper.text()
            except Exception:
                txt = re.sub(r"<[^>]+>", " ", raw).lower()
            free_hits = [k for k in FREE_SIGNALS if k in txt]
            paid_hits = [k for k in PAID_SIGNALS if k in txt]
            return {
                "httpStatus": resp.status,
                "freeHits": free_hits[:4],
                "paidHits": paid_hits[:3],
                "error": None,
            }
    except urllib.error.HTTPError as err:
        return {"httpStatus": err.code, "freeHits": [], "paidHits": [], "error": f"HTTP {err.code}"}
    except Exception as exc:
        return {"httpStatus": 0, "freeHits": [], "paidHits": [], "error": type(exc).__name__}


def parse_form_submission(body: str) -> dict | None:
    """Parse GitHub Issue Form markdown sections generated by submit-resource.yml."""
    if "### Resource Type" not in body or "### Provider / Tool Name" not in body:
        return None
    sections: dict[str, str] = {}
    current = None
    buf: list[str] = []
    for line in body.splitlines():
        if line.startswith("### "):
            if current is not None:
                sections[current] = "\n".join(buf).strip()
            current = line[4:].strip().lower()
            buf = []
        elif current is not None:
            buf.append(line)
    if current is not None:
        sections[current] = "\n".join(buf).strip()

    name = sections.get("provider / tool name", "").strip()
    url = sections.get("official signup / api key / install url", "").strip()
    docs = sections.get("official pricing / free limits docs url", "").strip() or url
    if not name or not url.startswith("https://"):
        return None

    kind_raw = sections.get("resource type", "").lower()
    kind = "terminal" if "terminal" in kind_raw or "cli" in kind_raw else "api"
    mods_raw = sections.get("modalities / capabilities", "").lower()
    modalities = []
    for key, tag in [
        ("text", "text"), ("llm", "text"), ("coding", "coding-agent" if kind == "terminal" else "coding"),
        ("image", "image"), ("audio", "audio"), ("stt", "audio"), ("tts", "audio"),
        ("indic", "indic"), ("translation", "indic"), ("search", "search"),
        ("ocr", "ocr"), ("embed", "embeddings"), ("video", "video"), ("local", "local"),
    ]:
        if key in mods_raw and tag not in modalities:
            modalities.append(tag)
    if not modalities:
        modalities = ["coding-agent"] if kind == "terminal" else ["text"]

    card_raw = sections.get("credit card required?", "").lower()
    no_card = card_raw != "yes"
    details = sections.get("free tier limits & catch", "").strip() or "Verify current limits in official docs."
    return {
        "name": name,
        "url": url,
        "docsUrl": docs,
        "kind": kind,
        "modalities": modalities,
        "noCard": no_card,
        "details": details[:280],
        "source": "form",
    }


def parse_candidates_from_issue(issue: dict) -> list[dict]:
    body = issue.get("body") or ""
    form = parse_form_submission(body)
    if form:
        return [form]
    results = []
    for m in BULLET_RE.finditer(body):
        results.append({
            "name": m.group("name").strip(),
            "domain": m.group("domain").strip().lower(),
            "url": m.group("url").rstrip(".,)"),
            "docsUrl": m.group("url").rstrip(".,)"),
            "kind": "api",
            "modalities": ["text"],
            "noCard": True,
            "details": "",
            "source": "discovery",
        })
    return results


def build_item_from_form(cand: dict, today_iso: str) -> dict:
    item_id = slugify(cand["name"])
    base = {
        "id": item_id,
        "kind": cand["kind"],
        "name": cand["name"],
        "modalities": cand["modalities"],
        "badges": ["Community Added"],
        "status": "verified",
        "flags": {
            "noCard": cand["noCard"],
            "recurring": True,
            "indic": "indic" in cand["modalities"],
            "openaiCompat": False,
            "noTraining": False,
            "openSource": cand["kind"] == "terminal",
        },
        "desc": cand["details"],
        "models": ["See official docs"],
        "primaryUrl": cand["url"],
        "docsUrl": cand["docsUrl"],
        "checkMethod": "Docs Diff",
        "lastVerified": today_iso,
        "steps": [
            f"Visit <a href=\"{cand['url']}\" target=\"_blank\" rel=\"noopener noreferrer\">{cand['name']}</a>.",
            "Review current free-tier limits in the official docs before integrating.",
        ],
        "gotcha": "Community-submitted and approved — always verify current limits in the official console.",
        "primaryLabel": "Install" if cand["kind"] == "terminal" else "cURL",
        "secondaryLabel": "Run" if cand["kind"] == "terminal" else "Python",
        "primaryCode": f"# Official setup guide: {cand['docsUrl']}",
        "secondaryCode": f"# Official docs: {cand['docsUrl']}",
        "verify": {"type": "docs_watch", "docsUrl": cand["docsUrl"]},
        "consecutiveFailures": 0,
        "latestVersion": None,
    }
    if cand["kind"] == "terminal":
        base.update({
            "installCmd": f"See {cand['url']}",
            "runCmd": "",
            "freeMode": cand["details"][:80],
            "surface": "Terminal CLI",
            "authNeed": "Check official docs",
            "license": "Check repository",
        })
    else:
        base.update({
            "quota": cand["details"][:90],
            "trainingPolicy": "Check provider terms",
        })
    return base


def classify_candidate(cand: dict, known_domains: set[str], known_names: set[str], probe: bool) -> dict:
    name_low = cand["name"].strip().lower()
    dom = root_domain(cand["url"])
    host = urllib.parse.urlparse(cand["url"]).netloc.lower().removeprefix("www.")
    url_low = cand["url"].lower()

    if dom in known_domains or name_low in known_names:
        return {"verdict": "already-listed", "reason": f"Already tracked in data/items.json ({dom})", "domain": dom}
    if (
        name_low in NOISY_LABELS
        or dom in NOISY_DOMAINS
        or host in NOISY_DOMAINS
        or url_low.endswith(".md")
        or "/faq/" in url_low
    ):
        return {"verdict": "skip", "reason": "Ambiguous label, FAQ/docs link, or non-API/card-gated host", "domain": dom}

    if not probe:
        return {"verdict": "needs-check", "reason": "Skipped live HTTP probe (dry-run)", "domain": dom}

    res = probe_url(cand["url"])
    if res["httpStatus"] == 200:
        if res["freeHits"] and not res["paidHits"]:
            return {
                "verdict": "ready-to-review",
                "reason": f"HTTP 200 · free signals: {', '.join(res['freeHits'])}",
                "domain": dom,
            }
        if res["paidHits"] and not res["freeHits"]:
            return {
                "verdict": "skip",
                "reason": f"HTTP 200 · paid/card signals: {', '.join(res['paidHits'])}",
                "domain": dom,
            }
        return {
            "verdict": "needs-check",
            "reason": "HTTP 200 · unclear free tier (manual check needed)",
            "domain": dom,
        }
    if res["httpStatus"] in {403, 429, 503}:
        return {"verdict": "needs-check", "reason": f"Bot-limited ({res['error']}); verify manually", "domain": dom}
    return {"verdict": "skip", "reason": f"Unreachable ({res['error']})", "domain": dom}


def format_issue_comment(issue_num: int, results: list[dict], today_iso: str) -> str:
    ready = [r for r in results if r["verdict"] == "ready-to-review"]
    listed = [r for r in results if r["verdict"] == "already-listed"]
    check = [r for r in results if r["verdict"] == "needs-check"]
    skip = [r for r in results if r["verdict"] == "skip"]

    digest = hashlib.sha256(json.dumps(results, sort_keys=True).encode("utf-8")).hexdigest()[:10]
    lines = [
        f"{BOT_MARKER}{digest} -->",
        f"### Daily Pre-Refresh Issue Triage ({today_iso})",
        "",
        f"Checked **{len(results)}** candidate(s) before today's refresh: "
        f"**{len(ready)} ready to review**, **{len(check)} unclear**, "
        f"**{len(listed)} already listed**, **{len(skip)} skip**.",
        "",
    ]
    if ready:
        lines.append("#### Likely Free — Ready to Review (add label `approved` on `[Add]` issues to auto-publish)")
        for r in ready:
            lines.append(f"- **{r['name']}** (`{r['domain']}`) — {r['url']} · _{r['reason']}_")
        lines.append("")
    if listed:
        lines.append("#### Already Listed in `data/items.json`")
        for r in listed:
            lines.append(f"- **{r['name']}** (`{r['domain']}`) — {r['reason']}")
        lines.append("")
    if check:
        lines.append("#### Needs Manual Check (Ambiguous / Rate-Limited)")
        for r in check:
            lines.append(f"- **{r['name']}** (`{r['domain']}`) — {r['reason']}")
        lines.append("")
    if skip:
        lines.append("#### Skip (Broken / Not Free / Ambiguous Link)")
        for r in skip:
            lines.append(f"- **{r['name']}** (`{r['domain']}`) — {r['reason']}")
    lines.extend([
        "",
        "---",
        "> **Reminder:** Verify official pricing, license, and Terms of Service before adding any entry, and write descriptions in your own words (see [NOTICE.md](https://github.com/free-guide/free-guide.github.io/blob/main/NOTICE.md) & [CONTRIBUTING.md](https://github.com/free-guide/free-guide.github.io/blob/main/CONTRIBUTING.md)).",
    ])
    return "\n".join(lines).strip() + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Triage open Free AI Guide issues before daily refresh.")
    ap.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", "free-guide/free-guide.github.io"))
    ap.add_argument("--post-comments", action="store_true", help="Post triage comments and auto-promote approved [Add] issues.")
    ap.add_argument("--no-probe", action="store_true", help="Skip live HTTP checks (fast offline mode).")
    ap.add_argument("--report", type=Path, help="Optional path to write markdown summary.")
    args = ap.parse_args()

    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    now_utc = datetime.now(timezone.utc)
    today_iso = now_utc.astimezone(IST).strftime("%Y-%m-%d")

    items = json.loads(ITEMS_PATH.read_text(encoding="utf-8"))
    changelog = json.loads(CHANGELOG_PATH.read_text(encoding="utf-8")) if CHANGELOG_PATH.exists() else []

    known_domains = set()
    known_names = set()
    for it in items:
        known_names.add(it["name"].strip().lower())
        for key in ("primaryUrl", "docsUrl", "extraUrl"):
            if it.get(key):
                d = root_domain(it[key])
                if d and d != "github.com":
                    known_domains.add(d)

    try:
        issues = gh_request("GET", "/issues?state=open&per_page=50", args.repo, token) or []
    except Exception as exc:
        print(f"Could not fetch open issues from {args.repo}: {exc}", file=sys.stderr)
        return 0  # Fail soft so daily verify/deploy never breaks

    open_issues = [i for i in issues if "pull_request" not in i]
    triage_records = []
    promoted = []

    for issue in open_issues:
        num = issue["number"]
        title = issue.get("title", "")
        labels = {lb["name"].lower() for lb in issue.get("labels", [])}
        # Only triage candidate/submission issues
        if not (labels & {"new-candidate", "approved"} or title.lower().startswith("[add]")):
            continue

        cands = parse_candidates_from_issue(issue)
        if not cands:
            continue

        # Safe auto-promotion path for explicitly approved [Add] form submissions
        if "approved" in labels and len(cands) == 1 and cands[0]["source"] == "form":
            cand = cands[0]
            dom = root_domain(cand["url"])
            new_id = slugify(cand["name"])
            if dom not in known_domains and new_id not in {x["id"] for x in items}:
                new_item = build_item_from_form(cand, today_iso)
                items.append(new_item)
                known_domains.add(dom)
                known_names.add(cand["name"].strip().lower())
                changelog.insert(0, {
                    "date": today_iso,
                    "title": f"Added {cand['name']} (from Issue #{num})",
                    "detail": cand["details"],
                })
                promoted.append({"issue": num, "name": cand["name"], "id": new_id})
                if args.post_comments and token:
                    try:
                        gh_request("POST", f"/issues/{num}/comments", args.repo, token, {
                            "body": f"Promoted **{cand['name']}** (`{new_id}`) into `data/items.json` and `data/changelog.json`. Today's refresh will publish it live on https://free-guide.github.io/."
                        })
                        gh_request("PATCH", f"/issues/{num}", args.repo, token, {"state": "closed", "state_reason": "completed"})
                    except Exception as exc:
                        print(f"Warning: could not update issue #{num}: {exc}", file=sys.stderr)
                continue

        # Otherwise classify all candidates in the issue
        results = []
        for cand in cands:
            res = classify_candidate(cand, known_domains, known_names, probe=not args.no_probe)
            results.append({"name": cand["name"], "url": cand["url"], **res})

        comment_body = format_issue_comment(num, results, today_iso)
        digest_match = re.search(r"free-ai-guide-daily-triage:([a-f0-9]+)", comment_body)
        digest = digest_match.group(1) if digest_match else ""

        triage_records.append({
            "issue": num,
            "title": title,
            "url": issue.get("html_url"),
            "digest": digest,
            "counts": {
                "ready": sum(1 for r in results if r["verdict"] == "ready-to-review"),
                "check": sum(1 for r in results if r["verdict"] == "needs-check"),
                "alreadyListed": sum(1 for r in results if r["verdict"] == "already-listed"),
                "skip": sum(1 for r in results if r["verdict"] == "skip"),
            },
            "results": results,
        })

        if args.post_comments and token:
            try:
                existing = gh_request("GET", f"/issues/{num}/comments?per_page=30", args.repo, token) or []
                already_posted = any(f"{BOT_MARKER}{digest}" in (c.get("body") or "") for c in existing)
                if not already_posted:
                    gh_request("POST", f"/issues/{num}/comments", args.repo, token, {"body": comment_body})
            except Exception as exc:
                print(f"Warning: could not post triage comment on issue #{num}: {exc}", file=sys.stderr)

    if promoted:
        ITEMS_PATH.write_text(json.dumps(items, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        CHANGELOG_PATH.write_text(json.dumps(changelog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    triage_out = {
        "lastRunUtc": now_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "repo": args.repo,
        "promotedCount": len(promoted),
        "promoted": promoted,
        "openCandidateIssues": len(triage_records),
        "issues": triage_records,
    }
    TRIAGE_PATH.write_text(json.dumps(triage_out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    lines = [
        f"## Daily Issue Triage — {today_iso}",
        "",
        f"- **Open candidate/submission issues checked:** {len(triage_records)}",
        f"- **Auto-promoted (`approved` label):** {len(promoted)}",
        "",
    ]
    for p in promoted:
        lines.append(f"- Promoted **{p['name']}** from Issue #{p['issue']}")
    for rec in triage_records:
        c = rec["counts"]
        lines.append(
            f"- Issue **#{rec['issue']}** ({rec['title']}): "
            f"{c['ready']} ready, {c['check']} unclear, {c['alreadyListed']} already listed, {c['skip']} skip"
        )
    summary = "\n".join(lines) + "\n"
    if args.report:
        args.report.write_text(summary, encoding="utf-8")
    step_summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if step_summary:
        with open(step_summary, "a", encoding="utf-8") as fh:
            fh.write(summary)
    print(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
