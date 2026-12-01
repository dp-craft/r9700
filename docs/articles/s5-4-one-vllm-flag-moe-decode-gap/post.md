<!-- post · S5.4 · image: img/F1-feed-1080x1080.png -->

One vLLM flag took a 35B-A3B MXFP4 MoE model from 16.6 to 110.2 tok/s decode at 10k context on a single AMD Radeon AI PRO R9700.

The card was the same in both runs. vLLM's default MoE backend for this MXFP4 checkpoint, EMULATION, expands every expert of every layer to BF16 on every step, so a model that routes each token to a few experts paid for all of them each time. Adding --moe-backend triton_unfused avoids that path, cutting decode step time about 6.5× (6.6× decode tok/s at 10k with the drafter). The mechanism comes from reading the code; the speed-up is measured.

To see whether you are on that path, search the server log for: Using 'EMULATION' Mxfp4 MoE backend

The gain narrows with context, and prefill gets slower with the flag, so it is not a free switch. We print all three depths in the article, every request, and the reply length at which the flag starts to pay.

Caveat: the faster backend runs BF16 activations instead of the checkpoint's quantized ones, and its single sanity prompt hit the 300-token limit mid-thought with no final answer. Treat it as a speed result until a greedy token-agreement check against the default is done; the article says what that check is.

The article also notes a different 35B setup on native Radiance that cleared our decode target on this card at 10k and 50k context (different model, engine, quant and drafter; coding quality untested).

Setup: a community vLLM build for RDNA4 (Sly 1.9.1, vLLM 0.32.0), amd/Qwen3.5-35B-A3B-MXFP4 with a speculative-decoding drafter (DFlash), one request at a time, power cap 210 W, cold prompts, mean of 3 requests per depth.

Full stack, commands, and per-request JSONL data: https://dp-craft.github.io/r9700/articles/one-vllm-flag-moe-decode-gap/

#vLLM #ROCm

---

**Image:** `img/F1-feed-1080x1080.png` (Figure F1, phone variant: the 10k pair alone, two bars, 1080×1080 PNG,
prefill cost in the subtitle, drafter and one-request-at-a-time conditions in the footer; re-rendered 2026-12-01,
source `img/F1-feed.svg`).

**Alt text:** Two horizontal bars for one AMD R9700 at 10k tokens of context, with a speculative-decoding drafter and one request at a time: the default MoE backend decodes at 16.6 tokens per second, the triton_unfused backend at 110.2, marked 6.6× faster. Subtitle: prefill is 13.8% slower with the flag.
