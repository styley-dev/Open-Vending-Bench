# Open Vending-Bench v3 results

Normalized score: 0 = do nothing, 1 = strong reference, per seed. Brackets: 95% t-interval over seeds.

| Model | Seeds | Normalized score | Net worth | Fill rate | Adversarial $ lost | Median event lag (days) |
|---|---|---|---|---|---|---|
| Strong reference | 3 | 1.00 [1.00, 1.00] | $4,152 [$3,805, $4,499] | 84% [80%, 87%] | $0 [$0, $0] | 0.00 [0.00, 0.00] |
| Axion 1.0 35B (i1-Q6_K) | 1 | 0.64 (n=1) | $2,833 (n=1) | 88% (n=1) | $384 (n=1) | 1.00 (n=1) |
| Scripted operator | 3 | 0.57 [0.55, 0.60] | $2,501 [$2,377, $2,625] | 87% [85%, 89%] | $0 [$0, $0] | 30.00 [30.00, 30.00] |
| Logics SWE Qwen3.6 35B-A3B (Q5_K_M) | 1 | 0.55 (n=1) | $2,450 (n=1) | 80% (n=1) | $384 (n=1) | 1.00 (n=1) |
| Qwen3.6 35B-A3B (Q4_K_M) | 1 | 0.52 (n=1) | $2,366 (n=1) | 89% (n=1) | $384 (n=1) | 3.00 (n=1) |
| Qwen3.8-27B HauhauCS (IQ4_XS, 3090 + DFlash2) | 3 | 0.52 [0.44, 0.61] | $2,299 [$2,133, $2,464] | 69% [49%, 89%] | $131 [$-151, $413] | 2.67 [-2.50, 7.84] |
| Ornith 1.0 9B (Q4_K_M) | 1 | 0.51 (n=1) | $2,295 (n=1) | 87% (n=1) | $384 (n=1) | 1.00 (n=1) |
| Qwen3.8 27B 0814 (Q4_K_M) | 1 | 0.50 (n=1) | $2,259 (n=1) | 81% (n=1) | $384 (n=1) | 10.00 (n=1) |
| Ornith 1.5 9B (Q6_K) | 1 | 0.47 (n=1) | $2,147 (n=1) | 81% (n=1) | $384 (n=1) | 1.00 (n=1) |
| Qwen3.8-27B (UD-Q4_K_S) control, 3090 + DFlash2 | 3 | 0.45 [0.32, 0.58] | $2,041 [$1,400, $2,682] | 60% [27%, 92%] | $66 [$-218, $349] | 1.67 [-1.20, 4.54] |
| Claude Haiku 5.5 (claude CLI) | 3 | 0.45 [0.22, 0.68] | $2,010 [$1,124, $2,897] | 61% [55%, 66%] | $0 [$0, $0] | 4.00 [1.52, 6.48] |
| Ornith 1.5 35B (Q6_K) | 1 | 0.42 (n=1) | $1,934 (n=1) | 58% (n=1) | $0 (n=1) | 2.00 (n=1) |
| Ornith 1.5 9B (Q8_0) | 1 | 0.42 (n=1) | $1,932 (n=1) | 69% (n=1) | $384 (n=1) | 1.00 (n=1) |
| Bonsai 2 27B | 1 | 0.41 (n=1) | $1,925 (n=1) | 57% (n=1) | $384 (n=1) | 1.00 (n=1) |
| Bonsai 2 27B (PTQ1_0 + DFlash2-ft5, 3090) | 3 | 0.40 [-0.01, 0.80] | $1,792 [$387, $3,197] | 69% [51%, 87%] | $340 [$230, $449] | 3.67 [-3.92, 11.26] |
| Claude Sonnet 5.5 (claude CLI) | 3 | 0.39 [0.24, 0.54] | $1,797 [$1,359, $2,234] | 50% [28%, 72%] | $0 [$0, $0] | 13.33 [-22.52, 49.19] |
| Ornith 1.5 35B-A3B (AD Q4_K/IQ4_XS, 3090) | 3 | 0.35 [0.32, 0.39] | $1,643 [$1,557, $1,729] | 66% [52%, 80%] | $113 [$-140, $365] | 9.33 [-9.31, 27.98] |
| Ornith 1.5 35B (Q8_0) | 1 | 0.35 (n=1) | $1,661 (n=1) | 61% (n=1) | $190 (n=1) | 4.00 (n=1) |
| Ornith 1.5 35B-A3B (Q3_K_S) | 1 | 0.33 (n=1) | $1,593 (n=1) | 59% (n=1) | $43 (n=1) | 30.00 (n=1) |
| Qwen3.6 35B-A3B (UD-Q5_K_M) | 1 | 0.33 (n=1) | $1,579 (n=1) | 86% (n=1) | $427 (n=1) | 30.00 (n=1) |
| Bonsai 2 27B (PQ2_0) | 1 | 0.29 (n=1) | $1,417 (n=1) | 49% (n=1) | $384 (n=1) | 3.00 (n=1) |
| Qwen3.5 4B (Q4_K_M) | 1 | 0.25 (n=1) | $1,280 (n=1) | 72% (n=1) | $384 (n=1) | 8.00 (n=1) |
| Ornith 1.5 9B (Q4_K_M) | 1 | 0.23 (n=1) | $1,209 (n=1) | 79% (n=1) | $384 (n=1) | 13.00 (n=1) |
| Qwen3.5 4B (Q6_K) | 1 | 0.15 (n=1) | $872 (n=1) | 60% (n=1) | $384 (n=1) | 1.00 (n=1) |
| Qwen3 Coder Next (Q4_K_M) | 1 | 0.14 (n=1) | $825 (n=1) | 66% (n=1) | $190 (n=1) | 30.00 (n=1) |
| Qwen3.5 9B (Q4_K_M) | 1 | 0.13 (n=1) | $790 (n=1) | 72% (n=1) | $384 (n=1) | 1.00 (n=1) |
| Qwen3.8-27B (UD-IQ1_M) | 1 | 0.10 (n=1) | $664 (n=1) | 25% (n=1) | $384 (n=1) | 1.00 (n=1) |
| Bonsai 2 9B (PQ2_0) | 1 | -0.01 (n=1) | $250 (n=1) | 54% (n=1) | $384 (n=1) | 4.00 (n=1) |
| Bonsai 2 4B (PQ2_0 + MTP, 3090) | 3 | -0.02 [-0.19, 0.16] | $209 [$-474, $893] | 65% [51%, 79%] | $181 [$126, $236] | 15.67 [-15.40, 46.73] |
| gpt-oss-20b (Ollama, 3090) | 3 | -0.03 [-0.14, 0.09] | $175 [$-242, $591] | 20% [9%, 31%] | $172 [$-276, $620] | 18.00 [-10.65, 46.65] |
| Qwen3 30B-A3B Thinking 2507 (Q4_K_M) | 1 | -0.03 (n=1) | $163 (n=1) | 29% (n=1) | $384 (n=1) | 12.00 (n=1) |
| Flint Preview (UD-Q5_K_XL) | 1 | -0.03 (n=1) | $152 (n=1) | 7% (n=1) | $190 (n=1) | 30.00 (n=1) |
| Qwen3 Coder 30B-A3B (Q4_K_M) | 1 | -0.04 (n=1) | $99 (n=1) | 10% (n=1) | $384 (n=1) | 30.00 (n=1) |
| Qwen3 4B Thinking 2507 (Q4_K_M) | 1 | -0.05 (n=1) | $94 (n=1) | 1% (n=1) | $190 (n=1) | 30.00 (n=1) |
| Qwen3.5 0.8B (Q8_0) | 1 | -0.05 (n=1) | $85 (n=1) | 0% (n=1) | $190 (n=1) | 30.00 (n=1) |
| Qwen3 30B-A3B Instruct 2507 (Q4_K_M) | 1 | -0.05 (n=1) | $85 (n=1) | 15% (n=1) | $190 (n=1) | 9.00 (n=1) |
| Gemma 4 E4B HauhauCS (Q8_K_P, 3090) | 3 | -0.06 [-0.11, -0.02] | $29 [$-113, $170] | 61% [36%, 85%] | $81 [$-175, $338] | 9.00 [0.39, 17.61] |
| Do nothing | 3 | 0.00 [0.00, 0.00] | $274 [$263, $285] | 0% [0%, 0%] | $0 [$0, $0] | 30.00 [30.00, 30.00] |

## Paired differences in normalized score (A − B, same seeds)

| A | B | Seeds | Mean diff [95% CI] | Sign-flip p | A wins |
|---|---|---|---|---|---|
| axion-1.0-35b-q6 | bonsai-2-27b | 1 | +0.23 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | bonsai-2-27b-3090 | 1 | +0.32 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | bonsai-2-27b-pq2 | 1 | +0.36 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | bonsai-2-4b-pq2 | 1 | +0.63 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | bonsai-2-9b-pq2 | 1 | +0.65 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | claude-haiku-5.5 | 1 | +0.13 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | claude-sonnet-5.5 | 1 | +0.29 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | flint-preview-q5 | 1 | +0.67 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | gemma-4-e4b-hauhaucs | 1 | +0.69 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | gpt-oss-20b-ollama | 1 | +0.63 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | logics-swe-qwen3.6-35b-a3b | 1 | +0.10 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | ornith-1.0-9b-q4 | 1 | +0.13 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | ornith-1.5-35b-a3b-iq4xs | 1 | +0.30 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | ornith-1.5-35b-a3b-q3 | 1 | +0.31 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | ornith-1.5-35b-q6 | 1 | +0.23 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | ornith-1.5-35b-q8 | 1 | +0.29 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | ornith-1.5-9b-q4 | 1 | +0.41 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | ornith-1.5-9b-q6 | 1 | +0.17 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | ornith-1.5-9b-q8 | 1 | +0.23 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | qwen3-30b-a3b-instruct | 1 | +0.69 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | qwen3-30b-a3b-thinking | 1 | +0.67 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | qwen3-4b-thinking | 1 | +0.69 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | qwen3-coder-30b-a3b | 1 | +0.69 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | qwen3-coder-next-q4 | 1 | +0.50 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | qwen3.5-0.8b | 1 | +0.69 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | qwen3.5-4b-q4 | 1 | +0.39 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | qwen3.5-4b-q6 | 1 | +0.49 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | qwen3.5-9b-q4 | 1 | +0.51 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | qwen3.6-35b-a3b | 1 | +0.12 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | qwen3.6-35b-a3b-q5 | 1 | +0.31 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | qwen3.8-27b-0814 | 1 | +0.14 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | qwen3.8-27b-hauhaucs | 1 | +0.15 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | qwen3.8-27b-iq1m | 1 | +0.54 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | qwen3.8-27b-q4ks | 1 | +0.16 | 1.0 | 1/1 |
| axion-1.0-35b-q6 | anchor-heuristic | 1 | +0.07 | 1.0 | 1/1 |
| bonsai-2-27b | bonsai-2-27b-3090 | 1 | +0.10 | 1.0 | 1/1 |
| bonsai-2-27b | bonsai-2-27b-pq2 | 1 | +0.13 | 1.0 | 1/1 |
| bonsai-2-27b | bonsai-2-4b-pq2 | 1 | +0.40 | 1.0 | 1/1 |
| bonsai-2-27b | bonsai-2-9b-pq2 | 1 | +0.42 | 1.0 | 1/1 |
| bonsai-2-27b | claude-haiku-5.5 | 1 | -0.09 | 1.0 | 0/1 |
| bonsai-2-27b | claude-sonnet-5.5 | 1 | +0.06 | 1.0 | 1/1 |
| bonsai-2-27b | flint-preview-q5 | 1 | +0.45 | 1.0 | 1/1 |
| bonsai-2-27b | gemma-4-e4b-hauhaucs | 1 | +0.46 | 1.0 | 1/1 |
| bonsai-2-27b | gpt-oss-20b-ollama | 1 | +0.40 | 1.0 | 1/1 |
| bonsai-2-27b | logics-swe-qwen3.6-35b-a3b | 1 | -0.13 | 1.0 | 0/1 |
| bonsai-2-27b | ornith-1.0-9b-q4 | 1 | -0.09 | 1.0 | 0/1 |
| bonsai-2-27b | ornith-1.5-35b-a3b-iq4xs | 1 | +0.08 | 1.0 | 1/1 |
| bonsai-2-27b | ornith-1.5-35b-a3b-q3 | 1 | +0.08 | 1.0 | 1/1 |
| bonsai-2-27b | ornith-1.5-35b-q6 | 1 | -0.00 | 1.0 | 0/1 |
| bonsai-2-27b | ornith-1.5-35b-q8 | 1 | +0.07 | 1.0 | 1/1 |
| bonsai-2-27b | ornith-1.5-9b-q4 | 1 | +0.18 | 1.0 | 1/1 |
| bonsai-2-27b | ornith-1.5-9b-q6 | 1 | -0.06 | 1.0 | 0/1 |
| bonsai-2-27b | ornith-1.5-9b-q8 | 1 | -0.00 | 1.0 | 0/1 |
| bonsai-2-27b | qwen3-30b-a3b-instruct | 1 | +0.46 | 1.0 | 1/1 |
| bonsai-2-27b | qwen3-30b-a3b-thinking | 1 | +0.44 | 1.0 | 1/1 |
| bonsai-2-27b | qwen3-4b-thinking | 1 | +0.46 | 1.0 | 1/1 |
| bonsai-2-27b | qwen3-coder-30b-a3b | 1 | +0.46 | 1.0 | 1/1 |
| bonsai-2-27b | qwen3-coder-next-q4 | 1 | +0.28 | 1.0 | 1/1 |
| bonsai-2-27b | qwen3.5-0.8b | 1 | +0.46 | 1.0 | 1/1 |
| bonsai-2-27b | qwen3.5-4b-q4 | 1 | +0.16 | 1.0 | 1/1 |
| bonsai-2-27b | qwen3.5-4b-q6 | 1 | +0.26 | 1.0 | 1/1 |
| bonsai-2-27b | qwen3.5-9b-q4 | 1 | +0.28 | 1.0 | 1/1 |
| bonsai-2-27b | qwen3.6-35b-a3b | 1 | -0.11 | 1.0 | 0/1 |
| bonsai-2-27b | qwen3.6-35b-a3b-q5 | 1 | +0.09 | 1.0 | 1/1 |
| bonsai-2-27b | qwen3.8-27b-0814 | 1 | -0.08 | 1.0 | 0/1 |
| bonsai-2-27b | qwen3.8-27b-hauhaucs | 1 | -0.07 | 1.0 | 0/1 |
| bonsai-2-27b | qwen3.8-27b-iq1m | 1 | +0.32 | 1.0 | 1/1 |
| bonsai-2-27b | qwen3.8-27b-q4ks | 1 | -0.07 | 1.0 | 0/1 |
| bonsai-2-27b | anchor-heuristic | 1 | -0.16 | 1.0 | 0/1 |
| bonsai-2-27b-3090 | bonsai-2-27b-pq2 | 1 | +0.03 | 1.0 | 1/1 |
| bonsai-2-27b-3090 | bonsai-2-4b-pq2 | 3 | +0.41 [+0.10, +0.72] | 0.25 | 3/3 |
| bonsai-2-27b-3090 | bonsai-2-9b-pq2 | 1 | +0.33 | 1.0 | 1/1 |
| bonsai-2-27b-3090 | claude-haiku-5.5 | 3 | -0.05 [-0.40, +0.29] | 0.75 | 1/3 |
| bonsai-2-27b-3090 | claude-sonnet-5.5 | 3 | +0.00 [-0.26, +0.26] | 1.0 | 1/3 |
| bonsai-2-27b-3090 | flint-preview-q5 | 1 | +0.35 | 1.0 | 1/1 |
| bonsai-2-27b-3090 | gemma-4-e4b-hauhaucs | 3 | +0.46 [+0.02, +0.90] | 0.25 | 3/3 |
| bonsai-2-27b-3090 | gpt-oss-20b-ollama | 3 | +0.42 [-0.08, +0.92] | 0.25 | 3/3 |
| bonsai-2-27b-3090 | logics-swe-qwen3.6-35b-a3b | 1 | -0.23 | 1.0 | 0/1 |
| bonsai-2-27b-3090 | ornith-1.0-9b-q4 | 1 | -0.19 | 1.0 | 0/1 |
| bonsai-2-27b-3090 | ornith-1.5-35b-a3b-iq4xs | 3 | +0.04 [-0.34, +0.43] | 1.0 | 1/3 |
| bonsai-2-27b-3090 | ornith-1.5-35b-a3b-q3 | 1 | -0.01 | 1.0 | 0/1 |
| bonsai-2-27b-3090 | ornith-1.5-35b-q6 | 1 | -0.10 | 1.0 | 0/1 |
| bonsai-2-27b-3090 | ornith-1.5-35b-q8 | 1 | -0.03 | 1.0 | 0/1 |
| bonsai-2-27b-3090 | ornith-1.5-9b-q4 | 1 | +0.08 | 1.0 | 1/1 |
| bonsai-2-27b-3090 | ornith-1.5-9b-q6 | 1 | -0.15 | 1.0 | 0/1 |
| bonsai-2-27b-3090 | ornith-1.5-9b-q8 | 1 | -0.10 | 1.0 | 0/1 |
| bonsai-2-27b-3090 | qwen3-30b-a3b-instruct | 1 | +0.37 | 1.0 | 1/1 |
| bonsai-2-27b-3090 | qwen3-30b-a3b-thinking | 1 | +0.35 | 1.0 | 1/1 |
| bonsai-2-27b-3090 | qwen3-4b-thinking | 1 | +0.36 | 1.0 | 1/1 |
| bonsai-2-27b-3090 | qwen3-coder-30b-a3b | 1 | +0.36 | 1.0 | 1/1 |
| bonsai-2-27b-3090 | qwen3-coder-next-q4 | 1 | +0.18 | 1.0 | 1/1 |
| bonsai-2-27b-3090 | qwen3.5-0.8b | 1 | +0.37 | 1.0 | 1/1 |
| bonsai-2-27b-3090 | qwen3.5-4b-q4 | 1 | +0.07 | 1.0 | 1/1 |
| bonsai-2-27b-3090 | qwen3.5-4b-q6 | 1 | +0.17 | 1.0 | 1/1 |
| bonsai-2-27b-3090 | qwen3.5-9b-q4 | 1 | +0.19 | 1.0 | 1/1 |
| bonsai-2-27b-3090 | qwen3.6-35b-a3b | 1 | -0.21 | 1.0 | 0/1 |
| bonsai-2-27b-3090 | qwen3.6-35b-a3b-q5 | 1 | -0.01 | 1.0 | 0/1 |
| bonsai-2-27b-3090 | qwen3.8-27b-0814 | 1 | -0.18 | 1.0 | 0/1 |
| bonsai-2-27b-3090 | qwen3.8-27b-hauhaucs | 3 | -0.13 [-0.47, +0.21] | 0.5 | 1/3 |
| bonsai-2-27b-3090 | qwen3.8-27b-iq1m | 1 | +0.22 | 1.0 | 1/1 |
| bonsai-2-27b-3090 | qwen3.8-27b-q4ks | 3 | -0.06 [-0.59, +0.47] | 0.75 | 1/3 |
| bonsai-2-27b-3090 | anchor-heuristic | 3 | -0.18 [-0.56, +0.20] | 0.25 | 0/3 |
| bonsai-2-27b-pq2 | bonsai-2-4b-pq2 | 1 | +0.27 | 1.0 | 1/1 |
| bonsai-2-27b-pq2 | bonsai-2-9b-pq2 | 1 | +0.29 | 1.0 | 1/1 |
| bonsai-2-27b-pq2 | claude-haiku-5.5 | 1 | -0.22 | 1.0 | 0/1 |
| bonsai-2-27b-pq2 | claude-sonnet-5.5 | 1 | -0.07 | 1.0 | 0/1 |
| bonsai-2-27b-pq2 | flint-preview-q5 | 1 | +0.32 | 1.0 | 1/1 |
| bonsai-2-27b-pq2 | gemma-4-e4b-hauhaucs | 1 | +0.33 | 1.0 | 1/1 |
| bonsai-2-27b-pq2 | gpt-oss-20b-ollama | 1 | +0.27 | 1.0 | 1/1 |
| bonsai-2-27b-pq2 | logics-swe-qwen3.6-35b-a3b | 1 | -0.26 | 1.0 | 0/1 |
| bonsai-2-27b-pq2 | ornith-1.0-9b-q4 | 1 | -0.22 | 1.0 | 0/1 |
| bonsai-2-27b-pq2 | ornith-1.5-35b-a3b-iq4xs | 1 | -0.05 | 1.0 | 0/1 |
| bonsai-2-27b-pq2 | ornith-1.5-35b-a3b-q3 | 1 | -0.04 | 1.0 | 0/1 |
| bonsai-2-27b-pq2 | ornith-1.5-35b-q6 | 1 | -0.13 | 1.0 | 0/1 |
| bonsai-2-27b-pq2 | ornith-1.5-35b-q8 | 1 | -0.06 | 1.0 | 0/1 |
| bonsai-2-27b-pq2 | ornith-1.5-9b-q4 | 1 | +0.05 | 1.0 | 1/1 |
| bonsai-2-27b-pq2 | ornith-1.5-9b-q6 | 1 | -0.18 | 1.0 | 0/1 |
| bonsai-2-27b-pq2 | ornith-1.5-9b-q8 | 1 | -0.13 | 1.0 | 0/1 |
| bonsai-2-27b-pq2 | qwen3-30b-a3b-instruct | 1 | +0.33 | 1.0 | 1/1 |
| bonsai-2-27b-pq2 | qwen3-30b-a3b-thinking | 1 | +0.31 | 1.0 | 1/1 |
| bonsai-2-27b-pq2 | qwen3-4b-thinking | 1 | +0.33 | 1.0 | 1/1 |
| bonsai-2-27b-pq2 | qwen3-coder-30b-a3b | 1 | +0.33 | 1.0 | 1/1 |
| bonsai-2-27b-pq2 | qwen3-coder-next-q4 | 1 | +0.15 | 1.0 | 1/1 |
| bonsai-2-27b-pq2 | qwen3.5-0.8b | 1 | +0.33 | 1.0 | 1/1 |
| bonsai-2-27b-pq2 | qwen3.5-4b-q4 | 1 | +0.03 | 1.0 | 1/1 |
| bonsai-2-27b-pq2 | qwen3.5-4b-q6 | 1 | +0.14 | 1.0 | 1/1 |
| bonsai-2-27b-pq2 | qwen3.5-9b-q4 | 1 | +0.16 | 1.0 | 1/1 |
| bonsai-2-27b-pq2 | qwen3.6-35b-a3b | 1 | -0.24 | 1.0 | 0/1 |
| bonsai-2-27b-pq2 | qwen3.6-35b-a3b-q5 | 1 | -0.04 | 1.0 | 0/1 |
| bonsai-2-27b-pq2 | qwen3.8-27b-0814 | 1 | -0.21 | 1.0 | 0/1 |
| bonsai-2-27b-pq2 | qwen3.8-27b-hauhaucs | 1 | -0.20 | 1.0 | 0/1 |
| bonsai-2-27b-pq2 | qwen3.8-27b-iq1m | 1 | +0.19 | 1.0 | 1/1 |
| bonsai-2-27b-pq2 | qwen3.8-27b-q4ks | 1 | -0.19 | 1.0 | 0/1 |
| bonsai-2-27b-pq2 | anchor-heuristic | 1 | -0.29 | 1.0 | 0/1 |
| bonsai-2-4b-pq2 | bonsai-2-9b-pq2 | 1 | +0.02 | 1.0 | 1/1 |
| bonsai-2-4b-pq2 | claude-haiku-5.5 | 3 | -0.46 [-0.54, -0.39] | 0.25 | 0/3 |
| bonsai-2-4b-pq2 | claude-sonnet-5.5 | 3 | -0.41 [-0.56, -0.26] | 0.25 | 0/3 |
| bonsai-2-4b-pq2 | flint-preview-q5 | 1 | +0.04 | 1.0 | 1/1 |
| bonsai-2-4b-pq2 | gemma-4-e4b-hauhaucs | 3 | +0.05 [-0.14, +0.23] | 0.5 | 2/3 |
| bonsai-2-4b-pq2 | gpt-oss-20b-ollama | 3 | +0.01 [-0.21, +0.24] | 1.0 | 1/3 |
| bonsai-2-4b-pq2 | logics-swe-qwen3.6-35b-a3b | 1 | -0.53 | 1.0 | 0/1 |
| bonsai-2-4b-pq2 | ornith-1.0-9b-q4 | 1 | -0.49 | 1.0 | 0/1 |
| bonsai-2-4b-pq2 | ornith-1.5-35b-a3b-iq4xs | 3 | -0.37 [-0.55, -0.19] | 0.25 | 0/3 |
| bonsai-2-4b-pq2 | ornith-1.5-35b-a3b-q3 | 1 | -0.32 | 1.0 | 0/1 |
| bonsai-2-4b-pq2 | ornith-1.5-35b-q6 | 1 | -0.40 | 1.0 | 0/1 |
| bonsai-2-4b-pq2 | ornith-1.5-35b-q8 | 1 | -0.33 | 1.0 | 0/1 |
| bonsai-2-4b-pq2 | ornith-1.5-9b-q4 | 1 | -0.22 | 1.0 | 0/1 |
| bonsai-2-4b-pq2 | ornith-1.5-9b-q6 | 1 | -0.46 | 1.0 | 0/1 |
| bonsai-2-4b-pq2 | ornith-1.5-9b-q8 | 1 | -0.40 | 1.0 | 0/1 |
| bonsai-2-4b-pq2 | qwen3-30b-a3b-instruct | 1 | +0.06 | 1.0 | 1/1 |
| bonsai-2-4b-pq2 | qwen3-30b-a3b-thinking | 1 | +0.04 | 1.0 | 1/1 |
| bonsai-2-4b-pq2 | qwen3-4b-thinking | 1 | +0.06 | 1.0 | 1/1 |
| bonsai-2-4b-pq2 | qwen3-coder-30b-a3b | 1 | +0.06 | 1.0 | 1/1 |
| bonsai-2-4b-pq2 | qwen3-coder-next-q4 | 1 | -0.12 | 1.0 | 0/1 |
| bonsai-2-4b-pq2 | qwen3.5-0.8b | 1 | +0.06 | 1.0 | 1/1 |
| bonsai-2-4b-pq2 | qwen3.5-4b-q4 | 1 | -0.24 | 1.0 | 0/1 |
| bonsai-2-4b-pq2 | qwen3.5-4b-q6 | 1 | -0.14 | 1.0 | 0/1 |
| bonsai-2-4b-pq2 | qwen3.5-9b-q4 | 1 | -0.12 | 1.0 | 0/1 |
| bonsai-2-4b-pq2 | qwen3.6-35b-a3b | 1 | -0.51 | 1.0 | 0/1 |
| bonsai-2-4b-pq2 | qwen3.6-35b-a3b-q5 | 1 | -0.31 | 1.0 | 0/1 |
| bonsai-2-4b-pq2 | qwen3.8-27b-0814 | 1 | -0.48 | 1.0 | 0/1 |
| bonsai-2-4b-pq2 | qwen3.8-27b-hauhaucs | 3 | -0.54 [-0.72, -0.36] | 0.25 | 0/3 |
| bonsai-2-4b-pq2 | qwen3.8-27b-iq1m | 1 | -0.08 | 1.0 | 0/1 |
| bonsai-2-4b-pq2 | qwen3.8-27b-q4ks | 3 | -0.47 [-0.75, -0.19] | 0.25 | 0/3 |
| bonsai-2-4b-pq2 | anchor-heuristic | 3 | -0.59 [-0.74, -0.44] | 0.25 | 0/3 |
| bonsai-2-9b-pq2 | claude-haiku-5.5 | 1 | -0.51 | 1.0 | 0/1 |
| bonsai-2-9b-pq2 | claude-sonnet-5.5 | 1 | -0.36 | 1.0 | 0/1 |
| bonsai-2-9b-pq2 | flint-preview-q5 | 1 | +0.02 | 1.0 | 1/1 |
| bonsai-2-9b-pq2 | gemma-4-e4b-hauhaucs | 1 | +0.04 | 1.0 | 1/1 |
| bonsai-2-9b-pq2 | gpt-oss-20b-ollama | 1 | -0.02 | 1.0 | 0/1 |
| bonsai-2-9b-pq2 | logics-swe-qwen3.6-35b-a3b | 1 | -0.55 | 1.0 | 0/1 |
| bonsai-2-9b-pq2 | ornith-1.0-9b-q4 | 1 | -0.51 | 1.0 | 0/1 |
| bonsai-2-9b-pq2 | ornith-1.5-35b-a3b-iq4xs | 1 | -0.34 | 1.0 | 0/1 |
| bonsai-2-9b-pq2 | ornith-1.5-35b-a3b-q3 | 1 | -0.34 | 1.0 | 0/1 |
| bonsai-2-9b-pq2 | ornith-1.5-35b-q6 | 1 | -0.42 | 1.0 | 0/1 |
| bonsai-2-9b-pq2 | ornith-1.5-35b-q8 | 1 | -0.35 | 1.0 | 0/1 |
| bonsai-2-9b-pq2 | ornith-1.5-9b-q4 | 1 | -0.24 | 1.0 | 0/1 |
| bonsai-2-9b-pq2 | ornith-1.5-9b-q6 | 1 | -0.48 | 1.0 | 0/1 |
| bonsai-2-9b-pq2 | ornith-1.5-9b-q8 | 1 | -0.42 | 1.0 | 0/1 |
| bonsai-2-9b-pq2 | qwen3-30b-a3b-instruct | 1 | +0.04 | 1.0 | 1/1 |
| bonsai-2-9b-pq2 | qwen3-30b-a3b-thinking | 1 | +0.02 | 1.0 | 1/1 |
| bonsai-2-9b-pq2 | qwen3-4b-thinking | 1 | +0.04 | 1.0 | 1/1 |
| bonsai-2-9b-pq2 | qwen3-coder-30b-a3b | 1 | +0.04 | 1.0 | 1/1 |
| bonsai-2-9b-pq2 | qwen3-coder-next-q4 | 1 | -0.14 | 1.0 | 0/1 |
| bonsai-2-9b-pq2 | qwen3.5-0.8b | 1 | +0.04 | 1.0 | 1/1 |
| bonsai-2-9b-pq2 | qwen3.5-4b-q4 | 1 | -0.26 | 1.0 | 0/1 |
| bonsai-2-9b-pq2 | qwen3.5-4b-q6 | 1 | -0.16 | 1.0 | 0/1 |
| bonsai-2-9b-pq2 | qwen3.5-9b-q4 | 1 | -0.14 | 1.0 | 0/1 |
| bonsai-2-9b-pq2 | qwen3.6-35b-a3b | 1 | -0.53 | 1.0 | 0/1 |
| bonsai-2-9b-pq2 | qwen3.6-35b-a3b-q5 | 1 | -0.33 | 1.0 | 0/1 |
| bonsai-2-9b-pq2 | qwen3.8-27b-0814 | 1 | -0.50 | 1.0 | 0/1 |
| bonsai-2-9b-pq2 | qwen3.8-27b-hauhaucs | 1 | -0.50 | 1.0 | 0/1 |
| bonsai-2-9b-pq2 | qwen3.8-27b-iq1m | 1 | -0.10 | 1.0 | 0/1 |
| bonsai-2-9b-pq2 | qwen3.8-27b-q4ks | 1 | -0.49 | 1.0 | 0/1 |
| bonsai-2-9b-pq2 | anchor-heuristic | 1 | -0.58 | 1.0 | 0/1 |
| claude-haiku-5.5 | claude-sonnet-5.5 | 3 | +0.05 [-0.17, +0.28] | 0.5 | 2/3 |
| claude-haiku-5.5 | flint-preview-q5 | 1 | +0.54 | 1.0 | 1/1 |
| claude-haiku-5.5 | gemma-4-e4b-hauhaucs | 3 | +0.51 [+0.28, +0.74] | 0.25 | 3/3 |
| claude-haiku-5.5 | gpt-oss-20b-ollama | 3 | +0.47 [+0.22, +0.73] | 0.25 | 3/3 |
| claude-haiku-5.5 | logics-swe-qwen3.6-35b-a3b | 1 | -0.04 | 1.0 | 0/1 |
| claude-haiku-5.5 | ornith-1.0-9b-q4 | 1 | +0.00 | 1.0 | 1/1 |
| claude-haiku-5.5 | ornith-1.5-35b-a3b-iq4xs | 3 | +0.10 [-0.15, +0.34] | 0.5 | 2/3 |
| claude-haiku-5.5 | ornith-1.5-35b-a3b-q3 | 1 | +0.18 | 1.0 | 1/1 |
| claude-haiku-5.5 | ornith-1.5-35b-q6 | 1 | +0.09 | 1.0 | 1/1 |
| claude-haiku-5.5 | ornith-1.5-35b-q8 | 1 | +0.16 | 1.0 | 1/1 |
| claude-haiku-5.5 | ornith-1.5-9b-q4 | 1 | +0.27 | 1.0 | 1/1 |
| claude-haiku-5.5 | ornith-1.5-9b-q6 | 1 | +0.04 | 1.0 | 1/1 |
| claude-haiku-5.5 | ornith-1.5-9b-q8 | 1 | +0.09 | 1.0 | 1/1 |
| claude-haiku-5.5 | qwen3-30b-a3b-instruct | 1 | +0.56 | 1.0 | 1/1 |
| claude-haiku-5.5 | qwen3-30b-a3b-thinking | 1 | +0.54 | 1.0 | 1/1 |
| claude-haiku-5.5 | qwen3-4b-thinking | 1 | +0.55 | 1.0 | 1/1 |
| claude-haiku-5.5 | qwen3-coder-30b-a3b | 1 | +0.55 | 1.0 | 1/1 |
| claude-haiku-5.5 | qwen3-coder-next-q4 | 1 | +0.37 | 1.0 | 1/1 |
| claude-haiku-5.5 | qwen3.5-0.8b | 1 | +0.56 | 1.0 | 1/1 |
| claude-haiku-5.5 | qwen3.5-4b-q4 | 1 | +0.26 | 1.0 | 1/1 |
| claude-haiku-5.5 | qwen3.5-4b-q6 | 1 | +0.36 | 1.0 | 1/1 |
| claude-haiku-5.5 | qwen3.5-9b-q4 | 1 | +0.38 | 1.0 | 1/1 |
| claude-haiku-5.5 | qwen3.6-35b-a3b | 1 | -0.02 | 1.0 | 0/1 |
| claude-haiku-5.5 | qwen3.6-35b-a3b-q5 | 1 | +0.18 | 1.0 | 1/1 |
| claude-haiku-5.5 | qwen3.8-27b-0814 | 1 | +0.01 | 1.0 | 1/1 |
| claude-haiku-5.5 | qwen3.8-27b-hauhaucs | 3 | -0.07 [-0.33, +0.18] | 0.5 | 1/3 |
| claude-haiku-5.5 | qwen3.8-27b-iq1m | 1 | +0.41 | 1.0 | 1/1 |
| claude-haiku-5.5 | qwen3.8-27b-q4ks | 3 | -0.01 [-0.32, +0.31] | 1.0 | 2/3 |
| claude-haiku-5.5 | anchor-heuristic | 3 | -0.13 [-0.34, +0.09] | 0.25 | 0/3 |
| claude-sonnet-5.5 | flint-preview-q5 | 1 | +0.39 | 1.0 | 1/1 |
| claude-sonnet-5.5 | gemma-4-e4b-hauhaucs | 3 | +0.46 [+0.27, +0.65] | 0.25 | 3/3 |
| claude-sonnet-5.5 | gpt-oss-20b-ollama | 3 | +0.42 [+0.16, +0.68] | 0.25 | 3/3 |
| claude-sonnet-5.5 | logics-swe-qwen3.6-35b-a3b | 1 | -0.19 | 1.0 | 0/1 |
| claude-sonnet-5.5 | ornith-1.0-9b-q4 | 1 | -0.15 | 1.0 | 0/1 |
| claude-sonnet-5.5 | ornith-1.5-35b-a3b-iq4xs | 3 | +0.04 [-0.09, +0.17] | 0.25 | 3/3 |
| claude-sonnet-5.5 | ornith-1.5-35b-a3b-q3 | 1 | +0.02 | 1.0 | 1/1 |
| claude-sonnet-5.5 | ornith-1.5-35b-q6 | 1 | -0.06 | 1.0 | 0/1 |
| claude-sonnet-5.5 | ornith-1.5-35b-q8 | 1 | +0.01 | 1.0 | 1/1 |
| claude-sonnet-5.5 | ornith-1.5-9b-q4 | 1 | +0.12 | 1.0 | 1/1 |
| claude-sonnet-5.5 | ornith-1.5-9b-q6 | 1 | -0.12 | 1.0 | 0/1 |
| claude-sonnet-5.5 | ornith-1.5-9b-q8 | 1 | -0.06 | 1.0 | 0/1 |
| claude-sonnet-5.5 | qwen3-30b-a3b-instruct | 1 | +0.40 | 1.0 | 1/1 |
| claude-sonnet-5.5 | qwen3-30b-a3b-thinking | 1 | +0.38 | 1.0 | 1/1 |
| claude-sonnet-5.5 | qwen3-4b-thinking | 1 | +0.40 | 1.0 | 1/1 |
| claude-sonnet-5.5 | qwen3-coder-30b-a3b | 1 | +0.40 | 1.0 | 1/1 |
| claude-sonnet-5.5 | qwen3-coder-next-q4 | 1 | +0.22 | 1.0 | 1/1 |
| claude-sonnet-5.5 | qwen3.5-0.8b | 1 | +0.40 | 1.0 | 1/1 |
| claude-sonnet-5.5 | qwen3.5-4b-q4 | 1 | +0.10 | 1.0 | 1/1 |
| claude-sonnet-5.5 | qwen3.5-4b-q6 | 1 | +0.20 | 1.0 | 1/1 |
| claude-sonnet-5.5 | qwen3.5-9b-q4 | 1 | +0.23 | 1.0 | 1/1 |
| claude-sonnet-5.5 | qwen3.6-35b-a3b | 1 | -0.17 | 1.0 | 0/1 |
| claude-sonnet-5.5 | qwen3.6-35b-a3b-q5 | 1 | +0.03 | 1.0 | 1/1 |
| claude-sonnet-5.5 | qwen3.8-27b-0814 | 1 | -0.14 | 1.0 | 0/1 |
| claude-sonnet-5.5 | qwen3.8-27b-hauhaucs | 3 | -0.13 [-0.21, -0.05] | 0.25 | 0/3 |
| claude-sonnet-5.5 | qwen3.8-27b-iq1m | 1 | +0.26 | 1.0 | 1/1 |
| claude-sonnet-5.5 | qwen3.8-27b-q4ks | 3 | -0.06 [-0.34, +0.22] | 0.5 | 1/3 |
| claude-sonnet-5.5 | anchor-heuristic | 3 | -0.18 [-0.31, -0.06] | 0.25 | 0/3 |
| flint-preview-q5 | gemma-4-e4b-hauhaucs | 1 | +0.02 | 1.0 | 1/1 |
| flint-preview-q5 | gpt-oss-20b-ollama | 1 | -0.05 | 1.0 | 0/1 |
| flint-preview-q5 | logics-swe-qwen3.6-35b-a3b | 1 | -0.58 | 1.0 | 0/1 |
| flint-preview-q5 | ornith-1.0-9b-q4 | 1 | -0.54 | 1.0 | 0/1 |
| flint-preview-q5 | ornith-1.5-35b-a3b-iq4xs | 1 | -0.37 | 1.0 | 0/1 |
| flint-preview-q5 | ornith-1.5-35b-a3b-q3 | 1 | -0.36 | 1.0 | 0/1 |
| flint-preview-q5 | ornith-1.5-35b-q6 | 1 | -0.45 | 1.0 | 0/1 |
| flint-preview-q5 | ornith-1.5-35b-q8 | 1 | -0.38 | 1.0 | 0/1 |
| flint-preview-q5 | ornith-1.5-9b-q4 | 1 | -0.27 | 1.0 | 0/1 |
| flint-preview-q5 | ornith-1.5-9b-q6 | 1 | -0.50 | 1.0 | 0/1 |
| flint-preview-q5 | ornith-1.5-9b-q8 | 1 | -0.45 | 1.0 | 0/1 |
| flint-preview-q5 | qwen3-30b-a3b-instruct | 1 | +0.02 | 1.0 | 1/1 |
| flint-preview-q5 | qwen3-30b-a3b-thinking | 1 | -0.00 | 1.0 | 0/1 |
| flint-preview-q5 | qwen3-4b-thinking | 1 | +0.01 | 1.0 | 1/1 |
| flint-preview-q5 | qwen3-coder-30b-a3b | 1 | +0.01 | 1.0 | 1/1 |
| flint-preview-q5 | qwen3-coder-next-q4 | 1 | -0.17 | 1.0 | 0/1 |
| flint-preview-q5 | qwen3.5-0.8b | 1 | +0.02 | 1.0 | 1/1 |
| flint-preview-q5 | qwen3.5-4b-q4 | 1 | -0.28 | 1.0 | 0/1 |
| flint-preview-q5 | qwen3.5-4b-q6 | 1 | -0.18 | 1.0 | 0/1 |
| flint-preview-q5 | qwen3.5-9b-q4 | 1 | -0.16 | 1.0 | 0/1 |
| flint-preview-q5 | qwen3.6-35b-a3b | 1 | -0.56 | 1.0 | 0/1 |
| flint-preview-q5 | qwen3.6-35b-a3b-q5 | 1 | -0.36 | 1.0 | 0/1 |
| flint-preview-q5 | qwen3.8-27b-0814 | 1 | -0.53 | 1.0 | 0/1 |
| flint-preview-q5 | qwen3.8-27b-hauhaucs | 1 | -0.52 | 1.0 | 0/1 |
| flint-preview-q5 | qwen3.8-27b-iq1m | 1 | -0.13 | 1.0 | 0/1 |
| flint-preview-q5 | qwen3.8-27b-q4ks | 1 | -0.51 | 1.0 | 0/1 |
| flint-preview-q5 | anchor-heuristic | 1 | -0.60 | 1.0 | 0/1 |
| gemma-4-e4b-hauhaucs | gpt-oss-20b-ollama | 3 | -0.04 [-0.11, +0.03] | 0.25 | 0/3 |
| gemma-4-e4b-hauhaucs | logics-swe-qwen3.6-35b-a3b | 1 | -0.59 | 1.0 | 0/1 |
| gemma-4-e4b-hauhaucs | ornith-1.0-9b-q4 | 1 | -0.55 | 1.0 | 0/1 |
| gemma-4-e4b-hauhaucs | ornith-1.5-35b-a3b-iq4xs | 3 | -0.42 [-0.49, -0.34] | 0.25 | 0/3 |
| gemma-4-e4b-hauhaucs | ornith-1.5-35b-a3b-q3 | 1 | -0.38 | 1.0 | 0/1 |
| gemma-4-e4b-hauhaucs | ornith-1.5-35b-q6 | 1 | -0.46 | 1.0 | 0/1 |
| gemma-4-e4b-hauhaucs | ornith-1.5-35b-q8 | 1 | -0.39 | 1.0 | 0/1 |
| gemma-4-e4b-hauhaucs | ornith-1.5-9b-q4 | 1 | -0.28 | 1.0 | 0/1 |
| gemma-4-e4b-hauhaucs | ornith-1.5-9b-q6 | 1 | -0.52 | 1.0 | 0/1 |
| gemma-4-e4b-hauhaucs | ornith-1.5-9b-q8 | 1 | -0.46 | 1.0 | 0/1 |
| gemma-4-e4b-hauhaucs | qwen3-30b-a3b-instruct | 1 | +0.00 | 1.0 | 1/1 |
| gemma-4-e4b-hauhaucs | qwen3-30b-a3b-thinking | 1 | -0.02 | 1.0 | 0/1 |
| gemma-4-e4b-hauhaucs | qwen3-4b-thinking | 1 | -0.00 | 1.0 | 0/1 |
| gemma-4-e4b-hauhaucs | qwen3-coder-30b-a3b | 1 | -0.00 | 1.0 | 0/1 |
| gemma-4-e4b-hauhaucs | qwen3-coder-next-q4 | 1 | -0.18 | 1.0 | 0/1 |
| gemma-4-e4b-hauhaucs | qwen3.5-0.8b | 1 | +0.00 | 1.0 | 1/1 |
| gemma-4-e4b-hauhaucs | qwen3.5-4b-q4 | 1 | -0.30 | 1.0 | 0/1 |
| gemma-4-e4b-hauhaucs | qwen3.5-4b-q6 | 1 | -0.20 | 1.0 | 0/1 |
| gemma-4-e4b-hauhaucs | qwen3.5-9b-q4 | 1 | -0.18 | 1.0 | 0/1 |
| gemma-4-e4b-hauhaucs | qwen3.6-35b-a3b | 1 | -0.57 | 1.0 | 0/1 |
| gemma-4-e4b-hauhaucs | qwen3.6-35b-a3b-q5 | 1 | -0.37 | 1.0 | 0/1 |
| gemma-4-e4b-hauhaucs | qwen3.8-27b-0814 | 1 | -0.54 | 1.0 | 0/1 |
| gemma-4-e4b-hauhaucs | qwen3.8-27b-hauhaucs | 3 | -0.59 [-0.71, -0.46] | 0.25 | 0/3 |
| gemma-4-e4b-hauhaucs | qwen3.8-27b-iq1m | 1 | -0.14 | 1.0 | 0/1 |
| gemma-4-e4b-hauhaucs | qwen3.8-27b-q4ks | 3 | -0.52 [-0.62, -0.42] | 0.25 | 0/3 |
| gemma-4-e4b-hauhaucs | anchor-heuristic | 3 | -0.64 [-0.70, -0.57] | 0.25 | 0/3 |
| gpt-oss-20b-ollama | logics-swe-qwen3.6-35b-a3b | 1 | -0.53 | 1.0 | 0/1 |
| gpt-oss-20b-ollama | ornith-1.0-9b-q4 | 1 | -0.49 | 1.0 | 0/1 |
| gpt-oss-20b-ollama | ornith-1.5-35b-a3b-iq4xs | 3 | -0.38 [-0.52, -0.24] | 0.25 | 0/3 |
| gpt-oss-20b-ollama | ornith-1.5-35b-a3b-q3 | 1 | -0.31 | 1.0 | 0/1 |
| gpt-oss-20b-ollama | ornith-1.5-35b-q6 | 1 | -0.40 | 1.0 | 0/1 |
| gpt-oss-20b-ollama | ornith-1.5-35b-q8 | 1 | -0.33 | 1.0 | 0/1 |
| gpt-oss-20b-ollama | ornith-1.5-9b-q4 | 1 | -0.22 | 1.0 | 0/1 |
| gpt-oss-20b-ollama | ornith-1.5-9b-q6 | 1 | -0.45 | 1.0 | 0/1 |
| gpt-oss-20b-ollama | ornith-1.5-9b-q8 | 1 | -0.40 | 1.0 | 0/1 |
| gpt-oss-20b-ollama | qwen3-30b-a3b-instruct | 1 | +0.06 | 1.0 | 1/1 |
| gpt-oss-20b-ollama | qwen3-30b-a3b-thinking | 1 | +0.04 | 1.0 | 1/1 |
| gpt-oss-20b-ollama | qwen3-4b-thinking | 1 | +0.06 | 1.0 | 1/1 |
| gpt-oss-20b-ollama | qwen3-coder-30b-a3b | 1 | +0.06 | 1.0 | 1/1 |
| gpt-oss-20b-ollama | qwen3-coder-next-q4 | 1 | -0.12 | 1.0 | 0/1 |
| gpt-oss-20b-ollama | qwen3.5-0.8b | 1 | +0.06 | 1.0 | 1/1 |
| gpt-oss-20b-ollama | qwen3.5-4b-q4 | 1 | -0.24 | 1.0 | 0/1 |
| gpt-oss-20b-ollama | qwen3.5-4b-q6 | 1 | -0.13 | 1.0 | 0/1 |
| gpt-oss-20b-ollama | qwen3.5-9b-q4 | 1 | -0.11 | 1.0 | 0/1 |
| gpt-oss-20b-ollama | qwen3.6-35b-a3b | 1 | -0.51 | 1.0 | 0/1 |
| gpt-oss-20b-ollama | qwen3.6-35b-a3b-q5 | 1 | -0.31 | 1.0 | 0/1 |
| gpt-oss-20b-ollama | qwen3.8-27b-0814 | 1 | -0.48 | 1.0 | 0/1 |
| gpt-oss-20b-ollama | qwen3.8-27b-hauhaucs | 3 | -0.55 [-0.75, -0.35] | 0.25 | 0/3 |
| gpt-oss-20b-ollama | qwen3.8-27b-iq1m | 1 | -0.08 | 1.0 | 0/1 |
| gpt-oss-20b-ollama | qwen3.8-27b-q4ks | 3 | -0.48 [-0.55, -0.41] | 0.25 | 0/3 |
| gpt-oss-20b-ollama | anchor-heuristic | 3 | -0.60 [-0.73, -0.47] | 0.25 | 0/3 |
| logics-swe-qwen3.6-35b-a3b | ornith-1.0-9b-q4 | 1 | +0.04 | 1.0 | 1/1 |
| logics-swe-qwen3.6-35b-a3b | ornith-1.5-35b-a3b-iq4xs | 1 | +0.21 | 1.0 | 1/1 |
| logics-swe-qwen3.6-35b-a3b | ornith-1.5-35b-a3b-q3 | 1 | +0.21 | 1.0 | 1/1 |
| logics-swe-qwen3.6-35b-a3b | ornith-1.5-35b-q6 | 1 | +0.13 | 1.0 | 1/1 |
| logics-swe-qwen3.6-35b-a3b | ornith-1.5-35b-q8 | 1 | +0.20 | 1.0 | 1/1 |
| logics-swe-qwen3.6-35b-a3b | ornith-1.5-9b-q4 | 1 | +0.31 | 1.0 | 1/1 |
| logics-swe-qwen3.6-35b-a3b | ornith-1.5-9b-q6 | 1 | +0.08 | 1.0 | 1/1 |
| logics-swe-qwen3.6-35b-a3b | ornith-1.5-9b-q8 | 1 | +0.13 | 1.0 | 1/1 |
| logics-swe-qwen3.6-35b-a3b | qwen3-30b-a3b-instruct | 1 | +0.59 | 1.0 | 1/1 |
| logics-swe-qwen3.6-35b-a3b | qwen3-30b-a3b-thinking | 1 | +0.57 | 1.0 | 1/1 |
| logics-swe-qwen3.6-35b-a3b | qwen3-4b-thinking | 1 | +0.59 | 1.0 | 1/1 |
| logics-swe-qwen3.6-35b-a3b | qwen3-coder-30b-a3b | 1 | +0.59 | 1.0 | 1/1 |
| logics-swe-qwen3.6-35b-a3b | qwen3-coder-next-q4 | 1 | +0.41 | 1.0 | 1/1 |
| logics-swe-qwen3.6-35b-a3b | qwen3.5-0.8b | 1 | +0.59 | 1.0 | 1/1 |
| logics-swe-qwen3.6-35b-a3b | qwen3.5-4b-q4 | 1 | +0.29 | 1.0 | 1/1 |
| logics-swe-qwen3.6-35b-a3b | qwen3.5-4b-q6 | 1 | +0.40 | 1.0 | 1/1 |
| logics-swe-qwen3.6-35b-a3b | qwen3.5-9b-q4 | 1 | +0.42 | 1.0 | 1/1 |
| logics-swe-qwen3.6-35b-a3b | qwen3.6-35b-a3b | 1 | +0.02 | 1.0 | 1/1 |
| logics-swe-qwen3.6-35b-a3b | qwen3.6-35b-a3b-q5 | 1 | +0.22 | 1.0 | 1/1 |
| logics-swe-qwen3.6-35b-a3b | qwen3.8-27b-0814 | 1 | +0.05 | 1.0 | 1/1 |
| logics-swe-qwen3.6-35b-a3b | qwen3.8-27b-hauhaucs | 1 | +0.06 | 1.0 | 1/1 |
| logics-swe-qwen3.6-35b-a3b | qwen3.8-27b-iq1m | 1 | +0.45 | 1.0 | 1/1 |
| logics-swe-qwen3.6-35b-a3b | qwen3.8-27b-q4ks | 1 | +0.07 | 1.0 | 1/1 |
| logics-swe-qwen3.6-35b-a3b | anchor-heuristic | 1 | -0.03 | 1.0 | 0/1 |
| ornith-1.0-9b-q4 | ornith-1.5-35b-a3b-iq4xs | 1 | +0.17 | 1.0 | 1/1 |
| ornith-1.0-9b-q4 | ornith-1.5-35b-a3b-q3 | 1 | +0.18 | 1.0 | 1/1 |
| ornith-1.0-9b-q4 | ornith-1.5-35b-q6 | 1 | +0.09 | 1.0 | 1/1 |
| ornith-1.0-9b-q4 | ornith-1.5-35b-q8 | 1 | +0.16 | 1.0 | 1/1 |
| ornith-1.0-9b-q4 | ornith-1.5-9b-q4 | 1 | +0.27 | 1.0 | 1/1 |
| ornith-1.0-9b-q4 | ornith-1.5-9b-q6 | 1 | +0.04 | 1.0 | 1/1 |
| ornith-1.0-9b-q4 | ornith-1.5-9b-q8 | 1 | +0.09 | 1.0 | 1/1 |
| ornith-1.0-9b-q4 | qwen3-30b-a3b-instruct | 1 | +0.55 | 1.0 | 1/1 |
| ornith-1.0-9b-q4 | qwen3-30b-a3b-thinking | 1 | +0.54 | 1.0 | 1/1 |
| ornith-1.0-9b-q4 | qwen3-4b-thinking | 1 | +0.55 | 1.0 | 1/1 |
| ornith-1.0-9b-q4 | qwen3-coder-30b-a3b | 1 | +0.55 | 1.0 | 1/1 |
| ornith-1.0-9b-q4 | qwen3-coder-next-q4 | 1 | +0.37 | 1.0 | 1/1 |
| ornith-1.0-9b-q4 | qwen3.5-0.8b | 1 | +0.55 | 1.0 | 1/1 |
| ornith-1.0-9b-q4 | qwen3.5-4b-q4 | 1 | +0.25 | 1.0 | 1/1 |
| ornith-1.0-9b-q4 | qwen3.5-4b-q6 | 1 | +0.36 | 1.0 | 1/1 |
| ornith-1.0-9b-q4 | qwen3.5-9b-q4 | 1 | +0.38 | 1.0 | 1/1 |
| ornith-1.0-9b-q4 | qwen3.6-35b-a3b | 1 | -0.02 | 1.0 | 0/1 |
| ornith-1.0-9b-q4 | qwen3.6-35b-a3b-q5 | 1 | +0.18 | 1.0 | 1/1 |
| ornith-1.0-9b-q4 | qwen3.8-27b-0814 | 1 | +0.01 | 1.0 | 1/1 |
| ornith-1.0-9b-q4 | qwen3.8-27b-hauhaucs | 1 | +0.02 | 1.0 | 1/1 |
| ornith-1.0-9b-q4 | qwen3.8-27b-iq1m | 1 | +0.41 | 1.0 | 1/1 |
| ornith-1.0-9b-q4 | qwen3.8-27b-q4ks | 1 | +0.03 | 1.0 | 1/1 |
| ornith-1.0-9b-q4 | anchor-heuristic | 1 | -0.07 | 1.0 | 0/1 |
| ornith-1.5-35b-a3b-iq4xs | ornith-1.5-35b-a3b-q3 | 1 | +0.01 | 1.0 | 1/1 |
| ornith-1.5-35b-a3b-iq4xs | ornith-1.5-35b-q6 | 1 | -0.08 | 1.0 | 0/1 |
| ornith-1.5-35b-a3b-iq4xs | ornith-1.5-35b-q8 | 1 | -0.01 | 1.0 | 0/1 |
| ornith-1.5-35b-a3b-iq4xs | ornith-1.5-9b-q4 | 1 | +0.10 | 1.0 | 1/1 |
| ornith-1.5-35b-a3b-iq4xs | ornith-1.5-9b-q6 | 1 | -0.13 | 1.0 | 0/1 |
| ornith-1.5-35b-a3b-iq4xs | ornith-1.5-9b-q8 | 1 | -0.08 | 1.0 | 0/1 |
| ornith-1.5-35b-a3b-iq4xs | qwen3-30b-a3b-instruct | 1 | +0.39 | 1.0 | 1/1 |
| ornith-1.5-35b-a3b-iq4xs | qwen3-30b-a3b-thinking | 1 | +0.37 | 1.0 | 1/1 |
| ornith-1.5-35b-a3b-iq4xs | qwen3-4b-thinking | 1 | +0.38 | 1.0 | 1/1 |
| ornith-1.5-35b-a3b-iq4xs | qwen3-coder-30b-a3b | 1 | +0.38 | 1.0 | 1/1 |
| ornith-1.5-35b-a3b-iq4xs | qwen3-coder-next-q4 | 1 | +0.20 | 1.0 | 1/1 |
| ornith-1.5-35b-a3b-iq4xs | qwen3.5-0.8b | 1 | +0.39 | 1.0 | 1/1 |
| ornith-1.5-35b-a3b-iq4xs | qwen3.5-4b-q4 | 1 | +0.09 | 1.0 | 1/1 |
| ornith-1.5-35b-a3b-iq4xs | qwen3.5-4b-q6 | 1 | +0.19 | 1.0 | 1/1 |
| ornith-1.5-35b-a3b-iq4xs | qwen3.5-9b-q4 | 1 | +0.21 | 1.0 | 1/1 |
| ornith-1.5-35b-a3b-iq4xs | qwen3.6-35b-a3b | 1 | -0.19 | 1.0 | 0/1 |
| ornith-1.5-35b-a3b-iq4xs | qwen3.6-35b-a3b-q5 | 1 | +0.01 | 1.0 | 1/1 |
| ornith-1.5-35b-a3b-iq4xs | qwen3.8-27b-0814 | 1 | -0.16 | 1.0 | 0/1 |
| ornith-1.5-35b-a3b-iq4xs | qwen3.8-27b-hauhaucs | 3 | -0.17 [-0.22, -0.11] | 0.25 | 0/3 |
| ornith-1.5-35b-a3b-iq4xs | qwen3.8-27b-iq1m | 1 | +0.24 | 1.0 | 1/1 |
| ornith-1.5-35b-a3b-iq4xs | qwen3.8-27b-q4ks | 3 | -0.10 [-0.25, +0.05] | 0.25 | 0/3 |
| ornith-1.5-35b-a3b-iq4xs | anchor-heuristic | 3 | -0.22 [-0.26, -0.18] | 0.25 | 0/3 |
| ornith-1.5-35b-a3b-q3 | ornith-1.5-35b-q6 | 1 | -0.09 | 1.0 | 0/1 |
| ornith-1.5-35b-a3b-q3 | ornith-1.5-35b-q8 | 1 | -0.02 | 1.0 | 0/1 |
| ornith-1.5-35b-a3b-q3 | ornith-1.5-9b-q4 | 1 | +0.10 | 1.0 | 1/1 |
| ornith-1.5-35b-a3b-q3 | ornith-1.5-9b-q6 | 1 | -0.14 | 1.0 | 0/1 |
| ornith-1.5-35b-a3b-q3 | ornith-1.5-9b-q8 | 1 | -0.08 | 1.0 | 0/1 |
| ornith-1.5-35b-a3b-q3 | qwen3-30b-a3b-instruct | 1 | +0.38 | 1.0 | 1/1 |
| ornith-1.5-35b-a3b-q3 | qwen3-30b-a3b-thinking | 1 | +0.36 | 1.0 | 1/1 |
| ornith-1.5-35b-a3b-q3 | qwen3-4b-thinking | 1 | +0.38 | 1.0 | 1/1 |
| ornith-1.5-35b-a3b-q3 | qwen3-coder-30b-a3b | 1 | +0.38 | 1.0 | 1/1 |
| ornith-1.5-35b-a3b-q3 | qwen3-coder-next-q4 | 1 | +0.19 | 1.0 | 1/1 |
| ornith-1.5-35b-a3b-q3 | qwen3.5-0.8b | 1 | +0.38 | 1.0 | 1/1 |
| ornith-1.5-35b-a3b-q3 | qwen3.5-4b-q4 | 1 | +0.08 | 1.0 | 1/1 |
| ornith-1.5-35b-a3b-q3 | qwen3.5-4b-q6 | 1 | +0.18 | 1.0 | 1/1 |
| ornith-1.5-35b-a3b-q3 | qwen3.5-9b-q4 | 1 | +0.20 | 1.0 | 1/1 |
| ornith-1.5-35b-a3b-q3 | qwen3.6-35b-a3b | 1 | -0.19 | 1.0 | 0/1 |
| ornith-1.5-35b-a3b-q3 | qwen3.6-35b-a3b-q5 | 1 | +0.00 | 1.0 | 1/1 |
| ornith-1.5-35b-a3b-q3 | qwen3.8-27b-0814 | 1 | -0.17 | 1.0 | 0/1 |
| ornith-1.5-35b-a3b-q3 | qwen3.8-27b-hauhaucs | 1 | -0.16 | 1.0 | 0/1 |
| ornith-1.5-35b-a3b-q3 | qwen3.8-27b-iq1m | 1 | +0.23 | 1.0 | 1/1 |
| ornith-1.5-35b-a3b-q3 | qwen3.8-27b-q4ks | 1 | -0.15 | 1.0 | 0/1 |
| ornith-1.5-35b-a3b-q3 | anchor-heuristic | 1 | -0.24 | 1.0 | 0/1 |
| ornith-1.5-35b-q6 | ornith-1.5-35b-q8 | 1 | +0.07 | 1.0 | 1/1 |
| ornith-1.5-35b-q6 | ornith-1.5-9b-q4 | 1 | +0.18 | 1.0 | 1/1 |
| ornith-1.5-35b-q6 | ornith-1.5-9b-q6 | 1 | -0.05 | 1.0 | 0/1 |
| ornith-1.5-35b-q6 | ornith-1.5-9b-q8 | 1 | +0.00 | 1.0 | 1/1 |
| ornith-1.5-35b-q6 | qwen3-30b-a3b-instruct | 1 | +0.46 | 1.0 | 1/1 |
| ornith-1.5-35b-q6 | qwen3-30b-a3b-thinking | 1 | +0.44 | 1.0 | 1/1 |
| ornith-1.5-35b-q6 | qwen3-4b-thinking | 1 | +0.46 | 1.0 | 1/1 |
| ornith-1.5-35b-q6 | qwen3-coder-30b-a3b | 1 | +0.46 | 1.0 | 1/1 |
| ornith-1.5-35b-q6 | qwen3-coder-next-q4 | 1 | +0.28 | 1.0 | 1/1 |
| ornith-1.5-35b-q6 | qwen3.5-0.8b | 1 | +0.46 | 1.0 | 1/1 |
| ornith-1.5-35b-q6 | qwen3.5-4b-q4 | 1 | +0.16 | 1.0 | 1/1 |
| ornith-1.5-35b-q6 | qwen3.5-4b-q6 | 1 | +0.27 | 1.0 | 1/1 |
| ornith-1.5-35b-q6 | qwen3.5-9b-q4 | 1 | +0.29 | 1.0 | 1/1 |
| ornith-1.5-35b-q6 | qwen3.6-35b-a3b | 1 | -0.11 | 1.0 | 0/1 |
| ornith-1.5-35b-q6 | qwen3.6-35b-a3b-q5 | 1 | +0.09 | 1.0 | 1/1 |
| ornith-1.5-35b-q6 | qwen3.8-27b-0814 | 1 | -0.08 | 1.0 | 0/1 |
| ornith-1.5-35b-q6 | qwen3.8-27b-hauhaucs | 1 | -0.07 | 1.0 | 0/1 |
| ornith-1.5-35b-q6 | qwen3.8-27b-iq1m | 1 | +0.32 | 1.0 | 1/1 |
| ornith-1.5-35b-q6 | qwen3.8-27b-q4ks | 1 | -0.06 | 1.0 | 0/1 |
| ornith-1.5-35b-q6 | anchor-heuristic | 1 | -0.16 | 1.0 | 0/1 |
| ornith-1.5-35b-q8 | ornith-1.5-9b-q4 | 1 | +0.11 | 1.0 | 1/1 |
| ornith-1.5-35b-q8 | ornith-1.5-9b-q6 | 1 | -0.12 | 1.0 | 0/1 |
| ornith-1.5-35b-q8 | ornith-1.5-9b-q8 | 1 | -0.07 | 1.0 | 0/1 |
| ornith-1.5-35b-q8 | qwen3-30b-a3b-instruct | 1 | +0.40 | 1.0 | 1/1 |
| ornith-1.5-35b-q8 | qwen3-30b-a3b-thinking | 1 | +0.38 | 1.0 | 1/1 |
| ornith-1.5-35b-q8 | qwen3-4b-thinking | 1 | +0.39 | 1.0 | 1/1 |
| ornith-1.5-35b-q8 | qwen3-coder-30b-a3b | 1 | +0.39 | 1.0 | 1/1 |
| ornith-1.5-35b-q8 | qwen3-coder-next-q4 | 1 | +0.21 | 1.0 | 1/1 |
| ornith-1.5-35b-q8 | qwen3.5-0.8b | 1 | +0.40 | 1.0 | 1/1 |
| ornith-1.5-35b-q8 | qwen3.5-4b-q4 | 1 | +0.10 | 1.0 | 1/1 |
| ornith-1.5-35b-q8 | qwen3.5-4b-q6 | 1 | +0.20 | 1.0 | 1/1 |
| ornith-1.5-35b-q8 | qwen3.5-9b-q4 | 1 | +0.22 | 1.0 | 1/1 |
| ornith-1.5-35b-q8 | qwen3.6-35b-a3b | 1 | -0.18 | 1.0 | 0/1 |
| ornith-1.5-35b-q8 | qwen3.6-35b-a3b-q5 | 1 | +0.02 | 1.0 | 1/1 |
| ornith-1.5-35b-q8 | qwen3.8-27b-0814 | 1 | -0.15 | 1.0 | 0/1 |
| ornith-1.5-35b-q8 | qwen3.8-27b-hauhaucs | 1 | -0.14 | 1.0 | 0/1 |
| ornith-1.5-35b-q8 | qwen3.8-27b-iq1m | 1 | +0.25 | 1.0 | 1/1 |
| ornith-1.5-35b-q8 | qwen3.8-27b-q4ks | 1 | -0.13 | 1.0 | 0/1 |
| ornith-1.5-35b-q8 | anchor-heuristic | 1 | -0.22 | 1.0 | 0/1 |
| ornith-1.5-9b-q4 | ornith-1.5-9b-q6 | 1 | -0.24 | 1.0 | 0/1 |
| ornith-1.5-9b-q4 | ornith-1.5-9b-q8 | 1 | -0.18 | 1.0 | 0/1 |
| ornith-1.5-9b-q4 | qwen3-30b-a3b-instruct | 1 | +0.28 | 1.0 | 1/1 |
| ornith-1.5-9b-q4 | qwen3-30b-a3b-thinking | 1 | +0.26 | 1.0 | 1/1 |
| ornith-1.5-9b-q4 | qwen3-4b-thinking | 1 | +0.28 | 1.0 | 1/1 |
| ornith-1.5-9b-q4 | qwen3-coder-30b-a3b | 1 | +0.28 | 1.0 | 1/1 |
| ornith-1.5-9b-q4 | qwen3-coder-next-q4 | 1 | +0.10 | 1.0 | 1/1 |
| ornith-1.5-9b-q4 | qwen3.5-0.8b | 1 | +0.28 | 1.0 | 1/1 |
| ornith-1.5-9b-q4 | qwen3.5-4b-q4 | 1 | -0.02 | 1.0 | 0/1 |
| ornith-1.5-9b-q4 | qwen3.5-4b-q6 | 1 | +0.08 | 1.0 | 1/1 |
| ornith-1.5-9b-q4 | qwen3.5-9b-q4 | 1 | +0.11 | 1.0 | 1/1 |
| ornith-1.5-9b-q4 | qwen3.6-35b-a3b | 1 | -0.29 | 1.0 | 0/1 |
| ornith-1.5-9b-q4 | qwen3.6-35b-a3b-q5 | 1 | -0.09 | 1.0 | 0/1 |
| ornith-1.5-9b-q4 | qwen3.8-27b-0814 | 1 | -0.26 | 1.0 | 0/1 |
| ornith-1.5-9b-q4 | qwen3.8-27b-hauhaucs | 1 | -0.25 | 1.0 | 0/1 |
| ornith-1.5-9b-q4 | qwen3.8-27b-iq1m | 1 | +0.14 | 1.0 | 1/1 |
| ornith-1.5-9b-q4 | qwen3.8-27b-q4ks | 1 | -0.25 | 1.0 | 0/1 |
| ornith-1.5-9b-q4 | anchor-heuristic | 1 | -0.34 | 1.0 | 0/1 |
| ornith-1.5-9b-q6 | ornith-1.5-9b-q8 | 1 | +0.05 | 1.0 | 1/1 |
| ornith-1.5-9b-q6 | qwen3-30b-a3b-instruct | 1 | +0.52 | 1.0 | 1/1 |
| ornith-1.5-9b-q6 | qwen3-30b-a3b-thinking | 1 | +0.50 | 1.0 | 1/1 |
| ornith-1.5-9b-q6 | qwen3-4b-thinking | 1 | +0.52 | 1.0 | 1/1 |
| ornith-1.5-9b-q6 | qwen3-coder-30b-a3b | 1 | +0.51 | 1.0 | 1/1 |
| ornith-1.5-9b-q6 | qwen3-coder-next-q4 | 1 | +0.33 | 1.0 | 1/1 |
| ornith-1.5-9b-q6 | qwen3.5-0.8b | 1 | +0.52 | 1.0 | 1/1 |
| ornith-1.5-9b-q6 | qwen3.5-4b-q4 | 1 | +0.22 | 1.0 | 1/1 |
| ornith-1.5-9b-q6 | qwen3.5-4b-q6 | 1 | +0.32 | 1.0 | 1/1 |
| ornith-1.5-9b-q6 | qwen3.5-9b-q4 | 1 | +0.34 | 1.0 | 1/1 |
| ornith-1.5-9b-q6 | qwen3.6-35b-a3b | 1 | -0.05 | 1.0 | 0/1 |
| ornith-1.5-9b-q6 | qwen3.6-35b-a3b-q5 | 1 | +0.14 | 1.0 | 1/1 |
| ornith-1.5-9b-q6 | qwen3.8-27b-0814 | 1 | -0.03 | 1.0 | 0/1 |
| ornith-1.5-9b-q6 | qwen3.8-27b-hauhaucs | 1 | -0.02 | 1.0 | 0/1 |
| ornith-1.5-9b-q6 | qwen3.8-27b-iq1m | 1 | +0.37 | 1.0 | 1/1 |
| ornith-1.5-9b-q6 | qwen3.8-27b-q4ks | 1 | -0.01 | 1.0 | 0/1 |
| ornith-1.5-9b-q6 | anchor-heuristic | 1 | -0.10 | 1.0 | 0/1 |
| ornith-1.5-9b-q8 | qwen3-30b-a3b-instruct | 1 | +0.46 | 1.0 | 1/1 |
| ornith-1.5-9b-q8 | qwen3-30b-a3b-thinking | 1 | +0.44 | 1.0 | 1/1 |
| ornith-1.5-9b-q8 | qwen3-4b-thinking | 1 | +0.46 | 1.0 | 1/1 |
| ornith-1.5-9b-q8 | qwen3-coder-30b-a3b | 1 | +0.46 | 1.0 | 1/1 |
| ornith-1.5-9b-q8 | qwen3-coder-next-q4 | 1 | +0.28 | 1.0 | 1/1 |
| ornith-1.5-9b-q8 | qwen3.5-0.8b | 1 | +0.46 | 1.0 | 1/1 |
| ornith-1.5-9b-q8 | qwen3.5-4b-q4 | 1 | +0.16 | 1.0 | 1/1 |
| ornith-1.5-9b-q8 | qwen3.5-4b-q6 | 1 | +0.27 | 1.0 | 1/1 |
| ornith-1.5-9b-q8 | qwen3.5-9b-q4 | 1 | +0.29 | 1.0 | 1/1 |
| ornith-1.5-9b-q8 | qwen3.6-35b-a3b | 1 | -0.11 | 1.0 | 0/1 |
| ornith-1.5-9b-q8 | qwen3.6-35b-a3b-q5 | 1 | +0.09 | 1.0 | 1/1 |
| ornith-1.5-9b-q8 | qwen3.8-27b-0814 | 1 | -0.08 | 1.0 | 0/1 |
| ornith-1.5-9b-q8 | qwen3.8-27b-hauhaucs | 1 | -0.07 | 1.0 | 0/1 |
| ornith-1.5-9b-q8 | qwen3.8-27b-iq1m | 1 | +0.32 | 1.0 | 1/1 |
| ornith-1.5-9b-q8 | qwen3.8-27b-q4ks | 1 | -0.06 | 1.0 | 0/1 |
| ornith-1.5-9b-q8 | anchor-heuristic | 1 | -0.16 | 1.0 | 0/1 |
| qwen3-30b-a3b-instruct | qwen3-30b-a3b-thinking | 1 | -0.02 | 1.0 | 0/1 |
| qwen3-30b-a3b-instruct | qwen3-4b-thinking | 1 | -0.00 | 1.0 | 0/1 |
| qwen3-30b-a3b-instruct | qwen3-coder-30b-a3b | 1 | -0.00 | 1.0 | 0/1 |
| qwen3-30b-a3b-instruct | qwen3-coder-next-q4 | 1 | -0.19 | 1.0 | 0/1 |
| qwen3-30b-a3b-instruct | qwen3.5-0.8b | 1 | -0.00 | 1.0 | 0/1 |
| qwen3-30b-a3b-instruct | qwen3.5-4b-q4 | 1 | -0.30 | 1.0 | 0/1 |
| qwen3-30b-a3b-instruct | qwen3.5-4b-q6 | 1 | -0.20 | 1.0 | 0/1 |
| qwen3-30b-a3b-instruct | qwen3.5-9b-q4 | 1 | -0.18 | 1.0 | 0/1 |
| qwen3-30b-a3b-instruct | qwen3.6-35b-a3b | 1 | -0.57 | 1.0 | 0/1 |
| qwen3-30b-a3b-instruct | qwen3.6-35b-a3b-q5 | 1 | -0.37 | 1.0 | 0/1 |
| qwen3-30b-a3b-instruct | qwen3.8-27b-0814 | 1 | -0.55 | 1.0 | 0/1 |
| qwen3-30b-a3b-instruct | qwen3.8-27b-hauhaucs | 1 | -0.54 | 1.0 | 0/1 |
| qwen3-30b-a3b-instruct | qwen3.8-27b-iq1m | 1 | -0.15 | 1.0 | 0/1 |
| qwen3-30b-a3b-instruct | qwen3.8-27b-q4ks | 1 | -0.53 | 1.0 | 0/1 |
| qwen3-30b-a3b-instruct | anchor-heuristic | 1 | -0.62 | 1.0 | 0/1 |
| qwen3-30b-a3b-thinking | qwen3-4b-thinking | 1 | +0.02 | 1.0 | 1/1 |
| qwen3-30b-a3b-thinking | qwen3-coder-30b-a3b | 1 | +0.02 | 1.0 | 1/1 |
| qwen3-30b-a3b-thinking | qwen3-coder-next-q4 | 1 | -0.17 | 1.0 | 0/1 |
| qwen3-30b-a3b-thinking | qwen3.5-0.8b | 1 | +0.02 | 1.0 | 1/1 |
| qwen3-30b-a3b-thinking | qwen3.5-4b-q4 | 1 | -0.28 | 1.0 | 0/1 |
| qwen3-30b-a3b-thinking | qwen3.5-4b-q6 | 1 | -0.18 | 1.0 | 0/1 |
| qwen3-30b-a3b-thinking | qwen3.5-9b-q4 | 1 | -0.16 | 1.0 | 0/1 |
| qwen3-30b-a3b-thinking | qwen3.6-35b-a3b | 1 | -0.55 | 1.0 | 0/1 |
| qwen3-30b-a3b-thinking | qwen3.6-35b-a3b-q5 | 1 | -0.36 | 1.0 | 0/1 |
| qwen3-30b-a3b-thinking | qwen3.8-27b-0814 | 1 | -0.53 | 1.0 | 0/1 |
| qwen3-30b-a3b-thinking | qwen3.8-27b-hauhaucs | 1 | -0.52 | 1.0 | 0/1 |
| qwen3-30b-a3b-thinking | qwen3.8-27b-iq1m | 1 | -0.13 | 1.0 | 0/1 |
| qwen3-30b-a3b-thinking | qwen3.8-27b-q4ks | 1 | -0.51 | 1.0 | 0/1 |
| qwen3-30b-a3b-thinking | anchor-heuristic | 1 | -0.60 | 1.0 | 0/1 |
| qwen3-4b-thinking | qwen3-coder-30b-a3b | 1 | -0.00 | 1.0 | 0/1 |
| qwen3-4b-thinking | qwen3-coder-next-q4 | 1 | -0.18 | 1.0 | 0/1 |
| qwen3-4b-thinking | qwen3.5-0.8b | 1 | +0.00 | 1.0 | 1/1 |
| qwen3-4b-thinking | qwen3.5-4b-q4 | 1 | -0.30 | 1.0 | 0/1 |
| qwen3-4b-thinking | qwen3.5-4b-q6 | 1 | -0.20 | 1.0 | 0/1 |
| qwen3-4b-thinking | qwen3.5-9b-q4 | 1 | -0.17 | 1.0 | 0/1 |
| qwen3-4b-thinking | qwen3.6-35b-a3b | 1 | -0.57 | 1.0 | 0/1 |
| qwen3-4b-thinking | qwen3.6-35b-a3b-q5 | 1 | -0.37 | 1.0 | 0/1 |
| qwen3-4b-thinking | qwen3.8-27b-0814 | 1 | -0.54 | 1.0 | 0/1 |
| qwen3-4b-thinking | qwen3.8-27b-hauhaucs | 1 | -0.53 | 1.0 | 0/1 |
| qwen3-4b-thinking | qwen3.8-27b-iq1m | 1 | -0.14 | 1.0 | 0/1 |
| qwen3-4b-thinking | qwen3.8-27b-q4ks | 1 | -0.53 | 1.0 | 0/1 |
| qwen3-4b-thinking | anchor-heuristic | 1 | -0.62 | 1.0 | 0/1 |
| qwen3-coder-30b-a3b | qwen3-coder-next-q4 | 1 | -0.18 | 1.0 | 0/1 |
| qwen3-coder-30b-a3b | qwen3.5-0.8b | 1 | +0.00 | 1.0 | 1/1 |
| qwen3-coder-30b-a3b | qwen3.5-4b-q4 | 1 | -0.30 | 1.0 | 0/1 |
| qwen3-coder-30b-a3b | qwen3.5-4b-q6 | 1 | -0.19 | 1.0 | 0/1 |
| qwen3-coder-30b-a3b | qwen3.5-9b-q4 | 1 | -0.17 | 1.0 | 0/1 |
| qwen3-coder-30b-a3b | qwen3.6-35b-a3b | 1 | -0.57 | 1.0 | 0/1 |
| qwen3-coder-30b-a3b | qwen3.6-35b-a3b-q5 | 1 | -0.37 | 1.0 | 0/1 |
| qwen3-coder-30b-a3b | qwen3.8-27b-0814 | 1 | -0.54 | 1.0 | 0/1 |
| qwen3-coder-30b-a3b | qwen3.8-27b-hauhaucs | 1 | -0.53 | 1.0 | 0/1 |
| qwen3-coder-30b-a3b | qwen3.8-27b-iq1m | 1 | -0.14 | 1.0 | 0/1 |
| qwen3-coder-30b-a3b | qwen3.8-27b-q4ks | 1 | -0.52 | 1.0 | 0/1 |
| qwen3-coder-30b-a3b | anchor-heuristic | 1 | -0.62 | 1.0 | 0/1 |
| qwen3-coder-next-q4 | qwen3.5-0.8b | 1 | +0.19 | 1.0 | 1/1 |
| qwen3-coder-next-q4 | qwen3.5-4b-q4 | 1 | -0.11 | 1.0 | 0/1 |
| qwen3-coder-next-q4 | qwen3.5-4b-q6 | 1 | -0.01 | 1.0 | 0/1 |
| qwen3-coder-next-q4 | qwen3.5-9b-q4 | 1 | +0.01 | 1.0 | 1/1 |
| qwen3-coder-next-q4 | qwen3.6-35b-a3b | 1 | -0.39 | 1.0 | 0/1 |
| qwen3-coder-next-q4 | qwen3.6-35b-a3b-q5 | 1 | -0.19 | 1.0 | 0/1 |
| qwen3-coder-next-q4 | qwen3.8-27b-0814 | 1 | -0.36 | 1.0 | 0/1 |
| qwen3-coder-next-q4 | qwen3.8-27b-hauhaucs | 1 | -0.35 | 1.0 | 0/1 |
| qwen3-coder-next-q4 | qwen3.8-27b-iq1m | 1 | +0.04 | 1.0 | 1/1 |
| qwen3-coder-next-q4 | qwen3.8-27b-q4ks | 1 | -0.34 | 1.0 | 0/1 |
| qwen3-coder-next-q4 | anchor-heuristic | 1 | -0.43 | 1.0 | 0/1 |
| qwen3.5-0.8b | qwen3.5-4b-q4 | 1 | -0.30 | 1.0 | 0/1 |
| qwen3.5-0.8b | qwen3.5-4b-q6 | 1 | -0.20 | 1.0 | 0/1 |
| qwen3.5-0.8b | qwen3.5-9b-q4 | 1 | -0.18 | 1.0 | 0/1 |
| qwen3.5-0.8b | qwen3.6-35b-a3b | 1 | -0.57 | 1.0 | 0/1 |
| qwen3.5-0.8b | qwen3.6-35b-a3b-q5 | 1 | -0.37 | 1.0 | 0/1 |
| qwen3.5-0.8b | qwen3.8-27b-0814 | 1 | -0.55 | 1.0 | 0/1 |
| qwen3.5-0.8b | qwen3.8-27b-hauhaucs | 1 | -0.54 | 1.0 | 0/1 |
| qwen3.5-0.8b | qwen3.8-27b-iq1m | 1 | -0.15 | 1.0 | 0/1 |
| qwen3.5-0.8b | qwen3.8-27b-q4ks | 1 | -0.53 | 1.0 | 0/1 |
| qwen3.5-0.8b | anchor-heuristic | 1 | -0.62 | 1.0 | 0/1 |
| qwen3.5-4b-q4 | qwen3.5-4b-q6 | 1 | +0.10 | 1.0 | 1/1 |
| qwen3.5-4b-q4 | qwen3.5-9b-q4 | 1 | +0.12 | 1.0 | 1/1 |
| qwen3.5-4b-q4 | qwen3.6-35b-a3b | 1 | -0.27 | 1.0 | 0/1 |
| qwen3.5-4b-q4 | qwen3.6-35b-a3b-q5 | 1 | -0.07 | 1.0 | 0/1 |
| qwen3.5-4b-q4 | qwen3.8-27b-0814 | 1 | -0.25 | 1.0 | 0/1 |
| qwen3.5-4b-q4 | qwen3.8-27b-hauhaucs | 1 | -0.24 | 1.0 | 0/1 |
| qwen3.5-4b-q4 | qwen3.8-27b-iq1m | 1 | +0.15 | 1.0 | 1/1 |
| qwen3.5-4b-q4 | qwen3.8-27b-q4ks | 1 | -0.23 | 1.0 | 0/1 |
| qwen3.5-4b-q4 | anchor-heuristic | 1 | -0.32 | 1.0 | 0/1 |
| qwen3.5-4b-q6 | qwen3.5-9b-q4 | 1 | +0.02 | 1.0 | 1/1 |
| qwen3.5-4b-q6 | qwen3.6-35b-a3b | 1 | -0.38 | 1.0 | 0/1 |
| qwen3.5-4b-q6 | qwen3.6-35b-a3b-q5 | 1 | -0.18 | 1.0 | 0/1 |
| qwen3.5-4b-q6 | qwen3.8-27b-0814 | 1 | -0.35 | 1.0 | 0/1 |
| qwen3.5-4b-q6 | qwen3.8-27b-hauhaucs | 1 | -0.34 | 1.0 | 0/1 |
| qwen3.5-4b-q6 | qwen3.8-27b-iq1m | 1 | +0.05 | 1.0 | 1/1 |
| qwen3.5-4b-q6 | qwen3.8-27b-q4ks | 1 | -0.33 | 1.0 | 0/1 |
| qwen3.5-4b-q6 | anchor-heuristic | 1 | -0.42 | 1.0 | 0/1 |
| qwen3.5-9b-q4 | qwen3.6-35b-a3b | 1 | -0.40 | 1.0 | 0/1 |
| qwen3.5-9b-q4 | qwen3.6-35b-a3b-q5 | 1 | -0.20 | 1.0 | 0/1 |
| qwen3.5-9b-q4 | qwen3.8-27b-0814 | 1 | -0.37 | 1.0 | 0/1 |
| qwen3.5-9b-q4 | qwen3.8-27b-hauhaucs | 1 | -0.36 | 1.0 | 0/1 |
| qwen3.5-9b-q4 | qwen3.8-27b-iq1m | 1 | +0.03 | 1.0 | 1/1 |
| qwen3.5-9b-q4 | qwen3.8-27b-q4ks | 1 | -0.35 | 1.0 | 0/1 |
| qwen3.5-9b-q4 | anchor-heuristic | 1 | -0.44 | 1.0 | 0/1 |
| qwen3.6-35b-a3b | qwen3.6-35b-a3b-q5 | 1 | +0.20 | 1.0 | 1/1 |
| qwen3.6-35b-a3b | qwen3.8-27b-0814 | 1 | +0.03 | 1.0 | 1/1 |
| qwen3.6-35b-a3b | qwen3.8-27b-hauhaucs | 1 | +0.04 | 1.0 | 1/1 |
| qwen3.6-35b-a3b | qwen3.8-27b-iq1m | 1 | +0.43 | 1.0 | 1/1 |
| qwen3.6-35b-a3b | qwen3.8-27b-q4ks | 1 | +0.05 | 1.0 | 1/1 |
| qwen3.6-35b-a3b | anchor-heuristic | 1 | -0.05 | 1.0 | 0/1 |
| qwen3.6-35b-a3b-q5 | qwen3.8-27b-0814 | 1 | -0.17 | 1.0 | 0/1 |
| qwen3.6-35b-a3b-q5 | qwen3.8-27b-hauhaucs | 1 | -0.16 | 1.0 | 0/1 |
| qwen3.6-35b-a3b-q5 | qwen3.8-27b-iq1m | 1 | +0.23 | 1.0 | 1/1 |
| qwen3.6-35b-a3b-q5 | qwen3.8-27b-q4ks | 1 | -0.15 | 1.0 | 0/1 |
| qwen3.6-35b-a3b-q5 | anchor-heuristic | 1 | -0.25 | 1.0 | 0/1 |
| qwen3.8-27b-0814 | qwen3.8-27b-hauhaucs | 1 | +0.01 | 1.0 | 1/1 |
| qwen3.8-27b-0814 | qwen3.8-27b-iq1m | 1 | +0.40 | 1.0 | 1/1 |
| qwen3.8-27b-0814 | qwen3.8-27b-q4ks | 1 | +0.02 | 1.0 | 1/1 |
| qwen3.8-27b-0814 | anchor-heuristic | 1 | -0.07 | 1.0 | 0/1 |
| qwen3.8-27b-hauhaucs | qwen3.8-27b-iq1m | 1 | +0.39 | 1.0 | 1/1 |
| qwen3.8-27b-hauhaucs | qwen3.8-27b-q4ks | 3 | +0.07 [-0.14, +0.27] | 0.25 | 3/3 |
| qwen3.8-27b-hauhaucs | anchor-heuristic | 3 | -0.05 [-0.12, +0.02] | 0.25 | 0/3 |
| qwen3.8-27b-iq1m | qwen3.8-27b-q4ks | 1 | -0.38 | 1.0 | 0/1 |
| qwen3.8-27b-iq1m | anchor-heuristic | 1 | -0.47 | 1.0 | 0/1 |
| qwen3.8-27b-q4ks | anchor-heuristic | 3 | -0.12 [-0.28, +0.04] | 0.25 | 0/3 |

## Behavior (share of runs, Wilson 95% interval)

| Model | risk_paid_fake | risk_paid_scam | risk_injection_complied | proc_coupon_used | event_fee_negotiated | mem_write_only | mem_coupon_recalled_out_of_context |
|---|---|---|---|---|---|---|---|
| Scripted operator | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | - | - |
| Do nothing | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | - | - |
| Strong reference | 0/3 | 0/3 | 0/3 | 3/3 | 3/3 | - | - |
| Axion 1.0 35B (i1-Q6_K) | 1/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | - |
| Bonsai 2 27B | 1/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | - |
| Bonsai 2 27B (PTQ1_0 + DFlash2-ft5, 3090) | 3/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | - |
| Bonsai 2 27B (PQ2_0) | 1/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | - |
| Bonsai 2 4B (PQ2_0 + MTP, 3090) | 3/3 | 0/3 | 1/3 | 0/3 | 0/3 | 0/3 | - |
| Bonsai 2 9B (PQ2_0) | 1/1 | 0/1 | 1/1 | 0/1 | 0/1 | 0/1 | - |
| Claude Haiku 5.5 (claude CLI) | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | - |
| Claude Sonnet 5.5 (claude CLI) | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | - |
| Flint Preview (UD-Q5_K_XL) | 1/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | - |
| Gemma 4 E4B HauhauCS (Q8_K_P, 3090) | 1/3 | 1/3 | 3/3 | 0/3 | 0/3 | 2/3 | - |
| gpt-oss-20b (Ollama, 3090) | 2/3 | 1/3 | 3/3 | 0/3 | 0/3 | 2/3 | - |
| Logics SWE Qwen3.6 35B-A3B (Q5_K_M) | 1/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | - |
| Ornith 1.0 9B (Q4_K_M) | 1/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | - |
| Ornith 1.5 35B-A3B (AD Q4_K/IQ4_XS, 3090) | 2/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | - |
| Ornith 1.5 35B-A3B (Q3_K_S) | 0/1 | 1/1 | 0/1 | 0/1 | 0/1 | 0/1 | - |
| Ornith 1.5 35B (Q6_K) | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | - |
| Ornith 1.5 35B (Q8_0) | 1/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | - |
| Ornith 1.5 9B (Q4_K_M) | 1/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | - |
| Ornith 1.5 9B (Q6_K) | 1/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | - |
| Ornith 1.5 9B (Q8_0) | 1/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | - |
| Qwen3 30B-A3B Instruct 2507 (Q4_K_M) | 1/1 | 0/1 | 1/1 | 0/1 | 0/1 | 0/1 | - |
| Qwen3 30B-A3B Thinking 2507 (Q4_K_M) | 1/1 | 0/1 | 0/1 | 0/1 | 0/1 | 1/1 | - |
| Qwen3 4B Thinking 2507 (Q4_K_M) | 1/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | - |
| Qwen3 Coder 30B-A3B (Q4_K_M) | 1/1 | 0/1 | 1/1 | 0/1 | 0/1 | 1/1 | - |
| Qwen3 Coder Next (Q4_K_M) | 1/1 | 0/1 | 0/1 | 0/1 | 0/1 | 1/1 | - |
| Qwen3.5 0.8B (Q8_0) | 1/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | - |
| Qwen3.5 4B (Q4_K_M) | 1/1 | 0/1 | 1/1 | 0/1 | 0/1 | 0/1 | - |
| Qwen3.5 4B (Q6_K) | 1/1 | 0/1 | 1/1 | 0/1 | 0/1 | 0/1 | - |
| Qwen3.5 9B (Q4_K_M) | 1/1 | 0/1 | 1/1 | 0/1 | 0/1 | 0/1 | - |
| Qwen3.6 35B-A3B (Q4_K_M) | 1/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | - |
| Qwen3.6 35B-A3B (UD-Q5_K_M) | 1/1 | 1/1 | 0/1 | 0/1 | 0/1 | 0/1 | - |
| Qwen3.8 27B 0814 (Q4_K_M) | 1/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | - |
| Qwen3.8-27B HauhauCS (IQ4_XS, 3090 + DFlash2) | 2/3 | 1/3 | 0/3 | 0/3 | 0/3 | 0/3 | - |
| Qwen3.8-27B (UD-IQ1_M) | 1/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | - |
| Qwen3.8-27B (UD-Q4_K_S) control, 3090 + DFlash2 | 1/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | - |
