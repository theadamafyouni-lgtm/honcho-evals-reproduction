#!/bin/sh
# Fetch everything the audit scripts read, into ./sources/ (run from the audit root).
#
#   sh scripts/fetch_sources.sh
#
# Web pages are downloaded live (files already present are kept). The repository holds no copies of
# them; scripts/check_pages.py compares each download with the version the audit read
# (fingerprints in notes/web_sources.tsv). Repositories are checked out at the commits the audit
# used. Nothing fetched here is executed.
set -eu

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$ROOT/sources"
WEB="$SRC/web"
mkdir -p "$WEB"
cd "$ROOT"

get() {  # get <url> <file>: download unless the file is already there
    if [ -s "$2" ]; then echo "keep   ${2#$ROOT/}"; else echo "fetch  $1"; curl -sS -L --max-time 120 -o "$2" "$1"; fi
}

clone() {  # clone <url> <dir> <commit> [extra git-clone args]
    url="$1"; dir="$2"; commit="$3"; shift 3
    if [ ! -d "$dir/.git" ]; then git clone -q "$@" "$url" "$dir"; fi
    git -C "$dir" checkout -q "$commit"
    echo "ready  ${dir#$ROOT/} @ $(git -C "$dir" rev-parse --short HEAD)"
}

# ---- Plastic Labs pages (live; compared with the audited versions by scripts/check_pages.py) ----
get "https://honcho.dev/evals/"                                               "$WEB/honcho.dev_evals.html"
BUNDLE="$(grep -o 'assets/index-[A-Za-z0-9_-]*\.js' "$WEB/honcho.dev_evals.html" | head -1)"
get "https://honcho.dev/evals/$BUNDLE"                                        "$WEB/evals_assets_index.js"
get "https://honcho.dev/"                                                     "$WEB/honcho.dev.html"
get "https://blog.plasticlabs.ai/research/Benchmarking-Honcho"                "$WEB/blog.plasticlabs.ai_research_Benchmarking-Honcho.html"
get "https://blog.plasticlabs.ai/research/Benchmarking-Honcho/llms.txt"       "$WEB/Benchmarking-Honcho.llms.md"
get "https://blog.plasticlabs.ai/research/Introducing-Neuromancer-XR"         "$WEB/blog.plasticlabs.ai_research_Introducing-Neuromancer-XR.html"
get "https://blog.plasticlabs.ai/research/Introducing-Neuromancer-XR/llms.txt" "$WEB/Introducing-Neuromancer-XR.llms.md"

# ---- Third-party pages ----
get "https://arxiv.org/html/2510.27246v1"                                     "$WEB/arxiv_2510.27246v1.html"   # BEAM paper
get "https://arxiv.org/html/2504.19413v1"                                     "$WEB/arxiv_2504.19413v1.html"   # Mem0 paper
get "https://arxiv.org/html/2501.13956v1"                                     "$WEB/arxiv_2501.13956v1.html"   # Zep paper
get "https://arxiv.org/html/2402.17753v1"                                     "$WEB/arxiv_2402.17753v1.html"   # LoCoMo paper
get "https://techsy.io/en/blog/honcho-memory-review"                          "$WEB/techsy_honcho-memory-review.html"

# Text extracts used for line-numbered citations and table parsing (needs: pip install beautifulsoup4 lxml)
for pair in "honcho.dev_evals" "honcho.dev" "blog.plasticlabs.ai_research_Benchmarking-Honcho" \
            "blog.plasticlabs.ai_research_Introducing-Neuromancer-XR" "arxiv_2510.27246v1" "arxiv_2504.19413v1" \
            "arxiv_2501.13956v1" "arxiv_2402.17753v1" "techsy_honcho-memory-review"; do
    [ -s "$WEB/$pair.txt" ] || python3 -I scripts/html_to_text.py "$WEB/$pair.html" "$WEB/$pair.txt"
done

# ---- Repositories, at the commits the audit used ----
clone https://github.com/plastic-labs/honcho-benchmarks "$SRC/honcho-benchmarks"    20c497bff02ff8737268be6d91c197767dc7bac0
clone https://github.com/snap-research/locomo           "$SRC/locomo_dataset"       3eb6f2c585f5e1699204e3c3bdf7adc5c28cb376
clone https://github.com/xiaowu0162/LongMemEval         "$SRC/longmemeval_official" 9e0b455f4ef0e2ab8f2e582289761153549043fc

# Honcho: full history (scripts 08 and 09 read git metadata), plus the benchmark commit, which is
# not on main and is only reachable through pull-request refs.
if [ ! -d "$SRC/honcho/.git" ]; then git clone -q https://github.com/plastic-labs/honcho "$SRC/honcho"; fi
git -C "$SRC/honcho" fetch -q origin '+refs/pull/*/head:refs/remotes/pr/*'
[ -d "$SRC/honcho_a1d689b" ] || git -C "$SRC/honcho" worktree add -q --detach "$SRC/honcho_a1d689b" a1d689bdbb0e3d7786710625e7130e3db37f6108
# The scripts read `main` as it was when the audit ran (HONCHO_MAIN in scripts/common.py), so later commits do not change their output.
AUDIT_MAIN=c505a2491d1aa6a6207a4517041f09e71eb07cd6
git -C "$SRC/honcho" cat-file -e "$AUDIT_MAIN^{commit}" || echo "WARNING: audited commit $AUDIT_MAIN is not in this clone (history rewritten upstream?)"
echo "ready  sources/honcho (main is now $(git -C "$SRC/honcho" rev-parse --short origin/main); the audit pins c505a2491) and sources/honcho_a1d689b"

# BEAM: the repository holds the dataset. A sparse checkout of the code, the conversations and the
# probing questions is about 1.3 GB instead of 4.2 GB. Do not load the .pickle files it also contains.
if [ ! -d "$SRC/beam_official/.git" ]; then
    git clone -q --filter=blob:none --no-checkout https://github.com/mohammadtavakoli78/BEAM "$SRC/beam_official"
    git -C "$SRC/beam_official" sparse-checkout set --no-cone '/src/' 'chat.json' 'probing_questions.json' '/README.md'
fi
git -C "$SRC/beam_official" checkout -q b2da22eac88bb0874c64665f13457eb99835774a
echo "ready  sources/beam_official @ $(git -C "$SRC/beam_official" rev-parse --short HEAD)"

# Competitor material used by script 10.
if [ ! -d "$SRC/zep_papers/.git" ]; then
    git clone -q --filter=blob:none --sparse https://github.com/getzep/zep-papers "$SRC/zep_papers"
    git -C "$SRC/zep_papers" sparse-checkout set kg_architecture_agent_memory/locomo_eval
fi
git -C "$SRC/zep_papers" checkout -q 4b7f26cc76cca20743314ba9acb8c2cb6adc42f6
echo "ready  sources/zep_papers @ $(git -C "$SRC/zep_papers" rev-parse --short HEAD)"
if [ ! -d "$SRC/mem0_official/.git" ]; then
    git clone -q --filter=blob:none --sparse https://github.com/mem0ai/mem0 "$SRC/mem0_official"
fi
git -C "$SRC/mem0_official" checkout -q cae3d8cda89437863e047a311688d7f44cceef60
echo "ready  sources/mem0_official @ $(git -C "$SRC/mem0_official" rev-parse --short HEAD)"

echo "done fetching. Next: python3 -I scripts/check_pages.py, then sh scripts/run_all.sh (or run sh reproduce.sh, which does all of it)"
