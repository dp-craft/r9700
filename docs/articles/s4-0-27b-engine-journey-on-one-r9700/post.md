<!-- post · S4.0 -->

One AMD Radeon AI PRO R9700 now runs a 27B coding model at about 80 tok/s with 145K tokens of context. In July it gave me 28 tok/s at 32K.

Five months and six runtimes sit between those two numbers. Little of the gain came from tuning.

What paid: a small second model that drafts tokens for the big one to check, and a vLLM build with kernels written for this GPU family.

What lost: two engines that were fast on the models they had been tested with. Mine has a different attention shape, and each fast path quietly fell back to a slow one. At short context I would not have noticed, and I would have picked the wrong engine.

What I got wrong: I left a draft-acceptance setting on because it printed more tokens per second. On a real code review it was faster per token and took more than twice as long. Half of the output was the model repeating itself.

Is this one engine beating another? No. The two ends are different model generations, Qwen3.6-27B in July and Qwen3.8-27B now, so it is the history of one setup. And the fastest weight format is the least faithful 4-bit one I measured; the article has the slower, closer option next to it.

The fast end: Qwen3.8-27B in MXFP4 on the Sly vLLM image with a DFlash2 drafter, one request at a time, a power-capped card with my desktop on it, mean of two cold requests.

<ARTICLE-LINK>

#LocalLLM #ROCm #vLLM

---

**Image:** `img/F1-feed-1080x1350.png` (Figure 1, phone variant: the decode panel alone, three lines, 1080×1350 PNG; rendered 2026-12-03 from `img/F1-feed.svg`).

**Alt text:** Line chart of decode speed against prompt size on one AMD Radeon AI PRO R9700. July, Qwen3.6-27B on llama.cpp: 29.8 tokens per second at 8K, falling to 25.5 at 64K. September, Qwen3.8-27B on llama.cpp with a draft head: 67.4 at 8K, falling to 35.4 at about 98K. October, Qwen3.8-27B on Sly vLLM with a drafter model: 100.2 at 10K, 73.9 at 50K, 93.9 at about 98K and 80.5 at 145K.
