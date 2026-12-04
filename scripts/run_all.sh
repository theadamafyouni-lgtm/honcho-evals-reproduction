#!/bin/sh
# Regenerate every analysis output of the audit from the public files under ./sources.
#
#   sh scripts/run_all.sh            # from the audit root (the folder that holds ./sources and ./scripts)
#
# Nothing here calls a model or an API, and nothing from the cloned repositories is executed:
# the scripts read their files as data. Python runs in isolated mode (-I) so it never imports
# a module from the current directory or from the data folders.
set -eu

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$ROOT/notes/outputs"
PY="python3 -I"
mkdir -p "$OUT"
cd "$ROOT"

run() {  # run <script> <output file> [args...]
    script="$1"; out="$2"; shift 2
    echo "== $script -> ${out#$ROOT/}"
    $PY "scripts/$script" --root "$ROOT" "$@" > "$out"
}

# 0. Numbers shown on the evals page, read from its JavaScript bundle -> notes/published_numbers.json
echo "== 00_extract_published.py -> notes/published_numbers.json"
$PY scripts/00_extract_published.py --root "$ROOT" > /dev/null

run 01_reproduce_headline.py      "$OUT/01_reproduce.md"
run 02_like_for_like.py           "$OUT/02_like_for_like.md"
run 03_bootstrap_ci.py            "$OUT/03_bootstrap.md"

# 4. Judge audit. The first script redraws the seeded samples (deterministic); the second reads the
#    manual verdicts in notes/judge_review/*_verdicts.json and reports agreement.
echo "== 04_judge_sample.py -> notes/judge_review/*_sample.{json,md}"
$PY scripts/04_judge_sample.py --root "$ROOT" > /dev/null
run 04b_judge_agreement.py        "$OUT/04_judge_audit.md"

run 05_beam_scoring.py            "$OUT/05_beam_scoring.md"
run 06_beam_weak_abilities.py     "$OUT/06_beam_weak_abilities.md"   # needs notes/beam_failure_modes.json (manual labels)
run 07_token_claims.py            "$OUT/07_token_claims.md" --beam-sizes   # tokenises all BEAM sizes; a few minutes
run 08_config_and_freshness.py    "$OUT/08_config_freshness.md"
run 09_leakage_checks.py          "$OUT/09_leakage.md"
run 10_competitor_numbers.py      "$OUT/10_competitor_numbers.md"

echo "== 11_inventory.py -> notes/inventory.md"
$PY scripts/11_inventory.py --root "$ROOT" > "$ROOT/notes/inventory.md"

echo "done"
