# 05 — BEAM scoring audit

## 1. Score distribution per ability

Cells are counts of questions in each score bucket: `0 / (0,0.5) / 0.5 / (0.5,1) / 1`.

### Honcho 100K (400 questions)

| Ability | n | Mean | 0 | (0,0.5) | exactly 0.5 | (0.5,1) | 1 | ≥0.5 ("pass") | =1 ("ace") |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| abstention | 40 | 0.362 | 25 | 0 | 1 | 0 | 14 | 38% | 35% |
| contradiction_resolution | 40 | 0.706 | 1 | 11 | 2 | 7 | 19 | 70% | 48% |
| event_ordering | 40 | 0.523 | 0 | 0 | 38 | 1 | 1 | 100% | 2% |
| information_extraction | 40 | 0.784 | 3 | 1 | 5 | 9 | 22 | 90% | 55% |
| instruction_following | 40 | 0.844 | 3 | 1 | 5 | 0 | 31 | 90% | 78% |
| knowledge_update | 40 | 0.463 | 17 | 0 | 9 | 0 | 14 | 57% | 35% |
| multi_session_reasoning | 40 | 0.631 | 8 | 4 | 3 | 9 | 16 | 70% | 40% |
| preference_following | 40 | 0.856 | 2 | 0 | 6 | 3 | 29 | 95% | 72% |
| summarization | 40 | 0.490 | 2 | 14 | 7 | 15 | 2 | 60% | 5% |
| temporal_reasoning | 40 | 0.644 | 8 | 3 | 7 | 2 | 20 | 72% | 50% |
| ALL | 400 | 0.630 | 69 | 34 | 83 | 46 | 168 | 74% | 42% |

### Haiku alone 100K (400 questions)

| Ability | n | Mean | 0 | (0,0.5) | exactly 0.5 | (0.5,1) | 1 | ≥0.5 ("pass") | =1 ("ace") |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| abstention | 40 | 0.600 | 16 | 0 | 0 | 0 | 24 | 60% | 60% |
| contradiction_resolution | 40 | 0.194 | 13 | 23 | 2 | 2 | 0 | 10% | 0% |
| event_ordering | 40 | 0.512 | 0 | 0 | 39 | 0 | 1 | 100% | 2% |
| information_extraction | 40 | 0.539 | 15 | 2 | 2 | 5 | 16 | 57% | 40% |
| instruction_following | 40 | 0.762 | 7 | 1 | 3 | 1 | 28 | 80% | 70% |
| knowledge_update | 40 | 0.400 | 23 | 0 | 2 | 0 | 15 | 42% | 38% |
| multi_session_reasoning | 40 | 0.509 | 12 | 3 | 9 | 5 | 11 | 62% | 28% |
| preference_following | 40 | 0.800 | 3 | 3 | 5 | 1 | 28 | 85% | 70% |
| summarization | 40 | 0.484 | 4 | 14 | 4 | 15 | 3 | 55% | 8% |
| temporal_reasoning | 40 | 0.525 | 16 | 2 | 3 | 0 | 19 | 55% | 48% |
| ALL | 400 | 0.533 | 109 | 48 | 69 | 29 | 145 | 61% | 36% |

### Honcho 500K (700 questions)

| Ability | n | Mean | 0 | (0,0.5) | exactly 0.5 | (0.5,1) | 1 | ≥0.5 ("pass") | =1 ("ace") |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| abstention | 70 | 0.471 | 37 | 0 | 0 | 0 | 33 | 47% | 47% |
| contradiction_resolution | 70 | 0.693 | 4 | 17 | 4 | 12 | 33 | 70% | 47% |
| event_ordering | 70 | 0.514 | 0 | 0 | 68 | 0 | 2 | 100% | 3% |
| information_extraction | 70 | 0.812 | 7 | 2 | 6 | 7 | 48 | 87% | 69% |
| instruction_following | 70 | 0.633 | 20 | 2 | 8 | 0 | 40 | 69% | 57% |
| knowledge_update | 70 | 0.657 | 16 | 0 | 16 | 0 | 38 | 77% | 54% |
| multi_session_reasoning | 70 | 0.595 | 20 | 4 | 7 | 9 | 30 | 66% | 43% |
| preference_following | 70 | 0.945 | 1 | 1 | 3 | 3 | 62 | 97% | 89% |
| summarization | 70 | 0.675 | 5 | 13 | 5 | 23 | 24 | 74% | 34% |
| temporal_reasoning | 70 | 0.489 | 32 | 2 | 4 | 1 | 31 | 51% | 44% |
| ALL | 700 | 0.649 | 142 | 41 | 121 | 55 | 341 | 74% | 49% |

### Honcho 1M (700 questions)

| Ability | n | Mean | 0 | (0,0.5) | exactly 0.5 | (0.5,1) | 1 | ≥0.5 ("pass") | =1 ("ace") |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| abstention | 70 | 0.479 | 35 | 0 | 3 | 0 | 32 | 50% | 46% |
| contradiction_resolution | 70 | 0.671 | 6 | 16 | 3 | 16 | 29 | 69% | 41% |
| event_ordering | 70 | 0.500 | 0 | 0 | 68 | 2 | 0 | 100% | 0% |
| information_extraction | 70 | 0.755 | 8 | 3 | 8 | 12 | 39 | 84% | 56% |
| instruction_following | 70 | 0.693 | 15 | 4 | 6 | 2 | 43 | 73% | 61% |
| knowledge_update | 70 | 0.579 | 22 | 0 | 15 | 0 | 33 | 69% | 47% |
| multi_session_reasoning | 70 | 0.635 | 11 | 8 | 4 | 26 | 21 | 73% | 30% |
| preference_following | 70 | 0.798 | 2 | 7 | 7 | 13 | 41 | 87% | 59% |
| summarization | 70 | 0.576 | 5 | 21 | 3 | 27 | 14 | 63% | 20% |
| temporal_reasoning | 70 | 0.621 | 20 | 4 | 6 | 2 | 38 | 66% | 54% |
| ALL | 700 | 0.631 | 124 | 63 | 123 | 100 | 290 | 73% | 41% |

### Honcho 10M (200 questions)

| Ability | n | Mean | 0 | (0,0.5) | exactly 0.5 | (0.5,1) | 1 | ≥0.5 ("pass") | =1 ("ace") |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| abstention | 20 | 0.300 | 14 | 0 | 0 | 0 | 6 | 30% | 30% |
| contradiction_resolution | 20 | 0.450 | 5 | 6 | 1 | 4 | 4 | 45% | 20% |
| event_ordering | 20 | 0.500 | 0 | 0 | 20 | 0 | 0 | 100% | 0% |
| information_extraction | 20 | 0.463 | 10 | 0 | 1 | 1 | 8 | 50% | 40% |
| instruction_following | 20 | 0.537 | 6 | 1 | 4 | 2 | 7 | 65% | 35% |
| knowledge_update | 20 | 0.400 | 9 | 1 | 4 | 1 | 5 | 50% | 25% |
| multi_session_reasoning | 20 | 0.252 | 12 | 3 | 1 | 1 | 3 | 25% | 15% |
| preference_following | 20 | 0.650 | 6 | 0 | 2 | 0 | 12 | 70% | 60% |
| summarization | 20 | 0.280 | 8 | 6 | 1 | 5 | 0 | 30% | 0% |
| temporal_reasoning | 20 | 0.225 | 14 | 0 | 3 | 0 | 3 | 30% | 15% |
| ALL | 200 | 0.406 | 84 | 17 | 37 | 14 | 48 | 50% | 24% |

## 2. Event ordering sits on the 0.5 default

`beam_common.py:502-503,523`: with fewer than two aligned events `tau = 0.0`, and the score is `(tau + 1) / 2 = 0.5`. Alignment (`align_events`, lines 374-393) is plain substring matching between rubric phrases and extracted events.

| Run | Event-ordering questions | Score exactly 0.5 | Share | Other scores seen |
| --- | --- | --- | --- | --- |
| Honcho 100K | 40 | 38 | 95% | {0.908: 1, 1.0: 1} |
| Haiku alone 100K | 40 | 39 | 98% | {1.0: 1} |
| Honcho 500K | 70 | 68 | 97% | {1.0: 2} |
| Honcho 1M | 70 | 68 | 97% | {0.501: 1, 0.504: 1} |
| Honcho 10M | 20 | 20 | 100% | — |

Most common judge `reasoning` strings for Honcho 100K event ordering:
- 21× `Kendall tau-b coefficient: 0.000. Extracted 5 events from re…`
- 7× `Kendall tau-b coefficient: 0.000. Extracted 6 events from re…`
- 4× `Kendall tau-b coefficient: 0.000. Extracted 4 events from re…`
- 2× `Kendall tau-b coefficient: 0.000. Extracted 3 events from re…`

The official BEAM code scores this ability differently (`src/evaluation/compute_metrics.py::event_ordering_score`: LLM-based alignment, Kendall tau-b over the union of reference and system items, so unmatched answers are penalised rather than set to 0.5).

## 3. Is each question's score the mean of its nugget scores?

| Run | Rubric-scored questions | Score ≠ mean(nugget scores) by >0.01 | Mean score as published | Mean score recomputed from nuggets | Nugget count ≠ rubric length |
| --- | --- | --- | --- | --- | --- |
| Honcho 100K | 360 | 4 | 0.6422 | 0.6419 | 0 |
| Haiku alone 100K | 359 | 3 | 0.5349 | 0.5347 | 0 |
| Honcho 500K | 630 | 6 | 0.6635 | 0.6635 | 0 |
| Honcho 1M | 629 | 18 | 0.6449 | 0.6452 | 0 |
| Honcho 10M | 179 | 0 | 0.3935 | 0.3935 | 0 |

Nugget score values across all runs: {0.0: 1740, 0.5: 648, 1.0: 2945}; rubric-scored questions with no usable nugget list: 3.

## 4. Partial credit: how much of each score is 0.5s

"Full credit only" recomputes each rubric-scored question as mean(int(nugget score)) — partial 0.5s count as 0. That is the arithmetic in the official BEAM scoring code from its first release (2025-10-28, `evaluation.py`: `score += int(response['score'])`) until the fix on 2026-08-30 (commit b2da22e). Event ordering is left out of both columns because it is scored differently.

| Run | 9 rubric abilities, as published (partial credit) | Same data, full credit only | Share of nuggets scored 0.5 | Share of nuggets scored 1 |
| --- | --- | --- | --- | --- |
| Honcho 100K | 0.642 | 0.580 | 14.2% | 57.5% |
| Haiku alone 100K | 0.535 | 0.496 | 10.7% | 44.7% |
| Honcho 500K | 0.664 | 0.619 | 10.1% | 63.5% |
| Honcho 1M | 0.645 | 0.589 | 13.7% | 57.5% |
| Honcho 10M | 0.393 | 0.343 | 11.2% | 32.0% |

### Honcho vs Haiku alone at 100K: mean score vs how often each fully satisfies the rubric

| Ability | Honcho mean | Haiku mean | Honcho =1 | Haiku =1 | Honcho =0 | Haiku =0 | Honcho wins / ties / losses (per question) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| abstention | 0.362 | 0.600 | 14 | 24 | 25 | 16 | 4 / 23 / 13 |
| contradiction_resolution | 0.706 | 0.194 | 19 | 0 | 1 | 13 | 33 / 5 / 2 |
| event_ordering | 0.523 | 0.512 | 1 | 1 | 0 | 0 | 1 / 39 / 0 |
| information_extraction | 0.784 | 0.539 | 22 | 16 | 3 | 15 | 17 / 18 / 5 |
| instruction_following | 0.844 | 0.762 | 31 | 28 | 3 | 7 | 7 / 30 / 3 |
| knowledge_update | 0.463 | 0.400 | 14 | 15 | 17 | 23 | 11 / 21 / 8 |
| multi_session_reasoning | 0.631 | 0.509 | 16 | 11 | 8 | 12 | 14 / 18 / 8 |
| preference_following | 0.856 | 0.800 | 29 | 28 | 2 | 3 | 10 / 27 / 3 |
| summarization | 0.490 | 0.484 | 2 | 3 | 2 | 4 | 17 / 5 / 18 |
| temporal_reasoning | 0.644 | 0.525 | 20 | 19 | 8 | 16 | 14 / 18 / 8 |

## 5. "Easy to pass with 0.5, hard to ace": what the published scores show

The evals page and blog describe BEAM's judge as grading in a step function where 0.5 is relatively easy and 1.0 is quite difficult. Counts below exclude event ordering (its 0.5s are the alignment default, see section 2).

| Run | Rubric-scored questions | Score exactly 1 | Score exactly 0.5 | Score exactly 0 | Other | Nuggets scored 1 / 0.5 / 0 |
| --- | --- | --- | --- | --- | --- | --- |
| Honcho 100K | 360 | 167 (46%) | 45 (12%) | 69 (19%) | 79 (22%) | 58% / 14% / 28% |
| Haiku alone 100K | 360 | 144 (40%) | 30 (8%) | 109 (30%) | 77 (21%) | 45% / 11% / 45% |
| Honcho 500K | 630 | 339 (54%) | 53 (8%) | 142 (23%) | 96 (15%) | 63% / 10% / 26% |
| Honcho 1M | 630 | 290 (46%) | 55 (9%) | 124 (20%) | 161 (26%) | 57% / 14% / 29% |
| Honcho 10M | 180 | 48 (27%) | 17 (9%) | 84 (47%) | 31 (17%) | 32% / 11% / 57% |

## 6. The blog's "Top Score in Paper" column vs the BEAM paper

Paper: arXiv 2510.27246v1, Table 1 (`sources/web/arxiv_2510.27246v1.txt`): 12 system/model combinations per size (Qwen 2.5, Llama 4 Maverick, Gemini 2.0 Flash, GPT-4.1-nano; each as long-context, RAG and the paper's method).

| Size | Blog "Top Score in Paper" | Best "Average" in paper Table 1 | Paper: event ordering, range over 12 systems | Honcho harness: event ordering | Paper: contradiction resolution, max over 12 systems | Honcho: contradiction resolution |
| --- | --- | --- | --- | --- | --- | --- |
| 100K | 0.358 | 0.358 | 0.162–0.205 | 0.523 | 0.050 | 0.706 |
| 500K | 0.359 | 0.359 | 0.180–0.244 | 0.514 | 0.053 | 0.693 |
| 1M | 0.336 | 0.336 | 0.179–0.214 | 0.500 | 0.050 | 0.671 |
| 10M | 0.266 | 0.266 | 0.173–0.266 | 0.500 | 0.050 | 0.450 |

Haiku 4.5 alone in Honcho's harness at 100K: overall 0.533, event ordering 0.512, contradiction resolution 0.194. The paper's systems, judge model (`gpt-4.1-mini`, official `src/llm.py`), event-ordering metric and (until 2026-08-30) score arithmetic all differ from Honcho's harness, so the two columns are not on one scale. Whether the paper's table was produced with the released `int()` code is UNVERIFIED.
