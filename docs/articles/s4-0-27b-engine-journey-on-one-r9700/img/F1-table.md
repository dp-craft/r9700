| prompt size (tokens) | July: llama.cpp, Qwen3.6 — decode (tok/s) | July: llama.cpp + draft head — decode (tok/s) | September: llama.cpp + draft head — decode (tok/s) | October: Sly vLLM + drafter — decode (tok/s) |
|---|--:|--:|--:|--:|
| 8K | 29.8 | — | 67.4 | — |
| 10K | — | — | — | 100.2 |
| 20K | — | — | 57.4 | — |
| 32K | 27.8 | 55.2 | — | — |
| 40K | — | — | 49.5 | — |
| 50K | — | — | — | 73.9 |
| 64K | 25.5 | — | — | — |
| 100K | — | — | 35.4 | 93.9 |
| 150K | — | — | — | 80.5 |

Statistic: mean of 2 rows (kind=request); mean of 3 rows (kind=request).

| prompt size (tokens) | July: llama.cpp, Qwen3.6 — prefill (prompt reading) (tok/s) | July: llama.cpp + draft head — prefill (prompt reading) (tok/s) | September: llama.cpp + draft head — prefill (prompt reading) (tok/s) | October: Sly vLLM + drafter — prefill (prompt reading) (tok/s) |
|---|--:|--:|--:|--:|
| 8K | 831 | — | 890 | — |
| 10K | — | — | — | 3,236 |
| 20K | — | — | 882 | — |
| 32K | 756 | 717 | — | — |
| 40K | — | — | 805 | — |
| 50K | — | — | — | 2,797 |
| 64K | 666 | — | — | — |
| 100K | — | — | 637 | 2,416 |
| 150K | — | — | — | 2,125 |

Statistic: mean of 2 rows (kind=request); mean of 3 rows (kind=request).
