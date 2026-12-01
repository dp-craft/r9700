Capping a reasoning model's thinking budget cut tokens and latency 40-55% with zero accuracy loss. Runaway generations went from 7.1% to 0%.

We ran Qwen3.6-27B (dense, Q4_K_M) through 14 hard agentic-coding tasks on an AMD Radeon AI PRO R9700, sweeping llama.cpp's --reasoning-budget flag, the hard cap on how many tokens a thinking model can burn before it has to answer.

What we found:

Deterministic accuracy stayed at 100% at every capped budget we tried (512, 1024, 2048). Capping cost nothing on tasks with a verifiable answer.
Open-ended judge quality wasn't a slope, it was a plateau. It rose from 512 to 1024, then flattened and dipped from there. Best score, 4.83/5, came from the cheapest budget past the knee (1024).
Every uncapped run showed a 7.1% runaway rate: the model thinking until it hit the generation ceiling and never answering. Every capped run, including the smallest cap, showed 0%.

The gotcha: --reasoning-budget 0 does not mean "don't think." On our build it meant uncapped, and it produced the most thinking of any config we tested (1736 tokens). If you want a model to skip thinking, that flag isn't it.

Honest caveat: this is reps=1 on ~50-100 token prompts. The fine ranking inside the plateau is noisy, and we haven't yet tested this at the 10-50K token context depth real agentic work actually runs at. That's next.

If your reasoning model's default is "think as long as it wants," you're paying for a free lunch nobody's serving you.

[full write-up ↓ / link in comments]

#LLM #LocalLLM #Inference #AIEngineering #ROCm

---
Corrected (2026-12-01):
- "40-55%" cut is INFERRED across rows: on Qwopus (jr-rb1024 vs jr-rb0), -42% total tokens and -56% ttfa; on unsloth vs uncapped B4 (-54% to -62% tokens, -59% to -73% ttfa), comparisons are confounded by changed draft flags.
- Runaways: 7.1% occurred on the three uncapped MTP-on cells (un-nmax5, un-pmin075, un-pmin05); the uncapped MTP-off cell (jr-rb0, Qwopus) showed 0%, and all capped cells showed 0%.
- Tasks & checkpoints: 14 hard reasoning and coding tasks (11 auto-graded, 3 judge-scored), not 14 agentic-coding tasks; jr-* is Jackrong/Qwopus3.6-27B-v1-preview (MTP off) and un-* is unsloth/Qwen3.6-27B-MTP (MTP on). min_p 0 was not sent during capture (server default 0.05 applied).
- Judge curve & rb0: on Qwopus, uncapped jr-rb0 (4.61) scored above 1024 (4.56) and 2048 (4.28); 1,736 think tokens was the most among Qwopus cells only, while uncapped MTP-on cells reached 2,957, 3,690, and 3,746. "--reasoning-budget 0 = uncapped" is OPEN (llama.cpp b9950 --help documents 0 as immediate end).
- Depth update (tested since; forthcoming depth follow-up at 64k/128k/132.9k): shallow free-lunch result holds at ~50-100 tokens only. At 64k, 27B 1024 trails 4096 by 11 pts (68/75/79 at 1024/2048/4096; 128k: 68/73/73; reps=2). At ~132.9k, 27B 4096 -> 16384 adds +0.3 pts (t=0.37, ns) for +60 s per reply, while Qwen3.6-35B-A3B gains (73.3 -> 77.5, t=-5.45).
- Tag correction: drop #ROCm or use #Vulkan — all runs used llama.cpp Vulkan/RADV b9950, not ROCm inference.
