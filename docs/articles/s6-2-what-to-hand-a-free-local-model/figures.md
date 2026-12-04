# Figure manifest: S6.2, version 3 (rewrite 2026-12-03, revised 2026-12-04)

Data figures are rendered by `bench/core/figures.py` from `figures.json` into `img/`; the diagram is a Mermaid block in `article.md`. Rendered and looked at on 2026-12-04.

Numbering follows reading order, so the reader sees Figures 1 to 4 in sequence. History: the first revision (2026-12-04) made the JSON bars F2 (were F4) and the decode strip F3 (were F5), and left the paired time figure as a gap F4 with no line in the article. On 2026-12-04 (later the same day) the figure tool learnt to pair the two files, the time figure was drawn and embedded in the checkable-work section, which comes before the JSON bars, so the ids moved once more: the time pairs are F2 (were the gap F4), the JSON bars F3 (were F2), the decode strip F4 (were F3). The old F2 chain of eight boxes for the three days was cut in the first revision: at page width it rendered as a strip nobody could read, and a small scope table replaced it.

Note for other files: the figure guide `docs/guides/figures.md` cites this figure as "S6.2 F4" in its source-object example; that example is the time-pairs figure, now F2.

## F1 — The routing rule (hero)

- **Status:** `ready` — Mermaid flowchart in `article.md`, directly under "The short version"; rendered to a PNG in the run's work dir with mermaid-cli 11 on 2026-12-04 and looked at: 11 nodes, top-down, about 770 px wide, every label readable.
- **Question:** which kind of sub-task goes to the free local model, which stays on Claude Haiku, and what decides.
- **Used in:** the first screen, as the hero figure. A candidate post image once the publish step renders Mermaid to PNG.
- **Data:** none encoded. The leaf boxes name task kinds measured in `campaigns/workers/2026-11-05-0320-ornith-usecases` and `campaigns/workers/2026-11-04-2207-docanalysis-ornith-vs-haiku`.
- **Form:** decision path, 11 nodes.
- **Changed in the revision:** the second question on the right is now "Does it need a complete list or a verdict?" (it was "Will I review the draft?", which sent incident lists and verdicts to the local model for anyone willing to review, against the article's own warning). The draft leaf holds "Summaries, notes on one document", as the routing table does. "Code from a spec" left the leaves: tests can check it, so it sits on the left path, and the table carries its "draft only" status. The Haiku leaf says "Incident lists, footnotes, conflicts, verdicts", all measured at high effort; the complete class list of a big log was measured at the highest effort and is in the tables only.
- **Phone variant:** the same block; top-down layout.
- **Misreading risk:** it reads as a general rule. It is the rule for one model, one engine and mostly single runs; the caption and "What to run" say so.

## F2 — Haiku took longer on all 15 tasks, 3.66 times as long on the middle one

- **Status:** `ready` — rendered to `img/F2.svg` and `img/F2-2x.png` on 2026-12-04 and looked at: 15 rows with reader labels, hollow local and solid Haiku dots, `from → to s` and the ratio inline on every row, axis 0 to 1,000 s, two-line title, footer naming the engines, Haiku's effort and its API time. Nothing overlaps; the vertical grid lines run behind some ratio texts (the form's normal behaviour). The short tasks sit close to zero on the linear axis, but every row prints its values, so nothing has to be read off the axis.
- **Question:** on which tasks is the local model faster than Haiku, and by how much.
- **Used in:** the section on checkable work, after the scores paragraph; it replaced the ten-row story table (scores and times). The scores are in the prose (12 of 15 level, three complete-list jobs where Haiku scored higher) and in Appendix A1, which keeps all 15 pairs with both scores.
- **Data:** `campaigns/workers/2026-11-05-0320-ornith-usecases/results/2026-11-05-0320-ornith-usecases/summary.jsonl` (source `local`: rows with `preset=P0` and no `rep`, field `wall_s`) and `campaigns/workers/2026-11-05-0320-ornith-usecases/results/2026-11-05-0320-ornith-usecases/arms-haiku/ledger.jsonl` (source `haiku`: field `duration_ms` × 0.001). Rows paired by the derived key `pair` = `arm` without its `.P0` / `.haiku` suffix; 15 pairs, ordered by ratio with `x.values`. Statistic: mean of the single row per task and model (one run each). Ratio: the tool's `ratio` pair series, Haiku ÷ local, printed `(derived)`. Haiku's `docsplit.S.V1` and `classify.M.V2` have no finished local pair and are not drawn.
- **Form:** `dumbbell_pair`, one panel, linear axis (the form has no log axis).
- **Phone variant:** not built. The manifest asked for the seven full-marks tasks only; a `feed-4x5` variant with those seven rows failed the layout check every time (exit 6: the plot overflows the 675 px canvas, and six rows still collide with the footer). The article PNG reads at phone width.
- **Misreading risk:** reading it as engine speed. Haiku's time includes API latency and its highest effort setting; the caption and the footer say so. One run per bar.

## F3 — With a shell and a brief that names the tool, the same JSON questions took 17 s, not 65

- **Status:** `ready` — rendered to `img/F3.svg` and `img/F3-2x.png`, looked at: two-line title, four row labels that each name the brief and the shell state, both value columns, the footer; nothing overlaps. The repeated series label under each row is gone (`short_labels` maps the one series to an empty text).
- **Question:** what changes the local model's session time on one task.
- **Used in:** the section on reasoning and tools.
- **Data:** `campaigns/workers/2026-11-05-0320-ornith-usecases/results/2026-11-05-0320-ornith-usecases/summary.jsonl`, rows with `task=json`, `size=S`, `preset=P0`, grouped by `brief` (V0, V1, V2, V3); fields `wall_s` and `gen` (× 0.001); statistic: mean of the single row per brief.
- **Form:** `paired_bars`, two panels (session time, generated tokens in thousands), one series.
- **Phone variant:** none specified; the article PNG reads at phone width.
- **Misreading risk:** the last row changes two things, the tool list (a shell with `jq` and `python3`) and the brief. The first three sessions had no shell. The row labels, the subtitle, the footer and the caption say so, and the table under the figure separates the two effects. One run per bar.
- **What the figure cannot show:** the task-only brief with a shell allowed (`json.S.V0.P0.bdata`, 37.6 s, 4,620 generated tokens). That session is committed as one `result.json` under `arms/` and as a row of `inputs/2026-11-05-0320-ornith-usecases/prompts.md`, not as a row of a JSONL file, and the tool reads JSONL rows only. NEW (optional): commit the prompt-test rows as a JSONL file under `results/`, or let `figures.py` read per-session `result.json` files; then this figure can carry a fifth row.

## F4 — One session decodes at about 220 tok/s at 10k context and 175 at 100k

- **Status:** `ready` — rendered to `img/F4.svg` and `img/F4-2x.png`, looked at: nine hollow dots, three mean ticks, values in the right column, the footer says the rates are derived from the request times and names the power cap; the tool's generic key line is gone.
- **Question:** how fast is the local model for one session, and how much does depth cost.
- **Used in:** the section on speed and capacity.
- **Data:** `campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/results/2026-11-04-1730-ornith15-w4a8-radiance/ornith15-w4a8/results.jsonl`, `kind=request`, labels `ornith15-w4a8-{10000,50000,100000}`; derived series `client_decode`, mean of 3 requests per depth.
- **Form:** `dot_strip`, axis 140 to 240 tok/s (not zero-based; the caption says so).
- **Phone variant:** none specified.
- **Misreading risk:** three depths read as a trend line. No fit is drawn, and the footer and caption say why.
