# Figure manifest: S6.2, version 3 (rewrite 2026-12-03, revised 2026-12-04)

Data figures are rendered by `bench/core/figures.py` from `figures.json` into `img/`; the diagram is a Mermaid block in `article.md`. Rendered and looked at on 2026-12-04.

Numbering changed in the revision, so that the reader sees Figures 1, 2 and 3 in order: the JSON bars are F2 (were F4), the decode strip is F3 (was F5), and the paired time figure that the tool cannot draw yet is F4 (was F3; it has no line in the article any more). The old F2, a left-to-right chain of eight boxes for the three days, was cut: at page width it rendered as a strip nobody could read, and a small scope table replaced it.

## F1 — The routing rule (hero)

- **Status:** `ready` — Mermaid flowchart in `article.md`, directly under "The short version"; rendered to a PNG in the run's work dir with mermaid-cli 11 on 2026-12-04 and looked at: 11 nodes, top-down, about 770 px wide, every label readable.
- **Question:** which kind of sub-task goes to the free local model, which stays on Claude Haiku, and what decides.
- **Used in:** the first screen, as the hero figure. A candidate post image once the publish step renders Mermaid to PNG.
- **Data:** none encoded. The leaf boxes name task kinds measured in `campaigns/workers/2026-11-05-0320-ornith-usecases` and `campaigns/workers/2026-11-04-2207-docanalysis-ornith-vs-haiku`.
- **Form:** decision path, 11 nodes.
- **Changed in the revision:** the second question on the right is now "Does it need a complete list or a verdict?" (it was "Will I review the draft?", which sent incident lists and verdicts to the local model for anyone willing to review, against the article's own warning). The draft leaf holds "Summaries, notes on one document", as the routing table does. "Code from a spec" left the leaves: tests can check it, so it sits on the left path, and the table carries its "draft only" status. The Haiku leaf says "Incident lists, footnotes, conflicts, verdicts", all measured at high effort; the complete class list of a big log was measured at the highest effort and is in the tables only.
- **Phone variant:** the same block; top-down layout.
- **Misreading risk:** it reads as a general rule. It is the rule for one model, one engine and mostly single runs; the caption and "What to run" say so.

## F2 — With a shell and a brief that names the tool, the same JSON questions took 17 s, not 65

- **Status:** `ready` — rendered to `img/F2.svg` and `img/F2-2x.png`, looked at: two-line title, four row labels that each name the brief and the shell state, both value columns, the footer; nothing overlaps. The repeated series label under each row is gone (`short_labels` maps the one series to an empty text).
- **Question:** what changes the local model's session time on one task.
- **Used in:** the section on reasoning and tools.
- **Data:** `campaigns/workers/2026-11-05-0320-ornith-usecases/results/2026-11-05-0320-ornith-usecases/summary.jsonl`, rows with `task=json`, `size=S`, `preset=P0`, grouped by `brief` (V0, V1, V2, V3); fields `wall_s` and `gen` (× 0.001); statistic: mean of the single row per brief.
- **Form:** `paired_bars`, two panels (session time, generated tokens in thousands), one series.
- **Phone variant:** none specified; the article PNG reads at phone width.
- **Misreading risk:** the last row changes two things, the tool list (a shell with `jq` and `python3`) and the brief. The first three sessions had no shell. The row labels, the subtitle, the footer and the caption say so, and the table under the figure separates the two effects. One run per bar.
- **What the figure cannot show:** the task-only brief with a shell allowed (`json.S.V0.P0.bdata`, 37.6 s, 4,620 generated tokens). That session is committed as one `result.json` under `arms/` and as a row of `inputs/2026-11-05-0320-ornith-usecases/prompts.md`, not as a row of a JSONL file, and the tool reads JSONL rows only. NEW (optional): commit the prompt-test rows as a JSONL file under `results/`, or let `figures.py` read per-session `result.json` files; then this figure can carry a fifth row.

## F3 — One session decodes at about 220 tok/s at 10k context and 175 at 100k

- **Status:** `ready` — rendered to `img/F3.svg` and `img/F3-2x.png`, looked at: nine hollow dots, three mean ticks, values in the right column, the footer says the rates are derived from the request times and names the power cap; the tool's generic key line is gone.
- **Question:** how fast is the local model for one session, and how much does depth cost.
- **Used in:** the section on speed and capacity.
- **Data:** `campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/results/2026-11-04-1730-ornith15-w4a8-radiance/ornith15-w4a8/results.jsonl`, `kind=request`, labels `ornith15-w4a8-{10000,50000,100000}`; derived series `client_decode`, mean of 3 requests per depth.
- **Form:** `dot_strip`, axis 140 to 240 tok/s (not zero-based; the caption says so).
- **Phone variant:** none specified.
- **Misreading risk:** three depths read as a trend line. No fit is drawn, and the footer and caption say why.

## F4 — Session time per task, local model against Haiku, 15 pairs

- **Status:** `gap` — NEW: `bench/core/figures.py` needs (1) a metric and scale per series (the local rows store `wall_s` in seconds, the Haiku rows `duration_ms`), and (2) an x that pairs the rows of two files by a shared task key taken from a named field (`arm` minus its `.P0` / `.haiku` suffix), since these rows have no `label`. Alternatively the campaign commits one paired rows file (`task`, `engine`, `wall_s`, `score`), which the existing `dumbbell_pair` or `paired_bars` form could read as it is.
- **Question:** on which tasks is the local model faster, and by how much.
- **Used in:** nowhere yet. The article has no placeholder line for it (removed in the revision at the owner's request); the values are in the story table (10 pairs, with both scores) and in Appendix A1 (all 15).
- **Data:** `campaigns/workers/2026-11-05-0320-ornith-usecases/results/2026-11-05-0320-ornith-usecases/summary.jsonl` (`wall_s`, `.P0` rows) and `campaigns/workers/2026-11-05-0320-ornith-usecases/results/2026-11-05-0320-ornith-usecases/arms-haiku/ledger.jsonl` (`duration_ms`); one run per bar.
- **Form:** `dumbbell_pair` on a log axis, or `paired_bars`, 15 rows sorted by ratio.
- **Phone variant:** the 7 checkable tasks only.
- **Misreading risk:** Haiku's time includes API latency and its highest effort setting; it is not engine speed.
