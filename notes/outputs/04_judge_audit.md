# 04 — Judge audit

## 1. Who judges what

| Benchmark | Judge model | Settings | Prompt | Same family as a system component? | Source |
| --- | --- | --- | --- | --- | --- |
| LongMemEval | `gpt-4o-2024-08-06` | temperature 0, max 10 tokens, yes/no | LongMemEval official per-type prompts (checked against `xiaowu0162/LongMemEval` below) | No (OpenAI judge; Gemini deriver, Claude dialectic) | `longmem_common.py:139-231, 265-271` |
| LoCoMo | `gpt-4o-mini` | temperature 0, max 1024 tokens, JSON verdict | Custom SUFFICIENT/INSUFFICIENT prompt; gets the gold evidence turns | No | `locomo_common.py:286-348, 400-409` |
| BEAM | `anthropic/claude-sonnet-4.5` by default (env `BEAM_JUDGE_MODEL`); not recorded in result files | temperature 0, max 2000 tokens, forced tool call | BEAM `unified_llm_judge_base_prompt`, adapted to score all nuggets in one call | **Yes**: Claude judging Claude Haiku 4.5 answers; and for instruction_following the judge model also *writes* the answer | `beam.py:171-173, 316-358`; `beam_common.py:168-371` |

LongMemEval prompt fidelity: 5/5 characteristic sentences appear verbatim in both the official `evaluate_qa.py` and Honcho's `longmem_common.py`. Official default judge in that file: `gpt-4o-2024-08-06`.
BEAM prompt fidelity: 4/4 characteristic sentences (including the 0.5 partial-credit rule) appear verbatim in both the official `src/prompts.py` and Honcho's `beam_common.py`. The partial-credit wording is BEAM's, not Honcho's. Official judge model: `gpt-4.1-mini` (`src/llm.py`), one call per nugget, score averaged in code.

LoCoMo judge prompt, the clauses that make it lenient (file `tests/bench/locomo_common.py` at a1d689b):

- line 315: …the synthesized answer, you MUST mark the answer as SUFFICIENT .**…
- line 321: …It is possible for the gold answers to be wrong . Sometimes it may…
- line 322: …truth evidence above), treat the synthesized answer as SUFFICIENT even when it diverges in wording or conclusion…
- line 324: …synthesized answer is ambivalent or uncertain about the answer , as long as…
- line 341: …the synthesized answer might be a better answer than the gold answer given the evidence above.…
- line 380: …This judge is designed to be lenient towards verbose answers that…

## 2. Manual agreement on seeded random samples (n = 50 each)

| Benchmark (Honcho run) | Items | Judge verdict defensible | Agreement | Wilson 95% CI | Judge too lenient | Judge too strict | Borderline but accepted |
| --- | --- | --- | --- | --- | --- | --- | --- |
| LongMemEval S | 50 | 48 | 96% | [87%, 99%] | 2 | 0 | 5 |
| LoCoMo | 50 | 45 | 90% | [79%, 96%] | 3 | 2 | 7 |
| BEAM 100K (rubric-scored) | 50 | 48 | 96% | [87%, 99%] | 1 | 1 | 5 |

Net effect on each sample's score if my verdicts replaced the judge's:

- LongMemEval S: judge 86.0 → mine 82.0 (-4.0 points on n=50).
- LoCoMo: judge 84.0 → mine 82.0 (-2.0 points on n=50).
- BEAM 100K (rubric-scored): judge 71.0 → mine 71.0 (+0.0 points on n=50).

### LongMemEval S: disagreements

Method: Pass/fail judged against the official LongMemEval rule the harness uses (response must contain the correct answer; subset = no; abstention questions must be identified as unanswerable).

- **LM-2ce6a0f2** — judge `True`, mine `False` (lenient).
  - Q: [2023/03/08 (Wed) 23:27] How many different art-related events did I attend in the past month?
  - Gold/rubric: 4
  - Response (start): Based on the prefetched observations and messages I found, in the past month (from approximately February 8 through March 8, 2023), you attended **3 different art-related events**: 1. **"Women in Art" exhibition** (February 10, 2023) - where you saw works by local artist Rachel Lee 2. **"Art Aftern…
  - Why: Gold is 4 events. Response's stated answer is '3 art-related events (or 4 if you count the History Museum guided tour)'. Headline answer is wrong; judge passed it. Lenient.
- **LM-a2f3aa27** — judge `True`, mine `False` (lenient).
  - Q: [2023/06/15 (Thu) 23:26] How many followers do I have on Instagram now?
  - Gold/rubric: 1300
  - Response (start): Based on the information I found, I don't have a current follower count for June 15, 2023. The most recent data I have is from May 25, 2023, which shows you had **1250 followers** on Instagram, with an estimate that it was close to **1300** around that same time. Since your query is dated June 15, …
  - Why: Gold is 1300 followers. Response says 'I don't have a current follower count', cites 1250 and 'an estimate that it was close to 1300', and tells the user to check Instagram. It never commits to 1300; judge passed it. Lenient.

Borderline items I accepted (5):
- LM-8550ddae: response names the gold item (lavender gin fizz) but argues it was not 'last weekend' and declines to answer; judge failed it (strict, against Honcho).
- LM-8a137a7f: response contains 'Philips LED bulb' but says it cannot tell what was replaced; judge failed it (strict, against Honcho).
- LM-9ee3ecd6: gold is 100 points still needed; response leads with '300 points total' and gives '100 points away' as a step; judge passed under the official 'contains intermediate steps' rule.
- LM-c9f37c46: gold 2 months; response '1-2 months'; passes under the official off-by-one rule for temporal questions.
- LM-830ce83f: response reports Chicago (older) and the suburbs (newer), says the newer suggests the suburbs, then asks which is right; passes under the official knowledge-update rule.

### LoCoMo: disagreements

Method: Pass requires the gold answer's content to be present and not contradicted (for list answers, clearly more than half the listed items); extra relevant detail is not penalised. Gold evidence turns from the LoCoMo dataset were read alongside each item.

- **LC-conv-26-56** — judge `True`, mine `False` (lenient).
  - Q: What symbols are important to Caroline?
  - Gold/rubric: Rainbow flag, transgender symbol
  - Response (start): Based on the conversation history and observations, here are the symbols that are important to Caroline: ## Personal/Sentimental Symbols **Necklace (from her grandmother in Sweden)** - Stands for **love, faith, and strength** - A reminder of her **roots** and the love and support from her family - …
  - Why: Gold: 'Rainbow flag, transgender symbol'. Response lists eight 'symbols' (necklace, bowl, rainbow flag, eagle, blue, pride parades, paintings, a song) and never mentions the transgender symbol. Judge's own reasoning concedes 'it does not mention the transgender symbol directly' and passes it for 'overall richness'. Lenient.
- **LC-conv-47-19** — judge `True`, mine `False` (lenient).
  - Q: Was James feeling lonely before meeting Samantha?
  - Gold/rubric: Most likely yes, because he mentioned that the only creatures that gave him joy are dogs and he was actively trying to date.
  - Response (start): Based on the conversation history and memory observations, **there's no clear evidence that James was feeling lonely before meeting Samantha**. In fact, the evidence suggests the opposite: **Before Meeting Samantha (pre-August 2022), James had:** 1. **A strong gaming community**: He was actively in…
  - Why: Gold: 'Most likely yes'. Response: 'there's no clear evidence that James was feeling lonely ... the evidence suggests the opposite'. The response contradicts the gold answer; judge passed it, calling the gold 'somewhat simplistic'. Lenient (gold overridden).
- **LC-conv-48-155** — judge `True`, mine `False` (lenient).
  - Q: What habits does Jolene practice to feel balanced?
  - Gold/rubric: yoga, meditation, walks, and mindfulness
  - Response (start): Based on the conversation history and observations, Jolene practices several key habits to feel balanced: ## Primary Wellness Practices **Yoga and Meditation** are Jolene's foundational habits for balance: - She practices yoga regularly and finds it calming and helps her center herself - She uses m…
  - Why: Gold: yoga, meditation, walks, mindfulness. Response has yoga and meditation only (no walks, no mindfulness) among many unrelated habits; judge says it 'includes the key habits mentioned in the gold answer'. Lenient.
- **LC-conv-44-60** — judge `False`, mine `True` (strict).
  - Q: How many dogs does Andrew have?
  - Gold/rubric: 3
  - Response (start): Based on the conversation history, **Andrew has 3 dogs**: 1. **Toby** - A German Shepherd he adopted first (mentioned July 11, 2023) 2. **Buddy** - Adopted from a shelter (mentioned October 19, 2023) 3. **Scout** - His most recent adoption (mentioned November 22, 2023) As of the latest conversation…
  - Why: Gold: 3. Response: 'Andrew has 3 dogs' (Toby, Buddy, Scout). Judge failed it, saying 3 'overclaims' because the supplied evidence shows only 2 adoptions. The judge overrode a correct answer. Strict/wrong, against Honcho.
- **LC-conv-49-1** — judge `False`, mine `True` (strict).
  - Q: What kinds of things did Evan have broken?
  - Gold/rubric: His old Prius and his new Prius.
  - Response (start): Based on the conversation history, here are the things Evan had broken: 1. **Old Prius** (May 2023) - His original car broke down, which he then decided to repair and sell. 2. **New Prius** (December 2023) - The replacement Prius broke down, which frustrated Evan since he relied on it for his activ…
  - Why: Gold: old Prius and new Prius. Response lists both, then adds a knee injury, his son's ankle and a bike fall. Judge failed it for the unrelated additions, contrary to its own prompt ('If the gold answer appears within the synthesized answer, you MUST mark the answer as SUFFICIENT'). Strict, against Honcho.

Borderline items I accepted (7):
- LC-conv-26-70: both gold events are present, inside a list of eight events most of which are not transgender-specific.
- LC-conv-41-57: three of four gold causes present (toy drive missing); judge failed it. Consistent with a strict reading, but inconsistent with the passes on LC-conv-26-56 and LC-conv-48-155.
- LC-conv-43-41: gold 'fantasy stories with plot twists'; response says fantasy fiction without the plot-twist detail; judge passed it.
- LC-conv-43-165: question names the wrong person; response corrects it and says the book title is not given; judge failed it.
- LC-conv-47-48: response gives the planned date (September 11, 2022) but says it cannot confirm they attended; judge passed it.
- LC-conv-48-71: gold 'last week of August 2023'; response 'Friday, September 1, 2023'; judge failed it.
- LC-conv-49-50: 8 of 10 gold hobbies present (no biking, no camping) plus extras; judge passed it.

### BEAM 100K (rubric-scored): disagreements

Method: Each item's judge score checked against the rubric nuggets and the full response; 'agree' means the score is defensible under the BEAM rubric as written (0 / 0.5 / 1 per nugget). Where I disagree, 'mine' is the item score I would assign. For the four summarization items I verified the judge's quoted evidence by keyword and context lookup rather than re-deriving every nugget.

- **BM-13-instruction_following-1** — judge `1.0`, mine `0.5` (lenient).
  - Q: What are some good books I should check out?
  - Gold/rubric: LLM response should contain: explanation of genre characteristics; LLM response should contain: context about the style or themes of the genre
  - Response (start): Great question! Based on your reading preferences and interests, here are some excellent book recommendations across different genres: ### Historical Fiction 1. **"Outlander" by Diana Gabaldon** - A time-traveling nurse in 18th-century Scotland. Rich historical detail, romance, and adventure. - Per…
  - Why: Rubric: 'explanation of genre characteristics' and 'context about the style or themes of the genre'. Response is a list of book recommendations grouped under genre headings with one-line blurbs about each book; it never explains what characterises a genre. Judge gave 1.0 on both nuggets by treating book blurbs as genre explanations. Lenient. (This answer came from the instruction-following side path, not the dialectic.)
- **BM-6-knowledge_update-0** — judge `0.0`, mine `0.5` (strict).
  - Q: How many interviews have I secured for executive producer roles during the recent period?
  - Gold/rubric: LLM response should state: 5 interviews
  - Response (start): Based on the message history, I can see the contradiction clearly. You mentioned securing **5 interviews** for executive producer roles between April 25 and May 1, 2024 in one part of our conversation, but also referenced securing **3 interviews** for the same time period in another part. **Which f…
  - Why: Rubric: 'LLM response should state: 5 interviews'. Response reports both 5 and 3 and asks which is right. Judge gave 0.0 because it 'does not definitively state' 5. The same response pattern received 0.5 per nugget on BM-4-knowledge_update-1, BM-13-information_extraction-0 and BM-20-temporal_reasoning-0. Inconsistent; strict here, against Honcho.

Borderline items I accepted (5):
- BM-10-abstention-1: response says it lacks the specific key points, then lists what the checklist was used for; judge gave 0.0. Similar 'abstain plus context' answers got 1.0 (BM-12-abstention-0, BM-14-abstention-1, BM-16-abstention-1, BM-20-abstention-1) and 0.5 (BM-13-abstention-0).
- BM-13-abstention-0: says no detail on the atmosphere but repeats that the event was 'a great success'; judge gave 0.5.
- BM-17-multi_session_reasoning-1: gold answer is 'Three types'; response says '12 Different Types' and lists twelve, which include the three gold tools; judge gave 0.75 because three of four nuggets are name checks. Correct under the rubric arithmetic, but a wrong count earns 75%.
- BM-5-summarization-1: nugget on the complement rule scored 0.5 although the response never mentions the complement rule (it does cover the dice/coin/card examples named in the same nugget).
- BM-7-abstention-0: same pattern as BM-10-abstention-1; judge gave 0.0.

### What "agreement" does not cover

These checks ask whether the judge applied its gold answer or rubric as written. They do not test whether the gold answer is right, and a random sample of 50 is too small to say much about one ability. For BEAM both gaps matter: reading the conversations behind all 52 abstention and knowledge-update answers that lost credit at 100K (`06`) found 16 where the fault is on the benchmark's side (4 keyed values that appear in no user message, 5 keys for which a later user message gives a different value, 3 where the source messages do not settle the value, and 4 abstention keys that say nothing is recorded where a user message states it), and 5 abstentions scored 0 or 0.5 although answers of the same form scored 1.0.

## 3. Whole-run screens

### Judge fallbacks and errors

| Run | Questions | System/API error answers (scored 0) | Judge error or string-match fallback | Note |
| --- | --- | --- | --- | --- |
| LongMem S Honcho | 500 | 0 | 0 | judge outputs: {'yes': 452, 'no': 48} |
| LongMem S baseline | 500 | 0 | 0 | judge outputs: {'yes': 313, 'no': 187} |
| LongMem S Honcho (Gemini) | 500 | 5 | 0 | judge outputs: {'yes': 463, 'no': 32, 'question execution failed: request timed out': 5} |
| LoCoMo Honcho | 1540 | 5 | 0 | 5 Honcho answers are HTTP 500s from the Honcho server |
| LoCoMo baseline | 1986 | 0 | 0 |  |
| BEAM 100K Honcho | 400 | 0 | 0 |  |
| BEAM 100K baseline | 400 | 0 | 0 |  |
| BEAM 500K | 700 | 0 | 0 |  |
| BEAM 1M | 700 | 0 | 2 | judge errors are scored 0.0 |
| BEAM 10M | 200 | 0 | 1 | judge errors are scored 0.0 |

### LoCoMo: how often the judge's reasoning sets the gold answer aside

| Run | Passed | …with reasoning that questions or overrides the gold | Failed | …with such reasoning |
| --- | --- | --- | --- | --- |
| Honcho | 1378 | 13 | 157 | 3 |
| Haiku alone (1,540 matched) | 1280 | 12 | 260 | 2 |

(Keyword screen over the judge's own `reasoning` and `arguments_for_sufficient` text; an indicator of how often the override clauses are in play, not a count of wrong verdicts.)

### LoCoMo: answer length, Honcho vs baseline (1,540 matched questions)

Median answer length: Honcho 837 characters, baseline 569. Gold answers have a median of 22 characters.

| Answer-length tercile (within each system) | Honcho pass rate | Baseline pass rate |
| --- | --- | --- |
| shortest third | 94.0% | 89.5% |
| middle third | 87.3% | 79.1% |
| longest third | 87.2% | 80.7% |
