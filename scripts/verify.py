#!/usr/bin/env python3
"""Daily 3-tier verification script for Free AI Guide (Python stdlib only).

Checks:
  1. OpenRouter public /api/v1/models for live zero-cost (:free) models
  2. npm registry & GitHub Releases for latest Terminal/CLI tool versions
  3. Official docs/pricing pages via normalized text SHA-256 hash diffs

Updates data/items.json and data/status.json safely without blindly flipping
active statuses on transient HTTP failures or bot-protection walls. Only short
SHA-256 text hashes are stored (no third-party page content is redistributed).
See NOTICE.md and LICENSE.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
ITEMS_PATH = DATA_DIR / "items.json"
RESOURCES_PATH = DATA_DIR / "resources.json"
STATUS_PATH = DATA_DIR / "status.json"
CHANGELOG_PATH = DATA_DIR / "changelog.json"

USER_AGENT = "Free-AI-Guide-Bot/1.0 (+https://github.com/free-guide/free-guide.github.io)"
IST = timezone(timedelta(hours=5, minutes=30))
TIMEOUT = 15


class VisibleTextExtractor(HTMLParser):
    """Strip scripts, styles, and tags to produce normalized visible text."""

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
        if not self._skip:
            stripped = data.strip()
            if stripped:
                self._parts.append(stripped)

    def get_text(self) -> str:
        joined = " ".join(self._parts)
        return re.sub(r"\s+", " ", joined).strip()


def http_get(url: str, accept: str = "*/*", headers: dict[str, str] | None = None) -> tuple[int, str]:
    req_headers = {"User-Agent": USER_AGENT, "Accept": accept}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers)
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            raw = resp.read(1_500_000)
            charset = resp.headers.get_content_charset() or "utf-8"
            return resp.status, raw.decode(charset, errors="replace")
    except urllib.error.HTTPError as err:
        return err.code, ""
    except Exception:
        return 0, ""


def hash_html_text(html: str) -> str:
    parser = VisibleTextExtractor()
    try:
        parser.feed(html)
        text = parser.get_text()
    except Exception:
        text = re.sub(r"<[^>]+>", " ", html)
        text = re.sub(r"\s+", " ", text).strip()
    # Keep only stable words/symbols up to 20k chars to avoid volatile footer stamps
    snippet = text[:20000]
    return hashlib.sha256(snippet.encode("utf-8", errors="ignore")).hexdigest()[:16]


def check_openrouter() -> dict:
    code, body = http_get("https://openrouter.ai/api/v1/models", accept="application/json")
    if code != 200 or not body:
        return {"ok": False, "httpStatus": code, "freeCount": None, "sample": []}
    try:
        data = json.loads(body).get("data", [])
    except json.JSONDecodeError:
        return {"ok": False, "httpStatus": code, "freeCount": None, "sample": []}

    free_ids: list[str] = []
    for m in data:
        pricing = m.get("pricing") or {}
        mid = str(m.get("id", ""))
        is_zero = str(pricing.get("prompt", "1")) in {"0", "0.0"} and str(pricing.get("completion", "1")) in {"0", "0.0"}
        if is_zero or mid.endswith(":free"):
            free_ids.append(mid)

    sample = ["openrouter/free"] + [x for x in free_ids if x != "openrouter/free"][:5]
    return {"ok": True, "httpStatus": code, "freeCount": len(free_ids), "sample": sample}


def check_npm(package: str) -> dict:
    encoded = package.replace("/", "%2F")
    code, body = http_get(f"https://registry.npmjs.org/{encoded}/latest", accept="application/json")
    if code != 200 or not body:
        return {"ok": False, "httpStatus": code, "version": None}
    try:
        ver = json.loads(body).get("version")
        return {"ok": bool(ver), "httpStatus": code, "version": ver}
    except json.JSONDecodeError:
        return {"ok": False, "httpStatus": code, "version": None}


def check_github_release(repo: str) -> dict:
    headers = {}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    code, body = http_get(
        f"https://api.github.com/repos/{repo}/releases/latest",
        accept="application/vnd.github+json",
        headers=headers,
    )
    if code != 200 or not body:
        return {"ok": False, "httpStatus": code, "version": None}
    try:
        tag = json.loads(body).get("tag_name")
        return {"ok": bool(tag), "httpStatus": code, "version": tag}
    except json.JSONDecodeError:
        return {"ok": False, "httpStatus": code, "version": None}


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify Free AI Guide entries daily.")
    ap.add_argument("--report", type=Path, help="Optional path to write markdown summary of flagged changes.")
    args = ap.parse_args()

    now_utc = datetime.now(timezone.utc)
    now_ist = now_utc.astimezone(IST)
    today_iso = now_ist.strftime("%Y-%m-%d")
    last_run_ist = now_ist.strftime("%b %d, %Y · %I:%M %p IST")

    items = json.loads(ITEMS_PATH.read_text(encoding="utf-8"))
    prev_status = json.loads(STATUS_PATH.read_text(encoding="utf-8")) if STATUS_PATH.exists() else {}
    prev_checks = prev_status.get("checks", {})

    new_checks: dict[str, dict] = {}
    flagged: list[dict] = []
    openrouter_info = {"ok": False, "httpStatus": 0, "freeCount": None, "sample": []}

    for item in items:
        item_id = item["id"]
        verify = item.get("verify") or {}
        vtype = verify.get("type", "docs_watch")
        prev = prev_checks.get(item_id, {})

        record = {
            "type": vtype,
            "checkedAt": now_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "httpStatus": None,
            "docsHash": prev.get("docsHash"),
            "version": prev.get("version"),
            "ok": False,
            "note": "",
        }

        # 1. OpenRouter structured catalog check
        if vtype == "openrouter_api":
            openrouter_info = check_openrouter()
            record["httpStatus"] = openrouter_info["httpStatus"]
            if openrouter_info["ok"]:
                record["ok"] = True
                record["note"] = f"{openrouter_info['freeCount']} free models live"
                item["lastVerified"] = today_iso
                item["quota"] = f"50 free-model req/day ({openrouter_info['freeCount']} :free models live)"
                item["models"] = openrouter_info["sample"][:3]
                item["consecutiveFailures"] = 0
                prev_cnt = prev_status.get("openrouterFreeCount")
                if isinstance(prev_cnt, int) and abs(prev_cnt - openrouter_info["freeCount"]) >= 5:
                    flagged.append({
                        "id": item_id,
                        "name": item["name"],
                        "reason": f"OpenRouter free model count shifted from {prev_cnt} to {openrouter_info['freeCount']}",
                        "url": item["docsUrl"],
                    })
            else:
                item["consecutiveFailures"] = int(item.get("consecutiveFailures", 0)) + 1
                record["note"] = f"API check returned HTTP {openrouter_info['httpStatus']}"

        # 2. npm & GitHub releases check for CLI tools
        if vtype in {"npm_and_docs", "github_and_docs"}:
            version = None
            if verify.get("npmPackage"):
                npm = check_npm(verify["npmPackage"])
                record["httpStatus"] = npm["httpStatus"]
                if npm["ok"]:
                    version = npm["version"]
            if not version and verify.get("githubRepo"):
                gh = check_github_release(verify["githubRepo"])
                if not record["httpStatus"]:
                    record["httpStatus"] = gh["httpStatus"]
                if gh["ok"]:
                    version = gh["version"]
            if version:
                record["version"] = version
                record["ok"] = True
                record["note"] = f"Latest version {version}"
                item["latestVersion"] = version
                item["lastVerified"] = today_iso
                item["consecutiveFailures"] = 0

        # 3. Docs page hash watch (for APIs & CLI docs)
        docs_url = verify.get("docsUrl") or item.get("docsUrl")
        if docs_url and vtype != "openrouter_api":
            code, body = http_get(docs_url, accept="text/html,application/xhtml+xml")
            if not record["httpStatus"]:
                record["httpStatus"] = code
            if code == 200 and body:
                new_hash = hash_html_text(body)
                old_hash = prev.get("docsHash")
                record["docsHash"] = new_hash
                record["ok"] = True
                item["lastVerified"] = today_iso
                item["consecutiveFailures"] = 0
                if old_hash and old_hash != new_hash:
                    record["note"] = (record["note"] + " | Docs text changed").strip(" |")
                    is_gh_page = "://github.com/" in docs_url.lower()
                    if item["status"] != "off" and not is_gh_page:
                        flagged.append({
                            "id": item_id,
                            "name": item["name"],
                            "reason": "Official docs/pricing page text changed (needs quick review)",
                            "url": docs_url,
                        })
                elif not record["note"]:
                    record["note"] = "Docs unchanged"
            elif code in {403, 429, 503}:
                # Likely anti-bot / rate-limit wall; do NOT falsely mark discontinued
                record["note"] = (record["note"] + f" | Docs blocked/limited (HTTP {code})").strip(" |")
            else:
                item["consecutiveFailures"] = int(item.get("consecutiveFailures", 0)) + 1
                record["note"] = (record["note"] + f" | Docs HTTP {code}").strip(" |")
                if code in {404, 410} and item["consecutiveFailures"] >= 5 and item["status"] != "off":
                    item["status"] = "off"
                    item["badges"] = ["Auto-Retired (404)"]
                    record["note"] = (record["note"] + " | Auto-moved to Changed & Retired").strip(" |")
                    changelog_entries = json.loads(CHANGELOG_PATH.read_text(encoding="utf-8")) if CHANGELOG_PATH.exists() else []
                    changelog_entries.insert(0, {
                        "date": today_iso,
                        "title": f"Auto-retired {item['name']} (HTTP {code} × 5 days)",
                        "detail": f"Official docs URL ({docs_url}) returned HTTP {code} for 5 consecutive daily checks. Moved to Changed & Retired automatically.",
                    })
                    CHANGELOG_PATH.write_text(json.dumps(changelog_entries, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                    flagged.append({
                        "id": item_id,
                        "name": item["name"],
                        "reason": f"Auto-moved to Changed & Retired after {item['consecutiveFailures']} consecutive HTTP {code} checks",
                        "url": docs_url,
                    })
                elif item["consecutiveFailures"] >= 2 and item["status"] != "off":
                    flagged.append({
                        "id": item_id,
                        "name": item["name"],
                        "reason": f"Docs unreachable ({item['consecutiveFailures']} consecutive runs, HTTP {code})",
                        "url": docs_url,
                    })

        new_checks[item_id] = record

    # 4. Lightweight availability check for non-AI tabs (data/resources.json)
    resources_checked = 0
    resources_ok = 0
    if RESOURCES_PATH.exists():
        resources = json.loads(RESOURCES_PATH.read_text(encoding="utf-8"))
        prev_res_checks = prev_status.get("resourceChecks", {})
        new_res_checks: dict[str, dict] = {}
        for ritem in resources:
            rid = ritem["id"]
            rurl = ritem.get("url")
            if not rurl:
                continue
            resources_checked += 1
            prev_r = prev_res_checks.get(rid, {})
            code, _ = http_get(rurl, accept="text/html,application/xhtml+xml")
            fails = int(prev_r.get("consecutiveFailures", 0))
            if code == 200:
                resources_ok += 1
                fails = 0
                note = "OK"
            elif code in {403, 429, 503}:
                note = f"Bot-limited (HTTP {code})"
            else:
                fails += 1
                note = f"HTTP {code}"
                if code in {404, 410} and fails >= 3:
                    flagged.append({
                        "id": rid,
                        "name": f"{ritem['name']} ({ritem.get('category', 'resource')})",
                        "reason": f"Resource URL returned HTTP {code} for {fails} consecutive runs",
                        "url": rurl,
                    })
            new_res_checks[rid] = {
                "category": ritem.get("category"),
                "httpStatus": code,
                "ok": code == 200,
                "consecutiveFailures": fails,
                "note": note,
            }
    else:
        new_res_checks = {}

    status_out = {
        "lastRunUtc": now_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "lastRunIst": last_run_ist,
        "totalEntries": len(items),
        "activeApis": sum(1 for x in items if x["kind"] == "api" and x["status"] != "off"),
        "activeCli": sum(1 for x in items if x["kind"] == "terminal" and x["status"] != "off"),
        "retiredCount": sum(1 for x in items if x["status"] == "off"),
        "resourcesTotal": resources_checked,
        "resourcesOk": resources_ok,
        "openrouterFreeCount": (
            openrouter_info["freeCount"]
            if openrouter_info["ok"]
            else prev_status.get("openrouterFreeCount")
        ),
        "openrouterSampleFree": (
            openrouter_info["sample"]
            if openrouter_info["ok"]
            else prev_status.get("openrouterSampleFree", [])
        ),
        "flaggedChanges": flagged,
        "checks": new_checks,
        "resourceChecks": new_res_checks,
    }

    ITEMS_PATH.write_text(json.dumps(items, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    STATUS_PATH.write_text(json.dumps(status_out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Build human-readable summary
    lines = [
        f"## Daily Free AI Guide Check — {last_run_ist}",
        "",
        f"- **Active APIs:** {status_out['activeApis']}",
        f"- **Active Terminal / CLI Tools:** {status_out['activeCli']}",
        f"- **Changed / Retired Tracked:** {status_out['retiredCount']}",
        f"- **Other Tabs (`data/resources.json`):** {resources_ok}/{resources_checked} HTTP 200",
        f"- **OpenRouter `:free` models live:** {status_out['openrouterFreeCount']}",
        f"- **Flagged for review:** {len(flagged)}",
        "",
    ]
    if flagged:
        lines.append("### Items Needing Review")
        for f in flagged:
            lines.append(f"- **{f['name']}** (`{f['id']}`): {f['reason']} — {f['url']}")
    lines.extend([
        "",
        "---",
        "> **Note:** Automated availability/hash check only — no third-party content is redistributed. Always verify current limits and Terms of Service directly with each provider. See [NOTICE.md](https://github.com/free-guide/free-guide.github.io/blob/main/NOTICE.md).",
    ])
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
    sys.exit(main())
