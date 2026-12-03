<!-- post · S5.4 -->

One vLLM flag took a 35B MoE model from 16.6 to 110.2 tok/s decode at 10k context on my AMD Radeon AI PRO R9700.

I expected the card to be the limit. It was not.

vLLM's default backend for this model's 4-bit expert weights unpacks every expert of every layer on every decode step. A model that uses a small share of its weights per token was paying for all of them. The clue was that the decode rate barely changed with context depth.

The fix is --moe-backend triton_unfused. Check your boot log for this line first:

Using 'EMULATION' Mxfp4 MoE backend

Is the flag free? No. Prompt reading gets slower, the gain shrinks at deep context, and I have not verified its output yet: the faster backend runs with a different activation precision than the checkpoint was built for, and all I have is a smoke test. Treat it as a speed result until you have compared outputs on your own prompts.

I also got two things wrong on the way. The bigger one: I wrote that no 35B setup would reach my speed goal on this card, and a different model on a different engine passed it the same day. Both are in the article, with every request and the commands.

Setup: vLLM 0.32.0 in the Sly 1.9.1 community image, amd/Qwen3.5-35B-A3B-MXFP4 with a DFlash drafter, one request at a time, 210 W cap, mean of 3 cold requests.

https://dp-craft.github.io/r9700/articles/one-vllm-flag-moe-decode-gap/

#vLLM #ROCm #LocalLLM

---

**Image:** `img/F1-feed-1080x1080.png` (Figure 1, phone variant: the 10k pair alone, two bars, 1080×1080 PNG, the prefill cost in the subtitle; rendered 2026-12-03 from `img/F1-feed.svg`).

**Alt text:** Two horizontal bars for one AMD Radeon AI PRO R9700 at 10k tokens of context, with a drafter model and one request at a time: the default MoE backend decodes at 16.6 tokens per second, the same model with the flag at 110.2, marked 6.6 times faster. The subtitle says prefill is 13.8 percent slower with the flag.
