# Hacker News submission card: S5.4 (version 3)

- **Submission type:** a normal link submission. Never "Show HN": that is for things people can run or try, not for
  articles.
- **URL:** `https://dp-craft.github.io/r9700/articles/one-vllm-flag-moe-decode-gap/`
- **Title** (the article's own title, 68 characters, under HN's 80; no editorializing):
  `One vLLM flag took a 35B MoE from 16.6 to 110.2 tok/s at 10k context`

## Optional author comment (only if I submit it myself)

I measured this on one self-purchased AMD Radeon AI PRO R9700 (32 GB, gfx1201) with vLLM 0.32.0 in a community ROCm image, serving amd/Qwen3.5-35B-A3B-MXFP4 with a DFlash drafter, one request at a time. On this card vLLM's default backend for the 4-bit experts is EMULATION, which unpacks all 256 experts of every layer to 16-bit on every decode step; with --moe-backend triton_unfused the derived step time fell from about 173 to about 27 ms at 10k context, and prompt reading got 14 to 21% slower.

The biggest caveat: the flag's backend keeps activations in 16-bit where the checkpoint was quantised for 4-bit, and I have not compared its outputs with the default backend yet, so this is a speed result only. It is also one boot per backend and three cold requests per depth, at 10k, 50k and 100k. Every request row and the launch commands are in the public repo (https://github.com/dp-craft/r9700); if you have measured output agreement between MXFP4 MoE backends, or know why vLLM captured no decode graph here when there was no drafter, I would like to hear it.
