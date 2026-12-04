#!/usr/bin/env python3
"""Competitor numbers on the evals page: where they come from and whether the
bars that share a label were computed on the same questions.

  1. Provenance: are there competitor result files in honcho-benchmarks, and
     do the page's Mem0 / Zep numbers equal the vendors' own published ones?
  2. LoCoMo chart: which LoCoMo category id each bar was computed on
     (Honcho: harness label map; Zep: its published per-question grades;
     Mem0: the only assignment of category sizes that reproduces the overall
     scores in Mem0's own paper).
  3. LongMem S: the Zep overlay (overall vs per-type numbers).
  4. Answer models and judges behind each bar.
  5. What a competitor publishes today (freshness of "state of the art").

Reads public files only: the page bundle extract, saved arXiv text, the
LoCoMo dataset, Zep's published grades (JSON) and git metadata.

Usage:
    python3 -I scripts/10_competitor_numbers.py [--root AUDIT_ROOT]
"""
import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from itertools import permutations

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (LOCOMO_HONCHO_LABELS, LOCOMO_OFFICIAL_LABELS, RESULT_DIR, load,  # noqa: E402
                    locomo_matched_pairs, longmem_questions, root_from_argv)

ZEP_REPO = "sources/zep_papers"
ZEP_DIR = "kg_architecture_agent_memory/locomo_eval"
MEM0_REPO = "sources/mem0_official"
MEM0_PAPER = "sources/web/arxiv_2504.19413v1.txt"
ZEP_PAPER = "sources/web/arxiv_2501.13956v1.txt"
CAT_SIZES = {1: 282, 2: 321, 3: 96, 4: 841}  # asserted against the dataset below
PAGE_TO_HONCHO_LABEL = {"Single-Hop": "single_hop", "Multi-Hop": "multi_hop", "Commonsense": "commonsense", "Temporal": "temporal"}


def row(*cells):
    print("| " + " | ".join(str(c) for c in cells) + " |")


def git(root, repo, *args):
    return subprocess.run(["git", "-C", os.path.join(root, repo), *args], capture_output=True, text=True, check=False).stdout


def mem0_tables(root):
    """Parse the LLM-judge (J) columns of Tables 1 and 2 of the Mem0 paper.

    Table 1 rows carry four `value ± sd` cells (Single Hop, Multi-Hop, Open
    Domain, Temporal); Table 2 rows end in an overall `value ± sd%` cell.
    Returns ({method: [4 J scores]}, {method: overall J}, {method: line no}).
    """
    per_cat, overall, where = {}, {}, {}
    for n, line in enumerate(open(os.path.join(root, MEM0_PAPER), encoding="utf-8"), 1):
        if "|" not in line:
            continue
        name = line.split("|")[0].strip()
        name = "Mem0g" if name.startswith("Mem0g") else name.replace("*", "")
        js = [float(x) for x in re.findall(r"(\d+\.\d+)\s*±\s*\d", line)]
        if len(js) == 4:
            per_cat[name] = js
            where[name] = n
        m = re.search(r"(\d+\.\d+)\s*±\\pm\s*[\d.]+%", line)
        if m and name:
            overall[name] = float(m.group(1))
            where[name + "/overall"] = n
    return per_cat, overall, where


def best_assignments(scores, target):
    """All 24 assignments of the four category sizes to four scores, ranked by
    how closely the question-weighted mean reproduces `target`."""
    out = []
    for perm in permutations([1, 2, 3, 4]):
        w = sum(s * CAT_SIZES[c] for s, c in zip(scores, perm)) / sum(CAT_SIZES.values())
        out.append((abs(w - target), w, perm))
    return sorted(out)


def main():
    root = root_from_argv(sys.argv)
    pub = json.load(open(os.path.join(root, "notes/published_numbers.json"), encoding="utf-8"))
    chart = {c["category"]: c["scores"] for c in pub["locomo_chart"]}
    locomo = json.load(open(os.path.join(root, "sources/locomo_dataset/data/locomo10.json"), encoding="utf-8"))
    sizes = defaultdict(int)
    for conv in locomo:
        for q in conv["qa"]:
            sizes[q["category"]] += 1
    assert {c: sizes[c] for c in CAT_SIZES} == CAT_SIZES, dict(sizes)

    print("# 10 — Competitor numbers on the evals page\n")

    # ------------------------------------------------------------------ 1
    print("## 1. Where the competitor numbers come from\n")
    files = []
    for d, _, fs in os.walk(os.path.join(root, RESULT_DIR)):
        files += [os.path.join(d, f) for f in fs]
    hits = [f for f in files if re.search(r"mem0|zep|supermemory|hindsight", os.path.basename(f), re.I)]
    print(f"- Result files in `honcho-benchmarks/a1d689b/`: {len(files)}; with a competitor's name in the file name: {len(hits)}. "
          "No raw competitor results are published, so none of the competitor bars can be recomputed from Plastic Labs' files.")
    print("- The page intro says Honcho was \"measured … against Claude Haiku 4.5 …, Mem0, and Zep\" (`sources/web/honcho.dev_evals.txt` line 90). "
          "The bundle carries no source or citation for the competitor values.\n")

    per_cat, overall, where = mem0_tables(root)
    m = per_cat["Mem0"]
    page_mem0 = [chart[k]["Mem0"] for k in ("Single-Hop", "Multi-Hop", "Commonsense", "Temporal")]
    print("### LoCoMo — Mem0\n")
    row("Page label", "Page value (Mem0)", "Mem0 paper, Table 1 J score", "Mem0 paper column", "Equal?")
    row("---", "---", "---", "---", "---")
    for lab, pv, mv, col in zip(("Single-Hop", "Multi-Hop", "Commonsense", "Temporal"), page_mem0, m, ("Single Hop", "Multi-Hop", "Open Domain", "Temporal")):
        row(lab, pv, mv, col, "yes" if abs(pv - mv) < 1e-9 else "**no**")
    row("Overall", chart["Overall"]["Mem0"], overall["Mem0"], "Table 2 overall J", "yes" if abs(chart["Overall"]["Mem0"] - overall["Mem0"]) < 1e-9 else "**no**")
    print(f"\nSource: `{MEM0_PAPER}` lines {where['Mem0']} and {where['Mem0/overall']} (arXiv 2504.19413v1). "
          "These are Mem0's self-reported scores.\n")

    # Zep: recompute per-category accuracy from its published grades
    grades = json.load(open(os.path.join(root, ZEP_REPO, ZEP_DIR, "data/zep_locomo_grades.json"), encoding="utf-8"))
    zep = defaultdict(lambda: [0, 0])
    text_mismatch = cat_mismatch = 0
    for i, conv in enumerate(locomo):
        rows = grades[f"locomo_experiment_user_{i}"]
        official = [q for q in conv["qa"] if q["category"] != 5]
        assert len(rows) == len(official)
        for r, q in zip(rows, official):
            text_mismatch += r["question"].strip() != q["question"].strip()
            cat_mismatch += int(r["category"]) != q["category"]
            zep[q["category"]][0] += 1
            zep[q["category"]][1] += bool(r["grade"])
    zep_acc = {c: 100 * k / n for c, (n, k) in zep.items()}
    zep_total = sum(k for n, k in zep.values()) / sum(n for n, k in zep.values()) * 100
    zep_head = git(root, ZEP_REPO, "log", "-1", "--format=%h %cI %s").strip()
    print("### LoCoMo — Zep\n")
    print(f"Zep publishes per-question grades (`getzep/zep-papers`, HEAD `{zep_head}`, file `{ZEP_DIR}/data/zep_locomo_grades.json`): "
          f"{sum(n for n, k in zep.values())} questions, question text differs from the official dataset in {text_mismatch}, category id differs in {cat_mismatch}. "
          f"Overall from that file: {zep_total:.2f}% (page: {chart['Overall']['Zep']}).\n")
    row("LoCoMo category id", "Questions", "Zep accuracy recomputed from its grades", "Page shows this value under", "Honcho's own bar under that label is category")
    row("---", "---", "---", "---", "---")
    honcho_label_to_cat = {v: k for k, v in LOCOMO_HONCHO_LABELS.items()}
    zep_page_cat = {}
    for c in (1, 2, 3, 4):
        lab = [k for k in PAGE_TO_HONCHO_LABEL if abs(chart[k]["Zep"] - round(zep_acc[c], 2)) < 0.005]
        assert len(lab) == 1, (c, zep_acc[c], lab)
        zep_page_cat[lab[0]] = c
        row(c, zep[c][0], f"{zep_acc[c]:.2f}% ({zep[c][1]}/{zep[c][0]})", f"\"{lab[0]}\"", honcho_label_to_cat[PAGE_TO_HONCHO_LABEL[lab[0]]])
    print()
    log = git(root, ZEP_REPO, "log", "--format=%h %cI %s", "--", f"{ZEP_DIR}/README.md").strip().splitlines()
    print("Zep's own labels for those four values, from the history of its results README:\n")
    row("Commit", "Date", "Message", "Single-Hop", "Multi-Hop", "Open Domain", "Temporal")
    row("---", "---", "---", "---", "---", "---", "---")
    for entry in reversed(log):
        h, date, msg = entry.split(" ", 2)
        txt = git(root, ZEP_REPO, "show", f"{h}:{ZEP_DIR}/README.md")
        vals = dict(re.findall(r"(Single-Hop|Multi-Hop|Open Domain|Temporal):\s*([\d.]+)%", txt))
        row(f"`{h}`", date[:10], msg, vals.get("Single-Hop"), vals.get("Multi-Hop"), vals.get("Open Domain"), vals.get("Temporal"))
    print("\nThe page uses the labels of the first row; Zep replaced them in the second (\"fix category mapping\") five months before the page's publication date (2025-12-19).\n")

    # ------------------------------------------------------------------ 2
    print("## 2. LoCoMo chart: which questions each bar was computed on\n")
    print("Mem0's code reports by category number only (`evaluation/generate_scores.py` in `mem0ai/mem0` before commit 9315e30), so the paper's column names "
          "have to be mapped back to category ids by arithmetic: for each method with J scores in both tables, the question-weighted mean of the four "
          "per-category scores must equal the overall score. Category sizes: " + ", ".join(f"{c}: {n}" for c, n in CAT_SIZES.items()) + ".\n")
    row("Method (Mem0 paper)", "Per-category J (Single Hop, Multi-Hop, Open Domain, Temporal)", "Overall J (Table 2)", "Best assignment → category ids", "Weighted mean", "Error", "Error of 2nd-best assignment")
    row("---", "---", "---", "---", "---", "---", "---")
    fits = set()
    for name in ("A-Mem", "LangMem", "Zep", "OpenAI", "Mem0", "Mem0g"):
        if name not in per_cat or name not in overall:
            continue
        ranked = best_assignments(per_cat[name], overall[name])
        fits.add(ranked[0][2])
        row(name, ", ".join(f"{x:.2f}" for x in per_cat[name]), f"{overall[name]:.2f}", ranked[0][2], f"{ranked[0][1]:.3f}", f"{ranked[0][0]:.3f}", f"{ranked[1][0]:.3f}")
    assert len(fits) == 1, fits
    mem0_perm = fits.pop()
    mem0_col_cat = dict(zip(("Single Hop", "Multi-Hop", "Open Domain", "Temporal"), mem0_perm))
    print(f"\nThe same assignment is the best fit for every method: {mem0_col_cat}. This is an inference from Mem0's published numbers, not something Mem0 documents.\n")
    mem0_page_cat = {"Single-Hop": mem0_col_cat["Single Hop"], "Multi-Hop": mem0_col_cat["Multi-Hop"], "Commonsense": mem0_col_cat["Open Domain"], "Temporal": mem0_col_cat["Temporal"]}

    honcho, base = load(root, "locomo"), load(root, "locomo_base")
    pairs = locomo_matched_pairs(honcho, base)
    hon = defaultdict(lambda: [0, 0, 0])
    for _, qh, qb in pairs:
        hon[qh["category"]][0] += 1
        hon[qh["category"]][1] += bool(qh["passed"])
        hon[qh["category"]][2] += bool(qb["passed"])

    print("### Bars that share a label on the page\n")
    row("Page label", "Honcho bar: category id (official meaning, n)", "Zep bar: category id (n)", "Mem0 bar: category id (n)", "All three on the same questions?")
    row("---", "---", "---", "---", "---")
    for lab in ("Single-Hop", "Multi-Hop", "Commonsense", "Temporal"):
        hc = honcho_label_to_cat[PAGE_TO_HONCHO_LABEL[lab]]
        zc, mc = zep_page_cat[lab], mem0_page_cat[lab]
        same = "yes" if hc == zc == mc else "**no**"
        row(lab, f"{hc} ({LOCOMO_OFFICIAL_LABELS[hc]}, {CAT_SIZES[hc]})", f"{zc} ({CAT_SIZES[zc]})", f"{mc} ({CAT_SIZES[mc]})", same)
    print()
    print("### The same numbers lined up by category id\n")
    zep_by_cat = {c: chart[lab]["Zep"] for lab, c in zep_page_cat.items()}
    mem0_by_cat = {c: chart[lab]["Mem0"] for lab, c in mem0_page_cat.items()}
    row("Category id", "Official meaning", "n", "Honcho (raw file)", "Haiku alone (raw file)", "Zep (self-reported)", "Mem0 (self-reported; id inferred)")
    row("---", "---", "---", "---", "---", "---", "---")
    for c in (1, 2, 3, 4):
        n, kh, kb = hon[c]
        row(c, LOCOMO_OFFICIAL_LABELS[c], n, f"{100 * kh / n:.1f}", f"{100 * kb / n:.1f}", f"{zep_by_cat[c]:.2f}", f"{mem0_by_cat[c]:.2f}")
    print()

    # ------------------------------------------------------------------ 3
    print("## 3. LongMem S: the Zep overlay\n")
    s = pub["longmem"]["S"]
    page_zep = {d["label"]: d["score"] for d in s["zepData"]}
    paper = defaultdict(dict)
    overall_zep = {}
    for n, line in enumerate(open(os.path.join(root, ZEP_PAPER), encoding="utf-8"), 1):
        mt = re.match(r"\s*(single-session-preference|single-session-assistant|temporal-reasoning|multi-session|knowledge-update|single-session-user)\s*\|\s*(gpt-4o-mini|gpt-4o)\s*\|\s*([\d.]+)%\s*\|\s*([\d.]+)%", line)
        if mt:
            paper[mt.group(2)][mt.group(1)] = (float(mt.group(4)), n)
        mo = re.match(r"\s*Zep\s*\|\s*(gpt-4o-mini|gpt-4o)\s*\|\s*([\d.]+)%\s*\|.*\|\s*1\.6k", line)
        if mo:
            overall_zep[mo.group(1)] = (float(mo.group(2)), n)
    lab2type = {"Single-Session Assistant": "single-session-assistant", "Single-Session User": "single-session-user", "Knowledge Update": "knowledge-update",
                "Single-Session Preference": "single-session-preference", "Temporal Reasoning": "temporal-reasoning", "Multi-Session": "multi-session"}
    row("Quantity", "Page (Zep)", "Zep paper, gpt-4o-mini", "Zep paper, gpt-4o", "Page value matches")
    row("---", "---", "---", "---", "---")
    row("Overall", s["zepOverall"], overall_zep["gpt-4o-mini"][0], overall_zep["gpt-4o"][0],
        "gpt-4o" if s["zepOverall"] == overall_zep["gpt-4o"][0] else ("gpt-4o-mini" if s["zepOverall"] == overall_zep["gpt-4o-mini"][0] else "neither"))
    for lab, typ in lab2type.items():
        mini, full = paper["gpt-4o-mini"][typ][0], paper["gpt-4o"][typ][0]
        which = [name for name, v in (("gpt-4o-mini", mini), ("gpt-4o", full)) if v == page_zep[lab]]
        row(lab, page_zep[lab], mini, full, " and ".join(which) if which else "neither")
    print(f"\nSource: `{ZEP_PAPER}` (arXiv 2501.13956v1), overall rows at lines {overall_zep['gpt-4o-mini'][1]} and {overall_zep['gpt-4o'][1]}, per-type rows at lines "
          f"{min(v[1] for v in paper['gpt-4o-mini'].values())}-{max(v[1] for v in paper['gpt-4o'].values())}.\n")
    counts = defaultdict(int)
    for q in longmem_questions(load(root, "longmem_s")):
        counts[q["question_type"]] += 1
    print("Internal consistency of the other overlays (question-weighted mean of the per-type values the page shows, using the 500-question type counts):\n")
    row("System", "Overall on page", "Weighted mean of its per-type values on page")
    row("---", "---", "---")
    for key, name in (("zepData", "Zep"), ("supermemoryData", "Supermemory (GPT-5)"), ("hindsightData", "Hindsight (Gemini 3 Pro)")):
        vals = {d["label"]: d["score"] for d in s[key]}
        w = sum(vals[lab] * counts[typ] for lab, typ in lab2type.items()) / sum(counts.values())
        row(name, s[key.replace("Data", "Overall")], f"{w:.1f}")
    print("\nSupermemory's and Hindsight's own publications were not fetched for this audit; their sources are UNVERIFIED.\n")

    # ------------------------------------------------------------------ 4
    print("## 4. Answer model and judge behind each LoCoMo bar\n")
    row("Bar", "Answer model", "Judge", "Evidence")
    row("---", "---", "---", "---")
    row("Honcho", "Claude Haiku 4.5 (whole transcript in the prompt, see 02 A4)", "gpt-4o-mini, Honcho's own prompt", "`tests/bench/locomo_common.py:286-348, 400-409`")
    row("Haiku 4.5", "Claude Haiku 4.5", "same as Honcho", "`tests/bench/locomo_baseline.py`")
    row("Zep", "gpt-4o-mini", "gpt-4o-mini, Zep's own prompt", f"`{ZEP_DIR}/zep_locomo_responses.py:63`, `zep_locomo_eval.py:52`")
    # Mem0's answer model: the paper says all of its language-model operations used GPT-4o-mini.  Find that sentence.
    mem0_model_line = next((n for n, line in enumerate(open(os.path.join(root, MEM0_PAPER), encoding="utf-8"), 1)
                            if re.search(r"language model operations utilized GPT-4o-mini", line)), None)
    row("Mem0", "GPT-4o-mini", "LLM judge defined in Mem0's paper",
        f"`{MEM0_PAPER}` line {mem0_model_line} and Table 1 caption" if mem0_model_line else "Mem0 paper (sentence not found in this extract: re-check)")
    print()

    # ------------------------------------------------------------------ 5
    print("## 5. What a competitor publishes today\n")
    full, when = git(root, MEM0_REPO, "log", "-1", "--format=%H %cI").strip().split()
    head = f"{full[:7]} {when}"  # fixed-length abbreviation so the output does not depend on the clone
    readme = git(root, MEM0_REPO, "show", "HEAD:README.md")
    print(f"`mem0ai/mem0` README at HEAD (`{head}`), table \"New Memory Algorithm (April 2026)\" — Mem0's own claims, not audited here:\n")
    row("Benchmark", "Mem0 README, new algorithm", "Honcho evals page", "Honcho raw file")
    row("---", "---", "---", "---")
    claims = dict(re.findall(r"\|\s*\*\*([^*]+)\*\*\s*\|[^|]*\|\s*\*\*([\d.]+)\*\*", readme))
    beam = {k: json.load(open(os.path.join(root, RESULT_DIR, f), encoding="utf-8"))["summary_statistics"]["overall_average_score"]
            for k, f in (("1M", "beam_1M_20251216_152717.json"), ("10M", "beam_10M_20251216_184546.json"))}
    row("LoCoMo", claims.get("LoCoMo"), "89.9", "89.9 (per-conversation mean)")
    row("LongMemEval", claims.get("LongMemEval"), "90.4 (S)", "90.4")
    row("BEAM 1M", claims.get("BEAM (1M)"), f"{pub['beam']['1M']['overall']}", f"{100 * beam['1M']:.1f}")
    row("BEAM 10M", claims.get("BEAM (10M)"), f"{pub['beam']['10M']['overall']}", f"{100 * beam['10M']:.1f}")
    print(f"\nThe evals page still shows Mem0 at {chart['Overall']['Mem0']} on LoCoMo and states \"Top scores across all BEAM tests\" (`sources/web/honcho.dev_evals.txt` line 114).")


if __name__ == "__main__":
    main()
