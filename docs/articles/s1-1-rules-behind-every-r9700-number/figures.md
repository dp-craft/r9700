# S1.1 figure manifest

## F1 — What a number passes on this card before it reaches an article

- **Status:** `ready` — Mermaid flowchart in the article, directly after the short version (hero).
- **Question:** what has a speed number from this card been through before an article quotes it?
- **Used in:** hero, after "The short version"; the eight story sections follow its boxes in order.
- **Data source:** none (structure, not data). Nodes map to repository rules 14, 2, 16, 17, 7, 15, 18 and 1.
- **Form:** Mermaid `flowchart TD`, 11 nodes, labels of five words or fewer, no magnitudes.
- **Phone variant:** the publish step renders the Mermaid block to an image; top-down layout stays one column.
- **Misreading risk:** a reader takes the chain as "every number on the site has passed all of these". The July
  runs predate several checks; the caption says each box exists because a conclusion failed there, and the limits
  section says the rules did not prevent later mistakes.

## F2 — hipfire read prompts at half llama.cpp's speed at 18K and at a seventh of it at 73K

- **Status:** `ready` — rendered by `bench/core/figures.py` into `img/F2.svg` and `img/F2-2x.png`; PNG looked at (title
  in two lines, two lines with end labels, all six values readable, no overlap, log ticks at the measured depths).
- **Question:** what does the depth curve show that one depth hides? (Reader review issue 12: the depth rule carries the
  article's biggest number and had no picture.)
- **Used in:** the depth section, directly after the two-row table.
- **Data source:** `docs/findings/hipfire/2026-09-10-0100-hipfire-final-analysis.md`, read as report tables (`md_table`,
  provenance MEASURED, the same source objects as the 27B engine article's hipfire figure): §3.1 table 0, row `default`,
  columns 18k/37k/55k/73k (469.0, 260.5, 108.7, 80.5); §3.2 table 0, row `llama.cpp f16 KV`, columns @18k/@73k (901,
  594). The per-depth rows are not committed (the report's tables are the source, as the footer says). Statistic: the
  value as printed (one row per cell). No fit drawn: the llama.cpp line has two printed points, so a fit would be exit 2;
  the exponents in the text are the report's own (§3.2).
- **Form:** `lines`, one panel, both axes log, values printed at every marker, end labels.
- **Phone variant:** none rendered; the long form reads at phone width (two lines, six values). If wanted for a post, a
  feed variant with `values: "ends"`.
- **Misreading risk:** (1) the llama.cpp line looks like a measurement at 37K and 55K; it is a straight segment between
  its two printed depths, and the caption and footer say so. (2) The hipfire fall looks like a smooth power law; the
  text says it is really a kernel step at 32,768 tokens and the exponent summarises the range.
- **Replaced:** the version-1 draft's F2 was a Mermaid flowchart of `gpu_exclusive.sh`; the reader review (issue 10,
  cut list) found it restated the paragraph above it. Its two new facts (GET unload, the wait of at most a minute) are
  in the prose now.

## F3 — A growing conversation waited 14 s for its first token, a cold prompt of about the same size 90 s

- **Status:** `ready` — rendered by `bench/core/figures.py` into `img/F3.svg`, `img/F3-2x.png`, `img/F3-feed.svg`,
  `img/F3-feed-1080x1080.png`; all three PNGs looked at (title readable, bars and rep dots clear, the derived ratio on
  its own line, footer within three lines).
- **Question:** how much does the request shape (cold one-shot against a growing conversation) change the number at
  the same depth?
- **Used in:** the conversation section; the feed variant is the proposed post image.
- **Data source:** `campaigns/perf/2026-10-22-1406-vllm-sly-mxfp4-dflash/results/results.jsonl`; series "cold":
  rows `kind=request`, label `dx-cr140000` (2 rows, 135,691 / 135,692 prompt tokens; the footer prints both); series "conversation": rows
  `kind=turn`, `turn=8` (2 rows, 131,017 / 131,041 context tokens, 115,280 cached). Metric `ttft_s`, statistic mean of
  the rows, rep dots. Ratio 90.5 / 14.3 = 6.3x, derived. x grouped by the `engine` field (one value for both).
- **Form:** `paired_bars`, one panel, zero-based.
- **Phone variant:** `feed-1x1`, own title, subtitle, footer and alt.
- **Misreading risk:** read as "conversations are 6.3x faster". The two shapes do different work (about 16K new tokens
  against 135.7K); the caption says the cold bar is what a one-shot probe reports and the other what an agent waits.
  Context sizes differ by about 3.5% (131.0K against 135.7K); the footer prints both.

## F4 — Every one of these runs used host memory, even the 35B with 5.4 GiB of VRAM free

- **Status:** `ready` — rendered by `bench/core/figures.py` into `img/F4.svg` and `img/F4-2x.png`; PNG looked at
  (six rows readable, two panels, card-total line on the VRAM panel, values in a column right of the line). Row labels
  shortened in this pass to `27B Q4_K_M, 16-bit` etc. (the full `…, 16-bit KV` form was exit 6 against the card-total
  line); the subtitle says 16-bit or 8-bit is the KV cache type. Model names follow the digest (`UD-Q4_K_XL`,
  `35B-A3B UD-Q4_K_M`; fact-check issue 13). Tool note, not a gap: with one series the tool prints the series name
  (`peak`) as a sub-label under every row label (reader issue 23); no spec key hides it. Suggestion: NEW, optional
  `series_label: false` for single-series `paired_bars`.
- **Question:** what does a memory sample show that a calculator cannot?
- **Used in:** the memory section.
- **Data source:** `campaigns/quality/2026-07-14-0000-hardest-tasks-27b-vs-35b/results/summary.md`, heading "Per-cell
  aggregates", table 0, read as a report table (`md_table`, provenance MEASURED, the digest's printed peaks). Columns
  `peak VRAM` and `peak GTT`, rows (x = `cell`): `un-d128-f16-rb4096`, `xl-d128-f16-rb4096`, `q5-d128-f16-rb4096`,
  `q5-d128-q8-rb4096`, `q6-d128-q8-rb4096`, `a3b-d128-f16-rb4096`; scaled MiB → GiB (÷ 1024). Reference line: card
  total 32,624 MiB (31.86 GiB), measured.
- **Form:** `paired_bars`, two panels side by side (VRAM, host memory), one series.
- **Phone variant:** none rendered; the long form only. If wanted for a post: a feed variant with the GTT panel only.
- **Misreading risk:** (1) reading GTT use as "out of VRAM": the VRAM panel shows every peak below the card total, and
  the text says the cause is open. (2) The digest keeps one load row per configuration (the last); earlier load rows
  in `results/vram.jsonl` show other peaks (notes.md, inconsistencies; five of the six have one, higher by 688 MiB at
  most). The footer says "peaks as printed in the campaign digest, one boot per configuration" and the caption says
  an earlier boot peaked higher, by 0.7 GiB at most, and still below the card total (fact-check issue 6). (3) Only six of 14 configurations are drawn; the subtitle says so.
