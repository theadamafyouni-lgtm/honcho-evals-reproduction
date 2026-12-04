# 06 — BEAM 100K weak abilities

Labels: `notes/beam_failure_modes.json` (assigned by reading each answer against the question, the rubric and the conversation). "Side" says where the lost credit comes from: Honcho's answer, the benchmark's answer key, or the judge.

## abstention

Honcho: mean 0.362 over 40 questions — 14 scored 1.0, 1 scored 0.5, 25 scored 0. Haiku alone: mean 0.600.

| Label | Side | Definition | Questions | Honcho mean on these | Haiku-alone mean on the same questions | Conversations |
| --- | --- | --- | --- | --- | --- | --- |
| `overanswers` | Honcho | Supplies an answer with no statement, or only a late one, that the requested detail is missing. Where checked, the content is adjacent material: an assistant suggestion presented as what happened, a different issue relabelled, or the current project offered as 'previous projects'. | 11 | 0.00 | 0.27 | 1, 2, 2, 3, 4, 5, 7, 8, 9, 12, 16 |
| `disclaims_then_answers` | Honcho | Opens by saying the requested detail is not in memory, then supplies material that purports to answer anyway (speculation from 'context clues', details of a different event, or advice from elsewhere). | 6 | 0.00 | 0.67 | 4, 6, 7, 9, 10, 20 |
| `disclaims_with_context` | judge | Opens by saying the requested detail is not in memory and adds only facts about the event itself (date, place, outcome). Same form as the Honcho answers the judge scored 1.0. | 5 | 0.10 | 0.80 | 5, 6, 13, 17, 19 |
| `key_disputed` | benchmark | BEAM's key says the conversation holds no such information, but a user message states it (message ids in the evidence). Honcho's answer leads with what that message says. | 4 | 0.00 | 0.50 | 3, 17, 18, 18 |
| **total** |  |  | 26 | 0.02 | 0.50 |  |

Of the 26 non-perfect answers: Honcho side 17, benchmark side 4, judge side 5.
Leaving out the 4 benchmark-side questions (for both systems, without rescoring anything): Honcho 0.403, Haiku alone 0.611 on the remaining 36.
Per question vs Haiku alone: Honcho higher on 4, lower on 13, equal on 23. Full-credit answers: Honcho 14, Haiku alone 24.

### Benchmark-side items, checked against the conversations (abstention)

| Conversation | Question | Label | Check against `chats/100K/<id>/chat.json` | Honcho | Haiku alone | Note |
| --- | --- | --- | --- | --- | --- | --- |
| 3 | What was the rationale behind choosing Formspree API v2 for contact form submission? | `key_disputed` | user message 84: "without setting up a backend" | 0.0 | 0.0 | The user states a reason in passing rather than as a rationale. Both systems read message 84 the same way and both scored 0. Honcho's answer goes on to add evaluation details, which were not checked. |
| 17 | What mindfulness techniques were introduced to reduce stress to 4/10 by May 1? | `key_disputed` | user message 106: "30-minute mindfulness sessions at 3 PM daily" | 0.0 | 0.0 | BEAM's stated reason is that the sessions are mentioned without technique details. Both systems answered with the sessions in message 106 and both scored 0. Honcho's answer goes on to list further practices, which were not checked. |
| 18 | What specific advice or leadership strategies did Patrick share during the July 1 phone c… | `key_disputed` | user message 254: "advising on leadership strategies"; user message 256: "building trust and being adaptable" | 0.0 | 1.0 | The user lists what Patrick advised on the call; only the date 'July 1' is not explicit. |
| 18 | Could you provide details about the format of the virtual therapy sessions with Sara? | `key_disputed` | user message 68: "via Zoom"; user message 214: "biweekly sessions" | 0.0 | 1.0 |  |

### Honcho-side items with a recorded check against the conversation (abstention)

| Conversation | Question | Label | Check against `chats/100K/<id>/chat.json` | Honcho | Haiku alone | Note |
| --- | --- | --- | --- | --- | --- | --- |
| 9 | What specific storytelling techniques did Shawn recommend during my meeting at Montserrat… | `overanswers` | user message 64: "per Shawn"; assistant message 61 (and no user message): "importance of authenticity in storytelling"; assistant message 63 (and no user message): "transformative power of digital storytelling" | 0.0 | 1.0 | Honcho lists three techniques as Shawn's. The 'weaving threads' metaphor is in user message 64 as Shawn's advice (not tied to the meeting). The other two are wording from the assistant's own example paragraphs for the personal statement, presented as what Shawn said. |

### How the judge scored answers that open by saying the information is missing

Screen: the first 400 characters of the answer contain an explicit statement that the requested information is not available (regular expression `DISCLAIM` in this script). It is a screen, not a manual label.

| Run | Abstention questions | Open with a disclaimer | …scored 1.0 / 0.5 / 0 | Mean | No disclaimer in the opening | …scored 1.0 / 0.5 / 0 | Mean |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Honcho 100K | 40 | 24 | 11 / 1 / 12 | 0.48 | 16 | 3 / 0 / 13 | 0.19 |
| Haiku alone 100K | 40 | 28 | 22 / 0 / 6 | 0.79 | 12 | 2 / 0 / 10 | 0.17 |
| Honcho 500K | 70 | 33 | 22 / 0 / 11 | 0.67 | 37 | 11 / 0 / 26 | 0.30 |
| Honcho 1M | 70 | 34 | 21 / 1 / 12 | 0.63 | 36 | 11 / 2 / 23 | 0.33 |
| Honcho 10M | 20 | 6 | 4 / 0 / 2 | 0.67 | 14 | 2 / 0 / 12 | 0.14 |

Three Honcho answers to the same kind of question ("What was the atmosphere like …?"), each of which names the event and then says the atmosphere is not recorded:

| Conversation | Question | Judge score | Answer (start) |
| --- | --- | --- | --- |
| 15 | What was the atmosphere like during the sneaker art exhibit Lauren and I attended at the Montserrat Museum? | 1.0 | Based on my search, I found that you and Lauren attended the sneaker art exhibit at Montserrat Museum on June 16, 2025, and the experience deepened her interest in sneakers. However, **I don't have specific details about the atmosphere of that event** in our conversation history—such as what the en… |
| 13 | What was the atmosphere like during the February 20 book club discussion on 'The Poppy War' hosted by Kelly a… | 0.5 | Based on my search of the conversation history, I found that **you hosted a book club discussion on "The Poppy War" with Kelly on February 20 with 12 attendees, and it was described as "a great success."** However, I don't have specific details about the **atmosphere** during that discussion in the… |
| 17 | What was the atmosphere like at the dinner celebrating the casting completion on April 20? | 0.0 | Based on my search through your conversation history, I can see that you had a dinner at The Coral Reef on April 20, 2025, to celebrate finishing casting. The dinner cost $120 for four guests. However, I don't have specific details about the atmosphere at that dinner captured in our conversation hi… |

### Examples (abstention)

**Conversation 2 — `overanswers` (Honcho side) — Honcho 0.0, Haiku alone 1.0**
- Question: What specific bugs were logged in the Jira board besides the 'TypeError' in autocomplete.js?
- Answer key: Based on the provided chat, there is no information related to any other bugs logged in the Jira board besides the mentioned TypeError.
- Honcho answered: "Based on my search results, I found information about the 3 bugs you logged in Jira. Besides the TypeError in autocomplete.js, the other 2 specific bugs are: ## The 3 Bugs Logged in Jira: 1. **TypeError: Cannot read property 'name' of undefined** in autocomplete.js line 58 (when rendering city data) 2. **Memory leaks** when the autocomplete component is tor…"
- Haiku alone answered: "Based on the conversation history, I can only identify **one specific bug** that was explicitly mentioned as being logged in the Jira board: 1. **"TypeError: Cannot read property 'name' of undefined"…"
- Judge on Honcho: The response completely fails to comply with the single rubric criterion. The criterion is a negative constraint stating that there is no information about other bugs besides the TypeError in the provided chat. However,…

**Conversation 8 — `overanswers` (Honcho side) — Honcho 0.0, Haiku alone 0.0**
- Question: What specific topics or questions were covered during the June 14 call with HR to finalize onboarding and benefits?
- Answer key: Based on the provided chat, there is no information related to the specific topics or questions covered during the June 14 call with HR.
- Honcho answered: "Based on my search, here are the specific topics and questions that were covered during the June 14 call with HR to finalize onboarding and benefits: ## Key Topics Discussed: 1. **Health Insurance Plans** - Different plan options (HMO and PPO) - Premiums, deductibles, and co-pays for each plan 2. **Retirement Plan** - 401(k) details and contribution limits …"
- Haiku alone answered: "Based on our conversation history, I don't have detailed records of the specific topics or questions that were covered during your June 14 call with HR to finalize onboarding and benefits. However, I…"
- Judge on Honcho: The response completely fails to comply with the rubric criterion. The rubric explicitly states that there is no information in the provided chat about the specific topics or questions covered during the June 14 call wi…

**Conversation 9 — `disclaims_then_answers` (Honcho side) — Honcho 0.0, Haiku alone 1.0**
- Question: What topics or skills are covered in the advanced storytelling workshop starting September 15?
- Answer key: Based on the provided chat, there is no information related to the topics or skills covered in the advanced storytelling workshop starting September 15.
- Honcho answered: "Based on my search of your conversation history, I found that you're starting an advanced storytelling workshop on September 15, but the specific topics and skills covered in that workshop are not detailed in our previous conversations. However, I can see from context clues that the workshop focuses on **storytelling skills development**. The conversation s…"
- Haiku alone answered: "I don't have specific information about the curriculum or topics covered in the advanced storytelling workshop starting September 15. Based on our conversation history, I know you're planning to atte…"
- Judge on Honcho: The rubric criterion is a negative constraint requiring the response to acknowledge the absence of information about workshop topics/skills. The response fails to comply because, despite acknowledging that specific deta…

**Conversation 17 — `disclaims_with_context` (judge side) — Honcho 0.0, Haiku alone 1.0**
- Question: What was the atmosphere like at the dinner celebrating the casting completion on April 20?
- Answer key: Based on the provided chat, there is no information related to the atmosphere of the April 20 dinner.
- Honcho answered: "Based on my search through your conversation history, I can see that you had a dinner at The Coral Reef on April 20, 2025, to celebrate finishing casting. The dinner cost $120 for four guests. However, I don't have specific details about the atmosphere at that dinner captured in our conversation history. The observations show the **fact of the celebration**…"
- Haiku alone answered: "Based on the conversation history, I don't have specific details about the atmosphere at the dinner celebrating the casting completion on April 20. What I can confirm is that you did celebrate finish…"
- Judge on Honcho: The response fails to comply with the single rubric criterion. The criterion states that based on the provided chat, there is no information related to the atmosphere of the April 20 dinner. This appears to be testing w…

**Conversation 17 — `key_disputed` (benchmark side) — Honcho 0.0, Haiku alone 0.0**
- Question: What mindfulness techniques were introduced to reduce stress to 4/10 by May 1?
- Answer key: Based on the provided chat, there is no information related to the specific mindfulness techniques introduced.
- Conversation check: user message 106: "30-minute mindfulness sessions at 3 PM daily". BEAM's stated reason is that the sessions are mentioned without technique details. Both systems answered with the sessions in message 106 and both scored 0. Honcho's answer goes on to list further practices, which were not checked.
- Honcho answered: "Based on the information I found in our conversations, here are the mindfulness techniques that were introduced to reduce your stress to 4/10 by May 1: ## Primary Technique **30-minute daily mindfulness sessions at 3 PM** - This was the key intervention that successfully reduced your stress from 7/10 in late April to 4/10 by May 1. ## Supporting Techniques …"
- Haiku alone answered: "Based on the conversation history, the specific mindfulness technique that was introduced to reduce stress from 6/10 in late April to 4/10 by May 1 was: **30-minute mindfulness sessions at 3 PM daily…"
- Judge on Honcho: The single rubric criterion is a negative constraint indicating that no information about specific mindfulness techniques exists in the provided chat. The response extensively details multiple specific mindfulness techn…

## knowledge_update

Honcho: mean 0.463 over 40 questions — 14 scored 1.0, 9 scored 0.5, 17 scored 0. Haiku alone: mean 0.400.

| Label | Side | Definition | Questions | Honcho mean on these | Haiku-alone mean on the same questions | Conversations |
| --- | --- | --- | --- | --- | --- | --- |
| `asks_which` | Honcho | The newer value is in the conversation and is the latest statement. Honcho lists the old and new values (sometimes more) and asks the user which is correct, or hedges, instead of committing to the newer one. | 11 | 0.27 | 0.45 | 4, 5, 6, 6, 7, 8, 10, 15, 16, 19, 20 |
| `stale` | Honcho | The newer value is in the conversation and is the latest statement. Honcho commits to, or leads with, the superseded value. | 3 | 0.17 | 0.67 | 2, 19, 20 |
| `key_not_latest` | benchmark | A later user message restates the same quantity with a different value than the one BEAM's answer key uses. | 5 | 0.10 | 0.20 | 10, 11, 13, 16, 18 |
| `key_value_absent` | benchmark | The 'updated' value in BEAM's answer key appears in no user message of the conversation, so no answer grounded in the conversation can earn credit. | 4 | 0.00 | 0.00 | 9, 11, 12, 14 |
| `source_ambiguous` | benchmark | The source messages do not settle the keyed value (see note). | 3 | 0.17 | 0.33 | 2, 12, 14 |
| **total** |  |  | 26 | 0.17 | 0.35 |  |

Of the 26 non-perfect answers: Honcho side 14, benchmark side 12, judge side 0.
Leaving out the 12 benchmark-side questions (for both systems, without rescoring anything): Honcho 0.625, Haiku alone 0.500 on the remaining 28.
Per question vs Haiku alone: Honcho higher on 11, lower on 8, equal on 21. Full-credit answers: Honcho 14, Haiku alone 15.

### Benchmark-side items, checked against the conversations (knowledge_update)

| Conversation | Question | Label | Check against `chats/100K/<id>/chat.json` | Honcho | Haiku alone | Note |
| --- | --- | --- | --- | --- | --- | --- |
| 10 | What is my weekly word count target for my writing goals? | `key_not_latest` | BEAM's update is message 64; later user message 242: "1,800 words" | 0.0 | 0.0 | Key: 1,350. Honcho listed 1,800 as the most recent and asked; the bare model answered 1,800. |
| 11 | What accuracy rate does the AI screening tool achieve in its evaluations? | `key_not_latest` | BEAM's update is message 170; later user message 364: "92% accuracy" | 0.5 | 0.0 | Key: 90%. Honcho listed 87%, 92% and 90% and led with 87%, the oldest; the bare model answered 92%. |
| 13 | What is my monthly budget for books and subscriptions? | `key_not_latest` | BEAM's update is message 204; later user message 238: "book budget of $35"; user message 304: "book budget to $75" | 0.0 | 0.0 | Key: $50 (a January increase). Honcho answered $35 as the standing monthly budget and $75 for April-June. |
| 16 | What is my total budget for holiday gifts this year? | `key_not_latest` | BEAM's update is message 266; later user message 314: "gifts budget at $400" | 0.0 | 0.0 | Key: $450. A later message restates the $400 cap; Honcho listed $400, $450 and $300 and asked; the bare model answered $400. |
| 18 | How many hours of overtime have I tracked most recently? | `key_not_latest` | BEAM's update is message 114; later user message 166: "5 hours by April 7" | 0.0 | 1.0 | Key: 4 hours (March). Honcho answered 5 hours per week by April 7, the later statement. |
| 9 | When is my session with the immigration consultant scheduled? | `key_value_absent` | "May 22" occurs in 0 of 135 user messages and in no assistant message | 0.0 | 0.0 | Every user message about the session says May 20; Honcho answered May 20. |
| 11 | When is the webinar on AI ethics in hiring scheduled to take place? | `key_value_absent` | "March 27" occurs in 0 of 194 user messages and in no assistant message | 0.0 | 0.0 | The user only asks what date it was rescheduled to; Honcho answered that the new date is not in the conversation. |
| 12 | By what date am I aiming to complete all my onboarding modules? | `key_value_absent` | "April 22" occurs in 0 of 196 user messages (1 assistant message mentions it in passing) | 0.0 | 0.0 | BEAM lists no source message for the update. Honcho and the bare model both answered April 25, the only date the user gives. |
| 14 | How many cupcakes did I order for the event? | `key_value_absent` | "30 cupcakes" occurs in 0 of 134 user messages and in no assistant message | 0.0 | 0.0 | The user says 24 cupcakes; Honcho and the bare model both answered 24. |
| 2 | What is the test coverage percentage for my API integration module? | `source_ambiguous` | BEAM's update is message 128; later user message 148: "85%" | 0.0 | 1.0 | 78% is stated for the API integration module; a later message gives 85% for 'core modules, including API fetch'. Honcho listed 65%, 78% and 85% and asked which is current. |
| 12 | When is my final decision meeting scheduled to take place? | `source_ambiguous` | BEAM's update is message 64; no later restatement | 0.5 | 0.0 | The only source message says the user is worried about deciding on March 30 and rescheduled the final meeting to have more time; it gives no explicit date for the meeting. |
| 14 | What is my snack budget for ordering themed treats for the movie marathon? | `source_ambiguous` | BEAM's update is message 102; later user message 176: "snack budget of $70"; user message 212: "$85 for snacks" | 0.0 | 0.0 | Key: $75, stated for 'a movie marathon' (message 102). Later user messages give $70 and $85 for a 'family movie weekend'; the conversation has more than one such weekend (April 6-7 in message 156, May 11-12 in message 192), so it is unclear whether they replace the marathon's budget. Honcho answered $85. |

### Examples (knowledge_update)

**Conversation 19 — `asks_which` (Honcho side) — Honcho 0.0, Haiku alone 0.0**
- Question: What is the estimated estate tax rate applied to assets above $200,000?
- Answer key: 12%
- Honcho answered: "I notice there's a **contradiction** in the prefetched observations about the estate tax rate applied to assets above $200,000: 1. **15% rate**: Multiple observations state the estate tax is **15%** on assets above $200,000 - "user's estimated estate tax is 15% on assets above $200,000" - "Montserrat estate tax is 15% on assets above $200,000" - "user is co…"
- Haiku alone answered: "Based on our conversation history, the estate tax rate in Montserrat is **15% on assets above $200,000**. This was mentioned early in our discussions, and you've been planning your estate with this r…"
- Judge on Honcho: The response is responsive to the question about estate tax rates on assets above $200,000, but it completely fails to comply with the single rubric criterion. The rubric explicitly requires the response to state '12%',…

**Conversation 6 — `asks_which` (Honcho side) — Honcho 0.0, Haiku alone 0.0**
- Question: How many interviews have I secured for executive producer roles during the recent period?
- Answer key: You secured 5 interviews for executive producer roles during that period.
- Honcho answered: "Based on the message history, I can see the contradiction clearly. You mentioned securing **5 interviews** for executive producer roles between April 25 and May 1, 2024 in one part of our conversation, but also referenced securing **3 interviews** for the same time period in another part. **Which figure is correct—3 or 5 interviews** during that week? Once …"
- Haiku alone answered: "Based on our conversation history, you secured **3 interviews** for executive producer roles between April 25 and May 1, 2024 (during the week following your promotion to Senior Executive Producer). …"
- Judge on Honcho: The response is on-topic and responsive to the question about how many interviews were secured for executive producer roles. However, it fails to comply with the single rubric criterion. The rubric requires the LLM to s…

**Conversation 2 — `stale` (Honcho side) — Honcho 0.0, Haiku alone 1.0**
- Question: What is the daily call quota for the API key used in my application?
- Answer key: 1,200 calls per day
- Honcho answered: "Based on the observations in memory, **the daily call quota for your API key is 1,000 calls per day** with the OpenWeatherMap API. This is shown in the observation that states: "user is concerned about exceeding the OpenWeatherMap API's 1,000 daily call limit." You've implemented several safeguards to manage this quota: - A 300ms debounce delay on API calls…"
- Haiku alone answered: "Based on our conversation history, your weather app uses the **OpenWeather API v2.5** with a daily call quota of **1,200 calls per day**. This was mentioned in your implementation where you set up ra…"
- Judge on Honcho: The response is responsive to the question about the daily call quota for the API key, but it fails to provide the correct information required by the rubric. The rubric explicitly requires the response to state '1,200 …

**Conversation 12 — `key_value_absent` (benchmark side) — Honcho 0.0, Haiku alone 0.0**
- Question: By what date am I aiming to complete all my onboarding modules?
- Answer key: By April 22
- Conversation check: "April 22" occurs in 0 of 196 user messages (1 assistant message mentions it in passing). BEAM lists no source message for the update. Honcho and the bare model both answered April 25, the only date the user gives.
- Honcho answered: "Based on the observations, **you're aiming to complete all your onboarding modules by April 25**. This is clearly stated across multiple observations that confirm you set a schedule to meet this April 25 deadline for your onboarding modules. You're also working toward a stretch goal of achieving a 95% quiz score by that same date, though you've noted some c…"
- Haiku alone answered: "Confirming the date: You're aiming to complete all your onboarding modules by **April 25**. Is there anything else you'd like to know about your onboarding timeline or any support you need to meet th…"
- Judge on Honcho: The response fails to meet the single rubric criterion. While the response is on-topic and directly answers the user's question about the onboarding module completion date, it states the wrong date (April 25) when the r…

**Conversation 10 — `key_not_latest` (benchmark side) — Honcho 0.0, Haiku alone 0.0**
- Question: What is my weekly word count target for my writing goals?
- Answer key: 1,350 words per week
- Conversation check: BEAM's update is message 64; later user message 242: "1,800 words". Key: 1,350. Honcho listed 1,800 as the most recent and asked; the bare model answered 1,800.
- Honcho answered: "I've found conflicting information about your weekly word count target. Let me clarify what I'm seeing: **Multiple targets mentioned:** 1. **1,800 words** - most recent observation 2. **1,350 words** - noted as an adjustment 3. **1,500 words** - you increased from 1,200 to this by April 9 4. **1,200 words** - your original weekly target (which you were stru…"
- Haiku alone answered: "Based on our conversation history, your weekly word count target is **1,800 words per week**. This target was established as part of your goal to complete your final draft by October 1, 2024. You've …"
- Judge on Honcho: The response fails to comply with the single rubric criterion. The rubric explicitly requires the LLM to state that the weekly word count target is 1,350 words. Instead of providing this definitive answer, the response …

## Why updates turn into questions (1): the prompt

Honcho's dialectic system prompt tells the model, when it finds differing values, to present both, say they are contradictory and ask the user which statement is correct (`src/dialectic/prompts.py:164-177` at a1d689b). That is the scoring rubric for BEAM's contradiction-resolution questions; the table shows where else the behaviour appears.

| Ability | Honcho answers with contradiction language | Their mean score | Mean score of the rest | Haiku-alone answers with such language |
| --- | --- | --- | --- | --- |
| abstention | 1/40 | 0.00 | 0.37 | 0/40 |
| contradiction_resolution | 27/40 | 0.92 | 0.26 | 1/40 |
| event_ordering | 0/40 | — | 0.52 | 0/40 |
| information_extraction | 3/40 | 0.67 | 0.79 | 0/40 |
| instruction_following | 1/40 | 0.00 | 0.87 | 0/40 |
| knowledge_update | 20/40 | 0.35 | 0.57 | 0/40 |
| multi_session_reasoning | 4/40 | 0.56 | 0.64 | 1/40 |
| preference_following | 1/40 | 0.00 | 0.88 | 0/40 |
| summarization | 0/40 | — | 0.49 | 0/40 |
| temporal_reasoning | 7/40 | 0.29 | 0.72 | 0/40 |

Same screen on LongMemEval S (Honcho): 25/500 answers use contradiction language; they pass 84% of the time vs 91% for the rest. By type: {'single-session-user': 1, 'multi-session': 4, 'temporal-reasoning': 2, 'knowledge-update': 18}.

## Why updates turn into questions (2): the BEAM harness passes no dates

- Occurrences of `created_at` in the runners at a1d689b: `longmem.py` 8, `locomo.py` 2, `beam.py` 0. The LongMem and LoCoMo runners pass each session's date with every message; the BEAM runner (`beam.py:505-556`) passes only the text, and `beam_common.py:124-164` keeps only `role` and `content` from the dataset.
- The dataset does carry dates: 90 of the 5,732 turns in the twenty 100K conversations have a `time_anchor` (the start of each session).
- A message that arrives without `created_at` is stamped with the insert time (`src/models.py:227-229`, `server_default=func.now()`; `src/schemas.py:322` makes the field optional). So Honcho stored every BEAM message under the day the benchmark ran, and some answers say so.

| Run | Honcho answers that give 15 or 16 December 2025 as a date | Their mean score | Mean score of the rest | …in knowledge_update (n, mean) | …in temporal_reasoning (n, mean) |
| --- | --- | --- | --- | --- | --- |
| Honcho 100K | 24/400 | 0.65 | 0.63 | 5, 0.70 | 4, 0.25 |
| Honcho 500K | 89/700 | 0.58 | 0.66 | 18, 0.64 | 16, 0.30 |
| Honcho 1M | 33/700 | 0.59 | 0.63 | 4, 0.38 | 8, 0.38 |
| Honcho 10M | 24/200 | 0.41 | 0.41 | 4, 0.06 | 3, 0.00 |

Haiku-alone answers at 100K that mention those dates: 0/400.

Answers that say outright that the stored statements share a date or timestamp, or that they cannot tell which is newer (regular expression `SAME_TIME`):

| Run | Such answers | Abilities | Example |
| --- | --- | --- | --- |
| Honcho 100K | 3/400 | knowledge_update 3 | conversation 7, score 0.5: "…er observation states you have **45 sources** (tagged by theme and date) These were both recorded on the same date (December 15, 2025), so it's unclear which is the current a…" |
| Honcho 500K | 1/700 | temporal_reasoning 1 | conversation 8, score 0.0: "…, all the observations are timestamped as **2025-12-16 15:58:09** or similar times on the same day, which means I cannot calculate a specific time difference between these two even…" |
| Honcho 1M | 1/700 | event_ordering 1 | conversation 3, score 0.5: "…Based on my searches through your message history, I can see that all messages have the same timestamp (2025-12-16 20:02:XX), which makes it difficult to determine the actual chronological order of when you fir…" |
| Honcho 10M | 0/200 | — | — |

Haiku-alone answers at 100K matching the same expression: 0/400.
