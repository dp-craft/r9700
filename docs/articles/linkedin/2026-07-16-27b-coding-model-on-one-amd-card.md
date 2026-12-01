70 tok/s decode on a dense 27B coding model, on one 32GB AMD card, at 100% task accuracy.

We ran Qwen3.6-27B (Q4_K_M) through llama.cpp Vulkan on an AMD Radeon AI PRO R9700 (RDNA4, gfx1201). No NVIDIA, no multi-GPU, stock ROCm 7.x.

The finding that surprised us: MTP (multi-token prediction, llama.cpp's built-in speculative decode) is not a speed/quality trade-off here. It's just free.

Same context, same sampling, same reasoning-budget cap, two GGUF builds:

MTP off: 31 tok/s decode, 100% accuracy, judge score 4.56/5
MTP on: 70 tok/s decode, 100% accuracy, judge score 4.83/5

That's 2.25x the decode speed with zero accuracy cost and the best quality score in the whole sweep. Cost: about 1.6 GiB more VRAM. Against a 32 GB card, that's nothing. Peak usage stayed under 21 GiB, no spill, no throttling.

The other lever worth stealing: capping the thinking budget (--reasoning-budget) cut tokens and latency by 40-55% with zero accuracy loss, and dropped runaway generations (thinking straight through the token ceiling without answering) from 7.1% to 0%.

Caveat we're not glossing over: this is reps=1, on shallow ~50-100 token prompts. Real agentic context (10-50K tokens) is the next test.

Recommended starting point: MTP on, --reasoning-budget 2048 for real workloads, KV cache f16, ctx 32768.

[full write-up ↓ / link in comments]

#LocalLLM #AMD #ROCm #LLMInference #AIEngineering

---
Update (2026-12-01):
- "2.25x" compared two different Qwen3.6-27B fine-tunes (unsloth MTP vs Jackrong Qwopus); same-file MTP on/off at 32K is 2.0x (27.8 -> 55.2 tok/s).
- "100% accuracy" covers the 11 deterministic tasks on capped runs; MTP is not output-preserving and on 35B-A3B costs wall time at 200K (short replies) and 8–15% decode at 4 streams.
- 7.1% runaways occurred only on the three uncapped MTP-on runs (uncapped MTP-off and all capped runs showed 0%).
- Long-context follow-up (superseding the 2048 default): at 64k, 27B scored 68/75/79 (1024/2048/4096); at 128k, 68/73/73; at ~132.9k, 4096 -> 16384 added +0.3 pts for +60 s/reply. Runs used llama.cpp Vulkan b9950, not ROCm. Full dated errata in the canonical write-up.
