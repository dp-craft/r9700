# Figures: s4-0 "A 27B coding model on one AMD card" (version 3, rewrite 2026-12-03/04, revise 2026-12-04)

Nine figures in the article: seven data figures drawn by `bench/core/figures.py` from `figures.json`, and two Mermaid
diagrams in `article.md`. Figure n in the article is block F n here, and data figure F n is `img/F<n>.svg`. F8 and F9
were gaps until 2026-12-04 and are drawn now (see their blocks). The
manifest of version 2 (four gap figures, nothing drawn) is in git
(`git show HEAD:docs/articles/s4-0-27b-engine-journey-on-one-r9700/figures.md`).

Revise 2026-12-04: F1 gained the July draft-head point (comparison (b) of the owner decision) and a new title; F2 was cut to seven nodes and moved below the July section; F4 is top-down with plain labels; F5 renamed the vLLM build "vllm-radiance"; F6 was replaced by the stock-acceptance pair on Sly 1.9.1 (the old F6 ran under the relaxed acceptance rule). `figures.py check` exit 0 and `render --png` exit 0 on 2026-12-04; the PNGs of F1, F1-feed, F5 and F6 were looked at after the render, F3 and F7 are unchanged specs. Both Mermaid blocks were extracted from `article.md` and rendered with mermaid-cli 11 on 2026-12-04 (route 682×654 px, shape 735×350 px) and looked at.

Earlier note: rendered 2026-12-04 after the ids were put in reading order: `python3 bench/core/figures.py check --spec
docs/articles/s4-0-27b-engine-journey-on-one-r9700/figures.json` exit 0 (every `expect` value "ok"), then
`render --png` exit 0 (6 SVG, 6 PNG, table twins, `img/values.md`, `img/sources.json`). Every PNG was opened and looked
at on 2026-12-03; the 2026-12-04 render changed ids only and the six PNGs are byte-for-byte the same size as the ones
looked at. Both Mermaid blocks were extracted from `article.md` and rendered with
`npx -y @mermaid-js/mermaid-cli@11` on 2026-12-04, and both PNGs were looked at.

The tool's warnings on `check`, read and kept: (a) "no rows for series … at x …" on F1, because its three series were
measured at different depths (each line is drawn through its own points only); (b) "alt text number … is printed
nowhere in the figure" on F1, the feed variant and F7, for depth labels and values the alt text spells out but the
figure shows only as axis ticks or line positions (F7 labels the line ends, not every point of the prefill panel).

Inputs, all committed request rows (`kind=request`), statistic everywhere the mean of a label's rows:
`campaigns/perf/2026-07-13-0733-27b-serving-substrate/results/results.jsonl` (n=3),
`campaigns/perf/2026-09-12-1844-vllm-window-budgets/results/2026-09-12-1943-vllm-bigwindow-depthcurve/llamacpp-200k/results.jsonl` (n=3),
`campaigns/perf/2026-09-12-1844-vllm-window-budgets/results/2026-09-12-1943-vllm-bigwindow-depthcurve/radiance-ctx114688-mtp3-kvauto/results.jsonl` (n=3),
`campaigns/perf/2026-10-30-1932-vllm-redhat-sly191-depth/results/results.jsonl` (n=2; added 2026-12-04 for F6),
`campaigns/perf/2026-10-30-2232-vllm-redhat-sly191-d0-dflash-depth/results/results.jsonl` (n=2),
`campaigns/perf/2026-10-30-2240-vllm-redhat-sly191-d0-mtp-depth/results/results.jsonl` (n=2).

## F1 — By October: 80 tok/s at 145K, against 55 at 32K in July

- **Status:** `ready` — `img/F1.svg`, `img/F1-2x.png`; phone variant `img/F1-feed.svg`, `img/F1-feed-1080x1350.png`.
- **Question:** how far did decode and prompt reading get between July and October, and at what depth?
- **Used:** hero figure, directly after "The short version"; the feed variant is the post image.
- **Data:** July labels `pf-cr8000`, `pf-cr32000`, `pf-cr64000` (Qwen3.6-27B, llama.cpp b9950 Vulkan, f16 KV, no
  draft head) and `pf-cr32000-mtp1` (the same with the draft head, one point, added 2026-12-04); September labels `d8000`, `d20000`, `d40000`, `d100000` of the llama.cpp server (Qwen3.8-27B
  UD-Q4_K_XL, q8_0 KV, draft head on); October labels `redhat-sly191-d0-dflash-cr{10000,50000,100000,150000}`
  (Qwen3.8-27B MXFP4, Sly 1.9.1, DFlash2). Fields `decode_tok_s` and `prefill_tok_s`.
- **Form:** `lines`, two panels (decode with every value printed, prefill with the line ends), linear depth axis.
  Linear and not log because the three series sit at different depths and the log ticks collided (layout check,
  exit 6). No fit on this figure: the fits are on Figures 5 and 7, where one condition holds along a line.
- **Phone variant:** the decode panel alone, 1080×1350, title "A 27B on one AMD card: 80 tok/s at 145K context";
  three series (the July draft-head point is left out: with it the 20K label of the September line had no free spot,
  exit 6). The footer says the July line has no draft head.
- **Seen in the PNG (2026-12-04):** title in one line; four series, the July draft-head point labelled "July + draft
  head 55.2" at the right; all decode values legible. Still imperfect, from the tool's label placement: in the prefill
  panel the leader lines of "July llama.cpp 666" and "Sept. llama.cpp 637" cross (a log y axis was tried and did not
  remove the crossing); in the feed variant "73.9" touches the October line, "57.4" sits low beside the 40K marker, and
  the y axis runs to 150 (a panel domain of 0 to 125 was tried and left the feed axis unchanged). No spec key fixes
  these; a tool change would (label placement per variant).
- **Misreading risk:** the grey July line read as the same model without a drafter (it is Qwen3.6-27B without a draft
  head; the caption and the short version say so); the x labels are nominal sizes (the real token counts are in the
  footer and in Appendix A).

## F2 — The route from July to November (Mermaid)

- **Status:** `ready` — a `mermaid` flowchart in `article.md`, after the July section (moved 2026-12-04).
- **Question:** what was the path, and what finding forced each step?
- **Data:** none; the stages of the story. Node texts carry two numbers that are in the ledger (32K, 44 tok/s).
- **Form:** top-down flowchart, 7 nodes (was 13), edge labels state the finding; placed after the July section
  (2026-12-04), so the hero figure follows the short version directly.
- **Seen in the PNG:** 682×654 px at native size (was about 1,500 px tall); no diamonds; no claim that the fault
  followed from the drafter or that the 80 tok/s runs used the host-memory fix (the reader's issue 12).
- **Misreading risk:** it is a timeline of decisions, not a ranking of engines.

## F3 — An 8-bit KV cache cost llama.cpp 12% of prefill at 32K and 19% at 64K

- **Status:** `ready` — `img/F3.svg`, `img/F3-2x.png`.
- **Question:** what does an 8-bit KV cache cost in prompt reading, and does the cost grow with depth?
- **Used:** July section.
- **Data:** labels `pf-cr32000`, `pf-cr64000` against `pf-cr32000-q8`, `pf-cr64000-q8`, field `prefill_tok_s`, mean
  of 3; the percentages are derived from the unrounded means and printed with "(derived)".
- **Form:** `paired_bars`, two depth rows.
- **Seen in the PNG:** two pairs, values at the bar ends, annotation under each pair, nothing overlapping.
- **Misreading risk:** read as a general law for every engine (it is llama.cpp b9950 with Qwen3.6-27B; the story
  says the mechanism is my reading); two depths only, so no exponent is drawn.

## F4 — One model shape, three fast paths that did not accept it (Mermaid)

- **Status:** `ready` — a `mermaid` flowchart in `article.md`, September section.
- **Question:** why did hipfire and stock vLLM both lose on this model?
- **Data:** none measured; the three gates are read from engine source as reported in
  `docs/findings/hipfire/2026-09-10-0100-hipfire-final-analysis.md` §3.1 and
  `docs/findings/vllm/2026-09-11-2047-vllm-qwen38-27b-int4.md` (cause section). Numbers in nodes: 256, 24, 4,
  32,768, 128, 32K (all in the ledger).
- **Form:** top-down flowchart (2026-12-04, was left-to-right), one source node, three columns of two nodes; the
  shape paragraph now comes before it and the text names Triton attention; node ids avoid letter-digit codes.
- **Seen in the PNG:** 735×350 px, three columns readable; the first node carries a nine-word label on two lines
  (longer than the five-word guide, kept because the shape is the point of the figure).
- **Misreading risk:** "tuned path only for Nvidia" read as a vLLM policy; it is one tuned branch
  (`tuned_large_head`) gated to Nvidia Blackwell in `triton_unified_attention.py`, as of vLLM 0.29.0 (V29 finding 5).

## F5 — llama.cpp decode falls with depth, vllm-radiance stays flat, and they cross near 38K

- **Status:** `ready` — `img/F5.svg`, `img/F5-2x.png`.
- **Question:** which of the two September servers decodes faster at which depth?
- **Used:** September section, "The first vLLM build that fit the card".
- **Data:** labels `d8000`, `d20000`, `d40000`, `d100000` of both servers, field `decode_tok_s`, mean of 3, each
  request as a dot.
- **Form:** `lines`, log depth axis, power-law fit per series over four depths (exponent and R² printed: −0.25 and
  0.96; 0.03 and 0.21), `line_crossing` annotation "near 38K (derived)".
- **Seen in the PNG:** the two lines and their dashed fits are distinguishable, the crossing label sits clear of the
  points, the last tick is relabelled 98K.
- **Misreading risk:** the fit uses the nominal label depths, so the exponent differs in the third decimal from the
  report's fit on real token counts (−0.257, R² 0.965) and the crossing reads 38K where the report says "near 40k";
  the article prints the figure's values and Appendix A gives both. The two servers differ in weights, KV type and
  window: a deployment comparison, said in the text.

## F6 — Under stock acceptance the drafter made decode 3.8 to 5.3 times faster

- **Status:** `ready` — `img/F6.svg`, `img/F6-2x.png` (replaced 2026-12-04).
- **Question:** what does a separate drafter model add to decode on the same image and weights, under the acceptance
  rule the article recommends?
- **Used:** October section.
- **Data:** labels `redhat-sly191-cr{10000,50000,100000}` (no drafter, campaign 2026-10-30-1932, window 110,000)
  against `redhat-sly191-d0-dflash-cr{10000,50000,100000}` (DFlash2, 7 draft tokens, `RADIANCE_CACTUS_DELTA=0`,
  window 262,000), field `decode_tok_s`, mean of 2, each request as a dot; ratios derived from the unrounded means,
  annotated at all three depths (the reader's issue 14). The acceptance rule acts only on drafted tokens (transposed
  report line 31), so the no-drafter run serves either setting.
- **Why replaced:** the old F6 (Sly 1.6.0, Quark MXFP4, `mx-cr*` against `dx-cr*`) ran under the image's relaxed
  acceptance, δ 0.5 (`git show 6da316f:bench/engine-bench/vllm/profiles/sly-radiance/qwen38-mxfp4-dflash.env`, lines
  6-7), the setting the article later calls a mistake. Its rows stay in Appendix A4 with that label.
- **Form:** `paired_bars`, three depth rows, ratio annotation on every pair.
- **Seen in the PNG:** three pairs, request dots visible (the 10K drafter pair at 91 and 109 is the spread the text
  points at), values in the right-hand column, last row relabelled 98K, the window difference in the footer.
- **Misreading risk:** the two servers had different windows (110,000 against 262,000); n=2; no 145K point without a
  drafter.

## F7 — Prompt reading falls slowly with depth, and decode holds near 80 tok/s at 145K

- **Status:** `ready` — `img/F7.svg`, `img/F7-2x.png`.
- **Question:** what does the final setup do from 10K to 145K, and does a separate drafter beat the built-in draft
  head?
- **Used:** October section, after the final setup is named.
- **Data:** labels `redhat-sly191-d0-dflash-cr{10000,50000,100000,150000}` and
  `redhat-sly191-d0-mtp-cr{10000,50000,100000,150000}`, fields `prefill_tok_s` and `decode_tok_s`, mean of 2, each
  request as a dot.
- **Form:** `lines`, log depth axis, two panels; power-law fit on the drafter's prefill only (exponent −0.15,
  R² 0.92, four depths). No fit on decode: it follows draft acceptance, not depth.
- **Seen in the PNG:** both panels legible, every decode value printed, the last tick relabelled 145K, the fit key
  under the first panel.
- **Misreading risk:** R² 0.92 on four points is a description, not a law; nothing is projected beyond 145K. The
  dip at 50K is acceptance on one reply pair, said in the text.

## F8 — hipfire reads prompts at half llama.cpp's speed at 18K, and falls further behind with depth

- **Status:** `ready` — `img/F8.svg`, `img/F8-2x.png` (drawn 2026-12-04 after `figures.py` learned the `md_table`
  source; earlier status `gap`).
- **Question:** how fast does each engine's prompt reading fall between 18K and 73K?
- **Used:** September section, under the four-row table (engine, prefill at 18K, at 73K, fitted exponent), which
  stays: the figure prints no values and has no fit, so the table carries the numbers and all four exponents.
- **Data:** `docs/findings/hipfire/2026-09-10-0100-hipfire-final-analysis.md`, read with the `md_table` source:
  §3.1 table 0 (hipfire `default` and `with both flags` at 18k/37k/55k/73k, melted to one row per depth) and §3.2
  table 0 (llama.cpp f16 KV and q8_0 KV, columns `@18k` and `@73k`). Statistic: `mean` over the one row of each
  series and depth, i.e. the report's printed value (the report calls the 73k cells medians of five runs). The
  per-depth rows of the evaluation are not committed as labelled results rows, which the footer says.
- **Form:** `lines`, log x and log y, `values: "none"` (`"ends"` collides at 18K, where the hipfire pair is 469 and
  468.6 and the llama.cpp pair 901 and 853). End labels carry the series names. **No fit drawn:** a fit over the
  printed values at the header depths gives −0.79 (R² 0.93) and −1.30 (R² 0.96), against the report's −0.797 and
  −1.324 on its real depths, which the article prints; drawing both would put two exponents for one curve in front
  of the reader. The llama.cpp series have two points, so the tool refuses a fit there anyway.
- **Phone variant:** none (not a post image).
- **Seen in the PNG:** four lines legible, end labels clear of each other, the two hipfire lines start on one point
  and separate; the y axis runs to 10, leaving empty space under the lines; footer on three lines.
- **Misreading risk:** the llama.cpp lines are straight segments between two printed depths, not measured shapes
  (footer and caption say so); the depths are the report's rounded column headers.

## F9 — Every MXFP4 run sits 7 to 8 times further from the reference than the closest 4-bit file

- **Status:** `ready` — `img/F9.svg`, `img/F9-2x.png` (drawn 2026-12-04 after `figures.py` learned whole-file JSON
  sources with a glob and the `dot_strip` interval; earlier status `gap`).
- **Question:** how far is each weight format from the reference, and is the engine or the format the cause?
- **Used:** fidelity section, replacing the four-row table there. Appendix C keeps the 11-run table (with top-token
  agreement) and the committed campaign chart.
- **Data:** `campaigns/perf/2026-11-09-1825-27b-arms-kld/results/forced-*/kld-forced-final.d/kldf2-*.json` (15
  files, hashed in `img/sources.json`), run name from the file name, rows `kind=kld_forced`; field
  `kl_nats_per_tok` with the stored interval `ci95_nats.0`–`ci95_nats.1` (cluster bootstrap by prompt, B = 2000).
  Statistic: `mean` of the one row per run (the stored score). Runs drawn: q8f, q6k, c, q4kxl, q4kxlf16, dfh, b, a,
  d0, d, d181 (the Appendix C rows, in its order); not drawn: bf, d0f, q6kf16, e.
- **Form:** `dot_strip`, one dot per run with whiskers for the 95% interval, value and interval in the right column.
- **Phone variant:** none (not a post image).
- **Seen in the PNG:** eleven labelled rows, intervals readable, the gap between the GGUF/Radiance group and the
  MXFP4 group obvious, no overlap; the mean tick sits on the dot (one row per run).
- **Misreading risk:** KL distance read as task quality (the text says it is not); "full head" needs the caption.
