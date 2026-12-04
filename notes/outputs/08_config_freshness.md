# 08 — Configuration and freshness

## 1. Settings recorded in each Honcho result file

| Setting | Default at a1d689b | LongMem S | LongMem Oracle | LongMem S (Gemini) | LoCoMo | BEAM 100K | BEAM 500K | BEAM 1M | BEAM 10M |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| deriver.MODEL | gemini-2.5-flash-lite | gemini-2.5-flash-lite-preview-09-2025 | gemini-2.5-flash-lite-preview-09-2025 | google/gemini-2.5-flash-lite | gemini-2.5-flash-lite-preview-09-2025 | gemini-2.5-flash-lite-preview-09-2025 | gemini-2.5-flash-lite-preview-09-2025 | google/gemini-2.5-flash-lite | google/gemini-2.5-flash-lite |
| deriver.REPRESENTATION_BATCH_MAX_TOKENS | 4096 | 16384 | 16384 | 8192 | 128 | 8192 | 4096 | 4096 | 4096 |
| deriver.TEMPERATURE | None | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| deriver.WORKERS | 1 | 30 | 30 | 30 | 30 | 30 | 30 | 30 | 30 |
| dialectic.MODEL | claude-haiku-4-5 | anthropic/claude-haiku-4.5 | anthropic/claude-haiku-4.5 | google/gemini-3-pro-preview | anthropic/claude-haiku-4.5 | anthropic/claude-haiku-4.5 | anthropic/claude-haiku-4.5 | anthropic/claude-haiku-4.5 | anthropic/claude-haiku-4.5 |
| dialectic.THINKING_BUDGET_TOKENS | 4096 | 4096 | 4096 | 4096 | 4096 | 4096 | 4096 | 4096 | 4096 |
| dialectic.MAX_TOOL_ITERATIONS | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 |
| dialectic.SESSION_HISTORY_MAX_TOKENS | 16384 | 0 | 0 | 32768 | 32768 | 0 | 32768 | 32768 | 32768 |
| dream.ENABLED | True | False | True | False | True | True | False | False | False |
| dream.MODEL | claude-sonnet-4-20250514 | anthropic/claude-sonnet-4.5 | anthropic/claude-sonnet-4.5 | anthropic/claude-sonnet-4.5 | anthropic/claude-sonnet-4.5 | anthropic/claude-sonnet-4.5 | anthropic/claude-sonnet-4.5 | anthropic/claude-sonnet-4.5 | anthropic/claude-sonnet-4.5 |
| dream.DEDUCTION_MODEL | anthropic/claude-haiku-4.5 | anthropic/claude-haiku-4.5 | anthropic/claude-haiku-4.5 | anthropic/claude-haiku-4.5 | anthropic/claude-haiku-4.5 | anthropic/claude-haiku-4.5 | anthropic/claude-haiku-4.5 | anthropic/claude-haiku-4.5 | anthropic/claude-haiku-4.5 |
| dream.INDUCTION_MODEL | anthropic/claude-haiku-4.5 | anthropic/claude-haiku-4.5 | anthropic/claude-haiku-4.5 | anthropic/claude-haiku-4.5 | anthropic/claude-haiku-4.5 | anthropic/claude-haiku-4.5 | anthropic/claude-haiku-4.5 | anthropic/claude-haiku-4.5 | anthropic/claude-haiku-4.5 |
| dream.THINKING_BUDGET_TOKENS | 8192 | 16384 | 16384 | 16384 | 16384 | 16384 | 16384 | 16384 | 16384 |
| dream.MAX_OUTPUT_TOKENS | 16384 | 64000 | 64000 | 64000 | 64000 | 64000 | 64000 | 64000 | 64000 |
| dream.HISTORY_TOKEN_LIMIT | 16384 | 32768 | 32768 | 32768 | 32768 | 32768 | 32768 | 32768 | 32768 |
| summary.ENABLED | True | False | False | False | False | (absent) | (absent) | (absent) | (absent) |
| runner timeout_seconds | 600 (LoCoMo/BEAM), 10000 (LongMem) | 10000 | 10000 | 10000 | 600000 | 600 | 6000000000 | 6000000000 | 6000000000 |

LongMem M (`longmemeval_m_results_20251217_153101.json`) records none of these settings: its metadata keys are ['base_api_port', 'execution_timestamp', 'pool_size', 'runner_version', 'test_file', 'timeout_seconds'].

The BEAM judge model is not recorded in any result file. The harness default is `anthropic/claude-sonnet-4.5` (`tests/bench/beam.py:171-173`, overridable with `BEAM_JUDGE_MODEL`), so which model judged the published BEAM runs is UNVERIFIED.

## 2. Timeline: runs vs code

| Local time (UTC−5) | Kind | Event |
| --- | --- | --- |
| 2025-12-11 18:18:11 | COMMIT | `b1a8a2bc3` feat: dream with subagents |
| 2025-12-12 10:12:37 | COMMIT | `adee668f3` docs: fix blog link in Dialectic endpoint documentation (#297) |
| 2025-12-12 12:15:46 | COMMIT | `d36776a28` fix: make dream trigger override scheduled, play around with dream agents |
| 2025-12-12 14:47:07 | COMMIT | `6c7e3edce` chore: cleanup deriver |
| 2025-12-12 15:20:56 | COMMIT | `756e8e1af` chore: cleanup dialectic |
| 2025-12-12 16:19:14 | COMMIT | `9c9c37f19` dashboard overview docs updates (#298) |
| 2025-12-12 17:03:52 | COMMIT | `aa5e24061` chore: cleanup orchestrator |
| 2025-12-12 17:58:27 | RUN | `longmemeval_oracle_baseline_results_20251212_175827.json` written |
| 2025-12-12 18:01:08 | RUN | `longmemeval_oracle_results_20251212_180108.json` written |
| 2025-12-12 18:08:43 | RUN | longmem_s run **started** (stats `start_time`) |
| 2025-12-12 18:15:46 | RUN | `longmemeval_s_baseline_results_20251212_181546.json` written |
| 2025-12-12 18:19:23 | COMMIT | `49a371722` chore: comment out dream stuff, WIPing |
| 2025-12-12 20:13:28 | RUN | `longmemeval_s_results_20251212_201328.json` written |
| 2025-12-15 10:34:40 | RUN | `beam_baseline_100K_20251215_103440.json` written |
| 2025-12-15 11:00:37 | COMMIT | `697a0c12a` fix: inc temp on retry, typechecking |
| 2025-12-15 14:53:59 | RUN | beam_100K run **started** (stats `start_time`) |
| 2025-12-15 15:10:01 | RUN | `beam_100K_20251215_151001.json` written |
| 2025-12-15 15:10:50 | COMMIT | `845aea21b` feat: tweak dreaming |
| 2025-12-15 17:15:04 | RUN | locomo run **started** (stats `start_time`) |
| 2025-12-15 17:57:28 | RUN | `locomo_results_20251215_175728.json` written |
| 2025-12-15 18:48:37 | RUN | `locomo_baseline_results_20251215_184837.json` written |
| 2025-12-16 10:16:39 | COMMIT | `ebbbf912c` feat: contradiction obs |
| 2025-12-16 10:20:12 | RUN | beam_500K run **started** (stats `start_time`) |
| 2025-12-16 11:13:01 | COMMIT | `a42252867` fix message id range validation error (#300) |
| 2025-12-16 14:30:54 | RUN | `beam_500K_20251216_143054.json` written |
| 2025-12-16 14:33:45 | RUN | beam_1M run **started** (stats `start_time`) |
| 2025-12-16 15:27:17 | RUN | `beam_1M_20251216_152717.json` written |
| 2025-12-16 15:34:00 | RUN | beam_10M run **started** (stats `start_time`) |
| 2025-12-16 18:45:46 | RUN | `beam_10M_20251216_184546.json` written |
| 2025-12-17 10:55:08 | COMMIT | `13a39b916` chore: preserve reasoning_details from openrouter in client |
| 2025-12-17 12:28:33 | RUN | `gemini-3-pro/longmemeval_oracle_baseline_results_20251217_122833.json` written |
| 2025-12-17 13:30:03 | COMMIT | `3e23b089d` fix: get_observation_context correct params |
| 2025-12-17 15:03:09 | RUN | `gemini-3-pro/longmemeval_results_20251217_131112.json` written |
| 2025-12-17 15:20:33 | COMMIT | `03993bab2` fix: use correct message id in tool |
| 2025-12-17 15:31:01 | RUN | `longmemeval_m_results_20251217_153101.json` written |
| 2025-12-17 15:32:31 | RUN | `gemini-3-pro/longmemeval_s_baseline_results_20251217_153231.json` written |
| 2025-12-18 10:52:56 | COMMIT | `79adedde1` chore: cleanup longmem runner |
| 2025-12-18 11:03:32 | COMMIT | `0111ff417` chore: clean up tests, remove dream tests for now as rearchitecting around trees |
| 2025-12-18 11:05:19 | COMMIT | `0cf16fef3` Merge pull request #293 from plastic-labs/ben/deriver-explicit-only |
| 2025-12-18 11:08:41 | COMMIT | `c05cef0c5` chore: update stainless deps |
| 2025-12-18 11:11:27 | COMMIT | `faa3a8ac9` Merge branch 'main' into ben/configuration-advanced |
| 2025-12-18 12:24:56 | COMMIT | `a1d689bdb` chore: pre-commit hooks whitespace |

The results are published under commit `a1d689b` (last row above), which post-dates every run. `a1d689b` is **not** an ancestor of `main`; it is reachable only through pull-request refs.

History of the BEAM baseline runner (`git log --all -- tests/bench/beam_baseline.py`) and the truncation limit in each version:

| Commit | Commit time | Message | `max_tokens` default in that version | Ancestor of a1d689b? |
| --- | --- | --- | --- | --- |
| `4fe93e83a` | 2025-12-02 17:12:00 | feat: add baseline tests | no limit in the file | yes |
| `d6ff467e2` | 2025-12-03 14:50:55 | feat: truncation in tools and client, tweaks for evals | no limit in the file | yes |
| `02e3dd291` | 2025-12-05 16:12:53 | chore: use openrouter for baselines | 140,000 | yes |
| `578ef2c66` | 2026-01-12 15:12:17 | feat: agentic dreamer and agentic dialectic (#309) | 140,000 | no |
| `e370d8f18` | 2026-04-05 17:26:30 | commit michael's chatbot | 140,000 | no |

The published BEAM baseline file is stamped 2025-12-15 10:34:40. The last commit to the runner before that is `02e3dd291` (2025-12-05 16:12:53), where the limit is 140,000 tokens. (Commit times are in the author's time zone; uncommitted local changes at run time cannot be ruled out from the repository.)

## 3. What ships today

- `main` when the audit ran ("HEAD" below; the scripts pin this commit): c505a2491 2026-11-30T17:57:53-05:00 feat(dreamer): edit peer cards entry by entry; rebuild cards from session summaries (#1618)
- Release tags after the benchmark commit: 27 (first v3.0.0 2026-01-26, latest v3.7.0 2026-11-25). Last tag before it: v2.5.1 2025-12-16.
- Commits on `main` since 2025-12-19: 640.
- Default models in `config.toml.example` at HEAD: `embedding.model_config` → openai/text-embedding-3-small; `deriver.model_config` → openai/gpt-5.4-mini; `dialectic.levels.minimal.model_config` → openai/gpt-5.4-mini; `dialectic.levels.low.model_config` → openai/gpt-5.4-mini; `dialectic.levels.medium.model_config` → openai/gpt-5.4-mini; `dialectic.levels.high.model_config` → openai/gpt-5.4-mini; `dialectic.levels.max.model_config` → openai/gpt-5.4-mini; `summary.model_config` → openai/gpt-5.4-mini; `dream.deduction_model_config` → openai/gpt-5.4-mini; `dream.induction_model_config` → openai/gpt-5.4-mini.
- `honcho-benchmarks` last commit: 20c497b 2025-12-19T11:12:41-05:00 Merge pull request #1 from plastic-labs/ben/add-readme (3 commits in total, all on 2025-12-19).
- Evals page: JSON-LD `datePublished` 2025-12-19, `dateModified` 2026-09-01; footer text: "Last updated: December 2025".

Harness problems from this audit that are still present at HEAD (`git grep` on that commit):

| Issue | Pattern | File | Present at HEAD? | Lines |
| --- | --- | --- | --- | --- |
| LoCoMo: Honcho runner drops adversarial questions | `exclude_adversarial=True` | `tests/bench/locomo.py` | yes | 358 |
| LoCoMo: baseline keeps them | `exclude_adversarial=False` | `tests/bench/locomo_baseline.py` | yes | 227 |
| LoCoMo: captions appended only in the Honcho runner | `Image shared:` | `tests/bench/locomo.py` | yes | 120 |
| LoCoMo: permuted category names | `1: "single_hop"` | `tests/bench/locomo_common.py` | yes | 34 |
| BEAM: instruction_following answered outside the dialectic | `ability == "instruction_following"` | `tests/bench/beam.py` | yes | 282, 293 |
| BEAM: event ordering 0.5 default | `len(alignment) < 2` | `tests/bench/beam_common.py` | yes | 502 |
| BEAM: baseline truncation at 140,000 tokens | `140000` | `tests/bench/beam_baseline.py` | yes | 138, 146 |
| LongMem: peer chosen from the question's type label | `question_type"] == "single-session-assistant"` | `tests/bench/longmem.py` | yes | 203, 245, 386 |
| Product prompt: BEAM-derived worked example (April 25 → April 22) | `April 22` | `src/dialectic/prompts.py` | yes | 306 |
| Product prompt: BEAM-derived abstention example | `specific arguments made during that debate` | `src/dialectic/prompts.py` | yes | 322 |

`blip_caption` occurrences in `tests/bench/locomo_baseline.py` at HEAD: 0 (the baseline still never sees captions).
`created_at` or `time_anchor` occurrences in `tests/bench/beam.py` at HEAD: 0 (the BEAM runner still passes no dates).
Lines mentioning a held-out, dev, test, validation or train split in the six runners at the benchmark commit a1d689b: 0.
Lines mentioning a held-out, dev, test, validation or train split in the six runners at HEAD: 0.

## 4. Result-file anomalies

| File | Timestamp in file name | `execution_timestamp` inside | Difference (s) |
| --- | --- | --- | --- |
| `longmemeval_m_results_20251217_153101.json` | 2025-12-17 15:31:01 | 2025-12-17T15:31:01 | 0 (no sub-second part: not written by the runner's `datetime.now().isoformat()`) |
| `gemini-3-pro/longmemeval_results_20251217_131112.json` | 2025-12-17 13:11:12 | 2025-12-17T15:03:09.984948 | 6,718 |

All other files agree to within one second. LongMem M additionally has `start_time == 0` in 98/98 records, integer `duration_seconds` in 98/98, and an empty `actual_response` in 87/98 (all 87 of them marked passed).
BEAM 500K is published as "dreaming OFF" and its metadata says `dream ENABLED = False`, but its stats file logs 4 dream runs (929,195 input tokens).
