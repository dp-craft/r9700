<!-- meta
date: 2026-11-27 14:17
takeaway: Short smoke comparison at owner-capped GPU clocks (n=1, one 8k request + one ~10k turn per arm). Sly 1.9.1 → 1.14.1 on RedHat MXFP4 is a speed tie (prefill +0.9/+2.3 %) with 2.4 GB less VRAM and no boot-time card-full transient (boot peak 32392 → 28118 MiB) — promoted. Radiance 1.17.0 → 2.3.0 on IQ4R-L-V4 ties at 8k but the ~10k turn prefilled 13.7 % slower (2.x forces i8 KV) — promoted for Inkling, the depth cost is OPEN. Inkling 2 Mini: Radiance 2.3.0 beats Sly 1.14.1 on every column (prefill 5408 vs 3319 tok/s, TTFT 1.73 vs 2.77 s, 22180 vs 27979 MiB); Sly only boots safely with a PyTorch allocator cap (the plain profile filled the card to 0 MiB free and crashed the desktop once). Decode deltas are acceptance-driven and not resolvable at n=1; no depth curve was run.
campaign: campaigns/perf/2026-11-27-1417-sly-radiance-upgrade-27b-inkling
-->

# Benchmark: Sly 1.9.1 → 1.14.1 and Radiance 1.17.0 → 2.3.0 on the 27B, and Inkling 2 Mini on both — R9700 (gfx1201)

- **Date:** 2026-11-27 14:17–18:05 · **Track:** engine-bench campaign (`gen_campaign.py`, throughput kind), smoke cells only (owner decision)
- **GPU/Host:** AMD Radeon AI PRO R9700 (gfx1201, 32624 MiB), kernel 7.0.0-38-generic, Mesa 26.2.6 (kisak), ROCm 10.1 in-image. **GPU clocks capped by the owner:** GFX max 2350 MHz, memory max 875 MHz (`amd-smi`, recorded in `tmp/clocks-*.txt`); the desktop shares the card.
- **Images (digests pinned in `spec.json`):** `ghcr.io/slybase/vllm-sly-radiance:1.9.1-rocm10.1` (`sha256:9744caf31e96…`), `:1.14.1-rocm10.1` (`sha256:491e9f35e7c3…`, vLLM 0.34.0 = main@1bdc437), `stilldeadcode/radiance:1.17.0` (`sha256:c2acbaa373c8…`), `:2.3.0` (`sha256:7d18847e2ea0…`)
- **Models:** RedHatAI/Qwen3.8-27B-MXFP4 + syvai DFlash2 drafter (Sly) · StillDeadcode IQ4R-L-V4 `.rad` (`d57d1428…`, Radiance) · thinkingmachines/Inkling-2-Mini@c9d02830 + incoai DFlash2 (Sly) · StillDeadcode inkling-2-mini-iq4r-v4 `.rad` (`1522e6d7…`, Radiance)
- **Data:** `campaigns/perf/2026-11-27-1417-sly-radiance-upgrade-27b-inkling/results/` — rows in `results.jsonl` (72), boots in `boots.jsonl` (13), failures in `failures.txt`, per-run copies in `results/runs/smoke-{1,2,4,5}/`, interrupted run quarantined in `results/runs/smoke-3-interrupted/`

## Summary

All six arms ran at the same capped clocks and the same two request shapes, so they compare with each other but **not** with earlier campaigns. **Sly 1.14.1** serves the RedHat 27B at the same speed as 1.9.1 (prefill +0.9 % / +2.3 %, inside the ±3 % noise band). It uses **2381 MiB less VRAM** while serving and has **no boot-time card-full transient**: 1.9.1 peaked at 32392 MiB + 3661 MiB GTT during boot, 1.14.1 at 28118 MiB. **Radiance 2.3.0** ties 1.17.0 on IQ4R at 8k but prefilled the ~10k turn 13.7 % slower. 2.x refuses fp8 KV for this model, so i8 replaced it; a steeper depth decay is suspected (INFERRED, two points only). **Inkling 2 Mini runs best on Radiance 2.3.0:** prefill 5408 vs 3319 tok/s, TTFT 1.73 vs 2.77 s, 5.8 GB less VRAM than Sly 1.14.1. Sly could boot it safely only with a PyTorch allocator cap. Caveat that governs every decode number below: decode follows the drafter's acceptance on the sampled reply (temperature 1.0), so n=1 decode deltas up to ±10 % are not resolvable; prefill is the column to trust. No depth curve was taken (iron rule 16 not met), so nothing here ranks the engines at long context.

## Legend — every knob & label used in this run

| Term | What it is | Effect on this box (this run) | How it's tested here |
|------|------------|-------------------------------|----------------------|
| `rh191` / `rh1141` | RedHat MXFP4 27B on Sly 1.9.1 / 1.14.1, profile `sly-redhat/redhat-mxfp4-dflash`, 260000 ctx, 2 seqs, fp8 KV, Cactus off | 1.14.1: same speed, −2381 MiB serving VRAM, no boot transient (MEASURED) | old → new, same profile |
| `iq4r117` / `iq4r230` | IQ4R-L-V4 `.rad` on Radiance 1.17.0 (fp8 KV) / 2.3.0 (i8 KV), k=7, `--gpu-headroom-mib 596`, 260000 / 2 | 2.3.0: tie at 8k, −13.7 % prefill at ~10k (MEASURED) | old → new; KV type changed with the version (2.x refuses fp8) |
| `inksly` | Inkling 2 Mini on Sly 1.14.1, profile `sly-inkling/inkling2-mini-dflash2-cap`, since folded into `inkling2-mini-dflash2` (DFlash2 k=7, 200000 / 2, fp8 KV, text-only, `PYTORCH_HIP_ALLOC_CONF=per_process_memory_fraction:0.80`) | boots with ≥ 4644 MiB free; the plain profile hit 0 MiB free (MEASURED) | engine A/B vs `inkrad` |
| `inkrad` | Inkling IQ4R `.rad` on Radiance 2.3.0, i8 KV, k=7, `draft-window: adaptive`, 200000 / 2 | fastest arm of the run (MEASURED) | engine A/B vs `inksly` |
| `-smoke-d8000` | one code-review request, `codereview-8000` fixture (8182–9177 prompt tokens by tokenizer), 1024 tokens out, chat API | — | `capture_engine.py probe`, 2 warm-ups, `prefix_mode=unique` |
| `-smoke-conv` | one conversation turn, ~9.6–10.7k tokens cold, 512 tokens out | a single turn (turn 0, nothing cached): **not** the growing conversation of iron rule 17 | same probe, conversation mode capped at the first turn |
| acceptance / τ | share of drafted tokens accepted / mean accepted length per draft (k=7) | drives decode: rh191 45.7 % → 86.6 tok/s vs 28.5 % → 60.7 tok/s (MEASURED) | vLLM / Radiance counters diffed per probe (appendix) |
| fp8 / i8 KV | 8-bit float / 8-bit integer KV cache | Radiance 2.x refuses fp8 for these models; 1.x has no i8 (CLAIMED, src) | fixed per version by the launcher |
| allocator cap | `PYTORCH_HIP_ALLOC_CONF=per_process_memory_fraction:0.80` | bounds the load-time requant fill on Sly Inkling (MEASURED) | test profile `inkling2-mini-dflash2-cap.env` |
| `plateau_within_noise` | difference inside ±3 % | a tie — never sold as a win | applied to prefill; decode is acceptance-noise-bound at n=1 |

## Results (all MEASURED; label = `results.jsonl` row)

### 8k request (`-smoke-d8000`, 1024 tokens out)

| Arm | Engine · version | KV | Prompt tok | Prefill tok/s | Decode/stream tok/s | Aggregate tok/s | TTFT s | Acceptance | VRAM@load MiB | Peak VRAM MiB | Peak GTT MiB |
|-----|------------------|:--:|-----------:|--------------:|--------------------:|----------------:|-------:|-----------:|--------------:|--------------:|-------------:|
| rh191 | Sly 1.9.1 | fp8 | 8431 | 3351 | 86.6 | 71.5 | 2.52 | 45.7 % (τ 4.20) | 30372 | 31425 | 1105 ⚠ |
| **rh1141** | **Sly 1.14.1** | fp8 | 8431 | **3382** | **91.1** | 74.6 | **2.49** | 47.8 % (τ 4.35) | 28118 | **29044** | 558 ⚠ |
| iq4r117 | Radiance 1.17.0 | fp8 | 8182 | 2739 | 49.1 | 43.0 | 2.99 | 19.4 % | 31991 | 32188 | 1098 ⚠ |
| iq4r230 | Radiance 2.3.0 | i8 | 8182 | 2751 | 52.4 | 45.5 | 2.98 | 21.0 % | 31786 | 31872 | 59 |
| inksly | Sly 1.14.1 + cap | fp8 | 9177 | 3319 | 124.3 | 93.1 | 2.77 | 49.6 % (τ 4.47) | 27300 | 27979 | 63 |
| **inkrad** | **Radiance 2.3.0** | i8 | 9174 | **5408** | **128.4** | **106.0** | **1.73** | 44.0 % | 22113 | **22180** | 60 |

⚠ GTT: see finding 6. The three marked rows ran before a desktop restart and cannot be told apart from desktop GTT; the three later rows show no spill.

### ~10k conversation turn (`-smoke-conv`, 512 tokens out, turn 0, nothing cached)

| Arm | Context tok | Prefill new tok/s | Decode tok/s | TTFT s | Acceptance | Peak VRAM MiB |
|-----|------------:|------------------:|-------------:|-------:|-----------:|--------------:|
| rh191 | 10671 | 3262 | 60.7 | 3.27 | 28.5 % (τ 2.99) | 31393 |
| rh1141 | 10672 | 3337 | 58.8 | 3.20 | 26.1 % (τ 2.83) | 29044 |
| iq4r117 | 10427 | 2614 | 81.3 | 3.99 | 42.0 % (τ 3.94) | 32130 |
| iq4r230 | 10427 | 2256 | 72.3 | 4.62 | 34.9 % (τ 3.44) | 31872 |
| inksly | 9557 | 1881 | 113.3 | 5.08 | 44.2 % (τ 4.10) | 27979 |
| inkrad | 9559 | 5348 | 126.8 | 1.79 | 54.8 % (τ 3.69) | 22180 |

**Memory and power per run**

![Memory & power](../../../campaigns/perf/2026-11-27-1417-sly-radiance-upgrade-27b-inkling/results/charts/memory.svg)

> Peak VRAM per probe (MEASURED, `gpu_peaks.json`). Read off it: Sly 1.14.1 sits 2.4 GB under 1.9.1 for the same profile, and both Radiance IQ4R arms run within 0.75 GB of the 32624 MiB card. The GTT bars of the first three runs are desktop-dominated (finding 6), not an engine spill.

### Boots (MEASURED, `boots.jsonl`) and failures (results, not gaps)

| Arm · run | Outcome | Boot s | VRAM peak during boot MiB | GTT peak during boot MiB | Note |
|-----------|---------|-------:|--------------------------:|-------------------------:|------|
| rh191 · smoke-1 | ok | 241 | **32392** (232 free) | **3661** | 1.9.1 boot transient (compile cache warm) |
| iq4r117 · smoke-1 | ok | 67 | 31991 at ready | 1094 | |
| rh1141 · smoke-1 | **FAILED** | 1.5 | — | — | `docker -p` bind EADDRINUSE right after a host-network Radiance server (launcher bug, fixed: `serve_vllm.sh` now drains TIME_WAIT on every start) |
| iq4r230 · smoke-1 | **FAILED** | 6.5 | — | — | radiance ≥ 2.0 refuses flags (`radiance --config FILE`); fixed in `serve_radiance.sh` |
| inksly · smoke-1 | **FAILED** | 1.5 | — | — | same EADDRINUSE |
| inkrad · smoke-1 | **FAILED** | 1.4 | — | — | same flag refusal |
| rh1141 · smoke-2 | ok | 466 | 28118 = ready | 1097 (= pre-boot) | first boot of 1.14.1 (compile); no transient |
| inksly · smoke-2 | **FAILED** | 147 | **32607** (17 free) | 944 | plain profile: vision-encoder profiling `ImportError` (fixed: text-only flags) after the load filled the card |
| iq4r230 · smoke-2 | booted, **IDENTITY-FAILED** | 38 | 31815 | 657 | config mode had no `--served-model-name` in the cmdline record; fixed (`# flags:` line) |
| inkrad · smoke-2 | booted, **IDENTITY-FAILED** | 32 | 22043 | 628 | same |
| inksly · smoke-3 | **INTERRUPTED** (quarantined) | — | 32434 | — | plain profile + text-only: card full at load, killed 1 s later; desktop restarted 12 s after (gnome-shell 15:56:04) |
| iq4r230 · smoke-4 | ok | 36 | 31786 at ready | 59 | |
| inkrad · smoke-4 | ok | 32 | 22113 = ready | 60 | |
| inksly · smoke-5 | ok | 97 | 27300 = ready | 63 | cap profile; external 20 ms guard: **min free 4644 MiB**, no kill (`results/runs/smoke-5/guard/`) |

Boot-fault rate of the Sly Inkling load spike: 2 of 2 plain-profile boots inside the campaign (smoke-2, smoke-3) and 2 of 2 outside it (`tmp/inksly-repro-{1,2}`) reached 0 MiB free. With the cap, 0 of 2 did: smoke-5, plus one guarded boot outside the campaign with min free 5118 MiB and 0 allocator OOM warnings.

## Previous best numbers (not comparable)

Different clocks (uncapped), workloads and depths. Shown so old vs new is visible, **not** for deltas.

| Config | Source (committed rows) | Prompt tok | Out tok · API · temp | n | Decode | Prefill | TTFT s | Peak VRAM MiB |
|--------|--------------------------|-----------:|----------------------|--:|-------:|--------:|-------:|--------------:|
| RedHat DFlash, Sly 1.9.1 | `campaigns/perf/2026-10-30-2232-vllm-redhat-sly191-d0-dflash-depth`, `redhat-sly191-d0-dflash-cr10000` | 10158 | 256 · chat · 0.2 | 2 | 91.0 | 3221 | 3.12 | 31797 |
| RedHat DFlash, Sly 1.9.1 | `campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly`, `sly-27b-dflash-10000` | 10446 | 256 · chat · 1.0 | 3 | 82.5 | 3266 | 3.20 | 31197 |
| IQ4R-L-V4, Radiance 1.17.0 | `campaigns/perf/2026-11-09-1825-27b-arms-kld`, `c-10k-tg512-n1` | 10146 | 512 · completions | 2 | 44.0 † | 2675 | 3.79 | 32090 |
| IQ4R-L-V4, Radiance 1.17.0 | same, `c-100k-tg512-n1` | 97942 | 512 · completions | 2 | 74.1 | 1855 | 52.14 | 32095 |

† that campaign's write-up notes the 10k replies stopped early (`docs/findings/quality/2026-11-09-1825-27b-arms-kld.md`), so this decode is unreliable.

Today's capped-clock rh191 8k row (86.6 / 3351) lands close to the uncapped 10k rows. INFERRED: on this workload the memory-clock cap costs little at ~10k. The card's memory clock under its 210 W limit already sits at 400–1000 MHz for most samples in earlier campaigns (benchmark-results rule 16). This is not a measurement of the cap.

## What moved the needle (deltas, all MEASURED from the rows above)

| Change | Prefill Δ (8k / ~10k) | Decode Δ (8k / ~10k) | TTFT (8k / ~10k) | VRAM | Note |
|--------|----------------------:|---------------------:|-----------------:|-----:|------|
| Sly 1.9.1 → 1.14.1 (RedHat) | +0.9 % / +2.3 % (tie) | +5.2 % / −3.2 % (acceptance noise) | 2.52 → 2.49 / 3.27 → 3.20 s | −2381 MiB serving; boot peak 32392 → 28118 | same profile, same image family |
| Radiance 1.17.0 → 2.3.0 (IQ4R) | +0.4 % (tie) / **−13.7 %** | +6.9 % / −11.0 % (acceptance 19.4 → 21.0 % / 42.0 → 34.9 %) | 2.99 → 2.98 / 3.99 → 4.62 s | −316 MiB | KV fp8 → i8 changed with the version |
| Inkling: Sly 1.14.1 → Radiance 2.3.0 | **+62.9 % / 2.84×** | +3.3 % / +11.9 % | 2.77 → 1.73 / 5.08 → 1.79 s | **−5799 MiB** | different weight format (HF NVFP4/MXFP8 vs IQR-V4 `.rad`) |
| 27B: RedHat Sly 1.14.1 vs IQ4R Radiance 2.3.0 | Sly +22.9 % / +47.9 % | Sly +73.8 % / −18.7 % (acceptance-driven) | 2.49 vs 2.98 / 3.20 vs 4.62 s | Sly −2828 MiB | engine **and** quantization differ; the owner keeps IQ4R for quality |

## Consequences & root causes (ultrathink)

1. **n=1 decode here measures the drafter's luck, not the engine.** Within one arm, decode moves with acceptance on the sampled text (temperature 1.0): rh191 46 % → 87 tok/s at 8k, 29 % → 61 tok/s on the turn; iq4r117 19 % → 49, 42 % → 81 (MEASURED). Between arms the per-position acceptance profiles look alike (appendix), so the swings come from the content, not the version. INFERRED: decode deltas under about ±10 % are not resolvable at n=1. **Therefore** judge versions on prefill, TTFT and VRAM here, and settle decode with the full ladder (reps 3–5) once the clocks are back.
2. **Sly 1.14.1 removes the RedHat boot transient.** 1.9.1's boot peaked at 32392 MiB (232 MiB free) with GTT climbing to 3661 MiB; 1.14.1's boot peak equals its ready state, 28118 MiB, with GTT unchanged (MEASURED, `boots.jsonl`). This is the class of transient behind the old `WATCHDOG_MIB=32` workaround (a RedHat boot dipped to 71 MiB free on 2026-10-30; the launcher comment and the vllm-image skill disagree on whether that was 1.8.1 or 1.9.1). The vLLM bump to 0.34.0 (main@1bdc437) is the likely carrier; the mechanism was not traced (INFERRED). **Therefore** the promotion is justified on memory safety alone at a speed tie, and the RedHat watchdog was raised to 128 MiB (owner) — a 4.5 GB margin remains at boot.
3. **Radiance 2.3.0 costs IQ4R prefill at ~10k, probably through i8 KV.** At 8k both versions tie (2739 vs 2751). From 8k to 10.4k, 1.17.0 lost 4.6 % (2739 → 2614) and 2.3.0 lost 18.0 % (2751 → 2256) (MEASURED, two points per arm, different fixtures). INFERRED: the forced i8 KV dequantises against all history on every prefill chunk. Its cost then grows with depth, the same shape as llama.cpp q8_0 vs f16 KV (iron rule 12). Two points are not a fit, so this is **OPEN**. **Consequence:** `dp-forge/vllm.sh` runs IQ4R on 2.3.0 for long agentic sessions, which is exactly where this would hurt. The IQ4R ladder (32k / 100k / 200k, iq4r117 vs iq4r230) is the first thing to run at full clocks; the campaign recipe is already emitted for it.
4. **Inkling is a Radiance model on this box.** Radiance 2.3.0 beats Sly 1.14.1 on every column, by far the most on prefill (+63 % at 8k, 2.84× on the turn) and VRAM (−5.8 GB) (MEASURED). INFERRED reasons:
   - Radiance's hand-written IQR expert GEMM against rotated int8 activations.
   - Sly's prefill chunk stays at vLLM's 2048 above `--max-model-len` 131072. The image raises it to 4096, +14–16 % pp per upstream (CLAIMED, `src/1.14.1/docs/INKLING2-MINI.md`), only at ≤ 131072, and we ran 200000.

   **Therefore** the Inkling starter is Radiance (`start_inkling2_mini_iq4r_rad.sh`). Sly Inkling stays a test profile.
5. **Sly Inkling's turn prefill stalled (OPEN).** The ~10k turn prefilled at 1881 tok/s while the 8k cell ran at 3319, and its average prefill power was 88 W against 157 W (MEASURED, appendix power table). The GPU was idle for much of the prefill. Its decode also ran at only 95–100 W, with the memory clock at the cap for only 62–70 % of samples (vs 83–97 % for every other arm). INFERRED candidates: a first-use Triton/Inductor compile or autotune for a new token count, or a host-bound path. Not resolved here.
6. **The ⚠ GTT values are the desktop, not the engines (INFERRED).** GTT was 125 MiB before the first boot, jumped during rh191's near-full boot, then stayed at about 1080 MiB through later boots. It fell back to 53 MiB only after the desktop restarted (MEASURED pre-boot readings). In smoke-2, rh1141's probe peak (558) sat *below* its own pre-boot 1082. Reading: the driver evicted the desktop's buffers to GTT while rh191's boot filled the card, and they stayed there. The three arms measured after the restart (iq4r230, inkrad, inksly) peak at 59–63 MiB: **no spill** (MEASURED). For rh191, iq4r117 and rh1141 a spill cannot be excluded from this data (OPEN).
7. **The Sly Inkling load spike is the PyTorch caching allocator, and a cap bounds it.** Every plain-profile boot filled the card within about 1 s during the load-time requant (`RADIANCE_INKLING2_CODA_FP4`, then `MXFP4_DENSE`). With `per_process_memory_fraction:0.80` the boot kept ≥ 4644 MiB free, with no allocator OOM warnings and the KV pool unchanged (MEASURED). Supporting evidence:
   - Source reading shows the requant runs in one pass with no `empty_cache`.
   - Replaying it on the CPU shows the converter's own transient is about 0.7 GiB.

   So the remaining ~12 GB is INFERRED to be cache growth (`notes/tmp/2026-11-27-1406-6a229ad8/02-opus-inksly-load-spike.md`, private). The 0.2 s launcher watchdog cannot catch an 11 GB/s fill. **Therefore** keep `WATCHDOG_MIB` ≥ 2048 and the cap for this model on Sly.
8. **The tool's "SUSPECT: decode avg < 150 W" flags are expected here.** All arms decode at 95–155 W (MEASURED) under capped clocks with speculative decoding: k=7 drafts plus a verify make bursty, partly host-bound steps. Read with finding 5, only inksly's 88–100 W points at a real stall.

**Power by phase**

![Power by phase](../../../campaigns/perf/2026-11-27-1417-sly-radiance-upgrade-27b-inkling/results/charts/power_phase.svg)

> Average and peak board power per phase (MEASURED, samples joined with request phase times). Read off it: prefill runs near the 210 W limit on every 27B arm, while Sly Inkling's turn prefill averages 88 W, the stall of finding 5. The "SUSPECT" flags under 150 W are expected at capped clocks (finding 8).

**Conversation turn: prefill of the new tokens**

![Conversation: prefill of new tokens](../../../campaigns/perf/2026-11-27-1417-sly-radiance-upgrade-27b-inkling/results/charts/conv_prefill_new.svg)

> One cold turn per arm (MEASURED), so this is a second single-depth point, not a growing conversation. Read off it: Radiance Inkling prefills 2.84× faster than Sly Inkling, and 2.3.0 sits below 1.17.0 on IQ4R (finding 3). The bar order is not a ranking at depth.

Appendix-only charts: `conv_decode.svg` and `conv_ttft.svg` (single-turn decode and TTFT; their values are in the tables above), in `results/appendix.md`.

## Recommended config (what is promoted, `stack/serve/images.conf`)

```
# 27B, quality pick (owner): IQ4R-L-V4 on Radiance 2.3.0 (i8 KV auto, YAML --config auto)
~/work/dippe/dp-forge/vllm.sh serve            # -> stack/serve/radiance/start_qwen38_27b_iq4r-l-v4_rad.sh
# 27B, fastest at short context: RedHat MXFP4 on Sly 1.14.1 (watchdog 128 MiB)
~/work/dippe/dp-forge/vllm-redhat.sh serve     # -> stack/serve/vllm/start_redhat_27b.sh
# Inkling 2 Mini: Radiance 2.3.0 (200000 ctx, 2 seqs, i8 KV, k=7, draft-window adaptive, headroom 596)
~/work/dippe/dp-forge/vllm-inkling.sh serve    # -> stack/serve/radiance/start_inkling2_mini_iq4r_rad.sh
```

Inkling on Sly (testing only; the cap is now in the main profile): `PROFILE=sly-inkling/inkling2-mini-dflash2 WATCHDOG_MIB=2048 MAXLEN=200000 MAXSEQS=2 stack/serve/vllm/serve_vllm.sh start`.

## Methodology & caveats

- **Workload:** `codereview-8000` fixture (8182–9177 prompt tokens by tokenizer; 1024 out, `min_gen` 900) plus one conversation turn (9557–10672 tokens, 512 out). Chat API, `prefix_mode=unique`, 2 warm-ups, temperature 1.0, top_p 0.95, top_k 20, seed 1234, n=1 per cell.
- **Not run (owner decision, capped clocks):** the emitted ladder (8k/32k/100k/200k, reps 3–5), n=2 concurrency at 32k, and the 10k → 205k growing conversation. Iron rules 16 and 17 are therefore **not met**: no exponent, no R², no prefix-reuse probe. Every ranking above holds at about 10k only.
- **Clocks:** memory clock at the 875 MHz cap for 62–97 % of probe samples, GFX median 2232–2301 MHz (MEASURED, `gpu_samples.csv`). All runs share these caps; earlier campaigns did not.
- **Promotion of short runs:** the arms ran as `RUN_TAG` short runs (`tmp/runs/smoke-N/`), which `run.sh` isolates by design. No tool promotes a short run into `results/`, so each run's tool-written files were copied verbatim to `results/runs/<tag>/`. The row files were concatenated into `results/{results,boots,residency}.jsonl` and `failures.txt` (prefixed with the run tag), then `report.py` regenerated the charts from the campaign root. Tool gap: a `gen_campaign.py promote-run --tag` subcommand.
- **Smoke-3** is quarantined (iron rule 18); smoke-1/2 boots of iq4r230, inkrad and inksly failed or failed identity and have no rows.
- **Sly Inkling ran the cap test profile**, not the committed main profile (owner decision pending on folding the cap in).
- **Models differ across engines:** the 27B pair is RedHat MXFP4 vs IQ4R-L-V4, and the Inkling pair is the HF release vs an IQR-V4 `.rad` (card KL 0.0066 vs the release, CLAIMED). Engine-vs-engine rows are engine **plus** quantization.
- **Logs:** `stack/serve/vllm/UPGRADES.md`, `stack/serve/radiance/UPGRADES.md`, `docs/guides/vllm/{versions,known-issues}.md`.

## External comparison

CLAIMED, upstream Sly `src/1.14.1/docs/INKLING2-MINI.md`, one R9700 at 210 W, 65536 ctx, BetterBench code: DFlash2 code decode 224.4 tok/s with exact MXFP8 experts and 233.0 tok/s with the CODA_FP4 default, single stream. Our 113–124 tok/s ran a different workload (code review, temperature 1.0) at capped clocks and 200000 ctx; not comparable.
