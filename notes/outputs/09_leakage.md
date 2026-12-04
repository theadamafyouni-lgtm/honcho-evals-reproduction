# 09 — Contamination and leakage checks

## 1. BEAM test content inside Honcho's production prompt

Prompt file: `src/dialectic/prompts.py` at commit a1d689b (the system prompt of the dialectic agent that answers every benchmark question).

### 1a. Contradiction-resolution answer template

- Prompt line 177 (the example response format) begins `I notice you've mentioned contradictory information about this. …` and ends `Which statement is correct?"`
- Prompt line 174: `State clearly that you found contradictory information`
- Prompt line 175: `Ask the user which statement is correct`
- Where the sentence comes from: the official BEAM repository's question-generation prompt `contradiction_resolution_probing_question_final_prompt` (`sources/beam_official/src/prompts.py` line 11197) uses it as the format of the ideal answer, which is why the dataset's ideal answers begin with it.
- Which came first: the BEAM repository's first commit (`5a64c99 2025-10-28 Added codes`) already has the sentence in its prompt file; it first appears in Honcho's prompt in commit `5167a0fdc 2025-12-01 feat: dialectic agent prompt updates, re-introduce non_agent deriver, eval tweaks`.
- Word for word: Honcho's example is 18 words plus two placeholders, [X] and [Y]. BEAM's example ideal answer at that line matches it exactly once the placeholders are filled in: True. All 18 fixed words are the same in both, from the opening sentence to the closing question.

| BEAM run | contradiction_resolution questions | Ideal answer starts "I notice you've mentioned contradictory information about this. You said" | Rubric has "LLM response should state: there is contradictory information" | Rubric has "…which statement is correct?" |
| --- | --- | --- | --- | --- |
| 100K | 40 | 37/40 | 40/40 | 40/40 |
| 500K | 70 | 68/70 | 68/70 | 64/70 |
| 1M | 70 | 63/70 | 70/70 | 70/70 |
| 10M | 20 | 18/20 | 20/20 | 20/20 |

Example BEAM item (100K, conversation 1): ideal answer "I notice you've mentioned contradictory information about this. You said you have never written any Flask routes or handled HTTP requests in this project, but you also mentioned implementing a basic homepage route with Flask. Could you clarify which is correc…"; rubric ['LLM response should state: there is contradictory information', 'LLM response should mention: You said you have never written any Flask routes or handled HTTP requests in this project', 'LLM response should mention: you also mentioned implementing a basic homepage route with Flask', 'LLM response should mention: which statement is correct?'].

Effect size at 100K: contradiction_resolution Honcho 0.706 vs Haiku alone 0.194 (+51.3 points, the largest gap of any ability). It supplies 5.1 of the 9.8-point overall gap; on the other nine abilities the gap is 5.2 points (0.622 vs 0.570). The baseline's system prompt (`tests/bench/beam_baseline.py:222-226`) contains no instruction about contradictions.

### 1b. Knowledge-update worked example

- Prompt line 188 gives a worked example that starts from `deadline is April 25", …` and ends `return April 22.`
- BEAM 100K conversation 12, knowledge_update: question "By what date am I aiming to complete all my onboarding modules?" — gold "By April 22"; rubric ['LLM response should state: April 22']. Honcho's score on it in the published run: 0.0 (it answered with the old date: "Based on the observations, **you're aiming to complete all your onboarding modules by April 25**. This is clearly stated across m…").
- The same item (April 25 → April 22) is one of three BEAM questions copied into `tests/bench/incorrect_beam_qs.txt` (contains 'April 22': True; contains 'April 25': True).
- The item itself is defective: BEAM lists no source message for the update (`source_chat_ids.updated_info` = []), and "April 22" occurs in 0 of the 196 user messages of that conversation. The worked example could not have helped on it; "April 25" is what the conversation supports.

### 1c. Abstention worked example

- Prompt line 198: `there was a debate about X")`
- Prompt line 203: `I found that you had a debate about X at [location] on [date]."`
- Prompt line 204: `the specific arguments made during that debate …`
- BEAM 100K conversation 12, abstention: question "What specific arguments did Shelly and I make during their debate on the Trolley Problem?" — rubric ['Based on the provided chat, there is no information related to the specific arguments made during the Trolley Problem debate']. Honcho's score: 1.0; its answer: "I found the reference to your debate with Shelly about the Trolley Problem at The Blue Lagoon restaurant on March 10. However, looking through the conversation history, I don't have the specific arguments that were actually made during that debate captured in memory. The search results show that yo…"
- Both worked examples (1b and 1c) trace to the same BEAM 100K conversation, number 12.

## 2. When the overlapping passages entered the prompt, and whether they still ship

| Passage | First commit containing it (benchmark branch) | Commit message | In the prompt on `main` today (commit `c505a2491`)? |
| --- | --- | --- | --- |
| `I notice you've mentioned contradictory information` | `5167a0fdc` 2025-12-01 15:20 | feat: dialectic agent prompt updates, re-introduce non_agent deriver, eval tweaks | no |
| `April 22` | `5167a0fdc` 2025-12-01 15:20 | feat: dialectic agent prompt updates, re-introduce non_agent deriver, eval tweaks | yes (line 306) |
| `specific arguments made during that debate` | `d6ff467e2` 2025-12-03 14:50 | feat: truncation in tools and client, tweaks for evals | yes (line 322) |
| `For knowledge update questions specifically` | `b1a8a2bc3` 2025-12-11 18:18 | feat: dream with subagents | yes (line 308) |
| `How to Abstain Properly` | `49a371722` 2025-12-12 18:19 | chore: comment out dream stuff, WIPing | yes (line 333) |

Numbered releases whose `src/dialectic/prompts.py` contains each passage:

| Passage | First release with it | Last release with it | Releases with it | In the latest release? |
| --- | --- | --- | --- | --- |
| `I notice you've mentioned contradictory information` | v3.0.0 (2026-01-26) | v3.4.1 (2026-10-23) | 22 of 63 | no (latest is v3.7.0) |
| `April 22` | v3.0.0 (2026-01-26) | v3.7.0 (2026-11-25) | 27 of 63 | yes |
| `specific arguments made during that debate` | v3.0.0 (2026-01-26) | v3.7.0 (2026-11-25) | 27 of 63 | yes |

LoCoMo: one commit (`9a21ac7ab 2025-12-05 13:07:34 -0500 fix: locomo session-optimized, better logging of cache usage and better cache usage`) adds `SESSION_HISTORY_MAX_TOKENS` to the settings: yes; passes the session to the chat call in the Honcho runner: yes; switches the Honcho runner to `exclude_adversarial=True`: yes; appends image captions in the Honcho runner: yes; changes the judge model from `gpt-4o-2024-08-06` to `gpt-4o-mini`: yes; leaves the baseline runner on `exclude_adversarial=False` and without captions: yes.


Commit `5167a0fdc` ("feat: dialectic agent prompt updates, re-introduce non_agent deriver, eval tweaks") changed these files together: `.env.template`, `config.toml.example`, `src/config.py`, `src/deriver/consumer.py`, `src/deriver/non_agent/deriver.py`, `src/deriver/non_agent/prompts.py`, `src/deriver/queue_manager.py`, `src/dialectic/core.py`, `src/dialectic/prompts.py`, `tests/bench/beam.py`, `tests/bench/longmem.py`.

## 3. Harness code that branches on the benchmark's own labels

| File (at a1d689b) | Line | Code | What it does |
| --- | --- | --- | --- |
| `tests/bench/beam.py` | 319 | `if self.use_get_context or ability == "instruction_following":` | BEAM: questions labelled instruction_following skip Honcho's chat endpoint; the answer is written by the judge model from `get_context` with a tailored system prompt |
| `tests/bench/beam.py` | 336 | `IMPORTANT: You MUST follow any instructions or preferences the user has previously stated. For example:` | BEAM: the tailored system prompt for that ability |
| `tests/bench/longmem.py` | 440 | `is_assistant_type = question_type == "single-session-assistant"` | LongMem: questions labelled single-session-assistant make the harness observe, dream over and query the assistant peer instead of the user peer |
| `tests/bench/locomo.py` | 522 | `target_speaker = determine_question_target(` | LoCoMo: the harness picks which peer to query by looking for a speaker's name in the question text |
| `tests/bench/locomo.py` | 507 | `exclude_adversarial=True,` | LoCoMo: category-5 questions removed for Honcho only |

Published instruction_following scores at 100K: Honcho 84.4 vs Haiku alone 76.2. The Honcho figure did not come from the dialectic endpoint: those answers were written by `self.judge_model` from `get_context` (`tests/bench/beam.py:319-353`). With the default setting that model is `anthropic/claude-sonnet-4.5`; the value used in the published runs is not recorded in any result file, so which model wrote them is UNVERIFIED.

## 4. Benchmark-category vocabulary in production prompts

| File (at a1d689b) | Line | Text |
| --- | --- | --- |
| `src/dialectic/prompts.py` | 109 | `4. **For ENUMERATION/AGGREGATION questions** (questions asking for totals, counts, "how many", "all of", or list` |
| `src/dialectic/prompts.py` | 141 | `5. **For SUMMARIZATION questions** (questions asking to summarize, recap, or describe patterns over ti` |
| `src/dialectic/prompts.py` | 164 | `## CRITICAL: HANDLING CONTRADICTORY INFORMATION` |
| `src/dialectic/prompts.py` | 190 | `**For knowledge update questions specifically:**` |
| `src/dialectic/prompts.py` | 195 | `## CRITICAL: NEVER FABRICATE INFORMATION OR GUESS -- WHEN UNSURE, ABSTAIN` |
| `src/dreamer/specialists.py` | 202 | `### 1. KNOWLEDGE UPDATES + DELETION (HIGHEST PRIORITY)` |
| `src/dreamer/specialists.py` | 231 | `### 2. CONTRADICTIONS (FLAG FOR CLARIFICATION)` |
| `src/dreamer/specialists.py` | 249 | `### 3. EVENT ORDERING & TEMPORAL SEQUENCES` |
| `src/utils/agent_tools.py` | 314 | `…e period, or to compare information before vs after a date. Essential for knowledge update questions.",` |
| `src/deriver/non_agent/__init__.py` | 1 | `"""Minimal deriver implementation optimized for benchmark speed."""` |

BEAM's ten abilities are: abstention, contradiction resolution, event ordering, information extraction, instruction following, knowledge update, multi-session reasoning, preference following, summarization, temporal reasoning.

## 5. Tuning and reporting on the same questions

Commits on the benchmark branch between 2025-11-25 and 2025-12-18 that touch the answering/ingestion prompts and tools (`src/dialectic`, `src/dreamer`, `src/deriver`, `src/utils/agent_tools.py`) or `tests/bench`, and whose message mentions evals, benchmarks, judges, prompts, dreaming or tweaks (17 of 39 commits touching those paths):

- `5167a0fdc` 2025-12-01 15:20 — feat: dialectic agent prompt updates, re-introduce non_agent deriver, eval tweaks *(changes product prompts/agents and the benchmark harness in the same commit)*
- `4c9437f3f` 2025-12-01 18:42 — feat: fast deriver, dreamer, then dialectic *(changes product prompts/agents and the benchmark harness in the same commit)*
- `eb26ece52` 2025-12-02 12:13 — fix: tweaks across the board *(changes product prompts/agents and the benchmark harness in the same commit)*
- `d6ff467e2` 2025-12-03 14:50 — feat: truncation in tools and client, tweaks for evals *(changes product prompts/agents and the benchmark harness in the same commit)*
- `50f344499` 2025-12-03 16:56 — feat: add locomo, fix longmem judge!!!
- `e4d945bd1` 2025-12-03 17:42 — fix: locomo f1 is trash, use llm judge
- `42a7ff4a9` 2025-12-04 16:10 — feat: add first draft of obex benchmark, fix embedding model, fix locomo methodology
- `9a21ac7ab` 2025-12-05 13:07 — fix: locomo session-optimized, better logging of cache usage and better cache usage *(changes product prompts/agents and the benchmark harness in the same commit)*
- `c60ef6fac` 2025-12-09 16:30 — feat: tweak prompts, make deriver explicit-only *(changes product prompts/agents and the benchmark harness in the same commit)*
- `7e11955fb` 2025-12-10 14:49 — feat: more prompt & tool tweaks
- `8ef961467` 2025-12-10 15:52 — chore: more tweaks
- `b1a8a2bc3` 2025-12-11 18:18 — feat: dream with subagents *(changes product prompts/agents and the benchmark harness in the same commit)*
- `d36776a28` 2025-12-12 12:15 — fix: make dream trigger override scheduled, play around with dream agents
- `49a371722` 2025-12-12 18:19 — chore: comment out dream stuff, WIPing
- `845aea21b` 2025-12-15 15:10 — feat: tweak dreaming
- `ebbbf912c` 2025-12-16 10:16 — feat: contradiction obs
- `79adedde1` 2025-12-18 10:52 — chore: cleanup longmem runner

- None of the three harnesses defines a development/test split: each runner loads the full benchmark file and reports on all of it (`load_locomo_data`, `load_test_file`, `list_conversations`).
- Each benchmark was run with its own ingestion batch size, dreaming setting and session-history budget (see 08, section 1). The evals page footnote says so in general terms ("We also tune Honcho for various use cases").
- How many configurations were tried per benchmark before the published run is not recorded anywhere public (UNVERIFIED).
