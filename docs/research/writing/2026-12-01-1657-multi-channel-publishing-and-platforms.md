<!-- meta
date: 2026-12-01 16:57
takeaway: **Host canonical benchmark articles on an owned Git-backed static site (Astro + GitHub Pages) or Hashnode, syndicate to Dev.to with `rel=canonical`, distribute via native LinkedIn feed posts + short X/HN/HF derivatives, and keep `r/LocalLLaMA` strictly author-drafted.** Avoid Substack for SVG/table/code-heavy benchmark reports and never duplicate canonical text verbatim as a LinkedIn Article.
-->

# Research: multi-channel publishing, technical blog platforms, and developer distribution

- **Date:** 2026-12-01 16:57 · **Question:** Given the settled writing, chart, LinkedIn, HN, and `r/LocalLLaMA` findings in `docs/research/writing/2026-11-24-0340-professional-technical-articles.md`, which public canonical host / technical blog platform best supports SVG/table/code-heavy benchmark reports, and how should one canonical article be distributed across LinkedIn Articles vs. native posts, X, Hugging Face, and GitHub Discussions?
- **Scope:** Genuine gaps only. Does **not** re-litigate LinkedIn reach lore (graded `E4/E2-weak` in the 2026-11-24 report), Hacker News submission rules (normal submission with plain title; Show HN is for runnable tools only), or `r/LocalLLaMA`'s ban on primarily LLM-generated copy.
- **Confidence:** medium (`E3` practitioner consensus + platform feature documentation; `INFERRED` for repo-specific recommendations)

---

## Summary

| Channel | Role in the Stack | Canonical / SEO | Best Format for Benchmark Reports | Key Pitfall to Avoid |
|---|---|---|---|---|
| **Astro + GitHub Pages** (owned static site) | **Primary canonical host** (recommended) | Full control (`rel=canonical`, custom domain, Git-versioned) | Full `article.md` + inline SVGs + wide Markdown tables + Shiki code blocks + RSS | Zero built-in discovery; relies on distribution channels |
| **Hashnode** | Managed developer blog (strong #2) | Custom domain + `rel=canonical` + GitHub backup | Full `article.md` + tables + Prism/Shiki code + built-in dev feed | Less layout/SVG control than owned Astro; platform dependency |
| **Dev.to (Forem)** | **Syndication / discovery mirror** | Built-in "Original Article URL" (`rel=canonical`) | Cross-posted full or trimmed article pointing back to canonical URL | Strict CSP can block complex interactive SVG/JS; not ideal as sole brand home |
| **Substack** | **Not recommended** for this series | No external `rel=canonical` | Newsletter prose only | Strips/breaks inline SVGs, poor code syntax highlighting, awkward wide tables |
| **LinkedIn Native Post (`post.md`)** | **Primary professional distribution** | Feed-native (24–72h peak reach) | 140-char hook + 1–2 anchored numbers + 1 PNG + 1-sentence caveat + 1 link | Engagement bait, multi-number clutter, broetry |
| **LinkedIn Article / Newsletter** | Optional evergreen profile asset | Indexable by Google & AI search; no external `rel=canonical` | Short executive/architectural synthesis linking to canonical report | **Never copy-paste** the full canonical article (competes with your own domain) |
| **X (Twitter)** | Real-time practitioner stress-test | Link-back to canonical | 3–5 post data thread: headline claim + absolutes + chart → mechanism/cost → limits → link | Punchy ratios without absolutes/conditions (gets torn apart in replies) |
| **Hugging Face Community / Blog** | Ecosystem recipe & model-adjacent depth | Hosted alongside HF profile/models | Reproducible recipe: flags, hardware, tables, links to canonical report | Treating it as pure promo without runnable configs/repro steps |
| **GitHub Discussions** | Upstream/maintainer feedback & Q&A | Repo-anchored, versioned | Concise technical finding + exact repro command + link to canonical | Cross-posting marketing summaries to unrelated repos |
| **Hacker News** | High-signal engineering discovery | Direct link to canonical URL | Normal submission with **plain factual title** (per 2026-11-24 §6.3) | Submitting an article as "Show HN" (off-topic) or editorializing the title |
| **`r/LocalLLaMA`** | Core local-LLM practitioner community | Self-post with table + canonical link | **Author-drafted** post with full stack/results table in body (disclosed polish only if used) | Posting LLM-drafted copy (violates subreddit rules; per 2026-11-24 §6.4) |

---

## 1. Technical Blog & Public Canonical Host Evaluation

For this repo's articles (`article.md` + `img/*.svg` + wide comparison tables + exact engine CLI blocks + provenance footers), the canonical host must satisfy five hard requirements (`INFERRED` from `docs/analysis/2026-11-24-0340-tier-a-writing-and-visual-plan.md` §2–§3):

1. **Git-native workflow & ownership:** Articles already live in `docs/articles/<id>-<slug>/` as Markdown + SVG/PNG.
2. **Clean rendering of SVGs, wide tables, and fenced code blocks** without sanitizer stripping.
3. **Full `rel=canonical` control** so syndicated copies on Dev.to or Hashnode pass search authority back to one URL.
4. **Stable, human-readable URLs** that can hold `<ARTICLE-LINK>` across LinkedIn, X, HN, and future series cross-links.
5. **Low ongoing maintenance** (no custom backend or database).

### Platform Comparison (`CLAIMED`, E3 practitioner/platform comparisons)

| Criterion | Astro + GitHub Pages | Hashnode | Dev.to | Substack | Plain Public GitHub Repo |
|---|---|---|---|---|---|
| **Ownership & Git sync** | Absolute (Git repo) | High (custom domain + GitHub backup) | Medium (Markdown export) | Low (platform lock-in) | Absolute (Git repo) |
| **External `rel=canonical`** | Full control | Built-in | Built-in | Not supported | N/A (is GitHub) |
| **Inline/linked SVG** | Native, full control | Supported | Supported (CSP limits) | Stripped / unreliable | Renders `<img>` SVG in README/MD |
| **Wide Markdown tables** | Responsive CSS control | Good | Good | Poor | Horizontal scroll, decent |
| **Code blocks** | Shiki (build-time, zero-JS) | Prism/Shiki, copy button | Good (Markdown/Liquid) | Basic, weak highlighting | GitHub syntax highlighting |
| **RSS / Newsletter** | Built-in RSS; email via Buttondown/etc. | Built-in RSS + newsletter | RSS only | Best-in-class email | None |
| **Setup cost** | Low-medium (1 static template + GH Action) | Near-zero | Zero | Zero | Zero (if repo/mirror is public) |

**Recommendation (`INFERRED`):**
- **Best long-term canonical host:** **Astro + GitHub Pages** (with a custom domain if owned, or `<user>.github.io`), reading directly from exported/synced `docs/articles/<id>-<slug>/` folders. It preserves our exact SVG figures, responsive tables, Shiki code blocks, RSS, and 100% URL ownership.
- **Fastest zero-infra alternative:** **Hashnode** (custom domain + GitHub backup + RSS/newsletter out of the box), or a **dedicated public GitHub articles repo** (mirroring only `docs/articles/` while the main benchmark repo stays private) until the static site is live.
- **Syndication:** Republish selected pieces to **Dev.to** with the `Original Article URL` (`rel=canonical`) pointing to the canonical host.
- **Skip Substack** as a canonical host for this series due to SVG/code/table degradation and lack of external `rel=canonical`.

---

## 2. LinkedIn Articles vs. Native Feed Posts

Building on `docs/research/writing/2026-11-24-0340-professional-technical-articles.md` §6.1–6.2 (`E1` dwell-time ranking, `E1` anti-bait/low-substance demotion, `E4` link-placement lore):

- **Native Feed Posts (`post.md`):** Short lifespan (24–72 hours peak distribution), highest immediate feed reach and comment dialogue, no SEO metadata (`CLAIMED`, E3). Best used as the primary distribution trigger pointing to the canonical article, plus 1–2 follow-up angle posts (e.g., mechanism deep-dive or caveat/cost breakdown) over 1–2 weeks if the article warrants it.
- **LinkedIn Articles / Newsletters:** Permanent profile-anchored archive indexed by Google and AI search engines, with built-in SEO title/description (`CLAIMED`, E3).
- **Canonical conflict rule (`INFERRED`):** LinkedIn Articles do not offer an external `rel=canonical` tag. **Do not paste the full canonical article verbatim into a LinkedIn Article.** If you use LinkedIn Articles or a LinkedIn Newsletter at all, publish a **distinct ~600–1,000 word executive/engineering synopsis** (key table + 1–2 PNG charts + practical takeaway) with a prominent link to the canonical full report and appendices.

---

## 3. X (Twitter), Hugging Face, and GitHub Discussions

- **X (Twitter) — Real-Time Data Thread (`CLAIMED` E3 + `INFERRED`):**
  - Practitioners use X as an informal peer-review layer; unanchored ratios get challenged immediately.
  - **Format:** 3–5 posts max. Post 1 = exact claim + absolute pair + condition + `F1-feed` PNG; Post 2 = mechanism or cost/trade-off (e.g., prefill tax / break-even); Post 3 = key limit/caveat (`correctness untested`, `n=3`, `1 card`); Post 4 = exact stack line + canonical link.
- **Hugging Face (Community Blog / Model Discussions) — Reproducible Recipe (`CLAIMED` E3 + `INFERRED`):**
  - Best suited for model- or quant-specific findings (e.g., `Qwen3.5-35B-A3B` MXFP4 flags, KLD/quant fidelity).
  - Lead with the runnable config/flags and measured table; link to the canonical report for full methodology and appendices.
- **GitHub Discussions — Upstream & Maintainer Signal (`CLAIMED` E3 + `INFERRED`):**
  - Only post where directly relevant to the upstream project (e.g., vLLM / ROCm / llama.cpp discussions for a reproducible bug, flag interaction, or hardware regression like `S5.2` bit-44 fault or `S5.4` `EMULATION` fallback).
  - Strip all personal-branding framing; lead with versions, minimal repro command, measured table, and link to the full write-up.

---

## 4. Cross-Posting & Angle-Selection Discipline (`INFERRED`)

Publishing the same benchmark across channels must never produce identical copy-paste spam, nor should rephrasing introduce drifted numbers:

1. **Single source of truth for numbers:** Every number in every derivative must appear in the canonical article's `sources.md` ledger with the exact same rounding, unit, and provenance tag (`MEASURED` / `CLAIMED` / `INFERRED`).
2. **Distinct platform-native angles:**
   - **Canonical doc:** Full evidence, mechanism, limits, and appendices.
   - **LinkedIn post:** Decision-maker / practitioner takeaway (what changed, what it cost, when to apply it).
   - **X thread:** Visual-first compressed proof (chart + numbers + mechanism + limit).
   - **HN:** Plain factual title linking directly to canonical; participate in comments only to answer technical questions.
   - **Dev.to / Hashnode syndication:** Full or condensed technical guide with `rel=canonical`.
   - **Reddit (`r/LocalLLaMA`):** Author-written post from a data-only fact sheet (never LLM-drafted copy).
3. **Zero-drift verification:** Before posting any derivative, verify every printed number against `sources.md` (same rounding and condition) and strip hype/AI tells per `docs/analysis/2026-11-24-0340-tier-a-writing-and-visual-plan.md` §2.6–2.7.

---

## Sources

- Local baseline (settled writing, chart, LinkedIn, HN, and Reddit research): `docs/research/writing/2026-11-24-0340-professional-technical-articles.md` and `docs/analysis/2026-11-24-0340-tier-a-writing-and-visual-plan.md`.
- Technical blog platform comparisons (Substack, Dev.to, Hashnode, Astro, GitHub Pages — canonical URLs, Shiki/Prism code blocks, SVG/table support): 2025–2026 practitioner comparisons (typeflo.io, plainenglish.io, crowjack.com, medium.com, reddit.com; E3).
- LinkedIn Articles vs. native feed posts (dwell time, indexing, canonical syndication): 2025–2026 practitioner analyses (ecomghosts.com, frontal.so, linkedin-master.co.il, contentin.io; E3).
- AI/ML developer distribution norms (Hugging Face community blogs, X benchmark threads, GitHub Discussions): 2025–2026 ecosystem analyses (explainx.ai, github.com; E3).
