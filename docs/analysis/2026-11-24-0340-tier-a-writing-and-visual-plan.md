# Tier-A writing and visual plan (2026-11-24)

Plans and instructions only; no article text, no ready-to-post copy. Builds on the research document
`docs/research/writing/2026-11-24-0340-professional-technical-articles.md` (cited below as RD §n), the series analysis
`2026-11-23-0830-article-series-analysis.md` (AN), the seven skeletons `series-s*.md`, and the handoff
`2026-11-23-1340-article-plan-next-steps.md`. Every number quoted here comes from a skeleton's Key numbers table and
carries that table's status (`quotable | fix first | to measure | do not quote`). Tool capabilities were checked against
the code of `bench/core/report.py`, `bench/quality/make_charts.py` and `bench/perf/kld_charts.py` on 2026-11-24; none of
them exports PNG. `rsvg-convert`, `inkscape` and `cairosvg` are absent, but headless `google-chrome`, `chromium` and
`firefox` are installed and render the SVGs natively (CSS variables included). Corrected after review 2026-11-24
(`notes/tmp/2026-11-23-0801-e67339d6/42-opus-review-writing-research.md`, issues 1–25).

## 1. Summary

| article | reader and the one decision it serves | lead number (status) | lead visual | ready to chart now? | tool or gap |
|---|---|---|---|---|---|
| S1.1 setup and method | engineer or CTO deciding whether to trust the series' numbers and how to measure on one card | 901 vs 469 tok/s @18k → 594 vs 80.5 @73k, exp −0.294 vs −1.324 (quotable; 164k column `INFERRED`) | rule → incident → guard table; stack table | no chart needed; the depth-gap rows live in the hipfire report's hand-made tables, not in a tool-readable `results.jsonl` | none for tables; a depth chart needs the rows committed first (handoff §4.3) |
| S2.1 prefix reuse | engineer benchmarking or serving an agentic workload: measure warm, not cold | 42.66 s → 3.12 s, 13.7× at 32K, llama.cpp b9950, Qwen3.6-27B (quotable) | cold-vs-warm TTFT dumbbell at 32K + cold 8K/32K/64K points | rows committed: `campaigns/perf/2026-07-13-0733-27b-serving-substrate/results/results.jsonl` | gap: `report.py` has no cold-vs-warm pair chart (handoff §4.1) |
| S1.2 when the ruler is broken | anyone running a grading or probing harness: which guards to add | 24–33% → 67–79%, 10 cells, same 120 answers (quotable) | voided vs clean grade per cell on one shared 0–100 axis | no: the existing `d9_correction.svg` draws two panels on independent scales (fails C2); the cache-vs-cold pair has no committed "cache" row | gap G12 (`make_charts_detailed.py` d9 on a shared axis); cache bar: do not chart |
| S5.4 one flag, 6.6× | vLLM-on-ROCm MoE operator: set `--moe-backend triton_unfused` or not | 16.6 / 15.4 / 15.8 vs 110.2 / 92.9 / 67.3 tok/s at 10k/50k/100k, mean of 3 (quotable); 6.6× (`INFERRED` ratio, quotable as such) | two-arm zero-based bars at three depths, values printed; cost panel beside it | rows committed in two arm files under `campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/results/2026-11-04-1557-35b-perf-10k-50k-100k/` (`dflash-k7/results.jsonl`, `dflash-unfused/results.jsonl`; labels checked 2026-11-24) | gap G4: arm-keyed paired bars from the mean of request rows; `report.py` today charts per-engine p50 lines |
| S6.2 what to hand a local model | engineer pairing a cloud agent with a free local worker: which jobs to route | 32 of 35 facts on the exact line, 0 fabricated, 117k tokens, 7 reports, n=1 per size (quotable) | routing table (use / review / avoid, with n and provenance) | the table, yes; no bar chart until the workers ledger is committed as rows | gap: no tool reads the workers `summary.jsonl`/ledger |
| S5.2 bit-44 fault | ROCm/vLLM operator with random boot faults: diagnose and set the variable | ~12 of ~21 boots (quotable, approximate, one session); 3/3 clean (quotable as small n) | dated event table; suspects table | yes (tables) | none needed; a drawn timeline has no owning tool (iron rule 6c stated) |
| S3.1 free lunch at 128k | operator configuring a reasoning model for ~130k coding context: budget, sampler, quant | +0.3 pts, t=0.37, +60 s for 27B 4096 → 16384 (quotable); 35B 73.3 vs 77.5, t=−5.45 (quotable with the CORRECTED notes) | budget lines at ~132.9k via `sweeps.json`; `objective_breakdown.svg` as the wall | yes: `make_charts.py --campaign <hardest-tasks dir>` with a `sweeps.json`; existing charts present | `make_charts.py` (owning tool); n=3 reps must show as reps |

Publishing order is AN §5 (S1.1, S2.1, S1.2, S5.4, S6.2, S5.2, S3.1). Every PNG for LinkedIn is blocked on one shared
gap: a phone-legible feed layout in the chart tools plus a rasteriser wrapper (section 3, gap G1).

Blocking owner decisions before slot 1 (section 7): what a post links to while the repo is private (AN §7 item 4, open;
section 2.4 says what works either way); the drafting workflow, which interacts with the r/LocalLLaMA rule on
LLM-generated copy (section 2.2); and how decision tables become a post image (G10, section 3).

## 2. House style

Each rule points to the research document section that grounds it; grades are the research document's.

### 2.1 Long-form structure template (RD §1, §2.4, §3; adapted from the 14-section template the evidence supports)

1. Headline that states the finding, hedged to the evidence, with its scope (model, engine, depth range). No ratio in a
   headline without its absolute pair in the first paragraph (RD §2.1, [14]; §5 numbers).
2. Byline, date, "stack as of" line (GPU and override, ROCm, kernel, Mesa, engine build or image tag, model with
   checkpoint and quant, ctx, `-ub`/`-b`/`-fa`, KV type, power cap), disclosure line (section 2.8).
3. Summary of 3–5 sentences: the main number, its n, its scope limit, and the decision it serves (RD §1.1).
4. Key table: absolute values with units, n and spread per row, a provenance column (section 2.5), row labels that
   resolve to `results/` (RD §2.4).
5. Why it matters: the question in SCQA order, one concrete request shape before any general statement (RD §1.3, §5).
6. Setup: the stack table and exact commands, collapsible or at the end, linked from here (RD §2.4; Diátaxis separation
   RD §1.5).
7. Method: workload (lengths, depth, concurrency, cold vs warm, prefix reuse), repetitions, metric definitions with the
   timing point, tuning effort per engine and what was not tuned (RD §2.2–2.4).
8. Results: one finding-statement heading per subsection; the first three words of each heading carry the finding
   (RD §1.4, §5); each chart answers one question named in its title; fit range beside any exponent (iron rule 16).
9. Why it happens: the named limiter (RD §2.1, Gregg).
10. Where the favoured option loses or does nothing (RD §2.1, Hoefler rule 2; the vLLM v0.6.0 loss list as model).
11. Limits, each answered: what we did about it or what it changes (RD §5, refutational two-sidedness). A list of bare
    caveats is not a Limits section.
12. Recommendation, scoped to the measured range ("on a 32 GB RDNA4 card, at 18k–73k depth, build X").
13. Reproduce: while the repo is private, the article itself carries the stack line, the exact commands and configs, and
    the cited row values with their labels; if data is published (AN §7 item 4, open), add the campaign path, links to
    the `results/` rows and the scripts (section 2.4).
14. Corrections, dated, even if empty (RD §3.3).

Headings are instructions to the writer, not prose; the skeleton outlines map onto 5–12 above.

### 2.2 The post (RD §1.1, §5, §6)

- The first ~140 characters carry the whole claim and one anchored number with its condition; the cutoff length is lore
  (RD §6.1, E4), so plan for the shorter figure.
- Number budget (`INFERRED`, a house choice: no study sets a limit, RD §5 and "does not settle"): one or two numbers in
  the post, each tied to one meaning; a ratio only with both absolutes and the condition in the same line (RD §5,
  Gigerenzer). The July posts carried eight to ten numbers (section 5). The skeleton hooks break this budget (S6.2's
  carries eight numbers, S1.2's four, S5.4's three); rewrite each tier-A hook to one claim and at most two numbers
  (section 6).
- One image, exported per section 3; alt text written. For S1.1, S5.2 and S6.2 the image is a table, and how a table
  becomes an image is the open G10 decision; until it is made, those posts go out without an image, which drops the
  one element that holds dwell (RD §6.1). Decide G10 in step 0 (section 6).
- One caveat sentence with its answer (what it changes), not a caveat list.
- No engagement bait of any kind (RD §6.1, [88], E1). No "agree?", no "comment for the PDF", no polls.
- Link placement: the link penalty is E4 either way (RD §6.2); run the A/B in section 7 on the owner's own posts before
  fixing a rule. Until then, one link, once, near the end (the observed habit of the reachable practitioners, RD §7, E3).
- Hashtags: no evidence of reach gain and some that the feeds were removed (RD §6.2, E4); zero to three, never six.
- A post is a normal submission on HN under the article's plain title; on r/LocalLLaMA the stack table goes in the body
  (RD §6.3–6.4).
- Conflict to record, not resolve here: r/LocalLLaMA bans primarily LLM-generated copy and accepts disclosed LLM polish
  for non-native speakers (RD §6.4). An LLM-drafted article falls outside that rule; one the owner drafts and an LLM
  only edits fits it. Which workflow applies, and therefore whether that channel is open, is an owner decision
  (section 7); the disclosure (section 2.8) must describe the workflow actually used.

### 2.3 Number and uncertainty phrasing (RD §3.1–3.2, §5)

- Ratios: "7.4× (594 vs 80.5 tok/s, 73k depth)"; never a bare "×". Ratios computed for the article are `INFERRED` from
  named rows (AN §6.1).
- Percentages: differences in points ("62.2% vs 73.3%, 11.1 points"), never "11% better".
- Precision: print what was measured and no more; no digits below the run-to-run spread.
- n=1: "single run (n=1); no variance estimate; indicative" and never in a comparative headline. Small n: the n and the
  range or CI. Paired comparisons: the test and its result in words ("not significant, paired t=−1.16").
- Extrapolation: "projected ~X (INFERRED: power-law fit over 18k–73k, 4 points, R² …; N× beyond the data)".
- A fixed hedge lexicon with numbers, reused across articles ("likely (≥2/3 of runs)"); no fresh hedges per article.
- Depth: ≥4 depths, exponent and R² beside the rates, or the single point explicitly scoped (iron rule 16); fewer than
  four depths means no exponent is printed (S2.1, S5.4, S6.2 all have three).

### 2.4 Provenance shown to readers without clutter (iron rule 1; RD §2.4, §3.4)

- The key table carries a provenance column (`MEASURED` with row label, `CLAIMED` with source, `INFERRED` with the rows
  it was computed from). Prose numbers point to a table row by label rather than repeating the tag.
- `INFERRED` and `CLAIMED` are always tagged inline; `MEASURED` is declared once per section as the default ("all
  figures in this section are measured rows of campaign X unless tagged"). Owner approval needed: this is an exception
  to iron rule 1's "tag every number", for reader-facing articles in `docs/articles/` only.
- A provenance footer names the campaign path and the engine build once (the July pieces have this; keep it).
- Data access is conditional on AN §7 item 4 (open; not decided here).
  - *While the repo is private:* print row labels and campaign stamps anyway (stable identifiers for a later release);
    the key table carries the values themselves; the article states that the data is not public yet. Do not write
    "every number links to its row", and do not count on the source-link offset to the AI-label penalty (RD §3.4,
    [43]), which needs sources the reader can open.
  - *If data is published* (public repo, a public mirror of the cited `results/` and findings, or a per-article data
    appendix): every number links to its row, the Reproduce section links the campaign and scripts, and the links
    supply that offset.

### 2.5 Corrections policy (RD §3.3)

- A dated correction at the corrected spot (one line) and a dated entry in the article's Corrections section. Never a
  silent edit; never a rewrite that removes the old claim. Use the repo's marker words (CORRECTED, SUPERSEDED, OPEN
  CONFLICT, NOTE) so the article and its source report agree.
- Policy (not a platform limit; LinkedIn post text can be edited): never silently edit a published post. At slot 1,
  add a dated correction comment, or an edit with a dated "Corrected:" line, to each of the four July posts, linking
  to S1.1, so the errata surface promptly (RD §3.3), not only in S3.1 at slot 7; fix the repo copy too.
- Open conflicts the source reports carry are stated as open in the article, not resolved by choice.

### 2.6 Hype markers to avoid (RD §3.4, §5, §6)

Superlatives and size words ("game-changer", "blazing", "insane", "massive", "unprecedented"); "novel"/"first" without
evidence; "crushes"/"destroys"; unanchored ratios; "up to N×"; projections without a fit range; "free" or "free lunch"
as a headline claim for a result with reps=1; "every" or "any" generalising beyond the measured models and builds;
ALL-CAPS or "!" in titles; self-congratulatory honesty signalling ("the part we're proud of", "honest caveat"); the
honesty is shown by the limits section, not announced.

### 2.7 AI-assistance tells to avoid (RD §3.4, [47], [50])

"delve", "pivotal", "landscape", "tapestry", "unlock", "supercharge", "elevate", "seamless", "robust" outside statistics,
"testament to"; "it's not just X, it's Y" and "not X but Y" corrections of claims nobody made; reflexive groups of three;
trailing "-ing" clauses adding significance; heavy em-dash use; "Here's the thing", "Let that sink in"; vague attribution;
formulaic Challenges/Conclusion sections; excess bold; one-sentence-per-line "broetry"; emoji bullets; a closing question
asking for engagement. A final editing pass strips these before publication; the target audience detects them (E1).

### 2.8 Disclosure line (RD §3.4; FTC [41], Altay & Gilardi [44], Schilke & Reimann [45])

One short block under the byline, plain words, first screen. Required elements, not a wording:
(a) hardware source and any affiliation or material connection, whichever is true (FTC [41]);
(b) who drafted and who edited, and which parts are the author's (measurements, analysis decisions, conclusions); it
must describe the workflow actually used (section 2.2 conflict, owner decision in section 7);
(c) where the data can be checked, per section 2.4: while the repo is private, say that it is not public yet.
Why short and specific: disclosure has a real trust cost (RD §3.4, [45]); being exposed later costs more ([45]); a
specific "edited/drafted only" framing removed the penalty for labelled headlines ([44] Study 2) but not clearly for a
person's own work ([45]); the evidence that a one-line disclosure beats a detailed one is one 40-person preprint
([46]). It is the best-supported option, not a neutral one.

## 3. Chart rules for this repo, and the tools that own them

Iron rule 6: a chart is made by a tool. Owning tools today: `bench/core/report.py` (throughput and agentic campaigns:
`hbar`, `stacked_tokens`, `dumbbell` for ttft→ttfa, `scatter_quality_cost`, `small_multiples`, `heatmap`, `lines` with
end-point direct labels and one y axis, `depth_*`, `conc_*`, `conv_*`, memory panels; a `loglog_fit` that writes the
exponent, R², n and fit range into `appendix.md` but not onto the chart), `bench/quality/make_charts.py` and
`make_charts_detailed.py` (quality campaigns: `hbar` with reference lines, `spread` worst/mean/best, `dumbbell`,
`scatter`, `small_multiples`, `heatmap`, `line_panels` from `inputs/sweeps.json`), `bench/perf/kld_charts.py` (KLD
scorecard dot + CI band, paired-effects forest, typical-vs-mean, with `sources.json` hashes). All three emit theme-aware
SVG that colours through CSS variables (`fill="var(--surface)"`), which matters for rasterisation (G1).

| # | rule (RD §4.3 unless noted) | owning tool today | gap |
|---|---|---|---|
| C1 | The title states the finding with its scope; the subtitle or footer carries provenance (campaign stamp, row labels, fit range) | none: all three hardcode their chart titles (`report.py` "Prefill tok/s vs context depth (p50)", `make_charts.py` per-chart titles, `kld_charts.py` "How far is each arm from …"); only `make_charts.py`'s `sweeps.json` takes a `title` | G6: per-chart title/subtitle override from a spec (e.g. `inputs/chart-titles.json` keyed by chart file) plus a standard provenance footer; until then the long form puts the takeaway in the Markdown caption, and no PNG is exported without G6 |
| C2 | Key comparison as position on a common axis; no area, angle or colour intensity for the claim | `hbar`, `lines`, `dumbbell`, `spread` | G12: `make_charts_detailed.py` `d9_correction.svg` puts the two states in separate panels with independent scales |
| C3 | Bars from zero; small effects as a difference chart with a zero line, not a truncated axis | `lines(ymin0=True)` default; `hbar` from zero | `report.py` draws `conv_ttft`, `conc_ttft` and the sweep VRAM chart with `ymin0=False` (axis starts above zero, which exaggerates on lines too, RD §4.1 [56]): add zero-based or difference-chart variants (part of G2) |
| C4 | No dual y-axes; aligned panels share the x-axis | all three ("each chart has a single axis", appendix text) | none |
| C5 | For n ≤ 10 show every rep with a mean tick; no ±SD bars at n=3 | `kld_charts.py` scorecard dot + CI band only. `make_charts.py spread` does NOT show reps: its worst/best are the extremes over all task replies (tasks × reps), so it mixes task difficulty with rep noise | G5: per-rep dots (per-rep means for quality cells) in `report.py` depth charts and in `make_charts.py` `spread` and `line_panels`; caption `fluctuation.svg` "spread across tasks and reps", never "rep variance" |
| C6 | Depth curves: log-log with original-unit ticks and the exponent and R² beside each line in the long form; linear measured points or gap-ratio-vs-depth on LinkedIn | `report.py` computes the fit for the appendix | G2: fit, exponent and R² in the chart legend; log-log axis option; dashed "projected (INFERRED)" segment (handoff §4.1) |
| C7 | No extrapolation beyond the data without a dashed segment and a fit-range label (iron rule 16) | none draws projections today | part of G2 |
| C8 | Direct labels at line ends; legend only on collision | `report.py lines` (end-point labels); `kld_charts.py legend` | none |
| C9 | At most three accent colours plus grey; small multiples beyond | fixed one-colour-per-entity slots in all three | caller discipline: order and limit the series |
| C10 | CVD-safe palette; meaning never by red vs green alone; add a symbol or word | palettes are per-tool CSS | G7: check the three palettes against Okabe–Ito / a CVD simulator once; add a word or symbol to any verdict colouring (`heatmap`) |
| C11 | One or two annotations on the points that matter | none supports callouts | G8: an `annotate` option (x, y, text) in `lines`/`hbar` |
| C12 | Phone legibility at 1080 px: no text below ~30 px, ticks ≥32 px, title ≥56 px, strokes ≥4 px; check on a phone | SVGs are 720–760 px wide with ~12 px text; scaling them to 1080 px stays far below the target, and enlarging fonts after layout breaks gutters computed from text width (`make_charts.py text_w`/`gutter`) | G1a: a `--feed` layout mode in the chart tools (narrow logical width rendered at 2×, font and stroke scale, series and column filter, opaque light theme) |
| C13 | Opaque light-background PNG at 1080×1350 (4:5) or 1080×1080, ≤5 MB; never SVG or transparent PNG | nothing exports PNG; headless Chrome/Chromium/Firefox are installed | G1b: a thin `svg2png` wrapper around headless Chrome |
| C14 | Alt text on every image: chart form, the one finding, key numbers | none | G9: emit an `alt` line per chart in `appendix.md` |
| C15 | Cold-vs-warm pairs as dumbbells per depth | `report.py dumbbell` is latency-specific (ttft→ttfa) | G3: cold-vs-warm TTFT pair chart from `prefix_mode` rows (handoff §4.1) |
| C16 | Two-arm A/B at N depths as paired zero-based bars with printed values, cost panel beside | `report.py lines` can draw two series over depth; `hbar` prints values for one series | G4: paired bars per depth (arm A vs arm B), optional second panel for the cost metric |
| C17 | A table when readers look things up (decision tables, suspects, incident lists); a chart when the message is a pattern | Markdown tables | none |
| C18 | One chart per post; each long-form chart answers one question | editorial | none |
| C19 | Tables styled as visuals (S6.2 routing table) keep ≤4 columns and ≤8 rows per image, verdict as colour + symbol + word | none renders a table to an image | G10: either render the routing table as a `heatmap`-style SVG from committed rows, or publish it as a document (PDF) page; decide with the owner |
| C20 | Every number a chart prints equals a committed aggregate (`results/summary.json`, `results/results.jsonl`, `scores_*.jsonl`); charts may be regenerated only on the box that holds `tmp/` | `kld_charts.py` refuses `tmp/` (its inputs are all committed). `make_charts.py` reads `tmp/outputs.jsonl` and `tmp/vram.jsonl` by design and builds its config list from `outputs`; `report.py` reads GPU CSVs from `tmp/**` for the memory column CLAUDE.md requires, so a refusal would disable both | G11: a check that compares the charted values against the committed aggregate and fails on a mismatch, not a `tmp/` refusal |

Gaps, named once:

- **G1 PNG export for LinkedIn** (blocks every tier-A hero image), in two parts. **G1a**, in the chart tools: a
  `--feed` layout mode (narrow logical width rendered at 2× to 1080 px, the C12 font and stroke sizes, a series/row and
  column filter for the per-article phone variants, opaque light theme). Layout has to happen at generation time;
  enlarging fonts at rasterisation breaks the tools' text-width gutters, and the phone variants are series selections
  only the tool can make. **G1b**: a thin `bench/core/svg2png.py` around headless Chrome (installed; it renders CSS
  variables, `prefers-color-scheme` and system fonts natively, so no new dependency and no variable-inlining step) that
  writes `results/charts/png/<name>-1080.png` and a 4:5 variant and refuses an output over 5 MB. Without G1 no post
  image exists except the one PNG already in `docs/articles/assets/`.
- **G2 exponent in the chart** (S1.1's depth statement in later series; S4.x): `report.py` already fits; print k and R²
  with the fit range in the series label, offer `--loglog`, draw projections dashed; zero-based variants of the TTFT
  line charts (C3).
- **G3 cold-vs-warm pair chart** in `report.py` (S2.1 hero).
- **G4 paired-bar A/B per depth with a cost panel** in `report.py` (S5.4 hero). It must (a) read several arm files,
  (b) key series by arm (label prefix), not by `engine`, (c) take depth from `prompt_tokens` or a `-NNNNN` label
  suffix (`label_depth()` parses neither today), (d) compute the mean of `kind=request` rows, print it, and draw every
  rep as a dot. The printed statistic must match the quoted one: the aggregate rows hold p50s that differ from the
  skeleton's means (section 4, S5.4).
- **G5 per-rep dots** in `report.py` depth charts when reps ≤ 10, and per-rep means in `make_charts.py` `spread` and
  `line_panels` (C5).
- **G6 title/subtitle override and provenance footer**, **G7 CVD check**, **G8 annotations**, **G9 alt text**,
  **G10 table-as-image decision**, **G11 value check against committed aggregates** as above.
- **G12 `d9_correction.svg` on a shared axis** (S1.2 hero): `make_charts_detailed.py` d9 as paired dots or a dumbbell
  per cell, voided → clean, on one zero-based 0–100 axis, values printed, full labels, no emoji, states distinguished by
  marker as well as colour.
- **G13 column filter** in `make_charts.py` heatmaps (`objective_breakdown.svg` phone variant, C19).

No hand-made chart is proposed anywhere in this plan. Two non-chart graphics the skeletons mention (a stack diagram in
S1.1, a timeline in S5.2) have no owning tool; this plan replaces both with tables (section 4) and states the gap.

## 4. Per article

Format per article: reader and decision; structure (headings as instructions); lead numbers with status; visual plan
per visual (data source, form, title pattern, annotations, phone variant, tool or gap, misreading risk); what stays a
table; what not to visualise; credibility risks.

### S1.1 — One 32 GB AMD card and the rules we measure by (slot 1)

- **Reader and decision.** An infrastructure engineer or CTO deciding whether the series' later numbers can be trusted
  and what a usable local-LLM measurement must carry. The decision: adopt the measurement rules, or at least read every
  later number through them.
- **Structure.** Headline as a scoped claim about rules, not hardware marketing. Stack-as-of table immediately (the
  skeleton's "The box" and "The stack and the current models" become one table plus one paragraph; S1.1 is the link
  target that resets the stale July stack line). Then one section per rule, each headed by the rule as a finding, each
  with its incident and the guard it left (skeleton outline 3–8). Limits: what the rules do not prevent (S1.4 exists).
  Reproduce: where the rules live (`CLAUDE.md` iron rules, `GUIDE.md`). Corrections section present. Status of the July
  posts as a dated paragraph, not an apology.
- **Lead numbers.** Depth flips the gap: 901 vs 469 tok/s @18k; 594 vs 80.5 @73k; exponents −0.294 vs −1.324, R² 0.992 /
  0.961 (quotable; the 164k column only as `INFERRED` with the 18k–73k fit range). Warm vs cold 13.7–17.4× TTFT
  (quotable as two separate engines' figures; no warm winner). Sampled peak 31918 MiB of 32624, GTT 2841 MiB, 0 failures
  (quotable; spill cause OPEN, say so). Silent holder: llama-swap 30 343 of 32 624 MB, result invalidated (quotable as the
  doc's statement). Unsampled 29.0 GiB at 200K f16 (quotable only as the unsampled counter-example). Hybrid KV 64 KiB/tok
  vs 260 assumed (`INFERRED`, quotable with tag). Radiance 1.16.0 vs 1.17.0 (fix first: `versions.md` has no 1.17.0 row).
- **Visuals.**
  1. Rule → incident → guard table (the hero). Source: the skeleton's outline and Key numbers; each incident cell cites
     its doc. Form: table, ≤4 columns (rule, incident with its number, guard, where it lives). Title pattern: the thesis
     as a sentence. Phone variant: if rendered as an image (G10), split into two pages of ≤8 rows; otherwise a text table
     in the long form only and the slot-1 post goes out without an image (section 2.2: decide G10 in step 0). Tool: Markdown; image rendering is G10. Misreading risk: a reader
     takes the table as "all incidents" (S1.4 says otherwise); the title must scope it to "the incidents behind the rules".
  2. Stack table (replaces the skeleton's hand-made stack diagram; iron rule 6c: no tool owns diagrams, and a table
     serves the lookup reader better, RD §4.3 rule 17). Columns: layer, component, version, how it is pinned.
  3. Optional depth-gap chart (the 18k–73k llama.cpp vs hipfire prefill pair). Source: the numbers are in
     `docs/findings/hipfire/2026-09-10-0100-hipfire-final-analysis.md` §3.2 as hand-made tables; the campaign
     `campaigns/investigation/2026-09-10-0100-hipfire-engine-evaluation/results/*.jsonl` files hold `meta`, `warmup`,
     `run` and `summary` rows with `prefill_tok_s`, `ttft_ms` and `usage.prompt_tokens`, but only at two prompt sizes
     (a short fixture and one long-context point); the four-depth curve of §3.2 has no committed rows, and there is no
     `results/charts/`. Not ready: commit the curve rows (handoff §4.3) or defer this chart to the S4 series, where it
     belongs. If drawn later: `report.py`
     `depth_prefill` with G2 (exponent in legend, log-log), both engines, dashed 164k projection labelled `INFERRED`.
     Phone variant: linear measured points or a gap-ratio-vs-depth panel. Misreading risk: log axis read as linear
     (RD §4.1, [63]); the 164k projection read as measured.
- **Stays a table.** The stack; the rules; the incident list; the model-checkpoint disambiguation (Qwen3.6 vs 3.8,
  Ornith 1.0 vs 1.5).
- **Do not visualise.** Any VRAM number as a bar beside a calculated one (iron rule 7); the 164k projection as a point.
- **Credibility risks** (skeleton Do-not-claim + RD §2.4): claiming the rules prevent all errors; telling CLAUDE.md-only
  incidents (they belong to S1.3); giving swap as "none"; presenting the 164k projection as measured; printing GUIDE's
  stale pins (b9949/b9950, `/home/dev/models/gguf`) as current; a stack line without an "as of" date; a disclosure line
  missing on the opener that every later post links to.

### S2.1 — Prefix reuse, not raw prefill, decides agentic latency (slot 2)

- **Reader and decision.** An engineer benchmarking or serving an agentic coding workload on a local card. Decision:
  measure and compare engines on warm-prefix turns, and check that the cache is there, instead of comparing cold prefill.
- **Structure.** Headline: the warm-vs-cold pair with its condition. Summary: one concrete request shape (a 32K turn,
  cold vs warm) before the general claim (RD §5, concrete first). Key table: cold TTFT, warm TTFT, ratio (`INFERRED`),
  engine, model, build, prompt size, what was cached, per row (the skeleton's rows 2–7). Sections per the skeleton
  outline 1–8; "The artifact" (the 200 tok/s floor) is the hook's refutation and comes first; "Where the cache is not
  there" is the loss section (RD §2.1 rule 2); "What we have not measured" is the answered-limits section (appending
  thousands of tokens to a cached prefix on llama.cpp is unmeasured: say what it would take). Metric definition box:
  TTFT as measured by the prober (client side), prefill tok/s as prompt tokens / TTFT, so the two are not confused
  (RD §2.2, [22]).
- **Lead numbers.** 42.66 s → 3.12 s, 13.7× at 32K, llama.cpp b9950, Qwen3.6-27B, identical prompt (quotable). Cold
  830.8 / 756.3 / 666.1 tok/s at 8K/32K/64K (quotable; 3 depths, no exponent). Partial ≈ full: llama.cpp 3.341 vs 3.357 s,
  Radiance 2.526 vs 2.428 s, cold 38.167 / 44.312 s (quotable; no winner). Radiance 43.93 s → 2.53 s, 17.4× (quotable).
  Sly turn 8: 15.1 s for 15,084 new tokens vs 90.2 s cold for 135,689 (quotable as illustration, not size-matched).
  MRCR 551 s → median 39.5 s, ~12–14× (quotable, naming which ratio and whether the cold load is in it). hipfire two
  agents: 52.4 s per follow-up, same as cold (quotable; pin hipfire 0.3.0-beta).
- **Visuals.**
  1. Hero: cold vs warm TTFT at 32K on llama.cpp, plus the cold 8K/32K/64K points. Source:
     `campaigns/perf/2026-07-13-0733-27b-serving-substrate/results/results.jsonl`, fields `label` (`pf-cr8000`,
     `pf-cr32000`, `pf-cr64000`, `warm-cr32000`), `ttft_s`, `prompt_tokens`, `prefix_mode`, `rep`, `engine`. Form: a
     dumbbell row per depth (cold hollow, warm solid) with the ratio printed as a label; three cold-only rows and one
     cold/warm row. Title pattern: "Prefix caching cuts time to first token from X s to Y s at 32K (Qwen3.6-27B,
     llama.cpp b9950, identical prompt)". Annotations: the ratio at the 32K row; "cold only" on the other rows. Phone
     variant: the 32K pair alone as two zero-based horizontal bars with values printed (1080×1080). Tool: G3 in
     `report.py`, plus G6 for the title (no cold-vs-warm chart exists; the `conv_*` charts need a conversation probe, which 0733 is not).
     Misreading risk: the warm figure read as "any follow-up turn is 3 s" (only an identical prompt was measured);
     the three cold points read as a curve (no exponent at 3 depths, and lines between them imply interpolation,
     RD §2.1 Hoefler rule 12: draw points, not a fitted line).
  2. Growing-conversation illustration: `campaigns/perf/2026-10-22-1324-vllm-sly-mxfp4-depth/results/charts/conv_ttft.svg`
     and `conv_prefill_new.svg` (and the 1406 twins). Source fields: `conv_ttft.svg` is per turn from the `mx-conv` rows.
     Use as the "same lever on vLLM" illustration only; the appendix notes an interrupted turn 8 rep 1 excluded (rule 18),
     and the caption must say so. Title must state model (Qwen3.8-27B MXFP4), engine (Sly) and that turns are not
     size-matched to the llama.cpp pair. Tool: existing `report.py` output, but not export-ready: `conv_ttft.svg` starts
     its y axis above zero (`ymin0=False`, C3) and `conv_prefill_new.svg` is a depth curve with no exponent on the
     chart (C6); both need G2 and the C3 fix (plus G6 for the title) before a PNG via G1, or stay in the long form only
     with the axis caveat in the caption. Misreading risk: the two engines' figures merged into one comparison (the
     skeleton's Do-not-claim); the truncated TTFT axis exaggerating the turn-to-turn change.
- **Stays a table.** The seven rows of engines × ratios; the "where the cache is not there" list (hipfire alternating
  agents, settings that defeat the cache); the metric definitions.
- **Do not visualise.** A single chart that puts 13.7×, 17.4× and 15.1-vs-90.2 s side by side; any warm-TTFT winner;
  the MRCR ratios as bars (three ratio definitions).
- **Credibility risks.** Appending to a cached prefix on llama.cpp is unmeasured; the 1055 doc carries eleven internal
  conflicts, so only its named findings 17 and 23 are quoted; the llama.cpp numbers are b9950 and Qwen3.6-27B, not
  b11448 or Qwen3.8-27B; two agents sharing one server was measured on hipfire only; "warm" must define what was cached
  and how many tokens changed (RD §4.4 pitfall).

### S1.2 — When the ruler is broken (slot 3)

- **Reader and decision.** Anyone who grades or probes model output with a harness. Decision: which cheap guards to add
  (grader self-test, scorer floor check, cache defeat, gate verification, measured not calculated capacity, variance
  before effect).
- **Structure.** Headline as the hook's claim (same answers, two grades). Summary: the thesis (instrument, not model).
  Key table: incident, wrong reading, corrected reading, guard, doc (the skeleton's seven rows). One section per
  instrument failure (outline 1–6), each ending with its guard; outline 7 "The guards" as a lookup table; limits
  answered (the guards did not catch everything since: S1.4). Narrative is allowed here (RD §5, two-sided by
  construction) with the evidence within a paragraph of each story.
- **Lead numbers.** 24–33% → 67–79%, 10 cells, same 120 answers (quotable). Scorer floor 0.1106 → 0.00176, arm d 0.167 →
  0.0638 (quotable; pre-fix from the audit file). Cache vs cold 18.5 vs 805–843 tok/s, "a 45× correction" (quotable;
  805.65 = Qwen3.8-27B Q4_K_XL, 843.33 = Qwen3.6-27B Q4_K_M; no model named for 18.5). This plan is stricter than the
  skeleton's status here: the 45× is a ratio, `INFERRED` from 805.65 or 843.33 over 18.5, and the 18.5 row is not in
  the repo, so quote it as the doc's statement or with that tag and say so. Gate miss: 4 of 5 samples
  overwrote `hu.ts`, all six gates green (quotable). Between-block shift 318.3 → 566.5 s, +78% (quotable; population SD).
  KV formula: 260 vs 64 KiB/tok; dense formula ~55–59K vs 200K loaded, ~3.4× under-call (`INFERRED`, quotable; never
  the doc's voided "8–11%"). 200K f16 load in 31 s (quotable as the banner's `MEASURED` statement; no committed row);
  29.0 GiB unsampled (only as unsampled).
- **Visuals.**
  1. Hero: the grader incident. Source: `campaigns/quality/2026-07-13-1657-27b-quality-at-depth/results/charts/detailed/d9_correction.svg`
     (exists; the doc says it is the only place the voided numbers appear), built by `make_charts_detailed.py` from
     `scores_typescript.orig.jsonl` vs `scores_typescript_regraded.jsonl` (fields `config`, `score`, `rep`, `task_id`,
     `hard_pass`). Checked 2026-11-24: `d9_correction.svg` is two `hbar` panels with independent scales (its subtitle
     says "each panel has its own scale"), so voided and clean bars are drawn at near-equal length and the jump the
     article is about does not show. It fails C2, separates the two states by red vs green only (C10), has an emoji in
     the title and truncates the cell labels. Needed form: paired dots or a dumbbell per cell (voided → clean) on one
     shared zero-based 0–100 axis, both values printed, full labels (G12). Title pattern: "The same 120 answers scored 24–33%
     under a grader whose vitest step never ran, 67–79% once it did (10 cells)". Annotation: "grader fixed" marker.
     Phone variant: one cell's pair as two bars, or the whole set as ten dumbbells at 4:5. Tool: G12 + G6 + G1 (the
     existing chart is not usable). Misreading risk: the chart read as a model improvement.
  2. Fluctuation illustration: `campaigns/quality/2026-07-14-0000-hardest-tasks-27b-vs-35b/results/charts/fluctuation.svg`
     (`make_charts.py spread`). Its worst/best are the extremes over all task replies (tasks × reps), not the three
     reps, so it does not satisfy C5 and must be captioned "spread across tasks and reps", never "rep variance".
     Source: `scores_typescript.jsonl` of that campaign. Caption must also say it is a different campaign from the §3.4
     runner rows (illustration only).
  3. KLD scorer-floor illustration: `campaigns/perf/2026-11-09-1825-27b-arms-kld/results/kld-final/charts/` (kld-effects,
     kld-typical-vs-mean, from `kld_charts.py`; fit judged by name). Use only if the §2 story needs a picture of the
     corrected statistic; the pre-fix floor (0.1106) comes from an audit file, so a before/after chart has no committed
     "before" row and is not drawn.
- **Stays a table.** The seven incidents; the guards; the reference-ladder caveat (74/85/95 vs 81/91/94 are different
  task sets and are not merged).
- **Do not visualise.** The cache-vs-cold bar pair (the 18.5 tok/s sweep is not in the repo; a bar with no committed row
  violates C20 and iron rule 1); the 29.0 GiB as usage; any "between Haiku and Sonnet" ladder.
- **Credibility risks.** Attributing 18.5 tok/s to a named 27B; mixing reference ladders; saying vitest failed because of
  memory pressure (the doc tags it `INFERRED`, trigger unlogged); implying the guards caught everything since; the
  "45×" must be `INFERRED` from named rows with one of them absent from the repo (say so, or quote the doc's statement).

### S5.4 — One flag, 6.6×: where vLLM's MoE decode gap came from (slot 4)

- **Reader and decision.** A vLLM-on-ROCm operator serving a 35B-A3B MoE in MXFP4. Decision: set
  `--moe-backend triton_unfused` (and accept its prefill and KV cost) or keep the default.
- **Structure.** Headline: the two decode figures and the condition, with the ratio after them. Summary: the diagnosis
  as a prediction and its test (outline 2–3), the cost (outline 4) in the same screen as the gain (RD §7 cross-case
  pattern). Key table: arm, depth, decode tok/s (mean of 3), prefill change, KV capacity, step time (`INFERRED`), row
  label. "The verdict we got wrong" (outline 5) is the correction section's content and is dated. "Other defaults that
  cost" (outline 6) is the generalisation, scoped. Limits answered: correctness is unchecked (say what check is planned,
  AN §7 item 2), 3 depths so no exponent (say what a 4th depth would add), MTP on the new backend untested.
- **Lead numbers.** EMULATION 16.6 / 15.4 / 15.8 vs `triton_unfused` 110.2 / 92.9 / 67.3 tok/s at 10k/50k/100k, mean of
  3, Sly 1.9.1, DFlash K=7, ctx 262000, 210 W, 256 tok (quotable). 6.6× = 110.2 / 16.6 at 10k (`INFERRED` ratio of
  rows `dflash-unfused-10000` and `dflash-k7-10000`, quotable as such). Step time ~173 → ~27 ms (`INFERRED`, quotable).
  Cost: prefill −14–21%, KV 305,666 → 448,702 tokens (quotable; short replies). Fallen verdict: Ornith 1.5 w4a8 on native
  Radiance 1.16.0, MTP K=3: 219.8 / 205.0 / 174.5 tok/s (quotable; model and engine change together). 100k EMULATION: use
  15.8 (mean of 3), never 14.22 beside it. 27B reference on Sly: do not quote (open conflict across three docs).
- **Visuals.**
  1. Hero: the flag A/B at three depths. Source: `campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/results/2026-11-04-1557-35b-perf-10k-50k-100k/`,
     checked 2026-11-24: the campaign root has no `results.jsonl` or `results/charts/`; the arms sit in two files,
     `dflash-k7/results.jsonl` and `dflash-unfused/results.jsonl`, each with labels `dflash-k7-{10000,50000,100000}` /
     `dflash-unfused-{10000,50000,100000}`, three `kind=request` rows per label (`decode_tok_s`, `prefill_tok_s`,
     `rep`, `prompt_tokens`) and one `kind=aggregate` row of p50s. Both arms carry `engine: vllm` and `depth` is null.
     Statistic trap: the quotable figures are means of the three request rows; the aggregate rows `report.py` charts
     hold p50s that differ, and at 100k the p50 is the 14.22 the skeleton bans beside 15.8. A chart drawn from the
     aggregates would contradict its own title and the 6.6×. Form: paired horizontal bars per depth, zero-based, the
     mean of the request rows printed, the three reps as dots on each bar (C5), a second aligned panel for prefill
     tok/s (the cost) sharing the depth rows. Cost panel values come from the same rows, not from settings.md: mean
     prefill tok/s (`MEASURED`, request rows of the two files above) `dflash-k7-10000` 5739 → `dflash-unfused-10000`
     4946, `dflash-k7-50000` 4740 → `dflash-unfused-50000` 3721, `dflash-k7-100000` 3679 → `dflash-unfused-100000`
     3175, i.e. −13.8% / −21.5% / −13.7% (`INFERRED`); do not print the settings.md range "−14–21%" beside the panel,
     since the 50k step rounds to −22%. Title pattern:
     "One vLLM flag: 35B-A3B MXFP4 decode 16.6 → 110.2 tok/s at 10k (Sly 1.9.1, R9700); prefill cost in the second panel"
     (G6 for the title). Annotations:
     the `INFERRED` ratio at the 10k row only; "3 depths, no fit" in the footer. Phone variant: the 10k pair alone, two
     bars, 1080×1080, the cost in the subtitle. Tool: G4 in `report.py` as specified in section 3 (multi-file input,
     arm-keyed series, depth from `prompt_tokens` or the label suffix, mean of request rows); its `lines()` could draw
     two series over depth, but three points joined by lines imply a curve, it keys by `engine`, and `hbar` prints
     values for one series only. Misreading risk:
     "the GPU is 6.6× faster"; the 10k ratio read as holding at 100k (the rows narrow with depth; print the three pairs,
     not one ratio); the flag read as endorsed by AMD or vLLM.
  2. Optional §5 support: `campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/results/2026-11-04-1740-27b-sly-baseline/comparison/charts/{depth_decode,depth_prefill}.svg`
     (exist, `report.py`). They back the "fallen verdict" only; the 27B reference carries an open conflict, so these
     charts are not used for a 27B number.
- **Stays a table.** The arms with their full configuration; the "other defaults that cost" list; the cost of the flag.
- **Do not visualise.** A fitted exponent (3 depths); a Radiance-vs-Sly bar (model, engine, format and activations
  change together); the quarantined ROCM_ATTN 2.8 tok/s row (rule 18); "35B vs 27B 2×" (needs a 27B reference the docs
  do not agree on); any quality figure (untested).
- **Credibility risks.** Output correctness of `triton_unfused` unchecked (only a sanity prompt); the flag is a community
  model card's recommendation (`CLAIMED`), not AMD's or vLLM's; the no-drafter and MTP arms do not measure backend cost
  (0 CUDA graphs captured); the headline must not read as a vendor-style "up to" claim (RD §7, AMD blog anti-pattern):
  one sentence, one baseline, absolutes first.

### S6.2 — What to hand a free local model, and what not to (slot 5)

- **Reader and decision.** An engineer running a cloud coding agent who could route sub-tasks to a free local 35B-A3B
  worker. Decision: which job types to route locally, which to review, which to keep on the cloud model.
- **Structure.** Headline: the rule in one sentence (script-checkable output: yes; judgement, completeness, retyping:
  no). Summary: the two hook numbers side by side with their n. The routing table as the key table (use / review /
  avoid; evidence cell with n; provenance column). Sections per outline 1–7; "Knobs" carries the inert effort setting;
  "Speed and capacity" is scoped to three depths and no curve; "Haiku as the complement and as grader" states that Haiku
  wall times are API latency and that Haiku medium ran ~5 h later. Limits answered: n=1 arms (what a rerun would settle),
  no coding quality (where that lives: S3.x), thinking-off untested.
- **Lead numbers.** 32 of 35 facts on the exact line, 0 fabricated, 117k tokens, 7 reports, n=1 per size (quotable).
  Verdicts on 4 deep reports: Ornith 8/12, 9/12 vs Haiku 12/12, 11/12 (quotable only beside the 6-report row). Six
  reports: 13 → 14 vs 16 → 14 of 18 across two blind passes (quotable; the hook must not imply a gap on every verdict).
  JSON questions: score 1.0 at S, M, L to 131k; 17 s vs Haiku max 68 s (quotable; name the comparison). Retyping a 6k
  document: one clean run in 480 s, 69k generated tokens, two more cut at 600–720 s; Haiku max 242 s (quotable; the cut
  runs are named as cut, not rows). Effort setting inert: identical token counts for low/medium/high/xhigh/invalid at
  temp 0 (quotable). Error classes in a 340k log: Ornith 16, 16 and 21 of 21 over three runs vs Haiku 21 of 21 (quotable).
- **Visuals.**
  1. Hero: the routing table. Source: the skeleton's rows, each cell citing `docs/findings/workers/2026-11-04-2207-…`,
     `2026-11-05-0814-…`, `2026-11-06-0930-ornith-manual.md`, `2026-11-06-0930-haiku-manual.md`. Form: table, ≤4 columns
     (job, verdict as colour + symbol + word, evidence with n, source), ≤8 rows per image. Title pattern: "Where a free
     local 35B-A3B is good enough as a worker, and where it is not (n=1 per cell)". Phone variant: two 4:5 pages (use /
     avoid) if rendered (G10); otherwise long-form only. Tool: G10. Misreading risk: a green cell read as a ranking;
     the n hidden behind the colour (C19 requires the n in the cell).
  2. Optional Ornith vs Haiku per-use-case bar pair. Not ready: the workers campaigns
     (`campaigns/workers/2026-11-04-2207-docanalysis-ornith-vs-haiku`, `…/2026-11-05-0320-ornith-usecases`) have no
     `results.jsonl` and no `results/charts/`; the figures live in `README.md`, `judge/`, `capture/` and the manuals.
     Commit the ledger as rows (handoff §4.3), then teach `make_charts.py` or `report.py` that input (the skeleton's
     stated gap). Until then, no chart.
- **Stays a table.** Everything in this article; the speed figures at three depths (no curve); the capacity plan
  (`INFERRED` ~100k per session).
- **Do not visualise.** n=1 arms as bars that imply a ranking; Haiku wall times as engine speed; a speed curve from
  three points; the "~110k / 7 docs per session" as measured.
- **Credibility risks.** "Matches Haiku on judgement" (4-report gap) and "loses on all verdicts" (6-report tie) are both
  wrong readings of the same data; anything about Ornith-1.0-35B or coding quality; thinking-off as safe; the hook's two
  numbers imply a general gap unless the 6-report row sits beside them.

### S5.2 — A random GPU memory fault, a cleared bit 44, and one environment variable (slot 6)

- **Reader and decision.** A ROCm/vLLM operator whose engine hangs on some boots while `/health` answers OK. Decision:
  set `HIP_FORCE_DEV_KERNARG=0` defensively and stop trusting `/health` as liveness; how to diagnose a similar fault.
- **Structure.** Narrative order is right for this piece (symptom → suspects → pointer log → fix → sibling → rule →
  history), with the evidence inside each step (RD §5). Summary states the fault rate as approximate counts from one
  session, the fix result as small n, and the luck probability as `INFERRED`. Key table: dated events (date, action,
  result, source). Limits answered: root cause not proven (one pointer log; what would prove it), fix verified on kernel
  -34 only (-38 gate open; what the gate is), llama.cpp ROCm `-fa on` fault is a sibling, not the same bug. The "fix →
  rule → history" section is the corrections section for the recipe (demoted 2026-10-24, first committed without the
  variable 2026-10-25 `fc10188`, set again 2026-11-17).
- **Lead numbers.** ~12 of ~21 boots faulted without the fix (quotable, approximate, "this session"). 3/3 boots × 4 Claude
  turns, 0 faults, +1 clean via llama-swap (quotable as small n). ≈8% then ≈3% chance of clean boots by luck (`INFERRED`,
  quotable with tag and boot count). `0x7c930da00000` read at `0x6c94bc6a2000` (measured once; cause `INFERRED`). Hang
  while `/health` OK: 387 s; ~6.5 min; 5–16 min (quotable, one source per figure). Speed with the fix: decode median
  111–150, prefill median 2.4–3.0k tok/s from 10 s log windows (quotable; not a probe, not depth-matched, not a benchmark).
  Recipe drop: decided 2026-10-24, committed 2026-10-25 (quotable; name which date is which).
- **Visuals.**
  1. Dated event table (replaces the skeleton's hand-drawn timeline; no tool owns diagrams, iron rule 6c stated; a table
     serves the lookup reader, C17). Columns: date, event, evidence, source. Phone variant: one 4:5 page if rendered (G10).
  2. Suspects table: suspect, test, outcome (fell / stands), source. Table only.
  3. The pointer evidence as a two-line code block in the long form (the two addresses and the differing bit), not a
     figure.
- **Stays a table.** Everything.
- **Do not visualise.** The fault rate as a bar or percentage (approximate counts, one session; a bar implies a
  probability); the 0023 speed figures as a benchmark chart; a Sly-version comparison (1.8.1/1.9.1 behaviour without the
  variable is a different claim).
- **Credibility risks.** Claiming the root cause is proven; claiming the fix holds on kernel -38; equating the llama.cpp
  ROCm `-fa on` fault with this bug; the A-tiled path as cause (refuted); the `/health` finding generalised beyond the
  engines observed; the narrative outrunning the evidence (keep each claim within a paragraph of its source).

### S3.1 — The free lunch at 128k: what survives at depth (slot 7, carries S3.0)

- **Reader and decision.** An operator configuring Qwen3.6-27B or Qwen3.6-35B-A3B for ~130k-token TypeScript work on
  llama.cpp b9950. Decision: reasoning budget, sampler recipe, quant, and whether to re-run.
- **Structure.** Opens with "What July said, and what was wrong in it" as a dated correction section placed first (the
  S3.0 corrections: this is where the published pieces' errata become visible to readers, RD §3.3). Headline avoids
  "free lunch" as a claim (section 2.6); the title pattern states the budget result with its n and depth. Key table: the
  skeleton's seven rows with n (reps=3 or 2 where stated), t statistics in words, and the CORRECTED-note status where a
  row carries one. Sections per outline 2–8; "Quant is an honest null" is the null-result section (RD §3.2); "The wall,
  and the lever that works" names lint and types as the limiter (RD §2.1, Gregg); "A config and its limits" is the scoped
  recommendation with its open items (GTT spill OPEN; q8_0 at 128k only after validating stateful/parser tasks).
- **Lead numbers.** 27B budget 4096 → 16384 at ~132.9k: +0.3 pts, t=0.37; +60 s (156.9 → 216.7 s) (quotable). 27B curve
  at 64k/128k: 68/75/79 · 68/73/73 for 1024/2048/4096, reps=2 (quotable). 35B rb4096 vs rb16384: 73.3 vs 77.5, Δ −4.3,
  t=−5.45, significant (quotable with the CORRECTED notes; one of 13 comparisons, marginal under Bonferroni per the doc).
  General preset vs coding recipe (35B): 62.1 vs 77.5, −15.4, t=−3.41 (quotable). Quant ladder 78.3 / 69.8 / 76.5 / 80.9,
  max |t| 1.98 (quotable as a null only). Wall: lint 0.36, types 0.47 vs tests 0.84; rerun +4.6 to +17.5 (quotable). 35B
  vs 27B speed: 60.9 vs 156.9 s at budget 4096 (2.6×; 3.5× vs Q6_K 212.6 s); decode 115.7–120.2 vs 32.6–46.1 tok/s;
  at 16384 ~1.6× / ~2.2× (96.2 s, `INFERRED`) (quotable with the budget named).
- **Visuals.**
  1. Hero candidate A: the wall. `campaigns/quality/2026-07-14-0000-hardest-tasks-27b-vs-35b/results/charts/objective_breakdown.svg`
     (exists; `make_charts.py`, from `scores_typescript.jsonl` `objectives`). It is a config × objective heatmap (14
     config rows, seven objective columns, red/green/amber cells with the values printed), so C3 and C9 do not apply;
     check it against C10 (red vs green, mitigated by the printed values; add a symbol or word, G7) and C19 (≤4 columns,
     ≤8 rows per phone image). The phone variant selects the recommended cells via `--order` (it filters rows) and keeps
     lint, types and tests only, which needs a column filter (G13); G6 for the title. Title pattern: "At ~133k the wall is lint and types, not tests (lint 0.36, types 0.47, tests 0.84)".
  2. Hero candidate B: budget at ~132.9k as connected lines. To make with the owning tool: `make_charts.py --campaign
     <hardest-tasks dir>` plus an `inputs/sweeps.json` declaring two series (27B: `un-d128-f16-rb4096`,
     `un-d128-f16-rb16384`; 35B: `a3b-d128-f16-rb4096`, `a3b-d128-f16-rb16384`, `a3b-d128-f16-rbmax`) over the budget
     axis, metrics `ts_score`, `ttlt_s` (and `ts_hardpass`). Source: `scores_typescript.jsonl` (`config`, `score`, `rep`,
     `hard_pass`) and the latency fields the tool reads (`ttlt_s` comes from `tmp/outputs.jsonl`, local to this box; the
     committed cross-check is `results/summary.json` `ttlt_s` per cell, C20). C5: the tool's `line_panels` draws means;
     with reps=3 the three per-rep means must appear as dots (G5 in `line_panels`). Pairing with `fluctuation.svg` does
     not satisfy C5: its spread is across tasks and reps, not reps. Title pattern: "Quadrupling the 27B's budget at ~133k moved quality 0.3 points
     and cost a minute; the 35B gained 4.3 (n=3)". Annotation: "not significant (t=0.37)" on the 27B pair; "significant,
     1 of 13 comparisons" on the 35B pair. Phone variant: the two-point 27B pair as dots with the time panel beneath,
     4:5. Misreading risk: a two-point line read as a curve; the 35B effect read as robust; "unlimited" placed on a
     numeric axis (use a categorical tick).
  3. Supporting: `rerun_value.svg` (a hard@1 vs hard@N pair, not a rep display), `fluctuation.svg` (spread across
     tasks and reps; not C5), `detailed/d2_quant_quality.svg`,
     `quality_vs_time.svg`; `campaigns/quality/2026-07-13-1657-27b-quality-at-depth/results/charts/detailed/d2_budget_depth_quality.svg`
     and `d3_budget_depth_cost.svg`; July recap `campaigns/quality/2026-07-13-1138-27b-quality-tuning/results/charts/reasoning_budget_sweep.svg`
     (its PNG is the only one in `docs/articles/assets/`; it must be re-exported through G1 for size and re-captioned with
     reps=1 and the S3.0 corrections).
- **Stays a table.** The seven key rows; the quant ladder (a null is best read as numbers); the recommended config with
  its open items; the reference ladder caveat.
- **Do not visualise.** A quant ranking (5 tasks resolve only ≳12 pts); sampler results for the dense 27B (none exist);
  the MTP acceptance figures (OPEN CONFLICT); anything about Qwen3.8-27B, Ornith 1.5 or Qwen3.5-35B-A3B (not in the data).
- **Credibility risks.** The MoE budget effect as robust; "local is close to Haiku" (the ladder is one-shot at ~550–620
  tokens); any config as safe unattended (GTT spill OPEN); q8_0 KV as fine at 128k; the budget optimum "falls with depth"
  (SUPERSEDED); the 7 → 20% hard-pass gain as a 35B property; Qwen's 32,768 as tested (`INFERRED`: it does not fit);
  the stack line (b9950, kernel 6.17, Qwen3.6) presented as current.

## 5. Critique of the four published pieces' form (input for the correction session; form only)

Read: `docs/articles/2026-07-16-{27b-coding-model-on-one-amd-card, assumptions-vs-reality,
reasoning-budget-and-how-we-know, reasoning-budget-free-lunch}.md` and the four posts under `docs/articles/linkedin/`.
Their numbers are being fixed separately (S3.0) and are not re-checked here.

**Keep**

- Finding-first opening paragraphs with the number and the setup in the first screen (RD §1.1).
- "The box" / setup block near the top with versions (RD §2.4); the key table before the prose; the code block that
  applies the result; the provenance footer; the "What we haven't proven" section's existence; the self-correction
  narrative in two pieces (RD §3.3, §5: two-sided and refutational by construction).
- Post form: hook-first, the setup in one line, a caveat present, no emoji bullets, no engagement bait.

**Change**

1. Headlines carry the hype pattern the research warns against: "the setting that gives you 2.25x for free", "The Free
   Lunch Hiding in Every Reasoning Model's Default Settings", "free lunch" twice. The ratio sits in a title with no
   absolute pair; "every" generalises past two builds of one model at reps=1 (section 2.6; RD §2.1 Hoefler rule 1,
   §7 AMD/Unsloth anti-pattern). Replace with scoped finding titles.
2. One section ("Why this isn't AMD-specific") argues hardware independence from mechanism with no measurement; that is
   an `INFERRED` claim written as fact (iron rule 1; RD §2.4 "pick the workload where you win and generalise").
3. The posts' recommendation ("--reasoning-budget 2048 for real workloads"; "2048 for real agentic depth") extrapolates
   beyond the shallow-prompt data without a tag; mark it `INFERRED` or remove it (section 2.3).
4. The Limits sections list caveats without answers ("reps=1", "shallow prompts only", "10 of 13 configs ran"); the
   evidence says bare caveats weaken and answered ones persuade (RD §5, [82]). Each limit gets "what it changes" or "what
   we did".
5. Honesty signalling in the prose ("Three honest gaps, worth stating plainly", "Caveat we're not glossing over",
   "Here's the part we're actually proud of", "Honest caveat") reads as a tell and as self-praise (section 2.6–2.7); show
   the limits, do not announce them.
6. AI-style tells to strip: "That's not paperwork — it's what let us…" ("not X, it's Y"), heavy em-dashes throughout,
   reflexive triads ("more speed, equal or better quality, on the same 27 GiB-class card"), "worth a beat of its own",
   closing aphorisms ("a free lunch nobody's serving you", "A benchmark you can trust is one that…") (RD §3.4, [47],
   [50]).
7. Number density: the posts carry eight to ten distinct numbers each (decode rates, a ratio, accuracy, two judge scores,
   two memory figures, a token saving, two runaway rates); the long forms repeat the same table and the same code block
   in all four. Cut each post to one or two
   numbers (section 2.2); put the rest in the article.
8. Duplication: `reasoning-budget-and-how-we-know.md` and `assumptions-vs-reality.md` tell the same correction story and
   share the chart, table and code; the handoff already proposes archiving one. The four long forms share one hero chart.
9. Provenance in the table: no n column, no spread column (n=1 is only in the footer); the `2.25x` ratio and the
   "~1.6 GiB more VRAM" difference are `INFERRED` from rows but tagged as part of "all numbers MEASURED" (section 2.4).
10. Stack line without an "as of" date; "ROCm 7.x" is a range, not a version (RD §2.4; iron rule 2).
11. No disclosure line (hardware source, affiliation, AI assistance) and no dated Corrections section (sections 2.5,
    2.8); the correction session should add both, with the S3.0 corrections as the first dated entries, and add the
    dated correction comment or edit to each July LinkedIn post at slot 1 (section 2.5).
12. Charts: the SVG is embedded with a comment "export to PNG before posting"; only one PNG exists and it was not
    produced by a tool at feed size (G1). The caption "quality holds flat" is a takeaway title over reps=1 data; the
    chart title must carry reps=1 and the build.
13. Post mechanics resting on lore: "link in comments" and five to six hashtags (RD §6.2, E4). Decide by the A/B in
    section 7; cut hashtags to three or fewer.
14. The posts' first lines are good hooks but each stacks two claims (speed and quality, or cost and runaways); one claim
    per post (RD §1.1 mobile reading, [13]).

## 6. Proposed changes (lists only; nothing edited)

**Skeletons (Visuals sections and a few rows)**

- S1.1 Visuals: replace "one stack diagram … hand-made" with "stack table" and "rule → incident → guard table"; add that
  the depth-gap chart waits for committed rows or moves to S4; note `memory_power.svg` is for the long form only.
- S1.2 Visuals: drop the cache-vs-unique bar pair until a committed row for the 18.5 tok/s sweep exists; replace
  `d9_correction.svg` (independent panel scales) with its G12 regeneration on a shared axis; caption `fluctuation.svg`
  as spread across tasks and reps; add the KLD charts as optional only.
- S2.1 Visuals: specify the hero form (dumbbell per depth, cold hollow / warm solid, ratio label) and the fields
  (`label`, `ttft_s`, `prompt_tokens`, `prefix_mode`, `rep`); name G3; require the metric-definition box in the outline.
- S3.1 Visuals: add the `sweeps.json` series and metrics as above; require per-rep dots (G5; the `fluctuation.svg`
  pairing does not satisfy C5); check `objective_breakdown.svg` against C10/C19, not C3/C9; require re-export and
  re-captioning of `reasoning_budget_sweep.png` (reps=1, S3.0 corrections).
- S5.2 Visuals: replace "hand-drawn timeline" with "dated event table" and "suspects table"; state iron rule 6c for the
  diagram.
- S5.4 Visuals: specify paired bars per depth with the mean of request rows printed and reps as dots, plus a prefill
  cost panel from the same rows; name G4 with its four requirements; name the two arm files and their labels; warn
  that the aggregate rows hold p50s (the banned 14.22 at 100k).
- S6.2 Visuals: specify the routing table columns (job, verdict colour + symbol + word, evidence with n, source), ≤8 rows
  per image, and that the bar pair waits for a committed ledger.
- All seven: add a "Post" line (the one number, the one image, the alt text) and a "Disclosure" line to the skeleton
  header; add a "Headline pattern" line that obeys section 2.6; rewrite each Hook to one claim and at most two numbers
  (section 2.2; S6.2, S1.2 and S5.4 exceed it today).
- AN §6.1: add the house-style items of section 2 (post number budget, answered limits, disclosure line, hedge lexicon,
  AI-tell pass) or link this document from it.

**Tools (owners in brackets; all are extensions, none a replacement)**

- G1a all three chart tools: a `--feed` layout mode (narrow logical width rendered at 2×, C12 font/stroke sizes,
  series/row and column filter, opaque light theme). G1b `bench/core/svg2png.py`: headless Chrome wrapper (already
  installed, no new dependency), 4:5 and 1:1 variants, ≤5 MB check, output under `results/charts/png/`.
- G2 `report.py`: exponent, R², n and fit range in the depth-chart series labels; `--loglog`; dashed projected segment
  labelled INFERRED (handoff §4.1 already lists the first part); zero-based variants of the TTFT line charts.
- G3 `report.py`: cold-vs-warm TTFT pair chart from `prefix_mode` rows at the same `prompt_tokens` (handoff §4.1).
- G4 `report.py`: paired-bar A/B per depth with printed values and an optional second metric panel; multi-file input,
  arm-keyed series, depth from `prompt_tokens` or a `-NNNNN` label suffix, mean of `kind=request` rows with rep dots.
- G5 `report.py`: per-rep dot overlay on depth charts when reps ≤ 10; `make_charts.py` `spread` and `line_panels`:
  per-rep means as dots.
- G6 all three: a per-chart title/subtitle override from a spec and a provenance footer (campaign stamp, row labels or
  source, fit range) emitted by default.
- G7 all three: a one-time CVD check of the palettes; `heatmap` verdict cells carry a symbol or word.
- G8 `report.py`, `make_charts.py`: an `annotations` input (x, y, text) for one or two callouts.
- G9 all three: an `alt` line per chart in `appendix.md`.
- G10 decision: render decision tables to SVG from committed rows (a `table_svg` helper) or publish them as document
  pages; owner's call.
- G11 `report.py`, `make_charts.py`: check every charted value against the committed aggregate (`summary.json`,
  `results.jsonl`, `scores_*.jsonl`) and fail on a mismatch; do not refuse `tmp/`, which both tools read by design.
- G12 `make_charts_detailed.py`: `d9_correction.svg` as paired dots or a dumbbell per cell on one shared 0–100 axis.
- G13 `make_charts.py`: a column filter for heatmaps (phone variant of `objective_breakdown.svg`).
- Handoff §4.3 "commit the rows behind hand-made tables": extend to the hipfire final-analysis depth rows (S1.1/S4) and
  the workers ledger (S6.2), as the precondition for any chart there.

**Handoff `2026-11-23-1340-article-plan-next-steps.md`**

- §3 step 1: add this document's section 5 as a form input for the correction session; add "disclosure line and dated
  Corrections section" to the edit list; add "re-export the one PNG through G1"; add "dated correction comment or
  edit on each July LinkedIn post at slot 1".
- §3 step 2: add "house style: section 2 of the plan; chart rules: section 3" to the rules for every article; add the
  per-article visual plan as the source of each hero image.
- §3 add a step 0 (before the first post): the owner decisions of section 7 (data access while the repo is private,
  drafting workflow, G10); then G1 and G6, then G3, G12 and G4, since the first four posts need them; the rest of the
  gaps can follow.
- §4.1 tools table: add G1, G4, G5–G13; mark G2 and G3 as already listed.
- §7 open decisions: link this document's section 7 blocking decisions beside item 4.
- §4.3 process: add the AI-tell editing pass and the hedge lexicon as a pre-publication check; add "phone check of every
  PNG"; add the link-placement A/B and the analytics pull of the four July posts (section 7).
- §5 "How to start": add "Build G1 and export the S2.1 hero" as a session starter.

## 7. Is more research needed?

**Settled enough to write.** The long-form structure, the credibility checklist, the number and uncertainty phrasing,
the corrections policy, the disclosure line, the chart rules and the data-shape → chart-form mapping all rest on E1/E2
evidence or on explicit `INFERRED` applications stated in the research document. No further desk research changes a
decision in sections 2–4. The seven tier-A articles can be written from their skeletons once the blocking decisions
below are made and the S3.0 corrections are done. S1.1 and S3.1 depend on S3.0 (S1.1's July-posts paragraph follows
the S3.0 decision); S1.1 also needs the Radiance version settled (1.16.0 vs 1.17.0, fix first) and the GUIDE pins
refreshed.

**Blocking owner decisions (not answerable by research; not decided here).**

1. Data access while the repo is private (AN §7 item 4, open). What works either way: the article carries the stack
   line, commands, configs and the cited row values with labels and campaign stamps. What changes if data is
   published: every number links to its row, the Reproduce section links campaign and scripts, and source links offset
   the AI-label penalty (RD §3.4). Sections 2.1 item 13, 2.4 and 2.8 are written conditionally on this.
2. Drafting workflow vs the r/LocalLLaMA rule on LLM-generated copy (section 2.2): an LLM-drafted article falls
   outside it; owner-drafted and LLM-edited fits the disclosed exception. This decides whether that channel is open
   and what the disclosure says. Recorded as a conflict; no channel policy is chosen here.
3. G10, how decision tables become a post image (S1.1, S5.2, S6.2), before slot 1.

**Open, and not answerable by more reading.** LinkedIn reach mechanics (link placement, hashtags, carousel vs image,
the "see more" length), how this specific audience reacts to superlatives or AI-style prose, and whether engineers read a
log-log power-law chart correctly. The data behind these is not public (RD "What this research does not settle").

**Cheapest next evidence, in order.**

1. Pull the analytics of the four posts published 2026-07-16: impressions, reactions, comments, link clicks (if the
   comment link was tracked), and the device split if LinkedIn exposes it. One hour; it anchors every later A/B.
2. Link-placement A/B over the next pairs of posts: body-link vs first-comment link, alternating by post, same hour of
   day, with the article's own hit counter as the outcome. Four posts give a first read; no conclusion before that.
3. Phone check: view each exported PNG at feed width on two phones before posting; adjust the G1 feed style once.
4. Three to five target readers (an infrastructure lead, a ROCm user, a CTO) read one draft each and mark where they
   stopped and which number they remember. That tests the first-140-characters and one-number rules directly.
5. One measured input for the chart style: the rendered width in points of a feed image on two common phones, to replace
   the `INFERRED` 0.36 scale factor.

**Measurements the tier-A visuals need.** No GPU time. Two data commits: the hipfire final-analysis depth rows (if the
S1.1 depth chart is wanted now rather than in S4) and the workers ledger (for any S6.2 bar). The S5.4 rows were
verified 2026-11-24 (two arm files, three request rows per label; section 4). Everything else charts from committed
rows, or is cross-checked against committed aggregates (C20), once G1, G6, G3, G12 and G4 exist. The S5.4 correctness check (AN §7 item 2) is a publishing decision, not a
visual dependency.
