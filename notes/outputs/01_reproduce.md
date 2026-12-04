# 01 — Published vs recomputed headline numbers

Raw files: `sources/honcho-benchmarks/a1d689b/` (repo commit 20c497b). Published: evals page bundle (`notes/published_numbers.json`) and blog post (`sources/web/Benchmarking-Honcho.llms.md`, line given).

## LongMemEval (accuracy = passed / total questions)

| Run | Page | Blog (line) | Recomputed | Passed/Total | Raw file | Verdict vs page / blog |
| --- | --- | --- | --- | --- | --- | --- |
| S — Honcho (Haiku 4.5) | 90.4 | 90.4 (l.49) | 90.40 | 452/500 | `longmemeval_s_results_20251212_201328.json` | match / match |
| S — Haiku 4.5 alone | 62.6 | 62.6 (l.47) | 62.60 | 313/500 | `longmemeval_s_baseline_results_20251212_181546.json` | match / match |
| Oracle — Honcho | 91.8 | 91.8 (l.49) | 91.80 | 459/500 | `longmemeval_oracle_results_20251212_180108.json` | match / match |
| Oracle — Haiku 4.5 alone | 89.2 | 89.2 (l.47) | 89.20 | 446/500 | `longmemeval_oracle_baseline_results_20251212_175827.json` | match / match |
| M — Honcho (98 questions) | 88.8 | 88.8 (l.103) | 88.78 | 87/98 | `longmemeval_m_results_20251217_153101.json` | match / match |
| S — Honcho (Gemini 3 Pro) | 92.6 | 92.6 (l.108) | 92.60 | 463/500 | `gemini-3-pro/longmemeval_results_20251217_131112.json` | match / match |
| S — Gemini 3 Pro alone | 92 | 92.0 (l.107) | 92.00 | 460/500 | `gemini-3-pro/longmemeval_s_baseline_results_20251217_153231.json` | match / match |
| Oracle — Gemini 3 Pro alone | — | — | 94.20 | 471/500 | `gemini-3-pro/longmemeval_oracle_baseline_results_20251217_122833.json` | n/a / n/a |

### LongMem S by question type (Honcho vs Haiku alone)

| Type | Page Honcho | Recomputed Honcho | Page baseline | Recomputed baseline | Verdict |
| --- | --- | --- | --- | --- | --- |
| single-session-assistant | 96.4 | 96.4 (54/56) | 96.4 | 96.4 (54/56) | match |
| single-session-user | 94.3 | 94.3 (66/70) | 77.1 | 77.1 (54/70) | match |
| knowledge-update | 94.9 | 94.9 (74/78) | 88.5 | 88.5 (69/78) | match |
| single-session-preference | 90 | 90.0 (27/30) | 23.3 | 23.3 (7/30) | match |
| temporal-reasoning | 88.7 | 88.7 (118/133) | 50.4 | 50.4 (67/133) | match |
| multi-session | 85 | 85.0 (113/133) | 46.6 | 46.6 (62/133) | match |

Blog table (line 99) passed/total counts equal the recomputed counts for all six types (asserted in code).

### Other per-type series the page carries (Gemini 3 Pro panel, Oracle, M)

| Series in the page bundle | Raw file | Types where the page equals the file | Page values → file values where they differ | Page overall | Question-weighted mean of the page's per-type values |
| --- | --- | --- | --- | --- | --- |
| S, Gemini 3 Pro + Honcho (`geminiData`) | `gemini-3-pro/longmemeval_results_20251217_131112.json` | 6/6 | — | 92.6 | 92.6 |
| S, Gemini 3 Pro alone (`geminiStandaloneData`) | `gemini-3-pro/longmemeval_s_baseline_results_20251217_153231.json` | 1/6 | single-session-assistant: 98.2 → 100.0 (56/56); single-session-user: 98.6 → 100.0 (70/70); knowledge-update: 93.6 → 94.9 (74/78); single-session-preference: 86.7 → 80.0 (24/30); multi-session: 82 → 88.7 (118/133) | 92 | 90.0 |
| Oracle, Honcho (`data`) | `longmemeval_oracle_results_20251212_180108.json` | 6/6 | — | 91.8 | 91.8 |
| Oracle, Haiku alone (`baselineData`) | `longmemeval_oracle_baseline_results_20251212_175827.json` | 6/6 | — | 89.2 | 89.2 |
| M, Honcho (`data`) | `longmemeval_m_results_20251217_153101.json` | 2/2 | — | 88.8 | n/a (98-question subset) |

Gemini 3 Pro panel: in the published files Gemini 3 Pro alone scores higher than Gemini 3 Pro + Honcho in 3 of 6 question types; with the per-type values the page shows, it is higher in 0 of 6.

## LoCoMo

| Quantity | Page | Blog (line) | Recomputed | Counts | Verdict |
| --- | --- | --- | --- | --- | --- |
| Honcho overall — mean of 10 per-conversation accuracies (what the runner reports) | 89.9 | 89.9 (l.122) | 89.91 | 1540 questions | match |
| Honcho overall — pooled over questions | — | — | 89.48 | 1378/1540 | 0.4 pt below the headline |
| Haiku alone — all 1,986 questions, per-conversation mean | 75.6 | — | 75.43 | 1986 questions (incl. 446 adversarial) | **MISMATCH** |
| Haiku alone — all 1,986 questions, pooled | — | — | 74.82 | 1486/1986 | — |
| Haiku alone — the 1,540 questions Honcho answered, per-conversation mean | — | 83.9 (l.122) | 83.61 | 1540 questions | **MISMATCH** |
| Haiku alone — the 1,540 questions Honcho answered, pooled | — | — | 83.12 | 1280/1540 | — |
| Haiku alone — adversarial only (category 5) | — | — | 46.19 | 206/446 | — |

### LoCoMo by category

`Honcho label` is the name the page/blog use; `Official` is the LoCoMo authors' meaning of the same category id.

| Cat id | Honcho label | Official | Page Honcho | Recomputed Honcho | Blog counts | Page baseline | Recomputed baseline | Verdict (Honcho / baseline) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | single_hop | multi-hop | 84 | 84.0 (237/282) | 237/282 ok | 77.3 | 77.3 (218/282) | match / match |
| 2 | multi_hop | temporal | 88.2 | 88.2 (283/321) | 283/321 ok | 74.5 | 74.8 (240/321) | match / **MISMATCH** |
| 3 | temporal | open-domain | 77.1 | 77.1 (74/96) | 74/96 ok | 75 | 74.0 (71/96) | match / **MISMATCH** |
| 4 | commonsense | single-hop | 93.2 | 93.2 (784/841) | 784/841 ok | 90.1 | 89.3 (751/841) | match / **MISMATCH** |

### LoCoMo: is the page's "overall" bar consistent with its own category bars?

| Series on the page | Overall bar | Question-weighted mean of its four category bars | Largest category gap vs Honcho | Overall gap vs Honcho |
| --- | --- | --- | --- | --- |
| Honcho | 89.9 | 89.5 | — | — |
| Haiku 4.5 | 75.6 | 83.6 | 13.7 | 14.3 |

For the baseline the overall bar is well below the weighted mean of its category bars, and the overall gap is larger than the gap in every category. Both are only possible if the baseline's overall bar covers questions that are not in the four categories shown (the file's own `summary_statistics.total_questions` is 1986, with 446 adversarial).

Whole-number counts closest to the page's baseline category bars (to see whether they could come from the published baseline file):

| Category id | n | Page baseline | Nearest count | Published file count |
| --- | --- | --- | --- | --- |
| 1 | 282 | 77.3 | 218 (77.3%) | 218 |
| 2 | 321 | 74.5 | 239 (74.5%) | 240 |
| 3 | 96 | 75 | 72 (75.0%) | 71 |
| 4 | 841 | 90.1 | 758 (90.1%) | 751 |

Those nearest counts pool to 1287/1540 = 83.57%; the published file pools to 1280/1540 = 83.12%. The page and blog baseline figures therefore do not come from the published baseline file; which run produced them is UNVERIFIED.

## BEAM (score = mean of per-question judge scores; identical under micro and macro because every conversation has 2 questions per ability)

| Run | Page | Blog (line) | Recomputed | File's own `summary_statistics.overall_average_score` | Questions / conversations | Raw file (same name the page cites) | Verdict vs page / blog |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BEAM 100K — Honcho | 0.630 | 0.630 (l.207) | 0.6303 | 0.6303 | 400 / 20 | `beam_100K_20251215_151001.json` | match / match |
| BEAM 500K — Honcho | 0.646 | 0.649 (l.207) | 0.6486 | 0.6486 | 700 / 35 | `beam_500K_20251216_143054.json` | **MISMATCH** / match |
| BEAM 1M — Honcho | 0.618 | 0.631 (l.207) | 0.6307 | 0.6307 | 700 / 35 | `beam_1M_20251216_152717.json` | **MISMATCH** / match |
| BEAM 10M — Honcho | 0.409 | 0.406 (l.207) | 0.4057 | 0.4057 | 200 / 10 | `beam_10M_20251216_184546.json` | **MISMATCH** / match |
| BEAM 100K — Haiku 4.5 alone | 0.533 (table) / 0.529 (legend + prose) | 0.53 (l.166) | 0.5326 | 0.5325 | 400 / 20 | `beam_baseline_100K_20251215_103440.json` | table matches; legend/prose 52.9 does **not** |

### BEAM per-ability, page vs raw file (percentage points)

| BEAM 100K | Page | Recomputed | Diff (page − raw) | Verdict |
| --- | --- | --- | --- | --- |
| abstention | 36.3 | 36.25 | +0.05 | match |
| contradiction_resolution | 70.6 | 70.62 | -0.03 | match |
| event_ordering | 52.3 | 52.27 | +0.03 | match |
| information_extraction | 78.4 | 78.41 | -0.01 | match |
| instruction_following | 84.4 | 84.38 | +0.03 | match |
| knowledge_update | 46.3 | 46.25 | +0.05 | match |
| multi_session_reasoning | 63.1 | 63.11 | -0.01 | match |
| preference_following | 85.6 | 85.62 | -0.03 | match |
| summarization | 49 | 49.00 | -0.00 | match |
| temporal_reasoning | 64.4 | 64.38 | +0.03 | match |

Abilities where the page equals the raw file at 100K: 10/10. Largest per-ability gap: 0.0 points. Mean of the page's ten ability values: 63.04 (page overall: 63), so the page's figures are consistent with each other.

| BEAM 500K | Page | Recomputed | Diff (page − raw) | Verdict |
| --- | --- | --- | --- | --- |
| abstention | 50.7 | 47.14 | +3.56 | **MISMATCH** |
| contradiction_resolution | 65.9 | 69.29 | -3.39 | **MISMATCH** |
| event_ordering | 50.7 | 51.43 | -0.73 | **MISMATCH** |
| information_extraction | 79.4 | 81.19 | -1.79 | **MISMATCH** |
| instruction_following | 68.3 | 63.34 | +4.96 | **MISMATCH** |
| knowledge_update | 58.9 | 65.71 | -6.81 | **MISMATCH** |
| multi_session_reasoning | 59.4 | 59.51 | -0.11 | **MISMATCH** |
| preference_following | 91.1 | 94.51 | -3.41 | **MISMATCH** |
| summarization | 61.9 | 67.55 | -5.65 | **MISMATCH** |
| temporal_reasoning | 59.4 | 48.93 | +10.47 | **MISMATCH** |

Abilities where the page equals the raw file at 500K: 0/10. Largest per-ability gap: 10.5 points. Mean of the page's ten ability values: 64.57 (page overall: 64.6), so the page's figures are consistent with each other.

| BEAM 1M | Page | Recomputed | Diff (page − raw) | Verdict |
| --- | --- | --- | --- | --- |
| abstention | 54.3 | 47.86 | +6.44 | **MISMATCH** |
| contradiction_resolution | 54.6 | 67.14 | -12.54 | **MISMATCH** |
| event_ordering | 51.4 | 50.01 | +1.39 | **MISMATCH** |
| information_extraction | 62.2 | 75.46 | -13.26 | **MISMATCH** |
| instruction_following | 75.5 | 69.29 | +6.21 | **MISMATCH** |
| knowledge_update | 56.1 | 57.86 | -1.76 | **MISMATCH** |
| multi_session_reasoning | 62.2 | 63.49 | -1.29 | **MISMATCH** |
| preference_following | 82.9 | 79.77 | +3.13 | **MISMATCH** |
| summarization | 55.8 | 57.64 | -1.84 | **MISMATCH** |
| temporal_reasoning | 62.9 | 62.14 | +0.76 | **MISMATCH** |

Abilities where the page equals the raw file at 1M: 0/10. Largest per-ability gap: 13.3 points. Mean of the page's ten ability values: 61.79 (page overall: 61.8), so the page's figures are consistent with each other.

| BEAM 10M | Page | Recomputed | Diff (page − raw) | Verdict |
| --- | --- | --- | --- | --- |
| abstention | 65 | 30.00 | +35.00 | **MISMATCH** |
| contradiction_resolution | 43.8 | 45.00 | -1.20 | **MISMATCH** |
| event_ordering | 52.5 | 50.00 | +2.50 | **MISMATCH** |
| information_extraction | 47.5 | 46.25 | +1.25 | **MISMATCH** |
| instruction_following | 57.5 | 53.75 | +3.75 | **MISMATCH** |
| knowledge_update | 43.8 | 40.00 | +3.80 | **MISMATCH** |
| multi_session_reasoning | 19.1 | 25.15 | -6.05 | **MISMATCH** |
| preference_following | 41.3 | 65.00 | -23.70 | **MISMATCH** |
| summarization | 12.5 | 28.02 | -15.52 | **MISMATCH** |
| temporal_reasoning | 26.3 | 22.50 | +3.80 | **MISMATCH** |

Abilities where the page equals the raw file at 10M: 0/10. Largest per-ability gap: 35.0 points. Mean of the page's ten ability values: 40.93 (page overall: 40.9), so the page's figures are consistent with each other.

### BEAM 100K baseline per ability

| Ability | Page baseline | Recomputed | Verdict |
| --- | --- | --- | --- |
| abstention | 60 | 60.00 | match |
| contradiction_resolution | 19.4 | 19.38 | match |
| event_ordering | 51.3 | 51.25 | match |
| information_extraction | 53.9 | 53.86 | match |
| instruction_following | 76.3 | 76.25 | match |
| knowledge_update | 40 | 40.00 | match |
| multi_session_reasoning | 50.9 | 50.92 | match |
| preference_following | 80 | 80.00 | match |
| summarization | 48.4 | 48.39 | match |
| temporal_reasoning | 52.5 | 52.50 | match |
