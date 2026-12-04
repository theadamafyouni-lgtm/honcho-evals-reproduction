An independent reproduction of Honcho's published eval numbers, with suggestions for improving them.

# honcho-evals-reproduction

Plastic Labs publishes Honcho's benchmark results at [honcho.dev/evals](https://honcho.dev/evals/) and the raw per-question results in [plastic-labs/honcho-benchmarks](https://github.com/plastic-labs/honcho-benchmarks). This repository recomputes the numbers on that page from those raw files and reads the benchmark harness at the commit the results were published under. It reports what reproduces, what doesn't, and what could make the comparisons more informative.

No model or API was called. Every number here is computed from public files by the scripts in `scripts/`, and one command reruns all of them.

## Published vs. reproduced

"Published" is what the evals page showed on 2026-12-01, read from its JavaScript bundle; the blog post is noted where it differs. "Match" means the recomputed value rounds to the published one.

| Number | Published | Reproduced from the raw files | Match |
| --- | --- | --- | --- |
| LongMemEval S, Honcho (Haiku 4.5) | 90.4 | 90.40 (452/500) | Yes |
| LongMemEval S, Haiku 4.5 alone | 62.6 | 62.60 (313/500) | Yes |
| LongMemEval S, six question types, both systems | 12 values | | 12 of 12 |
| LongMemEval Oracle, Honcho / Haiku 4.5 alone | 91.8 / 89.2 | 91.80 / 89.20 | Yes |
| LongMemEval M, Honcho (98 questions) | 88.8 | 88.78 (87/98) | Yes |
| LongMemEval S, Honcho with Gemini 3 Pro / Gemini 3 Pro alone | 92.6 / 92 | 92.60 / 92.00 | Yes |
| LongMemEval S, Gemini 3 Pro alone, six question types | 6 values | | 1 of 6 |
| LoCoMo, Honcho | 89.9 | 89.91 | Yes |
| LoCoMo, Honcho, four categories | 4 values | | 4 of 4 |
| LoCoMo, Haiku 4.5 alone | 75.6 | 75.43 (all 1,986 questions) | No |
| LoCoMo, Haiku 4.5 alone, as stated in the blog post | 83.9 | 83.61 (the 1,540 questions Honcho answered) | No |
| LoCoMo, Haiku 4.5 alone, four categories | 4 values | | 1 of 4 |
| BEAM 100K, Honcho | 0.630 | 0.6303 | Yes |
| BEAM 100K, Honcho, ten abilities | 10 values | | 10 of 10 |
| BEAM 100K, Haiku 4.5 alone | 0.533 in the table; 52.9 in the chart legend and text | 0.5326 | Table yes; legend and text no |
| BEAM 500K, Honcho | 0.646 | 0.6486 | No (the blog's 0.649 matches) |
| BEAM 1M, Honcho | 0.618 | 0.6307 | No (the blog's 0.631 matches) |
| BEAM 10M, Honcho | 0.409 | 0.4057 | No (the blog's 0.406 matches) |
| BEAM 500K, 1M and 10M, ten abilities each | 30 values | | 0 of 30 (largest difference: 10M abstention, 65 on the page, 30.0 in the file) |

Every published number, mapped to the file it comes from: [`notes/inventory.md`](notes/inventory.md). The computations: [`notes/outputs/01_reproduce.md`](notes/outputs/01_reproduce.md).

## Versions used

Plastic Labs repositories:

| Repository | Commit | Role |
| --- | --- | --- |
| [plastic-labs/honcho-benchmarks](https://github.com/plastic-labs/honcho-benchmarks) | `20c497bff02ff8737268be6d91c197767dc7bac0` | Raw result files (folder `a1d689b/`) |
| [plastic-labs/honcho](https://github.com/plastic-labs/honcho) | `a1d689bdbb0e3d7786710625e7130e3db37f6108` | The commit the results are published under (2025-12-18; reachable through pull-request refs, not on `main`) |
| [plastic-labs/honcho](https://github.com/plastic-labs/honcho) | `c505a2491d1aa6a6207a4517041f09e71eb07cd6` | `main` on 2026-11-30, used to check what has changed since |

Other sources: [LoCoMo](https://github.com/snap-research/locomo) `3eb6f2c585f5e1699204e3c3bdf7adc5c28cb376`, [LongMemEval](https://github.com/xiaowu0162/LongMemEval) `9e0b455f4ef0e2ab8f2e582289761153549043fc`, [BEAM](https://github.com/mohammadtavakoli78/BEAM) `b2da22eac88bb0874c64665f13457eb99835774a`, [zep-papers](https://github.com/getzep/zep-papers) `4b7f26cc76cca20743314ba9acb8c2cb6adc42f6`, [mem0](https://github.com/mem0ai/mem0) `cae3d8cda89437863e047a311688d7f44cceef60`.

## Quick start

Needs macOS or Linux (on Windows, use WSL), git, curl, Python 3 (tested with 3.13), about 2 GB of free disk and an internet connection.

```sh
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt   # once
sh reproduce.sh
```

`reproduce.sh` downloads the pages and papers, clones the repositories at the commits above, checks that each Plastic Labs page is the version the audit read, reruns every script, and checks that every regenerated file is identical to the one in this repository. It ends with two lines:

```
All pages match the versions the audit read.
Outputs: 25 of 25 files identical to the published audit.
```

Downloading takes a few minutes; the analysis takes about two. [`scripts/README.md`](scripts/README.md) describes each script.

## Summary of findings

The full report, with evidence for every finding, is [`report/audit.md`](report/audit.md). A one-page summary is [`report/critique.md`](report/critique.md).

**What holds up**

- Honcho's headline scores reproduce exactly from the raw files: LongMemEval S 90.4, LoCoMo 89.9, BEAM 100K 0.630, and every per-type and per-ability value the page shows for them.
- LongMemEval S is a like-for-like comparison: both systems answered the same 500 questions, graded by the benchmark's official judge prompt and model. Honcho leads by 27.8 points (95% interval 23.2 to 32.2).
- All 21 result files are public, which is what made this reproduction possible.

**Where the comparisons could be tightened**

1. **BEAM 100K baseline context.** The page describes the Haiku-alone baseline as having the full conversation in context. The committed baseline runner keeps at most 140,000 tokens, dropping the oldest messages first, and 6 of the 20 conversations are longer than that. The result file doesn't record whether truncation happened. On the 14 conversations that fit, Honcho's lead is 4.7 points (95% interval −0.1 to 9.7) rather than 9.8.
2. **Benchmark format in the product prompt.** The dialectic prompt's example answer for contradictions matches the ideal-answer template in BEAM's question-generation prompt word for word, and two other worked examples match BEAM test questions. Contradiction resolution supplies about half of the BEAM 100K lead. None of the harnesses has a held-out split.
3. **LoCoMo question sets.** The baseline run includes 446 adversarial questions that the Honcho run skips. A public review on [techsy.io](https://techsy.io/en/blog/honcho-memory-review) flagged this first; the raw files confirm it. On the 1,540 questions both systems answered, the scores are 89.9 and 83.6, a 6.3-point lead rather than 14.3. In this run Honcho's prompt also included the conversation transcript, and image captions the baseline didn't receive.
4. **Page and files differ.** For BEAM 500K, 1M and 10M, none of the 30 ability scores on the page matches the result file it links, while the blog's overall scores do.
5. **BEAM as run also undersells Honcho in places.** The harness passes no message dates, so Honcho stamps every message with the date of the run. At least 9 of the 40 knowledge-update answer keys at 100K don't match the conversations. Event ordering scores exactly 0.5 on at least 95% of questions for both systems.

## Suggestions

- Generate the results page directly from the result files.
- Record in each result file everything that shapes a comparison: context limits and truncation, judge model, settings, and whether dates were passed.
- Compare systems on identical question sets and inputs, and show a baseline at every BEAM size.
- Keep a held-out test split that prompts and harness changes are never tuned on.
- Pass each message's timestamp through the harness.
- Run each configuration more than once and report intervals.
- To measure what Honcho is built for, keeping an accurate model of a person as they change, add a purpose-built eval: scripted timelines with computed answer keys, questions tied to a date ("as of March?", "what was it before?"), and separate scores for current state, stale answers, unnecessary "which is correct?" replies, and answers given where it should abstain. The outline is in [`report/critique.md`](report/critique.md).

## Limitations / not verified

- **Which runs produced some of the page's numbers** (BEAM 500K/1M/10M ability scores, the LoCoMo baseline, the Gemini per-type baseline). Settling it needs the files behind them or the page's history. archive.org has a capture of the page from 2026-11-30, but I couldn't download captures or list earlier ones from my environment.
- **Whether the published BEAM baseline run actually truncated.** The committed code says it would; the result file doesn't record it; the run's console log would settle it.
- **How much of the gap in the six long BEAM conversations is truncation and how much is their length.** Needs a rerun with a model whose context fits them.
- **How much the benchmark-format examples in the prompt contribute.** Needs a rerun without them.
- **How much the missing dates cost Honcho on BEAM.** Needs a rerun that passes them.
- **Which model judged the BEAM runs** and wrote the instruction-following answers. Not recorded in the result files; the code's default is Claude Sonnet 4.5.
- **Run-to-run variance.** Each configuration was run once, so the intervals here cover question sampling only.
- **Where the blog's 83.9% LoCoMo baseline comes from.**
- **Manual judgments.** The agreement check on 150 sampled judge decisions and the labels for 52 BEAM answers are one reviewer's reading. Both are files in `notes/`, with reasons.
- **No reruns.** No paid model calls were made, so everything comes from published files. [`report/audit.md`](report/audit.md) lists the reruns that would settle the open questions, with rough costs.

## Sources

This repository holds no copies of Plastic Labs' pages; `reproduce.sh` downloads them. [`notes/web_sources.tsv`](notes/web_sources.tsv) records the sha256 fingerprint of each version the audit read (2026-12-01), and `scripts/check_pages.py` compares new downloads against it. The archive.org captures below are the closest ones the Wayback Machine reported on 2026-12-04. They weren't compared with the audited versions, and the blog captures are older than the audit.

| Page | Live | archive.org |
| --- | --- | --- |
| Evals page | [honcho.dev/evals](https://honcho.dev/evals/) | [2026-11-30](https://web.archive.org/web/20261130081256/https://honcho.dev/evals/) |
| Evals page data (JavaScript bundle) | [index-CSttycoG.js](https://honcho.dev/evals/assets/index-CSttycoG.js) | [2026-11-30](https://web.archive.org/web/20261130081256/https://honcho.dev/evals/assets/index-CSttycoG.js) |
| Homepage | [honcho.dev](https://honcho.dev/) | [2026-12-03](https://web.archive.org/web/20261203192253/https://honcho.dev/) |
| Blog: Benchmarking Honcho | [post](https://blog.plasticlabs.ai/research/Benchmarking-Honcho), [plain text](https://blog.plasticlabs.ai/research/Benchmarking-Honcho/llms.txt) | [2026-05-05](https://web.archive.org/web/20260505214155/https://blog.plasticlabs.ai/research/Benchmarking-Honcho), [plain text 2026-02-16](https://web.archive.org/web/20260216150610/https://blog.plasticlabs.ai/research/Benchmarking-Honcho/llms.txt) |
| Blog: Introducing Neuromancer XR | [post](https://blog.plasticlabs.ai/research/Introducing-Neuromancer-XR), [plain text](https://blog.plasticlabs.ai/research/Introducing-Neuromancer-XR/llms.txt) | [2026-04-25](https://web.archive.org/web/20260425095043/https://blog.plasticlabs.ai/research/Introducing-Neuromancer-XR), [plain text 2026-04-14](https://web.archive.org/web/20260414031644/https://blog.plasticlabs.ai/research/Introducing-Neuromancer-XR/llms.txt) |

Paths in the reports such as `sources/web/...` refer to these downloads. Paths such as `tests/bench/...` and `src/...` are inside the Honcho repository at the benchmark commit (`sources/honcho_a1d689b/`).

## Repository layout

- `reproduce.sh`: the one command.
- `report/critique.md`: one-page summary. `report/audit.md`: full report.
- `scripts/`: the analysis scripts.
- `notes/`: generated outputs (`outputs/`, `inventory.md`), the two sets of manual judgments, the page manifest, and fingerprints of every expected output.

Corrections are welcome; please open an issue.

Built with AI coding agents; every number is reproduced by the scripts.

## License

The scripts in `scripts/` and `reproduce.sh` are released under the MIT License (see [`LICENSE`](LICENSE)).
