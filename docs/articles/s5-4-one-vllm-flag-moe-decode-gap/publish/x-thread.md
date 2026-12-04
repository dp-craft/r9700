# X thread: S5.4 (version 3)

Five posts, each at most 280 characters as X counts them (a link counts as 23). Attach `img/F1-feed-1080x1080.png` to post 1, with the alt text from `post.md`. No hashtags, no thread emoji. Post them as one thread, replies in order.

## Post 1 (250 characters)

One vLLM flag took a 35B MoE model from 16.6 to 110.2 tok/s decode at 10k context on my AMD Radeon AI PRO R9700.

amd/Qwen3.5-35B-A3B-MXFP4 with a DFlash drafter, one request at a time, mean of 3 cold requests.

The flag: --moe-backend triton_unfused

Image: `img/F1-feed-1080x1080.png`. Alt text: Two horizontal bars for one AMD Radeon AI PRO R9700 at 10k tokens of context, with a drafter model and one request at a time: the default MoE backend decodes at 16.6 tokens per second, the same model with the flag at 110.2, marked 6.6 times faster. The subtitle says prefill is 13.8 percent slower with the flag.

## Post 2 (272 characters)

Why: on this card vLLM's default backend for the 4-bit experts is EMULATION. It unpacks all 256 experts of every layer to 16-bit on every decode step.

So decode sat at about 16 tok/s at 10k and 100k alike. With the flag a step took about 27 ms, not 173 (derived, at 10k).

## Post 3 (273 characters)

It is not free. Prompt reading is 14 to 21% slower, and the decode gain shrinks with depth: 15.8 to 67.3 tok/s at 100k.

A cold request with a 256-token reply at 100k went from 43.1 to 34.7 s. By my estimate, replies under about 88 tokens there are faster without the flag.

## Post 4 (276 characters)

Not checked: output. The flag's backend keeps activations in 16-bit where the checkpoint was built for 4-bit; my only check is a smoke test that ran out of tokens.

No valid numbers without a drafter, none for batching or past 100k. One boot per backend, 3 requests per depth.

## Post 5 (263 characters)

Check your boot log for:
Using 'EMULATION' Mxfp4 MoE backend

If it is there, try the flag and compare outputs on your own prompts. vLLM 0.32.0 in the Sly 1.9.1 image, 210 W cap.

Every request, the commands and the two things I got wrong:
https://dp-craft.github.io/r9700/articles/one-vllm-flag-moe-decode-gap/
