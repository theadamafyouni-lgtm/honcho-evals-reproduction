# Scripts

Every number in `report/audit.md` and `report/critique.md` comes from one of these scripts, run on public files. Nothing here calls a model or an API. Nothing from the cloned repositories is executed; their files are read as data.

## Quick start

From the repository root (the folder that contains `reproduce.sh`):

```sh
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt   # once
sh reproduce.sh
```

`reproduce.sh` runs the steps below in order. You can also run them one at a time:

```sh
sh scripts/fetch_sources.sh                 # a few minutes, ~1.7 GB: pages live, repositories at the audited commits
python3 -I scripts/check_pages.py           # is each Plastic Labs page the version the audit read?
sh scripts/run_all.sh                       # ~2 minutes: rewrites notes/outputs/*.md, notes/inventory.md and the samples
python3 -I scripts/check_outputs.py         # is every regenerated file identical to the published one?
```

Tested with Python 3.13 on Linux, in an empty folder, with byte-identical outputs. Needs git and curl.

Python is run as `python3 -I` (isolated mode) so it never imports a module from the working directory or from the downloaded folders. Each script also accepts `--root PATH` if you run it from somewhere else.

## What is in the repository and what is downloaded

| In the repository | Downloaded by `fetch_sources.sh` into `sources/` |
| --- | --- |
| `notes/`: script outputs, the inventory, the manual labels and verdicts, the page manifest (`web_sources.tsv`) and two check logs (`checks/`) | Plastic Labs' pages (evals page, its JavaScript bundle, homepage, the two blog posts), live |
| `scripts/`, `report/` | The four arXiv papers (BEAM, LoCoMo, Mem0, Zep) and the third-party review |
| | `sources/honcho` (full history) and `sources/honcho_a1d689b` (worktree at the benchmark commit) |
| | `sources/honcho-benchmarks`, `sources/locomo_dataset`, `sources/longmemeval_official`, `sources/beam_official` (sparse, 1.3 GB), `sources/zep_papers`, `sources/mem0_official` |

The repository holds no copies of Plastic Labs' pages. `notes/web_sources.tsv` records the sha256 fingerprint of each page version the audit read, with its live URL and an archive.org capture. `check_pages.py` compares the fresh downloads with those fingerprints. If a page has changed since 2026-12-01, the scripts still run, but numbers read from that page, and line numbers the report cites in it, may differ.

The commits are pinned in `fetch_sources.sh` and listed in `notes/inventory.md`. "Today" in outputs `08`, `09` and the inventory means Honcho's `main` at `c505a2491` (2026-11-30), the tip when the audit ran. The scripts read that commit and ignore later tags, so the outputs do not change as Honcho moves on. To audit a later state, change `HONCHO_MAIN` and `HONCHO_MAIN_DATE` in `common.py`.

Do not load the `.pickle` files in the BEAM repository. The sparse checkout does not fetch them.

## Scripts

| Script | What it does | Output | Needs |
| --- | --- | --- | --- |
| `common.py` | File names, loaders, bootstrap, Wilson interval, exact McNemar test | (imported) | |
| `00_extract_published.py` | Reads the numbers the evals page shows from its JavaScript bundle | `notes/published_numbers.json` | `sources/web/evals_assets_index.js` |
| `01_reproduce_headline.py` | Published vs recomputed for every headline and per-category number; the page's own consistency | `notes/outputs/01_reproduce.md` | result files |
| `02_like_for_like.py` | Question sets, matched LoCoMo gap, captions, transcript-in-prompt, LoCoMo category contents checked against the LoCoMo paper, LongMem M vs S, BEAM baseline truncation and what the scores show about it, instruction-following path, missing baselines | `02_like_for_like.md` | result files, LoCoMo and BEAM datasets, LoCoMo paper text, `tiktoken` |
| `03_bootstrap_ci.py` | 95% intervals (10,000 resamples, seed 20261201), by question and by conversation; paired gaps | `03_bootstrap.md` | result files |
| `04_judge_sample.py` | Draws the seeded samples of 50 judged items per benchmark for manual review | `notes/judge_review/*_sample.{json,md}` | result files, LoCoMo dataset |
| `04b_judge_agreement.py` | Judge models, settings and prompt fidelity; agreement with my manual verdicts; whole-run screens | `04_judge_audit.md` | harness, official LongMemEval and BEAM code, `notes/judge_review/*_verdicts.json` |
| `05_beam_scoring.py` | BEAM score distributions, the event-ordering default, nugget arithmetic, full-credit-only rescoring, the BEAM paper's table | `05_beam_scoring.md` | result files, BEAM paper text |
| `06_beam_weak_abilities.py` | Abstention and knowledge update at 100K: labels, checks of answer keys against the conversations, judge consistency, missing dates | `06_beam_weak_abilities.md` | result files, BEAM dataset, harness, `notes/beam_failure_modes.json` |
| `07_token_claims.py` | Token, cost and speed claims against the stats files (`--beam-sizes` tokenises every BEAM size) | `07_token_claims.md` | result and stats files, BEAM dataset, `tiktoken` |
| `08_config_and_freshness.py` | Settings recorded in each run, timeline of runs vs commits, what ships today, file oddities | `08_config_freshness.md` | result files, `sources/honcho` git history |
| `09_leakage_checks.py` | Overlap between the product prompt and BEAM test items, when each passage entered and in which releases it shipped, harness branches on test labels | `09_leakage.md` | harness, `sources/honcho` git history, BEAM repository |
| `10_competitor_numbers.py` | Where the page's Mem0 and Zep numbers come from and which LoCoMo category each bar was computed on | `10_competitor_numbers.md` | Zep's grades, Mem0 and Zep papers, LoCoMo dataset |
| `11_inventory.py` | Sources, every raw file with hash, and each published number mapped to its file with a verdict | `notes/inventory.md` | everything above |
| `html_to_text.py`, `json_schema.py` | Helpers: page to text (for arXiv pages it keeps the paper only, so line numbers do not change between downloads); outline of a JSON file | | `beautifulsoup4`, `lxml` |
| `check_pages.py` | Compares the downloaded Plastic Labs pages with the audited versions | (prints) | `notes/web_sources.tsv` |
| `check_outputs.py` | Compares every file under `notes/` with `notes/EXPECTED_OUTPUTS.sha256` | (prints) | |
| `fetch_sources.sh`, `run_all.sh` | Fetch inputs; run every analysis script | | git, curl |

## The two manual inputs

Two things in this audit are human judgments, kept as files so they can be checked and changed:

- `notes/judge_review/{longmem_s,locomo,beam_100K}_verdicts.json`: my verdict on each of the 150 sampled judge decisions, with a reason wherever I disagree or the call is close. `04b` only counts them.
- `notes/beam_failure_modes.json`: a label for each of the 52 BEAM 100K abstention and knowledge-update answers that lost credit. Where a label says the benchmark's answer key is at fault, it carries the evidence (message ids and text), and `06` re-checks that evidence against the conversation every time it runs and stops if it does not hold. A label is a reading, not a measurement: the notes in that file say where a call is close.

`04_judge_sample.py` is deterministic: the same seed draws the same items, so the verdict files stay in step with the samples.

## Reading the outputs

The report cites outputs as `[01]` to `[10]`, sometimes with a section, for example `[02 §C2]`. Each output is a Markdown file of tables with the file and line of the code or data behind them. Intervals are 95% percentile bootstrap intervals; "by conversation" resamples whole conversations.
