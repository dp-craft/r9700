| context | default backend — reading the prompt (time to first token) (s) | with the flag — reading the prompt (time to first token) (s) |
|---|--:|--:|
| 10k | 1.8 | 2.1 |
| 50k | 10.4 | 13.3 |
| 100k | 26.6 | 30.8 |

Statistic: mean of 3 rows (kind=request).

| context | default backend — generating the reply (s) | with the flag — generating the reply (s) |
|---|--:|--:|
| 10k | 15.4 | 2.3 |
| 50k | 16.7 | 2.8 |
| 100k | 16.4 | 3.8 |

Statistic: INFERRED: total_s − ttft_s per row; mean of 3 rows (kind=request).

| derived / annotated | series | x | printed | provenance |
|---|---|---|---|---|
| annotation (difference) | with the flag | 10k | +0.28 s to read the prompt (INFERRED) | INFERRED |
| annotation (difference) | with the flag | 50k | +2.85 s to read the prompt (INFERRED) | INFERRED |
| annotation (difference) | with the flag | 100k | +4.22 s to read the prompt (INFERRED) | INFERRED |
| total (total) | default backend | 10k | 17.1 s | MEASURED |
| total (total) | default backend | 50k | 27.1 s | MEASURED |
| total (total) | default backend | 100k | 43.1 s | MEASURED |
| total (total) | with the flag | 10k | 4.4 s | MEASURED |
| total (total) | with the flag | 50k | 16.1 s | MEASURED |
| total (total) | with the flag | 100k | 34.7 s | MEASURED |
