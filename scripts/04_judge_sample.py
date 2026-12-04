#!/usr/bin/env python3
"""Draw the random samples of judged items used for the manual judge audit.

Draws a seeded simple random sample of 50 judged items from each Honcho run:
  - LongMemEval S  (500 judged questions; judge: gpt-4o-2024-08-06)
  - LoCoMo         (1,535 judged questions; the 5 API-error records have no
                    judge call and are excluded; judge: gpt-4o-mini)
  - BEAM 100K      (360 rubric-scored questions; the 40 event-ordering
                    questions are scored by a formula, not a rubric judge)

For every sampled item it writes the question, gold answer / rubric, the
system's response and the judge's verdict to notes/judge_review/, in JSON
(machine-readable, full text) and Markdown (for reading).  The reviewer's own
verdicts go in notes/judge_review/*_verdicts.json and are scored by
04b_judge_agreement.py.

Usage:
    python3 -I scripts/04_judge_sample.py [--root AUDIT_ROOT] [--n 50] [--seed 20261201]
"""
import json
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import beam_questions, load, locomo_questions, longmem_questions, root_from_argv, strip_ws  # noqa: E402


def arg(name, default):
    return type(default)(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default


def locomo_evidence(root):
    """dia_id -> text (with caption) for each conversation, from the LoCoMo dataset."""
    path = os.path.join(root, "sources/locomo_dataset/data/locomo10.json")
    out = {}
    for conv in json.load(open(path)):
        for k, v in conv["conversation"].items():
            if re.fullmatch(r"session_\d+", k):
                date = conv["conversation"].get(k + "_date_time", "")
                for m in v:
                    text = m.get("text", "")
                    if m.get("blip_caption"):
                        text += f" [Image: {m['blip_caption']}]"
                    out[(conv["sample_id"], m["dia_id"])] = f"({date}) {m['speaker']}: {text}"
    return out


def main():
    root = root_from_argv(sys.argv)
    n, seed = arg("--n", 50), arg("--seed", 20261201)
    out_dir = os.path.join(root, "notes/judge_review")
    os.makedirs(out_dir, exist_ok=True)

    # ---------------------------------------------------------------- LongMem S
    rng = random.Random(seed)
    qs = longmem_questions(load(root, "longmem_s"))
    pick = sorted(rng.sample(range(len(qs)), n))
    items = []
    for i in pick:
        q = qs[i]
        items.append({
            "id": f"LM-{q['question_id']}", "question_type": q["question_type"], "abstention": "_abs" in q["question_id"],
            "question": q["query_executed"]["question"], "gold": str(q["query_executed"]["expected_answer"]),
            "response": q["query_executed"]["actual_response"], "judge_passed": q["passed"],
            "judge_raw": q["query_executed"]["judgment"].get("reasoning", ""),
        })
    json.dump(items, open(os.path.join(out_dir, "longmem_s_sample.json"), "w"), indent=1)
    with open(os.path.join(out_dir, "longmem_s_sample.md"), "w") as fh:
        fh.write(f"# LongMemEval S — {n} randomly sampled judged items (seed {seed})\n\n")
        for it in items:
            fh.write(f"## {it['id']} [{it['question_type']}{' ABS' if it['abstention'] else ''}] judge={'PASS' if it['judge_passed'] else 'FAIL'}\n"
                     f"**Q:** {it['question']}\n\n**Gold:** {it['gold']}\n\n**Response:** {it['response']}\n\n")

    # ---------------------------------------------------------------- LoCoMo
    rng = random.Random(seed)
    qs = [q for q in locomo_questions(load(root, "locomo")) if not q["actual_response"].startswith("ERROR")]
    ev = locomo_evidence(root)
    pick = sorted(rng.sample(range(len(qs)), n))
    items = []
    for i in pick:
        q = qs[i]
        ids = []
        for e in q["evidence"]:
            ids += [x.strip() for x in re.split(r"[;,]\s*", e) if x.strip()]
        items.append({
            "id": f"LC-{q['sample_id']}-{q['pos']}", "category": q["category"], "question": q["question"], "gold": q["expected_answer"],
            "evidence": [ev.get((q["sample_id"], e), f"[{e} not found]") for e in ids],
            "response": q["actual_response"], "judge_passed": q["passed"], "judge_reasoning": q["judgment"].get("reasoning", ""),
        })
    json.dump(items, open(os.path.join(out_dir, "locomo_sample.json"), "w"), indent=1)
    with open(os.path.join(out_dir, "locomo_sample.md"), "w") as fh:
        fh.write(f"# LoCoMo — {n} randomly sampled judged items (seed {seed})\n\n")
        for it in items:
            fh.write(f"## {it['id']} [cat {it['category']}] judge={'PASS' if it['judge_passed'] else 'FAIL'}\n**Q:** {it['question']}\n\n"
                     f"**Gold:** {it['gold']}\n\n**Gold evidence:**\n" + "".join(f"- {e}\n" for e in it["evidence"])
                     + f"\n**Response:** {it['response']}\n\n**Judge reasoning:** {it['judge_reasoning']}\n\n")

    # ---------------------------------------------------------------- BEAM 100K
    rng = random.Random(seed)
    qs = [q for q in beam_questions(load(root, "beam_100K")) if q["memory_ability"] != "event_ordering"]
    pick = sorted(rng.sample(range(len(qs)), n))
    items = []
    for i in pick:
        q = qs[i]
        ns = q["nugget_scores"]
        if isinstance(ns, str):
            ns = json.loads(ns)
        items.append({
            "id": f"BM-{q['conversation_id']}-{q['memory_ability']}-{q['idx_in_ability']}", "ability": q["memory_ability"],
            "question": q["question"], "ideal": q.get("answer"), "rubric": q["rubric"], "response": q["actual_response"],
            "judge_score": q["score"], "nugget_scores": [n.get("score") for n in ns],
            "nugget_reasoning": [strip_ws(n.get("reasoning", ""), 400) for n in ns],
        })
    json.dump(items, open(os.path.join(out_dir, "beam_100K_sample.json"), "w"), indent=1)
    with open(os.path.join(out_dir, "beam_100K_sample.md"), "w") as fh:
        fh.write(f"# BEAM 100K — {n} randomly sampled rubric-judged items (seed {seed})\n\n")
        for it in items:
            fh.write(f"## {it['id']} judge score={it['judge_score']}\n**Q:** {it['question']}\n\n**Ideal:** {it['ideal']}\n\n**Rubric / judge nugget scores:**\n"
                     + "".join(f"- [{s}] {r}\n" for r, s in zip(it["rubric"], it["nugget_scores"])) + f"\n**Response:** {it['response']}\n\n")
    print(f"wrote samples of {n} to {out_dir}")


if __name__ == "__main__":
    main()
