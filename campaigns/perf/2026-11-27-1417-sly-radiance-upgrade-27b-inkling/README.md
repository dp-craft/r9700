# Sly 1.9.1->1.14.1 and Radiance 1.17.0->2.3.0: RedHat 27B, IQ4R-L-V4 27B, Inkling-2-Mini on both engines (speed vs depth, n=2, growing conversation) (R9700, 2026-11-27-1417)

Scaffolded by `bench/core/gen_campaign.py` (multi-engine throughput, G1). The executable driver is
**`run.sh`** in this folder: resumable (per-cell markers in `tmp/done/`), one engine at a time, in the
server order below. Fill in the prose (goal, decisions, out of scope).

## Servers (run order)
| server | engine | arm | pass | weights · runtime | served | ctx/np/kv | spec | floor/ws MiB | cells |
|---|---|---|---|---|---|---|---|---|---|
| rh191 | vllm | rh191 | A | profile `sly-redhat/redhat-mxfp4-dflash` · `ghcr.io/slybase/vllm-sly-radiance:1.9.1-rocm10.1` | `qwen38-27b-redhat-mxfp4-dflash` | 260000/2/fp8 | on | 30000/15186 | 9 |
| rh1141 | vllm | rh1141 | A | profile `sly-redhat/redhat-mxfp4-dflash` · `ghcr.io/slybase/vllm-sly-radiance:1.14.1-rocm10.1` | `qwen38-27b-redhat-mxfp4-dflash` | 260000/2/fp8 | on | 30000/15186 | 9 |
| inksly | vllm | inksly | A | profile `sly-inkling/inkling2-mini-dflash2-cap` · `ghcr.io/slybase/vllm-sly-radiance:1.14.1-rocm10.1` | `inkling2-mini-dflash2` | 200000/2/fp8 | on | 30000/17000 | 9 |
| iq4r117 | radiance | iq4r117 | A | `qwen3.8-27b-iq4r-l-v4.rad` · `stilldeadcode/radiance:1.17.0` · k=7 | `qwen38-27b-iq4r-l-v4` | 260000/2/fp8 | on | 30000/17834 | 9 |
| iq4r230 | radiance | iq4r230 | A | `qwen3.8-27b-iq4r-l-v4.rad` · `stilldeadcode/radiance:2.3.0` · k=7 | `qwen38-27b-iq4r-l-v4` | 260000/2/i8 | on | 30000/17834 | 9 |
| inkrad | radiance | inkrad | A | `inkling-2-mini-iq4r-v4.rad` · `stilldeadcode/radiance:2.3.0` · k=7 | `inkling2-mini-iq4r` | 200000/2/i8 | on | 30000/15500 | 9 |

Sampling (every request, explicit): `{"temperature":1.0,"top_p":0.95,"top_k":20,"min_p":0,"presence_penalty":0,"frequency_penalty":0,"seed":1234}` plus
`repetition_penalty 1.0` under each server's own key (llama.cpp `repeat_penalty`,
vLLM `repetition_penalty`, radiance: only if the server sets `rep_penalty_key`). API `chat`,
max_tokens 1024, prefix `unique`, first-probe warm-up 2.
Every row carries `--tag arm,depth,n,tg,workload,pass,tier,cell,rep_key,residency` (conversation rows: no depth).

> ⚠️ **Radiance (iq4r117, iq4r230, inkrad): penalty UNVERIFIED until the smoke confirms radiance's key: no repetition penalty is sent, so the engine's own default applies.** Its rows carry `rep_key=UNVERIFIED`; do not compare a repetition-sensitive number against the other engines until the smoke settles it.

**Min-gen gate:** a probe cell needs every request to generate >= 900 tokens; conversation turns are not gated (`conversation.min_gen` unset = 0).
A short cell writes no rows and no done marker: run.sh stops it as **INCOMPLETE** with its `n_short` in
`results/failures.txt` and does not retry it (the seeds are deterministic, a rerun repeats the same short replies);
`RETRY_INCOMPLETE=1 ONLY='<slug>'` reruns it deliberately.

## Cells (first server shown; every server gets the same shape, depth/np permitting)
- `rh191-smoke-d8000` (smoke, n=1, reps 1, codereview-8000.txt)
- `rh191-smoke-conv` (smoke, n=1, reps 1, conversation to 10000)
- `rh191-d8000-n1` (ladder, n=1, reps 3, codereview-8000.txt)
- `rh191-d32000-n1` (ladder, n=1, reps 5, codereview-32000.txt)
- `rh191-d32000-n2` (conc, n=2, reps 3, codereview-32000.txt)
- `rh191-d100000-n1` (ladder, n=1, reps 5, codereview-100000.txt)
- `rh191-d200000-n1` (ladder, n=1, reps 5, codereview-200000.txt)
- `rh191-sentinel-d32000` (sentinel, n=1, reps 1, codereview-32000.txt)
- `rh191-conv` (conv, n=1, reps 1, conversation to 205000)

## Run
```bash
bash campaigns/perf/2026-11-27-1417-sly-radiance-upgrade-27b-inkling/run.sh                                     # resume: same command
RUN_TAG=smoke-1 ONLY='*-smoke-*' bash campaigns/perf/2026-11-27-1417-sly-radiance-upgrade-27b-inkling/run.sh    # smoke (opt-in cells), isolated in tmp/runs/smoke-1/
ONLY='q4kxl-*' REPS=1 bash campaigns/perf/2026-11-27-1417-sly-radiance-upgrade-27b-inkling/run.sh               # one server, quick pass
```
**Requires** `bench/perf/engine-bench/run.sh --capabilities` to list `SAMPLING`, `MIN_GEN`, `TAGS`, `SPEC_ROWS`, `STATUS_OUT` (preflight refuses otherwise).
Fixtures pin (`pins.fixtures_sha256`, optional): `sha256sum` output for bare file names, checked from bench/workloads/tmp/: build it with `(cd bench/workloads/tmp && sha256sum codereview-8000.txt ...) > inputs/fixtures.sha256`.

## Per server, run.sh does
power snapshot → `gpu_exclusive.sh <floor>` → boot gate (port free AND free VRAM ≥ floor) → VRAM sampler
across the boot → `serve_<engine>.sh` print + start → `boot_diag.py record` (`results/boots.jsonl`) →
identity gate (`/v1/models` = served name; state-dir cmdline names the pinned image/build + model) →
residency vs the expected working set (stamped on every row as `residency=ok|low|unknown`) → cells under a
Memory-Fault watcher (a fault aborts the run and moves the cell's rows to `results/quarantine.jsonl`) → stop by
pidfile/container + port-free + VRAM-idle verify → power snapshot; then the drift check (sentinel vs ladder).
Cell order per boot: smoke (opt-in) → ladder ascending (n=N right after its depth) → sentinel → conversation.

## Layout
- `results/` (committed): `results.jsonl`, `boots.jsonl`, `drift.jsonl`, `residency.jsonl`, `quarantine.jsonl`, `meta.txt`, `failures.txt`,
  `server-<slug>.txt`, `models-<slug>.json`, `residency-<slug>.txt`, `power-<slug>.txt`, `charts/`, `appendix.md`.
- `tmp/` (git-ignored raw): `done/` markers, per-probe `<stamp>-engine-<cell>/` dirs, boot logs/CSVs, stop records.

## Write-up
**benchmark-results** skill → `docs/findings/<topic>/2026-11-27-1417-sly-radiance-upgrade-27b-inkling.md` with `campaign: campaigns/perf/2026-11-27-1417-sly-radiance-upgrade-27b-inkling` in its meta block.
