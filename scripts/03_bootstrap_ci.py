#!/usr/bin/env python3
"""Noise analysis: bootstrap 95% confidence intervals for every headline
number and for every Honcho-vs-baseline gap.

Each published number comes from exactly one run (one result file), so the only
uncertainty that can be estimated from the published data is *question
sampling* error.  Run-to-run variation (model and judge non-determinism) is not
measurable from one run and comes on top of the intervals below.

Resampling units:
  - questions (i.i.d. bootstrap), and
  - conversations (cluster bootstrap) for LoCoMo and BEAM, where many questions
    share one conversation and are therefore correlated.
Gaps are bootstrapped on paired per-question differences.

Usage:
    python3 -I scripts/03_bootstrap_ci.py [--root AUDIT_ROOT] [--boot 10000]
"""
import math
import os
import random
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (BEAM_ABILITIES, beam_questions, bootstrap_ci, cluster_bootstrap_ci, load,  # noqa: E402
                    locomo_matched_pairs, longmem_questions, mean, percentile, root_from_argv, wilson_ci)

SEED = 20261201


def row(*cells):
    print("| " + " | ".join(str(c) for c in cells) + " |")


def ci_str(ci, scale=100, digits=1):
    return f"[{scale * ci[0]:.{digits}f}, {scale * ci[1]:.{digits}f}]"


def unpaired_diff_ci(a, b, n_boot, seed, cluster_a=None, cluster_b=None):
    """Bootstrap CI for mean(a) - mean(b) with independent resampling of each sample.

    If cluster lists are given (list of lists), whole clusters are resampled.
    """
    rng = random.Random(seed)
    stats = []
    for _ in range(n_boot):
        if cluster_a is not None:
            pa = [cluster_a[rng.randrange(len(cluster_a))] for _ in cluster_a]
            pb = [cluster_b[rng.randrange(len(cluster_b))] for _ in cluster_b]
            ma = sum(sum(c) for c in pa) / sum(len(c) for c in pa)
            mb = sum(sum(c) for c in pb) / sum(len(c) for c in pb)
        else:
            ma = mean(a[rng.randrange(len(a))] for _ in a)
            mb = mean(b[rng.randrange(len(b))] for _ in b)
        stats.append(ma - mb)
    stats.sort()
    return percentile(stats, 2.5), percentile(stats, 97.5)


def main():
    root = root_from_argv(sys.argv)
    n_boot = int(sys.argv[sys.argv.index("--boot") + 1]) if "--boot" in sys.argv else 10000
    print("# 03 — Bootstrap confidence intervals\n")
    print(f"{n_boot:,} bootstrap resamples, seed {SEED}, percentile method. All intervals are 95%.\n")
    print("**Single runs.** Every headline number is backed by exactly one result file in `honcho-benchmarks/a1d689b/` "
          "(one Honcho run and at most one baseline run per benchmark). The intervals below cover question-sampling noise only.\n")

    # ---------------------------------------------------------------- LongMem
    print("## LongMemEval\n")
    row("Quantity", "Estimate", "95% CI (bootstrap over questions)", "Wilson 95% CI", "n")
    row("---", "---", "---", "---", "---")
    lm = {k: {q["question_id"]: float(q["passed"]) for q in longmem_questions(load(root, k))} for k in
          ("longmem_s", "longmem_s_base", "longmem_oracle", "longmem_oracle_base", "longmem_s_gemini", "longmem_s_gemini_base", "longmem_m")}
    names = {"longmem_s": "S — Honcho (Haiku)", "longmem_s_base": "S — Haiku alone", "longmem_oracle": "Oracle — Honcho",
             "longmem_oracle_base": "Oracle — Haiku alone", "longmem_s_gemini": "S — Honcho (Gemini 3 Pro)",
             "longmem_s_gemini_base": "S — Gemini 3 Pro alone", "longmem_m": "M — Honcho (98 q)"}
    for k, nm in names.items():
        v = list(lm[k].values())
        row(nm, f"{100 * mean(v):.1f}", ci_str(bootstrap_ci(v, n_boot, SEED)), ci_str(wilson_ci(int(sum(v)), len(v))), len(v))

    def paired(a, b, label):
        ids = sorted(set(lm[a]) & set(lm[b]))
        d = [lm[a][i] - lm[b][i] for i in ids]
        row(label, f"{100 * mean(d):+.1f}", ci_str(bootstrap_ci(d, n_boot, SEED)), "—", len(d))

    print()
    row("Paired gap (same question IDs)", "Estimate (points)", "95% CI", "", "n")
    row("---", "---", "---", "---", "---")
    paired("longmem_s", "longmem_s_base", "S: Honcho − Haiku alone")
    paired("longmem_oracle", "longmem_oracle_base", "Oracle: Honcho − Haiku alone")
    paired("longmem_s_gemini", "longmem_s_gemini_base", "S: Honcho(Gemini 3 Pro) − Gemini 3 Pro alone")
    paired("longmem_s", "longmem_oracle", "Honcho S − Honcho Oracle (\"almost no drop-off\")")
    paired("longmem_m", "longmem_s", "Honcho M − Honcho S on the same 98 IDs")
    print("\nPer question type, LongMem S (Honcho, bootstrap over questions):\n")
    row("Type", "n", "Honcho", "95% CI", "Haiku alone", "95% CI")
    row("---", "---", "---", "---", "---", "---")
    s_all = longmem_questions(load(root, "longmem_s"))
    sb_all = {q["question_id"]: q for q in longmem_questions(load(root, "longmem_s_base"))}
    for t in sorted({q["question_type"] for q in s_all}):
        hv = [float(q["passed"]) for q in s_all if q["question_type"] == t]
        bv = [float(sb_all[q["question_id"]]["passed"]) for q in s_all if q["question_type"] == t]
        row(t, len(hv), f"{100 * mean(hv):.1f}", ci_str(bootstrap_ci(hv, n_boot, SEED)), f"{100 * mean(bv):.1f}", ci_str(bootstrap_ci(bv, n_boot, SEED)))

    # ---------------------------------------------------------------- LoCoMo
    print("\n## LoCoMo (1,540 matched questions, 10 conversations)\n")
    h, b = load(root, "locomo"), load(root, "locomo_base")
    pairs = locomo_matched_pairs(h, b)
    by_conv_h, by_conv_b, by_conv_d = defaultdict(list), defaultdict(list), defaultdict(list)
    for sid, qh, qb in pairs:
        by_conv_h[sid].append(float(qh["passed"]))
        by_conv_b[sid].append(float(qb["passed"]))
        by_conv_d[sid].append(float(qh["passed"]) - float(qb["passed"]))
    hv = [x for c in by_conv_h.values() for x in c]
    bv = [x for c in by_conv_b.values() for x in c]
    dv = [x for c in by_conv_d.values() for x in c]
    ch, cb, cd = list(by_conv_h.values()), list(by_conv_b.values()), list(by_conv_d.values())
    row("Quantity", "Estimate", "CI, resampling questions", "CI, resampling conversations")
    row("---", "---", "---", "---")
    row("Honcho, pooled", f"{100 * mean(hv):.2f}", ci_str(bootstrap_ci(hv, n_boot, SEED), digits=2), ci_str(cluster_bootstrap_ci(ch, n_boot, SEED, "micro"), digits=2))
    row("Honcho, per-conversation mean (the published 89.9)", f"{100 * mean(mean(c) for c in ch):.2f}", "—",
        ci_str(cluster_bootstrap_ci(ch, n_boot, SEED, "macro"), digits=2))
    row("Haiku alone, pooled (same 1,540)", f"{100 * mean(bv):.2f}", ci_str(bootstrap_ci(bv, n_boot, SEED), digits=2),
        ci_str(cluster_bootstrap_ci(cb, n_boot, SEED, "micro"), digits=2))
    row("Haiku alone, per-conversation mean (same 1,540)", f"{100 * mean(mean(c) for c in cb):.2f}", "—",
        ci_str(cluster_bootstrap_ci(cb, n_boot, SEED, "macro"), digits=2))
    row("Gap Honcho − Haiku, pooled (paired)", f"{100 * mean(dv):+.2f}", ci_str(bootstrap_ci(dv, n_boot, SEED), digits=2),
        ci_str(cluster_bootstrap_ci(cd, n_boot, SEED, "micro"), digits=2))
    row("Gap, per-conversation mean (paired)", f"{100 * mean(mean(c) for c in cd):+.2f}", "—", ci_str(cluster_bootstrap_ci(cd, n_boot, SEED, "macro"), digits=2))
    per_conv = sorted(100 * mean(c) for c in ch)
    print(f"\nPer-conversation Honcho accuracy ranges from {per_conv[0]:.1f}% to {per_conv[-1]:.1f}% "
          f"(SD {100 * math.sqrt(sum((mean(c) - mean(mean(x) for x in ch)) ** 2 for c in ch) / (len(ch) - 1)):.1f} points across 10 conversations).\n")

    print("### Is 86.9% → 89.9% distinguishable from noise?\n")
    ci_q = bootstrap_ci(hv, n_boot, SEED)
    ci_c = cluster_bootstrap_ci(ch, n_boot, SEED, "macro")
    p_old, n_old = 0.869, 1540
    p_new = mean(mean(c) for c in ch)
    se = math.sqrt(p_old * (1 - p_old) / n_old + mean(hv) * (1 - mean(hv)) / len(hv))
    print(f"- The 86.9% run has no published per-question file, so no paired test is possible.")
    print(f"- New run, per-conversation mean {100 * p_new:.2f}%: conversation-level 95% CI {ci_str(ci_c, digits=2)}; "
          f"question-level CI of the pooled score {ci_str(ci_q, digits=2)}. 86.9 is "
          f"{'inside' if ci_c[0] <= 0.869 <= ci_c[1] else 'outside'} the conversation-level interval and "
          f"{'inside' if ci_q[0] <= 0.869 <= ci_q[1] else 'outside'} the question-level one.")
    print(f"- If the old run is assumed to be an independent sample of {n_old} questions at 86.9% (an assumption — its n is not published here), "
          f"the difference has a standard error of {100 * se:.2f} points, i.e. z = {(p_new - p_old) / se:.2f}. "
          "That ignores correlation within the 10 conversations, run-to-run variation, and every pipeline change between the two posts "
          "(deriver model, transcript injection, image captions).\n")

    # ---------------------------------------------------------------- BEAM
    print("## BEAM\n")
    beam = {s: beam_questions(load(root, f"beam_{s}")) for s in ("100K", "500K", "1M", "10M")}
    base = beam_questions(load(root, "beam_100K_base"))

    def clusters(qs, keep=lambda q: True):
        d = defaultdict(list)
        for q in qs:
            if keep(q):
                d[q["conversation_id"]].append(q["score"])
        return list(d.values())

    row("Run", "Score", "CI, resampling questions", "CI, resampling conversations", "Questions / conversations")
    row("---", "---", "---", "---", "---")
    for s, qs in beam.items():
        v = [q["score"] for q in qs]
        cl = clusters(qs)
        row(f"Honcho {s}", f"{mean(v):.3f}", ci_str(bootstrap_ci(v, n_boot, SEED), 1, 3), ci_str(cluster_bootstrap_ci(cl, n_boot, SEED), 1, 3), f"{len(v)} / {len(cl)}")
    v = [q["score"] for q in base]
    row("Haiku alone 100K", f"{mean(v):.3f}", ci_str(bootstrap_ci(v, n_boot, SEED), 1, 3), ci_str(cluster_bootstrap_ci(clusters(base), n_boot, SEED), 1, 3),
        f"{len(v)} / {len(clusters(base))}")

    key = lambda q: (q["conversation_id"], q["memory_ability"], q["question"])  # noqa: E731
    bmap = {key(q): q for q in base}
    print("\n### 100K: Honcho − Haiku alone (paired by question)\n")
    row("Subset", "n", "Gap (points)", "CI, resampling questions", "CI, resampling conversations")
    row("---", "---", "---", "---", "---")
    trunc = {"10", "11", "12", "18", "19", "20"}  # derived in 02_like_for_like.py section C2
    subsets = [
        ("all 400 questions (published comparison)", lambda q: True),
        ("14 conversations where the baseline was not truncated", lambda q: q["conversation_id"] not in trunc),
        ("6 conversations where the baseline was truncated", lambda q: q["conversation_id"] in trunc),
        ("untruncated, excluding contradiction_resolution and instruction_following",
         lambda q: q["conversation_id"] not in trunc and q["memory_ability"] not in ("contradiction_resolution", "instruction_following")),
    ]
    for name, keep in subsets:
        dq = defaultdict(list)
        for q in beam["100K"]:
            if keep(q):
                dq[q["conversation_id"]].append(q["score"] - bmap[key(q)]["score"])
        d = [x for c in dq.values() for x in c]
        row(name, len(d), f"{100 * mean(d):+.1f}", ci_str(bootstrap_ci(d, n_boot, SEED), 100, 1), ci_str(cluster_bootstrap_ci(list(dq.values()), n_boot, SEED), 100, 1))

    print("\n### 100K per ability (40 questions each; paired gap, resampling questions)\n")
    row("Ability", "Honcho", "95% CI", "Haiku alone", "95% CI", "Gap (points)", "95% CI of gap", "Gap CI excludes 0?")
    row("---", "---", "---", "---", "---", "---", "---", "---")
    for ab in BEAM_ABILITIES:
        hq = [q for q in beam["100K"] if q["memory_ability"] == ab]
        hv_ = [q["score"] for q in hq]
        bv_ = [bmap[key(q)]["score"] for q in hq]
        d = [x - y for x, y in zip(hv_, bv_)]
        ci = bootstrap_ci(d, n_boot, SEED)
        row(ab, f"{100 * mean(hv_):.1f}", ci_str(bootstrap_ci(hv_, n_boot, SEED)), f"{100 * mean(bv_):.1f}", ci_str(bootstrap_ci(bv_, n_boot, SEED)),
            f"{100 * mean(d):+.1f}", ci_str(ci), "yes" if ci[0] > 0 or ci[1] < 0 else "no")

    print("\n### Across sizes (different conversations, so unpaired; resampling conversations)\n")
    row("Comparison", "Difference (points)", "95% CI", "CI excludes 0?")
    row("---", "---", "---", "---")
    for a, b_ in (("500K", "100K"), ("1M", "100K"), ("1M", "500K"), ("10M", "1M"), ("10M", "100K")):
        va, vb = [q["score"] for q in beam[a]], [q["score"] for q in beam[b_]]
        ci = unpaired_diff_ci(va, vb, n_boot, SEED, clusters(beam[a]), clusters(beam[b_]))
        row(f"Honcho {a} − Honcho {b_}", f"{100 * (mean(va) - mean(vb)):+.1f}", ci_str(ci), "yes" if ci[0] > 0 or ci[1] < 0 else "no")


if __name__ == "__main__":
    main()
