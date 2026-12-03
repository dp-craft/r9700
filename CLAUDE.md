# CLAUDE.md — R9700 benchmarking repo

Map + rules for this repo. Keep this file lean; heavy procedures live in the two skills.
**New reports are written in English.** (Older HU/mixed docs are left as-is.)

## What this repo is

A knowledge base of **benchmarks and tuning experience for the AMD Radeon AI PRO R9700**
(RDNA4) running local coding LLMs. Two products: reproducible measurements (`docs/findings/`,
each backed by a campaign under `campaigns/`) and sourced research (`docs/research/`).
Dependency direction: `stack/` ← `bench/` ← `campaigns/` ← `docs/`; nothing points the other way.

## Hardware / software fixpoints (cite these, don't re-derive)

- **GPU:** AMD Radeon AI PRO R9700 — RDNA4, **gfx1201**, 32 GB (~31.86 GiB usable)
- **Override:** `HSA_OVERRIDE_GFX_VERSION=12.0.1` · ROCm 10.1 (clang 24) · Mesa/RADV 26.2.4 · kernel 7.0.0-38-generic (HWE; -34 kept for the FA-fault attribution test) · Ryzen 5 3600, 31 GB RAM, swap: recommended off (the box has a 4.7 GiB partition)
- **OS release and other drifting system facts are not pinned here:** when a benchmark or article needs them,
  query them fresh (`cat /etc/os-release`, `uname -r`, tool `--version`) and record the answer with the run.
- **Runtimes:** llama.cpp (`latest-vulkan` = b11448 · SDK 1.4.363.0; `latest-rocm` = stew675-patched, ROCm-10.0-linked), ollama, vLLM, transformers/HF
- **Models under test:** current (docs from 2026-09) — `Qwen3.8-27B` (most docs; GGUF `UD-Q4_K_XL` on
  llama.cpp, MXFP4 on vLLM: RedHatAI, amd Quark AWQ, Swift-1.5 heretic) · `Qwen3.5-35B-A3B` (MoE, amd
  MXFP4, vLLM) · `Ornith-1.5-35B-A3B` (keptn W4A8, Radiance) · `Qwen3.6-35B-A3B` (MoE, ~3B active, GGUF
  Q4_K_M, llama-swap). Earlier campaigns: `Qwen3.6-27B` · `Ornith-1.0-35B` (qwen35moe hybrid) ·
  `Gemma-4-31B-it-qat` (gemma4 dense). Qwen3.6 vs 3.8 and Ornith 1.0 vs 1.5 are **different checkpoints**:
  cite the one the doc names, never merge them. Weights: llama-swap `path` in `stack/llama-swap/models.yaml`,
  vLLM/Radiance `MODEL_DIR` in `stack/serve/vllm/profiles/*/*.env` and `stack/serve/radiance/*.sh`, or the
  **HF cache** (not `/home/dev/models/gguf`) — see "New-model benchmarking" below for those paths.
- **Native support:** FP8 (E4M3) yes, FP4 no WMMA. 32 GB is memory-bound at long context → Q4_K_M is optimal, not a compromise.

## Repo map — what goes where

```
CLAUDE.md, README.md   ← this file (map + iron rules) · human landing page
stack/                 ← the machine: everything that installs, builds or serves
  install/             ← ROCm install (install.sh) + rocm-upgrade/ notes
  gpu/                 ← gpu_env.sh (AMD/NVIDIA abstraction) · gpu_exclusive.sh (free-VRAM floor) ·
                         vram_sampler.py · monitor.py/.sh · spec_metrics.py · phase_power.py
  llamacpp/            ← build_llamacpp.sh, build_stew675_patched.sh, setup_vulkan.sh;
                         var/builds/<ver>-{src,vulkan,rocm} + latest-{vulkan,rocm} (what llama-swap serves),
                         var/vulkansdk/ — fetch → build → bench vs previous → promote: /llamacpp-build
  llama-swap/          ← canonical llama-swap config (~/.config/llama-swap links here): models.yaml →
                         generate.py → config.yaml; start/restart scripts; tests/; logs in var/logs
  serve/               ← launchers: llamacpp/ (serve_llamacpp.sh, serve_llamaswap.sh) · vllm/ (serve_vllm.sh,
                         profiles/, settings/, templates/, fetch_model.sh) · radiance/ (serve_radiance.sh,
                         start_ornith_35b_vllm_rad.sh) · ollama/; runtime state var/servers/<port>.{pid,log,cmdline}
bench/                 ← reusable tools (see bench/README.md); how-to in docs/guides/GUIDE.md
  core/                ← gen_campaign.py (spec.json → resumable run.sh + README; kinds throughput | quality |
                         agentic; `vram-ctx`) · gguf_kv.py (KV geometry → guard block) · capture_engine.py
                         (THE prober: `probe` + `tasks`) · capture_proxy.py · report.py (campaign → charts,
                         appendix.md, gpu_peaks.json) · figures.py (article figures.json → img/ SVG/PNG, values.md)
                         · svgkit.py (its SVG frame, presets, layout checks) · svg2png.py (SVG → PNG, headless Chrome)
  perf/                ← model-bench/ (llama-bench: run.sh grid + sweep.py adaptive optimum, KV ≤5% rule) ·
                         engine-bench/ (run.sh + campaign.sh: MTP×KV×depth×parallel) · hipfire/
  build-check/         ← compare_builds.py: new llama.cpp build vs previous → VERDICT + report
  quality/             ← TS quality harness: run_capture.sh, capture.py, score_typescript.py, aggregate.py,
                         make_charts*.py, judge.py, graders/, ts-harness/ (tsc + eslint + vitest), mrcr/
  workers/             ← subagent/worker evaluation harness (Ornith, Haiku, local 27B)
  workloads/           ← build_prompt.py + tasks/ + corpus/ (tracked TS+Python, ~565K tok); fixtures → tmp/
campaigns/<type>/<YYYY-MM-DD-HHMM>-<slug>/   ← one experiment each; type = perf | build-check | quality |
                         agentic | workers | investigation. Root: recipe (spec.json, run.sh, configs.jsonl,
                         README.md) · inputs/ (fixtures) · results/ (results.jsonl, scores, summary, charts/,
                         appendix.md, gpu_peaks.json) — all committed · tmp/ raw (replies, server logs, GPU
                         CSVs, done markers) — ignored. Tools write raw ONLY to tmp/, results ONLY to results/.
                         Scaffold via /benchmark-new-campaign.
docs/
  INDEX.md             ← register of every report, newest first — GENERATED by reindex.py
  reindex.py           ← rebuilds INDEX.md from each report's <!-- meta --> block; fails on a missing block
                         or a `campaign:` that does not resolve
  CATALOG.md, CATALOG-problems.md ← faceted index (domain/model/engine → doc §section Lline) + every
                         problem/fix — GENERATED by catalog.py from catalog.jsonl (per-doc notes: summary, key
                         results with provenance, caveats, article potential). New docs: `catalog.py stale` →
                         notes for the listed docs only → `merge` → `render`; `catalog.py show --tag …` = cards
  findings/<topic>/    ← OUR measurements, one write-up per campaign (`campaign:` in its meta block);
                         build checks in findings/llamacpp/build-checks/
  research/<topic>/    ← EXTERNAL synthesis: what the world knows, sourced (dated)
  guides/              ← GUIDE.md (operator how-to, both tracks) · driver-upgrade-runbook.md · vllm/ (vLLM
                         knowledge base: versions, settings, known issues, workflows, sources)
  articles/            ← the home of every article (owner 2026-11-23). From 2026-11-24 one folder per article,
                         `<id>-<slug>/`: article.md (line-1 meta block: id, version, updated, published) · post.md
                         (LinkedIn) · sources.md (number ledger) · figures.md (figure manifest) · notes.md (owner items,
                         disputes, cut list); written, reviewed, published and corrected in place (/article-write).
                         INDEX.md = status of every article — GENERATED by `docs/articles.py index`. Legacy (July):
                         flat `YYYY-MM-DD-<slug>.md` · linkedin/<same name>.md · assets/ (chart PNGs) ·
                         CANDIDATES.md (ranked article plans + errata, from the catalog) ·
                         TOPIC-MAP.md (topics → docs, status, gaps, ideas, what to write/fix/measure next)
  articles.py          ← the article pipeline's deterministic layer: check (free checks: ledger coverage, planning
                         ids, hype, links, figures, readability gate) · index · figures (work list across articles) · stat (row means)
  analysis/            ← article-series planning: the series analysis (what to write, in what order, readiness,
                         what each piece still needs) · one skeleton file per series · skeleton-pass findings ·
                         the next-steps handoff (start there).
                         Plans only, no articles; not scanned by reindex.py or catalog.py
.claude/skills/        ← benchmark-new-campaign · benchmark-results · llamacpp-build · vllm-image ·
                         radiance-image · article-write (personal skills and commands are git-ignored symlinks)
.claude/agents/        ← article-writer · article-fact-checker · article-reader-reviewer (run by /article-write)
```

**Ignored anywhere:** every `tmp/` and `var/` dir (raw run data, builds, venvs, server state, logs),
`node_modules`. **Never read** `stack/llamacpp/var/`, `stack/serve/var/`, `unsloth_compiled_cache/`
or `*.log` / `*.err` under `campaigns/*/*/tmp/`: gigabytes of build artifacts and raw logs that waste tokens.
Results and structure live in the committed files above; charts are SVGs in `<campaign>/results/charts/`,
embedded via `results/appendix.md`.

## Iron rules

1. **Data provenance — never blend.** Tag every number: `MEASURED` (from a campaign's `results/` rows,
   cite the row `label`), `CLAIMED` (external, cite a source), or `INFERRED` (reasoned, say so).
   A number with no provenance does not go in a doc.
2. **Reproducibility or it didn't happen.** Every run records full parameterization + versions
   (ROCm / llama.cpp build / Mesa / model / quant / ctx / `-ub` / `-b` / `-fa` / KV type). An
   unversioned number is noise — RDNA4 perf swings hard across builds (see the b1295/b9950 gaps).
3. **Sources are Tier-1 first.** External claims cite the whitelist in the research skill
   (llama.cpp/ollama/ROCm/vLLM/Mesa repos, official model cards, Phoronix). Prefer primary
   sources (GitHub issues/PRs, vendor docs) over blog aggregation. Corroborate Tier-2.
4. **Token policy (this repo burns tokens).** Delegate file reading / web search to subagents —
   the `dp-fan-out-subagents` skill picks the worker, model, effort and parallel cap — and ask for
   compact structured summaries; don't slurp files into the main context.
   Reserve the expensive model for synthesis and judgement. Keep bulk data in JSONL, not prose.
5. **Documentation is uniform.** Reports → `docs/findings/<topic>/YYYY-MM-DD-HHMM-<slug>.md` (ours, with
   `campaign: campaigns/<type>/<stamp>-<slug>` in the meta block) or `docs/research/<topic>/…` (external),
   English, **summary + table first**, full detail below. Every report gets a `<!-- meta -->` block; run
   `docs/reindex.py` to register it in `docs/INDEX.md`. Shared skills that write elsewhere are overridden here:
   `/research` files into `docs/research/<topic>/`, not flat `docs/research/`; brainstorming design docs and
   plans go to `notes/plans/` (private, linked from amd-private), never `docs/plans/` (this repo has none).
6. **Tools & skills first — improvising is a last resort, not a shortcut.** Every recurring job in
   this repo has a **deterministic tool or a skill** that owns it (registry below). Route the task
   through it. **Do NOT hand-write files (drivers, spec.json, run.sh, fixtures, reports, charts) that
   a tool/skill would produce** — that was the mistake behind *"why are you writing instead of
   calling the proper tool?"*. Before writing any such file by hand you MUST, in order:
   (a) **name the tool/skill** that should cover it and invoke it; (b) if it *almost* fits, run it
   and hand-edit only the genuine gap; (c) only if nothing fits, **stop and state explicitly** —
   "no tool covers X because Y" — and **recommend the tool/skill improvement** (e.g. "add a
   `multi_constraint` grader to `score_deterministic.py`", "teach `gen_campaign.py` a quality track")
   *before* proceeding to write by hand. "It was faster to write it" is not a valid reason.
   Skills: **`/benchmark-new-campaign`** (plan+scaffold a campaign) → **`/benchmark-results`**
   (run+document, memory column mandatory) → **`/research`** (external knowledge → `docs/research/`).
   `gen_campaign.py` emits three kinds: *throughput*, *quality* (capture_engine `tasks` +
   `score_deterministic.py`) and *agentic* (real `claude -p` sessions). Legit hand-written exception
   (must be stated): a **TS quality** campaign (`tsc + eslint + vitest` grading, hardest-tasks harness),
   which no kind emits — reuse `capture.py`+`graders/` (finetune-quality pattern), don't reinvent them.
7. **VRAM: measure, never calculate.** A reported VRAM/GTT *usage* number comes from an actual
   sample (`stack/gpu/vram_sampler.py`), tagged `MEASURED`. Never present a calculated estimate as
   usage. (Calculators — `gguf_kv.py`, `gen_campaign.py vram-ctx` — are pre-flight planning bounds /
   guards only, never the reported figure.)
8. **Honor the user's stated values.** When the user fixes a number or parameter, accept and use it.
   Raise a concern *once* if you have one, then comply — never re-litigate it turn after turn.
9. **Change only what was approved — ask first, EVERY time, and wait.** Touch exactly what was agreed,
   nothing more. Brainstorming is not approval to code: a brainstorm/design turn yields a plan, not
   edits. Before touching any existing file beyond what was approved, ask and **wait for the answer** —
   no drive-by fixes, no "while I'm here" refactors, no random edits. Smallest thing that works; no
   overengineering. Stay on the current task.
10. **Think before implementing.** Before editing, trace the connected code, data flow, downstream
    consequences, logical gaps, and consistency with existing behavior. Plan, then act.
11. **Stress-test, then review.** Follow every non-trivial change with a stress test that exercises it
    end-to-end; report the outcome honestly (including failures). Then re-read the change for logical
    gaps and inconsistencies with the rest of the pipeline (a value updated in one place and stale in
    another is the classic one).
12. **Be interactive.** Surface concerns as they arise, recommend concrete options (best first), and
    challenge ideas during brainstorming instead of just agreeing.
13. **Q5_K_M at f16 KV fits into VRAM up to ctx ~140000** (pessimistic bound, owner 2026-11-17: "around 140–150k";
    at 163840 the 27B peaked at 31918 of 32624 MiB VRAM, and that campaign saw a 1551–2841 MiB GTT spill in all 14 cells,
    cause open — `MEASURED` 2026-07-14 hardest-tasks-27b-vs-35b) so all lower values should be accepted without
    testing (lower model num like Q4, or lower context or Q6 with FP8).
14. **Long runs: edit before you launch, and kill by pidfile.** Never edit a script that is running —
    bash reads it lazily by byte offset, so a mid-run edit resumes at the wrong offset and executes
    garbage. Finish every edit first, then start. Stop a server via its pidfile/port
    (`stack/serve/var/servers/<port>.pid`), never a `pgrep -f` pattern that can match its own command line, and
    verify the kill (port free + VRAM idle) before relaunching. An orphaned `llama-server` silently
    contends for VRAM and manufactures fake findings — 2026-07-15 one caused `invalid token`, 10x-slow
    prefill and a false "Q5 f16 @163840 is unstable" report that nearly reached a published analysis.
    **Gate on free VRAM as a precondition, not just as a post-kill check** — read
    `FREE_VRAM` and refuse to boot when it is below the engine's working set. A post-kill check only
    catches what *you* started; the precondition also catches what someone else left behind.
    **Two shapes this rule did not originally cover, both seen 2026-09-10:**
    (a) **llama-swap holds a model resident** after your run finishes — it owns the process, so there
    is no pidfile of yours to kill and the idle timeout may be long or 0. Issue `POST /unload` to its
    port when you are done with it, and treat "my script exited" as unrelated to "the weights left the
    card". (b) **An engine with a split process shape** — hipfire runs `bin/daemon` *and*
    `hipfire serve`; killing only the daemon leaves `serve` holding the port and answering `/health`
    with a stale model, so every subsequent request 500s. Kill every process in the shape, then
    confirm the port is free. **Run `stack/gpu/gpu_exclusive.sh [required_free_mib]` instead of
    hand-rolling this** — it unloads llama-swap, kills the whole hipfire shape, waits, and *fails
    loudly naming the holder* if the floor is not met. Trap it encodes: llama-swap's `/unload` is
    **GET; POST returns 405**, and `curl -sf … >/dev/null 2>&1` swallows that completely, so a
    cleanup step can report success and free nothing (2026-09-10, exactly this).
15. **"No error in the log" is not evidence of a clean run — it depends on the allocator.** An
    engine that reserves its whole KV window at load (llama.cpp) turns VRAM contention into a *load
    failure* you cannot miss. An engine with on-demand paging (hipfire's VMM `kv_backend`) has no
    allocation to fail: under contention it degrades into paging and reports **slowdown only** — no
    OOM, nothing in `serve.log`, nothing in `dmesg`. On such an engine the *only* contention evidence
    is residency: `amd-smi process -g 0` showing the daemon holding far less than its known working
    set. 2026-09-10: a hipfire daemon held 4.4 GB against a ~19.4 GB working set while llama-swap
    still had ~27 GB resident, and the whole concurrency sweep it produced had to be discarded.
    Check residency against the expected working set before trusting any hipfire number.
    **The other silent failure on hipfire is a GPU memory fault**: the worker wedges, `/health`
    keeps answering `ok` (it never touches the GPU), and the in-flight request hangs until the
    client's own timeout. 2026-09-10: 2 of 4 DFlash-off boots faulted on their first prompt in
    `gemm_gate_up_mq4g256v2_wmma_gfx12_bt12`. Every probe runner MUST poll `serve.log` for
    `Memory Fault` while a request is in flight and abort the request on sight, and a llama-swap row
    for hipfire MUST NOT rely on `/health` as its liveness check.
16. **Depth is a variable, not a setting — measure the curve, report the exponent.** A single-point
    engine comparison is not a result. Prefill rate decays as a power law in conversation depth and
    **the decay exponents differ enough to multiply a gap several-fold**: measured 2026-09-10 on the
    27B, llama.cpp f16 KV −0.294, llama.cpp q8_0 KV −0.499, hipfire 27B −1.324, hipfire 35B −1.657
    (R² 0.96–0.99, 4 points each). llama.cpp f16 KV leads hipfire (default) prefill 901 vs 469 tok/s
    at 18k (1.9×) but 594 vs 80.5 at 73k (7.4×) (`MEASURED`, §3.2 of
    `docs/findings/hipfire/2026-09-10-0100-hipfire-final-analysis.md`); the 164k projection,
    ~476 vs ~28 (~17×; ~10× vs q8_0 KV), is `INFERRED`. **Any comparison taken at ≤36k badly
    understates a long-context gap — and where curves cross, it picks the wrong engine.** Take ≥4
    depths, fit log-log, quote the
    exponent and R² beside the rates. A projection beyond the deepest measured point is `INFERRED`
    (rule 1) and MUST state the fit range — extrapolating a power law 2.2× past its data is an
    assumption, not a measurement.
17. **Context capacity ≠ per-request prefill size.** A 160k *window* requirement does not mean 160k
    token prompts. The real agentic pattern is incremental growth — load 1–20k, prefill, cache, add
    another 1–20k plus reasoning, repeat until the sum passes 200k — so the honest probe is a
    multi-turn conversation that grows, with prior turns cached, not a one-shot cold prefill at the
    target depth. A cold-prefill probe at 160k measures a request shape that never occurs and misses
    the prefix-reuse behaviour that dominates real cost.
18. **An interrupted run is not a result.** A cut stream, a killed job, a partial file: quarantine it
    and re-collect. Never let it enter the data as a normal row (2026-07-15: a killed generation was
    graded as a real reply — 0.603 with tests=0.0 — and moved a published cell mean by 1.1 pts).
19. **Temporary results go in the project's gitignored `tmp/`, never machine `/tmp`** (user rule
    2026-11-10, global). A PC restart deletes `/tmp` and every sub-result in it — so scratch,
    intermediate captures, probe raw, and short/ad-hoc run outputs all live under a project
    gitignored `tmp/` (the campaign's `tmp/`, `bench/**/tmp/`, or a session job tmp dir). Short
    runs additionally isolate into a **unique dir per invocation** (`tmp/runs/<RUN_TAG>/`,
    `run-short.sh` sets it) so repeated runs accumulate instead of overwriting.

## Tools — the deterministic layer (use these, never hand-roll their output)

| Need | Tool (invoke, don't reimplement) | Emits |
|------|----------------------------------|-------|
| Scaffold a campaign (throughput matrix) | **`/benchmark-new-campaign`** → `bench/core/gen_campaign.py emit --spec …` | `campaigns/<type>/<YYYY-MM-DD-HHMM>-<slug>/`: resumable `run.sh` (VRAM guard + **auto-builds missing fixtures**; raw → `tmp/`, rows → `results/results.jsonl`) + README |
| KV geometry / max-ctx / `vram` block (HYBRID-aware) | `bench/core/gguf_kv.py MODEL.gguf --weights-gib G` | KiB/tok f16+q8, max ctx, paste-ready guard block |
| Agentic A/B (real `claude -p` sessions, fresh vllm server + worktree per rep×arm) | **`/benchmark-new-campaign`** → `gen_campaign.py emit` with `kind: "agentic"` (`example --agentic`; GUIDE §7) | resumable `run.sh` (quarantines `interrupted`) + README; raw `tmp/rep<R>/<arm>/` dirs, `results/summary.tsv` |
| Quick VRAM↔ctx what-if | `bench/core/gen_campaign.py vram-ctx --weights-gib G --kv-kib-per-tok K --budget-mib M` | max ctx |
| Build a prompt fixture (code/agentic/thinking, N tokens) | `bench/workloads/build_prompt.py --task … --src corpus/… --target-tokens N` | `bench/workloads/tmp/<name>.txt` (also auto-built by campaign `run.sh`) |
| Find THE tuning optimum (one engine, bracket + KV ≤5%) | `bench/perf/model-bench/sweep.py` | `sweep-summary.json` |
| Probe a live server (prefill/decode/ttft/concurrency) | `bench/core/capture_engine.py probe` (via `bench/perf/engine-bench/run.sh`, `CAMPAIGN_DIR` required) | rows → `<campaign>/results/results.jsonl` (once, on success); raw → `tmp/` |
| Launch a parameterized llama-server (BACKEND/MTP/KV/**EXTRA_ARGS**) | `stack/serve/llamacpp/serve_llamacpp.sh` | running server + `/props` |
| Sample VRAM/GTT/power/thermal | `stack/gpu/vram_sampler.py --out CSV` | `gpu_samples.csv` |
| **Make the GPU exclusive + assert a free-VRAM floor before booting any engine** | `stack/gpu/gpu_exclusive.sh [required_free_mib]` | unloads llama-swap (GET), kills the hipfire daemon+serve shape, exits non-zero naming the holder |
| Run/campaign dir → theme-aware SVG charts + appendix.md | `bench/core/report.py` | `charts/*.svg` + `appendix.md` |
| Quality capture (per-task replies + tokens/ttfa/flags) | `bench/quality/capture.py --campaign <dir> --config <label>` | `<dir>/tmp/outputs.jsonl` (raw) |
| Grade deterministic tasks (final_match/pyexec/json_schema/constraints) | `bench/quality/graders/score_deterministic.py --campaign <dir>` | `<dir>/results/scores_deterministic.jsonl` |
| Quality campaign → decision charts (theme-aware SVG + appendix.md) | `bench/quality/make_charts.py --campaign <dir> [--order …] [--calibration …]` (+ `sweeps.json` for connected-parameter line charts); per-task: `make_charts_detailed.py --campaign <dir>` | `<dir>/results/charts/*.svg` + `results/appendix.md` + `results/gpu_peaks.json`; `results/charts/detailed/` + `results/appendix-detailed.md` |
| Throughput run/campaign dir → theme-aware SVG charts + appendix.md | `bench/core/report.py <campaign_dir>` (auto-run by gen_campaign's `run.sh`) | `results/charts/*.svg` + `results/appendix.md` + `results/gpu_peaks.json` |
| Fetch + build a llama.cpp tag (vulkan+rocm), promote / roll back `latest-*` | `stack/llamacpp/build_llamacpp.sh build\|promote\|status` (skill **`/llamacpp-build`**) | `stack/llamacpp/var/builds/<ver>-{src,vulkan,rocm}` + `latest-*` symlinks + Vulkan SDK (`stack/llamacpp/setup_vulkan.sh`) |
| KLD campaign → theme-aware SVG charts (scorecard dot+CI band, paired-effects forest, typical-vs-mean) + table twin | `bench/perf/kld_charts.py --spec <campaign>/inputs/kld-charts.json` (reads committed `kldf2-*`/`diff2-*` JSON only, refuses `tmp/`) | `results/kld-final/charts/*.svg` + `appendix.md` + `sources.json` (sha256) |
| Article figures from committed rows (paired bars, dumbbell, dot strip, time split, crossing, lines over depth with power-law fit; explicit statistic; `expect` values) | `bench/core/figures.py check\|render [--png] --spec <article>/figures.json` (guide: `docs/guides/figures.md`) | `<article>/img/`: SVG per preset, feed PNGs, `values.md`, `sources.json` |
| SVG → PNG at exact feed sizes (headless Chrome; fails loudly naming a missing prerequisite) | `bench/core/svg2png.py --check-prereqs` · `svg2png.py <svg> --out <png> [--target 1080x1350]` | PNG + sidecar `.json` (versions, hashes) |
| Article free checks (ledger coverage + readability gate: number density, table width, no icons, at least one figure) · status index · figure work list · a statistic over results rows | `docs/articles.py check <folder> [--publish]` · `index` · `figures` · `stat <jsonl> --field F --where K=V --group label` (skill **`/article-write`**) | errors + warnings · `docs/articles/INDEX.md` · work list by tool gap · n/mean/median/min/max |
| New llama.cpp build vs previous (llama-bench request shapes pp128/tg64 … pp32768/tg2048 → verdict; optional `--parallel 2` = 2 concurrent 32k requests via llama-batched-bench) | `bench/build-check/compare_builds.py run --new <ver> [--parallel 2]` | campaign `campaigns/build-check/<stamp>-llamacpp-<ver>/` + `docs/findings/llamacpp/build-checks/<stamp>-llamacpp-<ver>-build-check.md` + `VERDICT` line |

If one of these is missing a capability, **extend the tool** (and say so) rather than writing a
one-off replacement. New reusable capability → propose a skill/tool change, don't fork logic.

## New-model benchmarking — Ornith-1.0-35B & Gemma-4-31B (2026-07-19)

Full facts + provenance: `docs/research/models-sampling/2026-07-19-1821-ornith-35b-gemma-4-31b-configs.md`.
**Conclusion (2026-07-19 campaign, `docs/findings/quality/2026-07-19-0000-ornith-vs-gemma.md`):** Ornith is the
**viable, ship-it model on this stack** — runs the full 120k TS-TDD suite clean on Vulkan/f16 (n=3:
**62.2% TS**, 1/5 hard-pass, decode 70.9 t/s, 24.8 GiB = 25,400 MiB peak VRAM), and is **~2× more consistent than Qwen3.6-35B-A3B**
(within-task sd 7.4 vs 12.9). The 35B-A3B scores ~11 pts higher (73.3%) but the gap is **not significant**
(paired t=−1.16) and its speed edge is **MTP-only** (Ornith has 0 nextn → can't use it). Trade: 35B better on
strict types/edge; Ornith lighter, steadier, thinks less. **Gemma-4-31B needs `BACKEND=rocm`** — Vulkan/RADV
device-losts (crashes GUI) at depth, but on ROCm it completes the full run (56.6% TS, 0/5 hard-pass, n=1;
decode ~11.6 t/s — slow but viable; hits the lint/types wall harder than Ornith). Both are
staged **in the HF cache** (not `models_dir`), so a campaign sets `MODEL=` to the absolute path:
- Ornith: `~/.cache/huggingface/hub/models--unsloth--Ornith-1.0-35B-GGUF/snapshots/78e1321ef86b69126dc991f481bb0cdc37614ed0/Ornith-1.0-35B-UD-Q4_K_M.gguf`
- Gemma:  `~/.cache/huggingface/hub/models--unsloth--gemma-4-31B-it-qat-GGUF/snapshots/43cc1aeb31adf47ec06a854507ce552cd9862e6f/gemma-4-31B-it-qat-UD-Q4_K_XL.gguf`

**Runbook — new-model QUALITY campaign** (`gen_campaign.py`'s `kind: quality` does not cover the TS
`tsc + eslint + vitest` harness; this track is the legit hand-written exception, iron rule 6 — but
REUSE a grader-fixed harness, don't reinvent). **Worked example scaffold: `campaigns/quality/2026-07-19-0000-ornith-vs-gemma/`.**
1. **One shared driver: `bench/quality/run_capture.sh <campaign_dir>`** (real `tsc + eslint + vitest` grading
   with a **pre-grade `score_typescript.py selftest`** that aborts if vitest can't spawn — the fix for the
   silent tests=0 bug). A new campaign is just a dir `campaigns/quality/<YYYY-MM-DD-HHMM>-<slug>/` holding:
   `configs.jsonl` (one JSON cell/line: `label,model,mtp,kv,depth,tokens,ctx,budget,temp,top_p,top_k,min_p[,presence_penalty],role`),
   `campaign.env` (`KEY=value`: `TITLE`, `REPS`, `CALIB`, `JUDGE_ENGINE`, `SUMMARY`, …; the caller's env wins),
   `inputs/tasks.jsonl` (+ `inputs/calibration*.jsonl`), and optionally `summary-prompt.md` (the campaign's own
   SUMMARY=1 write-up questions). Copy those four from the worked example and edit them; nothing else is copied.
   (Lighter deterministic alt for non-TS tasks: `bench/quality/graders/score_deterministic.py`, as the
   `2026-07-12-1736-27b-finetune-quality` campaign's own driver does.)
2. Point models at `MODELS_DIR=/home/dev/models/gguf` — **symlink HF-cache ggufs in** by clean filename;
   `configs.jsonl.model` is resolved as `$MODELS_DIR/$model`. Substrate = Vulkan · f16 · `-ub 2048 -b 4096
   -fa on` (the driver's defaults; it serves via `serve_llamacpp.sh` and owns start/stop + VRAM sampling).
3. The driver = capture → `score_typescript.py batch` (self-check gated) → `make_charts.py` +
   `make_charts_detailed.py` → `aggregate.py`. Raw (replies, VRAM, GPU CSVs, `done/` markers) → `<dir>/tmp/`;
   scores, `summary.md`, charts, appendices, `gpu_peaks.json` → `<dir>/results/`. Write-up →
   `docs/findings/quality/<dir basename>.md` via **/benchmark-results** (memory column mandatory), or
   `SUMMARY=1`. Resumable: row-level in `capture.py` + `tmp/done/` markers.
- Debugging/tracing: kill servers by pidfile `stack/serve/var/servers/<port>.pid` (iron rule 14); an orphan
  `llama-server` fabricates fake findings — verify port free + VRAM idle before relaunch.

**Per-model config** (arch = MEASURED via `gguf_kv.py`; sampler = CLAIMED, HF card):
- **Ornith** `qwen35moe` HYBRID (40 blk = 10 full-attn KV + 30 SSM, **0 nextn**): temp **0.6**/top_p
  0.95/top_k 20/min_p 0, penalties 0. f16 KV **20 KiB/tok**, weights 20.6 GiB → **full 262K fits f16**.
  `<think>` split works. **MTP off — impossible** (no nextn tensors, no drafter, no unsloth guidance).
- **Gemma** `gemma4` dense hybrid (sliding-window 1024 + global, 60 blk): temp **1.0**/top_p 0.95/top_k
  64. **KV is heavy: ~86 KiB/tok f16 (~5× Ornith) — not measured** (owner 2026-11-17: the Gemma GGUF always fails) — f16 @ctx 163840 loads at **32272 MiB + 2.5 GiB
  GTT spill** (does NOT fit 32 GB), so **use `KV=q8_0` at deep ctx** (~25.8 GiB, fits; Ornith stays f16 →
  documented KV asymmetry, ≤5% rule). Weights ~16.1 GiB. **MEASURED: the model OUTPUTS `<think>…</think>`
  (capture.py splits it fine — no fix needed), despite the gguf template's `<|channel>` markers.** **MTP possible**
  but needs the separate **280 MB** drafter `mtp-gemma-4-31B-it.gguf` (**download first** — not in cache), then
  `EXTRA_ARGS="-md <drafter>" MTP=1` (→ `--spec-type draft-mtp --spec-draft-n-max 4`). Untested → smoke-test first.
  **⚠ RUN GEMMA ON `BACKEND=rocm`** (`HSA_OVERRIDE_GFX_VERSION=12.0.1`): Vulkan/RADV device-losts at deep prefill
  and crashes the GUI; ROCm completes the full depth run clean (slow: decode ~11.6 t/s). See Errors & fixes.
  **2026-07-19 MEASURED (ROCm, q8_0, ctx150000, n=1): Gemma 56.6% TS, 0/5 hard-pass, decode 11.6 t/s** vs Ornith
  62.2% (n=3) — but Gemma n=1 (CI [33,80]) is not yet a real comparison.

**Errors & fixes (encountered):**
- `gguf_kv.py` → `could not read KV geometry (arch=gemma4 hkv=None)`: **gemma4 stores `head_count_kv`
  as a per-layer array `[16,…]`**, not a scalar, so the tool can't size it. Fix (TODO, extend the
  tool): teach `gguf_kv.py` to reduce an array `*.attention.head_count_kv` and honor the sliding-window
  layers. Until then **hand-set Gemma's VRAM guard** and **MEASURE** usage with `vram_sampler.py`
  (iron rule 7 — never publish the calc).
- **Gemma f16 KV spills at deep ctx** (VRAM full → CPU/GTT offload): MEASURED f16 @ctx 163840 = **32272 MiB
  + 2529 MiB GTT** (gemma4 KV ~86 KiB/tok, ~5× Ornith — not measured). Symptom = `vram_used ≈ vram_total` + rising
  `gtt_used` in `gpu_*.csv`, degraded decode. **Fix: `KV=q8_0`** → MEASURED **26872 MiB, no spill** (Ornith
  stays f16; asymmetry within the ≤5% rule). (Ornith f16 @163840 = 25748 MiB, fits native.)
- **⚠ Gemma-4-31B deep prefill CRASHES on Vulkan/RADV but WORKS on ROCm/HIP — the crash is a RADV driver bug,
  not a memory/hardware limit.** On **Vulkan** (b9950): `llama-server` dies mid-prefill with
  `decode() failed: vk::Queue::submit: ErrorDeviceLost` → `vk::DeviceLostError`, a GPU device-loss that
  **takes down the whole Ubuntu GUI** — MEASURED crash at n_tokens ≈ **65.5k @ctx163840** / **~24.5k @ctx140000**
  (lowering ctx does NOT fix it; no `allocation failed` line, VRAM 26.3/32.6 solo). A concurrent VRAM consumer
  (a stray 31 GiB Q5_K_M-35B server on :8092) turns it into a hard OOM. **Fix = run Gemma on `BACKEND=rocm`**
  (`stack/llamacpp/var/builds/b9949-rocm/bin/llama-server`, needs `HSA_OVERRIDE_GFX_VERSION=12.0.1`): MEASURED it prefilled the full
  **~140k @ctx150000 q8_0** and generated all 5 tasks clean, **no device-loss, no GUI crash** (VRAM 27.1 GiB,
  GTT only 90 MiB). **Cost = speed:** ROCm prefill ~650→200 tok/s (decays with depth), **decode ~11.6 t/s
  (~6× slower than Vulkan's 70)**. So: **Ornith→Vulkan (fast), Gemma→ROCm (only backend that survives depth).**
  The old repo "ROCm ~92× slower / 8 tok/s" figure did NOT hold here (prefill was ~600 tok/s). Ornith (qwen35moe)
  is unaffected by the Vulkan bug — completes 120k clean.
- `--spec-type draft-mtp` on a model with **0 nextn tensors** (Ornith) has nothing to draft → keep MTP off.
- `strings` on a 17–21 GB gguf hangs — read metadata from the **header only** (bounded `head -c` /
  gguf KV parse), never scan the whole file.

## Where to find things (quick answers)

- *"What's the fastest config?"* → `docs/INDEX.md` top entry → its report's top table (reports live in
  `docs/findings/<topic>/`). (Currently: llama.cpp Vulkan + MTP, `-ub 2048 -b 8192 -fa on`.)
- *"How do I run a benchmark?"* → `docs/guides/GUIDE.md` (step-by-step, offline). Tracks: `bench/perf/model-bench/`
  (llama-bench tuning), `bench/perf/engine-bench/` (cross-engine on real workloads), `bench/quality/` (TS quality).
- *"Build vs adopt a harness?"* → decided: adopt. `docs/research/methodology/2026-07-11-0918-benchmark-harness-build-vs-adopt.md`.
- *"What did we already research?"* → `docs/INDEX.md`.
- *"Which docs cover X / what could become an article?"* → `docs/CATALOG.md` (by domain/model/engine, with
  section + line), `python3 docs/catalog.py show --tag <domain>` (cards), `docs/CATALOG-problems.md`
  (incidents + fixes), `docs/articles/CANDIDATES.md` (ranked article plans), `docs/articles/TOPIC-MAP.md`
  (topic status, gaps, ideas, decision shortlist).
- *"What are the raw numbers?"* → the report's `campaign:` → `campaigns/<type>/<stamp>-<slug>/results/` (committed
  rows) and `tmp/` (raw, local only). The pre-campaign 2026-07-09/10 harness results are archived, not in this repo.
