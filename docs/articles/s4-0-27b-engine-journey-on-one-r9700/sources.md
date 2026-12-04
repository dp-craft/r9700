# Number ledger: s4-0 "One AMD card, one 27B model" (version 3, rewrite 2026-12-03/04)

Written fresh for version 3. The request rows were recomputed with
`python3 docs/articles.py stat <file> --field <f> --where kind=request --group label` and a short `python3` pass over
the same rows for derived values; report locations were opened again on 2026-12-03 or 2026-12-04. The ledger of
version 2 is in git (`git show HEAD:docs/articles/s4-0-27b-engine-journey-on-one-r9700/sources.md`).

**Abbreviations.**
`JUL` = `docs/findings/llamacpp/2026-07-13-0733-27b-serving-substrate.md` ·
`JULR` = `campaigns/perf/2026-07-13-0733-27b-serving-substrate/results/results.jsonl` ·
`HARD` = `docs/findings/quality/2026-07-14-0000-hardest-tasks-27b-vs-35b.md` ·
`HARDP` = `campaigns/quality/2026-07-14-0000-hardest-tasks-27b-vs-35b/results/gpu_peaks.json` ·
`HIP` = `docs/findings/hipfire/2026-09-10-0100-hipfire-final-analysis.md` ·
`V29` = `docs/findings/vllm/2026-09-11-2047-vllm-qwen38-27b-int4.md` ·
`WIN` = `docs/findings/vllm/2026-09-12-1535-vllm-window-budgets-and-rocm-knobs.md` ·
`SEPL` = `campaigns/perf/2026-09-12-1844-vllm-window-budgets/results/2026-09-12-1943-vllm-bigwindow-depthcurve/llamacpp-200k/results.jsonl` ·
`SEPV` = `campaigns/perf/2026-09-12-1844-vllm-window-budgets/results/2026-09-12-1943-vllm-bigwindow-depthcurve/radiance-ctx114688-mtp3-kvauto/results.jsonl` ·
`SEPP` = `campaigns/perf/2026-09-12-1844-vllm-window-budgets/results/gpu_peaks.json` ·
`O22A` = `docs/findings/vllm/2026-10-22-1324-vllm-sly-mxfp4-depth.md` ·
`MX` = `campaigns/perf/2026-10-22-1324-vllm-sly-mxfp4-depth/results/results.jsonl` ·
`O22D` = `docs/findings/vllm/2026-10-22-1406-vllm-sly-mxfp4-dflash.md` ·
`DX` = `campaigns/perf/2026-10-22-1406-vllm-sly-mxfp4-dflash/results/results.jsonl` ·
`O22F` = `docs/findings/vllm/2026-10-22-1506-vllm-sly-mxfp4-dflash-170k.md` ·
`FAULT` = `docs/findings/vllm/2026-10-23-0023-vllm-gpu-fault-solved-hip-kernarg.md` ·
`SET` = `docs/guides/vllm/settings.md` ·
`O30` = `docs/findings/vllm/2026-10-30-2232-vllm-redhat-sly191-d0-dflash-depth.md` ·
`DF` = `campaigns/perf/2026-10-30-2232-vllm-redhat-sly191-d0-dflash-depth/results/results.jsonl` ·
`MTPR` = `campaigns/perf/2026-10-30-2240-vllm-redhat-sly191-d0-mtp-depth/results/results.jsonl` ·
`BLIND` = `docs/findings/agentic/2026-10-31-0000-redhat191-sharp-w208-blind.md` ·
`LOOPS` = `docs/findings/agentic/2026-10-31-1745-reasoning-replay-sharp-template-cactus-loops.md` ·
`KLD` = `docs/findings/quality/2026-11-09-1825-27b-arms-kld.md` ·
`KAPP` = `campaigns/perf/2026-11-09-1825-27b-arms-kld/results/kld-final/appendix.md` ·
`KSPD` = `campaigns/perf/2026-11-09-1825-27b-arms-kld/results/compare-20261111-210235/results.jsonl` ·
`NOV` = `docs/findings/vllm/2026-11-27-1417-sly-radiance-upgrade-27b-inkling.md` ·
`FIG` = `docs/articles/s4-0-27b-engine-journey-on-one-r9700/img/values.md` (what `bench/core/figures.py` drew, with its `expect` checks).

Skeleton status = whether the printed value appears in `notes/plans/2026-12-01-27b-engine-journey-draft-outline.md`
("in skeleton" when every printed form of the row is there, "partly" when some are, "—" when none; a "—" value was
read in the cited source). Provenance uses the repo tags; the article prints them as plain words.

Versions and names inside identifiers (image tags, revisions, b9950, b10909, b11448, Qwen3.6, Qwen3.8, gfx1201,
kernel 7.0.0-31/-34/-38, vLLM 0.29.0, vllm-radiance 0.9.3, hipfire 0.3.0-beta, Sly 1.6.0/1.8.1/1.9.1/1.11.0/1.14.1,
Radiance 1.11.0/1.17.0/2.3.0) are not ledgered as numbers; their sources are the setup lines of JUL, HIP, V29, WIN,
O22A, O30, KLD (§12 run table) and NOV.

| # | number as printed | meaning | provenance (MEASURED, INFERRED or CLAIMED) | source | skeleton status | how checked |
|---:|---|---|---|---|---|---|
| | **Story: title, opening, short version** | | | | | |
| 1 | 28 tok/s at 32K | July decode without draft head, exact mean 27.79 tok/s at 32,263 to 32,265 prompt tokens (label `pf-cr32000`, n=3); Qwen3.6-27B Q4_K_M, llama.cpp b9950 Vulkan, f16 KV | MEASURED | JULR; JUL | partly (1 of 2 forms) | `python3 docs/articles.py stat` on the request rows (mean), 2026-12-03/04 |
| 2 | 80 tok/s at 145K; 80.5; 80.49 | October 30 decode with the DFlash2 drafter, exact mean 80.49 tok/s at 145,120 prompt tokens (label `redhat-sly191-d0-dflash-cr150000`, n=2: 79.94, 81.04) | MEASURED | DF; O30 | partly (2 of 4 forms) | `python3 docs/articles.py stat` on the request rows (mean), 2026-12-03/04 |
| 3 | 2,100 tok/s; 2,125; 2,124.8 | prefill at 145,120 tokens, same rows, exact mean 2,124.8 tok/s; "about 2,100" is that value rounded down to two figures | MEASURED | DF; O30 | — | `python3 docs/articles.py stat` on the request rows (mean), 2026-12-03/04 |
| 4 | 100K | the depth named in the opening question ("100K tokens of context and more"): the owner's target, not a measurement | INFERRED | skeleton (question); CLAUDE.md iron rule 17 | in skeleton | the question as the skeleton states it |
| 5 | 32 GB; 32,624 MiB; 31,797 of its 32,624 MiB | card memory: 32 GB nominal (vendor), 32,624 MiB reported by the driver | MEASURED | JUL header; NOV line 10; CLAUDE.md fixpoints | partly (1 of 4 forms) | report section read 2026-12-03/04 |
| 6 | 27B; six runtimes; five months; two generations | 27B = model size class in the model names. Six runtimes = llama.cpp, hipfire, stock vLLM 0.29.0, vllm-radiance 0.9.3, Sly vLLM, Radiance. Five months = July to November 2026. Generations = Qwen3.6-27B (July) and Qwen3.8-27B (September on) | INFERRED | JUL; HIP; V29; WIN; O22A; KLD | in skeleton | counted from the stage reports |
| 7 | 2.8 to 5.6 times | drafter on vs off, decode, Sly 1.6.0: 86.68 ÷ 30.94 = 2.80 (20K) and 100.53 ÷ 17.94 = 5.60 (136K); at 8K 136.62 ÷ 33.81 = 4.04, at 40K 101.77 ÷ 27.44 = 3.71 | INFERRED | DX and MX rows; O22D line 122 ("2.8–5.6×") | in skeleton | computed from the row means; matches the report |
| 8 | more than three times (words) | prefill of the Sly vLLM setup against September llama.cpp: 3,236.1 ÷ 890.0 = 3.64 (10K vs 8K) and 2,415.6 ÷ 636.6 = 3.79 (98K). Different weights, engine, KV type and probe: a history statement, not a controlled ratio | INFERRED | DF; SEPL | — | computed from the row means |
| 9 | 7 to 8 times; 7.1; 8.3 | KL distance of MXFP4 runs over the Radiance IQ4R-L-V4 run: 0.056154 ÷ 0.007944 = 7.07 and 0.066219 ÷ 0.007944 = 8.34 | INFERRED | KAPP table K1 | partly (1 of 2 forms) | computed from the committed table values |
| 10 | 8K; 20K; 40K; 98K; 10K; 50K; 64K; 136K; 150K | nominal prompt sizes. Real token counts: 8K = 8,130 to 8,298; 20K = 20,080 to 20,237; 40K = 39,981 to 40,137; 98K = 97,937 to 98,105 (fixture named 100000); 10K = 10,157 to 10,159; 50K = 49,325 to 49,327; 64K = 62,365 to 62,369; 136K = 135,689 to 135,692 (fixture named 140000); 145K = 145,119 to 145,120 (fixture named 150000); 150K = the axis end of Figure 1 | MEASURED | JULR; SEPL; SEPV; MX; DX; DF; MTPR; KSPD | partly (5 of 8 forms) | `prompt_tokens` of the request rows |
| | **Figure 1 (hero) and Figure 3 (KV precision)** | | | | | |
| 11 | 29.8; 27.8; 25.5 | July decode, no draft head, f16 KV: 29.78 / 27.79 / 25.51 tok/s at 8K / 32K / 64K (labels `pf-cr8000`, `pf-cr32000`, `pf-cr64000`, n=3 each) | MEASURED | JULR; FIG F1 | partly (1 of 3 forms) | `python3 docs/articles.py stat` on the request rows (mean), 2026-12-03/04; `figures.py check` expect ok |
| 12 | 831; 756; 666 | July prefill, f16 KV: 830.8 / 756.3 / 666.1 tok/s (same labels) | MEASURED | JULR; FIG F1 | — | `python3 docs/articles.py stat` on the request rows (mean), 2026-12-03/04 |
| 13 | 67.4; 57.4; 49.5; 35.4; 67; 35 | September llama.cpp decode (Qwen3.8-27B UD-Q4_K_XL, q8_0 KV, draft head on, window 200,000): 67.40 / 57.43 / 49.48 / 35.43 tok/s (labels `d8000`, `d20000`, `d40000`, `d100000`, n=3) | MEASURED | SEPL; WIN §2d; FIG F1, F5 | partly (1 of 6 forms) | `python3 docs/articles.py stat` on the request rows (mean), 2026-12-03/04 |
| 14 | 890; 637 | September llama.cpp prefill at 8K and 98K: 890.0 and 636.6 tok/s (882.4 and 804.8 between) | MEASURED | SEPL; FIG F1 | — | `python3 docs/articles.py stat` on the request rows (mean), 2026-12-03/04 |
| 15 | 100.2; 73.9; 93.9; 94 | October 30 decode with the drafter: 100.17 / 73.94 / 93.88 / 80.49 tok/s at 10K / 50K / 98K / 145K (n=2) | MEASURED | DF; FIG F1, F7 | partly (3 of 4 forms) | `python3 docs/articles.py stat` on the request rows (mean), 2026-12-03/04 |
| 16 | 3,236; 2,797; 2,416 | October 30 prefill with the drafter: 3,236.1 / 2,797.2 / 2,415.6 / 2,124.8 tok/s | MEASURED | DF; FIG F1, F7 | — | `python3 docs/articles.py stat` on the request rows (mean), 2026-12-03/04 |
| 17 | 667; 539; 11.8; 19.1; 12% | July prefill with q8_0 KV: 666.9 (32K) and 539.0 (64K), labels `pf-cr32000-q8`, `pf-cr64000-q8`; against f16: 666.9 ÷ 756.3 − 1 = −11.8%, 539.0 ÷ 666.1 − 1 = −19.1% | MEASURED (rates), INFERRED (percentages) | JULR; FIG F3 | partly (3 of 5 forms) | `python3 docs/articles.py stat` on the request rows (mean), 2026-12-03/04; percentages printed by `figures.py` |
| 18 | 16-bit; 8-bit; 4-bit; 6-bit | precision names: f16 and q8_0 or fp8 KV caches, 4-bit weight formats (Q4_K_M, UD-Q4_K_XL, MXFP4, IQ4R), Q6_K | CLAIMED | model and engine names | in skeleton | names, not measurements |
| | **Story: July** | | | | | |
| 19 | 8 tok/s; 8.06 to 8.23; 25 minutes; 12K | llama.cpp ROCm/HIP backend, same build b9950: prefill 8.06 to 8.23 tok/s read from server timing lines at about 4K, 8K and 12K of a 32K prompt; killed about 25 min in | MEASURED | JUL (ROCm section) | partly (1 of 4 forms) | report section read 2026-12-03/04 (carried from the first pass) |
| 20 | 42.7 s; 3.1 s; 13.7 | time to first token at 32K: cold 42.66 s (`pf-cr32000`), cached prefix 3.12 s (`warm-cr32000`, n=4); 42.66 ÷ 3.12 = 13.7 | MEASURED (times), INFERRED (ratio) | JULR | partly (1 of 3 forms) | `python3 docs/articles.py stat` on the request rows (mean), 2026-12-03/04 |
| 21 | 55.2 | decode at 32K with the built-in draft head: 55.22 tok/s (`pf-cr32000-mtp1`, n=3) | MEASURED | JULR | in skeleton | `python3 docs/articles.py stat` on the request rows (mean), 2026-12-03/04 |
| 22 | 5%; 1.4 GiB | draft head cost: prefill 716.7 ÷ 756.3 − 1 = −5.2%; peak VRAM 22,949 − 21,484 = 1,465 MiB = 1.43 GiB | INFERRED | JULR (request and gpu rows) | — | computed from row means and gpu rows |
| 23 | 2 GiB | q8_0 KV saving at 32K: 21,484 − 19,423 = 2,061 MiB peak VRAM | INFERRED | JULR gpu rows | — | computed from gpu rows |
| 24 | 133K; 132.9K; 46 tok/s; 46.1; 157 s; 156.9; 29,809; 1,825; 4,096; 163,840 | hardest-tasks test at about 132.9K prompt tokens, window 163,840, Q4_K_M f16 KV, draft head on, thinking budget 4,096: decode 46.1 tok/s, full answer 156.9 s, peak VRAM 29,809 MiB, host spill 1,825 MiB | MEASURED | HARD results table; HARDP (label `un-d128-f16-rb4096`) | partly (3 of 10 forms) | report section read 2026-12-03/04; gpu_peaks.json read |
| 25 | 1.5 to 2.8 GiB; 1,551; 2,841; 14 | host spill (GTT) peak across all 14 configurations of that test: 1,551 to 2,841 MiB = 1.51 to 2.77 GiB | MEASURED | HARD lines 34, 50 | partly (4 of 5 forms) | report section read 2026-12-03/04 |
| | **Story: September** | | | | | |
| 26 | 32,768 | upper bound of the prompt size hipfire's fast prefill kernel is certified for (256 to 32,768 tokens) | CLAIMED | HIP §3.1 (hipfire source) | — | report section read 2026-12-03/04 |
| 27 | 18K; 73K; 37K; 55K; 901; 594; 853; 424; 469; 469.0; 146.7; 80.5; 260.5; 108.7; 468.6; 326.4; 231.6 | hipfire vs llama.cpp prefill, tok/s, Qwen3.8-27B: hipfire defaults 469.0 / 260.5 / 108.7 / 80.5 at 18K / 37K / 55K / 73K; with the two override settings 468.6 / 326.4 / 231.6 / 146.7; llama.cpp f16 KV 901 and 594, q8_0 KV 853 and 424 (18K and 73K) | MEASURED | HIP §3.1, §3.2 | partly (6 of 17 forms) | report section read 2026-12-03/04 |
| 28 | −0.29; −0.50; −0.80; −1.32; −0.294; −0.499; −0.797; −1.324; 0.992; 0.989; 0.939; 0.961 | fitted power-law exponents of prefill against depth and their R², four depths 18K to 73K: llama.cpp f16 −0.294 (R² 0.992), q8_0 −0.499 (0.989), hipfire overrides −0.797 (0.939), defaults −1.324 (0.961) | INFERRED (fit on measured points) | HIP §3.2; CLAUDE.md iron rule 16 | partly (1 of 12 forms) | report section read 2026-12-03/04 |
| 29 | 400 characters; 52 s; 53.4; 52.2; 52.4; 52.3; 18K | two-agent cache test: requests of 53.4 / 52.2 / 52.4 / 52.3 s; the third and fourth add 400 characters to conversations of about 18K tokens | MEASURED | HIP lines 227 to 236 | partly (3 of 7 forms) | report section read 2026-12-03/04 |
| 30 | tied (words) | hipfire vs llama.cpp on a short prompt with a long answer (about 3K in, 10K out): 199.4 s vs 202.0 s | MEASURED | HIP §1 | — | report section read 2026-12-03/04 (first pass) |
| 31 | 7 of 19 | draft-free hipfire boots that wedged on a GPU memory fault (37%) | MEASURED | HIP line 3 and §4.1 | in skeleton | report section read 2026-12-03/04 |
| 32 | 27% | run-to-run spread of deep prefill on hipfire (±27%) | MEASURED | HIP line 91 | in skeleton | report section read 2026-12-03/04 |
| 33 | 14 tok/s; 14.12; 222; 222.4; 147 s; 147.3; 292; 2,048 | stock vLLM 0.29.0 with `--attention-backend TRITON_ATTN`, 32,768-token prompt, 2,048 tokens out: decode 14.12 tok/s, prefill 222.4 tok/s, TTFT 147.3 s, request about 292 s | MEASURED | V29 results table | partly (5 of 8 forms) | report section read 2026-12-03/04 |
| 34 | 110.2 | llama.cpp b10909 Vulkan on the same request shape: 110.2 s (indicative; different tool and weight file) | MEASURED | V29 | — | report section read 2026-12-03/04 |
| 35 | 256; 24; 128 | model shape: head size 256, 24 query heads on 4 KV heads; vLLM's custom paged-attention kernel needs head size 128 | CLAIMED | V29 line 18 and cause section; HIP §3.1 | partly (2 of 3 forms) | report section read 2026-12-03/04 |
| 36 | 42; 42.1; 43.4; 50.6; 44.3; 44 | vllm-radiance 0.9.3 decode (RedHatAI INT4, MTP-3, window 114,688): 42.11 / 43.43 / 50.56 / 44.32 tok/s at 8K / 20K / 40K / 98K (n=3) | MEASURED | SEPV; WIN §2d; FIG F5 | partly (1 of 6 forms) | `python3 docs/articles.py stat` on the request rows (mean), 2026-12-03/04 |
| 37 | 0.25; 0.96; 0.03; 0.21; 38K | Figure 5 fits on nominal depths, printed by `figures.py`: llama.cpp exponent −0.25 (R² 0.96), vllm-radiance 0.03 (R² 0.21); crossing of the two fitted lines near 38K | INFERRED | FIG F5 | partly (1 of 5 forms) | values.md; tool fit over four depths 8K to 98K |
| 38 | −0.257; 0.965; +0.035; 0.208 | the report's fits of the same rows on real token counts | INFERRED | WIN §2d | partly (2 of 4 forms) | report section read 2026-12-03/04 |
| 39 | 200K; 200,000; 115K; 114,688 | windows of the September servers: llama.cpp 200,000, vllm-radiance 114,688 | MEASURED | WIN §2d | — | report section read 2026-12-03/04 |
| 40 | four depths | rule for depth comparisons: at least four depths | CLAIMED | CLAUDE.md iron rule 16 | — | read |
| | **Story: October** | | | | | |
| 41 | 2,900; 1,500; 18 | Sly 1.6.0 without drafter: prefill 2,857.7 tok/s at 8K and 1,501.8 at 136K; decode 17.94 tok/s at 136K | MEASURED | MX | partly (2 of 3 forms) | `python3 docs/articles.py stat` on the request rows (mean), 2026-12-03/04 |
| 42 | about half (words) | decode without drafter against September llama.cpp: 33.81 ÷ 67.40 = 0.50 (8K), 30.94 ÷ 57.43 = 0.54 (20K), 27.44 ÷ 49.48 = 0.55 (40K) | INFERRED | MX; SEPL | — | computed from row means |
| 43 | two to three times (words) | 2,857.7 ÷ 1,242.2 = 2.3 (8K, against vllm-radiance) and 2,857.7 ÷ 890.0 = 3.2 (against llama.cpp); 1,501.8 at 136K against 661.8 and 636.6 at 98K | INFERRED | MX; SEPV; SEPL | — | computed from row means |
| 44 | 33.8; 30.9; 27.4; 17.9; 136.6; 86.7; 101.8; 100.5; 4.0; 5.6 | Figure 6: decode without drafter 33.81 / 30.94 / 27.44 / 17.94 and with DFlash2 136.62 / 86.68 / 101.77 / 100.53 tok/s at 8K / 20K / 40K / 136K (n=2); ratios 4.0 and 5.6 printed by the tool | MEASURED (rates), INFERRED (ratios) | MX; DX; FIG F6 | partly (6 of 10 forms) | `python3 docs/articles.py stat` on the request rows (mean), 2026-12-03/04 |
| 45 | 7 tokens; 7 draft tokens | drafter proposal length (k=7) | MEASURED | O22D; O30 (run settings) | — | report section read 2026-12-03/04 |
| 46 | 3% | drafter prefill against the baseline on clean repetitions: within ±3% at all four depths | MEASURED | O22D line 122, 138 | — | report section read 2026-12-03/04 |
| 47 | 20%; more than twice the window | KV pool 433,957 → 345,297 tokens = −20.4%; 345,297 ÷ 150,000 = 2.30 | MEASURED (pool sizes), INFERRED (ratios) | O22D lines 32, 141 | — | report section read 2026-12-03/04 |
| 48 | a quarter (words) | two identical requests at 40K with the drafter: 113.41 vs 90.13 tok/s, +25.8% (20.5% of the higher) | INFERRED | DX request rows `dx-cr40000` | — | computed from the two rows |
| 49 | 131K; 185 s; 108 s; 184.8; 108.3; 16K; 14 s; 90 s; 15,737; 115,280; 14.32; 14.22; 90.83; 90.20; 135,691; 135,692 | growing conversation, nine turns to 131,017 tokens: wall 184.8 s without drafter (rep 0, the one that finished) and 108.3 s with it (rep 0; rep 1 109.5 s); last turn with the drafter 15,737 new tokens on 115,280 cached, TTFT 14.32 and 14.22 s (the no-drafter run: 15,084 new on 115,648 cached, 15.06 s); cold prompts of 135,691 and 135,692 tokens with the drafter: TTFT 90.83 and 90.20 s | MEASURED | O22D lines 46 to 48, 84 to 96; O22A lines 77, 79 | partly (2 of 16 forms) | report section read 2026-12-03/04 |
| 50 | 262K; 262,000 | window of the October 30 server | MEASURED | O30; campaign spec `ctx` | partly (1 of 2 forms) | report section read 2026-12-03/04 |
| 51 | 0.15; 0.92 | Figure 7 fit, DFlash2 prefill, nominal depths 10K to 150K: exponent −0.15, R² 0.92 (printed by `figures.py`) | INFERRED | FIG F7 | — | values.md |
| 52 | 2,964; 2,017; 62.8; 73.7; 73.0; 68.0 | October 30 built-in draft head (MTP k=4): prefill 2,964.4 … 2,017.2; decode 62.80 / 73.65 / 72.95 / 67.95 tok/s | MEASURED | MTPR; FIG F7 | — | `python3 docs/articles.py stat` on the request rows (mean), 2026-12-03/04 |
| 53 | 0.8 GiB; 31,797 | peak VRAM of the drafter run 31,797 MiB; 32,624 − 31,797 = 827 MiB = 0.81 GiB free | MEASURED (peak), INFERRED (difference) | DF gpu rows; O30 | — | `python3 docs/articles.py stat` on the request rows (mean), 2026-12-03/04 |
| | **Story: the two traps** | | | | | |
| 54 | 12 of 21; 3 of 3; four boots; bit 44; 2 of 2; 120K | fault: about 12 of about 21 boots without the fix; 3 of 3 boots clean with `HIP_FORCE_DEV_KERNARG=0` plus one through llama-swap; fault address = weight pointer with bit 44 cleared; ladder step 1 fault on 2 of 2 direct runs, step 3 at 120K | MEASURED | FAULT lines 19 to 24, 46 to 60, 80, 90 | partly (3 of 4 forms) | report section read 2026-12-03/04 |
| 55 | 2026-10-24; 2026-11-17 | the `sly-official` profile ran without the variable from 2026-10-24 and has it again since 2026-11-17 | MEASURED | FAULT line 27; SET line 110; `stack/serve/vllm/profiles/sly-official/_engine.env` | partly (5 of 6 forms) | report note and `git log -S` read |
| 56 | 55.8; 92.0; 2,182; 5,337; 120,001; 491,925; 49%; 0%; 38; 21; 16 | blind code review on Sly 1.9.1, one run per setting: stock acceptance (δ 0) 55.8 tok/s, 2,182 s, 120,001 generated tokens, 0 loop blocks, 21 of 38; relaxed (δ 0.5) 92.0 tok/s, 5,337 s, 491,925 tokens, 239,521 in 7 loop blocks (49%), 16 of 38 | MEASURED | BLIND lines 5, 27 to 42 | partly (3 of 10 forms) | report section read 2026-12-03/04 |
| 57 | 65%; 2.4 times; half | 92.0 ÷ 55.8 = 1.65; 5,337 ÷ 2,182 = 2.45; 239,521 ÷ 491,925 = 48.7% | INFERRED | BLIND line 87 | — | computed; matches the report |
| | **Story: fidelity and what to run** | | | | | |
| 58 | 128; 90; 4.7K | 128 prompts × 32 positions; 90 of them TypeScript or Python source; prompt lengths 246 to 4,681 tokens | MEASURED | KLD lines 3, 95, 97 | partly (1 of 3 forms) | report section read 2026-12-03/04 |
| 59 | 0.0045; 99.0%; 0.0079; 98.7%; 0.0164; 98.1%; 0.056 to 0.066; 95.3 to 96.1%; 0.089; 0.02 | KL divergence from the Q8_0 reference and top-token agreement: UD-Q6_K 0.004477 / 98.98%; IQ4R-L-V4 on Radiance 1.17.0 0.007944 / 98.73%; UD-Q4_K_XL (q8_0 KV) 0.016355 / 98.12%; six MXFP4 runs 0.056154 to 0.066219 / 95.26 to 96.12%; heretic fine-tune 0.088703; "below 0.02" = the first group | MEASURED | KAPP table K1 | — | report section read 2026-12-03/04 (committed table) |
| 60 | 74; 74.5; 1,867; roughly a fifth | Radiance 1.17.0, IQ4R-L-V4 at 97,937 to 97,942 tokens: decode 74.47 tok/s, prefill 1,867.2 tok/s (label `c-100k-tg512-n1`, n=2); against the fast setup at 98K: 74.47 ÷ 93.88 − 1 = −20.7%, 1,867.2 ÷ 2,415.6 − 1 = −22.7% | MEASURED (rates), INFERRED (gap) | KSPD; DF | — | `python3 docs/articles.py stat` on the request rows (mean), 2026-12-03/04 |
| 61 | 13.7%; 10K-token turn | Radiance 1.17.0 → 2.3.0 prefill on a 10,427-token turn: 2,614 → 2,256 tok/s = −13.7% | MEASURED | NOV lines 3, 107, 115 | in skeleton | report section read 2026-12-03/04 |
| 62 | 169K; 169.3K; 170,000; 30,259; 148,642; 29,774 | fill test in a 170,000 window on Sly 1.6.0: peak 30,259 MiB during the cold 148,642-token prefill, then 29,774 MiB to 169.3K tokens | MEASURED | O22F lines 5, 19, 35, 44 | partly (2 of 6 forms) | report section read 2026-12-03/04 |
| | **Bottom sections** | | | | | |
| 63 | 2026-12-04 | byline date (date of this version) | CLAIMED | article meta block | in skeleton | `date +%F` |
| 64 | 3600; 31 GB; 24.04 | host: Ryzen 5 3600, 31 GB RAM, Ubuntu 24.04 (as recorded in July) | MEASURED | JUL line 12; HARD line 12 | — | report section read 2026-12-03/04 |
| 65 | 65,536; 250 to 297 W | July server window; average board power 250 to 297 W, no cap | MEASURED | JUL line 182 and setup | partly (1 of 3 forms) | report section read 2026-12-03/04 |
| 66 | 210 W; 10.0.0 | 210 W power cap (September and October runs); ROCm 10.0.0 on the host for hipfire and stock vLLM | MEASURED | HIP lines 10, 127; O30 | — | report section read 2026-12-03/04 |
| 67 | 3 draft tokens; 150,000; 260,000; 596 | vllm-radiance MTP-3; Sly 1.6.0 window 150,000; daily window 260,000 with two sequences; Radiance headroom 596 MiB | MEASURED | WIN §2d; O22A; `stack/serve/27b.conf` | — | report section read 2026-12-03/04; `git show HEAD:stack/serve/27b.conf` |
| 68 | 2350 MHz; 875 MHz | GPU clock caps during the November version checks | MEASURED | NOV line 10 | — | report section read 2026-12-03/04 |
| 69 | 256 tokens; 512; 51 to 99 tokens; 200 tok/s | reply length of the depth probes (256) and of the Radiance speed pilot (512); the discarded July small-prompt prefill reading of about 200 tok/s from 51 to 99-token prompts | MEASURED | O22D line 33; WIN line 317; KLD §9.2; JUL | partly (1 of 5 forms) | report section read 2026-12-03/04 |
| 70 | 77 | idle GTT on this machine, MiB (the no-drafter rows of 2026-10-22 sit at 77) | MEASURED | MX gpu rows | — | gpu rows read |
| 71 | 28,101; 2,283; 30,534; 271 | whole-run peaks, September: llama.cpp 28,101 MiB VRAM + 2,283 MiB GTT; vllm-radiance 30,534 + 271 | MEASURED | SEPP | — | gpu_peaks.json read |
| 72 | 1,870; 1,987; 2,574; 2,291 | per-request prefill at 20K and 40K without drafter: first request (kernel compile) 1,870 and 1,987, clean request 2,574 and 2,291 tok/s | MEASURED | MX request rows; O22A | — | report section read 2026-12-03/04 |
| 73 | 433,957; 345,297 | KV pool in tokens without and with the drafter | MEASURED | O22D line 32 | — | report section read 2026-12-03/04 |
| 74 | 3.69; 2.87; 3.98; 3.57 | mean accepted tokens per drafter step at 10K / 50K / 98K / 145K | MEASURED | O30 | — | report section read 2026-12-03/04 (first pass) |
| 75 | 95% | confidence level of the intervals in the fidelity tables (cluster bootstrap) | MEASURED | KLD line 109 | — | report section read 2026-12-03/04 |
| 76 | −0.0032; −0.0131; +0.0076; +0.0031; −0.0002; +0.0065; −0.00003; +0.0009; +0.0002; +0.0018; 0.0562; 0.0662 | paired KL differences: Quark MXFP4 on Radiance − RedHat MXFP4 on Sly −0.00315 [−0.013056, +0.007629]; drafter on − off +0.003123 [−0.000174, +0.00651]; f16 − q8_0 KV at Q6_K −0.000028; at Q4_K_XL +0.000867 [+0.000151, +0.001757]; 0.0562 and 0.0662 are the lowest and highest MXFP4 scores | MEASURED | KAPP table K2 | — | report section read 2026-12-03/04 (committed table) |
| 77 | 3,351; 3,382; 3,262; 3,337; 2,739; 2,751; 2,614; 2,256; 30,372; 31,425; 28,118; 29,044; 31,991; 32,188; 31,786; 31,872; 2,381; 32,392; 3,661 | November version checks (n=1, capped clocks): prefill at about 8K and on a cold turn of about 10K; VRAM at ready and peak while serving; 31,425 − 29,044 = 2,381 MiB; Sly 1.9.1 boot peak 32,392 MiB + 3,661 MiB GTT | MEASURED | NOV lines 40 to 43, 53 to 56, 70 to 76, 106 | — | report section read 2026-12-03/04 |
| | **Appendix tables copied from committed rows (one row per table)** | | | | | |
| 201 | Appendix A1 table | July rows: labels `pf-cr8000`, `pf-cr32000`, `pf-cr64000`, `warm-cr32000`, `pf-cr32000-q8`, `pf-cr64000-q8`, `pf-cr32000-mtp1`; request means and `kind=gpu` peaks | MEASURED | JULR | — | regenerated from the rows by a script (request means, gpu peaks) and pasted unchanged; the C table compared cell by cell with the committed table |
| 202 | Appendix A3 table | September rows: labels `d8000`, `d20000`, `d40000`, `d100000` of both servers; request means | MEASURED | SEPL; SEPV | — | regenerated from the rows by a script (request means, gpu peaks) and pasted unchanged; the C table compared cell by cell with the committed table |
| 203 | Appendix A4 table | October 22 rows: labels `mx-cr{8000,20000,40000,140000}` and `dx-cr{8000,20000,40000,140000}`; request means and gpu peaks | MEASURED | MX; DX | — | regenerated from the rows by a script (request means, gpu peaks) and pasted unchanged; the C table compared cell by cell with the committed table |
| 204 | Appendix A5 table | October 30 rows: labels `redhat-sly191-d0-dflash-cr{10000,50000,100000,150000}` and `redhat-sly191-d0-mtp-cr{…}`; request means and gpu peaks | MEASURED | DF; MTPR | — | regenerated from the rows by a script (request means, gpu peaks) and pasted unchanged; the C table compared cell by cell with the committed table |
| 205 | Appendix A6 table | Radiance 1.17.0 speed pilot rows: labels `c-100k-tg512-n1` and `b-100k-tg512-n1`; request means and gpu peaks | MEASURED | KSPD | — | regenerated from the rows by a script (request means, gpu peaks) and pasted unchanged; the C table compared cell by cell with the committed table |
| 206 | Appendix C table | fidelity scorecard: KL, 95% interval and top-token agreement rounded from the committed K1 table (11 of its 15 rows; the two re-boot rows, the Q6_K f16 row and the heretic row are left out) | MEASURED | KAPP | — | regenerated from the rows by a script (request means, gpu peaks) and pasted unchanged; the C table compared cell by cell with the committed table |
