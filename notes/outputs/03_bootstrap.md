# 03 — Bootstrap confidence intervals

10,000 bootstrap resamples, seed 20261201, percentile method. All intervals are 95%.

**Single runs.** Every headline number is backed by exactly one result file in `honcho-benchmarks/a1d689b/` (one Honcho run and at most one baseline run per benchmark). The intervals below cover question-sampling noise only.

## LongMemEval

| Quantity | Estimate | 95% CI (bootstrap over questions) | Wilson 95% CI | n |
| --- | --- | --- | --- | --- |
| S — Honcho (Haiku) | 90.4 | [87.8, 93.0] | [87.5, 92.7] | 500 |
| S — Haiku alone | 62.6 | [58.4, 67.0] | [58.3, 66.7] | 500 |
| Oracle — Honcho | 91.8 | [89.2, 94.2] | [89.1, 93.9] | 500 |
| Oracle — Haiku alone | 89.2 | [86.4, 91.8] | [86.2, 91.6] | 500 |
| S — Honcho (Gemini 3 Pro) | 92.6 | [90.2, 94.8] | [90.0, 94.6] | 500 |
| S — Gemini 3 Pro alone | 92.0 | [89.4, 94.2] | [89.3, 94.1] | 500 |
| M — Honcho (98 q) | 88.8 | [82.7, 94.9] | [81.0, 93.6] | 98 |

| Paired gap (same question IDs) | Estimate (points) | 95% CI |  | n |
| --- | --- | --- | --- | --- |
| S: Honcho − Haiku alone | +27.8 | [23.2, 32.2] | — | 500 |
| Oracle: Honcho − Haiku alone | +2.6 | [-0.4, 5.6] | — | 500 |
| S: Honcho(Gemini 3 Pro) − Gemini 3 Pro alone | +0.6 | [-1.6, 2.8] | — | 500 |
| Honcho S − Honcho Oracle ("almost no drop-off") | -1.4 | [-4.0, 1.0] | — | 500 |
| Honcho M − Honcho S on the same 98 IDs | -5.1 | [-12.2, 2.0] | — | 98 |

Per question type, LongMem S (Honcho, bootstrap over questions):

| Type | n | Honcho | 95% CI | Haiku alone | 95% CI |
| --- | --- | --- | --- | --- | --- |
| knowledge-update | 78 | 94.9 | [89.7, 98.7] | 88.5 | [80.8, 94.9] |
| multi-session | 133 | 85.0 | [78.9, 91.0] | 46.6 | [38.3, 54.9] |
| single-session-assistant | 56 | 96.4 | [91.1, 100.0] | 96.4 | [91.1, 100.0] |
| single-session-preference | 30 | 90.0 | [76.7, 100.0] | 23.3 | [10.0, 40.0] |
| single-session-user | 70 | 94.3 | [88.6, 98.6] | 77.1 | [67.1, 85.7] |
| temporal-reasoning | 133 | 88.7 | [83.5, 94.0] | 50.4 | [42.1, 59.4] |

## LoCoMo (1,540 matched questions, 10 conversations)

| Quantity | Estimate | CI, resampling questions | CI, resampling conversations |
| --- | --- | --- | --- |
| Honcho, pooled | 89.48 | [87.92, 90.97] | [88.14, 91.01] |
| Honcho, per-conversation mean (the published 89.9) | 89.91 | — | [88.31, 91.72] |
| Haiku alone, pooled (same 1,540) | 83.12 | [81.23, 85.00] | [81.32, 84.98] |
| Haiku alone, per-conversation mean (same 1,540) | 83.61 | — | [81.57, 85.58] |
| Gap Honcho − Haiku, pooled (paired) | +6.36 | [4.48, 8.25] | [5.00, 7.62] |
| Gap, per-conversation mean (paired) | +6.30 | — | [4.95, 7.60] |

Per-conversation Honcho accuracy ranges from 86.5% to 96.3% (SD 3.0 points across 10 conversations).

### Is 86.9% → 89.9% distinguishable from noise?

- The 86.9% run has no published per-question file, so no paired test is possible.
- New run, per-conversation mean 89.91%: conversation-level 95% CI [88.31, 91.72]; question-level CI of the pooled score [87.92, 90.97]. 86.9 is outside the conversation-level interval and outside the question-level one.
- If the old run is assumed to be an independent sample of 1540 questions at 86.9% (an assumption — its n is not published here), the difference has a standard error of 1.16 points, i.e. z = 2.59. That ignores correlation within the 10 conversations, run-to-run variation, and every pipeline change between the two posts (deriver model, transcript injection, image captions).

## BEAM

| Run | Score | CI, resampling questions | CI, resampling conversations | Questions / conversations |
| --- | --- | --- | --- | --- |
| Honcho 100K | 0.630 | [0.592, 0.668] | [0.603, 0.657] | 400 / 20 |
| Honcho 500K | 0.649 | [0.619, 0.678] | [0.624, 0.673] | 700 / 35 |
| Honcho 1M | 0.631 | [0.603, 0.660] | [0.604, 0.657] | 700 / 35 |
| Honcho 10M | 0.406 | [0.351, 0.463] | [0.349, 0.452] | 200 / 10 |
| Haiku alone 100K | 0.533 | [0.493, 0.573] | [0.491, 0.573] | 400 / 20 |

### 100K: Honcho − Haiku alone (paired by question)

| Subset | n | Gap (points) | CI, resampling questions | CI, resampling conversations |
| --- | --- | --- | --- | --- |
| all 400 questions (published comparison) | 400 | +9.8 | [5.3, 14.2] | [4.7, 14.9] |
| 14 conversations where the baseline was not truncated | 280 | +4.7 | [-0.1, 9.7] | [0.1, 9.4] |
| 6 conversations where the baseline was truncated | 120 | +21.6 | [12.4, 30.7] | [16.1, 28.5] |
| untruncated, excluding contradiction_resolution and instruction_following | 224 | -0.7 | [-6.1, 4.5] | [-6.4, 4.9] |

### 100K per ability (40 questions each; paired gap, resampling questions)

| Ability | Honcho | 95% CI | Haiku alone | 95% CI | Gap (points) | 95% CI of gap | Gap CI excludes 0? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| abstention | 36.2 | [22.5, 51.2] | 60.0 | [45.0, 75.0] | -23.8 | [-42.5, -6.2] | yes |
| contradiction_resolution | 70.6 | [59.7, 80.6] | 19.4 | [14.1, 25.3] | +51.2 | [40.0, 62.2] | yes |
| event_ordering | 52.3 | [50.0, 55.8] | 51.2 | [50.0, 53.8] | +1.0 | [0.0, 3.1] | no |
| information_extraction | 78.4 | [68.3, 87.5] | 53.9 | [40.1, 67.6] | +24.6 | [9.5, 39.8] | yes |
| instruction_following | 84.4 | [74.4, 93.1] | 76.2 | [63.7, 87.5] | +8.1 | [-0.6, 18.8] | no |
| knowledge_update | 46.2 | [32.5, 60.0] | 40.0 | [25.0, 55.0] | +6.2 | [-11.2, 23.8] | no |
| multi_session_reasoning | 63.1 | [50.9, 74.8] | 50.9 | [38.9, 63.1] | +12.2 | [2.1, 23.2] | yes |
| preference_following | 85.6 | [76.9, 93.1] | 80.0 | [69.4, 90.0] | +5.6 | [-3.8, 15.0] | no |
| summarization | 49.0 | [39.8, 57.9] | 48.4 | [38.5, 58.3] | +0.6 | [-8.9, 10.3] | no |
| temporal_reasoning | 64.4 | [51.9, 76.9] | 52.5 | [38.1, 66.9] | +11.9 | [-4.4, 28.1] | no |

### Across sizes (different conversations, so unpaired; resampling conversations)

| Comparison | Difference (points) | 95% CI | CI excludes 0? |
| --- | --- | --- | --- |
| Honcho 500K − Honcho 100K | +1.8 | [-1.8, 5.5] | no |
| Honcho 1M − Honcho 100K | +0.0 | [-3.9, 3.9] | no |
| Honcho 1M − Honcho 500K | -1.8 | [-5.4, 1.8] | no |
| Honcho 10M − Honcho 1M | -22.5 | [-28.6, -17.0] | yes |
| Honcho 10M − Honcho 100K | -22.5 | [-28.8, -17.0] | yes |
