> **SUPERSEDED / ARCHIVED (2026-12-01):** This post is an archived duplicate of **[2026-07-16-assumptions-vs-reality.md](../2026-07-16-assumptions-vs-reality.md)** (and its [LinkedIn post](2026-07-16-assumptions-vs-reality.md)), which covers the same `2026-07-13` sweep and MTP-draft refutation. Original post text is preserved below with key corrections:
> - "Uncapped runs had a 7.1% runaway rate" / "confirmed by a follow-up run": 7.1% occurred on the three uncapped **MTP-on** cells (`unsloth/Qwen3.6-27B-MTP`), while the uncapped **MTP-off** cell (`jr-rb0`, `Qwopus3.6-27B-v1-preview`) showed 0%. The follow-up refuted the draft knobs, not the MTP-on vs uncapped confound at n=1.
> - `--reasoning-budget 2048` & "10-50K ... That's next": overtaken by the forthcoming depth follow-up (64k/128k/132.9k) — 27B scored `68/75/79` at 64k and `68/73/73` at 128k (`1024/2048/4096`, `reps=2`), and `+0.3` pts (`t=0.37`, `ns`) for `+60 s` (`4096 -> 16384`) at ~132.9k. (All runs used `llama.cpp` Vulkan `b9950`, not ROCm inference.)

Capping a reasoning model's thinking tokens cut latency and token cost 40-55% with zero accuracy loss. We didn't believe it either, so we tried to break it.

Setup: Qwen3.6-27B on an AMD R9700 (RDNA4, 32GB), llama.cpp Vulkan, 14 hard agentic-coding tasks, blind LLM judging.

What held up:
Deterministic accuracy stayed at 100% at every capped budget down to 512 tokens. Judge quality plateaus, it doesn't slope, best score (4.83/5) landed at the cheapest capped point, 1024 tokens. Uncapped runs had a 7.1% runaway rate: the model thinking to the token ceiling and never answering.

Here's the part we're actually proud of. Our first read blamed the runaways on MTP (multi-token prediction / speculative decode) draft-tuning knobs, since the bad cells overlapped with MTP configs. We tested that claim directly. It was wrong. Those knobs gate draft depth and speed, not reasoning length. The real cause, confirmed by a follow-up run, was simply the missing budget cap. We're publishing the correction alongside the finding.

Gotcha: --reasoning-budget 0 means uncapped on this build, not "don't think."

Caveat: reps=1, so the fine ranking inside the plateau (1024 vs 2048) is noise-level. Every task here is shallow (50-100 prompt tokens) against a real target of 10-50K agentic context. That's next.

Recommended: --reasoning-budget 2048 for real agentic depth, 1024 as the economy option once validated at your context length. Never 0.

A benchmark you can trust is one that looks for reasons its own conclusion might be wrong.

[full write-up ↓ / link in comments]

#LLM #LocalLLM #AMD #ROCm #Inference #AIEngineering
