We published the wrong root cause first. Then we tested it and corrected it in the open.

Benchmarking Qwen3.6-27B reasoning-budget tuning on an AMD R9700, four assumptions we walked in with didn't survive contact with the data:

"--reasoning-budget 0 means no thinking." Wrong — 0 means uncapped, and it produced 1,736 thinking tokens, more than our 2048 cap. Zero is the opposite of off.

"MTP draft-tuning caused the runaway replies." Wrong. Every uncapped config ran away at exactly 7.1% regardless of draft settings. Every capped config: 0%. The draft params are live, they just gate draft depth/speed, not reasoning length. We inferred causality from correlation, then a follow-up run refuted it.

"The built-in truncated_thinking flag will catch runaways." It reported 0% on cells we measured at 7.1%. Our explicit signal (finish_reason=length AND no answer) caught what the framework's own flag missed.

The fix that actually holds: cap the thinking budget. 100% deterministic accuracy across every capped config, 40-55% fewer tokens, 0% runaways. That part was never in question — what we got wrong was the story about why things failed before capping.

Caveat: this is reps=1 on shallow (50-100 token) prompts. The fine ranking inside the safe plateau is noise; the plateau itself and the runaway pattern are not.

Every number here is tagged MEASURED, CLAIMED, or INFERRED. That's not paperwork — it's what let us catch our own wrong causal story before it shipped in someone's config.

[full write-up ↓ / link in comments]

#LLM #LocalLLM #AMD #ROCm #AIEngineering

---
Corrected (2026-12-01):
- 1,736 thinking tokens (jr-rb0) is below 2,048, NOT "more than our 2048 cap" — it exceeded only Qwopus's own jr-rb2048 (1,262), while three uncapped MTP-on cells (unsloth) reached 2,957, 3,690, and 3,746 tokens.
- Runaways: 7.1% occurred on the three uncapped MTP-on configs (un-nmax5, un-pmin075, un-pmin05); the uncapped MTP-off config (jr-rb0, Qwopus) showed 0%. The draft-knob refutation stands, and at n=1 the data cannot separate "uncapped" from "uncapped with MTP on" (INFERRED). The truncated_thinking flag finding stands.
- Checkpoints & stats: the two builds are two different checkpoints (Qwopus3.6-27B-v1-preview vs unsloth/Qwen3.6-27B-MTP), tasks are 14 reasoning and coding tasks (11 auto-graded, 3 judge), 40-55% fewer tokens is INFERRED across rows, min_p 0 was not sent in capture (server default 0.05 applied), and rb0 = uncapped is OPEN vs b9950 --help ("immediate end").
- Depth update (tested since; forthcoming depth follow-up at 64k/128k/132.9k): at 64k, 27B scored 68/75/79 at 1024/2048/4096 (reps=2); at 128k, 68/73/73; at ~132.9k, 4096 -> 16384 moved 27B by +0.3 pts (t=0.37, ns) for +60 s per reply. Runs used llama.cpp Vulkan b9950, not ROCm inference.
