| context | EMULATION (default) — reading the prompt (TTFT) (s) | triton_unfused — reading the prompt (TTFT) (s) |
|---|--:|--:|
| 10k | 1.8 | 2.1 |
| 50k | 10.4 | 13.3 |
| 100k | 26.6 | 30.8 |

Statistic: mean of 3 rows (kind=request).

| context | EMULATION (default) — generating the rest of the 256 tokens (s) | triton_unfused — generating the rest of the 256 tokens (s) |
|---|--:|--:|
| 10k | 15.4 | 2.3 |
| 50k | 16.7 | 2.8 |
| 100k | 16.4 | 3.8 |

Statistic: INFERRED: total_s − ttft_s per row; mean of 3 rows (kind=request).

| derived / annotated | series | x | printed | provenance |
|---|---|---|---|---|
| annotation (difference) | triton_unfused | 10k | +0.28 s prompt time with the flag (INFERRED) | INFERRED |
| annotation (difference) | triton_unfused | 50k | +2.85 s prompt time with the flag (INFERRED) | INFERRED |
| annotation (difference) | triton_unfused | 100k | +4.22 s prompt time with the flag (INFERRED) | INFERRED |
| total (total) | EMULATION (default) | 10k | 17.1 s | MEASURED |
| total (total) | EMULATION (default) | 50k | 27.1 s | MEASURED |
| total (total) | EMULATION (default) | 100k | 43.1 s | MEASURED |
| total (total) | triton_unfused | 10k | 4.4 s | MEASURED |
| total (total) | triton_unfused | 50k | 16.1 s | MEASURED |
| total (total) | triton_unfused | 100k | 34.7 s | MEASURED |
