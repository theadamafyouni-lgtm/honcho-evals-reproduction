# 02 — Like-for-like checks

## A. LoCoMo

### A1. Question sets

| Category id | Honcho run | Baseline run |
| --- | --- | --- |
| 1 | 282 | 282 |
| 2 | 321 | 321 |
| 3 | 96 | 96 |
| 4 | 841 | 841 |
| 5 | 0 | 446 |
| **total** | 1540 | 1986 |

After dropping category 5 from the baseline, all 1540 questions pair one-to-one (same conversation, same order, identical question text, category and gold answer — asserted).

### A2. Published comparison vs matched-question comparison

| Comparison | Honcho | Haiku alone | Gap (points) |
| --- | --- | --- | --- |
| As shown on the evals page | 89.9 | 75.6 | 14.3 |
| Raw files, runner's own statistic (per-conversation mean), baseline on all 1,986 | 89.91 | 75.43 | 14.49 |
| Same 1,540 questions, per-conversation mean | 89.91 | 83.61 | 6.30 |
| Same 1,540 questions, pooled | 89.48 (1378/1540) | 83.12 (1280/1540) | 6.36 |

Baseline on the 446 adversarial questions it alone was asked: 206/446 = 46.19%.
Paired outcome on the 1,540: both pass 1218, Honcho only 160, baseline only 62, neither 100; net +98 questions; exact McNemar p = 3.61e-11.
Honcho answers that are API errors counted as failures: 5 (all `ERROR: Error code: 500 - {'detail': 'An …`).

### A3. Image captions: given to Honcho, withheld from the baseline

| Conversation | Turns | Turns with a caption | Tokens incl. captions (mine) | Honcho file `total_tokens` | Tokens text only (mine) | Baseline file `total_tokens` |
| --- | --- | --- | --- | --- | --- | --- |
| conv-26 | 419 | 116 | 14617 | 14617 | 12554 | 12554 |
| conv-30 | 369 | 72 | 10968 | 10968 | 9688 | 9688 |
| conv-41 | 663 | 131 | 21534 | 21534 | 19241 | 19241 |
| conv-42 | 629 | 119 | 18006 | 18006 | 15932 | 15932 |
| conv-43 | 680 | 164 | 21574 | 21574 | 18653 | 18653 |
| conv-44 | 675 | 156 | 20796 | 20796 | 18033 | 18033 |
| conv-47 | 689 | 109 | 19690 | 19690 | 17788 | 17788 |
| conv-48 | 681 | 142 | 18534 | 18534 | 16023 | 16023 |
| conv-49 | 509 | 92 | 15578 | 15578 | 13957 | 13957 |
| conv-50 | 568 | 125 | 19995 | 19995 | 17789 | 17789 |

1226 of 5882 turns (20.8%) carry an image caption. My token counts equal the files' `total_tokens` for all 10 conversations in both columns: True.
Caption text is 11.9% of the tokens Honcho ingested (181,292 vs 159,658).

| Question group (1,540 matched) | n | Honcho | Haiku alone | Gap (points) |
| --- | --- | --- | --- | --- |
| gold evidence includes a captioned turn | 698 | 85.7% (598) | 77.5% (541) | +8.2 |
| no captioned turn in gold evidence | 842 | 92.6% (780) | 87.8% (739) | +4.9 |

### A4. The whole transcript was inside Honcho's prompt

- Run metadata: `DIALECTIC.SESSION_HISTORY_MAX_TOKENS = 32768`, `THINKING_BUDGET_TOKENS = 4096`, `MAX_TOOL_ITERATIONS = 20`.
- Largest conversation (Honcho's own count, o200k tokens): 21,574; smallest: 10,968. All 10/10 fit under the limit.
- The product default at the benchmark commit is 16,384 (`src/config.py:307-309`), which would hold 3/10 conversations in full. One Honcho session holds the whole LoCoMo conversation (`tests/bench/locomo.py:396-397, 414-452`).
- Honcho answers that explicitly cite "session history": 528/1540 (in 10/10 conversations).
- Stats file: mean dialectic input tokens per question = 47,149 (min 26,934); of which cache-read 40,056, uncached 7,093. Mean conversation size = 18,129 tokens.
- Code path: `tests/bench/locomo.py:555-557` passes `session=session_id`; `src/dialectic/core.py::_initialize_session_history` appends up to that many tokens of session messages to the system prompt.

### A5. Category labels: what each category id actually contains

Honcho's names come from `tests/bench/locomo_common.py:33-39`. The official meaning comes from the LoCoMo authors' code (`task_eval/evaluation.py:208-213`: ids 2, 3, 4 are "single-hop, temporal, open-domain", id 1 is "multi-hop"; `task_eval/gpt_utils.py:243-244`: id 2 gets the "Use DATE of CONVERSATION" instruction; `task_eval/hf_llm_utils.py:251-252`: a comment names id 2 temporal and id 5 adversarial; `task_eval/evaluation_stats.py:98` prints ids in the order 4, 1, 2, 3, 5). The code does not say which of ids 3 and 4 is single-hop and which is open-domain; the dataset columns and the paper's counts below settle that. The dataset columns are computed from `locomo10.json`.

| Category id | Questions | Honcho / page label | Official meaning | Start with "When" | Mean evidence turns | ≥2 evidence turns | Contain "would" or "likely" | Honcho | Haiku alone | Gap (points) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 282 | single_hop | multi-hop | 1% | 3.14 | 98% | 0% | 84.0% (237/282) | 77.3% (218/282) | +6.7 |
| 2 | 321 | multi_hop | temporal | 77% | 1.17 | 12% | 0% | 88.2% (283/321) | 74.8% (240/321) | +13.4 |
| 3 | 96 | temporal | open-domain | 0% | 2.08 | 49% | 26% | 77.1% (74/96) | 74.0% (71/96) | +3.1 |
| 4 | 841 | commonsense | single-hop | 1% | 1.07 | 5% | 0% | 93.2% (784/841) | 89.3% (751/841) | +3.9 |
| 5 | 446 | adversarial | adversarial | 1% | 1.03 | 3% | 0% | not run | 46.2% (206/446) | — |

**Cross-check against the LoCoMo paper** (`sources/web/arxiv_2402.17753v1.txt`). The paper counts 7,512 questions in its first, 50-conversation release (lines 527-535); the public file is a 10-conversation subset of it (`sources/locomo_dataset/README.MD` line 24), with 1,986 questions.

| Type (paper's name) | Paper: questions | Paper: share | Public file: id with that meaning in the authors' code | Public file: questions | Public file: share |
| --- | --- | --- | --- | --- | --- |
| single-hop | 2,705 | 36.0% | 4 | 841 | 42.3% |
| multi-hop | 1,104 | 14.7% | 1 | 282 | 14.2% |
| temporal | 1,547 | 20.6% | 2 | 321 | 16.2% |
| open-domain | 285 | 3.8% | 3 | 96 | 4.8% |
| adversarial | 1,871 | 24.9% | 5 | 446 | 22.5% |

Trying all 24 ways to give the four names to ids 1-4 (adversarial fixed on id 5), and adding up the differences in share:

| Assignment (ids for single-hop, multi-hop, temporal, open-domain) | Total difference in share (points) | Rank of 24 |
| --- | --- | --- |
| authors' code: (4, 1, 2, 3) | 14.8 | 1 |
| second-best fit: (4, 2, 1, 3) | 17.7 | 2 |
| Honcho harness names: (1, 2, 3, 4) | 80.0 | 21 |

- The best-fitting assignment is (4, 1, 2, 3); it is the one the authors' code implies. The second-best fit only swaps multi-hop and temporal (ids 1 and 2), and on those two the authors' code is explicit. Every assignment that puts single-hop on id 4 and open-domain on id 3 beats every assignment that does not: 17.7 points at worst against 33.5 at best.
- The paper's text lists the five types numbered (1) to (5) in the order single-hop, multi-hop, temporal, open-domain, adversarial (line 109), and its result tables use the same column order (line 141). The harness's docstring lists the categories 1 to 5 in that same order and gives the paper as its reference (`tests/bench/locomo_common.py:6-15`, with "Commonsense/World knowledge" for open-domain), and `CATEGORY_NAMES` follows it. The public data file is not numbered that way: the authors' own stats script prints ids in the order 4, 1, 2, 3, 5 (`task_eval/evaluation_stats.py:98`), which under the mapping above is the paper's column order. So the harness's names match the paper's prose and not the data file's `category` field.

## B. LongMemEval

| File | Questions | Same ID set as S-Honcho | Subset of S |
| --- | --- | --- | --- |
| longmem_s | 500 | True | True |
| longmem_s_base | 500 | True | True |
| longmem_oracle | 500 | True | True |
| longmem_oracle_base | 500 | True | True |
| longmem_m | 98 | False | True |
| longmem_s_gemini | 500 | True | True |
| longmem_s_gemini_base | 500 | True | True |

S, Honcho vs Haiku alone (same 500 questions): both pass 295, Honcho only 157, baseline only 18, neither 30; exact McNemar p = 7.1e-29.

### B1. LongMem M (the "<2% drop-off" claim)

- M file: 98 questions, types {'single-session-assistant': 40, 'single-session-user': 58}; 87 of 98 have an empty `actual_response`; metadata has no deriver/dialectic/dream settings (keys: ['base_api_port', 'execution_timestamp', 'pool_size', 'runner_version', 'test_file', 'timeout_seconds']).
- M score: 87/98 = 88.8%. S score on the *same 98 question IDs*: 92/98 = 93.9%. S score on all 500 (what the blog compares against): 90.4%.
- Paired on those 98: pass in both 83, S only 9, M only 4, neither 2; exact McNemar p = 0.27.

### B2. Per-question-type harness behaviour and config differences

- `tests/bench/longmem.py:439-440,546-581,661-662,717-723`: for `single-session-assistant` questions the harness observes, dreams over and queries the *assistant* peer instead of the user peer. Affects 56/500 S questions.
- longmem_s: dream ENABLED=False, batch tokens=16384, deriver=gemini-2.5-flash-lite-preview-09-2025, dialectic=anthropic/claude-haiku-4.5
- longmem_oracle: dream ENABLED=True, batch tokens=16384, deriver=gemini-2.5-flash-lite-preview-09-2025, dialectic=anthropic/claude-haiku-4.5
- longmem_s_gemini: dream ENABLED=False, batch tokens=8192, deriver=google/gemini-2.5-flash-lite, dialectic=google/gemini-3-pro-preview

## C. BEAM

### C1. 100K question sets

Honcho 400 questions, baseline 400; identical (conversation, ability, question) sets: True.

### C2. The 100K baseline did not always have the full conversation

| Conv | Messages | Transcript tokens (o200k) | Over 140,000? | Messages dropped from the start | Tokens dropped | Honcho | Baseline | Gap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 188 | 116,398 | no | 0 | 0 | 0.674 | 0.637 | +0.036 |
| 2 | 200 | 115,037 | no | 0 | 0 | 0.500 | 0.608 | -0.108 |
| 3 | 194 | 118,602 | no | 0 | 0 | 0.608 | 0.560 | +0.048 |
| 4 | 212 | 100,376 | no | 0 | 0 | 0.520 | 0.583 | -0.062 |
| 5 | 238 | 122,777 | no | 0 | 0 | 0.682 | 0.603 | +0.080 |
| 6 | 258 | 117,221 | no | 0 | 0 | 0.614 | 0.701 | -0.087 |
| 7 | 260 | 122,953 | no | 0 | 0 | 0.641 | 0.574 | +0.068 |
| 8 | 268 | 106,095 | no | 0 | 0 | 0.671 | 0.575 | +0.096 |
| 9 | 270 | 116,090 | no | 0 | 0 | 0.596 | 0.454 | +0.142 |
| 10 | 344 | 144,305 | **yes** | 14 | 4,363 | 0.640 | 0.525 | +0.116 |
| 11 | 388 | 182,551 | **yes** | 106 | 43,169 | 0.744 | 0.485 | +0.259 |
| 12 | 392 | 181,198 | **yes** | 114 | 41,813 | 0.565 | 0.383 | +0.183 |
| 13 | 310 | 113,102 | no | 0 | 0 | 0.580 | 0.384 | +0.196 |
| 14 | 268 | 106,432 | no | 0 | 0 | 0.588 | 0.562 | +0.025 |
| 15 | 272 | 93,896 | no | 0 | 0 | 0.641 | 0.485 | +0.156 |
| 16 | 322 | 134,266 | no | 0 | 0 | 0.586 | 0.629 | -0.043 |
| 17 | 286 | 122,868 | no | 0 | 0 | 0.725 | 0.611 | +0.114 |
| 18 | 362 | 166,850 | **yes** | 63 | 26,917 | 0.677 | 0.481 | +0.197 |
| 19 | 328 | 156,075 | **yes** | 32 | 16,867 | 0.646 | 0.470 | +0.176 |
| 20 | 372 | 173,183 | **yes** | 78 | 33,427 | 0.707 | 0.342 | +0.364 |

Message counts equal the baseline file's `total_messages` in every conversation: True. 6 of 20 conversations exceed the limit, so the baseline lost their earliest messages.

The baseline result file does not record the truncation (the runner only prints it and writes a one-line notice into the prompt, `beam_baseline.py:176-189`), so it is inferred from the committed code and the conversation sizes. Supporting check: in the LongMem S baseline file Claude's billed input tokens are 1.150× the harness's o200k count, so the truncated conversations would be about 166K, 210K, 208K, 192K, 180K, 199K Claude tokens if sent whole; 2 of them (conversations 11, 12) would exceed the 200,000-token window the blog gives for Haiku (`sources/web/Benchmarking-Honcho.llms.md` line 166), yet the baseline file contains 0 error answers. The limit of 140,000 o200k tokens is about 161K Claude tokens. The runner's own docstring gives the reason for the limit: it assumes Claude counts about 30% more tokens than o200k and leaves room for the prompt and question (`beam_baseline.py:146-148`); at 30% more, 5 of the 6 would exceed 200,000.

| Conversations | Questions | Honcho | Haiku alone | Gap (points) |
| --- | --- | --- | --- | --- |
| baseline truncated (6) | 120 | 0.6633 | 0.4476 | +21.6 |
| baseline saw everything (14) | 280 | 0.6161 | 0.5689 | +4.7 |
| all 20 (published) (20) | 400 | 0.6303 | 0.5326 | +9.8 |

Of the 9.8-point overall gap, 6.5 points (66%) are earned in the 6 truncated conversations, which hold 30% of the questions, and 3.3 points in the other 14.

Per ability, gap (Honcho − baseline, points) on the two groups, with the baseline's own score in each:

| Ability | Gap, truncated convs | Gap, untruncated convs | Baseline truncated | Baseline untruncated |
| --- | --- | --- | --- | --- |
| abstention | -16.7 | -26.8 | 66.7 | 57.1 |
| contradiction_resolution | +65.6 | +45.1 | 26.0 | 16.5 |
| event_ordering | +3.4 | +0.0 | 50.0 | 51.8 |
| information_extraction | +66.6 | +6.5 | 15.0 | 70.5 |
| instruction_following | +8.3 | +8.0 | 64.6 | 81.2 |
| knowledge_update | +4.2 | +7.1 | 25.0 | 46.4 |
| multi_session_reasoning | +20.9 | +8.4 | 53.9 | 49.6 |
| preference_following | +16.7 | +0.9 | 72.9 | 83.0 |
| summarization | -1.3 | +1.4 | 48.5 | 48.3 |
| temporal_reasoning | +47.9 | -3.6 | 25.0 | 64.3 |

Within the 6 truncated conversations (questions that list source message ids): baseline mean score 0.348 when at least one source message was dropped (n=57) vs 0.512 when all were kept (n=47).

The same questions, split by how many of their source messages fall in the dropped part (message ids in `chat.json` are 0-based positions, and `source_chat_ids` use the same numbering):

| Source messages dropped | Questions | Baseline | Baseline scores of exactly 0 | Honcho |
| --- | --- | --- | --- | --- |
| all of them | 28 | 0.210 | 18 | 0.766 |
| some of them | 29 | 0.481 | 5 | 0.588 |
| none of them | 47 | 0.512 | 14 | 0.712 |

Questions whose source messages were all dropped, by ability:

| Ability | Questions | Baseline | Honcho |
| --- | --- | --- | --- |
| contradiction_resolution | 3 | 0.167 | 0.750 |
| information_extraction | 11 | 0.080 | 0.837 |
| instruction_following | 2 | 1.000 | 1.000 |
| knowledge_update | 4 | 0.000 | 0.250 |
| preference_following | 4 | 0.625 | 0.875 |
| temporal_reasoning | 4 | 0.000 | 0.875 |

Baseline answers in the truncated conversations that mention the truncation notice ("truncat…"): 0 of 120. So no answer states the truncation outright; the evidence is the score pattern above.

**Length is confounded with truncation.** Every truncated conversation is longer than every untruncated one (144,305 tokens against 134,266 at most), so these files cannot show what a baseline with the full text would have scored on the six. Two checks on whether length alone explains their larger gap:

- Across the 14 untruncated conversations (93,896 to 134,266 tokens) the correlation between conversation length and the Honcho − baseline gap is r = -0.18: no sign that the gap grows with length inside that range.
- The 47 questions in truncated conversations whose source messages were all kept show a gap of +20.0 points. They are weighted toward contradiction_resolution (8) and instruction_following (10); the untruncated conversations' gap on the same mix of abilities is +11.0 points. The difference between those two figures is not explained by dropped source messages; with 47 questions it may be chance, length, or context that the kept messages depend on.

On the 14 untruncated conversations, excluding contradiction_resolution (answer format given in Honcho's prompt) and instruction_following (answered by a different pipeline, see C3): Honcho 0.5816 vs baseline 0.5890 (gap -0.7 points, n=224).

### C3. Instruction-following questions bypass the dialectic

| Run | Questions | instruction_following questions | Expected dialectic calls if bypassed | `dialectic_chat` calls in stats file |
| --- | --- | --- | --- | --- |
| BEAM 100K | 400 | 40 | 360 | 361 |
| BEAM 500K | 700 | 70 | 630 | 630 |
| BEAM 1M | 700 | 70 | 630 | 635 |
| BEAM 10M | 200 | 20 | 180 | 180 |

Code: `tests/bench/beam.py:316-358` — for `ability == "instruction_following"` the answer is generated by `self.judge_model` (default `anthropic/claude-sonnet-4.5`, line 171-173) from `get_context`, with an extra system prompt; `beam_baseline.py:222-243` gives the baseline no such prompt and uses Haiku 4.5.

### C4. Baselines at 500K / 1M / 10M

BEAM baseline files in the repo: ['beam_baseline_100K_20251215_103440.json']. No baseline exists for 500K, 1M or 10M, and none can be derived from the published files.

