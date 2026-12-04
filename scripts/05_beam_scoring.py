#!/usr/bin/env python3
"""BEAM scoring audit: what the per-question scores actually look like.

  1. Score distribution per ability (how often 0 / 0.5 / 1 / in-between).
  2. Event ordering: how many questions sit exactly on 0.5, and why
     (tests/bench/beam_common.py sets tau = 0 -> score 0.5 when fewer than two
     events can be aligned by substring matching).
  3. Does the per-question score equal the mean of its nugget scores?
     (The runner trusts the judge's own arithmetic: beam.py line 385.)
  4. What the averages hide: pass-rate at 0.5 vs full-credit rate, and the
     same data under "full credit only" scoring (int() truncation, which is
     what the official BEAM code did until its 2026-08-30 fix).

Usage:
    python3 -I scripts/05_beam_scoring.py [--root AUDIT_ROOT]
"""
import json
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import BEAM_ABILITIES, beam_questions, load, mean, root_from_argv  # noqa: E402

RUNS = [("Honcho 100K", "beam_100K"), ("Haiku alone 100K", "beam_100K_base"), ("Honcho 500K", "beam_500K"),
        ("Honcho 1M", "beam_1M"), ("Honcho 10M", "beam_10M")]


def row(*cells):
    print("| " + " | ".join(str(c) for c in cells) + " |")


def bucket(s):
    if s == 0:
        return "0"
    if s == 1:
        return "1"
    if abs(s - 0.5) < 1e-9:
        return "0.5"
    return "(0,0.5)" if s < 0.5 else "(0.5,1)"


BUCKETS = ["0", "(0,0.5)", "0.5", "(0.5,1)", "1"]


def nuggets(q):
    """Return the list of numeric nugget scores for a question, or None.

    The judge normally returns a list of {nugget_index, score, reasoning}; in a
    handful of records the list was stored as a JSON string, which is parsed
    here.  Anything else is treated as missing.
    """
    ns = q.get("nugget_scores")
    if isinstance(ns, str):
        try:
            ns = json.loads(ns)
        except Exception:
            return None
    if not isinstance(ns, list) or not ns:
        return None
    out = []
    for n in ns:
        if not isinstance(n, dict) or "score" not in n:
            return None
        out.append(float(n["score"]))
    return out


def main():
    root = root_from_argv(sys.argv)
    data = {name: beam_questions(load(root, key)) for name, key in RUNS}
    print("# 05 — BEAM scoring audit\n")

    # ------------------------------------------------------------ 1. distributions
    print("## 1. Score distribution per ability\n")
    print("Cells are counts of questions in each score bucket: `0 / (0,0.5) / 0.5 / (0.5,1) / 1`.\n")
    for name, qs in data.items():
        print(f"### {name} ({len(qs)} questions)\n")
        row("Ability", "n", "Mean", "0", "(0,0.5)", "exactly 0.5", "(0.5,1)", "1", "≥0.5 (\"pass\")", "=1 (\"ace\")")
        row("---", "---", "---", "---", "---", "---", "---", "---", "---", "---")
        for ab in BEAM_ABILITIES + ["ALL"]:
            sub = [q["score"] for q in qs if ab == "ALL" or q["memory_ability"] == ab]
            c = Counter(bucket(s) for s in sub)
            row(ab, len(sub), f"{mean(sub):.3f}", *[c.get(b, 0) for b in BUCKETS],
                f"{100 * mean(s >= 0.5 for s in sub):.0f}%", f"{100 * mean(s == 1 for s in sub):.0f}%")
        print()

    # ------------------------------------------------------------ 2. event ordering
    print("## 2. Event ordering sits on the 0.5 default\n")
    print("`beam_common.py:502-503,523`: with fewer than two aligned events `tau = 0.0`, and the score is `(tau + 1) / 2 = 0.5`. "
          "Alignment (`align_events`, lines 374-393) is plain substring matching between rubric phrases and extracted events.\n")
    row("Run", "Event-ordering questions", "Score exactly 0.5", "Share", "Other scores seen")
    row("---", "---", "---", "---", "---")
    for name, qs in data.items():
        eo = [q for q in qs if q["memory_ability"] == "event_ordering"]
        exact = [q for q in eo if abs(q["score"] - 0.5) < 1e-9]
        others = Counter(round(q["score"], 3) for q in eo if abs(q["score"] - 0.5) >= 1e-9)
        row(name, len(eo), len(exact), f"{100 * len(exact) / len(eo):.0f}%", dict(sorted(others.items())) or "—")
    eo_h = [q for q in data["Honcho 100K"] if q["memory_ability"] == "event_ordering"]
    reasons = Counter(q["reasoning"][:60] for q in eo_h)
    print("\nMost common judge `reasoning` strings for Honcho 100K event ordering:")
    for r, n in reasons.most_common(4):
        print(f"- {n}× `{r}…`")
    print("\nThe official BEAM code scores this ability differently (`src/evaluation/compute_metrics.py::event_ordering_score`: LLM-based alignment, "
          "Kendall tau-b over the union of reference and system items, so unmatched answers are penalised rather than set to 0.5).\n")

    # ------------------------------------------------------------ 3. nugget arithmetic
    print("## 3. Is each question's score the mean of its nugget scores?\n")
    row("Run", "Rubric-scored questions", "Score ≠ mean(nugget scores) by >0.01", "Mean score as published", "Mean score recomputed from nuggets", "Nugget count ≠ rubric length")
    row("---", "---", "---", "---", "---", "---")
    for name, qs in data.items():
        rub = [q for q in qs if q["memory_ability"] != "event_ordering" and nuggets(q)]
        diff = [q for q in rub if abs(q["score"] - mean(nuggets(q))) > 0.01]
        miscount = [q for q in rub if len(nuggets(q)) != len(q["rubric"])]
        row(name, len(rub), len(diff), f"{mean(q['score'] for q in rub):.4f}",
            f"{mean(mean(nuggets(q)) for q in rub):.4f}", len(miscount))
    nug_vals = Counter()
    unparsed = 0
    for qs in data.values():
        for q in qs:
            if q["memory_ability"] == "event_ordering":
                continue
            if nuggets(q) is None:
                unparsed += 1
                continue
            for s in nuggets(q):
                nug_vals[s] += 1
    print(f"\nNugget score values across all runs: {dict(sorted(nug_vals.items()))}; rubric-scored questions with no usable nugget list: {unparsed}.\n")

    # ------------------------------------------------------------ 4. what the averages hide
    print("## 4. Partial credit: how much of each score is 0.5s\n")
    print("\"Full credit only\" recomputes each rubric-scored question as mean(int(nugget score)) — partial 0.5s count as 0. "
          "That is the arithmetic in the official BEAM scoring code from its first release (2025-10-28, `evaluation.py`: `score += int(response['score'])`) "
          "until the fix on 2026-08-30 (commit b2da22e). Event ordering is left out of both columns because it is scored differently.\n")
    row("Run", "9 rubric abilities, as published (partial credit)", "Same data, full credit only", "Share of nuggets scored 0.5", "Share of nuggets scored 1")
    row("---", "---", "---", "---", "---")
    for name, qs in data.items():
        rub = [q for q in qs if q["memory_ability"] != "event_ordering" and nuggets(q)]
        nugs = [s for q in rub for s in nuggets(q)]
        strict = mean(mean(int(s) for s in nuggets(q)) for q in rub)
        row(name, f"{mean(mean(nuggets(q)) for q in rub):.3f}", f"{strict:.3f}",
            f"{100 * mean(abs(s - 0.5) < 1e-9 for s in nugs):.1f}%", f"{100 * mean(s == 1 for s in nugs):.1f}%")

    print("\n### Honcho vs Haiku alone at 100K: mean score vs how often each fully satisfies the rubric\n")
    key = lambda q: (q["conversation_id"], q["memory_ability"], q["question"])  # noqa: E731
    bmap = {key(q): q for q in data["Haiku alone 100K"]}
    row("Ability", "Honcho mean", "Haiku mean", "Honcho =1", "Haiku =1", "Honcho =0", "Haiku =0", "Honcho wins / ties / losses (per question)")
    row("---", "---", "---", "---", "---", "---", "---", "---")
    for ab in BEAM_ABILITIES:
        hq = [q for q in data["Honcho 100K"] if q["memory_ability"] == ab]
        bq = [bmap[key(q)] for q in hq]
        w = sum(1 for a, b in zip(hq, bq) if a["score"] > b["score"] + 1e-9)
        l_ = sum(1 for a, b in zip(hq, bq) if a["score"] < b["score"] - 1e-9)
        row(ab, f"{mean(q['score'] for q in hq):.3f}", f"{mean(q['score'] for q in bq):.3f}",
            sum(q["score"] == 1 for q in hq), sum(q["score"] == 1 for q in bq),
            sum(q["score"] == 0 for q in hq), sum(q["score"] == 0 for q in bq), f"{w} / {len(hq) - w - l_} / {l_}")

    # ------------------------------------------------------------ 5. the "step function" description
    print("\n## 5. \"Easy to pass with 0.5, hard to ace\": what the published scores show\n")
    print("The evals page and blog describe BEAM's judge as grading in a step function where 0.5 is relatively easy and 1.0 is quite difficult. "
          "Counts below exclude event ordering (its 0.5s are the alignment default, see section 2).\n")
    row("Run", "Rubric-scored questions", "Score exactly 1", "Score exactly 0.5", "Score exactly 0", "Other", "Nuggets scored 1 / 0.5 / 0")
    row("---", "---", "---", "---", "---", "---", "---")
    for name, qs in data.items():
        rub = [q for q in qs if q["memory_ability"] != "event_ordering"]
        n = len(rub)
        one = sum(q["score"] == 1 for q in rub)
        half = sum(abs(q["score"] - 0.5) < 1e-9 for q in rub)
        zero = sum(q["score"] == 0 for q in rub)
        nugs = [x for q in rub for x in (nuggets(q) or [])]
        row(name, n, f"{one} ({100 * one / n:.0f}%)", f"{half} ({100 * half / n:.0f}%)", f"{zero} ({100 * zero / n:.0f}%)",
            f"{n - one - half - zero} ({100 * (n - one - half - zero) / n:.0f}%)",
            f"{100 * mean(x == 1 for x in nugs):.0f}% / {100 * mean(abs(x - 0.5) < 1e-9 for x in nugs):.0f}% / {100 * mean(x == 0 for x in nugs):.0f}%")

    # ------------------------------------------------------------ 6. the BEAM paper's own table
    print("\n## 6. The blog's \"Top Score in Paper\" column vs the BEAM paper\n")
    paper_path = os.path.join(root, "sources/web/arxiv_2510.27246v1.txt")
    table = next((ln for ln in open(paper_path, encoding="utf-8") if ln.startswith("LengthMemory")), None)
    if table is None:
        print("Saved paper text not found or table not located; section skipped.")
        return
    import re
    abil = ["Abstention", "Contradiction Resolution", "Event Ordering", "Information Extraction", "Instruction Following", "Knowledge Update",
            "Multi-Hop Reasoning", "Preference Following", "Summarization", "Temporal Reasoning", "Average"]
    segs = re.split(r"(100K|500K|1M|10M)(?=Abstention)", table)
    paper = {}
    for k in range(1, len(segs), 2):
        body, vals = segs[k + 1], {}
        for j, a in enumerate(abil):
            start = body.find(a) + len(a)
            ends = [body.find(b, start) for b in abil[j + 1:] if body.find(b, start) != -1]
            nums = [float(x) for x in re.findall(r"\d\.\d{3}", body[start:min(ends) if ends else len(body)])][:12]
            assert len(nums) == 12, (segs[k], a, nums)
            vals[a] = nums
        paper[segs[k]] = vals
    blog_top = {"100K": 0.358, "500K": 0.359, "1M": 0.336, "10M": 0.266}  # Benchmarking-Honcho.llms.md line 207
    honcho = {"100K": data["Honcho 100K"], "500K": data["Honcho 500K"], "1M": data["Honcho 1M"], "10M": data["Honcho 10M"]}
    ab_score = lambda qs, ab: mean(q["score"] for q in qs if q["memory_ability"] == ab)  # noqa: E731
    print("Paper: arXiv 2510.27246v1, Table 1 (`sources/web/arxiv_2510.27246v1.txt`): 12 system/model combinations per size "
          "(Qwen 2.5, Llama 4 Maverick, Gemini 2.0 Flash, GPT-4.1-nano; each as long-context, RAG and the paper's method).\n")
    row("Size", "Blog \"Top Score in Paper\"", "Best \"Average\" in paper Table 1", "Paper: event ordering, range over 12 systems",
        "Honcho harness: event ordering", "Paper: contradiction resolution, max over 12 systems", "Honcho: contradiction resolution")
    row("---", "---", "---", "---", "---", "---", "---")
    for size in ("100K", "500K", "1M", "10M"):
        eo, cr = paper[size]["Event Ordering"], paper[size]["Contradiction Resolution"]
        row(size, f"{blog_top[size]:.3f}", f"{max(paper[size]['Average']):.3f}", f"{min(eo):.3f}–{max(eo):.3f}",
            f"{ab_score(honcho[size], 'event_ordering'):.3f}", f"{max(cr):.3f}", f"{ab_score(honcho[size], 'contradiction_resolution'):.3f}")
    base = data["Haiku alone 100K"]
    print(f"\nHaiku 4.5 alone in Honcho's harness at 100K: overall {mean(q['score'] for q in base):.3f}, event ordering {ab_score(base, 'event_ordering'):.3f}, "
          f"contradiction resolution {ab_score(base, 'contradiction_resolution'):.3f}. The paper's systems, judge model (`gpt-4.1-mini`, official `src/llm.py`), "
          "event-ordering metric and (until 2026-08-30) score arithmetic all differ from Honcho's harness, so the two columns are not on one scale. "
          "Whether the paper's table was produced with the released `int()` code is UNVERIFIED.")


if __name__ == "__main__":
    main()
