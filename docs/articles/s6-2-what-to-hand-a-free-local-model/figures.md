# Figures — s6-2 "What to hand a free local 35B-A3B worker" (draft 2026-12-01, revised 2026-12-01, condensed 2026-12-02)

Rules checked against plan §3 (C1–C20) and plan §4 (`### S6.2`). All paths checked with `ls` on 2026-12-01.

Neither worker campaign (`campaigns/workers/2026-11-04-2207-docanalysis-ornith-vs-haiku/`, `campaigns/workers/2026-11-05-0320-ornith-usecases/`) holds a `results.jsonl` or any committed SVG under `results/charts/` (plan §4 S6.2). Under plan §4 S6.2 (`Stays a table` / `Do not visualise`), everything in v1 stays a Markdown table: no `figures.json` is emitted because `bench/core/figures.py` lacks a table-to-SVG form (G10) and no chart should plot `n=1` worker arms as ranking bars, remote Haiku wall times as engine speed, three-depth speed (`10k/50k/100k`) as a curve (rule 16 requires ≥4 depths), or the `INFERRED` `~100k` capacity plan as measured.

---

## F1 — Hero: task-routing decision table (use / review / avoid)

- **Status:** `gap` — G10 (decision needed on how decision tables become a post image: a `table_svg` helper in `bench/core/figures.py` / `bench/core/svgkit.py` or multi-page PDF document export; rendered inline as a Markdown table in `article.md` under rule C17; `post.md` carries "no image until G10").
- **Used in:** `article.md` § "Key table: where a free local 35B-A3B worker is good enough, and where it is not" (preceded by the 4-line decoder legend); phone variant F1p for `post.md`.
- **Data source:**
  - `docs/findings/workers/2026-11-04-2207-sly-radiance-ornith-vs-haiku-high-effort.md` (§Summary, §Results, §Blind quality grading) and `campaigns/workers/2026-11-04-2207-docanalysis-ornith-vs-haiku/results/{S,L,X}/score-*.json`, `results/judge/{verdicts.json,pass2/verdicts.json}`;
  - `docs/findings/workers/2026-11-05-0814-ornith-use-cases.md` (§Summary, §System prompt repeats) and `campaigns/workers/2026-11-05-0320-ornith-usecases/results/2026-11-05-0320-ornith-usecases/{summary.jsonl,arms-haiku/ledger.jsonl,review-incident-recall/README.md}`;
  - `docs/findings/workers/2026-11-06-0930-ornith-manual.md` (§Strengths, §Weaknesses);
  - `docs/findings/workers/2026-11-06-0930-haiku-manual.md` (§Strengths, including `CORRECTED 2026-11-23` log score `16, 16 and 21 of 21`).
- **Form:** 4-column decision table (C19): `Job` | `Verdict` (colour + symbol + word: `✓ Use`, `⚠ Review` / `⚠ Draft only`, `✕ Avoid`) | `Evidence (with n)` | `Source`. Never colour-only verdicts (C10); `n` explicitly in every evidence cell (C19).
- **Takeaway title (C1):** `"Where a free local 35B-A3B is good enough as a worker, and where it is not (mostly n=1)"`.
- **Annotations:** `n` per cell (`n=1` vs `n=3` separated cleanly, including `n=1` on the first `6` incident-recall prompt variants and `n=3` on `V2`/`V5`/`V6` retests); both the 4-report verdict gap (`8/12, 9/12` vs `12/12, 11/12`) and the 6-report pass-2 tie (`13 → 14` vs `16 → 14` of `18`) displayed together so neither overstates the verdict result; explicit incident denominators (`19 missed of 32`).
- **Phone variant (F1p):** if rendered via G10, split at ≤8 rows per 4:5 page (`1080×1350` opaque light PNG via `bench/core/svg2png.py`, C12–C13): Page 1 = `✓ Use` rows (6 rows), Page 2 = `⚠ Review` and `✕ Avoid` rows (5 rows), footer pinning `Ornith 1.5 35B-A3B w4a8 · native Radiance 1.16.0 · AMD R9700 · mostly n=1`.
- **Alt text:** Two-part routing decision table for Ornith-1.5-35B-A3B on native Radiance 1.16.0 versus remote claude-haiku-5-5 on one AMD R9700 (mostly single runs, n=1): script-verified work such as JSON queries, code inventories, manifest file splits, unit tests, and line-cited fact pulls (32 of 35 exact at 117k tokens, zero fabricated) routes locally; exhaustive lists, footnoted caveats, prose retyping, and unreviewed verdicts stay on Haiku or human review.
- **Main misreading risks:** (1) green `✓ Use` rows read as a general model ranking over `n=1` cells (`n` stated in every row and in title); (2) 4-report verdict row read as "loses on all verdicts" (6-report pass-2 tie placed immediately beside it); (3) `Ornith 1.5` confused with `Ornith-1.0-35B` (full checkpoint and engine named in subtitle/footer).

---

## F2 — Optional: Ornith 1.5 vs Haiku max per-use-case comparison

- **Status:** `gap` — NEW: commit unified worker score + cost rows (`results.jsonl`) across `2026-11-04-2207` and `2026-11-05-0320` (replacing ad-hoc `summary.jsonl` + `arms-haiku/ledger.jsonl` + per-task folders that store Haiku scores only in report tables), and teach `bench/core/figures.py` / `bench/core/report.py` / `bench/quality/make_charts.py` to ingest worker task comparisons; not embedded in v1 (plan §4 S6.2: "Until then, no chart").
- **Used in:** optional future Results chart if multi-rep worker rows are collected and committed; omitted in v1 per plan §4 S6.2.
- **Data source:** `campaigns/workers/2026-11-05-0320-ornith-usecases/results/2026-11-05-0320-ornith-usecases/summary.jsonl` (`arm`, `task`, `size`, `brief`, `preset`, `score`, `wall_s`) and `campaigns/workers/2026-11-05-0320-ornith-usecases/results/2026-11-05-0320-ornith-usecases/arms-haiku/ledger.jsonl` (`arm`, `duration_ms`, `subagent_tokens`; note `ledger.jsonl` lacks Haiku scores today).
- **Form:** paired zero-based horizontal bars (`paired_bars`) on a shared `0–1.0` task-score axis (with per-rep dots where `n ≥ 3`, C5), never a wall-time comparison framed as engine speed.
- **Takeaway title (C1):** `"Script-verified worker tasks match Haiku at 1.0, while completeness and path tasks fall behind (Ornith 1.5 on Radiance 1.16.0 vs Haiku max)"`.
- **Annotations:** mark `n=1` vs `n=3` rows explicitly; annotate the `0.05` tie band.
- **Phone variant:** not planned (F1 remains the post hero).
- **Alt text:** Pending committed unified `results.jsonl` rows and multi-rep runs; not rendered in v1.
- **Main misreading risks:** `n=1` bars read as statistical ranking; remote Haiku API wall time read as inference speed.
