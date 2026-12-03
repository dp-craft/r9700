---
name: article-publish
description: Prepare and adapt a finished R9700 series article (from docs/articles/<id>-<slug>/) for multi-channel publication — enforces the pre-publish gate (articles.py check --publish, post-render figure inspection, provenance & disclosure checks), updates publication metadata, and generates platform-native derivatives (canonical web/GitHub copy, LinkedIn post + optional Article synopsis, Dev.to/Hashnode syndication with rel=canonical, X thread, Hacker News submission card, Hugging Face / GitHub Discussions note, and an author-drafted data-only fact sheet for r/LocalLLaMA). Pairs with article-write (which owns drafting, review, figures, and condense). Use when the user wants to publish, ship, distribute, adapt, cross-post, or create social/blog derivatives for an article — even without saying "skill".
---

# article-publish — multi-channel distribution & pre-publish gate

Pairs with `article-write` (which owns canonical drafting, fact-checking, reader review, figure rendering, and condense). This skill owns **everything from "article is drafted/condensed" to "ready to ship across channels"**.

Nothing is published, posted externally, or committed to git without the user's explicit word.

**Governing references (do not contradict these):**
- The article standard (reader, structure, number and table limits, figures, voice): `.claude/skills/article-write/references/article-standard.md`; the owner's voice: the `dp-style` skill (`.claude/skills/dp-style/SKILL.md`, private). Every derivative is written for people in the same voice: first person singular, no icons or emoji, a number with its comparison.
- Post rules, hype/AI-tell bans, disclosure & corrections: `docs/analysis/2026-11-24-0340-tier-a-writing-and-visual-plan.md` §2 (the standard wins where they differ)
- Platform evidence & channel norms: `docs/research/writing/2026-11-24-0340-professional-technical-articles.md` §6 and `docs/research/writing/2026-12-01-1657-multi-channel-publishing-and-platforms.md`
- Repo iron rules: `CLAUDE.md` (especially Iron Rules 1, 2, 3, 7, 9)

---

## 0. Pre-Publish Gate (Mandatory Before Generating Derivatives)

Before generating or finalizing any channel derivative for `docs/articles/<id>-<slug>/`, verify every item below. Stop and report any blocker rather than silently patching around it.

1. **Automated check passes in publish mode:**
   ```bash
   python3 docs/articles.py check --publish docs/articles/<id>-<slug>
   ```
   Must exit `0` with `0 errors`:
   - Zero `[OWNER: ...]` markers remaining in `article.md` or `post.md`.
   - Zero `DISPUTED:` items in `notes.md`.
   - Every figure in `figures.md` is `ready` and `img/` is rendered from the current `figures.json` (`python3 bench/core/figures.py check --spec <folder>/figures.json` exits `0`).
   - All cited paths in `sources.md` resolve cleanly.
2. **Post-render visual check:**
   - Confirm `img/` is up to date (re-run `python3 bench/core/figures.py render --spec <folder>/figures.json --png` if `figures.json` changed since the last render).
   - Visually inspect every feed PNG (`img/*-feed-*.png`) with `read_file` at phone-width readability; confirm labels do not clip or overlap.
3. **Canonical URL & public repo link check:**
   - Canonical host: `https://dp-craft.github.io/r9700/articles/<slug>/` (Astro + GitHub Pages built from `site/` in `dp-craft/r9700`).
   - **Public-repo rule:** `https://github.com/dp-craft/r9700` is public — link canonical articles and derivatives directly to committed campaign folders, `results.jsonl` rows, and scripts on GitHub while keeping key numbers and row labels inline.
4. **Placeholder link check:**
   - Ensure no unresolved `[METHOD-ARTICLE-LINK]`, `<ARTICLE-LINK>`, or forward links to unwritten articles remain. Replace links to unwritten series pieces with plain `"forthcoming"` text.
5. **Disclosure block (§2.8 — bottom placement):**
   - 4-word independence tag in the byline (`Peter Dajka · ... · independent, self-purchased hardware`), plus the bottom sections `## How I measured` (setup table, method, provenance sentence) and `## Disclosure`: (a) hardware source & affiliation/material connection; (b) who drafted/edited and which parts are human-owned; (c) public data link (`dp-craft/r9700`). (Articles written before 2026-12-03 carry both in one `## Methodology, Hardware & Disclosures` section.)
6. **Mermaid diagrams:**
   - GitHub renders a fenced `mermaid` block as written. For a channel that does not (the Astro site without a Mermaid plugin, Dev.to, Hashnode, LinkedIn, X), render each block to an image with the Mermaid CLI, pointed at the installed Chrome (`echo '{"executablePath":"/usr/bin/google-chrome","args":["--no-sandbox"]}' > pp.json; PUPPETEER_SKIP_DOWNLOAD=1 npx -y @mermaid-js/mermaid-cli@11 -p pp.json -i <file>.mmd -o publish/img/M<n>.svg`; verified on this box 2026-12-03), look at the result, and reference the image in that derivative. If the CLI cannot run here, tell the owner; never redraw a diagram by hand.

---

## 1. Non-Negotiable Provenance & Tone Rules (Every Channel)

Every derivative produced by this skill MUST obey:

1. **Single source of truth (`sources.md`):** Every number in every derivative must match `sources.md` in value, rounding, unit, and condition. Never invent a rounded ratio or drop the baseline.
2. **Provenance discipline (Iron Rule 1):**
   - Every ratio is paired with both absolute values and its exact condition on the same line, and described in plain words as computed from measured means (the strict `INFERRED` tag lives in `sources.md`, not in reader text).
   - Deltas in percentage points, never `"X% better"`.
   - `n=1` must say `"single run (n=1); no variance estimate; indicative"` and is barred from comparative headlines.
   - Depth claims require ≥4 depths with exponent + R² + fit range, or an explicit single-depth scope (`at 10k context`); never project beyond the deepest measured point without tagging `INFERRED` and stating the fit range.
3. **Anti-hype filter (§2.6):** Zero superlatives (`game-changer`, `blazing`, `insane`, `massive`, `unprecedented`), zero `crushes`/`destroys`, zero unanchored ratios or `"up to N×"`, zero ALL-CAPS or `!` in titles, zero self-congratulatory honesty signalling.
4. **AI-tell filter (§2.7):** Strip `delve`, `pivotal`, `landscape`, `tapestry`, `unlock`, `supercharge`, `elevate`, `seamless`, non-stats `robust`, `testament to`; strip `"not just X, it's Y"`, reflexive triads, trailing `-ing` significance clauses, heavy em-dashes, `"Here's the thing"`, broetry (1-sentence-per-line), emoji bullets, and closing engagement questions (`"Agree?"`, `"What do you think?"`).

---

## 2. Channel Playbooks & Templates

Write generated derivatives into `docs/articles/<id>-<slug>/publish/` (keeping `article.md` and `post.md` in the article folder root as required by `docs/articles.py`), unless the user asks for a subset of channels.

### 2.1 Canonical Public Document (`article.md` → Astro + GitHub Pages)
- **Role:** Authoritative source of truth.
- **Host:** Owned static site (**Astro + GitHub Pages** in a dedicated public repo; primary canonical host).
- **Requirements:** Full stack line, disclosure block, rendered SVGs (`img/*.svg`), key table with provenance, Limits section, reproducible commands/configs, Appendices.
- **Metadata update (on owner approval to publish):** Set `published: YYYY-MM-DD` in line 1 `<!-- article ... -->` of `article.md` and run `python3 docs/articles.py index`.

### 2.2 LinkedIn Native Feed Post (`post.md` — Primary Distribution)
- **Hook (first ~140 chars):** Full claim + 1 anchored number + its condition (survives mobile "see more" cutoff).
- **Number budget:** 1–2 distinct numbers max (ratios require both absolutes + condition on the same line).
- **Visual:** 1 exported feed PNG (`img/F1-feed-1080x1080.png` or `4:5`) + matching alt text. (Table-only articles wait for G10.)
- **Caveat:** 1 concrete sentence stating what the caveat changes (never a bare bullet list of disclaimers).
- **Link & tags:** 1 canonical link, once, near the end (until the owner's link-placement A/B says otherwise). 0–3 plain hashtags, never 6. Zero engagement bait.
- **Length:** Under 3,000 chars (target ~1,000–1,600 chars).

### 2.3 LinkedIn Article / Newsletter Synopsis (`publish/linkedin-article.md` — Optional)
- **Rule:** **Never copy-paste** `article.md` verbatim (LinkedIn Articles lack external `rel=canonical` and compete with your canonical domain).
- **Format:** Distinct ~600–900 word executive/engineering synopsis: headline finding → 1 key table → 1–2 PNG charts → practical decision rule ("when to use / when to skip") → prominent link to the full canonical report & appendices.

### 2.4 Technical Blog Syndication (`publish/syndication-devto.md` — Dev.to Primary Syndication)
- **Frontmatter:** Always include `canonical_url: <CANONICAL_URL>` (`rel=canonical` pointing to the Astro + GitHub Pages canonical URL).
- **Assets:** Convert relative `img/*.svg` / PNG links to absolute public URLs (or PNG fallbacks if CSP blocks inline SVG on Dev.to).
- **Header note:** 1-line attribution: `"Originally published at <CANONICAL_URL>."`

### 2.5 Hacker News (`publish/hn.md`)
- **Rule (official HN guidelines, 2026-11-24 §6.3):** Always a **normal link submission**, NEVER `"Show HN"` (Show HN is exclusively for runnable tools/demos people can try, not articles).
- **Title:** Plain, factual article title — no editorializing, no ALL-CAPS, no exclamation marks, no clickbait.
- **Optional author comment (only if submitting):** 3–5 concise sentences giving hardware/stack context, the one biggest caveat, and inviting technical critique — zero promotional tone.

### 2.6 X (Twitter) Technical Thread (`publish/x-thread.md`)
- **Length:** 3–5 posts max, each ≤280 characters.
- **Structure:**
  1. **Post 1 (Hook + Chart):** Claim + absolute numbers + exact condition + attach `img/F1-feed-1080x1080.png`.
  2. **Post 2 (Mechanism / Why):** Concrete root cause or trade-off (e.g., where the flag loses / break-even).
  3. **Post 3 (Caveat / Limits):** What was NOT tested + `n` + hardware/stack scope.
  4. **Post 4 (Repro + Link):** Exact flag/config summary + canonical URL.
- No hashtag walls (0–1 tag max), no thread-emoji clutter (`🧵👇`).

### 2.7 Hugging Face Community / GitHub Discussions (`publish/community-hf-gh.md` — When Relevant)
- **Hugging Face:** Only when the finding is model-, quant-, or drafter-specific. Frame as a reproducible recipe: exact model/revision, flags, measured table, caveat, link to canonical report.
- **GitHub Discussions:** Only when directly relevant to an upstream repo (vLLM, ROCm, llama.cpp). Strip all branding; lead with pinned versions, minimal repro command, measured table, and link to full write-up.

### 2.8 `r/LocalLLaMA` (`publish/reddit-factsheet.md` — Author-Drafted Workflow)
- **Hard policy gate (`2026-11-24` §6.4):** `r/LocalLLaMA` bans `"completely/primarily LLM generated copy"` (permitting only disclosed LLM polish for non-native speakers who draft the text themselves).
- **What this skill outputs for Reddit:** **NEVER write a ready-to-paste LLM-drafted Reddit post.** Instead, output `publish/reddit-factsheet.md` containing ONLY:
  1. **Paste-ready Markdown hardware/stack & results table** (pinned versions, exact flags, separate `pp` and `tg`, `n`, and caveats).
  2. **Fact-checked bullet inventory** (raw numbers + conditions from `sources.md` so the author doesn't misquote anything while writing).
  3. **Subreddit compliance checklist** (self-promotion 1-in-10 ratio, affiliation disclosure, author-written prose, disclose polish only if used).
- If the owner writes a draft and explicitly asks for light grammar/clarity polish, polish conservatively without changing voice and remind them to include the non-native polish disclosure.

---

## 3. Derivative Verification Pass (Zero-Drift Check)

Before handing the bundle to the user:
1. **Number audit:** Cross-check every number, ratio, unit, and condition in `post.md` and `publish/*.md` against `<folder>/sources.md`. Any discrepancy is a must-fix.
2. **Filter audit:** Scan all derivatives for banned hype markers (§2.6), AI tells (§2.7), and private-repo wording violations (§2.4).
3. **Report to user:** List every generated file with clickable links, confirm `articles.py check --publish` status, list any remaining manual steps (uploading PNGs, setting `canonical_url`, posting order), and wait for the user's approval before committing or marking `published:`.

---

## 4. Post-Publication Corrections Policy (§2.5)

When an error or new measurement arrives after publication:
- **Never silently overwrite** a published article or post.
- **Canonical article:** Add a 1-line dated correction note at the affected spot (`CORRECTED`, `SUPERSEDED`, `OPEN CONFLICT`, or `NOTE`) plus a dated entry in the Corrections section, bump `version:` in `article.md`, and run `python3 docs/articles.py index`.
- **Published LinkedIn / social posts:** Either add a transparent dated correction comment linking to the updated canonical article or edit with an explicit dated `"Corrected (YYYY-MM-DD):"` line.
