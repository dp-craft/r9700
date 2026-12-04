# Hugging Face / GitHub note: S4.0 (version 3)

Where it fits, and only there:

- **Hugging Face:** the Community tab of `RedHatAI/Qwen3.8-27B-MXFP4`. The note is a recipe for this checkpoint on one
  RDNA4 card, with its speed curve and its measured distance from an 8-bit reference.
- **GitHub:** a discussion on [slybase/vllm-sly-radiance](https://github.com/slybase/vllm-sly-radiance). The two
  findings that matter to the image's users are the relaxed draft acceptance that looped on a real task, and the
  memory fault that `HIP_FORCE_DEV_KERNARG=0` cleared on the first October image. Say plainly that the acceptance
  mechanism is my reading of the code and the transcripts, and that the fault fix rests on four boots.

No branding, no series name. Paste from the line below; on GitHub the KL paragraph can go.

---

**One R9700 (gfx1201, 32 GB): `RedHatAI/Qwen3.8-27B-MXFP4` on `vllm-sly-radiance:1.9.1` with the DFlash2 drafter, 80.5 tok/s decode at 145K tokens, stock acceptance**

### Environment

- **GPU:** AMD Radeon AI PRO R9700 (RDNA4, `gfx1201`), 32 GB, 32,624 MiB reported, power cap 210 W, the desktop session on the same card. Host: Ryzen 5 3600, host ROCm 10.1.0, kernel 7.0.0-38.
- **Image:** `ghcr.io/slybase/vllm-sly-radiance:1.9.1-rocm10.1`.
- **Model:** `RedHatAI/Qwen3.8-27B-MXFP4` at revision `16a86728`.
- **Drafter:** `syvai/Qwen3.8-27B-DFlash2-W4A16`, 7 draft tokens per step, stock acceptance (`RADIANCE_CACTUS_DELTA=0`).
- **Probe:** one request at a time, cold prompts with a unique prefix (nothing served from the prefix cache), a code-review task padded to the target size, 256-token replies, 2 requests per depth. Prefill = prompt tokens ÷ time to first token; decode = the generation rate after the first token.

### Launch

```text
env:   HIP_VISIBLE_DEVICES=0  GPU_MAX_HW_QUEUES=1  RADIANCE_CACTUS_DELTA=0
       HIP_FORCE_DEV_KERNARG=0   # not set in these runs; I set it now, see below
args:  --max-model-len 262000 --max-num-seqs 1 --gpu-memory-utilization 0.93
       --kv-cache-dtype fp8 --mamba-ssm-cache-dtype bfloat16 --attention-backend R4D_HYBRID
       --max-num-batched-tokens 4096 --enable-prefix-caching --no-async-scheduling
       --compilation-config.cudagraph_mode FULL_DECODE_ONLY
       --compilation-config.cudagraph_capture_sizes '[8,16,24,32,40,48,56,64]'
       --speculative-config.method dflash --speculative-config.model /draft
       --speculative-config.num_speculative_tokens 7
       --speculative-config.draft_sample_method probabilistic
       --speculative-config.attention_backend TRITON_ATTN
```

### Measured (mean of 2 requests per row)

| Prompt tokens | Prefill (tok/s) | Decode (tok/s) | Time to first token (s) | Peak VRAM (MiB) |
|---|---:|---:|---:|---:|
| 10,157 to 10,158 | 3,236.1 | 100.17 | 3.14 | 31,782 |
| 49,325 to 49,327 | 2,797.2 | 73.94 | 17.63 | 31,782 |
| 97,951 to 97,953 | 2,415.6 | 93.88 | 40.55 | 31,784 |
| 145,120 | 2,124.8 | 80.49 | 68.30 | 31,797 |

Decode follows the drafter's acceptance, not depth: accepted tokens per step were 3.69, 2.87, 3.98 and 3.57 at the four depths, and the two requests at 10K decoded at 91 and 109 tok/s. The same image and weights without the drafter decoded at 19.0, 19.5 and 19.1 tok/s at 10K, 50K and 98K (window 110,000), so the drafter is worth 3.8 to 5.3 times decode here; prefill stayed within 2%. With the checkpoint's built-in draft head instead, decode was 62.8, 73.7, 73.0 and 68.0 tok/s at the same four depths. Peak VRAM leaves about 0.8 GiB of the card free.

### Two things to know

- **Relaxed draft acceptance.** On a blind code review driven by a coding agent, one run per setting on 1.9.1, the relaxed rule (`RADIANCE_CACTUS_DELTA=0.5`) decoded at 92.0 tok/s against 55.8 with stock acceptance, and took 5,337 s against 2,182 s: it generated 491,925 tokens against 120,001, and 49% of them sat inside repetition loops (0% at stock acceptance). My reading of the code: on 1.8.1 a token the model gives 0.5 or more probability is accepted with certainty, so a loop has no exit; the 1.9.1 cap restores about half of the stock escape. Neither of my two reviews at zero looped.
- **Memory fault on the first October image (1.6.0, `amd/Qwen3.8-27B-Quark-AWQ-MXFP4`).** The first real request from a coding agent killed the engine with `HSA_STATUS_ERROR_MEMORY_FAULT` on about 12 of 21 boots, while the health endpoint kept answering. The faulting address was a valid weight address with bit 44 cleared. `HIP_FORCE_DEV_KERNARG=0` (kernel arguments in host memory) gave 3 of 3 clean boots plus one through a model switcher, all on kernel 7.0.0-34, at the same speed. Later images did not show the fault without it, the runs above among them; I cannot say why.

### Distance from an 8-bit reference

KL divergence against the Q8_0 GGUF of Qwen3.8-27B on llama.cpp, 128 prompts, none longer than 4.7K tokens, 32 forced positions each: this MXFP4 build scored 0.0607 without a drafter and 0.0638 with it on Sly 1.11.0, 0.0562 with a full-precision output head (no drafter); the IQ4R-L-V4 file on native Radiance scored 0.0079 and UD-Q4_K_XL on llama.cpp 0.0164. That is a closeness measure on short prompts, not a coding-task score; I have not compared the formats on tasks.

### Caveats

Single requests, two per depth, so a pair can differ by a fifth with a drafter; the probe is one code-review task; nothing measured past 145K in the 262,000 window; one sequence at a time.

Full write-up with every request row: https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/ · data and launch profiles: https://github.com/dp-craft/r9700
