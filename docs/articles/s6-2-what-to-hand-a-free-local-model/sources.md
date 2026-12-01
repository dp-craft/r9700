# Number ledger — s6-2 "What to hand a free local 35B-A3B worker" (draft 2026-12-01, revised 2026-12-01)

**Abbreviations.**
`2207` = `docs/findings/workers/2026-11-04-2207-sly-radiance-ornith-vs-haiku-high-effort.md` ·
`0814` = `docs/findings/workers/2026-11-05-0814-ornith-use-cases.md` ·
`OMAN` = `docs/findings/workers/2026-11-06-0930-ornith-manual.md` ·
`HMAN` = `docs/findings/workers/2026-11-06-0930-haiku-manual.md` ·
`1746` = `docs/findings/radiance/2026-11-04-1746-ornith15-radiance-vs-sly-35b-27b.md` ·
`SUM` = `campaigns/workers/2026-11-05-0320-ornith-usecases/results/2026-11-05-0320-ornith-usecases/summary.jsonl` ·
`SUMMD` = `campaigns/workers/2026-11-05-0320-ornith-usecases/results/2026-11-05-0320-ornith-usecases/summary.md` ·
`PROMPTS` = `campaigns/workers/2026-11-05-0320-ornith-usecases/inputs/2026-11-05-0320-ornith-usecases/prompts.md` ·
`HAIKU` = `campaigns/workers/2026-11-05-0320-ornith-usecases/results/2026-11-05-0320-ornith-usecases/arms-haiku/ledger.jsonl` ·
`INC` = `campaigns/workers/2026-11-05-0320-ornith-usecases/results/2026-11-05-0320-ornith-usecases/review-incident-recall/README.md` ·
`RR3` = `campaigns/workers/2026-11-05-0320-ornith-usecases/inputs/2026-11-05-0320-ornith-usecases/review-incident-recall/briefs/sysprompt-rr3-operator.txt` ·
`VER1` = `campaigns/workers/2026-11-04-2207-docanalysis-ornith-vs-haiku/results/judge/verdicts.json` ·
`VER2` = `campaigns/workers/2026-11-04-2207-docanalysis-ornith-vs-haiku/results/judge/pass2/verdicts.json` ·
`OPUS` = `campaigns/workers/2026-11-05-0320-ornith-usecases/results/2026-11-05-0320-ornith-usecases/grader-check/opus-verdicts.json` ·
`TV` = `campaigns/workers/2026-11-04-2207-docanalysis-ornith-vs-haiku/results/thinking-verify.txt` ·
`CLEAN` = `campaigns/workers/2026-11-04-2207-docanalysis-ornith-vs-haiku/results/capture/clean-raw.json` ·
`DEPL` = `campaigns/workers/2026-11-04-2207-docanalysis-ornith-vs-haiku/results/capture/deployed-raw.json` ·
`GPU2207` = `campaigns/workers/2026-11-04-2207-docanalysis-ornith-vs-haiku/results/gpu_peaks.json` ·
`SCL` = `campaigns/workers/2026-11-04-2207-docanalysis-ornith-vs-haiku/results/X/score-local.json` ·
`RAD` = `campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/results/2026-11-04-1730-ornith15-w4a8-radiance/ornith15-w4a8/results.jsonl` ·
`IMG` = `stack/serve/images.conf` ·
`VER` = `docs/guides/vllm/versions.md` ·
`KI` = `docs/guides/vllm/known-issues.md` ·
`ORN_GIT` = `git show 5abbadd:stack/serve/radiance/ornith_rad_mtp.sh` (renamed to `stack/serve/radiance/start_ornith_35b_vllm_rad.sh` on 2026-11-08).

Skeleton status = `docs/analysis/series-s6-local-in-practice.md` §S6.2 Key numbers ("—" = not in Key-numbers table; read from cited source section or committed row). Dates, version identifiers inside triple-dotted versions (`1.16.0`, `2.3.0`, `2.1.312`), and single digits outside pairs are handled consistently with `docs/articles.py`.

## Stack, dates, headline, and summary

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| 1 | 1.5 | Ornith 1.5 checkpoint version | CLAIMED (model ID) | `2207` header; `OMAN` header (`keptn/ornith-1.5-35b-a3b-w4a8`) | quotable (identity) | read |
| 2 | 67 | finished Ornith use-case arms | MEASURED | `0814` §Summary ("67 finished arms"); `SUM` line count | — | counted 67 lines in `SUM` |
| 3 | 32 | card memory class (GB) and exact-line facts in Ornith X | CLAIMED (spec) / MEASURED (facts) | `CLAUDE.md` fixpoints; `2207` §Summary & §Results; `SCL` `exact: 32` | quotable | read `SCL` |
| 4 | 35 | total fact slots in Ornith X | MEASURED | `2207` §Summary & §Results; `SCL` `fact: 35` | quotable | read `SCL` |
| 5 | 32,624 | reported GPU VRAM capacity (MiB) | MEASURED | `2207` header; `GPU2207` `vram_total_mib: 32624` | — | read `GPU2207` |
| 6 | 210 | board power cap (W) | MEASURED (hwmon `power1_cap`) | `2207` header; `1746` header | — | read |
| 7 | 8 / 16 | PCIe link speed (8 GT/s x16) | MEASURED (Radiance boot log) | `1746` header | — | read |
| 8 | 31 / 4.7 | host RAM (31 GB) and swap (4.7 GiB) | MEASURED | `CLAUDE.md` fixpoints; `1746` header | — | read |
| 9 | 24.04 | Ubuntu OS release | MEASURED / repo fixpoint | `CLAUDE.md` fixpoints (via `s5-4` precedent) | — | read |
| 10 | 2026-11-04 / 2026-11-05 / 2026-11-06 / 2026-12-01 / 2026-11-27 / 2026-11-23 / 2026-11-08 | measurement, draft, upgrade, errata, and rename dates | MEASURED / repo history | `2207`, `0814`, `OMAN`, `HMAN`, `IMG`, `CANDIDATES.md`, `git log` | — | read headers and git log |
| 11 | 50.0% | Ornith MTP K=3 draft acceptance | MEASURED (server counters) | `1746` §Legend & §Consequences 3 (`1522/3042`); `OMAN` §Speed and capacity | — | recomputed `1522/3042 = 50.03%` |
| 12 | 262144 / 262,144 | `--max-model-len` window tokens | MEASURED (config) | `2207` header; `0814` header; `1746` §Results; `ORN_GIT` | — | read |
| 13 | 2048 | `--max-num-batched-tokens` / recommended headroom MiB | MEASURED (config) / CLAIMED (`KI` rec) | `0814` header; `1746` §Recommended config; `KI` | — | read |
| 14 | 1.0 | P0 temperature and perfect task score | MEASURED | `2207` header; `0814` header & §Summary; `SUM` | quotable | read `SUM` |
| 15 | 0.95 / 20 / 1.5 / 0.00 | P0 sampler (`top_p`, `top_k`, `presence_penalty`, `min_p`) | MEASURED | `0814` header; `1746` §Recommended config; `ORN_GIT` | — | read |
| 16 | 96 | default `--gpu-headroom-mib` | MEASURED (flag default) | `1746` §Legend & §Consequences 6 | — | read |
| 17 | 180,000 / 220,000 / 80 | Claude Code auto-compact windows (`L` vs `X`) and `MAX_TURNS` | MEASURED (env/script) | `2207` §Results footnote & §Consequences 2; `campaigns/workers/2026-11-04-2207-docanalysis-ornith-vs-haiku/harness/run_local.sh` & `run_local220.sh` | — | read scripts |
| 18 | 5.5 | `claude-haiku-5-5` identifier | CLAIMED (model ID) | `2207` header; `0814` header; `HMAN` header | — | read |
| 19 | 117.3k / 185.3k | Ornith X content tokens and peak context | MEASURED | `2207` §Arm table & §Results table | quotable (117k) | read `2207` |
| 20 | 130,524 / 87,534 / 54,529 | exact `src_tokens` of `json.L.V3.P0`, `codeinv.L.V0.P0`, `docsplit.L.V3.P0` | MEASURED | `SUM` (`json.L`, `codeinv.L`, `docsplit.L`) | quotable (rounded) | read `SUM` |
| 21 | 16 (mutants) | mutants killed by `testgen` | MEASURED | `0814` §Summary table; `OMAN` §Strengths | — | read |
| 22 | 15 (paired tasks) | matched Ornith vs Haiku `max` task pairs | MEASURED | `0814` §Ornith vs Haiku; `HAIKU` minus 2 quarantined arms | — | counted 15 pairs in `SUM` + `HAIKU` |
| 23 | 1.1× to 12.7× | Haiku `max` / Ornith wall-time ratio range across 15 pairs | INFERRED from MEASURED times | `0814` §Ornith vs Haiku (`1.1× to 12.7×`); `HAIKU` vs `SUM` (`1.06×` `classify.S.V2` to `12.72×` `testgen.-.V0`) | — | recomputed min `188.353/178.3 = 1.056`, max `515.177/40.5 = 12.720` |
| 24 | 3.9× / 3.66× / 3.89× / 3.92× | median and neighbouring Haiku `max` / Ornith wall-time ratios (`P0`) | INFERRED from MEASURED times | `3.9×` reported in `0814` §Ornith vs Haiku; recomputed over 15 `P0` pairs (`docsplit.S.V3` 8th = `141.535/38.7 = 3.657`, `edit` 9th = `174.430/44.8 = 3.894`, `json.S.V3` 10th = `67.778/17.3 = 3.918`) | — | recomputed all 15 `P0` ratios; noted discrepancy in `notes.md` |
| 25 | 8/12, 9/12 vs 12/12, 11/12 | blind Opus verdicts on same 4 deep reports (pass 1, pass 2) | MEASURED (blind Opus passes) | `2207` §Blind quality grading table | quotable beside row #26 | read `2207` & `VER1`/`VER2` |
| 26 | 13 → 14 vs 16 → 14 of 18 | blind Opus verdicts across all 6 deep reports (pass 1 → pass 2) | MEASURED (blind Opus passes) | `2207` §Blind quality grading table & §Summary | quotable | read `2207` & `VER1`/`VER2` |
| 27 | 19 / 8–9 / 32 / 33 | missed incidents and total incidents across 6 deep notes (Ornith vs Haiku `high`) | MEASURED (`19`, `8–9`); INFERRED sum (`32`, `33`) | `2207` §Blind quality grading table (`13+19=32` Ornith, `24+8=32` and `24+9=33` Haiku `high`); confirmed in `VER1`/`VER2` | — | summed `incidents_total + incidents_missed` |
| 28 | 0.05 / 4 of 18 / 0–3 / 0–2 / 0–5 / 7 of 30 / 12–14 of 40 / 3-point | tie thresholds, blind rubric scales, and grader variance counts | MEASURED / INFERRED rule | `0814` §Provenance (`0.05`); `HMAN` §As a grader (`4 of 18`, `26/40`, `28/40` exact / `38` within 1 — `0814:191` & `HMAN:73` printed `28 of 38` by typo, confirmed `28/40` in `grader-check/haiku-max/*.json` → `12–14 of 40` disagreements); `2207` §Blind grading (`0–3`, `0–2`, `0–5`; `23/30` identical → `7/30` shifted; `16→14` + `13→14` = `3`-pt swing) | — | read & verified arithmetic |

## Key table & Results

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| 29 | 8.1k / 40.5k / 130.5k | rounded JSON source tokens (`8,120`, `40,479`, `130,524`) | MEASURED | `SUM` (`json.S/M/L.V3.P0` `src_tokens`) | quotable (`131k`) | read `SUM` |
| 30 | 17.3 s / 67.8 s / 14.1 s / 18.9 s | JSON V3 wall times (Ornith S, Haiku S, Ornith M, Ornith L) | MEASURED | `SUM` (`17.3`, `14.1`, `18.9`); `HAIKU` (`json.S.V3.haiku` `67,778 ms`) | quotable (`17 s vs 68 s`) | read `SUM` & `HAIKU` |
| 31 | 48.0–88.6 s | JSON S wall time without tool offload (`V0–V2`) | MEASURED | `SUM` (`json.S.V0` `64.9`, `V1` `48.0`, `V2` `88.6`); `0814` L46 (`48–89 s`) | quotable | read `SUM` |
| 32 | 7.6k / 35.8k / 87.5k / .995 | code inventory tokens (`7,585`, `35,839`, `87,534`) and L score | MEASURED | `SUM` (`codeinv.{S,M,L}.V0.P0`) | — | read `SUM` |
| 33 | 10.0 s / 65.7 s / 49.1 s / 76.0 s | code inventory wall times (Ornith S, Haiku S, Ornith M, Ornith L) | MEASURED | `SUM`; `HAIKU` (`codeinv.S.V0.haiku` `65,691 ms`) | — | read `SUM` & `HAIKU` |
| 34 | 38.7 s / 141.5 s / 51.1–76.0 s | `docsplit V3` wall times (Ornith S, Haiku S, Ornith L 3 reps) | MEASURED | `SUM` (`docsplit.S.V3.P0` `38.7`, `L.V3` `51.1/54.2/76.0`); `HAIKU` (`141,535 ms`) | — | read `SUM` & `HAIKU` |
| 35 | 18/18 / 20/20 / 17, 19, 21 of 22 / 25.5k / 8.5k / 15.1k | `docreorg V3` placement counts and source tokens | MEASURED | `0814` §Summary table; `SUM` (`docreorg` `sections_right`/`sections`, `src_tokens` `8,540`, `15,092`, `25,514`) | — | read `SUM` & `0814` |
| 36 | 40.5 s / 515.2 s / 44.8 s / 174.4 s / 14.3 s / 109.9 s | `testgen`, `edit`, `bugfix` wall times (Ornith vs Haiku `max`) | MEASURED | `SUM`; `HAIKU` (`515,177`, `174,430`, `109,866 ms`) | — | read `SUM` & `HAIKU` |
| 37 | 0.0 / 41 | failed `testgen dp` score and unverified tests shipped | MEASURED | `0814` §System prompt repeats (`testgen V0` table & footnote) | — | read `0814` |
| 38 | 20/20 / 30/30 / 27.0k / 109.1k | `2207` S and L content tokens and exact facts (`n=1`) | MEASURED | `2207` §Arm table & §Results table | — | read `2207` |
| 39 | 10/12 / 7/12 / 4/8 / 6/8 → 5/8 / 8/8 / 12 | single-doc vs multi-doc notes, config completeness (`0814` & `2207` 4 shared reports), 12 deep notes score | MEASURED | `0814` §4, §Blind grading (`4/8`, `8/8`, `10/12`, `7/12`); `2207` §Blind quality grading (`6/8→5/8` Ornith vs `8/8` Haiku `high`/`medium`); `HMAN` §Strengths | — | read |
| 40 | 34/34 / 26/34 / 29/34 / .824 | `impl` hidden tests passed (35→34 denominator corrected) and `dp3` score | MEASURED | `0814` §Summary & §System prompt repeats (`.824`); `OMAN` §Weaknesses (`34, 26, 29 of 34`); `PROMPTS` L85 | — | read |
| 41 | .705 / .579 / .795 / .723 / .718 / .664 / .756 / .569 / .969 / .941 | `bugs.V1` overall scores, kind accuracy, path recall (Ornith vs Haiku `max`) | MEASURED | `0814` §Summary & §Ornith vs Haiku; `HMAN` §Strengths & §Weaknesses | — | read |
| 42 | 16, 16, and 21 of 21 / 21/21 / 340k | `log.L.V2` (`339,533` tok) error-class list counts | MEASURED | `0814` §System prompt repeats (`16, 16, 21`); `HMAN` §Strengths (`CORRECTED 2026-11-23`) | quotable | read `HMAN` & `0814` |
| 43 | 0/3 / 0/1 / 1/3 / 6/6 / 4–6/6 / 2/3 / 12 | footnoted/hedged incidents (`buildcmp` cold-start exclusion & variants; first 6 at `n=1`, later `V2/V5/V6` at `n=3`) | MEASURED | `OMAN` §Weaknesses; `HMAN` §Strengths; `INC` §Short answer & variant table (`L24` gate fix in `INC` L18–19); `RR3` | — | read `INC` & `RR3` |
| 44 | 1/1 / 4/4 / 1/3 / 2–3 of 3 | synthesis conflicts valid (`S`, `L`), recommendation score, summary conclusions | MEASURED | `2207` §Blind quality grading table (`Ornith S/X` `0` listed, `0` valid, missed `1` at S / `6` at X); `0814` §Summary & §Blind grading | — | read |
| 45 | 6,029 / 480.5 s / 69,235 / 600–720 s / 840 s / 242.4 s | `docsplit` retyping wall time, generated tokens, quarantined cuts (`docsplit` 600–720 s, `classify` 840 s), Haiku `max` time | MEASURED | `SUM` (`docsplit.S.V0.P0`); `0814` §Summary table & §Limits; `HAIKU` (`docsplit.S.V1.haiku` `242,381 ms`) | quotable | read `SUM` & `HAIKU` |
| 46 | 78.5 min / 4,711,322 ms / 2.09M / 2,090,972 / 17 / 66.4 min / 3,983,004 ms / 1,719,784 / 1.72M / 31.5 min / 1,887.8 s / 10.0–61.1 s / 124.5–228.7 s / 759.2 s / 95.1–277.7 s | Haiku `max` 17-arm totals vs 15-pair matched subset totals (`HAIKU` vs `SUM` `P0`) and Ornith matched vs unpaired duration ranges | MEASURED (individual rows, 17-arm totals); INFERRED (15-pair sums) | `0814` §Ornith vs Haiku; `HAIKU` 17-arm sum (`4,711,322 ms = 78.52 min`, `2,090,972` tok); 15 matched pairs (`3,983,004 ms = 66.38 min`, `1,719,784` tok vs `SUM` `1,887.8 s = 31.46 min`: `10.0–61.1 s`, `124.5–228.7 s`, `759.2 s`); unpaired M/L Ornith ranges (`18.9`, `76.0`, `51.1–76.0`, `95.1–277.7 s`) | — | recomputed exact sums from `HAIKU` & `SUM` |
| 47 | 19.74 GiB | Ornith 1.5 `.rad` checkpoint file size | MEASURED (file/log) | `VER` row "radiance (native `.rad`), Ornith 1.5" | — | read `VER` |
| 48 | 694 / 33,154 / 3,026 / 48 / 25 / 20.8k / 8.7k / 2.5k | `2207` brief tokens, wire capture (`deployed` vs `clean`), tool/CLAUDE.md breakdown | MEASURED | `2207` §Consequences 1 & §Methodology; `DEPL` (`4482 + 28672 = 33154`); `CLEAN` (`3026`) | — | checked `DEPL` & `CLEAN` |
| 49 | 147,591 / 147.6k / 147.8k | Ornith `L` compaction trigger and peak context (mistaken `180k` window) | MEASURED | `2207` §Results & §Consequences 2 | — | read |
| 50 | 10,158 / 49,326–49,328 / 97,949–97,952 / 256 | `1746` real prompt tokens at 10k/50k/100k and generated tokens | MEASURED | `RAD` `prompt_tokens` & `gen_tokens`; `1746` §Methodology | — | read `RAD` |
| 51 | .235 | repeat score spread of one brief | MEASURED | `0814` §Does the system prompt matter? L70 | — | read |
| 52 | 7/15 / 15/15 / 20/45 / 44/51 / 39/45 / 43/45 / 27/45 | `2207` exact path recall across arms (`S` & `L`/`X`) | MEASURED | `2207` §Results table; `SCL` (`44/51`) | — | read `2207` & `SCL` |
| 53 | 125 / 143 / 137.8 / 186.6 / 51.1–76.0 / 8.5k / 15.1k | `docreorg`, `log.L`, `docsplit.L` times/sizes in Results prose | MEASURED | `SUM` (`docreorg.S.V3` `124.5`, `M` `15,092`, `S` `8,540`, `log.L` `137.8`, `docsplit.L` `51.1–76.0`); `HAIKU` (`143.3`, `186.6`) | — | read `SUM` & `HAIKU` |
| 54 | 8.7k / 32.8k / 228.7 / 759.2 / 386.6 / 949.9 | `bugs.V1` token sizes and wall times (Ornith vs Haiku `max`) | MEASURED | `SUM` (`8,653`, `32,824`, `228.7`, `759.2`); `HAIKU` (`386.6`, `949.9`) | — | read `SUM` & `HAIKU` |
| 55 | 219.8 / 205.0 / 174.5 tok/s | Ornith `1.5` decode at `10k / 50k / 100k`, mean of 3 (client clock) | INFERRED from MEASURED `RAD` rows | `1746` §Results; `OMAN` §Speed and capacity; recomputed `(256−1)/(total_s−ttft_s)` on `RAD` (`219.76`, `204.96`, `174.54`) | quotable (3 depths, no exponent) | recomputed from `RAD` |
| 56 | 13,059 / 8,029 / 5,301 tok/s | Ornith `1.5` cold prefill at `10k / 50k / 100k`, mean of 3 (client clock) | INFERRED from MEASURED `RAD` rows | `1746` §Results; `OMAN` §Speed and capacity; recomputed `prompt_tokens/ttft_s` on `RAD` (`13059.4`, `8029.3`, `5300.7`) | — | recomputed from `RAD` |
| 57 | 0.78 / 6.15 / 18.48 s / 1.94 / 7.39 / 19.95 s | `1746` TTFT and total time at `10k / 50k / 100k`, mean of 3 | MEASURED | `1746` §Results; `RAD` means (`0.778`, `6.145`, `18.479`; `1.940`, `7.390`, `19.949`) | — | recomputed from `RAD` |
| 58 | 219.9 / 205.4 / 175.2 tok/s | Radiance server-side `decode_tok_s` means stored in `RAD` | MEASURED | `RAD` `decode_tok_s` means (`219.93`, `205.40`, `175.17`) | — | recomputed from `RAD` |
| 59 | 89.0–240.8 / 254 / 174 / 1.46× / 85 / 100 / 7.5k–172.7k | agent gen rate range; 3-session parallel vs serial decode and peak context range | MEASURED (`89.0–240.8`, `254`, `174`, `7.5k–172.7k`); INFERRED (`1.46×`, `85`, `~100`) | `SUM` (`rate` min `89.0`, max `240.8`); `0814` §System prompt repeats (`254`, `174`, `1.46×`, loose `~100`); `254/174=1.460`, `254/3=84.7`; `PROMPTS` (`peak` `7,542–172,662`) | quotable | read `SUM` & `PROMPTS`; recomputed `254/3` & `254/174` |
| 60 | 11/12 → 10/12 / 12/12 → 12/12 / 13 | shallow 4-report verdicts; Haiku `medium` missed incidents (`13`) | MEASURED | `2207` §Blind quality grading tables | — | read `2207` |
| 61 | 16, 16, 21 / 21, 16, 0 / 10/12 | `log.L.V2` repeats (`P0` and `dp`); `0/3` vs `2/3` (`rr3`+`V6`) | MEASURED | `0814` §System prompt repeats; `INC` variant table | — | read |
| 62 | 71 / 591 / 405 / 26 / 73 | `thinking-verify.txt` token counts (effort probe and `enable_thinking=false`) | MEASURED | `TV` lines 1–6; `OMAN` §Thinking, effort and sampler | quotable | read `TV` |
| 63 | 0.6 / .653 / .706 / .938 / .897 / 7 | `P2` preset comparisons (`temp 0.6`) | MEASURED | `0814` §Presets; `OMAN` §Thinking, effort and sampler; `SUM` | — | read `SUM` |
| 64 | 285 / 0.83× / 29 / 34 / 33% / +.02 / 15% / .735 / .824 / .382 / .941 / +36% / +20% / −.05 / 6–7 / 8–9 / 2,870 / 3,062 / 60–111 / 13 of 16 / .925 / .931 | `dp` system prompt size, mixed ratio, per-profile changes (`data` 9, `code` 4, `read` 12), `sa`/`dps` sizes and `classify.M` scores | MEASURED | `0814` §System prompt repeats (L74–75, L82, L138–145); `OMAN` §System prompt | quotable (`dp` rule) | read `OMAN` & `0814` |
| 65 | 7–15 / 12.0 / 7, 11, 13 / 3–8 | `code` allow-list permission denials (`impl` & `testgen`) | MEASURED | `0814` §System prompt repeats (`code` profile permissions table) | — | read `0814` |
| 66 | 82–88% / 88.4% / 82.1% / 83.3% / 28,919 / 32,712 / 51,858 / 63,130 / 73,768 / 88,521 | Ornith reasoning % on multi-doc extraction (`2207`) | INFERRED from MEASURED counts | `2207` §Results & §Consequences 4 (`28919/32712=88.42%`, `51858/63130=82.14%`, `73768/88521=83.33%`) | — | recomputed |
| 67 | 28.5% / 30.6% / 35.7% / 64.0–79.2% / 62.2–67.9% / 66.7% / 81.4% / 97.5% / 41–97% / 898 / 3,150 / 13,358 / 8,547 / 1,214 / 56,331 / 4,243 / 37,981 / 38,961 | Ornith reasoning % and token counts across `json`, `docsplit`, and `classify` arms (`SUM` vs `OMAN`) | MEASURED (counts); INFERRED (shares) | `SUM` (`json.L.V3` `898/3150=28.51%`, `json.M.V3` `674/2200=30.64%`, `json.S.V3` `1214/3403=35.67%`, `json.S.V0–V2` `64.0–79.2%`, `docsplit.M.V3` `3631/5837=62.21%`, `docsplit.L.V3.r3` `7800/11495=67.86%`, `docsplit.S.V3` `4243/6358=66.73%`, `docsplit.S.V0` `56331/69235=81.36%`, `classify.S.V1` `37981/38961=97.48%`); `OMAN` §Speed (`41–97%`) | — | recomputed every share from `SUM` |
| 68 | 7.4–9.2k / 56k / 23 / 45 / 187–196k | per-doc reasoning replay, `X` reasoning share, historical compactions | MEASURED | `2207` §Maximum size, §Consequences 2 & 4 | — | read `2207` |
| 69 | ~187k / 9.2k / 3.8k / ~8k / ~166k / ~111k / ~100k | session capacity budget and max-content plan | INFERRED (`2207` §Max size) | `2207` §Maximum size formula & table; `OMAN` §Speed and capacity | Do-not-claim honoured (`INFERRED`) | read `2207` & `OMAN` |
| 70 | 992,288 / 3.8 / 45 s / 11.37 / 9.5 / 3.1 | Radiance boot KV pool, 262k window multiple, boot time, and `2048 MiB` headroom KV estimate | MEASURED (`992,288`, `3.8`, `45 s`); INFERRED (`11.37 GiB → ~9.5 GiB`, `~3.1` sessions) | `1746` "Tokens per step" table & §Recommended config; `OMAN` §Speed and capacity | — | read `1746` |
| 71 | 29,239–29,914 / 43–91 / 79 / 32,059–32,531 / 127–300 / 32,396–32,539 / 87–154 / 87–300 / 23 / 32,511 / 113 / 339 / 232.52 / 596 / 7 min | VRAM & GTT peaks (`0814` parallel `79`, base `67`, `sysprompt` `23`, combined `87–300`, `1746` probe, desktop crash) | MEASURED (VRAM/GTT); INFERRED (crash cause) | `0814` §Summary & §System prompt repeats (L42, L106, L183); `SUM` (`32,059–32,531`, `127–300`); `1746` §Results & §Consequences 6; `ORN_GIT` | — | checked `SUM` & `0814` |
| 72 | 26 of 40 / 38 / 0.30 / 11 / 14 / 28 of 38 / 28 of 40 / 21 of 40 / 23 of 30 / 30 / 6 / 5 / 2 | blind grader agreement (Haiku `high`/`max` vs Opus pass 2; Opus self-consistency; Haiku critical flags) | MEASURED | `2207` §Blind quality grading & §Haiku as a third grader; `HMAN` §As a grader | — | read `2207`, `HMAN`, `OPUS` |
| 73 | 42% / 13,660 / 23,484 / 16–25% / 17.7k / 31.0k / 23.5k / 36.7k / 30 of 30 / 844 / 128,000 | Haiku effort traps (`low`, `medium`, `max`) and token changes | MEASURED / INFERRED (`42%`, `16–25%`) | `2207` §Summary, §Results, §Consequences 8 & 10; `HMAN` §Effort levels & §Risks | — | recomputed `(13660-23484)/23484=-41.8%`; `(17661-23484)/23484=-24.8%`; `(30990-36738)/36738=-15.6%` |
| 74 | 64.9 / 3.8× / 12.4× / 43.7k / 3.0–3.8k / 6.6k / 6,618 / 15 / 25 / 40–160 / 151k | `json.S.V0` baseline (`64.9 s`), `V3` speedups (`3.8×`, `12.4×`), Haiku vs Ornith start tokens, `0814` size bounds (`M 15–151k`, `L 25–340k`, `HU 6.6k`, `classify` `40–160` items) | MEASURED / INFERRED (`64.9/17.3=3.75×`, `480.5/38.7=12.42×`) | `SUM`; `0814` L19, L82 (`40`, `160`); `2207` §Consequences 11 & `X/meta/local-transcript-usage.json` (`3819`) | — | recomputed `64.9/17.3=3.75×`, `480.5/38.7=12.42×` |
| 75 | 24 / 85 / −4.3 / 16 tok/s / 18 | Haiku `high` incidents listed (`24`), total `FACT` lines across S/L/X (`20+30+35=85`), reversed 35B budget delta (`−4.3`), Qwen `EMULATION` rate (`~16 tok/s`) conflated onto Ornith, hidden malformed `FACT` lines (`15+3=18` of `30`) | MEASURED | `2207` §Blind quality grading, §Critical errors (`24`, `−4.3`, `16`), & §Methodology (`15+3=18`); `SCL` (`20+30+35=85`) | — | recomputed `20+30+35=85`, `15+3=18`; read `2207` |

## Appendix A bulk tables & Appendix B/C

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| A1 | Table A1 (`67` rows, all cells) | all 67 finished Ornith use-case arms | MEASURED | `SUM` (`summary.jsonl`) and `SUMMD` (`summary.md`), copied verbatim | — | matched line-by-line against `SUMMD` |
| A2 | Table A2 (`17` rows, all cells) | all 17 Haiku `max` remote baseline arms | MEASURED | `HAIKU` (`arms-haiku/ledger.jsonl`), copied verbatim | — | read `HAIKU` |
| A3 | Table A3 (`9` rows, all cells) | all 9 `2207` multi-report extraction arms | MEASURED | `2207` §Results table, copied verbatim | — | read `2207` & `GPU2207` & `SCL` |
| A4 | Table A4 (`9` rows, all cells) | all 9 `1746` Radiance `1.16.0` `kind=request` rows (`prompt_tokens`, `ttft_s`, `total_s` MEASURED; rates INFERRED client clock) | MEASURED (times/tokens); INFERRED (client rates) | `RAD` (`ornith15-w4a8/results.jsonl`), labels `ornith15-w4a8-{10000,50000,100000}` | — | recomputed all 9 rows from `RAD` |
