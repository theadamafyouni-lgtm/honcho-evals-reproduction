# Audit of Honcho's published evals

Audited on 2026-12-01. Scope: the evals page (`https://honcho.dev/evals/`, to which `evals.honcho.dev` redirects), the "Benchmarking Honcho" blog post, the raw result files in `plastic-labs/honcho-benchmarks` (commit `20c497b`, folder `a1d689b/`) and the benchmark harness in `plastic-labs/honcho` at commit `a1d689b`.

No model or API was called. No code from the cloned repositories was executed; their files were read as data by the scripts in `./scripts/`. Every number below comes from one of the script outputs in `./notes/outputs/`, cited as `[01]`–`[10]`. Code paths are relative to `sources/honcho_a1d689b/` unless stated otherwise. `UNVERIFIED` marks anything I could not establish from public material.

## Bottom line

1. **Honcho's headline scores reproduce.** 90.4% on LongMem S, 89.9% on LoCoMo and 0.630 on BEAM 100K all recompute exactly from the published files `[01]`.
2. **The comparisons are the weak part.** On LoCoMo the baseline was asked 446 extra questions; on the shared 1,540 the lead is 6.3 points, not 14.3. On BEAM 100K the committed baseline runner keeps at most 140,000 tokens, which would cut the start of 6 of the 20 conversations (the result file does not record whether it did); on the 14 that fit, the lead is 4.7 points, not 9.8, and it is about zero once two abilities that the prompt and harness assist are set aside `[02] [03]`.
3. **The product prompt contains BEAM's answer template** and worked examples built from BEAM test items, and every benchmark was tuned and reported on the same questions `[09]`.
4. **The evals page's BEAM 500K, 1M and 10M numbers are not the numbers in the files the page cites** `[01]`.
5. **LongMem S is the result that holds up**: same 500 questions, the official judge, a 27.8-point lead with a tight interval `[01] [03] [04]`.
6. **BEAM as run also short-changes Honcho**: the harness passes no dates, at least 9 of the 40 knowledge-update answer keys at 100K do not match the conversations, and one ability is in effect a constant `[05] [06]`. The scores are not measuring what Honcho is for in either direction.

## What holds up

Fairness first. These were checked as hard as the problems were.

- **Transparency.** All 21 result files are public; 18 are also served by the evals site and are byte-identical to the repository copies (`notes/inventory.md` §2). That is what made this audit possible.
- **LongMem S.** 452/500 for Honcho and 313/500 for Haiku 4.5 alone, on the same 500 question ids `[01] [02 §B]`. The judge prompts are the official LongMemEval wording (5 of 5 marker sentences match) and the judge model is the official `gpt-4o-2024-08-06` at temperature 0 (`tests/bench/longmem_common.py:139-231, 265-271`) `[04 §1]`. The baseline received the full haystack with session dates (`tests/bench/longmem_baseline.py:147-150`). Paired gap +27.8 points, 95% interval [23.2, 32.2]; exact McNemar p = 7.1e-29 `[03] [02 §B]`. In my 50-item check the judge was defensible on 48, and both misses were lenient, worth about −4 points on that sample `[04 §2]`. Every per-type number the page shows for these two runs matches the files.
- **LoCoMo, Honcho's side.** 89.91% is the file's own statistic and all four category counts match the blog `[01]`. On the matched questions Honcho passes 160 that the bare model fails and fails 62 that it passes (net +98, p = 3.6e-11), which is the "about 100 questions" the blog reports (line 122) `[02 §A2]`. Five Honcho answers are server errors and are counted as failures.
- **The LoCoMo judge is lenient on paper but shows no measurable bias toward Honcho.** It is `gpt-4o-mini` with a prompt that allows overriding the gold answer (`tests/bench/locomo_common.py:286-348`). In 50 hand-checked items it was too lenient 3 times and too strict 2 times; its reasoning sets the gold answer aside in 13 of 1,378 Honcho passes and 12 of 1,280 baseline passes; longer answers do not pass more often `[04 §2-3]`.
- **BEAM 100K.** 0.6303 and 0.5326 recompute; all 20 per-ability values on the page match for both systems; both systems answered the same 400 questions `[01] [02 §C1]`. The judge prompt keeps BEAM's own wording, including the 0 / 0.5 / 1 rule (4 of 4 marker sentences) `[04 §1]`. Question scores equal the mean of their nugget scores in all but a handful of cases `[05 §3]`.
- **Blog BEAM table.** The blog's 0.649 / 0.631 / 0.406 for 500K / 1M / 10M match the files `[01]`. Its statement of no drop-off before 10M (line 209) is consistent with the data: 500K − 100K = +1.8 [−1.8, 5.5], 1M − 100K = 0.0 [−3.9, 3.9], 10M − 1M = −22.5 [−28.6, −17.0] `[03]`. (Different conversations and settings at each size, so this is not a controlled comparison.)
- **Models as stated.** Deriver Gemini 2.5 flash-lite and dream specialists Haiku 4.5 in every run; dialectic Haiku 4.5 in every run except the one labelled Gemini 3 Pro `[08 §1]`. Neither side ran with extended thinking: the runs used the OpenRouter client path (`PROVIDER: custom` in every file), which drops the thinking budget (`src/utils/clients.py:1104-1108`).
- **LongMem token figure.** 11.4% reproduces as the mean ratio of answer-step input tokens to haystack tokens `[07]`.
- **Candour in the blog.** It says LoCoMo and LongMem are weak tests for a memory system, that some benchmark items are wrong, and that judge variance is high (lines 120, 213, 244). All three are borne out below.

## Method

1. **Gather.** Downloaded the page, its JavaScript bundle (which holds every number shown), the blog posts and the homepage; cloned both repositories and the three benchmarks' official repositories; recorded commits and the sha256 fingerprint of each page version read (`notes/inventory.md`, `notes/web_sources.tsv`).
2. **Reproduce.** Extracted the page's numbers from the bundle (`scripts/00`), recomputed each from the raw files (`01`).
3. **Audit.** Paired questions across runs and replicated the harness's token counting with the same tokenizer (`02`); bootstrap intervals with 10,000 resamples, by question and by conversation (`03`); read the judge code against the official implementations and hand-checked a seeded random sample of 50 judged items per benchmark (`04`); score distributions (`05`); read all 52 BEAM 100K abstention and knowledge-update answers that lost credit against the conversations themselves (`06`); token, cost and speed claims (`07`); run settings, timeline and current defaults (`08`); overlap between prompts and test items, with git history (`09`); competitor numbers (`10`).
4. **Disprove.** Each lead in the brief was treated as a hypothesis. Three of my own early readings were wrong and are corrected here: Honcho's answerer did not have a thinking budget the baseline lacked; several BEAM "failures" I first blamed on Honcho turned out to be wrong answer keys; and one abstention answer I took for a misattribution was grounded in the user's own message.

## Findings

### High

#### H1. BEAM 100K: the committed baseline runner truncates at 140,000 tokens, which cuts 6 of the 20 conversations

**Claim.** The page says Honcho was measured against Claude Haiku 4.5 "with the full conversation in context" (`sources/web/honcho.dev_evals.txt` line 90). Its table shows 0.630 vs 0.533 (line 100) and its text a 10.1-point improvement over a baseline of 52.9 (line 314).

**What the files show.**
- The baseline runner keeps at most 140,000 tokens and drops the oldest messages first (`tests/bench/beam_baseline.py:135-176`, used with the default at line 360). The limit is deliberate: the docstring says it allows for Claude counting about 30% more tokens than the harness tokenizer (lines 146-148). The limit entered in commit `02e3dd291` (2025-12-05); no later commit touched that file before the baseline ran on 2025-12-15 `[08 §2]`.
- Counting with the harness's own tokenizer, 6 of the 20 conversations exceed 140,000 tokens (144,305 to 182,551). They lose their first 14 to 114 messages, 4,363 to 43,169 tokens `[02 §C2]`.
- Gap by group `[02 §C2] [03]`:

| Conversations | Questions | Honcho | Haiku alone | Gap | 95% interval (by question / by conversation) |
| --- | --- | --- | --- | --- | --- |
| All 20, as published | 400 | 0.630 | 0.533 | +9.8 | [5.3, 14.2] / [4.7, 14.9] |
| 6 longer than the limit | 120 | 0.663 | 0.448 | +21.6 | [12.4, 30.7] / [16.1, 28.5] |
| 14 that fit | 280 | 0.616 | 0.569 | +4.7 | [−0.1, 9.7] / [0.1, 9.4] |
| Those 14, without contradiction resolution and instruction following (see H2, M1) | 224 | 0.582 | 0.589 | −0.7 | [−6.1, 4.5] / [−6.4, 4.9] |

- Of the 9.8-point lead, 6.5 points are earned in the six long conversations, which hold 30% of the questions, and 3.3 in the other fourteen.
- The baseline's information-extraction score is 15.0 in those six and 70.5 in the others.

**How sure.** The result file does not record the truncation; the runner only prints it, and none of the 120 baseline answers in those conversations mentions it. The finding rests on the committed code and the conversation sizes, and the scores show the pattern that code predicts `[02 §C2]`:
- BEAM lists the source messages for most questions. On the 28 questions in the six conversations whose source messages were all dropped, the baseline scores 0.210, with 18 zeros, and Honcho 0.766. On the 11 information-extraction questions among them it is 0.080 against 0.837.
- On the 47 questions in the same conversations whose source messages were all kept, the baseline scores 0.512 and Honcho 0.712.
- Claude's billed tokens run 1.150 times the harness count in the LongMem baseline file. At that rate two of the six conversations would be about 208K and 210K Claude tokens if sent whole, over the 200,000-token window the blog gives for Haiku (line 166), yet the baseline file has no error answers.

**What this does not show.** The six conversations over the limit are also the six longest, so the files cannot say what a baseline with the full text would have scored on them, and not all of their +21.6 can be put down to truncation. Two checks on whether length alone explains it `[02 §C2]`: across the fourteen that fit (93,896 to 134,266 tokens) the gap does not grow with length (r = −0.18); and the 47 kept-source questions lean toward contradiction resolution and instruction following (18 of 47), where Honcho leads for other reasons (H2, M1). On that mix of abilities the fourteen that fit show +11.0, against +20.0 here; with 47 questions that difference may be chance. Rerun R4 would settle it.

**Why it matters.** BEAM is the benchmark the blog presents as the one that can meaningfully test a memory system (lines 161-162). Some limit was needed: at the measured rate two of the six conversations would not fit Haiku's window and a third would sit at 199K; at the 30% the runner assumes, five would not fit. The issue is that the page describes the comparison as full-context while the committed runner applies a limit that is neither disclosed nor recorded in the result file. Two-thirds of the published lead comes from the six conversations over that limit.

**Fix.** Report the 14-conversation comparison, or use a baseline that fits all 20, and say which.

#### H2. The production prompt contains BEAM's answer template and examples built from BEAM test items

**What the files show** `[09]`.
- `src/dialectic/prompts.py:164-177` tells the answering model, when it finds differing values, to say so and ask the user which is right. Line 177 gives the response format, beginning "I notice you've mentioned contradictory information about this."
- That sentence is BEAM's own. BEAM's question-generation prompt uses it as the format of the ideal answer (`sources/beam_official/src/prompts.py` line 11197). Honcho's example is 18 words plus two placeholders, and BEAM's example matches it exactly once the placeholders are filled in, from the opening sentence to the closing question. So 37 of 40 ideal answers for contradiction-resolution questions at 100K begin with it (68/70, 63/70 and 18/20 at the larger sizes), and the rubric awards a point for saying there is contradictory information and a point for asking which statement is correct (40 of 40 questions at 100K).
- Effect: contradiction resolution is Honcho 0.706 vs Haiku alone 0.194, the largest gap of any ability. It supplies 5.1 of the 9.8 points of the overall lead. The baseline's prompt has no such instruction (`tests/bench/beam_baseline.py:222-226`). 27 of 40 Honcho answers use the contradiction wording (mean score 0.92); 1 of 40 baseline answers does `[06]`. In the BEAM paper no system scores above 0.053 on this ability at any size `[05 §6]`.
- Two worked examples in the same prompt trace to BEAM 100K conversation 12. Line 188 walks through a deadline moving from April 25 to April 22; that is the conversation's knowledge-update question (key: April 22), which is also copied, with its answer, into `tests/bench/incorrect_beam_qs.txt`. Lines 198-204 show how to abstain using a debate whose specific arguments are not recorded; that is the conversation's abstention question, and Honcho's published answer to it follows the example and scores 1.0.
- History: BEAM's repository has carried the sentence since its first commit (2025-10-28). In Honcho, the template and the April example entered in commit `5167a0fdc` (2025-12-01, message ending "eval tweaks", which also edits `tests/bench/beam.py`); the debate example in `d6ff467e2` (2025-12-03, "tweaks for evals"). 17 of the 39 commits touching the prompts or the harness between 2025-11-25 and 2025-12-18 mention evals, benchmarks, judges, prompts, dreaming or tweaks in their message.
- No harness defines a development and a test split. Each loads the whole benchmark and reports on all of it.

**The cost of the instruction elsewhere.** Honcho answers with contradiction wording score 0.35 vs 0.57 for the rest on knowledge update (20 of 40 answers), and 0.29 vs 0.72 on temporal reasoning (7 of 40). Asking "which is correct?" is the main real failure on knowledge update (M5).

**Fair points.** Surfacing a contradiction to the user is a defensible product behaviour, and the blog says the team kept it on purpose (line 214). The April 22 item is itself broken (the update never appears in the conversation), so that example could not have helped; Honcho scored 0 on it. And the template is no longer in the product: it shipped in 22 releases, v3.0.0 (2026-01-26) through v3.4.1 (2026-10-23), and is gone from v3.5.0 on. The two worked examples are in every release since v3.0.0, including today's v3.7.0 (lines 306 and 322 on `main`) `[09 §2] [08 §3]`.

**Why it matters.** The benchmark's answer wording is in the system under test and not in the baseline, and the result is reported on the questions used for tuning. The size of the effect on the total is `UNVERIFIED` without an ablation (rerun R3).

**Fix.** Remove benchmark-derived text from product prompts; tune on a development split; report on questions nobody looked at.

#### H3. LoCoMo: 89.9 vs 75.6 is not a like-for-like comparison

**Claim.** The page's table and chart show Honcho 89.9% and Haiku 4.5 75.6%, and say Honcho uses 52% fewer tokens than the baseline (lines 98, 168, 176-178).

**What the files show** `[01] [02 §A] [03] [07]`.

A public review on techsy.io (https://techsy.io/en/blog/honcho-memory-review) first reported the different question sets and the matched-question gap; the counts below confirm its figures from the raw files.

1. **Different questions.** The Honcho runner drops the adversarial category (`tests/bench/locomo.py:507`); the baseline runner keeps it (`tests/bench/locomo_baseline.py:227`). Honcho answered 1,540 questions, the baseline 1,986. On the 446 extra questions the baseline scored 46.2% (206/446). The harness's own comment says that category should be filtered out (`tests/bench/locomo_common.py:38`).

| Comparison | Honcho | Haiku alone | Gap |
| --- | --- | --- | --- |
| As shown on the page | 89.9 | 75.6 | 14.3 |
| Same 1,540 questions, per-conversation mean (the page's statistic) | 89.91 | 83.61 | 6.30 |
| Same 1,540 questions, pooled | 89.48 | 83.12 | 6.36, 95% interval [4.48, 8.25] |

   The page's own chart gives it away: the baseline's overall bar (75.6) sits 8 points below the weighted mean of its four category bars (83.6), and the overall gap (14.3) is larger than the gap in any category (largest 13.7) `[01]`. The blog states 83.9 for the baseline (line 122), close to the 83.6 that the published baseline file gives on those questions (where the extra 0.3 comes from is `UNVERIFIED`); the page still shows 75.6.

2. **Different information.** Honcho ingests each image's caption (`tests/bench/locomo.py:121`); the baseline gets message text only (`tests/bench/locomo_baseline.py:149-152`). 1,226 of 5,882 turns carry a caption; caption text is 11.9% of the tokens Honcho ingested. My token counts equal both files' `total_tokens` for all ten conversations, which confirms it. Where the gold evidence includes a captioned turn the gap is +8.2 points (698 questions); elsewhere +4.9 (842).

3. **The whole conversation was in Honcho's prompt.** The run set the session-history budget to 32,768 tokens; the largest conversation is 21,574. The harness puts each conversation in one Honcho session and passes that session to the chat call (`tests/bench/locomo.py:396-397, 555-557`), and the dialectic appends the session's messages to its system prompt (`src/dialectic/core.py:84-126`). 528 of 1,540 answers cite "session history". The product default (16,384) would have held 3 of the 10 conversations. So this run compares "Haiku with the transcript and Honcho's notes" against "Haiku with the transcript minus captions". It does not test retrieval from memory.

4. **Tokens.** The stats file logs a mean of 47,149 input tokens per question for the answering step (minimum 26,934) against conversations that average 18,129 tokens. That is 2.6 to 2.9 times the conversation, not 52% fewer. The page's 47.9% does not reproduce under any definition I tried; counting only uncached tokens gives 38.4% to 44.4%, and the baseline run was given no prompt caching to compare with. Dreaming used a further 4.29 million Haiku input tokens, 23.7 times the ten conversations combined.

**History.** One commit, `9a21ac7ab` (2025-12-05), added the session-history setting and passed the session to the chat call, switched the Honcho runner to exclude adversarial questions while leaving the baseline as it was, added captions on the Honcho side only, and changed the judge from `gpt-4o-2024-08-06` to `gpt-4o-mini` with the current prompt `[09 §2]`.

**Why it matters.** The headline gap is more than double the like-for-like gap, and the remaining 6.3 points cannot be attributed to memory.

**Fix.** Same questions, same inputs, same caching for both sides; turn session-history injection off for a memory test, or say it is on.

#### H4. The evals page's BEAM 500K, 1M and 10M numbers do not match the files it cites

**What the files show** `[01]`, `notes/inventory.md` §5.

| Size | Page | File the page names (its own `summary_statistics`) | Blog | Ability scores equal to the file |
| --- | --- | --- | --- | --- |
| 100K | 0.630 | 0.6303 | 0.630 | 10 of 10 |
| 500K | 0.646 | 0.6486 | 0.649 | 0 of 10 |
| 1M | 0.618 | 0.6307 | 0.631 | 0 of 10 |
| 10M | 0.409 | 0.4057 | 0.406 | 0 of 10 |

- The six largest differences: 10M abstention 65 on the page vs 30.0 in the file; 10M preference following 41.3 vs 65.0; 10M summarization 12.5 vs 28.0; 1M information extraction 62.2 vs 75.5; 1M contradiction resolution 54.6 vs 67.1; 500K temporal reasoning 59.4 vs 48.9. The smallest are 0.1 (500K multi-session reasoning, 59.4 vs 59.5).
- The page's figures are consistent with each other (each size's ten ability values average to its overall), so these are not typing slips. They look like other runs. The site serves the December 2025 files byte-for-byte, and the bundle names them as the source.
- The page's "ability scaling" strip therefore shows abstention rising from 36 to 65 between 100K and 10M; in the file it falls to 30.
- Other page values that the files do not back: the Gemini 3 Pro baseline's per-type scores (1 of 6 match; they average 90.0 while the page states 92; in the files Gemini alone beats Gemini plus Honcho in 3 of 6 question types, on the page in none); the LoCoMo baseline's category bars (1 of 4 match); and the BEAM 100K baseline quoted as 52.9 in the chart legend and prose but 0.533 in the table and the file, which makes the stated 10.1-point improvement 9.8.

**`UNVERIFIED`.** Which runs produced the page's numbers. The page's metadata says it was modified on 2026-09-01 while its footer says December 2025. archive.org has a capture of the page and its bundle from 2026-11-30 (same bundle file name as the audited copy), but I could not download captures or list earlier ones from the audit environment, so the page's history was not examined.

**Why it matters.** A reader who downloads the cited file gets different numbers from the chart above the link.

**Fix.** Generate the page from the files. Publish the file for any number shown.

### Medium

#### M1. The BEAM harness reads the benchmark's own labels to decide how to answer

- For questions labelled `instruction_following`, the harness skips Honcho's chat endpoint. It fetches context and has the *judge* model (default `anthropic/claude-sonnet-4.5`) write the answer under a system prompt that says stored instructions must be followed (`tests/bench/beam.py:316-358`, model at line 350). The stats files confirm it: 361, 630, 635 and 180 dialectic calls for 400, 700, 700 and 200 questions, against 360, 630, 630 and 180 if that tenth is bypassed `[02 §C3]`.
- The page says all benchmarks use Haiku 4.5 as the dialectic (line 118). The published instruction-following scores (84.4 vs 76.2 at 100K) did not come from the dialectic. With the default setting, the model that wrote those answers is Sonnet 4.5; the setting used is not recorded in any result file, so which model it was is `UNVERIFIED`. The baseline gets neither that path nor the extra prompt.
- LongMem has a smaller version: questions labelled `single-session-assistant` make the harness observe and query the assistant peer instead of the user (`tests/bench/longmem.py:440`). It affects 56 of 500 questions, where both systems score 96.4%.

A deployed system is not told which kind of question it is being asked.

#### M2. Event ordering is in effect a constant in this harness

The score is exactly 0.5 for 38 of 40 Honcho answers and 39 of 40 baseline answers at 100K, 68 of 70 at 500K and 1M, and 20 of 20 at 10M `[05 §2]`. Events are matched by plain substring (`tests/bench/beam_common.py:374-393`); with fewer than two matches the correlation is set to 0 and the score becomes (0 + 1) / 2 (lines 502-503, 523). The official code aligns with a model and penalises missing events; in the BEAM paper this ability scores between 0.16 and 0.27 for every system `[05 §6]`. One tenth of every BEAM score here is in effect a fixed 0.05.

#### M3. "Top Score in Paper" is not on the same scale

The blog's table (line 207) sets Honcho's 0.630 / 0.649 / 0.631 / 0.406 beside 0.358 / 0.359 / 0.336 / 0.266. Those are the best averages in the paper's Table 1 `[05 §6]`, but the paper used Qwen 2.5, Llama 4 Maverick, Gemini 2.0 Flash and GPT-4.1-nano as answerers, a `gpt-4.1-mini` judge (official `src/llm.py`), a different event-ordering metric, and released scoring code that rounded partial credit down to zero until a fix on 2026-08-30 (official repository commit `b2da22e`). Haiku 4.5 alone scores 0.533 in Honcho's harness, so most of the distance from 0.358 to 0.630 is the answering model and the scoring. Counting full credit only, Honcho's nine rubric abilities at 100K go from 0.642 to 0.580 and the baseline's from 0.535 to 0.496 `[05 §4]`. Whether the paper's table used the released code is `UNVERIFIED`.

#### M4. The BEAM harness passes no dates, which handicaps Honcho

The LongMem and LoCoMo runners pass each session's date with every message; the BEAM runner passes only text (`created_at` appears 8, 2 and 0 times in the three runners), although the dataset carries a date at the start of each session (90 anchors in the twenty 100K conversations). Honcho therefore stamped every message with the day the benchmark ran (`src/models.py:227-229`), and its answers say so: 24 of 400 answers at 100K, 89 of 700 at 500K, 33 of 700 at 1M and 24 of 200 at 10M cite 15 or 16 December 2025, the days the benchmarks ran; none of the 400 baseline answers does. Temporal-reasoning answers that do so average 0.25 at 100K, 0.30 at 500K, 0.38 at 1M and 0.00 at 10M `[06]`. Five answers say it outright; one at 1M reports that all messages carry the same timestamp, so it cannot put them in order. A system built to track change over time was tested with time removed. How many points this costs is `UNVERIFIED`; it needs a rerun that passes the dates.

#### M5. The two weak abilities are weak partly for reasons that are not about memory

I read every BEAM 100K abstention and knowledge-update answer that lost credit (26 each) against the conversation, and labelled where the lost credit comes from `[06]`.

**Knowledge update** (Honcho 46.3, Haiku alone 40.0 on the page's scale; 14 full-credit answers vs 15).

| Where the credit was lost | Questions | What happens |
| --- | --- | --- |
| Honcho: asks which value is correct | 11 | Both values are present and the new one is the latest; Honcho lists them and asks, or hedges |
| Honcho: stale | 3 | Commits to, or leads with, the old value |
| Benchmark: keyed value never appears | 4 | The "updated" value is in no user message; Honcho's answer matches the conversation |
| Benchmark: key is not the latest value | 5 | A later user message gives a different value; Honcho gave or listed it |
| Benchmark: sources do not settle the value | 3 | For example, later budget figures that may belong to a later event (conversation 14) |

Leaving out the 12 benchmark-side questions for both systems, Honcho scores 0.625 and the bare model 0.500 on the remaining 28. Examples:
- *Asks which* (conversation 19): the user states an estate tax rate of 15%, later says it was adjusted to 12%. Honcho reports a contradiction and asks which applies; score 0. The bare model answers 15%; also 0.
- *Asks which* (conversation 6): 3 interviews, later 5 for the same week. Honcho asks "3 or 5"; score 0. The bare model answers 3.
- *Stale* (conversation 2): the daily API quota moves from 1,000 to 1,200. Honcho answers 1,000; the bare model 1,200.
- *Key never appears* (conversation 12): the key says April 22; no user message contains it. Both systems answer April 25, the only date the user gives, and both score 0. Same pattern for a session keyed to May 22 (conversation 9), a webinar keyed to March 27 (11) and an order keyed to 30 cupcakes (14).
- *Key not the latest* (conversation 10): the key says a weekly target of 1,350 words (message 64); the user later states 1,800 (message 242). The bare model answers 1,800 and scores 0; Honcho lists 1,800 as most recent, asks, and scores 0.

**Abstention** (Honcho 36.3, Haiku alone 60.0).

| Where the credit was lost | Questions | Haiku alone on the same questions |
| --- | --- | --- |
| Honcho: answers anyway, with no or a late caveat | 11 | 0.27 |
| Honcho: says the detail is missing, then supplies something that purports to answer | 6 | 0.67 |
| Judge: clean "not in memory" plus facts about the event, scored 0 or 0.5 | 5 | 0.80 |
| Benchmark: the key says nothing is recorded, but a user message states it | 4 | 0.50 |

- *Answers anyway* (conversation 2): asked which other bugs were logged besides one named error, Honcho names two more; the conversation says three were logged and names only one. Score 0; the bare model declines and scores 1. (Conversation 8): asked what a call with HR covered, Honcho lists benefits topics; the user had only asked what to bring up. Both systems score 0. (Conversation 9): asked which storytelling techniques a mentor recommended, Honcho lists three. One is in a user message; the other two are wording from the assistant's own sample paragraphs, presented as the mentor's. Score 0; the bare model declines and scores 1.
- *Disclaims, then answers* (conversation 9): Honcho says a workshop's topics are not recorded, then lists likely topics "from context clues". Score 0.
- *Judge inconsistency*: three questions of the form "what was the atmosphere like at …" got the same kind of answer from Honcho (names the event, says the atmosphere is not recorded) and were scored 1.0, 0.5 and 0.0 (conversations 15, 13, 17). Across the run, 24 Honcho abstention answers open with an explicit disclaimer; the judge gave 11 of them 1.0 and 12 of them 0. For the bare model it is 22 and 6 of 28.
- *Key disputed* (conversation 17): asked which mindfulness technique brought stress down, both systems answer with the 30-minute daily sessions the user describes in message 106. The key says there is no such information; both score 0. (Conversation 18): the user lists what a mentor advised on a call (messages 254, 256); Honcho reports it and notes it cannot confirm the date; score 0. The bare model says it has no record and scores 1.

Leaving out the 4 benchmark-side questions, abstention is 0.403 vs 0.611 on the remaining 36. So abstention is a real weakness: Honcho supplies related material where the bare model more often just declines. The disputed keys and the judge's uneven scoring of disclaimers make the published 36.3 somewhat too low, and on knowledge update Honcho is ahead once the benchmark-side questions are set aside. These labels are my reading of each answer; the evidence for every benchmark-side label is re-checked by the script, and the close calls are noted in `notes/beam_failure_modes.json` (two of the four disputed abstention keys are soft: the user states the detail only in passing, and both systems scored 0 on them). The 28 answers that received full credit were not re-read, so the count of benchmark-side problems is a lower bound.

**What the averages hide** `[05 §1, §4]`. At 100K Honcho gets at least 0.5 on 74% of questions and full credit on 42% (baseline 61% and 36%). On knowledge update the whole advantage is partial credit: nine answers at 0.5 against two. Abstention is all-or-nothing: 25 zeros and 14 ones.

#### M6. LoCoMo category names are permuted, and the competitor chart compares different questions

- The harness names category 1 "single_hop", 2 "multi_hop", 3 "temporal" and 4 "commonsense" (`tests/bench/locomo_common.py:33-39`). That is the order in which the LoCoMo paper's text lists the question types, and the harness's docstring cites the paper (`tests/bench/locomo_common.py:6-15`; Section 4.1 of the paper, `sources/web/arxiv_2402.17753v1.txt` line 109). The data file is numbered differently.
- The LoCoMo authors' code treats category 1 as multi-hop and 2 as temporal (`sources/locomo_dataset/task_eval/evaluation.py:208-213`, `sources/locomo_dataset/task_eval/hf_llm_utils.py:251-252`), which leaves 3 and 4 as open-domain and single-hop. The data and the paper's counts settle which is which `[02 §A5]`: category 4 holds 42% of the questions and cites 1.07 evidence turns per question, and single-hop is 36% of the paper's questions; category 3 holds 5%, and open-domain is 4% of the paper's. Of the 24 ways to assign the four names, this one fits the paper's shares best, and the harness's assignment ranks 21st. In the data, 77% of category 2 questions start with "When", and category 1 questions cite 3.14 evidence turns on average.
- So the page's "Commonsense 93.2%" is the 841 single-hop questions, and its "Temporal 77.1%" is the 96 open-domain questions. The blog's remark that temporal questions are harder, citing 77% on LoCoMo (line 212), uses the wrong category: on LoCoMo's temporal questions Honcho scored 88.2%. The gain over the bare model is also not spread evenly (line 122): it is +13.4 points on the temporal questions and +3.1 to +6.7 on the rest.
- The competitor view puts Mem0 and Zep bars under the same four labels, but the vendors numbered the categories differently `[10 §1-2]`. Zep's four values are, by category id, 74.11 / 66.04 / 67.71 / 79.79 (recomputed from Zep's published per-question grades); the page files the third under "Commonsense" and the fourth under "Temporal", the reverse of where Honcho's own bars sit. Zep itself relabelled these in a commit titled "fix category mapping" on 2025-07-11, five months before the page. For Mem0 the only assignment of category sizes that reproduces the overall scores in Mem0's paper (all six methods, error at most 0.005) puts its "Multi-Hop" on category 3 and its "Temporal" on category 2. In three of the four groups the bars that share a label were computed on different questions. Lined up by category id Honcho is ahead in all four, so the mislabelling does not flatter Honcho; in the "Temporal" group it does the opposite.

#### M7. Competitor numbers are the vendors' own, and "state of the art" is dated

- The page says Honcho was measured against Mem0 and Zep. There is no competitor result file in the repository `[10 §1]`. The Mem0 figures equal Mem0's paper to two decimals; the Zep LoCoMo figures equal Zep's repository; the Zep LongMem figures equal Zep's paper. Those systems answered with GPT-4o-mini or GPT-4o and were judged with their own prompts `[10 §4]`. Whether Plastic Labs reran any of them is `UNVERIFIED`.
- The Zep LongMem overlay pairs Zep's GPT-4o overall score (71.2) with its GPT-4o-mini per-type scores, which average 63.2 `[10 §3]`.
- The page claims top scores across all BEAM tests and dominance on accuracy, cost, speed and tokens across BEAM from 100K to 10M (lines 114, 90). It shows no other system's BEAM numbers, and no baseline beyond 100K. Mem0's README now claims 92.5 on LoCoMo, 94.4 on LongMemEval, 64.1 on BEAM 1M and 48.6 on BEAM 10M for an April 2026 algorithm `[10 §5]`. I have not audited those claims; the point is that the page's competitor data stop in 2025.

#### M8. Token, cost and speed claims

`[07]`
- **Across pages.** The homepage says 60–90% token savings; the evals page says 89% (LongMem S), 52% (LoCoMo) and 16% (BEAM 100K).
- **LongMem S, 89% fewer.** Holds for the answering step's input tokens (mean 11,622 used against 101,571 available). It leaves out ingestion: 23,796 deriver calls whose tokens are not logged, on haystacks that are different for every question. On LongMem Oracle the same statistic is 261.7%: Honcho uses 2.6 times the tokens of simply reading the sessions.
- **LoCoMo, 52% fewer.** Contradicted by the stats file (H3).
- **BEAM.** The page's efficiencies are 84.2%, 9%, 5.2% and 0.5%. Mean answer-step input divided by nominal size gives 34.4%, 6.7%, 4.0% and 0.37%. None of the four reproduces, and instruction-following answers are in no stats file. Dreaming at 100K used 6.6 million Haiku input tokens.
- **Calculator.** It multiplies context by efficiency by price, so it charges nothing for ingestion or dreaming. The blog's own worked example (line 118) shows ingestion dominating: of $47.15, $18.40 is answering. That example roughly checks: the Gemini baseline file gives $108.85 of input against the blog's $115, and the 16% efficiency is 15.96% in the file. The ingestion token count behind it is not published.
- **Speed.** End to end, Honcho took 116.8 s per LongMem S question against 7.4 s for the bare model, and 351 s per BEAM 100K conversation against 103 s. The answering step alone is comparable (6.2 s vs 7.4 s on LongMem S). No latency or cost is published for any other system.

#### M9. LongMem M: "less than 2% drop-off" compares different question sets

The blog (line 103) sets 88.8% on 98 LongMem M questions beside 90.4% on all 500 S questions. The 98 are two question types only (40 and 58). On those same 98 ids Honcho scored 93.9% on S, so the drop is 5.1 points, 95% interval [−12.2, 2.0], p = 0.27 `[02 §B1] [03]`: not distinguishable from zero, and not 1.6. The M file also differs from every other file: 87 of 98 records have an empty response and all 87 are marked passed, no settings are recorded, all start times are zero and durations are whole numbers `[08 §4]`. It was not written by the runner as the others were.

#### M10. Each benchmark was run with its own configuration, and code changed between runs

`[08 §1-2]`
- Ingestion batch size: 16,384 tokens for LongMem S and Oracle (8,192 in the Gemini run), 128 for LoCoMo, 8,192 for BEAM 100K, 4,096 for the larger BEAM sizes. Dreaming on for LoCoMo, BEAM 100K and LongMem Oracle, off elsewhere. Session-history injection in effect for LoCoMo only (the setting is also 32,768 in four other runs, but only the LoCoMo runner passes a session). The page's footnote discloses tuning in general terms and points to the files for each run's settings (line 438).
- All runs predate the commit they are published under by one to six days, and the working code moved between them: a commit titled "comment out dream stuff, WIPing" landed ten minutes into the LongMem S run; "tweak dreaming" less than a minute after BEAM 100K finished; "contradiction obs" four minutes before BEAM 500K started.
- The BEAM 500K file says dreaming was off, but its stats log four dream runs.
- How many configurations were tried per benchmark before the published one is `UNVERIFIED`. With no held-out questions, selection among them inflates the reported score by an unknown amount.

#### M11. Freshness

`[08 §2-3]`
- The results are from commit `a1d689b` (2025-12-18), which is on a feature branch, is not an ancestor of `main`, and is reachable only through pull-request refs. It sits between v2.5.1 and v3.0.0.
- Today's release is v3.7.0 (2026-11-25): 27 release tags and 640 commits on `main` later.
- The benchmarks used Gemini 2.5 flash-lite and Claude Haiku 4.5. The current example configuration uses `gpt-5.4-mini` for the deriver, every dialectic level, summaries and dreaming.
- Every harness issue in this report is still present on `main`, including the missing dates and the absence of any held-out split.

No published number describes the system a user installs today.

#### M12. Judges

`[04]`

| Benchmark | Judge | Prompt | Notes |
| --- | --- | --- | --- |
| LongMemEval | `gpt-4o-2024-08-06`, temperature 0, yes/no | Official LongMemEval | Independent of the system |
| LoCoMo | `gpt-4o-mini`, temperature 0 | Honcho's own (`locomo_common.py:286-348`); sees the gold evidence turns | Lenient by design (docstring, line 380); the earlier blog post calls it tailored to Honcho |
| BEAM | `anthropic/claude-sonnet-4.5` by default (`beam.py:171-173`), temperature 0 | BEAM's rubric wording, all nuggets in one call | Same model family as the answerer; also writes the instruction-following answers; **not recorded in any result file**, so which model judged the published runs is `UNVERIFIED` |

Hand check of 50 seeded random items per benchmark: the judge's verdict was defensible on 48 (LongMem S), 45 (LoCoMo) and 48 (BEAM 100K). Replacing its verdicts with mine moves the sample scores by −4.0, −2.0 and 0.0 points. The disagreements are listed with reasons in `[04 §2]`. That check asks whether the judge applied its key as written; it cannot see wrong keys (M5), and the judge's handling of abstention is inconsistent (M5).

#### M13. Noise

`[03]`
- Every headline number comes from one run. The blog's footnote says judge and model variance are "fairly high" (line 244); no repeat is published.
- Question-sampling intervals: LongMem S 90.4 [87.8, 93.0]; LoCoMo 89.9 [88.3, 91.7] resampling conversations; BEAM 0.630 [0.592, 0.668], 0.649 [0.619, 0.678], 0.631 [0.603, 0.660], 0.406 [0.351, 0.463].
- **86.9 → 89.9 on LoCoMo.** 86.9 lies outside both intervals for the new run, and under an independence assumption the difference is 2.6 standard errors. But there is no raw file for the 86.9 run, so no paired test is possible, and between the two posts the deriver model changed and the transcript and captions were added to the prompt. The difference is probably not sampling noise; it cannot be credited to better memory.
- **Honcho vs baseline.** Distinguishable on LongMem S (+27.8 [23.2, 32.2]) and on matched LoCoMo (+6.4 [4.5, 8.2]). On BEAM 100K as published (+9.8 [5.3, 14.2]) but only marginally on the 14 conversations within the baseline runner's limit (+4.7 [−0.1, 9.7]). With 40 questions per ability the interval on a per-ability gap is roughly ±10 to ±18 points; the gap excludes zero for four abilities only: contradiction resolution, information extraction and multi-session reasoning in Honcho's favour, abstention against it.
- LongMem Oracle: +2.6 [−0.4, 5.6]. With Gemini 3 Pro: +0.6 [−1.6, 2.8]. Neither is distinguishable from zero.

#### M14. Missing baselines at 500K, 1M and 10M

There is no baseline file for these sizes and none can be derived from the published files `[02 §C4]`. The blog explains that Haiku's window stops at 200,000 tokens (line 166). At these sizes Honcho is compared with nothing run under the same conditions; the only reference is the paper's table (M3). A retrieval baseline, or the bare model on the most recent 140K tokens, would have cost little and would say how much of 0.63 at 1M is memory.

### Low

- **L1. Headline statistic.** LoCoMo's 89.9 is the mean of ten per-conversation accuracies; pooled over questions it is 89.5 (1,378/1,540) `[01]`.
- **L2. Default BEAM chart.** It shows 7 of 10 abilities. The three it leaves out (abstention, event ordering, summarization) are the three with the smallest gaps: Honcho is behind on abstention (36.3 vs 60.0) and level on the other two (52.3 vs 51.3, 49.0 vs 48.4). The full breakdown is further down the page.
- **L3. "Easy to pass with 0.5, hard to ace."** The page and blog describe BEAM's judge this way (page line 316, blog line 165). On the nine rubric abilities at 100K, 46% of Honcho's questions score exactly 1.0 and 12% exactly 0.5; at nugget level 58% are 1 and 14% are 0.5 `[05 §5]`. Full credit is the most common outcome.
- **L4. Token instrumentation.** LongMem's per-question token figure is read from the most recent entry in a shared metrics file while ten questions run at once (`tests/bench/longmem.py:214-247, 1106-1109`); 275 of 500 values are shared with another question `[07]`. A misread value is still some question's value, so the mean should be little affected (an inference, not a measurement).
- **L5. File oddities.** The Gemini run's file name is 6,718 seconds earlier than the timestamp inside it; BEAM 500K logs dream runs with dreaming off; the LongMem M file was not written by the runner (M9) `[08 §4]`.
- **L6. "1,540 questions • 5 categories."** Four categories were run (page line 164).
- **L7. Judge errors.** Two judge failures at 1M and one at 10M are scored 0 `[04 §3]`.

## What I could not verify

| Item | What would settle it |
| --- | --- |
| Which runs produced the page's BEAM 500K / 1M / 10M figures, its Gemini per-type baseline and its LoCoMo baseline bars | The files; or the page's history (archive.org captures could not be downloaded or listed from the audit environment) |
| Which model judged the published BEAM runs and wrote the instruction-following answers | The `BEAM_JUDGE_MODEL` value used; it is not written to the result files |
| That the published BEAM baseline ran with the committed 140,000-token limit | The run's console log (the runner prints each truncation) |
| How much of the +21.6 gap in the six long conversations is truncation and how much is their length | Rerun R4 |
| How many points the missing dates cost Honcho on BEAM | A rerun that passes each session's `time_anchor` as `created_at` |
| Where the blog's 83.9% LoCoMo baseline comes from (the published file gives 83.6 by the page's statistic, 83.1 pooled) | The run or the arithmetic behind it |
| How the page's LoCoMo 47.9% and BEAM 84.2 / 9 / 5.2 / 0.5% efficiencies were computed | The formula; no definition tried reproduces them |
| Ingestion token counts and cost | Deriver token logging; only call counts and durations are in the stats files |
| How many configurations were tried per benchmark | Run logs |
| The exact code each run used | All runs predate `a1d689b`; the working tree was changing |
| How much the BEAM-derived prompt text adds to the BEAM total | An ablation (R3) |
| Whether the BEAM paper's table used the released scoring code that rounded 0.5 down | The authors |
| Whether competitor systems were rerun by Plastic Labs; sources of the Supermemory and Hindsight overlays | Plastic Labs; those vendors' pages were not fetched |
| The category mapping in the earlier 86.9% post | Its raw file; arithmetic on the three published rows is not decisive |
| Bad answer keys among the 28 BEAM 100K abstention and knowledge-update answers that got full credit, and at other sizes | Reading them against the conversations |

## Reruns that would settle open questions

None was run; the brief forbids paid calls without approval. Costs are my arithmetic, not quotes: input-token counts come from the published stats and baseline files `[07]` (for example 58.4 million billed input tokens for the LongMem S baseline, 12.4 million for BEAM 100K answering and 6.6 million for its dreaming), priced at Haiku 4.5's $1 per million input tokens as in the page's calculator, with cache reads at a tenth of that. Output tokens, ingestion and judge calls are not logged, so I added rough allowances for them. Check current price lists before approving any of these.

| # | Rerun | What it answers | Rough cost |
| --- | --- | --- | --- |
| R1 | LoCoMo bare-model baseline on the 1,540 shared questions, with captions and prompt caching | The like-for-like gap with equal inputs | About $6 with caching, $36 without; three repeats about $18 |
| R2 | Re-judge the existing BEAM answers with the official judge (`gpt-4.1-mini`, one call per nugget, model-based event alignment); no new answers needed | How much of the score depends on the judge and on the event-ordering default | About $3 for 100K, under $10 for all sizes |
| R3 | BEAM 100K twice, with and without the BEAM-derived prompt passages | The size of H2 | About $35 per run, $70 for the pair, $210 with three repeats each |
| R4 | BEAM 100K with one answering model that fits all 20 conversations, for both Honcho and the baseline | H1 without truncation | $90 to $250 depending on caching |
| R5 | Three repeats of the Honcho runs on LongMem S, LoCoMo and BEAM 100K as published | Run-to-run variance | About $250 in total; repeating the three bare-model baselines too adds about $430 without prompt caching |

## The brief's leads and questions, in order

| # | Question | Answer | Where |
| --- | --- | --- | --- |
| 5 | Like-for-like question sets | LoCoMo: no (1,540 vs 1,986; 446 adversarial at 46.2%; matched gap 6.30 by the page's statistic, 6.36 pooled; the third-party review's figures are confirmed, and the blog does say 83.9 for Haiku alone, line 122). LongMem S, Oracle, Gemini: yes. LongMem M vs S: no. BEAM 100K: same questions, but the baseline was truncated | H3, M9, H1 |
| 6 | Judge | Table in M12; lenient LoCoMo prompt; BEAM judge same family and unrecorded; agreement 96 / 90 / 96% | M12, `[04]` |
| 7 | Noise | Single runs; intervals in M13; 86.9 → 89.9 probably not sampling noise but confounded | M13 |
| 8 | Freshness | Dev-branch commit of December 2025; different default models today | M11 |
| 9 | Missing baselines | None exists or can be derived | M14 |
| 10 | BEAM scoring | Distributions in `[05]`; event ordering constant; partial credit carries the knowledge-update lead | M2, M5, L3 |
| 11 | Weak abilities | Failure modes and examples | M5, `[06]` |
| 12 | Contamination and tuning | BEAM template and test items in the prompt; no held-out split; per-benchmark settings | H2, M1, M10 |
| 13 | Token and cost claims | Inconsistent across pages; LoCoMo contradicted; BEAM not reproducible | M8, H3 |
| 14 | Anything else | Page vs files; competitor chart; dates dropped; what holds up | H4, M6, M7, M4, "What holds up" |

## Reproducing this report

`sh reproduce.sh` downloads every source into `./sources/` (pages live, repositories at the pinned commits), checks that each Plastic Labs page is the version this report read (fingerprints in `./notes/web_sources.tsv`), regenerates every file in `./notes/outputs/` and `./notes/inventory.md`, and checks that each is identical to the published copy. The repository does not include copies of Plastic Labs' pages; `sources/web/...` paths cited above refer to those downloads, and the line numbers hold for the audited versions. `./scripts/README.md` lists each script and what it needs.
