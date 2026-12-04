# X thread: S4.0 (version 3)

Five posts, each at most 280 characters as X counts them (a link counts as 23). Attach `img/F1-feed-1080x1350.png` to post 1, with the alt text from `post.md`. No hashtags, no thread emoji. Post them as one thread, replies in order.

## Post 1 (252 characters)

One AMD Radeon AI PRO R9700 now serves a dense 27B coding model at about 80 tok/s decode with 145K tokens of context. In July, on llama.cpp, I had 28 tok/s at 32K.

Qwen3.8-27B in MXFP4 on the Sly vLLM image with a drafter model, one request at a time.

Image: `img/F1-feed-1080x1350.png`. Alt text: Line chart of decode speed against prompt size on one AMD Radeon AI PRO R9700. July, Qwen3.6-27B on llama.cpp without a draft head: 29.8 tokens per second at 8K falling to 25.5 at 64K. September, Qwen3.8-27B on llama.cpp with its draft head: 67.4 at 8K falling to 35.4 at about 98K. October, Qwen3.8-27B MXFP4 on Sly vLLM with a drafter model: 100.2 at 10K and 80.5 at 145K.

## Post 2 (271 characters)

What paid: a drafter model, 3.8 to 5.3 times the decode of the same server without it, and, as I read it, kernels that run the 4-bit weights on the card's 8-bit matrix units.

What lost: hipfire and stock vLLM. Their fast paths did not cover this model's attention shape.

## Post 3 (267 characters)

Two things a short test got wrong.

The first vLLM build lost to llama.cpp at 8K; the curves crossed near 38K.

A relaxed draft-acceptance setting was 65% faster per token, and a real code review took 2.4 times as long. Half the output was the model repeating itself.

## Post 4 (260 characters)

The catch: every MXFP4 run sits 7 to 8 times further from the 8-bit reference (KL divergence, 128 prompts) than IQ4R-L-V4 on native Radiance, the closest 4-bit file I have.

No coding-task comparison across formats yet. Single requests, two or three per depth.

## Post 5 (233 characters)

Setup: vllm-sly-radiance:1.9.1-rocm10.1, RedHatAI/Qwen3.8-27B-MXFP4, DFlash2 drafter with 7 draft tokens, fp8 KV, RADIANCE_CACTUS_DELTA=0, 210 W cap.

Every request row, the launch config and what I got wrong:
https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/
