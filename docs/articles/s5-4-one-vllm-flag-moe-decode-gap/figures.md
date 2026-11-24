# Figures — s5-4 "One vLLM flag" (draft 2026-11-24, revised 2026-11-24, pass 2; figure-review pass 2026-11-24)

Revise pass: walked every Results subsection, the method and "Why it happens" under the no-quota rule. Added F3
(break-even reply length) and F4 (step time per depth); the Ornith verdict figure moved from F3 to F5 because the
verdict section now follows "Why it happens". Five figures.

**figures.json pass (2026-11-24):** the figure tools now exist (`bench/core/figures.py`, guide
`docs/guides/figures.md`). All five figures are specified in `figures.json` in this folder, each from committed
`kind=request` rows with the statistic named, and every printed value carries an `expect` equal to the article's text.
`figures.py check` exits 0 (27 cell values and 10 computed labels, 37 `expect` checks, all match; layout passes on
every preset, including the F1 feed variant). All five move from `gap` to `tool-run`; the render is left to the main session. The G-numbers below
are history: the forms that replaced them are `paired_bars` (G4, G5, G6, G8, G9 via `alt`), `stacked_split`,
`crossing`, `dot_strip`, and the derived registry (`gen_time`, `rate_model`/`crossing`, `step_ms`, `client_decode`);
the feed variant plus `--png` replace G1a/G1b.

**Embed pass (2026-11-24):** the main session rendered all five with `figures.py render --png` (exit 0, every
`expect` matched): `img/F1.svg` … `img/F5.svg` (article preset), `img/F1-feed.svg` + `img/F1-feed-1080x1080.png`
(post image), `img/F1-2x.png`, `img/F<n>-table.md`, `img/values.md`, `img/sources.json`. All five are `ready` and
embedded in article.md; the article's alt texts are now the rendered ones (`img/values.md`). This writer did not run
`render`.

**Figure-review pass (2026-11-24):** both reviews of the rendered figures applied to `figures.json` (details in each
block below). `figures.py check` exits 0 (F1 18, F2 6, F3 9, F4 6, F5 3 expect matches; layout passes). Not rendered
by this writer: `img/` is stale against the spec until the main session re-renders; the five stay `ready` as
instructed. Titles, subtitles, footers and alt texts are **as in `figures.json`**; the blocks below quote them only
where a choice needs explaining (review issue: manifest texts had drifted from the spec).

Rules checked against plan §3 (C1–C20). All paths below were checked with `ls` on 2026-11-24.

Common data root: `campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/results/2026-11-04-1557-35b-perf-10k-50k-100k/`
(abbreviated `RUN/` below). The campaign root has no `results.jsonl` and no `results/charts/`.

**Statistic trap for every figure from `RUN/`:** each label has three `kind=request` rows and one `kind=aggregate` row.
The aggregate row holds p50s (`decode_tok_s_per_stream_p50`: 17.07 / 15.51 / 14.22 for `EMULATION`, 110.51 / 91.39 /
70.19 for `triton_unfused`). The article quotes means of the request rows (16.6 / 15.4 / 15.8 and 110.2 / 92.9 /
67.3). A chart drawn from the aggregate rows contradicts the article, and at 100k prints the 14.22 the skeleton bans
beside 15.8. Every figure must compute the mean of `kind=request` rows (C20, G11).

---

## F1 — hero: the flag A/B at three depths, with the prefill cost

- **Used in:** article.md, Results § "Decode rose 6.6× at 10k and 4.2× at 100k with one flag" (and referenced from the
  key table); the post uses the phone variant F1p.
- **Status:** `ready` — rendered 2026-11-24 by the main session (`figures.py render --png`, exit 0, every `expect` matched) as `img/F1.svg`; embedded in article.md. Spec: form `paired_bars` (two panels: decode, prefill cost; rep dots; ratio annotation derived
  with `ratio`, `expect` 6.6×), feed variant `feed-1x1` (10k, decode panel only) for the post image, `article_png`.
  Command: `python3 bench/core/figures.py render --spec docs/articles/s5-4-one-vllm-flag-moe-decode-gap/figures.json --png` (run by the main session 2026-11-24; this writer did not run it). Spec `figures.json` F1; statistic `mean` of `kind=request` rows, `rounding: half_up` (3678.5 →
  3,679 as the ledger prints). Was `gap` (G4, G5, G6, G9: `report.py` cannot key series by arm or parse the depth
  from these labels).
- **Data source:** `RUN/dflash-k7/results.jsonl` (arm `EMULATION`) and `RUN/dflash-unfused/results.jsonl` (arm
  `triton_unfused`); labels `dflash-k7-{10000,50000,100000}` and `dflash-unfused-{10000,50000,100000}`; fields
  `decode_tok_s` and `prefill_tok_s` of `kind=request` rows; depth from the label suffix (or `prompt_tokens`).
  Statistic: mean of the 3 request rows per label (bar length, printed value); each request as a dot (C5).
  Expected values (recomputed 2026-11-24): decode 16.64 / 15.37 / 15.84 → print 16.6 / 15.4 / 15.8; 110.17 / 92.89 /
  67.27 → print 110.2 / 92.9 / 67.3. Prefill 5739.2 / 4740.4 / 3678.5 → 5,739 / 4,740 / 3,679; 4946.1 / 3721.4 /
  3175.5 → 4,946 / 3,721 / 3,175.
- **Form:** two aligned panels sharing the depth rows (C4). Left: paired horizontal bars per depth (`EMULATION` grey,
  `triton_unfused` one accent colour), zero-based (C3), mean printed at each bar end, three request dots on each bar
  (C5). Right: prefill tok/s, same pairing, zero-based, values printed. Two colours plus grey at most (C9); arms
  named in words at the bars, not only by colour (C10).
- **Takeaway title (C1), subtitle, footer:** as in `figures.json`. Figure-review pass: the subtitle starts with the
  checkpoint name "Qwen3.5-35B-A3B MXFP4"; the footer names "DFlash drafter (speculative decoding), 7 draft tokens · one
  request at a time · window 262,000" (was "ctx 262,000", read as a request depth) and carries the INFERRED key; the
  prefill panel has no rep dots (three overlapping dots read as one blob at phone width; spread is in Appendix A).
- **Annotations (C11, G8):** since the figure-review pass, at every depth: decode "6.6× / 6.0× / 4.2× faster (INFERRED,
  ratio of means)" and prefill "-13.8% / -21.5% / -13.7% (INFERRED)" (`pct_change`; the tool prints a hyphen-minus).
  The reader review asked for all three ratios, since the text says the 10k ratio does not hold at 100k. Adding the
  100k annotation surfaced a double-rounding error: the ratio of the unrounded means is 4.247 → 4.2×; the article had
  printed 4.3× (67.3 / 15.8). The article now prints 4.2× everywhere (ledger #5, R25). The operand form "{a} / {b}" was
  dropped from the label: "4.2× (67.3 / 15.8)" would invite the reader's 4.26.
- **Phone variant F1p (post image):** the 10k pair alone, two bars, values printed, 1080×1080 opaque light PNG (C12,
  C13), subtitle, footer and alt as in `figures.json` (figure-review pass: subtitle tags the 13.8% INFERRED; footer adds
  the drafter, one request at a time and the INFERRED key, because the post image travels without the post text).
  Spec: `feed` of F1 (`feed-1x1`, x 10000, panel 0); rendered as `img/F1-feed.svg` and `img/F1-feed-1080x1080.png`
  (2026-11-24; stale against the revised spec until re-rendered). Observation: about 40% of the 1:1 frame is empty space
  around the bars (notes.md, embed pass); no tool change made.
- **Alt text:** as in `figures.json` (article and feed); article.md and post.md carry the same text verbatim.
- **Main misreading risks:** (1) "the GPU got 6.6× faster": the title names the flag and the panel shows the same card;
  (2) the 10k ratio read as holding at 100k: all three ratios annotated; (3) the flag read as endorsed
  by AMD or vLLM: the caption in the article says it is not; (4) p50 vs mean mix-up: see the statistic trap above.

## F2 — where a request's time goes: prompt vs generation

- **Used in:** article.md, Results § "Prefill got 13.7–21.5% slower, and the per-request gain shrank from 3.9× to 1.2×
  with depth".
- **Status:** `ready` — rendered 2026-11-24 by the main session (`figures.py render --png`, exit 0, every `expect` matched) as `img/F2.svg`; embedded in article.md. Spec: form `stacked_split`: segments `ttft_s` (mean, grey) and derived `gen_time` (mean of
  total_s − ttft_s per row, INFERRED, drawn lighter); measured `total` = mean `total_s` (the tool checks that the
  segments add up to it), totals printed with `expect`. Segment values are not printed (the form has no segment
  labels or annotations; reader issue 8 is a tool issue, the extra prompt time is in the footer and caption instead). Command: `python3 bench/core/figures.py render --spec docs/articles/s5-4-one-vllm-flag-moe-decode-gap/figures.json --png` (run by the main session 2026-11-24; this writer did not run it). Title is the
  takeaway (as in `figures.json`; "3.9× faster", matching the text).
  Was `gap` (new capability).
- **Data source:** the same two files and labels as F1; fields `ttft_s` and `total_s` of `kind=request` rows; mean
  per label. Expected values: `EMULATION` TTFT 1.770 / 10.406 / 26.629 s, total 17.124 / 27.062 / 43.065 s;
  `triton_unfused` TTFT 2.054 / 13.255 / 30.847 s, total 4.370 / 16.065 / 34.654 s. Print totals as in the article
  at 0.1 s: 17.1 / 27.1 / 43.1 and 4.4 / 16.1 / 34.7 s (revise pass: one precision for both arms).
- **Form:** six horizontal stacked bars grouped by depth (two per depth), zero-based seconds axis shared across all
  rows (C2, C3), segments "reading the prompt (TTFT)" and "generating the rest of the 256 tokens" (the first token
  arrives with the TTFT), total printed at each bar end. Figure-review pass: segment colours `accent3` (prompt) and
  `accent2` (generation), used nowhere else, so grey and blue keep meaning `EMULATION` and `triton_unfused`.
- **Takeaway title, subtitle, footer:** as in `figures.json`. The footer names what is INFERRED (lighter segment, ratios,
  the flag's extra prompt time 0.28 / 2.85 / 4.22 s), so the tool's generic key is not appended.
- **Annotations:** none beyond printed totals (the form takes none).
- **Phone variant:** not needed (not a post image).
- **Alt text:** "Stacked horizontal bars, six rows (two backends at three depths), each split into prompt time and
  generation time. Totals: 17.1 vs 4.4 seconds at 10k, 27.1 vs 16.1 at 50k, 43.1 vs 34.7 at 100k."
- **Main misreading risk:** reading the total-time ratio as the decode ratio, or as what an agent session would see:
  the footer states cold prompts and 256-token replies.

## F3 — when the flag pays: total request time against reply length

- **Used in:** article.md, Results § "The flag won total time at every depth once a reply passed about 7, 53 or 88
  tokens". Added in the revise pass (the reader review asked for the break-even; it is a crossing point, so a figure).
- **Status:** `ready` — rendered 2026-11-24 by the main session (`figures.py render --png`, exit 0, every `expect` matched) as `img/F3.svg`; embedded in article.md. Spec: form `crossing`: panel 0 derived `rate_model` (mean `ttft_s`, mean `client_decode`,
  n 1–256), panel 1 measured mean `total_s` drawn at n = 256 with `expect`; three `crossing` annotations with
  `expect` 7 / 53 / 88 (computed 6.56 / 53.47 / 88.39). The model's T(256) values (17.1 / 27.0 / 42.7, 4.4 / 16.0 /
  34.6 s) are not printed (line ends only, listed in values.md). Command: `python3 bench/core/figures.py render --spec docs/articles/s5-4-one-vllm-flag-moe-decode-gap/figures.json --png` (run by the main session 2026-11-24; this writer did not run it). Was `gap` (new capability).
- **Data source:** same two files and labels as F1; fields `ttft_s`, `total_s`, `gen_tokens` of `kind=request` rows.
  Per label: mean TTFT and mean client-clock decode (gen − 1) ÷ (total − TTFT). Expected (recomputed 2026-11-24 from
  the rows): ΔTTFT 0.2837 / 2.849 / 4.218 s; saving per token 51.01 / 54.29 / 48.26 ms; crossing 1 + 5.56 / 52.47 /
  87.39 = 6.56 / 53.47 / 88.39 tokens → print "about 7 / 53 / 88" (revise pass 2: the first version omitted the
  first token and printed 6 / 52 / 87). Measured totals as points at n = 256: 17.124 / 27.062 / 43.065 and
  4.370 / 16.065 / 34.654 s; with the (n − 1) lines the line value at 256 is 17.091 / 26.996 / 42.727 and 4.368 /
  16.000 / 34.637 s (the gap to the dots is the per-request vs mean-of-rates difference, under 0.4 s).
- **Form:** three small panels (10k, 50k, 100k), shared x axis 1–256 generated tokens, y in seconds from zero, each
  panel its own y range stated in the panel label (C2 exception, values printed). Two lines per panel, `EMULATION`
  grey, `triton_unfused` accent; the crossing marked with a vertical dotted line and its value; measured totals as
  solid dots at 256.
- **Takeaway title, subtitle, footer:** as in `figures.json` (the rendered title ends "(cold prompts)"; model, engine
  and card are in the subtitle). Figure-review pass: the footer says the legend's "model" lines are an estimate. The
  missing y-axis title, the formula on the x-axis label and the word "model" in the legend are hardcoded in the
  `crossing` form (tool issues, notes.md).
- **Phone variant:** not planned.
- **Alt text (as rendered):** the earlier text plus "Measured 256-token totals: 17.1 and 4.4 seconds at 10k, 27.1 and
  16.1 at 50k, 43.1 and 34.7 at 100k."; same in article.md.
- **Main misreading risk:** the lines read as measured curves. Only the 256-token dots are measurements; the footer and
  a lighter line style for the model lines carry that.

## F4 — time per decode step, per depth

- **Used in:** article.md, "Why it happens", after the arithmetic table. Added in the revise pass: the flat `EMULATION`
  step against the growing `triton_unfused` step is the pattern behind both "a fixed per-pass cost" and "the gain
  narrows with depth", and it was only in a key-table column.
- **Status:** `ready` — rendered 2026-11-24 by the main session (`figures.py render --png`, exit 0, every `expect` matched) as `img/F4.svg`; embedded in article.md. Spec: form `paired_bars` (one panel), derived `step_ms` = 1000 × tokens per step ÷ mean
  `decode_tok_s`, constants per series 2.881 (`EMULATION`) and 2.953 (`triton_unfused`), each INFERRED from the
  MEASURED counters in the run's `spec.txt`; printed `~173` … `~44` with `expect`; since the figure-review pass a
  reference line at 150 across the whole plot (was a tick on the 10k `EMULATION` bar only), labelled "~150 ms expansion
  floor (estimate, INFERRED)": the floor is per forward pass and applies at every depth. No rep dots (the per-request step would
  pair a per-request rate with a run-wide tokens-per-step). Command: `python3 bench/core/figures.py render --spec docs/articles/s5-4-one-vllm-flag-moe-decode-gap/figures.json --png` (run by the main session 2026-11-24; this writer did not run it). Was `gap` (G4, G8).
- **Data source:** decode means from F1's rows; tokens per step from the server counters in the findings doc 1746
  (`EMULATION` 1 + 1,518 ÷ 807 = 2.881; `triton_unfused` 1 + 1,734 ÷ 888 = 2.953). Expected: 173.1 / 187.4 / 181.9 ms
  and 26.8 / 31.8 / 43.9 ms → print ~173 / ~187 / ~182 and ~27 / ~32 / ~44. Reference tick: ~150 ms (1630's floor,
  96 GB ÷ 640 GB/s, `CLAIMED` bandwidth).
- **Form:** paired horizontal bars per depth, zero-based ms axis, values printed, dashed line at 150 across the plot.
- **Takeaway title, footer:** as in `figures.json` (the footer adds "(2.88, 2.95)", the 640 GB/s clause and, since the
  figure-review pass, which marks are INFERRED and that the line applies at every depth).
- **Phone variant:** not planned.
- **Alt text:** as in article.md.
- **Main misreading risks:** (1) read as a profiler measurement: footer; (2) the 150 ms tick read as measured
  expansion time: label says estimate; (3) per-depth acceptance differences hidden by the one run-wide figure: footer.

## F5 — the fallen verdict: Ornith 1.5 w4a8 on native Radiance against the ~200 tok/s target

- **Used in:** article.md, § "A correction to our own verdict: a different 35B did reach ~200 tok/s on this card"
  (moved after "Why it happens" in the revise pass; was F3).
- **Status:** `ready` — re-rendered 2026-11-24 by the main session after owner decision 11 (reference label now
  "~200 tok/s target"; alt now ends "a dashed line at the 200 tokens-per-second target"; `figures.py render --png`,
  exit 0, every `expect` matched) as `img/F5.svg`; embedded in article.md. Spec: form `dot_strip`: derived `client_decode` (gen_tokens − 1) ÷
  (total_s − ttft_s) per row, mean of 3 with `expect` 219.8 / 205.0 / 174.5, rep dots, axis domain 140–240 since the
  figure-review pass (was 0–250; the per-request spread was squeezed into the right fifth), series colour `accent5`
  (blue is `triton_unfused` elsewhere), one reference line at 200 labelled "~200 tok/s target (CLAIMED)" (provenance key CLAIMED: the owner's target as stated in 1746
  §Summary, a goal at which optimisation was meant to stop, not a limit). The tool tags every derived value INFERRED
  and draws it lighter; since owner decision 10 (2026-11-24) the article text, the caption and ledger #64 carry the
  same INFERRED tag (client-clock rates computed from the MEASURED rows). Was `gap` (G5, G8).
- **Data source:** `campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/results/2026-11-04-1730-ornith15-w4a8-radiance/ornith15-w4a8/results.jsonl`,
  labels `ornith15-w4a8-{10000,50000,100000}`, `kind=request` rows. **Statistic trap specific to this file:** the
  rows' `decode_tok_s` field holds Radiance's server-side timing (means 219.93 / 205.40 / 175.17); the findings doc
  1746 prints 219.8 / 205.0 / 174.5, which is the client-clock definition used for the vLLM rows, (gen_tokens − 1) /
  (total_s − ttft_s), mean of 3 (recomputed 2026-11-24: 219.76 / 204.96 / 174.54). The chart must compute the
  client-clock rate from `gen_tokens`, `total_s`, `ttft_s`, or it contradicts the article and mixes definitions.
- **Form:** dot plot, three depth rows, three request dots per row, mean tick with printed value, axis 140–240 (not
  zero-based; the caption says so and that its scale is not F1's), one dashed vertical reference line at 200 labelled
  "~200 tok/s target (CLAIMED)" (owner decision 11, 2026-11-24: a target, never drawn or worded as a ceiling).
- **Takeaway title, subtitle, footer:** as in `figures.json` (the rendered title has no "(R9700, 210 W, mean of 3)";
  that sits in the subtitle). Figure-review pass: the subtitle names the MTP head with 3 draft tokens; the footer
  states the legend itself ("INFERRED: hollow dots and mean ticks … dashed line: the owner's ~200 tok/s target
  (CLAIMED), not data"), so the tool's generic "dashed/lighter = INFERRED" key, which would have covered the CLAIMED
  target line, is no longer appended; it lists the drafter among the differences from F1.
- **Phone variant:** not planned (the post does not use it).
- **Alt text:** as in `figures.json`; since the figure-review pass it starts with the model and engine.
- **Main misreading risk:** reading it beside F1 as "Radiance is 2× vLLM"; second, reading the 200 line as the
  card's ceiling (the label says "target" and the caption says it is not a limit). Do not place it in the same panel as any
  Sly series (plan §4 "Do not visualise": a Radiance-vs-Sly bar).

## F-rejected — the existing depth charts of the comparison run (not used)

- **Paths:** `campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/results/2026-11-04-1740-27b-sly-baseline/comparison/charts/depth_decode.svg`
  and `.../depth_prefill.svg` (exist; drawn by `report.py` from `comparison/results.jsonl` aggregate rows).
- **Why not used here:** (1) they plot p50, so the `EMULATION` 100k point is 14.22, which contradicts the article's
  15.8 mean and is banned beside it (skeleton Key numbers); (2) they draw the Qwen3.8-27B Sly line, a 27B reference
  the skeleton says not to use (open conflict across three docs); (3) they put Radiance and Sly series on one chart,
  which plan §4 lists under "Do not visualise"; (4) lines join three points into an implied curve; (5) series names
  are truncated in the legend ("Qwen3.5-35B Sly t…"). The plan allowed them as optional support for the verdict
  section; F5 replaces that use.

## Stays a table (C17)

- Key table (arms × depths, provenance column).
- KV pool and memory per backend (two values per backend, per run).
- The traffic arithmetic in "Why it happens" (`INFERRED` estimates; a chart of an estimate would read as a
  measurement). Its one comparable value, the ~150 ms floor, appears only as a dashed tick on F4.
- "Other defaults that cost us" (three rows, different runs and models).
- Appendix A, every request.

## Do not visualise (plan §4, skeleton)

A fitted exponent or any curve (3 depths); a Radiance-vs-Sly bar; the quarantined ROCM_ATTN row; any 27B reference;
any quality figure; the no-drafter and MTP arms (0 CUDA graphs captured).
