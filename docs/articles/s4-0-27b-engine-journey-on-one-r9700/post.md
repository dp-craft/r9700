<!-- post · S4.0 -->
Moving a 27B coding agent from 27.8 to 80.5 tok/s on one 32 GB R9700 took Qwen3.6→3.8, DFlash2, and four stages across six runtimes.

Between July and November 2026 we moved a dense 27B workflow on one self-purchased 32,624 MiB card:

- July (llama.cpp Vulkan b9950, Qwen3.6-27B): same-file MTP doubled 32K decode from 27.8 to 55.2 tok/s (716.7 prefill), while 163,840-ctx runs spilled 1,551–2,841 MiB to GTT.
- September (Qwen3.8-27B): hipfire stalled past 32,768 tokens with 7/19 wedged boots, while vllm-radiance 0.9.3 held flat decode (44.32 tok/s at 98K) to overtake llama.cpp b10909 (67.40 to 35.43 tok/s) at 40K.
- October stability (Sly 1.6.0, ROCm 10.1): HIP_FORCE_DEV_KERNARG=0 cleared bit-44 PCIe BAR faults (3/3 clean boots on kernel 7.0.0-34).
- October throughput (Sly 1.9.1, kernel 7.0.0-38): MXFP4, fp8 KV, and DFlash2 (k=7) sustained 80.5 tok/s decode and 2,125 tok/s prefill at 145K (262,000 ctx, temp 0.2).

The trap was Cactus tolerance: default δ 0.5 printed tokens faster (92.0 vs 55.8 tok/s) yet stretched multi-turn blind code-review wall time 2.4× (5,337 vs 2,182 s) in repetition loops. Setting CACTUS_DELTA=0 stopped loops, leaving an MXFP4 KLD tradeoff (0.056–0.066 vs 0.0079 IQ4R-L-V4) while n=1 November checks (Sly 1.14.1 saving 2,381 MiB VRAM) await full depth sweeps.

Full tables, launch flags, and November n=1 checks:
https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/

#LocalLLM #ROCm #AMD

---

**Image:** No image attached yet; intended visual is a depth-versus-decode curve comparing September llama.cpp b10909 (Qwen3.8-27B-UD-Q4_K_XL, q8_0 KV), September vllm-radiance 0.9.3, and October Sly vLLM 1.9.1 DFlash2 (δ 0) from 8,000 to 145,000 tokens, to be rendered before publication.

**Alt text:** Depth-versus-decode comparison on one 32 GB AMD Radeon AI PRO R9700 from 8,000 to 145,000 context tokens: September llama.cpp b10909 slows from 67.40 to 35.43 tok/s by 98,000 tokens, vllm-radiance 0.9.3 holds flat between 42.11 and 50.56 tok/s through 98,000 tokens, and Sly vLLM 1.9.1 with DFlash2 (δ 0) decodes between 73.9 and 100.2 tok/s through 145,000 tokens.
