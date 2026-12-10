# S1.1 number ledger

Report paths are repo-relative and committed. "Queried" rows were read on the box on 2026-12-10 (commands in notes.md
and in the article's How I measured). Skeleton status: `quotable` = a Key-numbers row of the skeleton with that
status; `new` = not in the skeleton, traced here; `settled` = a skeleton `fix first` row settled from committed files.

| # | number as printed | meaning | provenance | source | skeleton status | how checked |
|---|---|---|---|---|---|---|
| 1 | 2026-12-10 | date of this pass and of the stack query | — | `date +%F` | — | run |
| 2 | 32 GB | card VRAM | box fact | `CLAUDE.md` Hardware / software fixpoints | — | read |
| 3 | 32,624 MiB; 32,624 | VRAM the driver reports; card total in the contention sentence (report prints "32 624 MB") | MEASURED | `docs/findings/hipfire/2026-09-10-0100-hipfire-final-analysis.md` header and §5.3; `docs/findings/quality/2026-07-14-0000-hardest-tasks-27b-vs-35b.md` header | quotable | read |
| 4 | 18K, 73K | the two depths of the hipfire comparison | MEASURED | hipfire final analysis §3.2 table (columns @18k, @73k) | quotable | read |
| 5 | "about half", "less than a seventh" (opening); "about twice", "more than seven times" (short version) | rounded forms of 469/901 = 0.52 and 594/80.5 = 7.38 | INFERRED | computed from row 13 values | quotable | 469/901 = 0.5205; 594/80.5 = 7.379 |
| 6 | 3600 | Ryzen 5 3600 (model name) | box fact | `CLAUDE.md` fixpoints; `lscpu` 2026-12-10 | — | queried |
| 7 | 31 GB | host RAM | box fact | `CLAUDE.md` fixpoints; `free -m` total 30,979 MiB | — | queried |
| 8 | 8-bit, 4-bit | FP8 E4M3 matrix support, no FP4 matrix instructions | box fact | `CLAUDE.md` fixpoints "FP8 (E4M3) yes, FP4 no WMMA"; S4.0 article glossary (MXFP4 runs with 8-bit activations on the 8-bit units) | — | read |
| 9 | 26.04.1 | Ubuntu release | queried | `cat /etc/os-release` 2026-12-10: "Ubuntu 26.04.1 LTS" | — | queried |
| 10 | 7.0.0-38 | kernel today and in the October/November runs | queried; MEASURED per article | `uname -r` 2026-12-10 = 7.0.0-38-generic; S4.0, S5.4, S6.2 How I measured; `docs/findings/vllm/2026-10-22-1406-vllm-sly-mxfp4-dflash.md` header | — | queried + read |
| 11 | 10.1, 10.1.0 | ROCm active | queried | `/opt/rocm/core` → `core-10.1`, `.info/version` = 10.1.0 | — | queried |
| 12 | 7.16, 7.16.26385 | HIP version | queried | `hipconfig --version` = 7.16.26385-0000000 | — | queried |
| 13 | 24, 24.0.0git | AMD clang major version | queried | `clang --version`: AMD clang version 24.0.0git | — | queried |
| 14 | 26.2.6 | Mesa RADV (Vulkan driver) version | queried | `dpkg -l mesa-vulkan-drivers` = 26.2.6~kisak1~r (CLAUDE.md fixpoint 26.2.4 is stale, notes.md OWNER) | — | queried |
| 15 | 1.4.363.0 | Vulkan SDK of the promoted llama.cpp Vulkan build | queried | readlink of the latest-vulkan build link = b11448-vulkan-1.4.363.0; `CLAUDE.md` fixpoints | — | queried |
| 16 | 10.0 | ROCm version the llama.cpp ROCm binaries load | MEASURED | `docs/findings/rocm-driver/2026-10-07-0749-rocm-10.1-vs-10.0-7.13.md` §What this means for the llama.cpp builds on disk; `CLAUDE.md` runtimes "ROCm-10.0-linked"; `readlink latest-rocm` = b790cf51aa-stew675-rocm (the build in that table) | — | read + queried |
| 17 | 1.14.1-rocm10.1, 0.34.0 | current Sly image and the vLLM version it reports | CLAIMED by image / committed pin | `git show HEAD:stack/serve/images.conf` SLY_IMAGE; `docs/guides/vllm/versions.md` sly-redhat row (0.34.0 image reports) | settled | read at HEAD |
| 18 | 1.9.1-rocm10.1 | Sly image of the published articles' main runs | MEASURED per article | S4.0 and S5.4 How I measured; versions.md 1.9.1 rows | quotable | read |
| 19 | 2.3.0 | current native Radiance | committed pin | HEAD `stack/serve/images.conf` RADIANCE_IMAGE; `stack/serve/radiance/UPGRADES.md` 2026-11-27 entry | settled (skeleton's 1.16.0 vs 1.17.0 superseded) | read at HEAD |
| 20 | 1.16.0 | Radiance of the free-local-model article and S5.4's other stack | MEASURED per article | S6.2 and S5.4 How I measured | settled | read |
| 21 | 4.7 GiB | swap partition size | queried | `swapon --show` /dev/sdb6 partition 4.7G; `CLAUDE.md` fixpoints | — | queried |
| 22 | under 1 GiB | swap in use on 2026-12-10, an instant (795 to 826 MiB at two checks the same day) | queried | `free -m` Swap used 826 (writer), 795 (fact-check) | — | queried; printed below the drift, fact-check issue 9 |
| 23 | 1.0, 1.5 (Ornith) | checkpoint generations | box fact | `CLAUDE.md` models | — | read |
| 24 | b9950, b10909 | llama.cpp builds of the published articles (identifiers) | MEASURED per article | S4.0 How I measured | — | read |
| 25 | 114,688 | context window of the refused boot | MEASURED | `docs/findings/vllm/2026-09-12-1535-vllm-window-budgets-and-rocm-knobs.md` §2c table, arm w1 | new | read |
| 26 | 4.35 GiB | KV memory available at the contaminated boot | MEASURED | window budgets §2c, w1 "avail KV 4.35 GiB"; methodology note | new | read |
| 27 | 108,800 | tokens the contaminated pool would hold (REFUSED @ 108 800) | MEASURED | window budgets §2c, w1 | new | read |
| 28 | 5.50 GiB | KV memory on the clean re-collection | MEASURED | window budgets §2c, w1 rerun | new | read |
| 29 | 138,416 | pool tokens on the clean boot | MEASURED | window budgets §2c, w1 rerun | new | read |
| 30 | four sequences; "Two other configurations" | np 4; the suspect arms w4 and c2 | MEASURED | window budgets §2c table and methodology note | new | read |
| 31 | 60 s, a minute | the wait loop of `gpu_exclusive.sh` (`W -lt 60`) | code | `stack/gpu/gpu_exclusive.sh` at HEAD | — | read |
| 32 | 26000 | default free-VRAM floor in MiB | code | `stack/gpu/gpu_exclusive.sh` `REQUIRED_FREE_MIB="${1:-26000}"` | — | read |
| 33 | 200 (HTTP status) | not printed as a number; the article says "prints the HTTP status" | — | — | — | — |
| 34 | 1.3% | whole-request difference at 3k in / 10k out (199.4 vs 202.0 s) | MEASURED (report's ratio) | hipfire final analysis §9b | new | (202.0 − 199.4) / 199.4 = 1.30% |
| 35 | 901 | llama.cpp f16 KV prefill at 18k | MEASURED | hipfire §3.2 table | quotable | read |
| 36 | 594 | llama.cpp f16 KV prefill at 73k | MEASURED | hipfire §3.2 | quotable | read |
| 37 | 469 | hipfire default prefill at 18k | MEASURED | hipfire §3.2 | quotable | read |
| 38 | 80.5 | hipfire default prefill at 73k | MEASURED | hipfire §3.2 | quotable | read |
| 39 | −0.294; 0.992 | llama.cpp f16 exponent and R² (4 depths) | INFERRED (fit) | hipfire §3.2 | quotable | read |
| 40 | −1.324; 0.961 | hipfire default exponent and R² (4 depths) | INFERRED (fit) | hipfire §3.2 | quotable | read |
| 41 | 1.9 | llama.cpp lead at 18k | INFERRED | 901 / 469 | quotable | 1.921 |
| 42 | 7.4 | llama.cpp lead at 73k | INFERRED | 594 / 80.5 | quotable | 7.379; CLAUDE.md rule 16 prints 7.4x |
| 43 | almost fourfold | growth of the ratio from 18k to 73k | INFERRED | 7.379 / 1.921 | new | 3.84 |
| 44 | about one | difference of the two exponents | INFERRED | −0.294 − (−1.324) | new | 1.030 |
| 45 | 32,768 | hipfire dispatch ceiling (prefill kernel route) | MEASURED / source-read | hipfire §3.1; S4.0 article | new | read |
| 46 | 36K | the rule's threshold ("the rule I wrote from this draws the line at 36K"); stated as the rule's figure, not a measured crossover | rule text | `CLAUDE.md` iron rule 16 "≤36k" | — | read; fact-check issue 12 |
| 47 | 8K, about 40K | first vLLM build (vllm-radiance) lost decode at 8k, level near 40k | MEASURED | window budgets Finding B1 ("cross near 40k"); S4.0 article ("level by about 40K") | new | read |
| 48 | 98K, about 25% | vllm-radiance decoded 25% faster than llama.cpp at 98k | MEASURED (report's percentage) | window budgets Finding B1 "loses by 25% at 98k"; meta takeaway | new | read |
| 49 | 164K | projection depth of the hipfire report | INFERRED | hipfire §3.2 "proj. @164k" column; CLAUDE.md rule 16 | quotable (projection kept derived, values not printed) | read |
| 50 | 2.2 | how far past the last measured depth the projection goes | INFERRED | 164 / 73 | quotable | 2.247 → 2.2; CLAUDE.md rule 16 "2.2×" |
| 51 | 8000, 32000, 100000, 200000; 3 | depths and reps in the example ladder spec (code) | code | `python3 bench/core/gen_campaign.py example --multi-engine` output | — | run |
| 52 | four (depths) | minimum ladder length | code | `bench/core/gen_campaign.py` docstring "depth ladder >= 4"; `docs/guides/figures.md` "Fewer than 4 x values is exit 2" | — | read |
| 53 | 4.4K | shared system prompt of the two-agent test | MEASURED | hipfire §3.6 "a 4.4k-token system prompt" | new | read |
| 54 | 18K-token history | separate histories of the two agents | MEASURED | hipfire §3.6 "separate 18k histories" | new | read |
| 55 | 400 | characters added in agent A's follow-up | MEASURED | hipfire §3.6 table, request 3 | new | read |
| 56 | 52.4 s | wall time of that follow-up | MEASURED | hipfire §3.6 table, request 3 | new | read |
| 57 | 53.4 s | agent A's cold first turn | MEASURED | hipfire §3.6 table, request 1 | new | read |
| 58 | about seven minutes; 73K | per-agent-switch cost at 73k (report's estimate) | INFERRED (report) | hipfire §3.6 "At 73k that is about seven minutes per agent switch" | new | read |
| 59 | 200K | the agentic conversation grows past 200k | rule text | `CLAUDE.md` iron rule 17 | — | read |
| 60 | 32K | prompt size of the warm vs cold pairs (32,264 / 32,242 and 32,294 tokens) | MEASURED | `docs/findings/llamacpp/2026-07-13-0733-27b-serving-substrate.md` §Results; `docs/findings/radiance/2026-09-12-1055-vllm-radiance-r9700-evaluation.md` finding 17 | quotable | read |
| 61 | 42.7 | cold TTFT, llama.cpp, 32K (42.66 s) | MEASURED | serving substrate §Results, label `pf-cr32000` | quotable | read; also S4.0 article |
| 62 | 3.1 | warm TTFT, llama.cpp (3.12 s; mean of 4 rows 3.121) | MEASURED | serving substrate §Results, label `warm-cr32000`; `campaigns/perf/2026-07-13-0733-27b-serving-substrate/results/results.jsonl` | quotable | `articles.py stat … --where kind=request` warm-cr32000 mean 3.121 |
| 63 | 13.7× / 13.7 | cold/warm ratio llama.cpp | INFERRED | 42.66 / 3.12 | quotable | 13.67 |
| 64 | 43.9 | cold TTFT vllm-radiance (43.93 s) | MEASURED | radiance evaluation finding 17 | quotable | read |
| 65 | 2.5 | warm TTFT vllm-radiance (2.53 s) | MEASURED | radiance evaluation finding 17 | quotable | read |
| 66 | 17.4× / 17.4 | cold/warm ratio vllm-radiance | INFERRED (report prints 17.4x) | 43.93 / 2.53 | quotable | 17.36 |
| 67 | 15K | new tokens per turn (step 15,000; real new 15,357 to 17,566) | MEASURED (spec + rows) | Sly MXFP4 drafter report §Results — growing conversation; `campaigns/perf/2026-10-22-1406-vllm-sly-mxfp4-dflash/spec.json` step_tokens 15000 | new | read |
| 68 | 131K; 131,017 | context of turn 9 (turn index 8), rep 0 131,017, rep 1 131,041 | MEASURED | `campaigns/perf/2026-10-22-1406-vllm-sly-mxfp4-dflash/results/results.jsonl` kind=turn, turn=8 | new | rows read |
| 69 | 115,280 | cached tokens of turn 9, both reps | MEASURED | same rows, `cached_tokens` | new | rows read |
| 70 | 14.3 s; 14.3 | TTFT of turn 9, mean of 2 rows (14.316, 14.224) | MEASURED | same rows, `ttft_s`; F3 | new | `articles.py stat --where kind=turn --group turn` turn 8 mean 14.27; F3 expect ok |
| 71 | 135.7K; 135,691 | cold prompt tokens (135,691 / 135,692) | MEASURED | same file, kind=request label `dx-cr140000` | new | rows read |
| 72 | 90.5 s; 90.5 | cold TTFT at 135.7k, mean of 2 rows (90.828, 90.199) | MEASURED | same rows; F3 | new | `articles.py stat` dx-cr140000 mean 90.51; F3 expect ok |
| 73 | 6.3 | cold / conversation TTFT ratio | INFERRED | 90.513 / 14.270 | new | 6.343; F3 annotation expect 6.3× ok |
| 74 | 136K | upper end of "131K to 136K tokens" (135,691 rounds to 136K) | MEASURED (rounded) | row 71 | new | 135.7 → 136 |
| 75 | about 16K | new tokens read by turn 9 (15,737 rep 0) | MEASURED | Sly report conversation table turn 8 "New 15,737"; rows `new_tokens` | new | read |
| 76 | 10000, 15000, 145000, 256, 2 | arguments of the conversation command (code) | code | `campaigns/perf/2026-10-22-1406-vllm-sly-mxfp4-dflash/spec.json` probe dx-conv; `capture_engine.py conversation --help` | — | read |
| 77 | 150000 (fixture name) | `codereview-150000.txt` fixture of the conversation probe | code | same spec | — | read |
| 78 | 260 KiB | per-token f16 KV assumed for a dense 27B | CLAIMED by the original report (wrong) | `docs/findings/llamacpp/2026-07-12-0006-27b-maxctx-f16.md` banner and Legend | quotable | read |
| 79 | 64K, 120K | the report's original f16 / q8_0 "ceilings" (highest tested) | MEASURED as highest PASS | 27b-maxctx-f16 §Results (65536, 122880) and banner | quotable | read |
| 80 | 16 of 65 | full-attention blocks of Qwen3.6-27B | INFERRED (GGUF geometry) | 27b-maxctx-f16 banner | quotable | read |
| 81 | 64 KiB | corrected per-token f16 KV | INFERRED (GGUF geometry: 16×4×(256+256)×2 B) | 27b-maxctx-f16 banner | quotable ("hybrid KV 64 KiB/tok vs 260 assumed") | 16·4·512·2 = 65,536 B = 64 KiB |
| 82 | four times; a quarter | 260 / 64 | INFERRED | rows 78, 81 | quotable | 4.06; 64/260 = 0.246 |
| 83 | about 240K | corrected f16 limit by the same arithmetic | INFERRED | 27b-maxctx-f16 banner "real max ≈240K (f16)" | new | read |
| 84 | 200K | window loaded with f16 KV | MEASURED | 27b-maxctx-f16 banner | quotable | read |
| 85 | 31 s | load time at 200K | MEASURED | 27b-maxctx-f16 banner | quotable | read |
| 86 | 29.0 GiB | the unsampled VRAM figure (printed only as unsampled) | none (no sample) | 27b-maxctx-f16 banner, CORRECTED 2026-11-23 | quotable as unsampled counter-example only | read; printed only as "was not" measured |
| 87 | 133K | prompt size of the July coding test (~132.9k) | MEASURED | hardest-tasks report header "every one at the identical ~132.9k-token prompt" | quotable | 132.9 → 133 |
| 88 | 14 | configurations of that campaign | MEASURED | hardest-tasks header "14 cells × 5 tasks × 3 reps" | quotable | read |
| 89 | 31.9 GiB | card total in GiB (alt text of F4) | INFERRED (unit conversion) | 32,624 / 1024 | — | 31.86 |
| 90 | 29.1, 29.8, 30.7, 26.8, 29.5, 26.4 (GiB) | F4 peak VRAM of the six budget-4,096 configurations (29,809; 30,536; 31,415; 27,466; 30,214; 27,081 MiB ÷ 1024) | MEASURED (unit-converted) | `campaigns/quality/2026-07-14-0000-hardest-tasks-27b-vs-35b/results/summary.md` §Per-cell aggregates, column `peak VRAM`, rows `un-d128-f16-rb4096`, `xl-d128-f16-rb4096`, `q5-d128-f16-rb4096`, `q5-d128-q8-rb4096`, `q6-d128-q8-rb4096`, `a3b-d128-f16-rb4096` | quotable (range 27081–31918 in §Health) | F4 expect ok; `img/values.md` |
| 91 | 1.8, 1.9, 2.8, 1.7, 1.7, 1.5 (GiB) | F4 peak GTT of the same six (1,825; 1,902; 2,829; 1,776; 1,776; 1,551 MiB ÷ 1024) | MEASURED (unit-converted) | same table, column `peak GTT` | quotable | F4 expect ok |
| 92 | 1.5 to 2.8 GiB; 1.5 GiB; 2.8 GiB | GTT range over all 14 configurations, 1,551–2,841 MiB | MEASURED | hardest-tasks §Health "Peak GTT: 1551–2841 MiB" | quotable | 1551/1024 = 1.51; 2841/1024 = 2.77 |
| 93 | 5.4 GiB (F4 title); about 5 GiB (prose) | VRAM to spare for the 35B-A3B cell in the digest's boot; the earlier boot of that cell peaked at 27,764 MiB, 4.75 GiB to spare, so the prose rounds to "about 5" | INFERRED (report prints 5.4 GiB of headroom) | hardest-tasks §Health; (32,624 − 27,081) / 1024; `results/vram.jsonl` row `a3b-d128-f16-rb4096` (first load) | quotable | 5.41; (32,624 − 27,764) / 1024 = 4.75 |
| 94 | 35B | model size name (35B-A3B) | identifier | — | — | — |
| 95 | 163,840 | window of the July coding test | MEASURED | hardest-tasks header "ctx 163840" | quotable | read |
| 96 | about 98% | peak share of the card for `q5-d128-f16-rb16384` (Q5_K_M, f16 KV, thinking budget 16,384, not drawn in F4; report 97.8%; an earlier load row 32,037 = 98.2%, see notes.md); the text adds its 2.8 GiB of GTT (row 92) and "no margin" (report: "the fit is real, but it has no margin") | MEASURED | hardest-tasks §Health "31918 MiB (97.8% of 32624)", "highest-GTT cell (2841 MiB)" | quotable (spill cause OPEN, stated) | 31918/32624 = 97.8%; 2841/1024 = 2.77 |
| 97 | 15.0 | `--weights-gib` example argument (code) | code | illustrative argument; 27B Q4_K_S weights 15.01 GiB in 27b-maxctx-f16 Legend | — | read |
| 98 | 1 (`--interval 1`) | sampler interval argument (code) | code | `stack/gpu/vram_sampler.py` usage line | — | read |
| 99 | 30,343 MiB | VRAM llama-swap held while hipfire loaded; the report prints "30,343 of 32,624 MB", where 32,624 is the driver's MiB total, so the article uses MiB throughout (reader issue 15) | MEASURED per doc (no row cited) | hipfire §5.3 | quotable as the doc's statement | read |
| 100 | 7 of 19 | draft-free hipfire boots that faulted | MEASURED | hipfire §4.1 table | new | read |
| 101 | Ten minutes | /health still ok ten minutes after the fault | MEASURED | hipfire §4.1 "Ten minutes later /health still returns" | new | read |
| 102 | Seven minutes | first launch 14:06 to stop 14:13 | INFERRED | Sly MXFP4 drafter report header and §FAILED / interrupted rows | new | 14:13 − 14:06 |
| 103 | 57 | requests in the MXFP4 fault tally (1 fault) | MEASURED | Sly MXFP4 drafter report §FAILED / interrupted rows "1 fault in 57 requests, 1 of 3 serving boots" | new | read |
| 104 | 1.6.0 | Sly image of the October 22 campaign (identifier) | MEASURED | Sly MXFP4 drafter report header | — | read |
| 105 | four local agent sessions; two cloud sessions | excluded sessions in the free-local-model article | MEASURED per article | S6.2 How I measured "four local sessions are excluded … The two Haiku sessions paired with them are excluded" | — | read |
| 106 | 14 (tasks); 8,192 | one of 14 tasks ran to the 8,192-token cap | MEASURED | `docs/findings/quality/2026-07-13-1138-27b-quality-tuning.md` Consequences finding 3 "1/14 tasks thinks to the 8192 cap" | quotable | read |
| 107 | Three configurations | the three uncapped MTP-on B4 cells | MEASURED | quality tuning Consequences finding 3 | quotable | read |
| 108 | Three days later | 2026-07-13 campaign → 2026-07-16 correction | INFERRED (dates) | quality tuning meta "CORRECTED 2026-07-16"; mtp-sampler-tax 2026-07-16 | quotable | 16 − 13 |
| 109 | 258 tok/s; 258 | hipfire vendor headline | CLAIMED | hipfire §10 | new | read |
| 110 | 55K | depth past which hipfire speculation on real prose lost to plain decoding | MEASURED | hipfire §10 | new | read |
| 111 | 2026-11-27 | promotion date of Sly 1.14.1 and Radiance 2.3.0 | committed log | `stack/serve/vllm/UPGRADES.md`, `stack/serve/radiance/UPGRADES.md` 2026-11-27 entries | settled | read at HEAD |
| 112 | 7.13 | older ROCm also installed | queried | `ls /opt/rocm` core-7.13 | — | queried |
| 113 | 12.0.1 | `HSA_OVERRIDE_GFX_VERSION` value | box fact | `CLAUDE.md` fixpoints | — | read |
| 114 | 1, 2, 7, 13 to 19; 14, 16, 17, 15, 18 | repository iron-rule numbers | — | `CLAUDE.md` Iron rules | — | read |
| 115 | 3.2, 3.6, 4.1, 5.3, §9b, §10, §2c, §2d, §5 | section numbers of the cited reports | — | the reports' headings | — | read |
| 116 | 17 (finding 17) | finding number in the radiance evaluation | — | radiance evaluation, Findings item 17 | — | read |
| 117 | 3 (finding 3) | finding number in the quality-tuning report | — | quality tuning Consequences item 3 | — | read |
| 118 | 2026-07-10 | tuning-optimum report date (build named b1295) | — | `docs/findings/llamacpp/2026-07-10-1810-rdna4-r9700-tuning-optimum.md` | quotable | read |
| 119 | 2026-07-11 | sweep and combo report date (build named b9950) | — | `docs/findings/llamacpp/2026-07-11-1833-sweep-35b-rocm-vs-vulkan.md`, `docs/findings/llamacpp/2026-07-11-1844-campaign-combo35b.md`; CANDIDATES errata "ROCm build dir b9949-rocm labelled b1295 in one doc and b9950 in two others" | quotable | read |
| 120 | 2026-07-12 | maxctx report (empty build field; 260 vs 64 KiB; same-day correction) | — | `docs/findings/llamacpp/2026-07-12-0006-27b-maxctx-f16.md` | quotable | read |
| 121 | 2026-07-13 | quality-tuning campaign (runaway guess) | — | `docs/findings/quality/2026-07-13-1138-27b-quality-tuning.md` | quotable | read |
| 122 | 2026-07-16 | first correction of the runaway explanation | — | quality tuning "CORRECTED 2026-07-16" | quotable | read |
| 123 | 2026-09-10 | hipfire evaluation date | — | hipfire final analysis header | quotable | read |
| 124 | 2026-09-12 | window-budgets report date | — | `docs/findings/vllm/2026-09-12-1535-vllm-window-budgets-and-rocm-knobs.md` | quotable | read |
| 125 | 2026-10-07 | ROCm 10.1 audit date | — | `docs/findings/rocm-driver/2026-10-07-0749-rocm-10.1-vs-10.0-7.13.md` | new | read |
| 126 | 2026-10-22 | Sly MXFP4 drafter campaign (aborted boot, growing conversation) | — | `docs/findings/vllm/2026-10-22-1406-vllm-sly-mxfp4-dflash.md` | quotable | read |
| 127 | 2026-11-23 | review that marked the 29.0 GiB unsampled and narrowed the runaway finding | — | maxctx banner and quality tuning "CORRECTED 2026-11-23" | quotable | read |
| 128 | 140K | rule 13's pessimistic Q5_K_M f16 bound | rule text | `CLAUDE.md` iron rule 13 "up to ctx ~140000" | — | read |
| 129 | 16a86728, 2e19c657, cfed0f8f | model revisions (identifiers) | — | `docs/guides/vllm/versions.md`; S5.4 and S6.2 setup tables | — | read |
| 130 | 0 (`{"status":"ok"}` has none); 98K in the Sources line | as rows 48 and 101 | — | — | — | — |
| 131 | 2 (two later checks; two models; two campaigns) | counts in words or digits in the story | MEASURED / code | gen_campaign residency + drift checks; hardest-tasks: 27B and 35B-A3B; MXFP4 tally "across both campaigns" | — | read |
| 132 | 1 (one fault) | the fault in the MXFP4 tally | MEASURED | Sly MXFP4 drafter report §FAILED / interrupted rows | new | read |
| 133 | 4, 5, 9, 10 and 13 to 19 in Appendix A/Sources prose | rule and section counts | — | `CLAUDE.md` | — | read |
| 134 | 6 (six configurations) | configurations drawn in F4 | — | figures.json F4 x.values | — | read |
| 135 | 14 s; 90 s | rounded forms in F3's title and the post: 14.27 and 90.51 s | MEASURED (rounded) | rows 70 and 72 | new | 14.27 → 14; 90.51 → 90 |
| 136 | 4,096 | thinking budget of the six configurations in F4 (rb4096) | MEASURED (config) | hardest-tasks `summary.md` per-cell table, column `budget` | — | read |
| 137 | 131,041 | rep-1 context of turn 9 (F3 footer) | MEASURED | `campaigns/perf/2026-10-22-1406-vllm-sly-mxfp4-dflash/results/results.jsonl` kind=turn turn=8 rep 1 | new | rows read |
| 138 | 22 October 2026 | date of the Sly MXFP4 drafter campaign (F3 footer) | — | Sly MXFP4 drafter report header | — | read |
| 139 | 2048, 4096 (`-ub 2048 -b 4096`) | llama.cpp batch flags of the July coding test (F4 footer) | MEASURED (config) | hardest-tasks report header | — | read |
| 140 | 135,692 | rep-1 cold prompt tokens (F3 footer: "cold: 135,691 and 135,692 tokens") | MEASURED | same rows | — | rows read; F3 footer |

| 141 | 32,511 MiB; 113 MiB | peak VRAM and minimum free VRAM of the Ornith 1.5 **speed probe** on native Radiance 1.16.0 (the free-local-model article's model; its 67 task sessions peaked at 32,059 to 32,531 MiB, a different set of runs); "not desktop-safe as measured" | MEASURED | `campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly/results/gpu_peaks.json` run `2026-11-04-1730-ornith15-w4a8-radiance/ornith15-w4a8`: `peak_vram_mib` 32511, `vram_total_mib` 32624 (32,624 − 32,511 = 113), 122 samples, not quarantined; quoted in `docs/guides/vllm/versions.md` row "radiance (native `.rad`), Ornith 1.5" and `docs/findings/radiance/2026-11-04-1746-ornith15-radiance-vs-sly-35b-27b.md` §summary table and finding 6 | new (fact-check MISSING 4; re-check issue 1) | row read; subtraction recomputed |
| 142 | 405 | HTTP status a POST to llama-swap's `/unload` returns | code comment | `stack/gpu/gpu_exclusive.sh` step 1 comment "/unload is GET — POST returns 405, and `curl -sf` swallows it silently" | — | read at HEAD |
| 143 | 26,000 MiB | the script's default free-VRAM floor (same value as row 32, printed in prose) | code | `stack/gpu/gpu_exclusive.sh` `REQUIRED_FREE_MIB="${1:-26000}"` | — | read |
| 144 | a minute | the wait loop of `gpu_exclusive.sh` (`W -lt 60`), in prose after Figure 2 was cut | code | same as row 31 | — | read |
| 145 | `b1295`; `b9950` | the two release numbers under which the `b9949-rocm` directory appears (identifiers) | — | `2026-07-10-1810-rdna4-r9700-tuning-optimum.md` lines 32, 44, 47, 75 ("ROCm/HIP (b1295)"); `2026-07-11-1833-sweep-35b-rocm-vs-vulkan.md` line 11 and `2026-07-11-1844-campaign-combo35b.md` line 11 ("b9950-961e4b26a — ROCm … builds/b9949-rocm/bin/") | quotable | read; CANDIDATES errata "labelled b1295 in one doc and b9950 in two others" |
| 146 | about 8 tok/s | the July ROCm build's prefill in the serving-substrate run (steady 8.06 to 8.23 tok/s), the 27B article's dead end. The substrate report labels that build "b9950" (lines 13, 73, 121) and never names the `b9949-rocm` directory; its identity with the directory of the naming story is INFERRED from the shared label and week, so the stack table says "labelled b9950, the same label as one of the two in the naming story" | MEASURED (rate); INFERRED (identity with `b9949-rocm`) | `docs/findings/llamacpp/2026-07-13-0733-27b-serving-substrate.md` §Results row "ROCm/HIP b9950 … ~8.1 tok/s"; S4.0 article "about 8 tok/s" | new (fact-check issue 1; re-check issue 2) | read |
| 147 | 10.1 (RUNPATH table, system row) | the installed stack's version, the contrast row of the table | queried; MEASURED per the audit | `/opt/rocm/core` → 10.1.0; `2026-10-07-0749-rocm-10.1-vs-10.0-7.13.md` | — | queried + read |
| 148 | ±27%; ±3% | repeatability of deep-context prefill at 73K against the shallower depths (report: "repeats to only ±27%, against ±3% at shallower depths") | MEASURED (report's spread) | hipfire §3.1 blockquote after the prefill table | new (fact-check MISSING 1) | read |
| 149 | five (medians of five runs) | the statistic behind the depth-table and F2 values | — | hipfire §3.1 "median of five runs"; catalog caveats "prefill and decode medians of five" | new | read |
| 150 | 1.9 times; 16.2; 30.4 | run-to-run decode spread with speculation off (16.2, 16.2, 30.4 tok/s), cause the card's power management | MEASURED | hipfire §4.3 | new (fact-check MISSING 2) | 30.4 / 16.2 = 1.88 → the report's 1.9× |
| 151 | 15,611; all but 15 | tokens of an appended turn and the reused prefix on hipfire's single-conversation cache (15,596 of 15,611 reused) | MEASURED | hipfire §9b "Appending turns reuse the whole prior conversation (15 596 of 15 611 tokens)" | new (fact-check MISSING 5) | 15,611 − 15,596 = 15 |
| 152 | under 3 s; 33 to 35 s | cost of the appended turn (0.4 to 2.4 s) against a cold turn | MEASURED | hipfire §9b "cost 0.4–2.4 s against a 33–35 s cold turn" | new | 2.4 < 3 |
| 153 | 260.5; 108.7; 37K; 55K | hipfire default prefill at the two middle depths of the ladder (F2 prints all four) | MEASURED | hipfire §3.1 table, row "default" | new | F2 expect ok; `img/values.md` |
| 154 | 0.7 GiB | the largest difference between an earlier boot's peak VRAM and the digest's boot across the six F4 configurations (xl: 31,224 − 30,536 = 688 MiB; un 513; q5-q8 673; q6 674; a3b 683; q5-f16-rb4096 has one boot only) | INFERRED | `campaigns/quality/2026-07-14-0000-hardest-tasks-27b-vs-35b/results/vram.jsonl` load rows | new (fact-check issue 6) | 688 / 1024 = 0.67 → 0.7; max over all 21 rows 32,037 < 32,624 |
| 155 | five of the six | F4 configurations with an earlier boot in `vram.jsonl` | counted | same file: two load rows each for un, xl, q5-q8, q6, a3b; one for q5-f16-rb4096 | new | rows counted |
| 156 | 2.x (Radiance) | the Radiance major line that refuses the fp8 KV cache and flags ("2.x refuses fp8", "2.x refuses flags") | committed note | `docs/guides/vllm/versions.md` lead row at HEAD | new (fact-check MISSING 3) | read at HEAD |
| 157 | three serving boots; a smoke boot | the boots in the MXFP4 fault tally ("1 fault in 57 requests, 1 of 3 serving boots", "plus the smoke boot") | MEASURED | Sly MXFP4 drafter report §FAILED / interrupted rows | new (fact-check issue 3) | read |
| 158 | 4.3, 9b (section numbers) | hipfire report sections newly cited | — | hipfire report headings | — | read |
| 159 | b11448 (in the stack table's article column) | the November fidelity reference of the 27B article ran on llama.cpp b11448 | MEASURED per article | S4.0 article How I measured, row "November, fidelity" | new (fact-check issue 8) | read |

Figures: every value printed in F2, F3 and F4 is listed with its rows, statistic and expect result in `img/values.md`
(generated by `bench/core/figures.py`), inputs hashed in `img/sources.json`.
