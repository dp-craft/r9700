# Hugging Face / GitHub note: S5.4 (version 3)

Where it fits, and only there:

- **Hugging Face:** the Community tab of `amd/Qwen3.5-35B-A3B-MXFP4`. The finding is specific to this checkpoint's
  4-bit weights and 4-bit activations on a card without a native kernel for them.
- **GitHub:** [vLLM issue 49446](https://github.com/vllm-project/vllm/issues/49446) (open; asks for `TRITON_UNFUSED`
  to be tested and put back on the automatic list) or a vLLM ROCm discussion. Say plainly that this ran in a
  downstream image, not upstream vLLM, and that it is no evidence either way on the MTP comment.

No branding, no series name. Paste from the line below.

---

**On gfx1201 (RDNA4), `amd/Qwen3.5-35B-A3B-MXFP4` falls back to the `EMULATION` MoE backend; `--moe-backend triton_unfused` took decode from 16.6 to 110.2 tok/s at 10k context**

### Environment

- **GPU:** AMD Radeon AI PRO R9700 (RDNA4, `gfx1201`), 32 GB, 32,624 MiB reported, power cap 210 W. Host: Ryzen 5 3600, kernel 7.0.0-38.
- **Image:** `ghcr.io/slybase/vllm-sly-radiance:1.9.1-rocm10.1` (`sha256:9744caf31e96…`), a community vLLM build for AMD cards; it reports vLLM 0.32.0. Plain upstream vLLM not checked.
- **Model:** `amd/Qwen3.5-35B-A3B-MXFP4` at revision `2e19c657` (40 layers, 256 experts per layer, 8 routed per token).
- **Drafter:** `z-lab/Qwen3.5-35B-A3B-DFlash` at `52cb554b`, 7 draft tokens per step, stock acceptance (`RADIANCE_CACTUS_DELTA=0`).
- **Serving:** `--max-model-len 262000`, `--max-num-seqs 1`, `--kv-cache-dtype fp8`, `--gpu-memory-utilization 0.93`, `--compilation-config.cudagraph_mode FULL_DECODE_ONLY`, capture sizes `[8,16,24,32,40,48,56,64]`.
- **Probe:** chat API, one request at a time, cold unique prompts (0 cached tokens), 256 generated tokens, temperature 1.0, one warm-up, then 3 timed requests per depth. Prefill = prompt tokens ÷ TTFT; decode = (generated − 1) ÷ (total − TTFT), client clock.

### What the default does

The boot log says:

```text
Using 'EMULATION' Mxfp4 MoE backend
Using OCP_MXQuantizationEmulationTritonExperts MOE backend. This will dequantize weights on the fly
```

The two native 4-bit-activation kernels ranked ahead of it are gated on `gfx950` and on CUDA. `EMULATION` converts the 4-bit weights of all 256 experts to 16-bit before each expert layer, on every decode step. Decode was flat at about 16 tok/s from 10k to 100k context, which fits a fixed per-step cost.

### Repro

```bash
grep -E "Mxfp4 MoE backend|dequantize weights on the fly|Capturing CUDA graphs" <your-vllm-log>
vllm serve <model> <your usual options> --moe-backend triton_unfused
# expected log line: Falling back to 'TRITON_UNFUSED' with BF16 activations
```

### Measured (one boot per backend, mean of 3 requests per depth)

| Context | Decode, default → flag (tok/s) | Prefill, default → flag (tok/s) | Whole 256-token request (s) |
|---|---|---|---|
| 10k | 16.6 → 110.2 | 5,739 → 4,946 | 17.1 → 4.4 |
| 50k | 15.4 → 92.9 | 4,740 → 3,721 | 27.1 → 16.1 |
| 100k | 15.8 → 67.3 | 3,679 → 3,175 | 43.1 → 34.7 |

Computed from those means: decode 6.6, 6.0 and 4.2 times faster; prefill 13.8, 21.5 and 13.7% slower. Derived time per decode step: about 173 → 27 ms at 10k (2.88 and 2.95 tokens per step from the server's draft counters, so the drafter did not get luckier). At 50k with the flag, single requests ranged from 76 to 111 tok/s.

### Caveats

- **Output not verified.** `triton_unfused` keeps activations in BF16; the checkpoint was quantised for 4-bit activations, which `EMULATION` imitates. The only check so far is a smoke test that hit its 300-token limit while still reasoning. A greedy side-by-side of both backends is not done.
- **Short replies on long cold prompts** can be faster on the default backend. By my estimate the flag is ahead after about 7 generated tokens at 10k and about 88 at 100k.
- **Drafter only.** Runs without a drafter logged `Capturing CUDA graphs (FULL): 0it` on both backends, so they do not measure the backend; cause not found.
- **MTP not tried** on this model with the flag. vLLM's selection code carries the comment `TRITON_UNFUSED has bug with MTP support`; I have no symptom to add.
- **One request at a time, three depths, 10k to 100k.** Batching spreads the default's fixed cost, so the gap is probably smaller under load.
- Neither AMD nor vLLM recommends this flag.

Full write-up with figures, every request and the exact command lines: https://dp-craft.github.io/r9700/articles/one-vllm-flag-moe-decode-gap/
Request rows: https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly (under `results/2026-11-04-1557-35b-perf-10k-50k-100k/`).
