#!/bin/sh
# Reproduce every number in this repository from public sources, in one command:
#
#   sh reproduce.sh
#
# 1. checks that Python 3 and the three packages in requirements.txt are installed;
# 2. downloads Plastic Labs' pages and the papers, and clones the repositories at the pinned commits
#    into ./sources/ (about 1.7 GB);
# 3. checks that the downloaded pages are the versions the audit read;
# 4. reruns every analysis script (about 2 minutes), rewriting the files in ./notes/;
# 5. checks that every regenerated file is identical to the published one.
#
# No model is called and no API key is needed. Nothing downloaded is executed: the scripts read it as data.
set -eu
cd "$(dirname "$0")"

if ! python3 -c "import tiktoken, bs4, lxml" 2>/dev/null; then
    echo "Missing Python packages. Install them first, for example:"
    echo "    python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

sh scripts/fetch_sources.sh
python3 -I scripts/check_pages.py
sh scripts/run_all.sh
python3 -I scripts/check_outputs.py
