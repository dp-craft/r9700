| context | EMULATION (default) — request time (s) | triton_unfused — request time (s) |
|---|--:|--:|
| 10k | 17.1 | 4.4 |
| 50k | 27.0 | 16.0 |
| 100k | 42.7 | 34.6 |

Statistic: INFERRED: T(n) = TTFT + (n − 1) / decode with TTFT = mean `ttft_s` (1.77007, 3 rows), decode = mean client-clock decode (gen_tokens − 1) / (total_s − ttft_s) (16.6434); value at n = 256 (kind=request); INFERRED: T(n) = TTFT + (n − 1) / decode with TTFT = mean `ttft_s` (10.4056, 3 rows), decode = mean client-clock decode (gen_tokens − 1) / (total_s − ttft_s) (15.3704); value at n = 256 (kind=request); INFERRED: T(n) = TTFT + (n − 1) / decode with TTFT = mean `ttft_s` (13.2546, 3 rows), decode = mean client-clock decode (gen_tokens − 1) / (total_s − ttft_s) (92.8863); value at n = 256 (kind=request); INFERRED: T(n) = TTFT + (n − 1) / decode with TTFT = mean `ttft_s` (2.05377, 3 rows), decode = mean client-clock decode (gen_tokens − 1) / (total_s − ttft_s) (110.18); value at n = 256 (kind=request); INFERRED: T(n) = TTFT + (n − 1) / decode with TTFT = mean `ttft_s` (26.6287, 3 rows), decode = mean client-clock decode (gen_tokens − 1) / (total_s − ttft_s) (15.8405); value at n = 256 (kind=request); INFERRED: T(n) = TTFT + (n − 1) / decode with TTFT = mean `ttft_s` (30.8467, 3 rows), decode = mean client-clock decode (gen_tokens − 1) / (total_s − ttft_s) (67.2746); value at n = 256 (kind=request).

| context | EMULATION (default) — measured total (s) | triton_unfused — measured total (s) |
|---|--:|--:|
| 10k | 17.1 | 4.4 |
| 50k | 27.1 | 16.1 |
| 100k | 43.1 | 34.7 |

Statistic: mean of 3 rows (kind=request).

| derived / annotated | series | x | printed | provenance |
|---|---|---|---|---|
| annotation (crossing) | EMULATION (default) | 10k | pays after ~7 tokens (INFERRED) | INFERRED |
| annotation (crossing) | EMULATION (default) | 50k | pays after ~53 tokens (INFERRED) | INFERRED |
| annotation (crossing) | EMULATION (default) | 100k | pays after ~88 tokens (INFERRED) | INFERRED |
