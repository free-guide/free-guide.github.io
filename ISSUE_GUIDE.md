# How to Open an Issue or Add a Free AI Tool

Using the exact format below lets our daily morning pipeline (`scripts/triage_issues.py`) **automatically parse, verify, and publish** approved additions to **https://free-guide.github.io/**.

## Option 1 — Recommended (1-Click GitHub Form)

- **Add a new API or CLI tool:** [Open Submit Resource Form (`[Add]`)](https://github.com/free-guide/free-guide.github.io/issues/new?template=submit-resource.yml)
- **Report a quota cut, card gate, or shutdown:** [Open Report Change Form (`[Change]`)](https://github.com/free-guide/free-guide.github.io/issues/new?template=report-change.yml)
- **Request a correction, attribution, or takedown:** [Open a general issue](https://github.com/free-guide/free-guide.github.io/issues/new)

Or use the interactive **Submit Guide** builder directly on [https://free-guide.github.io/](https://free-guide.github.io/) to pre-fill the GitHub issue in one click.

---

## Option 2 — Exact Markdown Format for `[Add]` (Auto-Parsed)

If you open an issue manually, **keep the `###` headings below verbatim** so `scripts/triage_issues.py` can parse and auto-promote it cleanly when labeled `approved`:

- **Title:** `[Add] <Provider or Tool Name>`
- **Label:** `new-candidate`

```markdown
### Resource Type

API Key (Hosted REST / SDK)

### Provider / Tool Name

Example AI

### Official Signup / API Key / Install URL

https://example.com/signup

### Official Pricing / Free Limits Docs URL

https://example.com/pricing

### Modalities / Capabilities

Text, Coding, Audio (STT/TTS)

### Credit Card Required?

No

### Free Tier Limits & Catch

100 req/day recurring free, no card required. OpenAI-compatible endpoint.
```

> For CLI / terminal tools, set **Resource Type** to `Terminal & CLI Tool` and include the install command (e.g., `npm install -g ...` or `brew install ...`) inside **Free Tier Limits & Catch**.

### Supported Modality Keywords

The auto-parser recognizes: `Text` / `LLM`, `Coding`, `Image`, `Audio` / `STT` / `TTS`, `Indic` / `Translation`, `Search`, `OCR`, `Embed`, `Video`, and `Local`.

---

## Option 3 — Exact Markdown Format for `[Change]`

- **Title:** `[Change] <Provider or Tool Name>`
- **Label:** `needs-review`

```markdown
### Provider / Tool Name

Example AI

### Official Source URL Showing the Change

https://example.com/pricing

### What Changed?

Free tier now requires a credit card / reduced quota from X to Y / shut down on YYYY-MM-DD.
```

---

## How Submissions Are Processed

1. **You open an `[Add]` issue** using the form or exact format above (`new-candidate` label).
2. **Pre-refresh check (`triage-issues`):** Every morning at **7:00 AM IST (`01:30 UTC`)**, the bot checks for duplicates, live HTTP status, and free/paid signals, and posts a triage comment.
3. **Maintainer approval:** A maintainer verifies the official site, confirms the description is original (no copied README text), and adds the **`approved`** label.
4. **Auto-publish:** On the next morning run (or manual `workflow_dispatch`), `triage_issues.py` automatically adds the entry to `data/items.json` and `data/changelog.json`, closes the issue, and deploys it live to https://free-guide.github.io/.

## Fast-Approval Checklist

- [ ] Official `https://` signup, docs, or repository URL (no referral links or leaked keys)
- [ ] Genuinely usable free tier or open-source local tool (not paid-only or waitlist)
- [ ] Description written in your own words — **do not** copy prose from unlicensed awesome-lists (see [NOTICE.md](NOTICE.md))
- [ ] Mentions any catch (phone check, card required, training on prompts, or one-time trial credits)
- [ ] Original contribution licensed under [MIT](LICENSE) (see [CONTRIBUTING.md](CONTRIBUTING.md))
