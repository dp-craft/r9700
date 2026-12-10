<!-- post · S1.1 -->
On my R9700, deep in a long coding context, a growing conversation waited 14 s for its first token and a cold prompt of about the same size waited 90 s. A benchmark that only sends cold prompts measures a request no coding agent makes.

That is one of eight rules I now measure by on this card. Each one came from a conclusion of mine that turned out wrong: a memory figure nobody had sampled, a ROCm build that loaded older libraries than the system had, a refused boot caused by a model one of my own coding-agent sessions had loaded on the same card, a health check that answered ok for a dead engine.

Each rule is now a check that runs before, during or after a measurement. Prove the card is free. Pin the build. Measure several depths on a conversation that grows. Sample memory. Watch for silent faults. Keep interrupted runs out. Say for every number whether it was measured, derived or claimed.

The rules did not stop every later mistake. They make one findable, and every correction is dated where it was made.

The method page, with the box, today's software stack and the incident behind each rule: <ARTICLE-LINK>

#LocalLLM #AMD #Benchmarking

---

**Image:** F3 feed variant, `img/F3-feed-1080x1080.png` (1080 x 1080). The owner may choose no image.

**Alt text:** Two bars at about 131K to 136K tokens of context on one AMD R9700 with Qwen3.8-27B. A cold prompt with nothing cached waited 90.5 seconds for its first token. The ninth turn of a growing conversation, with 115,280 of its 131,017 tokens cached, waited 14.3 seconds.
