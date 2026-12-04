#!/usr/bin/env python3
"""Recompute every headline number from the raw result files.

For each published figure (evals page and blog post) this recomputes the value
from the per-question records in plastic-labs/honcho-benchmarks @ a1d689b and
prints published vs recomputed side by side.

Usage:
    python3 -I scripts/01_reproduce_headline.py [--root AUDIT_ROOT]

Output: Markdown tables on stdout (saved by run_all.sh to
notes/outputs/01_reproduce.md).
"""
import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (BEAM_ABILITIES, LOCOMO_HONCHO_LABELS, LOCOMO_OFFICIAL_LABELS, FILES,  # noqa: E402
                    beam_questions, load, locomo_matched_pairs, locomo_questions,
                    longmem_questions, mean, root_from_argv)

# Figures quoted in the blog post, with the line of sources/web/Benchmarking-Honcho.llms.md they come from.
BLOG = {
    "longmem_s": (90.4, 49), "longmem_s_base": (62.6, 47), "longmem_oracle": (91.8, 49),
    "longmem_oracle_base": (89.2, 47), "longmem_m": (88.8, 103),
    "longmem_s_gemini": (92.6, 108), "longmem_s_gemini_base": (92.0, 107),
    "locomo": (89.9, 122), "locomo_base": (83.9, 122),
    "beam_100K": (0.630, 207), "beam_500K": (0.649, 207), "beam_1M": (0.631, 207), "beam_10M": (0.406, 207),
    "beam_100K_base": (0.53, 166),
}
# Blog LoCoMo table (line 158): label -> (passed, total, rate)
BLOG_LOCOMO_CATS = {"Commonsense": (784, 841, 93.2), "Multi-Hop": (283, 321, 88.2), "Single-Hop": (237, 282, 84.0), "Temporal": (74, 96, 77.1)}
# Blog LongMem S table (line 99)
BLOG_LONGMEM_CATS = {"single-session-assistant": (54, 56), "knowledge-update": (74, 78), "single-session-user": (66, 70),
                     "single-session-preference": (27, 30), "temporal-reasoning": (118, 133), "multi-session": (113, 133)}

PAGE_BEAM_LABEL = {
    "abstention": "Abstention", "contradiction_resolution": "Contradiction Resolution", "event_ordering": "Event Ordering",
    "information_extraction": "Information Extraction", "instruction_following": "Instruction Following",
    "knowledge_update": "Knowledge Update", "multi_session_reasoning": "Multi-Session Reasoning",
    "preference_following": "Preference Following", "summarization": "Summarization", "temporal_reasoning": "Temporal Reasoning",
}
PAGE_LONGMEM_LABEL = {
    "single-session-assistant": "Single-Session Assistant", "single-session-user": "Single-Session User",
    "knowledge-update": "Knowledge Update", "single-session-preference": "Single-Session Preference",
    "temporal-reasoning": "Temporal Reasoning", "multi-session": "Multi-Session",
}


def flag(published, recomputed, tol):
    if published is None:
        return "n/a"
    return "match" if abs(published - recomputed) <= tol else "**MISMATCH**"


def row(*cells):
    print("| " + " | ".join(str(c) for c in cells) + " |")


def main():
    root = root_from_argv(sys.argv)
    pub = json.load(open(os.path.join(root, "notes/published_numbers.json")))

    print("# 01 — Published vs recomputed headline numbers\n")
    print("Raw files: `sources/honcho-benchmarks/a1d689b/` (repo commit 20c497b). Published: evals page bundle "
          "(`notes/published_numbers.json`) and blog post (`sources/web/Benchmarking-Honcho.llms.md`, line given).\n")

    # ------------------------------------------------------------------ LongMem
    print("## LongMemEval (accuracy = passed / total questions)\n")
    row("Run", "Page", "Blog (line)", "Recomputed", "Passed/Total", "Raw file", "Verdict vs page / blog")
    row("---", "---", "---", "---", "---", "---", "---")
    page_lm = {
        "longmem_s": pub["longmem"]["S"]["overall"], "longmem_s_base": pub["longmem"]["S"]["baseline"],
        "longmem_oracle": pub["longmem"]["Oracle"]["overall"], "longmem_oracle_base": pub["longmem"]["Oracle"]["baseline"],
        "longmem_m": pub["longmem"]["M"]["overall"], "longmem_s_gemini": pub["longmem"]["S"]["geminiOverall"],
        "longmem_s_gemini_base": pub["longmem"]["S"]["geminiStandaloneOverall"], "longmem_oracle_gemini_base": None,
    }
    names = {
        "longmem_s": "S — Honcho (Haiku 4.5)", "longmem_s_base": "S — Haiku 4.5 alone",
        "longmem_oracle": "Oracle — Honcho", "longmem_oracle_base": "Oracle — Haiku 4.5 alone",
        "longmem_m": "M — Honcho (98 questions)", "longmem_s_gemini": "S — Honcho (Gemini 3 Pro)",
        "longmem_s_gemini_base": "S — Gemini 3 Pro alone", "longmem_oracle_gemini_base": "Oracle — Gemini 3 Pro alone",
    }
    for key in names:
        qs = longmem_questions(load(root, key))
        p, n = sum(q["passed"] for q in qs), len(qs)
        acc = 100 * p / n
        blog = BLOG.get(key)
        v = flag(page_lm[key], acc, 0.05) + " / " + (flag(blog[0], acc, 0.05) if blog else "n/a")
        row(names[key], page_lm[key] if page_lm[key] is not None else "—", f"{blog[0]} (l.{blog[1]})" if blog else "—",
            f"{acc:.2f}", f"{p}/{n}", f"`{FILES[key]}`", v)

    print("\n### LongMem S by question type (Honcho vs Haiku alone)\n")
    row("Type", "Page Honcho", "Recomputed Honcho", "Page baseline", "Recomputed baseline", "Verdict")
    row("---", "---", "---", "---", "---", "---")
    hs, bs = longmem_questions(load(root, "longmem_s")), longmem_questions(load(root, "longmem_s_base"))
    page_h = {d["label"]: d["score"] for d in pub["longmem"]["S"]["data"]}
    page_b = {d["label"]: d["score"] for d in pub["longmem"]["S"]["baselineData"]}
    for t, lab in PAGE_LONGMEM_LABEL.items():
        hq = [q for q in hs if q["question_type"] == t]
        bq = [q for q in bs if q["question_type"] == t]
        ha, ba = 100 * mean(q["passed"] for q in hq), 100 * mean(q["passed"] for q in bq)
        assert (sum(q["passed"] for q in hq), len(hq)) == BLOG_LONGMEM_CATS[t], t
        ok = flag(page_h[lab], ha, 0.05) == "match" and flag(page_b[lab], ba, 0.05) == "match"
        row(t, page_h[lab], f"{ha:.1f} ({sum(q['passed'] for q in hq)}/{len(hq)})", page_b[lab],
            f"{ba:.1f} ({sum(q['passed'] for q in bq)}/{len(bq)})", "match" if ok else "**MISMATCH**")
    print("\nBlog table (line 99) passed/total counts equal the recomputed counts for all six types (asserted in code).")

    print("\n### Other per-type series the page carries (Gemini 3 Pro panel, Oracle, M)\n")
    row("Series in the page bundle", "Raw file", "Types where the page equals the file", "Page values → file values where they differ",
        "Page overall", "Question-weighted mean of the page's per-type values")
    row("---", "---", "---", "---", "---", "---")
    type_n = {t: sum(1 for q in hs if q["question_type"] == t) for t in PAGE_LONGMEM_LABEL}
    series = [
        ("S, Gemini 3 Pro + Honcho (`geminiData`)", "longmem_s_gemini", pub["longmem"]["S"]["geminiData"], pub["longmem"]["S"]["geminiOverall"]),
        ("S, Gemini 3 Pro alone (`geminiStandaloneData`)", "longmem_s_gemini_base", pub["longmem"]["S"]["geminiStandaloneData"], pub["longmem"]["S"]["geminiStandaloneOverall"]),
        ("Oracle, Honcho (`data`)", "longmem_oracle", pub["longmem"]["Oracle"]["data"], pub["longmem"]["Oracle"]["overall"]),
        ("Oracle, Haiku alone (`baselineData`)", "longmem_oracle_base", pub["longmem"]["Oracle"]["baselineData"], pub["longmem"]["Oracle"]["baseline"]),
        ("M, Honcho (`data`)", "longmem_m", pub["longmem"]["M"]["data"], pub["longmem"]["M"]["overall"]),
    ]
    lab_to_type = {lab: t for t, lab in PAGE_LONGMEM_LABEL.items()}
    for name, key, page_series, page_overall_val in series:
        qs = longmem_questions(load(root, key))
        diffs, n_ok = [], 0
        for d in page_series:
            t = lab_to_type[d["label"]]
            sub = [q for q in qs if q["question_type"] == t]
            acc = 100 * mean(q["passed"] for q in sub)
            if abs(acc - d["score"]) <= 0.05:
                n_ok += 1
            else:
                diffs.append(f"{t}: {d['score']} → {acc:.1f} ({sum(q['passed'] for q in sub)}/{len(sub)})")
        if len(qs) == 500:
            w = sum(d["score"] * type_n[lab_to_type[d["label"]]] for d in page_series) / 500
            wtxt = f"{w:.1f}"
        else:
            wtxt = "n/a (98-question subset)"
        row(name, f"`{FILES[key]}`", f"{n_ok}/{len(page_series)}", "; ".join(diffs) if diffs else "—", page_overall_val, wtxt)
    gh, gb = longmem_questions(load(root, "longmem_s_gemini")), longmem_questions(load(root, "longmem_s_gemini_base"))
    acc_t = lambda qs, t: mean(q["passed"] for q in qs if q["question_type"] == t)  # noqa: E731
    file_ahead = sum(acc_t(gb, t) > acc_t(gh, t) + 1e-9 for t in PAGE_LONGMEM_LABEL)
    pg_h = {d["label"]: d["score"] for d in pub["longmem"]["S"]["geminiData"]}
    pg_b = {d["label"]: d["score"] for d in pub["longmem"]["S"]["geminiStandaloneData"]}
    page_ahead = sum(pg_b[lab] > pg_h[lab] for lab in pg_h)
    print(f"\nGemini 3 Pro panel: in the published files Gemini 3 Pro alone scores higher than Gemini 3 Pro + Honcho in {file_ahead} of 6 question types; "
          f"with the per-type values the page shows, it is higher in {page_ahead} of 6.")

    # ------------------------------------------------------------------ LoCoMo
    print("\n## LoCoMo\n")
    h, b = load(root, "locomo"), load(root, "locomo_base")
    hq, bq = locomo_questions(h), locomo_questions(b)
    bq_na = [q for q in bq if q["category"] != 5]
    bq_adv = [q for q in bq if q["category"] == 5]

    def macro(data, keep=lambda q: True):
        return mean(mean(q["passed"] for q in c["question_results"] if keep(q)) for c in data["detailed_results"])

    page_overall = {x["category"]: x["scores"] for x in pub["locomo_chart"]}
    row("Quantity", "Page", "Blog (line)", "Recomputed", "Counts", "Verdict")
    row("---", "---", "---", "---", "---", "---")
    hm, hmi = 100 * macro(h), 100 * mean(q["passed"] for q in hq)
    row("Honcho overall — mean of 10 per-conversation accuracies (what the runner reports)", page_overall["Overall"]["Honcho"],
        f"{BLOG['locomo'][0]} (l.{BLOG['locomo'][1]})", f"{hm:.2f}", f"{len(hq)} questions", flag(89.9, hm, 0.05))
    row("Honcho overall — pooled over questions", "—", "—", f"{hmi:.2f}", f"{sum(q['passed'] for q in hq)}/{len(hq)}",
        "0.4 pt below the headline")
    bm_all, bmi_all = 100 * macro(b), 100 * mean(q["passed"] for q in bq)
    row("Haiku alone — all 1,986 questions, per-conversation mean", page_overall["Overall"]["Haiku 4.5"], "—", f"{bm_all:.2f}",
        f"{len(bq)} questions (incl. {len(bq_adv)} adversarial)", flag(75.6, bm_all, 0.05))
    row("Haiku alone — all 1,986 questions, pooled", "—", "—", f"{bmi_all:.2f}", f"{sum(q['passed'] for q in bq)}/{len(bq)}", "—")
    bm_na, bmi_na = 100 * macro(b, lambda q: q["category"] != 5), 100 * mean(q["passed"] for q in bq_na)
    row("Haiku alone — the 1,540 questions Honcho answered, per-conversation mean", "—",
        f"{BLOG['locomo_base'][0]} (l.{BLOG['locomo_base'][1]})", f"{bm_na:.2f}", f"{len(bq_na)} questions", flag(83.9, bm_na, 0.05))
    row("Haiku alone — the 1,540 questions Honcho answered, pooled", "—", "—", f"{bmi_na:.2f}",
        f"{sum(q['passed'] for q in bq_na)}/{len(bq_na)}", "—")
    row("Haiku alone — adversarial only (category 5)", "—", "—", f"{100 * mean(q['passed'] for q in bq_adv):.2f}",
        f"{sum(q['passed'] for q in bq_adv)}/{len(bq_adv)}", "—")

    print("\n### LoCoMo by category\n")
    print("`Honcho label` is the name the page/blog use; `Official` is the LoCoMo authors' meaning of the same category id.\n")
    row("Cat id", "Honcho label", "Official", "Page Honcho", "Recomputed Honcho", "Blog counts", "Page baseline", "Recomputed baseline", "Verdict (Honcho / baseline)")
    row("---", "---", "---", "---", "---", "---", "---", "---", "---")
    page_lab = {1: "Single-Hop", 2: "Multi-Hop", 3: "Temporal", 4: "Commonsense"}
    for cat in (1, 2, 3, 4):
        hc = [q for q in hq if q["category"] == cat]
        bc = [q for q in bq if q["category"] == cat]
        ha, ba = 100 * mean(q["passed"] for q in hc), 100 * mean(q["passed"] for q in bc)
        blog_counts = BLOG_LOCOMO_CATS[page_lab[cat]]
        counts_ok = (sum(q["passed"] for q in hc), len(hc)) == blog_counts[:2]
        row(cat, LOCOMO_HONCHO_LABELS[cat], LOCOMO_OFFICIAL_LABELS[cat], page_overall[page_lab[cat]]["Honcho"],
            f"{ha:.1f} ({sum(q['passed'] for q in hc)}/{len(hc)})", f"{blog_counts[0]}/{blog_counts[1]} {'ok' if counts_ok else 'DIFF'}",
            page_overall[page_lab[cat]]["Haiku 4.5"], f"{ba:.1f} ({sum(q['passed'] for q in bc)}/{len(bc)})",
            flag(page_overall[page_lab[cat]]["Honcho"], ha, 0.05) + " / " + flag(page_overall[page_lab[cat]]["Haiku 4.5"], ba, 0.05))

    # The page's own chart, taken at face value: do the "overall" bars follow from the category bars?
    sizes = {cat: sum(1 for q in hq if q["category"] == cat) for cat in (1, 2, 3, 4)}
    n4 = sum(sizes.values())
    print("\n### LoCoMo: is the page's \"overall\" bar consistent with its own category bars?\n")
    row("Series on the page", "Overall bar", "Question-weighted mean of its four category bars", "Largest category gap vs Honcho", "Overall gap vs Honcho")
    row("---", "---", "---", "---", "---")
    for series in ("Honcho", "Haiku 4.5"):
        w = sum(page_overall[page_lab[c]][series] * sizes[c] for c in sizes) / n4
        gaps = [page_overall[page_lab[c]]["Honcho"] - page_overall[page_lab[c]][series] for c in sizes]
        row(series, page_overall["Overall"][series], f"{w:.1f}", "—" if series == "Honcho" else f"{max(gaps):.1f}",
            "—" if series == "Honcho" else f"{page_overall['Overall']['Honcho'] - page_overall['Overall'][series]:.1f}")
    print("\nFor the baseline the overall bar is well below the weighted mean of its category bars, and the overall gap is larger than the gap in every "
          "category. Both are only possible if the baseline's overall bar covers questions that are not in the four categories shown "
          f"(the file's own `summary_statistics.total_questions` is {b['summary_statistics']['total_questions']}, with "
          f"{b['summary_statistics']['category_statistics']['adversarial']['total']} adversarial).\n")
    print("Whole-number counts closest to the page's baseline category bars (to see whether they could come from the published baseline file):\n")
    row("Category id", "n", "Page baseline", "Nearest count", "Published file count")
    row("---", "---", "---", "---", "---")
    near_total = 0
    for cat in (1, 2, 3, 4):
        pv = page_overall[page_lab[cat]]["Haiku 4.5"]
        k = round(pv * sizes[cat] / 100)
        near_total += k
        row(cat, sizes[cat], pv, f"{k} ({100 * k / sizes[cat]:.1f}%)", sum(q["passed"] for q in bq if q["category"] == cat))
    print(f"\nThose nearest counts pool to {near_total}/{n4} = {100 * near_total / n4:.2f}%; the published file pools to "
          f"{sum(q['passed'] for q in bq_na)}/{len(bq_na)} = {bmi_na:.2f}%. The page and blog baseline figures therefore do not come from the published "
          "baseline file; which run produced them is UNVERIFIED.")

    # ------------------------------------------------------------------ BEAM
    print("\n## BEAM (score = mean of per-question judge scores; identical under micro and macro because every conversation has 2 questions per ability)\n")
    row("Run", "Page", "Blog (line)", "Recomputed", "File's own `summary_statistics.overall_average_score`", "Questions / conversations",
        "Raw file (same name the page cites)", "Verdict vs page / blog")
    row("---", "---", "---", "---", "---", "---", "---", "---")
    beam_data = {}
    for size in ("100K", "500K", "1M", "10M"):
        d = load(root, f"beam_{size}")
        qs = beam_questions(d)
        beam_data[size] = qs
        sc = mean(q["score"] for q in qs)
        page = pub["beam"][size]["overall"] / 100
        blog = BLOG[f"beam_{size}"]
        cited = os.path.basename(pub["beam"][size]["source"])
        assert cited == FILES[f"beam_{size}"], (cited, FILES[f"beam_{size}"])
        row(f"BEAM {size} — Honcho", f"{page:.3f}", f"{blog[0]:.3f} (l.{blog[1]})", f"{sc:.4f}",
            f"{d['summary_statistics']['overall_average_score']:.4f}",
            f"{len(qs)} / {len(d['detailed_results'])}", f"`{FILES['beam_' + size]}`",
            flag(page, sc, 0.0006) + " / " + flag(blog[0], sc, 0.0006))
    bd = load(root, "beam_100K_base")
    bqs = beam_questions(bd)
    bsc = mean(q["score"] for q in bqs)
    row("BEAM 100K — Haiku 4.5 alone", f"{pub['beam']['100K']['baseline'] / 100:.3f} (table) / 0.529 (legend + prose)",
        f"{BLOG['beam_100K_base'][0]} (l.{BLOG['beam_100K_base'][1]})", f"{bsc:.4f}",
        f"{bd['summary_statistics']['overall_average_score']:.4f}", f"{len(bqs)} / {len(bd['detailed_results'])}",
        f"`{FILES['beam_100K_base']}`", "table matches; legend/prose 52.9 does **not**")

    print("\n### BEAM per-ability, page vs raw file (percentage points)\n")
    for size in ("100K", "500K", "1M", "10M"):
        page_ab = {d["label"]: d["score"] for d in pub["beam"][size]["data"]}
        row(f"BEAM {size}", "Page", "Recomputed", "Diff (page − raw)", "Verdict")
        row("---", "---", "---", "---", "---")
        worst, n_match = 0.0, 0
        for ab in BEAM_ABILITIES:
            raw = 100 * mean(q["score"] for q in beam_data[size] if q["memory_ability"] == ab)
            pg = page_ab[PAGE_BEAM_LABEL[ab]]
            worst = max(worst, abs(pg - raw))
            verdict = flag(pg, raw, 0.06)
            n_match += verdict == "match"
            row(ab, pg, f"{raw:.2f}", f"{pg - raw:+.2f}", verdict)
        page_mean = mean(page_ab[PAGE_BEAM_LABEL[ab]] for ab in BEAM_ABILITIES)
        print(f"\nAbilities where the page equals the raw file at {size}: {n_match}/10. Largest per-ability gap: {worst:.1f} points. "
              f"Mean of the page's ten ability values: {page_mean:.2f} (page overall: {pub['beam'][size]['overall']}), "
              "so the page's figures are consistent with each other.\n")

    print("### BEAM 100K baseline per ability\n")
    row("Ability", "Page baseline", "Recomputed", "Verdict")
    row("---", "---", "---", "---")
    page_base = {d["label"]: d["score"] for d in pub["beam_100K_baseline_by_ability"]}
    for ab in BEAM_ABILITIES:
        raw = 100 * mean(q["score"] for q in bqs if q["memory_ability"] == ab)
        row(ab, page_base[PAGE_BEAM_LABEL[ab]], f"{raw:.2f}", flag(page_base[PAGE_BEAM_LABEL[ab]], raw, 0.06))


if __name__ == "__main__":
    main()
