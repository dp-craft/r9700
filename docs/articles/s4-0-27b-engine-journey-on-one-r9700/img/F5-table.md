| prompt size (tokens) | llama.cpp + draft head — decode (tok/s) | vllm-radiance 0.9.3 — decode (tok/s) |
|---|--:|--:|
| 8K | 67.4 | 42.1 |
| 20K | 57.4 | 43.4 |
| 40K | 49.5 | 50.6 |
| 100K | 35.4 | 44.3 |

Statistic: mean of 3 rows (kind=request).

| derived / annotated | series | x | printed | provenance |
|---|---|---|---|---|
| fit (power_law exponent) | llama.cpp + draft head | 100K | −0.25 | derived |
| fit (power_law R²) | llama.cpp + draft head | 100K | 0.96 | derived |
| fit (power_law exponent) | vllm-radiance 0.9.3 | 100K | 0.03 | derived |
| fit (power_law R²) | vllm-radiance 0.9.3 | 100K | 0.21 | derived |
| annotation (line_crossing) | llama.cpp + draft head | 38K | lines cross near 38K (derived) | derived |
