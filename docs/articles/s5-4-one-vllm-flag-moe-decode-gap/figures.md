# Figures: s5-4 "One vLLM flag" (version 3, rewrite and revise 2026-12-03)

Seven figures: five data figures drawn by `bench/core/figures.py` from `figures.json`, and two Mermaid diagrams in
`article.md`. Figure n in the article is block F n here, and data figure F n is `img/F<n>.svg`. The ids changed in
this version (the old F2, F3 and F5 are now F5, F7 and F6) so that file names follow the reading order; the old
manifest with its review history is in git (`git show ae2896e:docs/articles/s5-4-one-vllm-flag-moe-decode-gap/figures.md`).

Rendered 2026-12-03: `python3 bench/core/figures.py check --spec <folder>/figures.json` exit 0 (45 `expect` values
match, no "no expect" warning), then `render --png` exit 0. Every PNG was opened and looked at. No data, statistic or
`expect` value changed against version 2; the series names ("default backend", "with the flag"), titles, subtitles,
footers, annotation texts, the reference labels and the alt texts were rewritten for readers. From 2026-12-03 the tool prints
`(derived)` or `(claimed)` on derived annotations and reference labels and in its footer key (owner decision; the
strict tags stay in `img/values.md` and `img/sources.json`); the figures were re-rendered with it.

Revise pass, 2026-12-03: Figure 2 and Figure 3 (Mermaid) were redrawn, see their blocks. In `figures.json` only F6
changed (reference label "my 200 tok/s goal" and the alt text, "goal" for "target", the article's word); `check` exit 0
(45 `expect` values match), `render --png` exit 0, and all six PNGs were opened again. F1, F4, F5 and F7 came out
byte-identical in size to the rewrite pass. The captions of Figure 2, Figure 3 and Figure 6 changed in `article.md`.

Inputs, all committed: `campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/results/2026-11-04-1557-35b-perf-10k-50k-100k/dflash-k7/results.jsonl`,
`campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/results/2026-11-04-1557-35b-perf-10k-50k-100k/dflash-unfused/results.jsonl`,
`campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/results/2026-11-04-1730-ornith15-w4a8-radiance/ornith15-w4a8/results.jsonl`.
Statistic everywhere: the mean of the three `kind=request` rows of a label, never the aggregate row's p50.

## F1 — One flag makes decode 4.2× to 6.6× faster; reading the prompt gets slower

- **Status:** `ready` — `img/F1.svg`, `img/F1-2x.png`; phone variant `img/F1-feed.svg`, `img/F1-feed-1080x1080.png`.
- **Question:** what does the flag do to decode speed, and what does it cost in prefill speed?
- **Used:** hero figure, directly after "The short version"; the feed variant is the post image.
- **Data:** labels `dflash-k7-{10000,50000,100000}` and `dflash-unfused-{10000,50000,100000}`, fields `decode_tok_s`
  and `prefill_tok_s`, mean of 3; the three requests as dots on the decode panel; ratios and percent changes derived
  from the unrounded means.
- **Form:** `paired_bars`, two panels sharing the depth rows.
- **Phone variant:** the 10k pair alone, decode panel only, 1080×1080. About 40% of the canvas is empty below the
  bars (a tool layout matter, known since 2026-11-24).
- **Seen in the PNG:** title in two lines, all labels legible, request dots clear of the values (value column), the
  50k outlier dot at 111 visible, prefill annotations under each pair. Nothing overlaps.
- **Misreading risk:** the 10k ratio read as holding at every depth (all three are printed); the flag read as a
  vendor recommendation (the text says it is not).

## F2 — One decode step through one expert layer, by backend (Mermaid)

- **Status:** `ready` — a `mermaid` flowchart in `article.md`, section "The default backend unpacks all 256 experts
  on every decode step".
- **Question:** what does a decode step do in each backend?
- **Data:** none (structure). The default path follows the code reading in
  `docs/research/vllm/2026-11-04-1630-qwen35-35b-a3b-vllm-rocm-decode-gap.md` §2. The flag path ("Routed experts, no
  full unpack") is inferred from the derived step time: about 27 ms is too short to write the 64.4 GB of 16-bit
  copies at the listed 640 GB/s (about 100 ms). No source describes the kernels of `triton_unfused`; §3 of that
  report says only that it passes the device gate, accepts SiLU and takes the MXFP4 weights.
- **Form:** flowchart, left to right, 7 nodes, two subgraphs. Node labels are five words or fewer.
- **Changed in the revise pass:** the first node no longer says "8 tokens" (two different eights side by side, and
  the drafter was not introduced yet); the flag node no longer says "on the 4-bit weights" (not established by any
  source); the caption names the evidence for each path and says that neither was profiled.
- **Misreading risk:** the right-hand path read as a code reading or a profile. The caption says it is inferred.
- **Not rendered here:** GitHub renders the block; the publish step renders it to an image for other channels.

## F3 — The same flag, tested twice (Mermaid)

- **Status:** `ready` — a `mermaid` flowchart in `article.md`, section "My first test cleared the backend, and it was
  wrong".
- **Question:** why did the first test of the flag mislead, and what differed in the second?
- **Data:** none encoded. Node labels carry ledger numbers (rows 1, 2, 19, 20): the predicted step time, and the
  decode pair at 10k context of each test (default backend against the flag).
- **Form:** flowchart, top to bottom, 9 nodes in two branches (no drafter, with drafter). Node labels are five words
  or fewer; node ids avoid Mermaid's reserved words (`graph`, `end`).
- **Changed in the revise pass:** the rewrite's 11-node timeline of the whole day is gone. It gave away the Ornith
  result three sections early and named the 200 tok/s goal before the text did (reader issue 9), and its prediction
  node set a with-drafter rate (40 to 80 tok/s) against the no-drafter test (fact-check issue 5). The new diagram
  stays inside this section and carries the step-time prediction only.
- **Misreading risk:** "6.2 vs 8.7" read as a backend measurement; the node below it says it is not one.

## F4 — Every default-backend step sits just above the estimated 150 ms unpacking floor

- **Status:** `ready` — `img/F4.svg`, `img/F4-2x.png`.
- **Question:** does the derived step time match the unpacking estimate, and what is left with the flag?
- **Used:** section "With the drafter running, the flag cut a decode step from about 173 to 27 ms".
- **Data:** derived `step_ms` = 1000 × tokens per step ÷ mean `decode_tok_s`; tokens per step 2.881 and 2.953 from
  the server counters in `spec.txt` of each run (one value per run, applied to every depth); reference line at 150 ms
  (96 GB at 640 GB/s, an estimate).
- **Form:** `paired_bars`, one derived panel (lighter, dashed bars by the tool's convention), one reference line.
- **Seen in the PNG:** the 150 ms line crosses the three default bars near their ends; values at the bar ends; the
  reference label above the plot. Legible.
- **Misreading risk:** the bars read as profiled step times. Subtitle: "derived from counters, not profiled".

## F5 — The whole request is 3.9× faster at 10k context, but only 1.2× at 100k

- **Status:** `ready` — `img/F5.svg`, `img/F5-2x.png`.
- **Question:** where does a cold request with a 256-token reply spend its time?
- **Used:** section "The flag slows prompt reading, so deep cold requests gain least".
- **Data:** mean `ttft_s` (measured) and derived generation time `total_s − ttft_s` per row; totals are mean
  `total_s`; the annotation under each flag bar is the difference of the mean times to first token.
- **Form:** `stacked_split`, six bars.
- **Seen in the PNG:** two segments per bar with a legend, totals at the bar ends, the extra prompt time under each
  flag bar. Legible.
- **Misreading risk:** taken as typical session latency; these are cold prompts (the text says so right below).

## F6 — A different 35B stack clears 200 tok/s at 10k and 50k context

- **Status:** `ready` — `img/F6.svg`, `img/F6-2x.png`.
- **Question:** did anything reach the 200 tok/s goal on this card?
- **Used:** section "My verdict that no 35B reaches 200 tok/s here fell the same day".
- **Data:** labels `ornith15-w4a8-{10000,50000,100000}`, derived client-clock decode (gen_tokens − 1) ÷ (total_s −
  ttft_s) per request, mean of 3. Not the rows' stored `decode_tok_s` (the engine's server timing: 219.9 / 205.4 /
  175.2).
- **Form:** `dot_strip`, axis 140 to 240 (not zero-based, said in the caption), reference line at 200.
- **Seen in the PNG:** nine hollow dots, three mean ticks, means in a value column, the 200 line labelled "my 200
  tok/s goal (claimed)". Legible; at 100k one dot sits close to the mean tick. The dots are hollow because the rate
  is computed; the caption now says why (reader issue 2: the vLLM dots in Figure 1 are solid, since those rows
  store the client-clock rate).
- **Misreading risk:** read as Radiance against vLLM. Caption and footer say model, engine, weight format and drafter
  all differ.

## F7 — The flag pays off after about 7 generated tokens at 10k context, 88 at 100k

- **Status:** `ready` — `img/F7.svg`, `img/F7-2x.png`.
- **Question:** from which reply length is the flag ahead on a cold request?
- **Used:** Appendix C (moved out of the story in version 3; the story gives the two end values in one sentence).
- **Data:** estimate lines T(n) = mean time to first token + (n − 1) ÷ mean client-clock decode, per backend and
  depth; crossings derived; dots are the measured mean `total_s` at 256 tokens.
- **Form:** `crossing`, three small panels, each with its own time scale.
- **Seen in the PNG:** dashed estimate lines, crossing marker and label per panel, measured dots with values at the
  right. The 50k crossing label touches the grey line; still readable.
- **Misreading risk:** the lines read as measured at every length; legend and footer say they are estimates.
