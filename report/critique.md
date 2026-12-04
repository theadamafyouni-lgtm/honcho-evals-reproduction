# What I'd fix in Honcho's published evals

I recomputed the numbers on honcho.dev/evals from your raw result files and read the harness at the published commit. The three headline scores reproduce exactly, and the LongMem S comparison holds up: same 500 questions, official judge, a 27.8-point lead (95% interval 23 to 32). The other comparisons are the problem. The scripts and full report are in the accompanying repository.

**1. The BEAM 100K baseline runner cuts long conversations.** The page says Haiku had "the full conversation in context". The committed baseline runner keeps at most 140,000 tokens and drops the oldest messages first; six of the twenty conversations are longer. The result file doesn't record whether it truncated, but the scores fit: on the 28 questions whose source messages would have been dropped, the baseline scores 0.21 and Honcho 0.77. On the fourteen conversations that fit, Honcho's lead is 4.7 points, not 9.8 (95% interval −0.1 to 9.7). The six are also the longest, so a full-text baseline's score there is unknown.

**2. The product prompt contains BEAM's answer format.** The dialectic prompt's example reply for contradictions is, word for word, the ideal-answer template in BEAM's question-generation prompt, and two more of its worked examples match BEAM test questions. Contradiction resolution, where Honcho leads by 51 points, supplies half the BEAM 100K lead. Set it aside, along with instruction following (answered by the judge model through a side path), and on the fourteen conversations that fit, the lead is −0.7. No harness has a held-out split.

**3. LoCoMo's 14-point lead is 6 on the same questions.** The baseline answered 446 adversarial questions that Honcho skipped. A public review (techsy.io) flagged this; I confirmed it from the raw files. On the shared 1,540 it is 89.9 vs 83.6. Your blog says 83.9; the page still shows 75.6. Honcho also had the whole transcript in its prompt, so the run does not test memory. The page claims 52% fewer tokens; the stats file shows about 47,000 input tokens per question (40,000 from cache) on 18,000-token conversations.

**4. The page's numbers are not the files' numbers.** At BEAM 500K, 1M and 10M, none of the page's 30 ability scores matches the cited file: 10M abstention is 65 on the page, 30 in the file.

**5. BEAM undersells Honcho too.** The harness passes no dates, so every message got the run date; some answers say they cannot tell which value is newer. At least 9 of the 40 knowledge-update keys at 100K do not match the conversations: four values appear in no user message; for five, a later message gives another value. Event ordering is exactly 0.5 on at least 95% of questions.

## What I'd build instead

Honcho's job is to keep an accurate model of a person as that person changes. These benchmarks only touch on that.

- **Scripted timelines, computed answers.** Each synthetic person has dated facts that are set, changed, withdrawn or never said. The key is computed, not written by a model.
- **Questions with a date.** "What is it as of March?" "What was it before?" Plus things never said. Separate scores for current state, stale answers, needless "which is correct?" replies, and invented answers where it should abstain.
- **Like-for-like, held out, with error bars.** Same answer model, inputs, dates and questions for every system; bare-model and retrieval baselines at every size; a private test split; three runs each; a results page generated from the files.
