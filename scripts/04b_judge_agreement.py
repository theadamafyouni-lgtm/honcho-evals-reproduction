#!/usr/bin/env python3
"""Judge audit: who judged what, and how often a manual re-read agrees.

Part 1  Judge model, prompt and settings per benchmark, read from the harness
        source at the benchmark commit (line numbers refer to
        sources/honcho_a1d689b/tests/bench/*).
Part 2  Agreement between the judge and the manual verdicts recorded in
        notes/judge_review/*_verdicts.json for the seeded samples drawn by
        04_judge_sample.py.
Part 3  Whole-run screens that need no manual reading: judge fallbacks and
        errors, how often the LoCoMo judge's reasoning overrides the gold
        answer, and response length for Honcho vs the baseline.

Usage:
    python3 -I scripts/04b_judge_agreement.py [--root AUDIT_ROOT]
"""
import json
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (beam_questions, load, locomo_matched_pairs, locomo_questions, longmem_questions,  # noqa: E402
                    mean, root_from_argv, strip_ws, wilson_ci)


def row(*cells):
    print("| " + " | ".join(str(c) for c in cells) + " |")


def main():
    root = root_from_argv(sys.argv)
    print("# 04 — Judge audit\n")

    # ------------------------------------------------------------------ Part 1
    print("## 1. Who judges what\n")
    row("Benchmark", "Judge model", "Settings", "Prompt", "Same family as a system component?", "Source")
    row("---", "---", "---", "---", "---", "---")
    row("LongMemEval", "`gpt-4o-2024-08-06`", "temperature 0, max 10 tokens, yes/no", "LongMemEval official per-type prompts (checked against "
        "`xiaowu0162/LongMemEval` below)", "No (OpenAI judge; Gemini deriver, Claude dialectic)", "`longmem_common.py:139-231, 265-271`")
    row("LoCoMo", "`gpt-4o-mini`", "temperature 0, max 1024 tokens, JSON verdict", "Custom SUFFICIENT/INSUFFICIENT prompt; gets the gold evidence turns",
        "No", "`locomo_common.py:286-348, 400-409`")
    row("BEAM", "`anthropic/claude-sonnet-4.5` by default (env `BEAM_JUDGE_MODEL`); not recorded in result files", "temperature 0, max 2000 tokens, forced tool call",
        "BEAM `unified_llm_judge_base_prompt`, adapted to score all nuggets in one call", "**Yes**: Claude judging Claude Haiku 4.5 answers; and for "
        "instruction_following the judge model also *writes* the answer", "`beam.py:171-173, 316-358`; `beam_common.py:168-371`")

    # Prompt fidelity checks against the official repos (text containment, whitespace-normalised)
    def norm(t):
        return re.sub(r"\s+", " ", t.replace("\\n", " ")).strip()

    lm_h = open(os.path.join(root, "sources/honcho_a1d689b/tests/bench/longmem_common.py"), encoding="utf-8").read()
    lm_o_path = os.path.join(root, "sources/longmemeval_official/src/evaluation/evaluate_qa.py")
    if os.path.isfile(lm_o_path):
        lm_o = norm(open(lm_o_path, encoding="utf-8").read())
        probes = [
            "I will give you a question, a correct answer, and a response from a model. Please answer yes if the response contains the correct answer. Otherwise, answer no.",
            "do not penalize off-by-one errors for the number of days",
            "the response should be considered as correct as long as the updated answer is the required answer",
            "The model does not need to reflect all the points in the rubric.",
            "I will give you an unanswerable question, an explanation, and a response from a model.",
        ]
        hn = norm(re.sub(r'"\s*\n\s*f?"', "", lm_h))
        ok = [(p in lm_o, p in hn) for p in probes]
        print(f"\nLongMemEval prompt fidelity: {sum(a and b for a, b in ok)}/{len(probes)} characteristic sentences appear verbatim in both the official "
              "`evaluate_qa.py` and Honcho's `longmem_common.py`. Official default judge in that file: "
              + ("`gpt-4o-2024-08-06`" if "gpt-4o-2024-08-06" in lm_o else "(model id not found)") + ".")
    bo_path = os.path.join(root, "sources/beam_official/src/prompts.py")
    if os.path.isfile(bo_path):
        bo = norm(open(bo_path, encoding="utf-8").read())
        bh = norm(open(os.path.join(root, "sources/honcho_a1d689b/tests/bench/beam_common.py"), encoding="utf-8").read())
        probes = ["Judge by meaning, not exact wording.", "**0.5 (Partial Compliance)**: Partially complies.",
                  "Do **not** penalize hedging, voice, or verbosity if content satisfies the rubric.",
                  "**Some elements** present indicates partial compliance (0.5)"]
        print(f"BEAM prompt fidelity: {sum((p in bo) and (p in bh) for p in probes)}/{len(probes)} characteristic sentences (including the 0.5 partial-credit rule) "
              "appear verbatim in both the official `src/prompts.py` and Honcho's `beam_common.py`. The partial-credit wording is BEAM's, not Honcho's. "
              "Official judge model: `gpt-4.1-mini` (`src/llm.py`), one call per nugget, score averaged in code.")
    loc = open(os.path.join(root, "sources/honcho_a1d689b/tests/bench/locomo_common.py"), encoding="utf-8").read().splitlines()
    print("\nLoCoMo judge prompt, the clauses that make it lenient (file `tests/bench/locomo_common.py` at a1d689b):\n")
    for pat in ("you MUST mark the answer as SUFFICIENT", "It is possible for the gold answers to be wrong", "treat the synthesized answer as SUFFICIENT even when it diverges",
                "ambivalent or uncertain about the answer", "might be a better answer than the gold answer", "designed to be lenient"):
        for i, line in enumerate(loc, 1):
            if pat in line:
                # short excerpt only: the pattern plus a few words either side
                j = line.index(pat)
                before, after = line[:j].split()[-3:], line[j + len(pat):].split()[:4]
                print(f"- line {i}: …{strip_ws(' '.join(before + [pat] + after))}…")
                break

    # ------------------------------------------------------------------ Part 2
    print("\n## 2. Manual agreement on seeded random samples (n = 50 each)\n")
    row("Benchmark (Honcho run)", "Items", "Judge verdict defensible", "Agreement", "Wilson 95% CI", "Judge too lenient", "Judge too strict", "Borderline but accepted")
    row("---", "---", "---", "---", "---", "---", "---", "---")
    review = {}
    for name, stem in (("LongMemEval S", "longmem_s"), ("LoCoMo", "locomo"), ("BEAM 100K (rubric-scored)", "beam_100K")):
        v = json.load(open(os.path.join(root, f"notes/judge_review/{stem}_verdicts.json")))
        s = {it["id"]: it for it in json.load(open(os.path.join(root, f"notes/judge_review/{stem}_sample.json")))}
        items = v["items"]
        agree = sum(1 for r in items.values() if r["agree"])
        lenient = [k for k, r in items.items() if not r["agree"] and float(r["mine"]) < float(r["judge"])]
        strict = [k for k, r in items.items() if not r["agree"] and float(r["mine"]) > float(r["judge"])]
        border = [k for k, r in items.items() if r["agree"] and r["note"].startswith("BORDERLINE")]
        ci = wilson_ci(agree, len(items))
        row(name, len(items), agree, f"{100 * agree / len(items):.0f}%", f"[{100 * ci[0]:.0f}%, {100 * ci[1]:.0f}%]", len(lenient), len(strict), len(border))
        review[name] = (v, s, lenient, strict, border)
    print("\nNet effect on each sample's score if my verdicts replaced the judge's:\n")
    for name, (v, s, lenient, strict, border) in review.items():
        j = mean(float(r["judge"]) for r in v["items"].values())
        m = mean(float(r["mine"]) for r in v["items"].values())
        print(f"- {name}: judge {100 * j:.1f} → mine {100 * m:.1f} ({100 * (m - j):+.1f} points on n=50).")
    for name, (v, s, lenient, strict, border) in review.items():
        print(f"\n### {name}: disagreements\n")
        print(f"Method: {v['method']}\n")
        for k in lenient + strict:
            r, it = v["items"][k], s[k]
            gold = it.get("gold") or "; ".join(it.get("rubric", []))
            print(f"- **{k}** — judge `{r['judge']}`, mine `{r['mine']}` ({'lenient' if k in lenient else 'strict'}).")
            print(f"  - Q: {strip_ws(it['question'], 220)}")
            print(f"  - Gold/rubric: {strip_ws(gold, 260)}")
            print(f"  - Response (start): {strip_ws(it['response'], 300)}")
            print(f"  - Why: {r['note']}")
        if border:
            print(f"\nBorderline items I accepted ({len(border)}):")
            for k in border:
                print(f"- {k}: {v['items'][k]['note'].replace('BORDERLINE but defensible: ', '')}")

    # Scope note: agreement with the rubric is not the same as the rubric being right.
    fm_path = os.path.join(root, "notes/beam_failure_modes.json")
    if os.path.exists(fm_path):
        fm = json.load(open(fm_path, encoding="utf-8"))
        lab = lambda e: e["label"] if isinstance(e, dict) else e  # noqa: E731
        bench = {"key_disputed", "key_value_absent", "key_not_latest", "source_ambiguous"}
        n_all = sum(len(fm[a]) for a in ("abstention", "knowledge_update"))
        n_bench = sum(1 for a in ("abstention", "knowledge_update") for e in fm[a].values() if lab(e) in bench)
        n_judge = sum(1 for e in fm["abstention"].values() if lab(e) == "disclaims_with_context")
        cnt = Counter(lab(e) for a in ("abstention", "knowledge_update") for e in fm[a].values())
        print("\n### What \"agreement\" does not cover\n")
        print("These checks ask whether the judge applied its gold answer or rubric as written. They do not test whether the gold answer is right, "
              "and a random sample of 50 is too small to say much about one ability. For BEAM both gaps matter: reading the conversations behind all "
              f"{n_all} abstention and knowledge-update answers that lost credit at 100K (`06`) found {n_bench} where the fault is on the benchmark's side "
              f"({cnt['key_value_absent']} keyed values that appear in no user message, {cnt['key_not_latest']} keys for which a later user message gives "
              f"a different value, {cnt['source_ambiguous']} where the source messages do not settle the value, and {cnt['key_disputed']} abstention keys "
              f"that say nothing is recorded where a user message states it), and {n_judge} abstentions scored 0 or 0.5 although answers of the same "
              "form scored 1.0.")

    # ------------------------------------------------------------------ Part 3
    print("\n## 3. Whole-run screens\n")
    print("### Judge fallbacks and errors\n")
    row("Run", "Questions", "System/API error answers (scored 0)", "Judge error or string-match fallback", "Note")
    row("---", "---", "---", "---", "---")
    for name, key in (("LongMem S Honcho", "longmem_s"), ("LongMem S baseline", "longmem_s_base"), ("LongMem S Honcho (Gemini)", "longmem_s_gemini")):
        qs = longmem_questions(load(root, key))
        err = sum(1 for q in qs if q.get("error") or (q.get("query_executed") and str(q["query_executed"]["actual_response"]).startswith("ERROR")))
        fb = sum(1 for q in qs if q.get("query_executed") and "Fallback" in q["query_executed"]["judgment"].get("reasoning", ""))
        raw = Counter(q["query_executed"]["judgment"].get("reasoning", "").strip().lower().rstrip(".") for q in qs if q.get("query_executed"))
        row(name, len(qs), err, fb, f"judge outputs: {dict(raw.most_common(3))}")
    for name, key in (("LoCoMo Honcho", "locomo"), ("LoCoMo baseline", "locomo_base")):
        qs = locomo_questions(load(root, key))
        err = sum(1 for q in qs if q["actual_response"].startswith("ERROR"))
        fb = sum(1 for q in qs if "arguments_for_sufficient" not in q["judgment"]) - err
        row(name, len(qs), err, fb, "5 Honcho answers are HTTP 500s from the Honcho server" if err else "")
    for name, key in (("BEAM 100K Honcho", "beam_100K"), ("BEAM 100K baseline", "beam_100K_base"), ("BEAM 500K", "beam_500K"), ("BEAM 1M", "beam_1M"), ("BEAM 10M", "beam_10M")):
        qs = beam_questions(load(root, key))
        err = sum(1 for q in qs if str(q["actual_response"]).startswith(("Error", "ERROR")) or not str(q["actual_response"]).strip())
        fb = sum(1 for q in qs if "Evaluation failed due to error" in str(q.get("reasoning")))
        row(name, len(qs), err, fb, "judge errors are scored 0.0" if fb else "")

    print("\n### LoCoMo: how often the judge's reasoning sets the gold answer aside\n")
    pat = re.compile(r"gold answer (is|may be|might be|could be|appears to be) (wrong|incorrect|inaccurate|not (fully |necessarily )?(supported|true|accurate))|"
                     r"over-?claims?|better(-| )supported|more (accurate|cautious|nuanced) than the gold|gold answer.{0,40}simplistic|does not mention .{0,60} directly", re.I)
    row("Run", "Passed", "…with reasoning that questions or overrides the gold", "Failed", "…with such reasoning")
    row("---", "---", "---", "---", "---")
    for name, key in (("Honcho", "locomo"), ("Haiku alone (1,540 matched)", "locomo_base")):
        qs = [q for q in locomo_questions(load(root, key)) if q["category"] != 5 and "arguments_for_sufficient" in q["judgment"]]
        txt = lambda q: " ".join(str(q["judgment"].get(k, "")) for k in ("reasoning", "arguments_for_sufficient"))  # noqa: E731
        p = [q for q in qs if q["passed"]]
        f = [q for q in qs if not q["passed"]]
        row(name, len(p), sum(1 for q in p if pat.search(txt(q))), len(f), sum(1 for q in f if pat.search(txt(q))))
    print("\n(Keyword screen over the judge's own `reasoning` and `arguments_for_sufficient` text; an indicator of how often the override clauses are in play, not a count of wrong verdicts.)\n")

    print("### LoCoMo: answer length, Honcho vs baseline (1,540 matched questions)\n")
    pairs = locomo_matched_pairs(load(root, "locomo"), load(root, "locomo_base"))
    hl = sorted(len(qh["actual_response"]) for _, qh, _ in pairs)
    bl = sorted(len(qb["actual_response"]) for _, _, qb in pairs)
    print(f"Median answer length: Honcho {hl[len(hl) // 2]:,} characters, baseline {bl[len(bl) // 2]:,}. Gold answers have a median of "
          f"{sorted(len(qh['expected_answer']) for _, qh, _ in pairs)[len(pairs) // 2]} characters.\n")
    row("Answer-length tercile (within each system)", "Honcho pass rate", "Baseline pass rate")
    row("---", "---", "---")
    for i, lab in enumerate(("shortest third", "middle third", "longest third")):
        hs = sorted(pairs, key=lambda p: len(p[1]["actual_response"]))
        bs = sorted(pairs, key=lambda p: len(p[2]["actual_response"]))
        n = len(pairs) // 3
        hseg = hs[i * n:(i + 1) * n] if i < 2 else hs[2 * n:]
        bseg = bs[i * n:(i + 1) * n] if i < 2 else bs[2 * n:]
        row(lab, f"{100 * mean(p[1]['passed'] for p in hseg):.1f}%", f"{100 * mean(p[2]['passed'] for p in bseg):.1f}%")


if __name__ == "__main__":
    main()
