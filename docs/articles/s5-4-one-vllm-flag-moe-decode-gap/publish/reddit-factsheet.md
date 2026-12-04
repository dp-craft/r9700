# r/LocalLLaMA fact sheet: S5.4 (version 3). Data only, not a post

r/LocalLLaMA does not allow posts that are completely or mainly written by an LLM; light polish is allowed only on a
text the author drafted, and has to be disclosed. So this file holds no prose to paste. I write the post myself and
take the table and the numbers from here, so nothing gets misquoted.

## 1. Paste-ready setup and results table

**Setup:** one AMD Radeon AI PRO R9700 (RDNA4, `gfx1201`, 32 GB, 32,624 MiB reported, 210 W power cap), Ryzen 5 3600, kernel 7.0.0-38 · `ghcr.io/slybase/vllm-sly-radiance:1.9.1-rocm10.1` (vLLM 0.32.0) · `amd/Qwen3.5-35B-A3B-MXFP4` + `z-lab/Qwen3.5-35B-A3B-DFlash` (7 draft tokens) · `--max-model-len 262000`, `--max-num-seqs 1`, fp8 KV, `--gpu-memory-utilization 0.93` · one request at a time, cold unique prompts, 256 generated tokens, temperature 1.0 · one boot per backend, mean of 3 requests per depth.

| Context | Backend | pp (tok/s) | tg (tok/s) | 256-token request (s) |
|---|---|---:|---:|---:|
| 10k | default (`EMULATION`) | 5,739 | 16.6 | 17.1 |
| 10k | `--moe-backend triton_unfused` | 4,946 | 110.2 | 4.4 |
| 50k | default (`EMULATION`) | 4,740 | 15.4 | 27.1 |
| 50k | `--moe-backend triton_unfused` | 3,721 | 92.9 | 16.1 |
| 100k | default (`EMULATION`) | 3,679 | 15.8 | 43.1 |
| 100k | `--moe-backend triton_unfused` | 3,175 | 67.3 | 34.7 |

pp = prompt tokens ÷ time to first token; tg = (generated − 1) ÷ (total − time to first token); client clock, n=3 per
row. Output of the flag's backend not verified (see below).

## 2. Number inventory (each from the article's ledger, `sources.md`)

**The finding**
- **Flag:** `--moe-backend triton_unfused`. Look for `Using 'EMULATION' Mxfp4 MoE backend` in the boot log first. With the flag the log says `Falling back to 'TRITON_UNFUSED' with BF16 activations`.
- **Decode ratio, flag ÷ default:** 6.6 times at 10k, 6.0 at 50k, 4.2 at 100k, computed from the unrounded means. Always with the pair (16.6 vs 110.2 at 10k). Do not write 4.3 for 100k (the findings report's double rounding).
- **Prefill cost:** 13.8, 21.5 and 13.7% slower at 10k, 50k and 100k; in a sentence "14 to 21% slower" (not 22).
- **Flat default decode:** about 16 tok/s (15.4 to 16.6) at every depth; the clue that the cost is per step, not per context token.

**Why (derived or estimated, say so)**
- **Mechanism:** `EMULATION` unpacks the 4-bit weights of all 256 experts per layer to 16-bit before each expert layer, on every decode step, 40 layers; the router uses 8 of 256. Read from the code, not profiled.
- **Step time (derived):** about 173 / 187 / 182 ms with the default, about 27 / 32 / 44 ms with the flag, at 10k / 50k / 100k.
- **Tokens per step (server counters):** 2.88 default, 2.95 flag. The drafter was not luckier; each step got shorter.
- **Cost estimate (not a profile):** about 96 GB of memory traffic per step; at the press-listed 640 GB/s (not my measurement) about 150 ms.
- **What the flag does inside:** no source describes its kernels. Say only "no full unpack", inferred from the step time.

**When the flag loses (estimate, constant decode rate)**
- **Extra wait for the first token:** 0.28, 2.85 and 4.22 s at 10k, 50k and 100k.
- **Break-even reply length:** about 7, 53 and 88 tokens. Shorter replies on cold prompts are faster on the default backend.
- **Whole cold request, 256-token reply:** 17.1 to 4.4 s at 10k; 43.1 to 34.7 s at 100k.

**Spread and sample**
- **n:** one boot per backend, 3 timed requests per depth, three depths. No curve fit, nothing past 100k.
- **Widest spread:** at 50k with the flag, single requests 76 to 111 tok/s (76.31, 91.39, 110.97). At 100k on the default, one request ran at 19.22; the 100k mean is 15.8, never 14.22.
- **Prompt sizes:** 10,157 to 10,159; 49,324 to 49,327; 97,950 to 97,953 tokens; 0 cached tokens.

**Memory**
- **Peak VRAM (sampled once per second):** 31,597 MiB default, 31,327 MiB flag, of 32,624. Chrome and an IDE were open on the same card.
- **KV cache pool at boot:** 305,666 to 448,702 tokens with the flag (47% more); cause not traced; no effect at one sequence.

**Runs that do not measure the backend (never quote them as backend cost)**
- **No drafter:** 6.2 default vs 8.7 flag at 10k; both booted with `Capturing CUDA graphs (FULL): 0it`.
- **Built-in draft head (MTP), default backend:** 16.8 at 10k; also no graph captured. MTP with the flag was not tried on this model.

**The other stack (context, not a ranking)**
- **Ornith 1.5 on native Radiance 1.16.0** (`keptn/ornith-1.5-35b-a3b-w4a8`, built-in draft head, 3 draft tokens): 219.8 / 205.0 / 174.5 tok/s decode at 10k / 50k / 100k, client clock. Model, engine, format, activation precision and drafter all differ; coding quality untested. It shows the card can pass 200 tok/s, not that Radiance beats vLLM.
- **Radiance headroom trap:** 113 MiB of VRAM free at the sampled peak; Chrome and the desktop shell crashed about 7 minutes after the probe ended. VRAM is blamed from the timing only. Default `--gpu-headroom-mib` is 96.
- **Ornith 1.5 MXFP4 on the same vLLM image with the flag** and a DFlash drafter: 95.2 tok/s at 10k. No default-backend run, so no before and after.
- **200 tok/s** is my goal for a 35B, not a limit of the card.
- **Community model card** (`Capicua25x/Ornith-1.5-35B-A3B-MXFP4-Quark-RDNA4`, two R9700s, short prompts): about 22 tok/s on emulation, 92.5 with the flag and a drafter, 60.5 without. Their figures, a different setup.

**Do not claim**
- that the flag's output is correct; that AMD or vLLM recommends it; that MTP works with it; anything past 100k; that Radiance beats vLLM; any 27B rate (three reports disagree); the OS release (not recorded for the run date, so no "Ubuntu 24.04").

**Links**
- Canonical article: https://dp-craft.github.io/r9700/articles/one-vllm-flag-moe-decode-gap/
- Request rows: https://github.com/dp-craft/r9700/tree/main/campaigns/perf/2026-11-04-1527-ornith15-radiance-vs-sly
- Image: `img/F1-feed-1080x1080.png` (alt text in `post.md`).

## 3. Subreddit checklist

- [ ] The post text is mine, written by me. If I ask an LLM for light grammar polish afterwards, I add one line saying so.
- [ ] Say it is self-purchased hardware and that I have no affiliation with AMD, vLLM, the image maintainers or the model publishers.
- [ ] Self-promotion stays within the subreddit's 1-in-10 norm; I have commented or posted elsewhere in the sub recently.
- [ ] The table goes in the post body; the canonical link once, at the end.
- [ ] Title plain and factual: no caps, no exclamation mark, no "up to" multiple. A pair with its condition is fine.
- [ ] Every ratio in my text has its two absolute values and the context depth on the same line.
- [ ] Say "speed result only, output not verified" in the body, not only in a comment.
