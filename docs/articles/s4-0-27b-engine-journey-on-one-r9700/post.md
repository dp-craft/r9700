<!-- post · S4.0 -->

One AMD Radeon AI PRO R9700 now runs a 27B coding model at about 80 tok/s with 145K tokens of context. In July I had 28 tok/s at 32K and did not know what a draft head was.

Five months and six runtimes sit between those two numbers, so the gap includes what I learned. With July's draft head switched on, the start is higher, and October is still faster at more than four times the depth. Prompt reading gained more than decode.

What paid: a small second model that drafts tokens for the big one to check, and kernels that run the 4-bit weights on the card's 8-bit matrix units.

What lost: two engines that were fast on the models they had been tested with. Mine has a different attention shape, and each fast path quietly fell back to a slow one.

And a test at short context would have picked the wrong engine: the build that won at depth lost at the start.

What I got wrong: I left a draft-acceptance setting on because it printed more tokens per second. On a real code review it was faster per token and took more than twice as long. Half of the output was the model repeating itself.

The catch: the fastest weight format is the least faithful 4-bit one I measured, and the article has the slower, closer option next to it.

The fast end: Qwen3.8-27B in MXFP4 on the Sly vLLM image with a DFlash2 drafter, one request at a time, a power-capped card with my desktop on it, mean of two cold requests.

https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/

#LocalLLM #ROCm #vLLM

---

**Image:** `img/F1-feed-1080x1350.png` (Figure 1, phone variant: the decode panel alone, three lines, 1080×1350 PNG; rendered 2026-12-04 from `img/F1-feed.svg`).

**Alt text:** Line chart of decode speed against prompt size on one AMD Radeon AI PRO R9700. July, Qwen3.6-27B on llama.cpp without a draft head: 29.8 tokens per second at 8K falling to 25.5 at 64K. September, Qwen3.8-27B on llama.cpp with its draft head: 67.4 at 8K falling to 35.4 at about 98K. October, Qwen3.8-27B MXFP4 on Sly vLLM with a drafter model: 100.2 at 10K and 80.5 at 145K.
