# X (Twitter) Thread — S4.0

Every post verified ≤280 characters.

## Post 1 (248 chars)
Moving a dense 27B coding agent from 27.8 to 80.5 tok/s on one 32 GB AMD R9700 took Qwen3.6 -> 3.8, DFlash2 drafting, and four stages across six runtimes (llama.cpp, hipfire, host vLLM, vllm-radiance, Sly vLLM, native Radiance).

What broke at each step:

## Post 2 (268 chars)
July (llama.cpp Vulkan b9950, Qwen3.6-27B): same-file MTP doubled 32K decode (27.8 -> 55.2 tok/s) and prefix reuse cut 32K TTFT 13.7× (42.66 -> 3.12 s).

Sept (Qwen3.8-27B): hipfire hit a 73K prefill cliff + 37% GPU hangs; vllm-radiance proved flat decode to 98K.

## Post 3 (267 chars)
Oct (Sly vLLM + ROCm 10.1): MXFP4 + fp8 KV + DFlash2 hit 80.5 tok/s decode and 2,125 tok/s prefill at 145K.

Two fixes made it usable:
- HIP_FORCE_DEV_KERNARG=0 stopped bit-44 PCIe BAR memory faults.
- CACTUS_DELTA=0 stopped loops (2.4× faster blind review wall time).

## Post 4 (244 chars)
Open Nov tradeoff: MXFP4 carries 7.1×-8.3× higher KL divergence than IQ4R-L-V4 on native Radiance (0.056-0.066 vs 0.0079).

Full report, tables, exact flags, and raw data:
https://dp-craft.github.io/r9700/articles/27b-engine-journey-on-one-r9700/

#LocalLLM
