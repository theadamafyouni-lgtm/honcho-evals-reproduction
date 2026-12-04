# 10 — Competitor numbers on the evals page

## 1. Where the competitor numbers come from

- Result files in `honcho-benchmarks/a1d689b/`: 21; with a competitor's name in the file name: 0. No raw competitor results are published, so none of the competitor bars can be recomputed from Plastic Labs' files.
- The page intro says Honcho was "measured … against Claude Haiku 4.5 …, Mem0, and Zep" (`sources/web/honcho.dev_evals.txt` line 90). The bundle carries no source or citation for the competitor values.

### LoCoMo — Mem0

| Page label | Page value (Mem0) | Mem0 paper, Table 1 J score | Mem0 paper column | Equal? |
| --- | --- | --- | --- | --- |
| Single-Hop | 67.13 | 67.13 | Single Hop | yes |
| Multi-Hop | 51.15 | 51.15 | Multi-Hop | yes |
| Commonsense | 72.93 | 72.93 | Open Domain | yes |
| Temporal | 55.51 | 55.51 | Temporal | yes |
| Overall | 66.88 | 66.88 | Table 2 overall J | yes |

Source: `sources/web/arxiv_2504.19413v1.txt` lines 148 and 226 (arXiv 2504.19413v1). These are Mem0's self-reported scores.

### LoCoMo — Zep

Zep publishes per-question grades (`getzep/zep-papers`, HEAD `4b7f26c 2025-07-11T11:53:16-04:00 fix category mapping`, file `kg_architecture_agent_memory/locomo_eval/data/zep_locomo_grades.json`): 1540 questions, question text differs from the official dataset in 0, category id differs in 0. Overall from that file: 75.13% (page: 75.14).

| LoCoMo category id | Questions | Zep accuracy recomputed from its grades | Page shows this value under | Honcho's own bar under that label is category |
| --- | --- | --- | --- | --- |
| 1 | 282 | 74.11% (209/282) | "Single-Hop" | 1 |
| 2 | 321 | 66.04% (212/321) | "Multi-Hop" | 2 |
| 3 | 96 | 67.71% (65/96) | "Commonsense" | 4 |
| 4 | 841 | 79.79% (671/841) | "Temporal" | 3 |

Zep's own labels for those four values, from the history of its results README:

| Commit | Date | Message | Single-Hop | Multi-Hop | Open Domain | Temporal |
| --- | --- | --- | --- | --- | --- | --- |
| `4306ce6` | 2025-07-03 | add readme for scores | 74.11 | 66.04 | 67.71 | 79.79 |
| `4b7f26c` | 2025-07-11 | fix category mapping | 79.79 | 74.11 | 66.04 | 67.71 |

The page uses the labels of the first row; Zep replaced them in the second ("fix category mapping") five months before the page's publication date (2025-12-19).

## 2. LoCoMo chart: which questions each bar was computed on

Mem0's code reports by category number only (`evaluation/generate_scores.py` in `mem0ai/mem0` before commit 9315e30), so the paper's column names have to be mapped back to category ids by arithmetic: for each method with J scores in both tables, the question-weighted mean of the four per-category scores must equal the overall score. Category sizes: 1: 282, 2: 321, 3: 96, 4: 841.

| Method (Mem0 paper) | Per-category J (Single Hop, Multi-Hop, Open Domain, Temporal) | Overall J (Table 2) | Best assignment → category ids | Weighted mean | Error | Error of 2nd-best assignment |
| --- | --- | --- | --- | --- | --- | --- |
| A-Mem | 39.79, 18.85, 54.05, 49.91 | 48.38 | (1, 3, 4, 2) | 48.382 | 0.002 | 0.255 |
| LangMem | 62.23, 47.92, 71.12, 23.43 | 58.10 | (1, 3, 4, 2) | 58.105 | 0.005 | 0.356 |
| Zep | 61.70, 41.35, 76.60, 49.31 | 65.99 | (1, 3, 4, 2) | 65.986 | 0.004 | 0.310 |
| OpenAI | 63.79, 42.92, 62.29, 21.71 | 52.90 | (1, 3, 4, 2) | 52.899 | 0.001 | 0.543 |
| Mem0 | 67.13, 51.15, 72.93, 55.51 | 66.88 | (1, 3, 4, 2) | 66.879 | 0.001 | 0.233 |
| Mem0g | 65.71, 47.19, 75.71, 58.13 | 68.44 | (1, 3, 4, 2) | 68.437 | 0.003 | 0.189 |

The same assignment is the best fit for every method: {'Single Hop': 1, 'Multi-Hop': 3, 'Open Domain': 4, 'Temporal': 2}. This is an inference from Mem0's published numbers, not something Mem0 documents.

### Bars that share a label on the page

| Page label | Honcho bar: category id (official meaning, n) | Zep bar: category id (n) | Mem0 bar: category id (n) | All three on the same questions? |
| --- | --- | --- | --- | --- |
| Single-Hop | 1 (multi-hop, 282) | 1 (282) | 1 (282) | yes |
| Multi-Hop | 2 (temporal, 321) | 2 (321) | 3 (96) | **no** |
| Commonsense | 4 (single-hop, 841) | 3 (96) | 4 (841) | **no** |
| Temporal | 3 (open-domain, 96) | 4 (841) | 2 (321) | **no** |

### The same numbers lined up by category id

| Category id | Official meaning | n | Honcho (raw file) | Haiku alone (raw file) | Zep (self-reported) | Mem0 (self-reported; id inferred) |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | multi-hop | 282 | 84.0 | 77.3 | 74.11 | 67.13 |
| 2 | temporal | 321 | 88.2 | 74.8 | 66.04 | 55.51 |
| 3 | open-domain | 96 | 77.1 | 74.0 | 67.71 | 51.15 |
| 4 | single-hop | 841 | 93.2 | 89.3 | 79.79 | 72.93 |

## 3. LongMem S: the Zep overlay

| Quantity | Page (Zep) | Zep paper, gpt-4o-mini | Zep paper, gpt-4o | Page value matches |
| --- | --- | --- | --- | --- |
| Overall | 71.2 | 63.8 | 71.2 | gpt-4o |
| Single-Session Assistant | 75 | 75.0 | 80.4 | gpt-4o-mini |
| Single-Session User | 92.9 | 92.9 | 92.9 | gpt-4o-mini and gpt-4o |
| Knowledge Update | 74.4 | 74.4 | 83.3 | gpt-4o-mini |
| Single-Session Preference | 53.3 | 53.3 | 56.7 | gpt-4o-mini |
| Temporal Reasoning | 54.1 | 54.1 | 62.4 | gpt-4o-mini |
| Multi-Session | 47.4 | 47.4 | 57.9 | gpt-4o-mini |

Source: `sources/web/arxiv_2501.13956v1.txt` (arXiv 2501.13956v1), overall rows at lines 200 and 204, per-type rows at lines 212-234.

Internal consistency of the other overlays (question-weighted mean of the per-type values the page shows, using the 500-question type counts):

| System | Overall on page | Weighted mean of its per-type values on page |
| --- | --- | --- |
| Zep | 71.2 | 63.2 |
| Supermemory (GPT-5) | 84.6 | 84.6 |
| Hindsight (Gemini 3 Pro) | 91.4 | 91.4 |

Supermemory's and Hindsight's own publications were not fetched for this audit; their sources are UNVERIFIED.

## 4. Answer model and judge behind each LoCoMo bar

| Bar | Answer model | Judge | Evidence |
| --- | --- | --- | --- |
| Honcho | Claude Haiku 4.5 (whole transcript in the prompt, see 02 A4) | gpt-4o-mini, Honcho's own prompt | `tests/bench/locomo_common.py:286-348, 400-409` |
| Haiku 4.5 | Claude Haiku 4.5 | same as Honcho | `tests/bench/locomo_baseline.py` |
| Zep | gpt-4o-mini | gpt-4o-mini, Zep's own prompt | `kg_architecture_agent_memory/locomo_eval/zep_locomo_responses.py:63`, `zep_locomo_eval.py:52` |
| Mem0 | GPT-4o-mini | LLM judge defined in Mem0's paper | `sources/web/arxiv_2504.19413v1.txt` line 45 and Table 1 caption |

## 5. What a competitor publishes today

`mem0ai/mem0` README at HEAD (`cae3d8c 2026-11-27T21:13:43+05:30`), table "New Memory Algorithm (April 2026)" — Mem0's own claims, not audited here:

| Benchmark | Mem0 README, new algorithm | Honcho evals page | Honcho raw file |
| --- | --- | --- | --- |
| LoCoMo | 92.5 | 89.9 | 89.9 (per-conversation mean) |
| LongMemEval | 94.4 | 90.4 (S) | 90.4 |
| BEAM 1M | 64.1 | 61.8 | 63.1 |
| BEAM 10M | 48.6 | 40.9 | 40.6 |

The evals page still shows Mem0 at 66.88 on LoCoMo and states "Top scores across all BEAM tests" (`sources/web/honcho.dev_evals.txt` line 114).
