<!-- post · S4.0 -->
Moving a 27B coding agent from 27.8 to 80.5 tok/s on one 32 GB R9700 took Qwen3.6→3.8, DFlash2 drafting, and four runtimes.

Between July and November 2026 we moved a dense 27B workflow through four stacks on a single self-purchased 32,624 MiB card:

- July (llama.cpp Vulkan b9950, Qwen3.6-27B): 756.3 tok/s prefill and 27.8 tok/s autoregressive decode at 32K, rising to 55.2 tok/s decode (716.7 tok/s prefill) with MTP=1 and spilling 1,551–2,841 MiB into GTT near 133K.
- September (Qwen3.8-27B): llama.cpp b10909 (Q4_K_XL, q8_0 KV) slowed from 67.40 to 35.43 tok/s across 8K–98K; hipfire 0.3.0-beta hit 120.00 tok/s on short 512-cap prompts (ROCm 7.13) but stalled past 32,768 tokens, held zero multi-agent prefix cache, and wedged 7/19 (37%) draft-free boots; vllm-radiance 0.9.3 held flat decode (44.32 tok/s at 98K, crossing llama.cpp at 40K).
- October (Sly vLLM 1.6.0 / 1.9.1, ROCm 10.1): Sly 1.6.0 proved 3/3 clean Claude Code boots on kernel 7.0.0-34 once HIP_FORCE_DEV_KERNARG=0 cleared bit-44 PCIe BAR memory faults. Sly 1.9.1 (kernel 7.0.0-38) then sustained 80.5 tok/s decode and 2,125 tok/s prefill at 145K (262,000 ctx, temp 0.2) with MXFP4, fp8 KV, and DFlash2 (k=7).

The hidden trap was Cactus tolerance: default δ 0.5 printed tokens 65% faster on a multi-turn coding brief at temp 1.0 (92.0 vs 55.8 tok/s) yet took 2.4× longer end to end (5,337 vs 2,182 s) because repetition loops burned 49% of generated tokens. Disabling Cactus acceptance (RADIANCE_CACTUS_DELTA=0 via CACTUS_DELTA=0) stopped the loops at 55.8 tok/s, leaving one November tradeoff open: MXFP4 (0.056–0.066 KLD, 7.1×–8.3× higher than IQ4R-L-V4's 0.0079 KLD) and late-November n=1 capped-clock checks (Sly 1.14.1 saving 2,381 MiB VRAM) awaiting full concurrency validation.

Full tables, launch configurations, and late-November n=1 upgrade checks:
https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/

#LocalLLM #ROCm #AMD

---

**Image:** No image attached yet; intended visual is a depth-versus-decode curve comparing September llama.cpp b10909 (Qwen3.8-27B-UD-Q4_K_XL, q8_0 KV), September vllm-radiance 0.9.3, and October Sly vLLM 1.9.1 DFlash2 (δ 0) from 8,000 to 145,000 tokens, to be rendered before publication.

**Alt text:** Depth-versus-decode comparison on one 32 GB AMD Radeon AI PRO R9700 from 8,000 to 145,000 context tokens: September llama.cpp b10909 slows from 67.40 to 35.43 tok/s by 98,000 tokens, vllm-radiance 0.9.3 holds flat between 42.11 and 50.56 tok/s through 98,000 tokens, and Sly vLLM 1.9.1 with DFlash2 (δ 0) decodes between 73.9 and 100.2 tok/s through 145,000 tokens.
