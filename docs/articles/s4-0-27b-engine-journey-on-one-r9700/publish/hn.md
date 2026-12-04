# Hacker News submission card: S4.0 (version 3)

- **Submission type:** a normal link submission. Never "Show HN": that is for things people can run or try, not for
  articles.
- **URL:** `https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/`
- **Title** (the article's own title, 70 characters, under HN's 80; no editorializing):
  `A 27B coding model on one AMD card: 80 tok/s at 145K tokens of context`

## Optional author comment (only if I submit it myself)

This is five months of serving a dense 27B coding model on one self-purchased AMD Radeon AI PRO R9700 (32 GB, gfx1201), across llama.cpp, hipfire, stock vLLM, a vLLM build with Radiance kernels, the Sly vLLM image and the native Radiance engine. Where I ended: Qwen3.8-27B in MXFP4 on the Sly image with a separate drafter model, one request at a time, about 80 tok/s decode and about 2,100 tok/s prompt reading at 145K tokens; the gain came from the drafter and from kernels that run the 4-bit weights on the card's 8-bit matrix units, not from tuning.

The biggest caveat: every MXFP4 run sits 7 to 8 times further from the 8-bit reference model than the closest 4-bit file I measured (KL divergence on 128 short prompts), and I have not compared the formats on coding tasks. The rates are single requests, two or three per depth, and with a drafter two identical requests can differ by a fifth. Every request row and launch config is in the public repo (https://github.com/dp-craft/r9700); if you know why the llama.cpp decode fell with depth while the vLLM build stayed flat, I would like to hear it.
