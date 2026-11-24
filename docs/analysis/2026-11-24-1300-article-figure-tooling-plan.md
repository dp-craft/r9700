# Article figure tooling plan (2026-11-24)

Plan only; nothing in `bench/`, `docs/` or the agents was changed. It refines the chart rules and tool gaps of
`2026-11-24-0340-tier-a-writing-and-visual-plan.md` §3 (cited as "plan §3", rules C1–C20, gaps G1–G13) against the
code, adds the gaps the first article manifest found (`docs/articles/s5-4-one-vllm-flag-moe-decode-gap/figures.md`,
cited as "S5.4 F1–F5"), and serves step 4 of `.claude/skills/article-write/SKILL.md`. Checked on 2026-11-24 by reading
`bench/core/report.py`, `bench/quality/make_charts.py`, `bench/quality/make_charts_detailed.py`, `bench/perf/kld_charts.py`,
their tests, `docs/articles.py`, and the committed rows the tier-A figures need. Headless Chrome was run once on a
committed SVG and on a test SVG, with output to the session scratchpad only.

## 1. Summary

- **The campaign chart tools are the wrong place for article figures.** `report.py` and `make_charts.py` render one
  campaign directory, auto-detect its kind, key series by `engine` or `config`, hardcode every title and read `tmp/`
  by design. An article figure is the opposite on each count. It combines several committed files (S5.4 F1 reads two
  arm files, F5 a third directory), needs one exact statistic (the mean of request rows, not the aggregate p50), its
  own title, subtitle and footer, a phone variant, and a printed value that must equal the article's. Bolting G4, G6,
  G8, G9 and G11 onto three campaign tools would build each one three times. `kld_charts.py` already solves most of
  this for one domain (a spec file, committed inputs only, `tmp/` refused, sha256 per input, a table twin per chart).
  **Recommendation:** generalise that pattern into one spec-driven article-figure tool, `bench/core/figures.py`.
  Forms are built once in a small shared module, `bench/core/svgkit.py`, plus a rasteriser, `bench/core/svg2png.py`.
  The campaign tools get only small fixes. This needs the iron rule 6c statement and the owner's yes (§4.1, O1).
- **PNG export: headless Google Chrome, already installed (158.0.8127.36, deb).** Tested here: CSS variables and
  `prefers-color-scheme` render correctly (light by default; `--blink-settings=preferredColorScheme=1` forces light,
  `=0` forces dark). Logical 540×675 at `--force-device-scale-factor=2` gives exactly 1080×1350 opaque RGB, and
  540×540 gives exactly 1080×1080. A chart takes ~0.5 s. Chrome is also the engine `make_charts.py text_w` was
  calibrated against. The one trap: a window smaller than the SVG **crops without warning**, so the wrapper sizes the
  window from the SVG itself and verifies the result. Nothing new needs installing; §6 gives the commands for a fresh
  box and the fail-loud rules.
- **Phone legibility must happen at generation time, not when rasterising.** The tools draw at 720–900 px with
  9–15 px text. At 1080 px that is 14–23 px against the ≥30 px target, and scaling the fonts afterwards breaks the
  text-width gutters. `svgkit` gets fixed presets (article, feed 1:1, feed 4:5) with minimum sizes it enforces.
- **Defects found in the code** (§2.2). `d9_correction.svg` (the S1.2 hero) has no generator any more: it lived in a
  campaign-local script that was overwritten, so G12 is "build", not "fix". `make_charts_detailed.py` is hardwired to
  one campaign's labels and has two dead flags. The shared `heatmap` prints a pass/fail legend on the 0–1 ramp charts
  and white labels on light-yellow cells (seen in the render). `report.py` truncates series names and spaces depths
  evenly whatever their values. S2.1 has the same mean-vs-p50 trap as S5.4 (cold p50 42.6946 vs mean 42.66; warm p50
  3.1352 vs mean 3.12).
- **Order:** rasteriser → shared module → spec tool core → first forms (paired bars, dumbbell pair, dot strip, time
  split, derived series) → lines and heatmap → table image → campaign-tool fixes (independent). The first four steps
  unblock S5.4 F1/F1p/F2/F4/F5, the S2.1 hero and the S1.2 hero with their post images.

| # | work item | size | depends on | unblocks |
|---|---|---|---|---|
| K1 | `bench/core/svg2png.py`: Chrome wrapper, exact sizes, opaque check, ≤5 MB, margin check, prerequisite check (G1b) | S | Chrome, `fonts-noto-core`, `python3-pil` (all present) | every post image; re-export of `docs/articles/assets/reasoning_budget_sweep.png` |
| K2 | `bench/core/svgkit.py`: theme tokens, frame (title/subtitle/footer/alt), presets, text measure and wrap, ticks, reference marks, rep dots (G1a, G6, G8, G9 at the primitive level) | S–M | — | K3–K8 |
| K3 | `bench/core/figures.py` core: spec, committed-only inputs, row engine, statistics, `expect` check, table twin, sources hashes (G4 data side, G6, G9, G11/C20, G17) | M | K2 | all article figures |
| K4 | forms 1: `paired_bars` (+panel, rep dots, ref tick), `dumbbell_pair`, `dot_strip` (+mean tick, ref line), `stacked_split` (G3, G4, G5, G8, G12, G14) | M | K3 | S5.4 F1/F1p/F2/F4/F5; S2.1 hero + post; S1.2 hero + post |
| K5 | derived series registry: client-clock decode, generation time, step time from cited constants, constant-rate model lines and crossing (G15) | S | K3 | S5.4 F3, F4, F5 |
| K6 | `lines`: numeric x (a: linear, small multiples; b: log x, fit k/R²/n/range in label, dashed INFERRED projection) (G2) | M | K3 | S5.4 F3 (6a); S3.1 hero B, S2.1 conversation redraw, S1.1/S4 depth curves once rows are committed (6b) |
| K7 | `heatmap`: row and column filter, legend from spec, contrast-aware labels, symbol per verdict (G7, G13) | S | K3 | S3.1 hero A + post |
| K8 | `table`: decision table as an image, ≤4 columns × ≤8 rows, wrapping, colour + symbol + word (G10, option a) | M | K3, owner decision O4 | S1.1, S5.2, S6.2 post images |
| K9 | campaign-tool fixes: heatmap legend and label colour, no truncation in `report.py`, zero-based TTFT lines, alt lines, `make_charts_detailed.py` guard (C3, G2-campaign, G9) | S each | K2 for the shared bits | campaign appendices; no article depends on them |
| K10 | pipeline: the writer emits `figures.json` beside `figures.md`; step 4 runs `figures.py check` then `render`; the fact-checker reads `img/values.md` | S (agent and skill text) | K3, owner decisions O2/O3 | the whole figure loop |

## 2. Inventory of the chart tools

Four tools draw charts. `stack/gpu/monitor.py` draws a live terminal character chart, which is out of scope.
`campaigns/perf/2026-11-04-1527-…/comparison/merge.py` only prepares rows for `report.py`.

| tool | CLI | inputs (committed / `tmp/`) | outputs | forms → files | titles | theme | canvas, fonts | shared code | tests |
|---|---|---|---|---|---|---|---|---|---|
| `bench/core/report.py` (1002 lines) | `report.py DIR… [--charts DIR] [--appendix FILE] [--include DIR]` | throughput: `results/results.jsonl` (committed; aggregate, turn, power, spec, gpu rows), `failures.txt`; sweep: `sweep-summary.json`, `sweep-log.jsonl`; quality kind: `tmp/outputs.jsonl` + `scores_deterministic`, `judge_scores`, `vram.jsonl`; agentic: `tmp/rep*/<arm>/` transcripts, server logs, `gpu_samples.csv`; every kind: GPU CSVs under `tmp/**` → `gpu_peaks.json` | `results/charts/*.svg`, `results/appendix.md` (data tables, log-log fit table, failure notes), `results/gpu_peaks.json` | `hbar`, `stacked_tokens`, `dumbbell` (ttft→ttfa only), `scatter_quality_cost`, `small_multiples` (2 columns, own scale each), `heatmap`, `lines` (categorical x, end labels). Throughput: `depth_prefill`/`depth_decode` (p50 of aggregate rows, one series per `engine`), `conc_aggregate`/`conc_perstream`/`conc_ttft`, `thinking`, `memory`, `conv_prefill_new`/`conv_decode`/`conv_ttft`, `power_phase`; sweep: `sweep_{ub,batch}_{tps,vram}`; quality: 8 charts; agentic: `agentic_speed`, `agentic_loops` | hardcoded strings | inline `<style>`: `--surface --ink --ink2 --muted --grid --axis --s1…--s8`, dark set under `@media (prefers-color-scheme:dark)`; status colours and ramps are fixed hex; heatmap labels always `#fff` | width 720 (heatmap 760; scatter 720×470, lines 720×340). Title 15, subtitle 11, labels 12.5, ticks 10.5–11, small-multiple text 10–10.5, heatmap 9.5–10. Fixed 168 px label gutter with truncation (`[:16]`, `[:17]`, `llamacpp-` stripped) | its `svg`, `_title`, `esc`, `nice_max`, `SLOT_*`, `gpu_peaks` are imported by `kld_charts.py` and `make_charts.py` | `bench/core/test_report.py`: agentic formulas, campaign layout, `label_depth`/`row_depth`; nothing checks SVG content; scratch in machine `/tmp` (`tempfile`) |
| `bench/quality/make_charts.py` (819) | `--campaign DIR \| --dir DIR [--charts DIR] [--order a,b,…] [--calibration f,…]` | `tmp/outputs.jsonl` (raw; the config list comes from it); `vram.jsonl` (results or tmp); `results/scores_{deterministic,typescript}.jsonl`, `judge_scores.jsonl`; `inputs/calibration*.jsonl`, `inputs/sweeps.json`; GPU CSVs via `report.gpu_peaks` | `results/charts/*.svg`, `results/appendix.md` (data table, judge detail), `results/gpu_peaks.json` | `hbar` (+dashed refs), `stacked_tokens`, `dumbbell` (ttft→ttfa→ttlt), `spread` (worst/mean/best over tasks × reps; `mean=None` for pairs), `scatter_quality_cost` (+y refs), `small_multiples`, `line_panels` (categorical x, own y per panel, from `sweeps.json`), `heatmap`. Files: `quality_vs_cost`, `quality_vs_time`, `scorecard`, `quality_deterministic`, `quality_judge`, `token_economy`, `throughput`, `latency`, `memory_power`, `task_heatmap`, `capability`, `hard_pass`, `fluctuation`, `rerun_value`, `objective_breakdown`, `sweep_*` | hardcoded; only `sweeps.json` carries `title`, `xlabel`, `file` | same CSS as `report.py` (multi-line, 16 slots cycled) | min width 720, grows: `text_w`/`gutter`/`fit_w` (calibrated against headless Chrome) — no truncation. Same font sizes; line-panel refs 9 | duplicates `report.py`'s toolkit (palette, `_style`, `svg`, `esc`, `hbar`, `stacked_tokens`, `dumbbell`, `scatter`, `small_multiples`, `heatmap`), diverged (gutter fix only here) | `bench/quality/test_aggregate.py`: `--campaign` layout, `gpu_peaks`, module import; nothing checks SVG content; scratch in `/tmp` |
| `bench/quality/make_charts_detailed.py` (291) | `--campaign DIR \| --dir DIR [--charts DIR] [--scores F] [--orig F]` (both flags parsed, **never used**) | `results/summary_by_task.json`, `configs.jsonl`, GPU CSVs | `results/charts/detailed/d1…d8_*.svg`, `results/appendix-detailed.md` | imports `make_charts` by path; adds `scatter_panels`. Charts d1–d8 for the **hardest-tasks campaign only**: hardcoded labels (`un-d128-f16-rb4096` … `a3b-d128-f16-rb4096`), `TASK_ORDER`, `QUANT_ORDER`, `MODEL_SLOT` | hardcoded, with emoji | as `make_charts.py` | 720–760; scatter ticks 9, labels 10 | `make_charts.py`, `aggregate.py` | import only |
| `bench/perf/kld_charts.py` (595) | `--spec <campaign>/inputs/kld-charts.json [--campaign DIR]` | committed JSON only (`kld_forced`, `kld_forced_diff`); refuses a `tmp/` segment, a symlink into `tmp/` and `..` escapes; checks labels against the spec | `<out>/charts/kld-{scorecard,effects,typical-vs-mean}.svg`, `<out>/appendix.md` (a table twin per chart: value, field, source file), `<out>/sources.json` (sha256 of spec and inputs) | dot + 95% CI band scorecard with a bar panel, forest plot of paired effects with a zero line, log-axis median/mean/p90; legend; `<title>` tooltip and `data-kind` attribute on every mark | hardcoded | `report.py`'s CSS (imported) | width ≥900; title 15, labels 12, ticks 10.5, legend 11.5 | imports `report.py` | `bench/perf/test_kld_charts.py`, 13 tests: XML parses, every value present, sort order, resolved logic, tooltips, log clamp, `tmp/` refusal, sha256, table twins; scratch under `bench/perf/tmp/` (rule 19) |

Callers: `report.py` is the last step of every `gen_campaign.py` `run.sh` (24 committed campaign scripts call it);
`make_charts.py` and `make_charts_detailed.py` run from `bench/quality/run_capture.sh`; `kld_charts.py` from the KLD
campaign's `run-compare.sh`. Any change to their default output changes what those pipelines write into committed
`results/charts/`.

### 2.1 What is shared, and what is duplicated

- `kld_charts.py` reuses `report.py` primitives and is the cleanest design: spec in, committed inputs only, hashes and a
  table twin out, every mark carries a tooltip, and its tests assert on the SVG content.
- `make_charts.py` re-implements `report.py`'s toolkit and fixed its label clipping (`text_w`, `gutter`, `fit_w`);
  `report.py` still clips and truncates. Two copies of `hbar`, `stacked_tokens`, `dumbbell`, `scatter_quality_cost`,
  `small_multiples` and `heatmap` exist, and they have drifted apart.
- `report.py render_quality` and `make_charts.py` are two quality pipelines (gen_campaign quality kind vs the TS
  harness). Merging them is out of scope here.
- No tool exports PNG, and no tool takes a title, subtitle, footer, alt text or annotation from its input. The two
  exceptions are `sweeps.json` titles and `make_charts` reference bands.

### 2.2 Defects found while reading (none fixed here)

1. **`d9_correction.svg` has no generator.** The chart in
   `campaigns/quality/2026-07-13-1657-27b-quality-at-depth/results/charts/detailed/` was drawn by the campaign-local
   `make_charts_detailed.py` of commit `13fb580` (D9: `small_multiples` of `--orig` vs `--scores`). Commit `219a1fe`
   overwrote that script with the hardest-tasks version, which `45ffa8c` then moved to `bench/quality/`. The flags
   survive, unused. G12 therefore needs a new chart. The inputs are committed:
   `results/scores_typescript.orig.jsonl` (120 rows) and `results/scores_typescript_regraded.jsonl`.
2. **`make_charts_detailed.py` is single-campaign.** On the 1657 campaign it would write quant-ladder charts with
   empty panels next to the stale budget and KV charts. It should refuse a campaign whose labels it does not know.
3. **`heatmap` (both copies) hardcodes its subtitle** "green = pass · red = fail · amber = truncated/partial · shaded =
   judge score". That legend is wrong on `objective_breakdown.svg` and `d8_objective_by_task.svg`, which use a 0–1
   red→green ramp. **Cell labels are always white**: in the render of `objective_breakdown.svg`, "0.36" on `#f6d24b`
   and "0.51" on `#c6d94a` are low-contrast (C10).
4. **`report.py lines` spaces x categorically.** 8K, 32K, 64K and 128K sit at equal distances, so the axis is neither
   linear nor log (C6). Series names are cut to 17 characters (the "Qwen3.5-35B Sly t…" in S5.4 F-rejected).
5. **`report.py` depth charts plot the p50 of aggregate rows.** S5.4 and S2.1 quote means of request rows. At 0733 the
   cold 32K p50 is 42.6946 (mean 42.659 → 42.66) and the warm p50 is 3.1352 (mean of 4 → 3.12). Any chart from the
   aggregate rows contradicts its caption.
6. **No SVG except the KLD charts has an accessible name.** Each has `role="img"` but no `<title>` or `aria-label`.
7. `docs/articles/assets/reasoning_budget_sweep.png` is 2160×1110 landscape from an unknown rasteriser (pre-restructure).
   It is not 4:5 or 1:1 and should be re-exported through K1.
8. `test_report.py` and `test_aggregate.py` put scratch files in machine `/tmp` (`tempfile.mkdtemp`), against iron
   rule 19. `test_kld_charts.py` does it right. This is an observation for the owner, not a change to make while here.
9. CLAUDE.md's fixpoint says Ubuntu 24.04; `/etc/os-release` says **Ubuntu 26.04.1 LTS**. Python is 3.14.4 and is
   PEP 668 externally managed. The owner should update the fixpoint.

## 3. What to use for what

"Today" names what exists; "Article figure" is the planned route (K-numbers from §1). Data paths were checked on
2026-11-24.

| data shape | today (tool → chart) | fit for an article? | article figure |
|---|---|---|---|
| Depth curve, ≥4 depths, one or more engines | `report.py` `depth_prefill`/`depth_decode`: p50, engine-keyed, categorical x; exponent only in the appendix table | no: C6 (axis), C1 (title), G2 (exponent off the chart), p50 vs quoted statistic | K6b `lines` with log x and original-unit ticks, k/R²/n/fit range in the series label, dashed `INFERRED` projection with its range. S1.1/S4 only after the hipfire depth rows are committed (plan §6) |
| 2–3 depths (no curve allowed: S2.1, S5.4, S6.2) | `report.py lines` would join the points | no (implies a curve, iron rule 16) | K4 `paired_bars` or `dot_strip` per depth, no connecting lines, "3 depths, no fit" footer |
| Two-arm A/B per depth, with a cost metric | none (`hbar` prints one series; `lines` keys by engine) | — | K4 `paired_bars` with a second aligned panel (S5.4 F1, F1p) |
| Cold vs warm pair at the same prompt size | `report.py dumbbell` is ttft→ttfa only | no | K4 `dumbbell_pair` (hollow cold → solid warm, ratio label `INFERRED`) from `prefix_mode` request rows (S2.1 hero: `campaigns/perf/2026-07-13-0733-27b-serving-substrate/results/results.jsonl`, `pf-cr{8000,32000,64000}`, `warm-cr32000`) |
| Reps at small n (n ≤ 10) | `kld_charts` CI band only; `make_charts spread` mixes tasks and reps | no (C5) | per-rep dots plus a mean tick in every K4/K6 form, from `rep` |
| Quality per config | `make_charts` `capability`, `hard_pass`, `scorecard`, `quality_vs_time`, `fluctuation` | in the long form with captions; no per-rep display | K4 `dot_strip` of per-rep means from `results/scores_typescript.jsonl` (`config`, `rep`, `score`); latency from `results/summary.json` (`ttlt_s`; committed, so no `tmp/` needed) |
| Swept parameter (budget, quant) | `make_charts line_panels` via `inputs/sweeps.json` (means only, categorical x) | partly (G5 missing) | K6a `lines` with categorical ticks and rep dots (S3.1 hero B: 78.31 → 78.59, 156.9 → 216.7 s from `summary.json`; per-rep means 77.2 / 78.3 / 79.4 for `un-d128-f16-rb4096`, checked) |
| KLD scores and paired effects | `kld_charts.py` (K1–K3 charts) | yes in the long form (titles hardcoded, ≥900 px wide, no feed variant) | use as is; add a feed variant only if S1.2 posts a KLD image (not planned) |
| Breakdown (config × objective, task × objective) | `make_charts objective_breakdown`, `task_heatmap`; `make_charts_detailed d8` | long form after the legend and label fixes (§2.2 item 3) | K7 `heatmap` with row and column filter and words or symbols in cells (S3.1 hero A, post: lint/types/tests × recommended cells) |
| Decision table (routing, rules, suspects, events) | Markdown tables | yes in the long form (C17) | K8 `table` image for the post, if the owner picks option a for G10 (O4) |
| Time split of a request (prompt vs generation) | none (`stacked_tokens` stacks token counts) | — | K4 `stacked_split`: segments `ttft_s` and `total_s − ttft_s`, means of request rows (S5.4 F2) |
| Before/after with a reference line or tick | `make_charts hbar refs` and `spread(mean=None)` for one-series pairs | partly | K4 `dumbbell_pair` (S1.2 voided → clean on one 0–100 axis, from `scores_typescript.orig.jsonl` vs `scores_typescript_regraded.jsonl`); `dot_strip` + labelled ref line (S5.4 F5, 200 tok/s); `paired_bars` + ref tick (S5.4 F4, ~150 ms `CLAIMED` bandwidth estimate) |
| Derived and model quantities (break-even, step time, client-clock rate) | none | — | K5 registry; derived series are tagged `INFERRED` and drawn dashed or lighter automatically (S5.4 F3, F4, F5) |
| Memory per config or engine | `report.py`/`make_charts` memory panels (own scale each) | long form only | K4 `paired_bars`/`dot_strip` reading committed `results/gpu_peaks.json` (`MEASURED`, iron rule 7); never a calculator output |
| Concurrency scaling, conversation turns | `report.py conc_*`, `conv_*` (TTFT axes not zero-based) | long form after the K9 zero-base fix | K6a `lines` if an article needs a post image of it |

## 4. What is missing, as capabilities

### 4.1 Why a spec tool, stated per iron rule 6c

No existing tool covers article figures. `report.py` and `make_charts.py` are one-directory, auto-detecting campaign
renderers. Their series key (`engine`/`config`) and statistic (aggregate p50, cell means) are fixed, and their titles
are hardcoded. Their inputs include `tmp/`, and their outputs land in committed campaign folders that 24 campaign scripts
regenerate. An article figure needs multi-file committed input, a chosen statistic with an exact printed value, and
its own titles, footer, annotations, alt text and phone variant. It must be written into the article's folder, not a
campaign's. `kld_charts.py` shows the right shape for this, but only for KLD JSON. The tool improvement is therefore:
**generalise the `kld_charts.py` pattern into `bench/core/figures.py`.** It takes a spec per article and its forms come
from a shared `svgkit.py`. The campaign tools stay campaign tools. The alternative is a `--figures SPEC` mode inside
`report.py`. It works the same but grows a 1000-line file that every `run.sh` imports. It is listed as owner decision
O1.

Spec location and outputs follow the article folder contract of the skill (decision O2):

```
docs/articles/<id>-<slug>/figures.md          prose manifest (writer; unchanged role)
docs/articles/<id>-<slug>/figures.json        machine spec (writer, K10) — input, not a chart
docs/articles/<id>-<slug>/img/F1.svg          long-form figure, theme-aware (light/dark)
docs/articles/<id>-<slug>/img/F1-feed.svg     phone variant, light only, 540×540 or 540×675 logical
docs/articles/<id>-<slug>/img/F1-feed-1080x1080.png
docs/articles/<id>-<slug>/img/values.md       table twin: every printed value, statistic, n, row labels, provenance
docs/articles/<id>-<slug>/img/sources.json    sha256 of spec and inputs, tool git rev, Chrome version, font
```

Dependency direction holds: the spec in `docs/` points at `campaigns/`, and `bench/` code names no `docs/` path.

### 4.2 Capabilities per tool

New gap ids continue the plan's list: **G14** time-split stacked bars (S5.4 F2), **G15** derived series (S5.4 F3,
F4, F5), **G16** multi-source, arm-keyed input with committed-only provenance (G4 part a, generalised), **G17**
statistic choice plus `expect` check (G11 for article figures; catches the p50 trap at render time).

**K1 `bench/core/svg2png.py` — size S (≈200 lines + tests). Refines G1b.**
- `svg2png.py IN.svg [--out PNG] [--scale 2] [--target 1080x1350|1080x1080] [--theme light|dark] [--preview]`,
  `--check-prereqs`. Window size comes from the SVG's `width`/`height`, so it never crops (§5).
- Checks (exit 4 on failure, naming the check): exact pixel size, colour type RGB without alpha (IHDR, stdlib), file
  ≤5 MB, and a blank safe-margin band (PIL: the outer 40 px must equal the surface colour, which catches overflow and
  clipping).
- Writes a sidecar entry (Chrome version, `fc-match` font, scale, theme, sha256 of SVG and PNG) into the caller's
  `sources.json`, or into `<png>.json` when run alone (iron rule 2).
- `--preview` also writes a 400 px-wide downscale for a desktop look before the phone check.

**K2 `bench/core/svgkit.py` — size S–M (≈250 lines + tests). Primitive level of G1a, G6, G8, G9.**
- Theme tokens: the existing light/dark variables, plus a light-only variant for feed output.
- `frame()`: title (wrapped to at most 2 lines), subtitle, provenance footer, `<title>`/`aria-label` from the alt text.
- Presets with enforced minimums (§5.3): `article` and `feed-1x1`/`feed-4x5`.
- `text_w`, `gutter` and `wrap`, moved from `make_charts.py` with its Chrome calibration. Nice ticks on linear and log
  axes.
- Marks: reference line, reference tick, callout, rep-dot strip, legend-by-direct-label.
- A layout error (not a warning) when a label exceeds its box at the preset's minimum font size. The message names
  the label and points at `short_labels` in the spec.

**K3 `bench/core/figures.py` core — size M (≈400 lines + tests). G4 data side, G6, G9, G11/C20, G16, G17.**
- CLI:
  - `figures.py check --spec <article>/figures.json [--only F1,…]`: validate, compute and compare `expect`; writes
    nothing.
  - `figures.py render --spec … [--only …] [--png] [--draft]`.
- Inputs are repo-relative paths. A `tmp/` segment, a symlink into `tmp/` or an escape is refused, as in
  `kld_charts.resolve`. An input not tracked by git is refused unless `--draft` is set, which prints a warning per
  file (decision O5).
- Row engine:
  - `where` (exact match), `prefix`, and `x` taken from a field or from a label-suffix regex. The `-NNNNN` suffix of
    the S5.4 labels is handled here; `report.py label_depth()` parses neither.
  - Series from an explicit list of `{source, label_prefix}`, never from `engine`.
  - Statistics: `mean` (the default for `kind=request`), `median`, `min`, `max`, `n`, per-rep values, and per-rep means
    over tasks for quality scores.
  - `aggregate_field` exists only as an explicit opt-in, and its footer then says "p50 of aggregate rows".
- These semantics must match `docs/articles.py stat` (`--where`, `--prefix`, `--group`, mean/median), so a ledger's
  "how checked" value equals the chart's. Put the engine in an importable function. `articles.py` can later import it,
  since docs → bench is the allowed direction; that change is its author's, after O3.
- `expect`: the article's numbers as printed, per series and x. A mismatch after formatting is exit 5, and the message
  lists figure, series, x, expected and computed. This is the guard that stops a p50 chart under a mean caption.
- Outputs: SVG per figure and feed variant, `values.md` (the table twin as in `kld_charts`, with provenance per value:
  `MEASURED` + row labels, or `INFERRED` + the computation, or the constant's own tag and source), `sources.json`, and
  an alt line per figure (from the spec, with the printed values checked against `values.md`).

**K4 forms, batch 1 — size M (≈350 lines). G3, G4 (b–d), G5, G8, G12, G14.**
- `paired_bars`: rows = x values, two series per row (grey baseline, one accent), zero-based. Mean printed at each bar
  end, rep dots on each bar, an optional second aligned panel sharing the rows (cost), an optional reference tick.
  Covers S5.4 F1, F1p and F4.
- `dumbbell_pair`: one row per x, hollow → solid with both values printed, an optional `INFERRED` ratio label, and one
  shared zero-based axis. Covers S2.1 cold → warm and S1.2 voided → clean on 0–100 (G12, with the states told apart by
  marker as well as colour).
- `dot_strip`: rows = x or config, rep dots, mean tick with printed value, labelled reference line. Covers S5.4 F5 and
  per-rep quality.
- `stacked_split`: horizontal stacked bars with segments from two fields (or a field and a derived difference), total
  printed, shared zero-based axis. Covers S5.4 F2 (G14).

**K5 derived series — size S. G15.**
- A named registry, not an expression evaluator:
  - `client_decode` = (gen_tokens − 1) / (total_s − ttft_s) per row (S5.4 F5; the row field `decode_tok_s` there is
    Radiance's server timing).
  - `gen_time` = total_s − ttft_s.
  - `step_ms` = 1000 × constant / stat(decode), with the constant carrying `value`, `provenance` and `source`
    (S5.4 F4: 2.881 and 2.953 tokens per step from the findings doc's counters, `INFERRED`).
  - `rate_model` = stat(ttft) + (n − 1) / stat(decode) over an n range, plus its crossing point (S5.4 F3).
  - `ratio` for annotations.
- Derived values are tagged `INFERRED` in `values.md` and drawn dashed or lighter. When measured and derived marks
  share a figure, the footer says which is which.

**K6 `lines` — size M. G2, G5.**
- 6a: numeric linear x, categorical ticks when asked, small multiples with per-panel y stated in the panel label,
  zero-based by default, rep dots, end labels never truncated (S5.4 F3 with K5; S3.1 hero B).
- 6b: log x and/or log y with original-unit ticks. A log-log fit (reuse `report.loglog_fit`) printed in the series
  label as "k = −0.294, R² 0.992, n 4, 18k–73k". A dashed projection segment labelled `INFERRED` with its fit range,
  refused when the projection exceeds a spec-set multiple of the deepest point and that multiple is not stated
  (iron rule 16). Covers S1.1/S4 depth curves, once rows exist.

**K7 `heatmap` — size S. G7, G13.**
- Row and column filters, a legend text from the spec, label colour chosen by contrast against the cell, and an
  optional symbol or word per verdict cell (C10). Covers S3.1 hero A and its post variant (lint/types/tests ×
  recommended cells).

**K8 `table` — size M. G10 option a; only after O4.**
- Rendered from a committed JSONL/CSV table (`columns`, `rows`, verdict field), ≤4 columns and ≤8 rows per image.
- Text wraps with `svgkit.wrap` at no more than 3 lines per cell, and the tool fails beyond that. Verdicts show as
  colour + symbol + word; the n stays in the cell (C19); a 2-page split is offered for 4:5.
- The S6.2 routing table needs its ledger committed as rows first (plan §6).

**K9 campaign-tool fixes — each size S, independent, lower priority.**
1. `heatmap` in `make_charts.py` and `report.py`: a `sub=` parameter (pass the ramp legend for
   `objective_breakdown`/d8), and label colour by contrast.
2. `report.py`: replace the fixed 168 px gutter and the `[:16]`/`[:17]` cuts with `svgkit.gutter`/`text_w`.
3. `report.py`: zero-based `conv_ttft`, `conc_ttft` and sweep VRAM, or a difference panel (C3).
4. `report.py`: exponent, R² and fit range in the depth-chart series labels, and numeric depth spacing (G2, campaign
   side; size M).
5. All three appendix writers: an alt line under each embedded chart (G9).
6. `make_charts_detailed.py`: drop or wire `--scores`/`--orig`; refuse a campaign without its known labels.
7. G5 rep dots in `make_charts spread`/`line_panels`: only if a campaign appendix needs it; articles use K4/K6.

**K10 pipeline integration — size S, text only, needs the owner's yes.**
- `article-writer` writes `figures.json` next to `figures.md` (the spec is data; the writer still never runs a tool).
- Skill step 4 runs `figures.py check` for every article, then `render --png` for approved figures, then the
  figure-only re-reviews.
- `article-fact-checker` compares `img/values.md` with `sources.md`.
- `articles.py figures` could read the figure status from `figures.json`. The writer's rule "never run a chart tool:
  they write into shared campaign folders" no longer holds for `figures.py`, which writes only the article's `img/`
  (O3).

### 4.3 Where a shared module pays, and where it does not

- **Pays:** `svgkit.py` for every new form and for the presets. Phone legibility, titles, footers, alt text,
  annotations and the Chrome-calibrated text measure are then written once instead of three times. `report.py` should
  import `text_w`/`gutter` and the contrast helper from it for K9 items 1–2, which removes the drift where only
  `make_charts.py` got the clipping fix.
- **Pays:** one row/statistic engine shared by `figures.py` and `articles.py stat`, so the ledger and the chart compute
  the same number.
- **Does not pay:** porting the existing campaign renderers (`render_throughput`, `render_quality`, `make_charts.main`,
  `make_charts_detailed`, `kld_charts`) onto `svgkit`. They have 24+ callers and committed outputs, and no article
  needs it. The risk is silent changes to committed charts. Keep their output byte-stable and guard that with a
  golden test (§7).
- **Does not pay:** merging the two quality pipelines (`report.py` quality kind vs `make_charts.py`), or a feed mode
  in `kld_charts.py` until an article posts a KLD image.

### 4.4 Implementation order (recommended)

1. **K1** `svg2png.py` with prerequisite checks and its tests. It is useful at once for long-form rasters of existing
   charts, and its smoke test proves the box.
2. **K2** `svgkit.py`, then **K3** `figures.py` core: two separate changes ("one tool per change", skill step 4),
   each with its code review.
3. **K10** freeze the `figures.json` format in `docs/guides/figures.md`; owner decisions O2/O3; agent and skill text.
4. **K4 + K5 + K6a**, then render S5.4 F1–F5 (with F1p), the S2.1 hero and the S1.2 hero with their post variants.
   Run `figures.py check` against the quoted values, then the figure-only re-reviews. This is the first end-to-end
   use and covers slots 2–4.
5. **K7** and **K6b**: S3.1 heroes; S2.1 conversation redraw; S1.1/S4 curves once rows are committed.
6. **K8** after O4: the post images of S1.1, S5.2 and S6.2.
7. **K9** items 1–3 and 5–6 whenever convenient (small, independent); item 4 when a campaign write-up needs it.

### 4.5 Spec sketch (S5.4 F1 with its phone variant)

```json
{
  "article": "S5.4",
  "sources": {
    "k7":  "campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/results/2026-11-04-1557-35b-perf-10k-50k-100k/dflash-k7/results.jsonl",
    "unf": "campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/results/2026-11-04-1557-35b-perf-10k-50k-100k/dflash-unfused/results.jsonl"
  },
  "figures": [{
    "id": "F1", "form": "paired_bars", "preset": "article",
    "title": "One vLLM flag: 35B-A3B MXFP4 decode 16.6 → 110.2 tok/s at 10k (Sly 1.9.1, R9700)",
    "subtitle": "Mean of 3 requests (dots: each request) · cold prompts, 256 generated tokens",
    "footer": "DFlash K=7, ctx 262000, fp8 KV, 210 W · campaign 2026-11-04-1527 · 3 depths, no fit",
    "where": {"kind": "request"},
    "x": {"from_label": "-(\\d+)$", "name": "context (tokens)", "fmt": "{:,}k", "scale": 0.001},
    "series": [
      {"name": "default (EMULATION)", "source": "k7",  "label_prefix": "dflash-k7-",      "color": "grey"},
      {"name": "triton_unfused",      "source": "unf", "label_prefix": "dflash-unfused-", "color": "accent1"}
    ],
    "panels": [
      {"metric": "decode_tok_s",  "stat": "mean", "reps": "dots", "unit": "tok/s", "fmt": "{:.1f}"},
      {"metric": "prefill_tok_s", "stat": "mean", "reps": "dots", "unit": "tok/s", "fmt": "{:,.0f}"}
    ],
    "expect": {"decode_tok_s": {"default (EMULATION)": {"10000": "16.6", "50000": "15.4", "100000": "15.8"},
                                "triton_unfused":      {"10000": "110.2", "50000": "92.9", "100000": "67.3"}}},
    "annotations": [{"panel": 0, "x": 10000, "series": "triton_unfused", "text": "6.6× (INFERRED: 110.2 / 16.6)"}],
    "alt": "Paired horizontal bar chart, three rows for 10k, 50k and 100k tokens of context …",
    "feed": {"preset": "feed-1x1", "x": [10000], "panels": [0],
             "subtitle": "prefill 13.8% slower with the flag (5,739 → 4,946 tok/s)"}
  }]
}
```

A spec with `"stat": "aggregate_field"` and field `decode_tok_s_per_stream_p50` would compute 14.22 at 100k and fail
the `expect` 15.8, which is the trap documented in the S5.4 manifest.

## 5. The PNG / phone pipeline (G1)

### 5.1 Rasteriser comparison

| option | on this box | CSS `var()` and `prefers-color-scheme` | text metrics | exact size | adds | verdict |
|---|---|---|---|---|---|---|
| **Headless Google Chrome CLI** | yes: `google-chrome` 158.0.8127.36 (deb) | yes, tested: light by default, `preferredColorScheme=1` light, `=0` dark | same engine as the `text_w` calibration and as the browsers that show the SVGs | yes: `--window-size` × `--force-device-scale-factor`, tested 1080×1350 and 1080×1080; crops silently if the window is smaller than the SVG (tested) | nothing | **recommended** |
| Playwright (Python) | not installed; system Python is PEP 668 managed → a venv | yes | same (Chromium, or `channel="chrome"`) | yes, plus DOM measurement (text bounding boxes → overlap and overflow lint) | venv + `pip install playwright` (+ `playwright install chromium`, or reuse Chrome) | later, only if DOM-measured legibility linting is wanted (O7) |
| Playwright (Node) | Node 24.14 (nvm) and cached browsers in `~/.cache/ms-playwright`; no package | yes | same | same | a `package.json`, a second language in `bench/` | no |
| `rsvg-convert` (`librsvg2-bin`) | no | not relied on (not verified here); would need a step that inlines the variables | Pango metrics differ from the Chrome calibration → clipped labels likely | yes | apt package | no |
| `cairosvg` | no | no support for CSS custom properties as far as we know (not tested) → inlining step | differ | yes | venv + pip | no |
| Firefox headless | `/usr/bin/firefox` | yes | Gecko metrics differ from the calibration | no CLI scale factor (profile pref) | nothing | no |

### 5.2 Recommended invocation (inside `svg2png.py`)

```
google-chrome --headless=new --disable-gpu --hide-scrollbars --no-first-run --no-default-browser-check \
  --user-data-dir=<repo>/bench/core/tmp/chrome-profile-<pid> \
  --force-device-scale-factor=<scale> --window-size=<svg width>,<svg height> \
  --blink-settings=preferredColorScheme=1 \
  --screenshot=<out.png> file://<absolute svg path>
```

- A throwaway profile under the project's ignored `tmp/` (rule 19), so the owner's running Chrome and profile are
  never touched and parallel renders do not lock each other.
- Window size from the SVG's own `width`/`height`, so it never crops. The output is checked anyway.
- Chrome prints D-Bus noise on stderr. The wrapper keeps stderr and shows its tail only on a non-zero exit or a
  missing file.

### 5.3 Sizes, theme, presets

- **Post images:** 1080×1080 (`feed-1x1`, logical 540×540) or 1080×1350 (`feed-4x5`, logical 540×675), scale 2,
  opaque, light. The feed SVG carries no dark `@media` block, and Chrome is told light as well, so there are two
  guards. Dark PNGs are not produced (C13); `--theme dark` exists for a later decision.
- **Feed preset minimums** (logical px at scale 2 → physical): title 28 bold (56, ≤2 lines); subtitle 16 (32); axis
  ticks 16 (32); labels and printed values 17–18 (34–36); footer 15 (30); strokes 2 (4); dots r 6; bars ≥28 tall;
  safe margin 24 (48). This meets C12 (text ≥30, ticks ≥32, title ≥56, strokes ≥4). At most 3 series + grey (C9),
  ≤8 rows, ≤4 columns. Labels that do not fit fail the layout; the spec supplies `short_labels`.
- **Font:** feed CSS pins `font-family: "Noto Sans", sans-serif`. Here `fc-match system-ui` already resolves to Noto
  Sans, so the current calibration holds. `svg2png` refuses to run if `fc-match "Noto Sans"` returns another family,
  so a different box cannot silently change the metrics.
- **Long-form figures:** SVG, theme-aware, `article` preset. Width 640 and minimum text 14 are proposed (O8), because
  a 720 px chart in a ~360 px phone column halves 12 px text to 6 px. A raster of a long-form figure (for platforms
  that need PNG) is `--scale 2`.
- **Checks after rasterising** (K1): exact size; RGB, no alpha; ≤5 MB (the renders tested here were 15–217 KB); a 40 px edge
  band equal to the surface colour. Before rasterising (K2): no font below the preset minimum, and no label wider
  than its box. Then the manual phone check of plan §7 item 3 on two phones.

## 6. Prerequisites

### 6.1 What this box has (checked 2026-11-24)

| item | state | used by |
|---|---|---|
| Ubuntu 26.04.1 LTS, kernel 7.0.0-38 | present (CLAUDE.md says 24.04: stale) | — |
| Python 3.14.4, stdlib | present; PEP 668 externally managed (no system `pip install`) | all tools |
| `google-chrome` / `google-chrome-stable` 158.0.8127.36 (deb, `/usr/bin`) | present | K1 |
| `fontconfig` (`fc-match`, `fc-list`), `fonts-noto-core`, `fonts-dejavu-core` | present; `system-ui` → Noto Sans | K1, K2 |
| `python3-pil` 12.1.1 (apt) | present | K1 margin check, K1 tests |
| `optipng`, Node 24.14 (nvm), snap `chromium` 158, `firefox`, matplotlib 3.10.7, numpy 2.3.5, pytest 9.0.2 | present, **not used** (the house approach is stdlib SVG; tests use `unittest`) | — |
| `playwright`, `cairosvg`, `rsvg-convert`, `inkscape`, ImageMagick, `pngquant` | absent, **not needed** | — |

### 6.2 Install commands (as root; only for a box that lacks them — this one needs nothing)

```bash
apt-get update
apt-get install -y fontconfig fonts-noto-core python3-pil curl gnupg
install -d -m 0755 /etc/apt/keyrings
curl -fsSL https://dl.google.com/linux/linux_signing_key.pub | gpg --dearmor -o /etc/apt/keyrings/google-chrome.gpg
echo "deb [arch=amd64 signed-by=/etc/apt/keyrings/google-chrome.gpg] https://dl.google.com/linux/chrome/deb/ stable main" \
  > /etc/apt/sources.list.d/google-chrome.list
apt-get update
apt-get install -y google-chrome-stable
```

Verify as the normal user: `google-chrome --version; fc-match -f '%{family}\n' 'Noto Sans'; python3 -c 'import PIL;
print(PIL.__version__)'`, then `bench/core/svg2png.py --check-prereqs` once K1 exists. No pip, npm or
`playwright install` step is part of the recommended route. If the owner later picks Playwright (O7), it goes into a
venv under an ignored `var/` directory, not as root: `python3 -m venv bench/var/venvs/playwright &&
bench/var/venvs/playwright/bin/pip install playwright==<pinned version>`, and it drives the installed Chrome with
`channel="chrome"` (no browser download).

### 6.3 How each tool fails when a prerequisite is missing

One line on stderr naming the missing program or package and its install command, a non-zero exit, and no fallback
to another browser, font or rasteriser.

| tool | prerequisite | when checked | message (exit code) |
|---|---|---|---|
| `svg2png.py` | Chrome | before any work | `svg2png: google-chrome not found (looked for $CHROME, google-chrome-stable, google-chrome) — install as root: apt-get install google-chrome-stable (repo setup: docs/guides/figures.md#prerequisites)` (3). The snap `chromium` and `firefox` are never picked automatically; `CHROME=/path` is the only override |
| `svg2png.py` | `fc-match` / Noto Sans | before any work | `svg2png: fc-match not found — install as root: apt-get install fontconfig` (3) · `svg2png: font "Noto Sans" missing (fc-match gave "DejaVu Sans") — install as root: apt-get install fonts-noto-core` (3) |
| `svg2png.py` | PIL | before any work | `svg2png: Python package PIL not importable — install as root: apt-get install python3-pil` (3) |
| `svg2png.py` | a render that fails | after Chrome exits | `svg2png: chrome exited <rc> / wrote no file for <svg>: <last stderr line>` (4); size, alpha, 5 MB and margin failures name the check and both values (4) |
| `figures.py` | none for SVG (stdlib) | — | spec errors as in `kld_charts` (2); `expect` mismatch (5); with `--png`, the `svg2png` check runs **before** any file is written, with the same messages (3) |
| `report.py`, `make_charts*.py`, `kld_charts.py` | none (stdlib, unchanged) | — | — (if they ever get `--png`, they call `svg2png.check_prereqs()`) |
| browser tests (§7) | Chrome, font, PIL | at test start | fail with the same message; they skip only with `FIGURES_NO_BROWSER=1`, which prints `SKIPPED: browser tests disabled by FIGURES_NO_BROWSER=1` |

**Where it is documented** (each needs the owner's yes):
- A new `docs/guides/figures.md`: prerequisites with the commands above, the `figures.json` format, presets, checks and
  commands.
- A pointer from `docs/guides/GUIDE.md` §5 ("Visualize a run").
- Two rows in CLAUDE.md's Tools table (`figures.py`, `svg2png.py`).
- The `--help` epilog of each new tool, which repeats the prerequisite line and the guide path.
- `svg2png.py --check-prereqs`, which prints the versions found.

## 7. Tests

New tests put scratch files under the project's ignored `tmp/` (as `test_kld_charts.py` does), never `tempfile`'s
`/tmp`.

| test file | covers |
|---|---|
| **new** `bench/core/test_svg2png.py` | IHDR parse (size, colour type) on synthetic PNG bytes; size, alpha, 5 MB and margin checks on PIL-made files; prerequisite messages with `PATH`/`CHROME` emptied (the message names the program and the install command, exit 3); **end-to-end smoke:** a 540×675 light-only test SVG with a marker at the bottom edge renders to exactly 1080×1350 RGB, the corner pixel is the surface colour and the marker is present (no crop); a dark run gives the dark surface |
| **new** `bench/core/test_svgkit.py` | `text_w` calibration cases carried over from `make_charts`, wrap, preset minimums, feed CSS has no dark block, escaping, linear and log ticks, layout error on an oversized label |
| **new** `bench/core/test_figures.py` | synthetic campaign under `bench/core/tmp/unit-figures/`: spec errors (2); `tmp/`, symlink and escape refusal; untracked input refused without `--draft` (git-initialised scratch repo); a **mean-vs-p50 fixture** where `aggregate_field` fails `expect` (5) and `mean` passes; rep dot count = request rows; every printed value appears as SVG text and in `values.md` with source, labels and provenance; derived series tagged `INFERRED` and dashed; feed SVG fonts ≥ preset and all text inside the margin; `sources.json` sha256; every mark has a `<title>`; XML parses |
| extend `bench/core/test_report.py` | **golden test:** the SVGs of a fixed synthetic throughput and sweep run are byte-identical before and after any K9 change, except for the charts that change on purpose; K9 items 1–5 (heatmap `sub=`, label contrast, no truncation, zero-based TTFT axes, alt lines) |
| extend `bench/quality/test_aggregate.py` | heatmap legend parameter and label contrast in `make_charts`; `make_charts_detailed` refuses an unknown campaign |
| `bench/perf/test_kld_charts.py` | unchanged (tool unchanged); one test if alt lines are added |
| `docs/test_articles.py` | its author extends it if `articles.py` reads `figures.json` or imports the row engine |

**Real-data smoke** (manual and per release, not a `bench/` unit test, because `bench/` must not point at
`campaigns/` or `docs/`): `bench/core/figures.py check --spec docs/articles/s5-4-one-vllm-flag-moe-decode-gap/figures.json`
must pass on the committed arm files (16.6 / 15.4 / 15.8 and 110.2 / 92.9 / 67.3), followed by
`render --png --only F1` and a look at `img/F1-feed-1080x1080.png`. This is the stress test iron rule 11 asks for:
real rows, the real trap, PNG out.

## 8. Open decisions for the owner

| # | decision | recommendation |
|---|---|---|
| O1 | A new `bench/core/figures.py` (generalised `kld_charts` pattern, §4.1) vs a `--figures` mode inside `report.py` | new module |
| O2 | Where rendered figures live: the article folder's `img/` (SVG, feed SVG, PNG, `values.md`, `sources.json`) vs the campaign `results/charts/` | article `img/`; campaigns stay untouched |
| O3 | The writer emits `figures.json`; the orchestrator runs `figures.py check`/`render` in skill step 4 without a separate approval per run, because it writes only the article's `img/` (tool *changes* still need approval) | yes to both |
| O4 | G10: decision tables as an SVG `table` form (K8) vs a document page (PDF carousel) vs no post image | K8, so one pipeline and one set of legibility checks |
| O5 | Inputs must be git-tracked to render; `--draft` allows untracked inputs with a warning | yes; `articles.py check --publish` should require a non-draft render |
| O6 | Pin Noto Sans for feed PNGs (present) vs another face | Noto Sans |
| O7 | Playwright later for DOM-measured legibility lint (text overlap, overflow) | not now; revisit after the first phone check |
| O8 | Long-form preset: 640 px wide, text ≥14 (smaller in a phone column than today's 720/12, but legible zoomed) | yes; check on the first rendered article |
| O9 | Port the campaign tools onto `svgkit` beyond K9 items 1–2 | no (§4.3) |
| O10 | G3/G4 inside `report.py` for campaign appendices | G3 later via the shared `dumbbell_pair` (cold/warm is a recurring campaign shape); G4 not in `report.py` |
| O11 | Chrome auto-updates change rendering | accept; record the version in `sources.json` per PNG |
| O12 | The stale Ubuntu fixpoint in CLAUDE.md (24.04 → 26.04.1) and the `/tmp` scratch in two existing tests | owner to fix or schedule; not part of this plan |

### Changes to the 0340 plan implied here (for whoever updates it)

- G12 is "build a correction chart", not "fix d9 in `make_charts_detailed.py`": the generator is gone (§2.2 item 1).
  It moves to K4 `dumbbell_pair`.
- G1a ("`--feed` in all three chart tools") becomes presets in `svgkit` used by `figures.py`. The campaign tools need
  no feed mode, because post images come from article specs.
- G1b's output path `results/charts/png/` becomes the article folder's `img/`.
- G4, G5, G6, G8, G9 and G11 move from three campaign tools into one article tool. G11 is met by construction
  (committed inputs, `expect`), so the campaign-side value check can wait.
- New gaps G14–G17 (§4.2). The heatmap legend and contrast defects belong with G7.
- S2.1 carries the same mean-vs-p50 trap as S5.4 (§2.2 item 5); its hero spec must say "mean of request rows".
