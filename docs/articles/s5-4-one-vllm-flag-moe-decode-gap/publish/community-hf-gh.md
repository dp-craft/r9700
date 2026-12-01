# Hugging Face / GitHub Discussions Note — S5.4

Use only on directly relevant upstream threads (e.g., `amd/Qwen3.5-35B-A3B-MXFP4` HF discussions or vLLM RDNA4 / MXFP4 MoE discussions). No branding; lead with pinned versions and reproducible numbers.

---

**Subject:** RDNA4 (`gfx1201`) MXFP4 MoE decode: `--moe-backend triton_unfused` vs default `EMULATION` on `amd/Qwen3.5-35B-A3B-MXFP4` (16.6 → 110.2 tok/s at 10k)

### Pinned Environment
- **GPU:** AMD Radeon AI PRO R9700 (RDNA4, `gfx1201`, 32 GB / 32,624 MiB reported, 210 W board cap)
- **OS / Runtime:** Ubuntu 24.04, kernel `7.0.0-38-generic`, ROCm `10.1`
- **Image:** `ghcr.io/slybase/vllm-sly-radiance:1.9.1-rocm10.1` (`sha256:9744caf31e96…`, vLLM `0.32.0`)
- **Model + Drafter:** `amd/Qwen3.5-35B-A3B-MXFP4@2e19c657` + `z-lab/Qwen3.5-35B-A3B-DFlash@52cb554b` (`K=7`, lossless acceptance)
- **Serving config:** `--max-model-len 262000`, `--gpu-memory-utilization 0.93`, fp8 KV cache, concurrency 1, cold prompts, 256 generated tokens, `temperature 1.0`, mean of 3 requests per depth

### Minimal Flag Diff
Default boot logs `Using 'EMULATION' Mxfp4 MoE backend` (expanding all 256 experts to BF16 per step). Adding:
```bash
--moe-backend triton_unfused
```
changed measured performance as follows (`campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly`):

| Depth (prompt tok) | Decode `EMULATION` (tok/s) | Decode `triton_unfused` (tok/s) | Prefill `EMULATION` → `triton_unfused` (tok/s) | Total 256-tok time (s) |
|---|---:|---:|---|---:|
| 10k (10,157–10,159) | 16.6 | 110.2 (6.6×) | 5,739 → 4,946 (−13.8%) | 17.1 → 4.4 |
| 50k (49,324–49,327) | 15.4 | 92.9 (6.0×) | 4,740 → 3,721 (−21.5%) | 27.1 → 16.1 |
| 100k (97,950–97,953) | 15.8 | 67.3 (4.2×) | 3,679 → 3,175 (−13.7%) | 43.1 → 34.7 |

- **KV pool:** `305,666 → 448,702` tokens (peak VRAM `31,597` vs `31,327` MiB; ≥1,027 MiB free).
- **Important caveats:**
  1. `triton_unfused` switches expert activations from MXFP4 to BF16; output correctness vs `EMULATION` has **not** been checked past a sanity prompt.
  2. Cold-prompt break-even is ~7 / ~53 / ~88 generated tokens at 10k / 50k / 100k (`INFERRED`); shorter replies lose on total time.
  3. Measured with DFlash (`K=7`) at concurrency 1 only; MTP on `triton_unfused` was not tested on Qwen (and failed to load on Ornith 1.5 MXFP4 due to unquantized BF16 head experts).

Full write-up, figures, and raw `results.jsonl` rows: https://dp-craft.github.io/r9700/articles/one-vllm-flag-moe-decode-gap/ (repo: https://github.com/dp-craft/r9700).
