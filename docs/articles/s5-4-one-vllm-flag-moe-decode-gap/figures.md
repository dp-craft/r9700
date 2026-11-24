# Figures — s5-4 "One vLLM flag" (draft 2026-11-24, revised 2026-11-24, pass 2)

Revise pass: walked every Results subsection, the method and "Why it happens" under the no-quota rule. Added F3
(break-even reply length) and F4 (step time per depth); the Ornith verdict figure moved from F3 to F5 because the
verdict section now follows "Why it happens". Five figures, all `gap`; none drawn, no chart tool run.

Rules checked against plan §3 (C1–C20). No figure here is drawn; no chart tool was run. All paths below were checked
with `ls` on 2026-11-24.

Common data root: `campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/results/2026-11-04-1557-35b-perf-10k-50k-100k/`
(abbreviated `RUN/` below). The campaign root has no `results.jsonl` and no `results/charts/`.

**Statistic trap for every figure from `RUN/`:** each label has three `kind=request` rows and one `kind=aggregate` row.
The aggregate row holds p50s (`decode_tok_s_per_stream_p50`: 17.07 / 15.51 / 14.22 for `EMULATION`, 110.51 / 91.39 /
70.19 for `triton_unfused`). The article quotes means of the request rows (16.6 / 15.4 / 15.8 and 110.2 / 92.9 /
67.3). A chart drawn from the aggregate rows contradicts the article, and at 100k prints the 14.22 the skeleton bans
beside 15.8. Every figure must compute the mean of `kind=request` rows (C20, G11).

---

## F1 — hero: the flag A/B at three depths, with the prefill cost

- **Used in:** article.md, Results § "Decode rose 6.6× at 10k and 4.3× at 100k with one flag" (and referenced from the
  key table); the post uses the phone variant F1p.
- **Status:** `gap` — G4 (arm-keyed paired bars per depth with a cost panel, in `bench/core/report.py`), plus G5
  (per-rep dots), G6 (title/subtitle override and provenance footer), G9 (alt line in `appendix.md`). `report.py`
  today: `label_depth()` parses neither `dflash-k7-10000` nor a `prompt_tokens` field, both arms carry
  `engine: vllm` (so engine-keyed series merge them), `depth` is null, and `lines()` would join three points into an
  implied curve; `hbar` prints values for one series only.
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
- **Takeaway title (C1, needs G6):** "One vLLM flag: 35B-A3B MXFP4 decode 16.6 → 110.2 tok/s at 10k (Sly 1.9.1,
  R9700); prefill cost in the second panel".
- **Subtitle / footer:** "Mean of 3 requests (dots: each request) · cold prompts, 256 generated tokens · DFlash K=7,
  ctx 262000, fp8 KV, 210 W · campaign 2026-11-04-1527, rows dflash-k7-*, dflash-unfused-* · 3 depths, no fit".
- **Annotations (C11, G8):** at the 10k row only: "6.6× (INFERRED: 110.2 / 16.6)". No ratio at 50k or 100k on the
  chart; the three pairs speak for themselves.
- **Phone variant F1p (post image):** the 10k pair alone, two bars, values printed, 1080×1080 opaque light PNG (C12,
  C13), subtitle "prefill 13.8% slower with the flag (5,739 → 4,946 tok/s)". Needs G1a (`--feed` layout) and G1b
  (`svg2png` wrapper) besides G4.
- **Alt text:** "Paired horizontal bar chart, three rows for 10k, 50k and 100k tokens of context. Default backend bars
  at 16.6, 15.4 and 15.8 tokens per second; triton_unfused bars at 110.2, 92.9 and 67.3. A second panel shows prefill
  falling from 5,739 to 4,946, 4,740 to 3,721 and 3,679 to 3,175 tokens per second." F1p: "Two horizontal bars for one
  AMD R9700 at 10k tokens of context: the default MoE backend decodes at 16.6 tokens per second, the triton_unfused
  backend at 110.2. Subtitle: prefill is 13.8% slower with the flag."
- **Main misreading risks:** (1) "the GPU got 6.6× faster": the title names the flag and the panel shows the same card;
  (2) the 10k ratio read as holding at 100k: print all three pairs, annotate only 10k; (3) the flag read as endorsed
  by AMD or vLLM: the caption in the article says it is not; (4) p50 vs mean mix-up: see the statistic trap above.

## F2 — where a request's time goes: prompt vs generation

- **Used in:** article.md, Results § "Prefill got 13.7–21.5% slower, and the per-request gain shrank from 3.9× to 1.2×
  with depth".
- **Status:** `gap` — new capability, proposed as part of G4 (or a separate gap if the owner prefers): a stacked
  time-split bar per arm × depth in `report.py`, segments `ttft_s` and `total_s − ttft_s`, means of request rows.
  `report.py`'s `stacked_tokens` stacks token counts, not times; its `dumbbell` is ttft→ttfa.
- **Data source:** the same two files and labels as F1; fields `ttft_s` and `total_s` of `kind=request` rows; mean
  per label. Expected values: `EMULATION` TTFT 1.770 / 10.406 / 26.629 s, total 17.124 / 27.062 / 43.065 s;
  `triton_unfused` TTFT 2.054 / 13.255 / 30.847 s, total 4.370 / 16.065 / 34.654 s. Print totals as in the article
  at 0.1 s: 17.1 / 27.1 / 43.1 and 4.4 / 16.1 / 34.7 s (revise pass: one precision for both arms).
- **Form:** six horizontal stacked bars grouped by depth (two per depth), zero-based seconds axis shared across all
  rows (C2, C3), segment "reading the prompt (TTFT)" and "generating 256 tokens", total printed at each bar end. One
  accent for generation, grey for prompt.
- **Takeaway title:** "At 100k a cold request is only 1.2× faster with the flag (43.1 → 34.7 s); at 10k, 3.9× (17.1
  → 4.4 s) — Qwen3.5-35B-A3B MXFP4, Sly 1.9.1, R9700".
- **Annotations:** none beyond printed totals; footer "cold prompts, 256 generated tokens; longer replies shift the
  balance toward generation (not measured)".
- **Phone variant:** not needed (not a post image).
- **Alt text:** "Stacked horizontal bars, six rows (two backends at three depths), each split into prompt time and
  generation time. Totals: 17.1 vs 4.4 seconds at 10k, 27.1 vs 16.1 at 50k, 43.1 vs 34.7 at 100k."
- **Main misreading risk:** reading the total-time ratio as the decode ratio, or as what an agent session would see:
  the footer states cold prompts and 256-token replies.

## F3 — when the flag pays: total request time against reply length

- **Used in:** article.md, Results § "The flag won total time at every depth once a reply passed about 7, 53 or 88
  tokens". Added in the revise pass (the reader review asked for the break-even; it is a crossing point, so a figure).
- **Status:** `gap` — new capability: a derived-line chart (y = TTFT + (n − 1) ÷ decode for n over 1–256, per arm, from
  the means; the first token arrives with the TTFT, matching the article's decode definition) with the measured totals as points, small multiples per depth. No tool draws model lines from row means;
  propose it as an option of G4 or a new gap ("break-even panel").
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
- **Takeaway title:** "The flag pays once a reply passes about 7 tokens at 10k, 53 at 50k, 88 at 100k (cold prompts,
  Qwen3.5-35B-A3B MXFP4, Sly 1.9.1, R9700)".
- **Footer:** "Lines are INFERRED (constant decode rate, cold prompt); dots are MEASURED means of 3 requests".
- **Phone variant:** not planned.
- **Alt text:** as in article.md.
- **Main misreading risk:** the lines read as measured curves. Only the 256-token dots are measurements; the footer and
  a lighter line style for the model lines carry that.

## F4 — time per decode step, per depth

- **Used in:** article.md, "Why it happens", after the arithmetic table. Added in the revise pass: the flat `EMULATION`
  step against the growing `triton_unfused` step is the pattern behind both "a fixed per-pass cost" and "the gain
  narrows with depth", and it was only in a key-table column.
- **Status:** `gap` — G4 (paired bars per depth) plus G8 (a labelled reference tick). The value is derived, not a
  row field, so the tool needs a derived-metric option (tokens per step from counters ÷ mean decode).
- **Data source:** decode means from F1's rows; tokens per step from the server counters in the findings doc 1746
  (`EMULATION` 1 + 1,518 ÷ 807 = 2.881; `triton_unfused` 1 + 1,734 ÷ 888 = 2.953). Expected: 173.1 / 187.4 / 181.9 ms
  and 26.8 / 31.8 / 43.9 ms → print ~173 / ~187 / ~182 and ~27 / ~32 / ~44. Reference tick: ~150 ms (1630's floor,
  96 GB ÷ 640 GB/s, `CLAIMED` bandwidth).
- **Form:** paired horizontal bars per depth, zero-based ms axis, values printed, dashed tick at 150 on the 10k
  `EMULATION` bar only, labelled "expansion floor at full bandwidth (estimate)".
- **Takeaway title:** "Time per decode step: EMULATION flat at ~173–187 ms, triton_unfused ~27 → ~44 ms with depth".
- **Footer:** "INFERRED: one run-wide tokens-per-step value per backend applied to every depth; not a profile".
- **Phone variant:** not planned.
- **Alt text:** as in article.md.
- **Main misreading risks:** (1) read as a profiler measurement: footer; (2) the 150 ms tick read as measured
  expansion time: label says estimate; (3) per-depth acceptance differences hidden by the one run-wide figure: footer.

## F5 — the fallen verdict: Ornith 1.5 w4a8 on native Radiance against the ~200 tok/s target

- **Used in:** article.md, § "A correction to our own verdict: a different 35B did reach ~200 tok/s on this card"
  (moved after "Why it happens" in the revise pass; was F3).
- **Status:** `gap` — G5 (per-rep dots in `report.py` depth charts) plus a horizontal reference line with a label
  (proposed as part of G8 annotations). No committed chart fits (see F-rejected below).
- **Data source:** `campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/results/2026-11-04-1730-ornith15-w4a8-radiance/ornith15-w4a8/results.jsonl`,
  labels `ornith15-w4a8-{10000,50000,100000}`, `kind=request` rows. **Statistic trap specific to this file:** the
  rows' `decode_tok_s` field holds Radiance's server-side timing (means 219.93 / 205.40 / 175.17); the findings doc
  1746 prints 219.8 / 205.0 / 174.5, which is the client-clock definition used for the vLLM rows, (gen_tokens − 1) /
  (total_s − ttft_s), mean of 3 (recomputed 2026-11-24: 219.76 / 204.96 / 174.54). The chart must compute the
  client-clock rate from `gen_tokens`, `total_s`, `ttft_s`, or it contradicts the article and mixes definitions.
- **Form:** dot plot, three depth rows, three request dots per row, mean tick with printed value, zero-based axis to
  ~240, one dashed vertical reference line at 200 labelled "~200 tok/s target called out of reach on 2026-11-04,
  16:30 and 17:02".
- **Takeaway title:** "Ornith-1.5-35B-A3B w4a8 on native Radiance 1.16.0 decodes 219.8 / 205.0 / 174.5 tok/s at 10k /
  50k / 100k (R9700, 210 W, mean of 3)".
- **Footer:** "Different model, engine, weight format and activations from Figure F1: not a Radiance-vs-vLLM
  comparison · coding quality untested · 3 depths, no fit".
- **Phone variant:** not planned (the post does not use it).
- **Alt text:** "Dot plot of nine requests at 10k, 50k and 100k tokens of context, with mean ticks at 219.8, 205.0 and
  174.5 tokens per second and a dashed line at 200."
- **Main misreading risk:** reading it beside F1 as "Radiance is 2× vLLM". Do not place it in the same panel as any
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
