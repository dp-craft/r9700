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
Corrected (2026-12-01):
- "2.25x" (70.3 vs 31.1 tok/s, INFERRED ratio at reps=1) compares two different fine-tunes (unsloth/Qwen3.6-27B-MTP-Q4_K_M vs Jackrong/Qwopus3.6-27B-v1-preview-Q4_K_M), not two builds of one model; same-file MTP on/off at 32K is 2.0x (27.8 -> 55.2 tok/s, MEASURED).
- "Zero accuracy cost" / "100% task accuracy" covers the 11 deterministic tasks on capped configs (3 open-ended tasks are judge-scored; two uncapped MTP-on configs scored 91% at n=1). MTP is not output-preserving (35B MoE diverges at fixed seed, n=1; 27B untested at temp 0.6) and on the 35B MoE slows 4-stream decode 8–15% (-8% Vulkan/f16) and loses net wall time at 200K for short replies.
- Peak VRAM is 18,707–18,718 MiB (18.3 GiB) MTP-off and 20,321–20,652 MiB (19.8–20.2 GiB) MTP-on ("under 21 GiB" holds; the ~1.6 GiB delta crosses checkpoints; same-file delta at 32K is ~1.4 GiB).
- Runaways: 7.1% occurred on the three uncapped MTP-on cells; the uncapped MTP-off cell (jr-rb0, Qwopus) showed 0%, and all capped cells showed 0%. ("40-55%" is INFERRED across rows.)
- Stack of record: llama.cpp Vulkan b9950, kernel 6.17, ROCm 7.x as of July 2026 (box now runs ROCm 10.1, kernel 7.0.0-38-generic, llama.cpp b11448; not re-measured there).
- Depth update (--reasoning-budget 2048 superseded): in the forthcoming depth follow-up (64k/128k/132.9k), 27B scored 68/75/79 at 64k and 68/73/73 at 128k (1024/2048/4096, reps=2); at ~132.9k, 4096 -> 16384 moved 27B by +0.3 pts (t=0.37, ns) for +60 s per reply.
