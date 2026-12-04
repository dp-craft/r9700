# Figures: s4-0 "One AMD card, one 27B model" (version 3, rewrite 2026-12-03/04)

Seven figures in the article: five data figures drawn by `bench/core/figures.py` from `figures.json`, and two Mermaid
diagrams in `article.md`. Figure n in the article is block F n here, and data figure F n is `img/F<n>.svg`. Two more
blocks (F8, F9) are gaps: the article carries a small table where the tool cannot draw from committed rows. The
manifest of version 2 (four gap figures, nothing drawn) is in git
(`git show HEAD:docs/articles/s4-0-27b-engine-journey-on-one-r9700/figures.md`).

Rendered 2026-12-04 after the ids were put in reading order: `python3 bench/core/figures.py check --spec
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
`campaigns/perf/2026-10-22-1324-vllm-sly-mxfp4-depth/results/results.jsonl` (n=2),
`campaigns/perf/2026-10-22-1406-vllm-sly-mxfp4-dflash/results/results.jsonl` (n=2),
`campaigns/perf/2026-10-30-2232-vllm-redhat-sly191-d0-dflash-depth/results/results.jsonl` (n=2),
`campaigns/perf/2026-10-30-2240-vllm-redhat-sly191-d0-mtp-depth/results/results.jsonl` (n=2).

## F1 — By October the card decoded at 80 tok/s with 145K tokens of context

- **Status:** `ready` — `img/F1.svg`, `img/F1-2x.png`; phone variant `img/F1-feed.svg`, `img/F1-feed-1080x1350.png`.
- **Question:** how far did decode and prompt reading get between July and October, and at what depth?
- **Used:** hero figure, directly after "The short version"; the feed variant is the post image.
- **Data:** July labels `pf-cr8000`, `pf-cr32000`, `pf-cr64000` (Qwen3.6-27B, llama.cpp b9950 Vulkan, f16 KV, no
  draft head); September labels `d8000`, `d20000`, `d40000`, `d100000` of the llama.cpp server (Qwen3.8-27B
  UD-Q4_K_XL, q8_0 KV, draft head on); October labels `redhat-sly191-d0-dflash-cr{10000,50000,100000,150000}`
  (Qwen3.8-27B MXFP4, Sly 1.9.1, DFlash2). Fields `decode_tok_s` and `prefill_tok_s`.
- **Form:** `lines`, two panels (decode with every value printed, prefill with the line ends), linear depth axis.
  Linear and not log because the three series sit at different depths and the log ticks collided (layout check,
  exit 6). No fit on this figure: the fits are on Figures 5 and 7, where one condition holds along a line.
- **Phone variant:** the decode panel alone, 1080×1350, title "A 27B on one AMD card: 80 tok/s at 145K context".
- **Seen in the PNG:** title in two lines, three lines with distinct colours and direct labels at the line ends, all
  decode values legible, nothing overlapping; the feed variant readable at phone width.
- **Misreading risk:** the grey July line read as the same model without a drafter (it is Qwen3.6-27B without a draft
  head; the caption and the short version say so); the x labels are nominal sizes (the real token counts are in the
  footer and in Appendix A).

## F2 — The route from July to November (Mermaid)

- **Status:** `ready` — a `mermaid` flowchart in `article.md`, directly after the hero figure.
- **Question:** what was the path, and what finding forced each step?
- **Data:** none; the stages of the story. Node texts carry three numbers that are in the ledger (32K, 44 tok/s,
  80 tok/s at 145K).
- **Form:** top-down flowchart, 13 nodes, edge labels state the finding.
- **Seen in the PNG:** renders top to bottom without crossing edges; the two dead ends join one "dropped" node; the
  longest labels wrap to two lines.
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
- **Form:** left-to-right flowchart, one source node, three rows of three nodes.
- **Seen in the PNG:** three parallel rows, readable; the first node carries a nine-word label on two lines (longer
  than the five-word guide, kept because the shape is the point of the figure).
- **Misreading risk:** "gated to Nvidia" read as a vLLM policy; it is one tuning table in one backend, as of
  vLLM 0.29.0.

## F5 — llama.cpp decode falls with depth, the tuned vLLM stays flat, and they cross near 38K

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

## F6 — A drafter model made decode 4.0× faster at 8K and 5.6× faster at 136K

- **Status:** `ready` — `img/F6.svg`, `img/F6-2x.png`.
- **Question:** what does a separate drafter model add to decode on the same server?
- **Used:** October section.
- **Data:** labels `mx-cr{8000,20000,40000,140000}` (no drafter) against `dx-cr{8000,20000,40000,140000}` (DFlash2,
  7 draft tokens), field `decode_tok_s`, mean of 2, each request as a dot; ratios derived from the unrounded means.
- **Form:** `paired_bars`, four depth rows, ratio annotation on the first and the last pair.
- **Seen in the PNG:** four pairs, request dots visible (the 40K pair shows the spread the text points at), the last
  row relabelled 136K.
- **Misreading risk:** the two printed ratios read as the range (the middle depths are 2.8× and 3.7×; the short
  version says 2.8 to 5.6); decode with a drafter depends on the reply text, n=2.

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

## F8 — hipfire prefill against depth (small table in the story)

- **Status:** `gap` — NEW: `figures.py` input from a report table or from probe rows without a `label` (a `lines` figure of four series over 18K to 73K with fits).
- **Question:** how fast does each engine's prompt reading fall between 18K and 73K?
- **Used:** September section, as a four-row table (engine, prefill at 18K, at 73K, fitted exponent); the full rows
  are in Appendix A2.
- **Data:** `docs/findings/hipfire/2026-09-10-0100-hipfire-final-analysis.md` §3.1 and §3.2 (medians of five runs,
  exponents with R²). The depth rows of that evaluation are not committed as labelled request rows in a results file
  the figure tool reads.
- **Misreading risk:** the llama.cpp rows have two printed depths in the report (the fit has four); the table says
  the fit range.

## F9 — KL distance of each 4-bit format from the 8-bit reference (small table in the story, campaign chart in Appendix C)

- **Status:** `gap` — NEW: `figures.py` reading the per-run score files (`kldf2-*.json`, multi-line JSON) for a dot with interval over a categorical axis, or a title and label override in `bench/perf/kld_charts.py`.
- **Question:** how far is each weight format from the reference, and is the engine or the format the cause?
- **Used:** fidelity section as a four-row table; Appendix C embeds the committed campaign chart
  `campaigns/perf/2026-11-09-1825-27b-arms-kld/results/kld-final/charts/kld-scorecard.svg` with a caption that explains its
  run codes, and a table of 11 runs.
- **Data:** `campaigns/perf/2026-11-09-1825-27b-arms-kld/results/kld-final/appendix.md`, tables K1 and K2.
- **Why not in the story:** the committed chart carries my internal run letters and a fixed title, so it is not a
  reader figure; it was looked at (rendered to PNG in the work dir) and is fine as an appendix reference.
- **Misreading risk:** KL distance read as task quality (the text says it is not).
