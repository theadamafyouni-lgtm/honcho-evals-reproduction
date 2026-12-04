# 07 — Token and cost claims

## Claims as published

| Where | Claim | Source |
| --- | --- | --- |
| Homepage | "60-90% Token savings" under "Open Benchmarks — Verify on GitHub" | `sources/web/honcho.dev.txt` lines 201-206 |
| Evals page | LongMem S: 89% fewer tokens (uses 11.4% of context) | bundle `E.S.tokenEfficiency` |
| Evals page | LoCoMo: 52% fewer tokens (efficiency 47.9%) | bundle, `Ju` call in LoCoMo section |
| Evals page | BEAM 100K: 15.8% fewer tokens (efficiency 84.2%) | bundle `v["100K"].tokenEfficiency` |
| Evals page | BEAM 500K: 91.0% fewer tokens (efficiency 9%) | bundle `v["500K"].tokenEfficiency` |
| Evals page | BEAM 1M: 94.8% fewer tokens (efficiency 5.2%) | bundle `v["1M"].tokenEfficiency` |
| Evals page | BEAM 10M: 99.5% fewer tokens (efficiency 0.5%) | bundle `v["10M"].tokenEfficiency` |
| Evals page | LongMem Oracle efficiency 261.7% (i.e. 2.6× the context) | bundle `E.Oracle.tokenEfficiency` |
| Blog | LongMem S: "median 5%, mean 11%"; "~12,650 of the ~115,000 available tokens"; BEAM 10M "0.5%" | `Benchmarking-Honcho.llms.md` l.49, l.223 |

The homepage range (60-90%) contains one of the three headline figures on the evals page (89%); the other two (52%, 16%) are below it.

## LongMem S

| Quantity | Value | Source |
| --- | --- | --- |
| Mean of per-question ratio (tokens used / tokens available) | 11.44% | result file, recomputed |
| Median ratio | 5.29% | recomputed |
| Questions where Honcho used more tokens than the whole haystack (ratio > 1) | 1 | recomputed |
| Mean tokens used by the dialectic (Claude tokens, uncached input) | 11,622 | result file |
| Mean haystack size counted with o200k_base (the denominator) | 101,571 | result file |
| Mean input tokens the Haiku baseline was actually billed | 116,833 | baseline file `input_tokens` |
| Ratio against the baseline's actual input tokens | 9.95% | recomputed |
| Cache-read tokens in this run | 0 | stats file |
| Deriver (ingestion) LLM calls | 23,796 (47.6 per question) | stats file; token counts for these calls are not logged |
| Per-question `tokens_used` values shared with another question | 275 of 500 (10 identical to the previous question) | result file |

How `tokens_used` is measured: `tests/bench/longmem.py:214-247` reads the *most recent* `dialectic_chat_*` entry in a shared metrics file after each answer, while questions run concurrently (batch size 10, line 1108). Identical values on different questions are what a mis-attributed reading would look like; they can also occur when two answers used no tool calls and near-identical prompts.

Not in the numerator: output tokens, and every ingestion token. Each LongMem question has its own haystack, so the deriver must read all of it (≈101.6K tokens, on a cheaper model) to answer one question.

## LoCoMo

| Quantity | Value | Source |
| --- | --- | --- |
| Dialectic calls logged | 1,535 (1,540 questions; 5 returned HTTP 500) | stats file |
| Mean total input tokens per question | 47,149 | `dialectic_chat_input_tokens` |
| …of which read from cache | 40,056 | `dialectic_chat_cache_read_input_tokens` |
| …of which uncached | 7,093 | `dialectic_chat_uncached_input_tokens` |
| Minimum total input tokens on any question | 26,934 | stats file |
| Mean conversation size, Honcho run (with captions) / baseline run (text only) | 18,129 / 15,966 | result files `total_tokens` |
| Same, weighted by number of questions | 18,472 / 16,262 | recomputed |

| Candidate definition of "token efficiency" | Value | Published 47.9%? |
| --- | --- | --- |
| uncached input ÷ mean conversation tokens (Honcho count) | 39.1% | no |
| uncached input ÷ question-weighted conversation tokens (Honcho count) | 38.4% | no |
| uncached input ÷ mean conversation tokens (baseline count) | 44.4% | no |
| uncached input ÷ question-weighted conversation tokens (baseline count) | 43.6% | no |
| **total** input ÷ question-weighted conversation tokens (Honcho count) | 255.2% | no |
| **total** input ÷ question-weighted conversation tokens (baseline count) | 289.9% | no |
| price-weighted input (uncached + 0.1 × cache-read) ÷ question-weighted conversation tokens (baseline count) | 68.3% | no |

Dreaming, which the page describes as ON for LoCoMo, consumed 4,290,770 Haiku input tokens (20 deduction + 20 induction runs) — 23.7× the 181,292 tokens in all ten conversations, or 2,786 tokens per question asked. The deriver made 7,264 further calls whose tokens are not logged.

Illustration at list prices (my arithmetic, not a measurement): the baseline asks ~154 questions against one fixed transcript, so with the same prompt caching Honcho benefited from it would pay ≈ 1,656 full-price-token-equivalents per question (0.1 × 16,262 + the question), against Honcho's 11,099 (uncached 7,093 + 0.1 × 40,056). Without caching on either side: 47,149 for Honcho vs 16,262 for the baseline. The published baseline run sent no cache-control markers (`tests/bench/locomo_baseline.py:252-265`), so the page compares Honcho-with-caching to baseline-without.

## BEAM

| Size | Published efficiency | Dialectic calls / questions | Mean dialectic input tokens | ÷ nominal size | Mean actual conversation tokens (o200k) | ÷ actual size | Dream input tokens logged | Reproduces published? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 100K | 84.2% | 361 / 400 | 34,429 | 34.43% | 129,842 | 26.52% | 6,618,195 | **no** |
| 500K | 9% | 630 / 700 | 33,706 | 6.74% | 503,373 | 6.70% | 929,195 | **no** |
| 1M | 5.2% | 635 / 700 | 39,754 | 3.98% | 1,032,403 | 3.85% | 0 | **no** |
| 10M | 0.5% | 180 / 200 | 37,030 | 0.37% | 10,805,194 | 0.34% | 0 | **no** |

The dialectic call counts are lower than the question counts because instruction-following questions are answered outside the dialectic (see 02, C3); their tokens are in no stats file. Cache-read tokens are 0 in all four BEAM stats files.

## Blog cost example (Gemini 3 Pro on LongMem S)

- Blog: "about $115 for input tokens alone"; baseline file: 54,426,007 input tokens → $108.85 at the $2/M the calculator uses.
- Blog: "mean token efficiency of 16%" → $18.40; result file: mean ratio 15.96% over 495 questions (5 timed out and have no metric), mean tokens used 16,204.
- Blog: ingestion "brings total cost up to $47.15 — a 60% cost reduction". (115 − 47.15) / 115 = 59%. The ingestion token count behind the $28.75 difference is not in any published file (UNVERIFIED).
- The evals-page calculator multiplies context × efficiency × price (`function Ju`, bundle offset of `tokenEfficiency`), so its "with Honcho" figure contains no ingestion or dreaming cost at all.

## Speed (the page says "Pareto-dominant on accuracy, cost, speed and tokens")

| Benchmark | Honcho | Haiku alone | Source |
| --- | --- | --- | --- |
| LongMem S, mean seconds per question end-to-end (ingest + answer) | 116.8 | 7.4 | result files `timing` |
| LongMem S, answer step only (dialectic mean / median, s) | 6.2 / 3.4 | 7.4 / 6.7 | stats file; baseline timing |
| LongMem S, total wall-clock for 500 questions (s) | 7,482 | 690 | result files |
| BEAM 100K, mean seconds per conversation end-to-end (ingest, dream, 20 answers, judging) | 351 | 103 | result files `duration_seconds` |
| BEAM 100K, total wall-clock for the run (s) | 963 | 256 | result files `timing` |
| BEAM 100K, answer step only (dialectic mean / median, s) | 12.2 / 10.7 | not recorded per question | stats file |

BEAM 100K is the only BEAM size with a baseline, so the page's "Pareto-dominant on accuracy, cost, speed and tokens across BEAM from 100K to 10M" has comparison data at one size only. No latency or cost data for Mem0, Zep or any other system is published on any benchmark, so dominance over competitors is UNVERIFIED.
