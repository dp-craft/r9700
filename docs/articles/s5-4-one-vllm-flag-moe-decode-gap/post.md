<!-- post · S5.4 · image: img/F1-feed-1080x1080.png -->

One vLLM flag took a 35B-A3B MXFP4 MoE model from 16.6 to 110.2 tok/s decode at 10k context on a single AMD Radeon AI PRO R9700.

vLLM's default MoE backend for this MXFP4 checkpoint, EMULATION, expands every expert of every layer to BF16 on every step, so routing a few experts still paid for all of them. Adding --moe-backend triton_unfused avoids that path, cutting 10k decode step time about 6.5× (6.6× decode tok/s with the drafter). Mechanism comes from reading the code; speed-up is measured.

Check your server log for: Using 'EMULATION' Mxfp4 MoE backend

The gain narrows with context and prefill slows with the flag, so it is not a free switch. We print all three depths, every request, and the break-even reply length.

Caveat: the faster backend runs BF16 activations instead of the checkpoint's quantized ones, and its single sanity prompt hit the 300-token cap mid-thought with no final answer. Treat it as a speed result until greedy token-agreement parity is checked.

The article also notes a different 35B setup on native Radiance that cleared our decode target at 10k and 50k context (different model, engine, quant, drafter; quality untested).

Setup: Sly 1.9.1 (vLLM 0.32.0), amd/Qwen3.5-35B-A3B-MXFP4 with DFlash, one request at a time, 210 W cap, cold prompts, mean of 3 requests per depth.

Full stack, commands, and per-request JSONL data: https://dp-craft.github.io/r9700/articles/one-vllm-flag-moe-decode-gap/

#vLLM #ROCm

---

**Image:** `img/F1-feed-1080x1080.png` (Figure F1, phone variant: the 10k pair alone, two bars, 1080×1080 PNG,
prefill cost in the subtitle, drafter and one-request-at-a-time conditions in the footer; re-rendered 2026-12-01,
source `img/F1-feed.svg`).

**Alt text:** Two horizontal bars for one AMD R9700 at 10k tokens of context, with a speculative-decoding drafter and one request at a time: the default MoE backend decodes at 16.6 tokens per second, the triton_unfused backend at 110.2, marked 6.6× faster. Subtitle: prefill is 13.8% slower with the flag.
