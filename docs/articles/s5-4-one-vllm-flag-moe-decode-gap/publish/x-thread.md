# X (Twitter) Thread — S5.4

Attach `img/F1-feed-1080x1080.png` to Post 1. Every post verified ≤280 characters.

## Post 1 (248 chars)
One vLLM flag took a 35B-A3B MXFP4 MoE from 16.6 to 110.2 tok/s decode at 10k context on a single AMD R9700 (6.6×, mean of 3, DFlash drafter, concurrency 1).

At 100k: 15.8 -> 67.3 tok/s (4.2×).

Flag: --moe-backend triton_unfused

[Attach img/F1-feed-1080x1080.png]

## Post 2 (266 chars)
Why it stalled: vLLM's default EMULATION backend on RDNA4 expands all 256 MXFP4 experts to BF16 on every forward pass (~96 GB/step, ~173 ms/step).

triton_unfused drops step time to ~27 ms at 10k and grows the KV pool 305,666 -> 448,702 tokens, at -13.7% to -21.5% prefill.

## Post 3 (267 chars)
Caveats before using it:
- Speed result only: activations switch from MXFP4 to BF16 and output correctness is not yet checked past a sanity prompt.
- Cold prompts under ~88 output tokens at 100k lose on total time due to slower prefill.
- Single stream, 3 depths, n=3.

## Post 4 (221 chars)
Full write-up with all 5 figures, per-request rows, exact Sly 1.9.1 / vLLM 0.32.0 commands, and raw JSONL in the public repo:
https://dp-craft.github.io/r9700/articles/one-vllm-flag-moe-decode-gap/

#vLLM
