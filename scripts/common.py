"""Shared helpers for the Honcho eval audit scripts.

Every script takes the location of the downloaded material on the command
line (defaults assume it is run from the audit root, i.e. the folder that
contains ./sources and ./scripts).  Nothing here imports or executes code
from the downloaded repositories; they are only read as data.

Run scripts with `python3 -I` (isolated mode) so that Python never imports a
module from the current directory or from the data folders.
"""
from __future__ import annotations

import json
import math
import os
import random
import re
from collections import defaultdict

# ----------------------------------------------------------------------------
# Locations (relative to the audit root).  Override with the AUDIT_ROOT
# environment variable or the --root flag handled in each script.
# ----------------------------------------------------------------------------
DEFAULT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

RESULT_DIR = "sources/honcho-benchmarks/a1d689b"
FILES = {
    # LongMemEval
    "longmem_s": "longmemeval_s_results_20251212_201328.json",
    "longmem_s_base": "longmemeval_s_baseline_results_20251212_181546.json",
    "longmem_s_stats": "longmemeval_s_stats_20251212_201328.json",
    "longmem_oracle": "longmemeval_oracle_results_20251212_180108.json",
    "longmem_oracle_base": "longmemeval_oracle_baseline_results_20251212_175827.json",
    "longmem_m": "longmemeval_m_results_20251217_153101.json",
    "longmem_s_gemini": "gemini-3-pro/longmemeval_results_20251217_131112.json",
    "longmem_s_gemini_base": "gemini-3-pro/longmemeval_s_baseline_results_20251217_153231.json",
    "longmem_oracle_gemini_base": "gemini-3-pro/longmemeval_oracle_baseline_results_20251217_122833.json",
    # LoCoMo
    "locomo": "locomo_results_20251215_175728.json",
    "locomo_base": "locomo_baseline_results_20251215_184837.json",
    "locomo_stats": "locomo_stats_20251215_175728.json",
    # BEAM
    "beam_100K": "beam_100K_20251215_151001.json",
    "beam_100K_base": "beam_baseline_100K_20251215_103440.json",
    "beam_100K_stats": "beam_100K_stats_20251215_151001.json",
    "beam_500K": "beam_500K_20251216_143054.json",
    "beam_500K_stats": "beam_500K_stats_20251216_143054.json",
    "beam_1M": "beam_1M_20251216_152717.json",
    "beam_1M_stats": "beam_1M_stats_20251216_152717.json",
    "beam_10M": "beam_10M_20251216_184546.json",
    "beam_10M_stats": "beam_10M_stats_20251216_184546.json",
}

BEAM_ABILITIES = [
    "abstention", "contradiction_resolution", "event_ordering",
    "information_extraction", "instruction_following", "knowledge_update",
    "multi_session_reasoning", "preference_following", "summarization",
    "temporal_reasoning",
]

# LoCoMo category ids.  HONCHO_LABELS is what tests/bench/locomo_common.py
# (CATEGORY_NAMES, lines 33-39 at commit a1d689b) uses.  OFFICIAL_LABELS is what
# the LoCoMo authors' code and paper imply (snap-research/locomo):
#   task_eval/evaluation.py lines 208-217  - id 1 is multi-hop, id 5 adversarial,
#                                            ids 2-4 are single-hop/temporal/open-domain
#   task_eval/hf_llm_utils.py lines 251-252 - id 2 is temporal (also gpt_utils.py 243-244)
#   task_eval/evaluation_stats.py line 98  - ids printed in the order 4, 1, 2, 3, 5, which
#                                            is the paper's column order (single-hop,
#                                            multi-hop, temporal, open-domain, adversarial)
# Script 02 (section A5) checks this against the data and the paper's question counts.
LOCOMO_HONCHO_LABELS = {1: "single_hop", 2: "multi_hop", 3: "temporal", 4: "commonsense", 5: "adversarial"}
LOCOMO_OFFICIAL_LABELS = {1: "multi-hop", 2: "temporal", 3: "open-domain", 4: "single-hop", 5: "adversarial"}


# The state of plastic-labs/honcho that this audit calls "today": the tip of `main` when the audit ran.
# Scripts 08, 09 and 11 read this commit, not whatever `main` points to when they are run, so their
# output stays the same as Honcho moves on.  To audit a later state, change these two lines.
HONCHO_MAIN = "c505a2491d1aa6a6207a4517041f09e71eb07cd6"
HONCHO_MAIN_DATE = "2026-11-30"   # its commit date; tags created after this day are left out


def honcho_tags(root):
    """Tags of sources/honcho created on or before HONCHO_MAIN_DATE, oldest first, as (name, 'YYYY-MM-DD')."""
    import subprocess
    out = subprocess.run(["git", "-C", os.path.join(root, "sources/honcho"), "for-each-ref", "--sort=creatordate",
                          "--format=%(refname:short) %(creatordate:short)", "refs/tags"],
                         capture_output=True, text=True, check=False).stdout
    tags = [tuple(line.split()) for line in out.strip().splitlines() if len(line.split()) == 2]
    return [(name, day) for name, day in tags if day <= HONCHO_MAIN_DATE]


def root_from_argv(argv):
    """Return the audit root: `--root PATH` if given, else $AUDIT_ROOT, else default."""
    if "--root" in argv:
        return os.path.abspath(argv[argv.index("--root") + 1])
    return os.path.abspath(os.environ.get("AUDIT_ROOT", DEFAULT_ROOT))


def result_path(root, key):
    return os.path.join(root, RESULT_DIR, FILES[key])


def load(root, key):
    with open(result_path(root, key), "r", encoding="utf-8") as fh:
        return json.load(fh)


# ----------------------------------------------------------------------------
# Flatteners: turn each result file into a list of per-question records.
# ----------------------------------------------------------------------------
def locomo_questions(data):
    """One record per LoCoMo question, tagged with its conversation id."""
    out = []
    for conv in data["detailed_results"]:
        for pos, q in enumerate(conv["question_results"]):
            rec = dict(q)
            rec["sample_id"] = conv["sample_id"]
            rec["pos"] = pos
            out.append(rec)
    return out


def locomo_matched_pairs(honcho, baseline):
    """Pair Honcho and baseline LoCoMo questions.

    The Honcho runner drops category 5 before numbering questions; the baseline
    keeps them.  After removing category 5 from the baseline the two lists are
    in the same order, which we assert on question text, category and gold
    answer for every pair.  Returns a list of (sample_id, honcho_q, baseline_q).
    """
    pairs = []
    for ch, cb in zip(honcho["detailed_results"], baseline["detailed_results"]):
        assert ch["sample_id"] == cb["sample_id"]
        bq = [q for q in cb["question_results"] if q["category"] != 5]
        assert len(bq) == len(ch["question_results"]), (ch["sample_id"], len(bq), len(ch["question_results"]))
        for qh, qb in zip(ch["question_results"], bq):
            assert qh["question"] == qb["question"], (qh["question"], qb["question"])
            assert qh["category"] == qb["category"]
            assert qh["expected_answer"] == qb["expected_answer"]
            pairs.append((ch["sample_id"], qh, qb))
    return pairs


def longmem_questions(data):
    return list(data["detailed_results"])


def beam_questions(data):
    """One record per BEAM question, tagged with conversation id and position."""
    out = []
    for conv in data["detailed_results"]:
        per_ability = defaultdict(int)
        for q in conv["question_results"]:
            rec = dict(q)
            rec["conversation_id"] = conv["conversation_id"]
            rec["idx_in_ability"] = per_ability[q["memory_ability"]]
            per_ability[q["memory_ability"]] += 1
            out.append(rec)
    return out


# ----------------------------------------------------------------------------
# Statistics
# ----------------------------------------------------------------------------
def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else float("nan")


def percentile(sorted_xs, p):
    """Linear-interpolated percentile of an already sorted list (p in 0..100)."""
    if not sorted_xs:
        return float("nan")
    k = (len(sorted_xs) - 1) * p / 100.0
    lo, hi = math.floor(k), math.ceil(k)
    if lo == hi:
        return sorted_xs[int(k)]
    return sorted_xs[lo] * (hi - k) + sorted_xs[hi] * (k - lo)


def bootstrap_ci(values, n_boot=10000, seed=0, stat=mean):
    """Percentile bootstrap CI for `stat` over i.i.d. resampling of `values`."""
    rng = random.Random(seed)
    n = len(values)
    stats = []
    for _ in range(n_boot):
        stats.append(stat([values[rng.randrange(n)] for _ in range(n)]))
    stats.sort()
    return percentile(stats, 2.5), percentile(stats, 97.5)


def cluster_bootstrap_ci(clusters, n_boot=10000, seed=0, stat="micro"):
    """Bootstrap that resamples whole clusters (e.g. conversations).

    `clusters` is a list of lists of per-question values.  stat="micro" pools
    all questions in the resampled clusters; stat="macro" averages the
    per-cluster means (how Honcho's runner computes its LoCoMo headline).
    """
    rng = random.Random(seed)
    k = len(clusters)
    stats = []
    for _ in range(n_boot):
        pick = [clusters[rng.randrange(k)] for _ in range(k)]
        if stat == "micro":
            tot = sum(sum(c) for c in pick)
            n = sum(len(c) for c in pick)
            stats.append(tot / n)
        else:
            stats.append(mean(mean(c) for c in pick))
    stats.sort()
    return percentile(stats, 2.5), percentile(stats, 97.5)


def wilson_ci(k, n, z=1.959963984540054):
    """Wilson score interval for a binomial proportion."""
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return centre - half, centre + half


def mcnemar_exact(b, c):
    """Two-sided exact McNemar p-value for discordant counts b and c."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(0, k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def pct(x, digits=1):
    return f"{100 * x:.{digits}f}%"


def fmt_ci(ci, digits=1, scale=100):
    return f"[{scale * ci[0]:.{digits}f}, {scale * ci[1]:.{digits}f}]"


def strip_ws(text, limit=None):
    text = re.sub(r"\s+", " ", str(text)).strip()
    if limit and len(text) > limit:
        return text[: limit - 1] + "…"
    return text
