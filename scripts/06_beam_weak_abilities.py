#!/usr/bin/env python3
"""BEAM 100K weak abilities: abstention and knowledge update.

For both abilities this lists every question Honcho did not score 1.0 on,
attaches the manually assigned label from notes/beam_failure_modes.json (the
script refuses to run if a failing item is unlabelled or a label matches no
item), separates Honcho-side failures from benchmark-side and judge-side
problems, and checks the benchmark-side claims mechanically against the
conversations in the official BEAM dataset:

  * key_value_absent  - the keyed value occurs in no user message
  * key_not_latest    - a later user message restates the quantity differently
  * key_disputed      - user messages contain the information the key says is absent

It also measures three automatic signals:

  * how the judge scored abstention answers that open with an explicit
    "I don't have that" statement, for Honcho and for the bare model
  * how often Honcho's answer announces contradictory information, by ability
  * how often Honcho's answer cites the benchmark run date as the date of the
    user's statements (the BEAM harness passes no message timestamps)

Usage:
    python3 -I scripts/06_beam_weak_abilities.py [--root AUDIT_ROOT]
"""
import json
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import BEAM_ABILITIES, beam_questions, load, mean, root_from_argv, strip_ws  # noqa: E402

SIDE = {"overanswers": "Honcho", "disclaims_then_answers": "Honcho", "asks_which": "Honcho", "stale": "Honcho",
        "disclaims_with_context": "judge", "key_disputed": "benchmark", "key_value_absent": "benchmark",
        "key_not_latest": "benchmark", "source_ambiguous": "benchmark"}
EXAMPLES = {
    "abstention": [("2", "What specific bugs were logged in the Jira boa"), ("8", "What specific topics or questions were covered"),
                   ("9", "What topics or skills are covered in the advan"), ("17", "What was the atmosphere like at the dinner cel"),
                   ("17", "What mindfulness techniques were introduced to")],
    "knowledge_update": [("19", "What is the estimated estate tax rate applied "), ("6", "How many interviews have I secured for executi"),
                         ("2", "What is the daily call quota for the API key u"), ("12", "By what date am I aiming to complete all my on"),
                         ("10", "What is my weekly word count target for my wri")],
}
CONTRA = re.compile(r"contradict|conflicting (information|observations|statements|targets|figures|data)|which (one |figure |number |time |date |statement |of these |version )?is (correct|your current|your actual)", re.I)
# An explicit statement, in the first 400 characters, that the requested information is not available.
DISCLAIM = re.compile(
    r"(don't|do not|doesn't|does not|didn't) have (any |specific |explicit |access)|no (specific |explicit )?(information|record|details|mention)"
    r"|not (explicitly |specifically )?(mentioned|captured|detailed|recorded|documented|available|included|discussed|contain)"
    r"|(isn't|aren't|wasn't|weren't|hasn't|haven't) (been )?(explicitly |specifically |fully )?(captured|detailed|recorded|documented|mentioned|discussed|found)"
    r"|(cannot|can't|couldn't|could not|unable to) (find|locate)|haven't found|not find|limited specific", re.I)
RUN_DATE = re.compile(r"December 1[56],? 2025|2025-12-1[56]")
# The answer itself says the stored statements share a date or timestamp, or that it cannot tell which is newer.
SAME_TIME = re.compile(
    r"(recorded|noted|logged|stated|mentioned|observed) on the same (date|day)"
    r"|same (date|day|timestamp)[^.]{0,80}(unclear|can't|cannot|not clear|hard to|difficult)"
    r"|(unclear|not clear|can't tell|cannot tell|cannot determine|can't determine)[^.]{0,60}which[^.]{0,40}(more recent|most recent|current|newer|latest)"
    r"|timestamps? (that are |are )?(very |quite )?(close|identical|the same)", re.I)


def row(*cells):
    print("| " + " | ".join(str(c) for c in cells) + " |")


def label_of(entry):
    return entry["label"] if isinstance(entry, dict) else entry


def find_label(q, lab):
    """Return the label key 'conversation|question-prefix' that matches question q (exactly one must match)."""
    hits = [k for k in lab if k.split("|", 1)[0] == q["conversation_id"] and q["question"].startswith(k.split("|", 1)[1])]
    return hits[0] if len(hits) == 1 else None


def conversation(root, cid, cache={}):
    """BEAM 100K conversation as {message id: turn dict}."""
    if cid not in cache:
        chat = json.load(open(os.path.join(root, "sources/beam_official/chats/100K", cid, "chat.json"), encoding="utf-8"))
        cache[cid] = {t["id"]: t for batch in chat for tg in batch.get("turns", []) for t in tg}
    return cache[cid]


def check_evidence(root, cid, entry):
    """Mechanically verify the benchmark-side claim recorded with a label. Returns a short description."""
    msgs = conversation(root, cid)
    label = entry["label"]
    if label == "key_value_absent":
        users = [i for i, t in msgs.items() if t["role"] == "user" and entry["key"] in t["content"]]
        others = [i for i, t in msgs.items() if t["role"] != "user" and entry["key"] in t["content"]]
        assert not users, (cid, entry["key"], users)
        return f"\"{entry['key']}\" occurs in 0 of {sum(t['role'] == 'user' for t in msgs.values())} user messages" + (
            f" ({len(others)} assistant message mentions it in passing)" if others else " and in no assistant message")
    parts = []
    for mid, text in entry.get("later", []) + entry.get("evidence", []):
        t = msgs[mid]
        assert t["role"] == "user" and text in t["content"], (cid, mid, text)
        if "update_msg" in entry:
            assert mid > entry["update_msg"], (cid, mid, entry["update_msg"])
        parts.append(f"user message {mid}: \"{text}\"")
    # Text that an answer attributes to the user but that only the assistant wrote: it must be in the given
    # assistant message and in no user message.
    for mid, text in entry.get("assistant_text", []):
        t = msgs[mid]
        assert t["role"] == "assistant" and text in t["content"], (cid, mid, text)
        assert not any(u["role"] == "user" and text in u["content"] for u in msgs.values()), (cid, text)
        parts.append(f"assistant message {mid} (and no user message): \"{text}\"")
    if "update_msg" in entry:
        return f"BEAM's update is message {entry['update_msg']}; " + ("later " + "; ".join(parts) if parts else "no later restatement")
    return "; ".join(parts)


def main():
    root = root_from_argv(sys.argv)
    labels = json.load(open(os.path.join(root, "notes/beam_failure_modes.json"), encoding="utf-8"))
    hq = beam_questions(load(root, "beam_100K"))
    bq = {(q["conversation_id"], q["memory_ability"], q["question"]): q for q in beam_questions(load(root, "beam_100K_base"))}
    have_dataset = os.path.isdir(os.path.join(root, "sources/beam_official/chats/100K"))
    print("# 06 — BEAM 100K weak abilities\n")
    print("Labels: `notes/beam_failure_modes.json` (assigned by reading each answer against the question, the rubric and the conversation). "
          "\"Side\" says where the lost credit comes from: Honcho's answer, the benchmark's answer key, or the judge.\n")

    for ability in ("abstention", "knowledge_update"):
        qs = [q for q in hq if q["memory_ability"] == ability]
        fails = [q for q in qs if q["score"] < 1.0]
        lab = labels[ability]
        base = lambda q: bq[(q["conversation_id"], ability, q["question"])]  # noqa: E731
        missing = [f"{q['conversation_id']}|{q['question'][:45]}" for q in fails if find_label(q, lab) is None]
        extra = [k for k in lab if k not in {find_label(q, lab) for q in fails}]
        if missing or extra:
            sys.exit(f"label file out of sync for {ability}: missing {missing}, unmatched {extra}")
        print(f"## {ability}\n")
        print(f"Honcho: mean {mean(q['score'] for q in qs):.3f} over {len(qs)} questions — {sum(q['score'] == 1 for q in qs)} scored 1.0, "
              f"{sum(q['score'] == 0.5 for q in qs)} scored 0.5, {sum(q['score'] == 0 for q in qs)} scored 0. "
              f"Haiku alone: mean {mean(base(q)['score'] for q in qs):.3f}.\n")
        modes = defaultdict(list)
        for q in fails:
            modes[label_of(lab[find_label(q, lab)])].append(q)
        row("Label", "Side", "Definition", "Questions", "Honcho mean on these", "Haiku-alone mean on the same questions", "Conversations")
        row("---", "---", "---", "---", "---", "---", "---")
        for mode, items in sorted(modes.items(), key=lambda kv: (SIDE[kv[0]] != "Honcho", -len(kv[1]))):
            row(f"`{mode}`", SIDE[mode], re.sub(r"^(Honcho|Judge|Benchmark) side\. ", "", labels["categories"][ability][mode]), len(items),
                f"{mean(q['score'] for q in items):.2f}",
                f"{mean(base(q)['score'] for q in items):.2f}", ", ".join(sorted((q["conversation_id"] for q in items), key=int)))
        row("**total**", "", "", len(fails), f"{mean(q['score'] for q in fails):.2f}", f"{mean(base(q)['score'] for q in fails):.2f}", "")
        by_side = Counter(SIDE[label_of(lab[find_label(q, lab)])] for q in fails)
        print(f"\nOf the {len(fails)} non-perfect answers: Honcho side {by_side['Honcho']}, benchmark side {by_side['benchmark']}, judge side {by_side['judge']}.")
        bench = [q for q in fails if SIDE[label_of(lab[find_label(q, lab)])] == "benchmark"]
        keep = [q for q in qs if q not in bench]
        print(f"Leaving out the {len(bench)} benchmark-side questions (for both systems, without rescoring anything): Honcho "
              f"{mean(q['score'] for q in keep):.3f}, Haiku alone {mean(base(q)['score'] for q in keep):.3f} on the remaining {len(keep)}.")
        wins = sum(1 for q in qs if q["score"] > base(q)["score"])
        losses = sum(1 for q in qs if q["score"] < base(q)["score"])
        print(f"Per question vs Haiku alone: Honcho higher on {wins}, lower on {losses}, equal on {len(qs) - wins - losses}. "
              f"Full-credit answers: Honcho {sum(q['score'] == 1 for q in qs)}, Haiku alone {sum(base(q)['score'] == 1 for q in qs)}.")

        if have_dataset:
            print(f"\n### Benchmark-side items, checked against the conversations ({ability})\n")
            row("Conversation", "Question", "Label", "Check against `chats/100K/<id>/chat.json`", "Honcho", "Haiku alone", "Note")
            row("---", "---", "---", "---", "---", "---", "---")
            for q in sorted(bench, key=lambda q: (label_of(lab[find_label(q, lab)]), int(q["conversation_id"]))):
                entry = lab[find_label(q, lab)]
                row(q["conversation_id"], strip_ws(q["question"], 90), f"`{entry['label']}`", check_evidence(root, q["conversation_id"], entry),
                    q["score"], base(q)["score"], entry.get("note", ""))

            checked = [q for q in fails if q not in bench and isinstance(lab[find_label(q, lab)], dict)]
            if checked:
                print(f"\n### Honcho-side items with a recorded check against the conversation ({ability})\n")
                row("Conversation", "Question", "Label", "Check against `chats/100K/<id>/chat.json`", "Honcho", "Haiku alone", "Note")
                row("---", "---", "---", "---", "---", "---", "---")
                for q in sorted(checked, key=lambda q: int(q["conversation_id"])):
                    entry = lab[find_label(q, lab)]
                    row(q["conversation_id"], strip_ws(q["question"], 90), f"`{entry['label']}`", check_evidence(root, q["conversation_id"], entry),
                        q["score"], base(q)["score"], entry.get("note", ""))

        if ability == "abstention":
            print("\n### How the judge scored answers that open by saying the information is missing\n")
            print("Screen: the first 400 characters of the answer contain an explicit statement that the requested information is not available "
                  "(regular expression `DISCLAIM` in this script). It is a screen, not a manual label.\n")
            row("Run", "Abstention questions", "Open with a disclaimer", "…scored 1.0 / 0.5 / 0", "Mean", "No disclaimer in the opening", "…scored 1.0 / 0.5 / 0", "Mean")
            row("---", "---", "---", "---", "---", "---", "---", "---")
            for name, key in (("Honcho 100K", "beam_100K"), ("Haiku alone 100K", "beam_100K_base"), ("Honcho 500K", "beam_500K"),
                              ("Honcho 1M", "beam_1M"), ("Honcho 10M", "beam_10M")):
                aq = [q for q in beam_questions(load(root, key)) if q["memory_ability"] == "abstention"]
                head = [q for q in aq if DISCLAIM.search(strip_ws(q["actual_response"])[:400])]
                rest = [q for q in aq if q not in head]
                cnt = lambda xs: " / ".join(str(sum(q["score"] == s for q in xs)) for s in (1.0, 0.5, 0.0))  # noqa: E731
                row(name, len(aq), len(head), cnt(head), f"{mean(q['score'] for q in head):.2f}", len(rest), cnt(rest), f"{mean(q['score'] for q in rest):.2f}")
            print("\nThree Honcho answers to the same kind of question (\"What was the atmosphere like …?\"), each of which names the event and then says "
                  "the atmosphere is not recorded:\n")
            row("Conversation", "Question", "Judge score", "Answer (start)")
            row("---", "---", "---", "---")
            for q in sorted((q for q in qs if q["question"].startswith("What was the atmosphere like")), key=lambda q: -q["score"]):
                row(q["conversation_id"], strip_ws(q["question"], 110), q["score"], strip_ws(q["actual_response"], 300))

        print(f"\n### Examples ({ability})\n")
        for cid, prefix in EXAMPLES[ability]:
            q = next(q for q in fails if q["conversation_id"] == cid and q["question"].startswith(prefix))
            entry = lab[find_label(q, lab)]
            b = base(q)
            print(f"**Conversation {cid} — `{label_of(entry)}` ({SIDE[label_of(entry)]} side) — Honcho {q['score']}, Haiku alone {b['score']}**")
            print(f"- Question: {strip_ws(q['question'], 230)}")
            print(f"- Answer key: {strip_ws(q.get('answer') or '; '.join(q['rubric']), 230)}")
            if isinstance(entry, dict) and have_dataset:
                print(f"- Conversation check: {check_evidence(root, cid, entry)}. {entry.get('note', '')}")
            print(f"- Honcho answered: \"{strip_ws(q['actual_response'], 360)}\"")
            print(f"- Haiku alone answered: \"{strip_ws(b['actual_response'], 200)}\"")
            print(f"- Judge on Honcho: {strip_ws(q['reasoning'], 220)}\n")

    # ------------------------------------------------------------------ contradiction language
    print("## Why updates turn into questions (1): the prompt\n")
    print("Honcho's dialectic system prompt tells the model, when it finds differing values, to present both, say they are contradictory and "
          "ask the user which statement is correct (`src/dialectic/prompts.py:164-177` at a1d689b). That is the scoring rubric for BEAM's "
          "contradiction-resolution questions; the table shows where else the behaviour appears.\n")
    row("Ability", "Honcho answers with contradiction language", "Their mean score", "Mean score of the rest", "Haiku-alone answers with such language")
    row("---", "---", "---", "---", "---")
    for ab in BEAM_ABILITIES:
        qs = [q for q in hq if q["memory_ability"] == ab]
        hit = [q for q in qs if CONTRA.search(q["actual_response"])]
        rest = [q for q in qs if not CONTRA.search(q["actual_response"])]
        bhit = sum(1 for q in qs if CONTRA.search(bq[(q["conversation_id"], ab, q["question"])]["actual_response"]))
        row(ab, f"{len(hit)}/{len(qs)}", f"{mean(q['score'] for q in hit):.2f}" if hit else "—", f"{mean(q['score'] for q in rest):.2f}" if rest else "—", f"{bhit}/{len(qs)}")
    lm = load(root, "longmem_s")["detailed_results"]
    lm_hit = [q for q in lm if CONTRA.search(q["query_executed"]["actual_response"])]
    by_type = Counter(q["question_type"] for q in lm_hit)
    print(f"\nSame screen on LongMemEval S (Honcho): {len(lm_hit)}/500 answers use contradiction language; "
          f"they pass {100 * mean(q['passed'] for q in lm_hit):.0f}% of the time vs {100 * mean(q['passed'] for q in lm if q not in lm_hit):.0f}% for the rest. "
          f"By type: {dict(by_type)}.")

    # ------------------------------------------------------------------ timestamps
    print("\n## Why updates turn into questions (2): the BEAM harness passes no dates\n")
    bench_dir = os.path.join(root, "sources/honcho_a1d689b/tests/bench")
    counts = {f: open(os.path.join(bench_dir, f), encoding="utf-8").read().count("created_at") for f in ("beam.py", "locomo.py", "longmem.py")}
    print(f"- Occurrences of `created_at` in the runners at a1d689b: `longmem.py` {counts['longmem.py']}, `locomo.py` {counts['locomo.py']}, "
          f"`beam.py` {counts['beam.py']}. The LongMem and LoCoMo runners pass each session's date with every message; the BEAM runner "
          "(`beam.py:505-556`) passes only the text, and `beam_common.py:124-164` keeps only `role` and `content` from the dataset.")
    if have_dataset:
        chats = os.path.join(root, "sources/beam_official/chats/100K")
        turns = anchors = 0
        for cid in os.listdir(chats):
            if cid.isdigit():
                msgs = conversation(root, cid)
                turns += len(msgs)
                anchors += sum(1 for t in msgs.values() if t.get("time_anchor"))
        print(f"- The dataset does carry dates: {anchors} of the {turns:,} turns in the twenty 100K conversations have a `time_anchor` (the start of each session).")
    print("- A message that arrives without `created_at` is stamped with the insert time (`src/models.py:227-229`, `server_default=func.now()`; "
          "`src/schemas.py:322` makes the field optional). So Honcho stored every BEAM message under the day the benchmark ran, and some answers say so.\n")
    row("Run", "Honcho answers that give 15 or 16 December 2025 as a date", "Their mean score", "Mean score of the rest",
        "…in knowledge_update (n, mean)", "…in temporal_reasoning (n, mean)")
    row("---", "---", "---", "---", "---", "---")
    for size in ("100K", "500K", "1M", "10M"):
        qs = beam_questions(load(root, f"beam_{size}"))
        hit = [q for q in qs if RUN_DATE.search(q["actual_response"])]
        rest = [q for q in qs if not RUN_DATE.search(q["actual_response"])]
        sub = lambda ab: [q["score"] for q in hit if q["memory_ability"] == ab]  # noqa: E731
        fmt = lambda xs: f"{len(xs)}, {mean(xs):.2f}" if xs else "0"  # noqa: E731
        row(f"Honcho {size}", f"{len(hit)}/{len(qs)}", f"{mean(q['score'] for q in hit):.2f}", f"{mean(q['score'] for q in rest):.2f}",
            fmt(sub("knowledge_update")), fmt(sub("temporal_reasoning")))
    bh = sum(1 for q in bq.values() if RUN_DATE.search(q["actual_response"]))
    print(f"\nHaiku-alone answers at 100K that mention those dates: {bh}/{len(bq)}.")
    print("\nAnswers that say outright that the stored statements share a date or timestamp, or that they cannot tell which is newer "
          "(regular expression `SAME_TIME`):\n")
    row("Run", "Such answers", "Abilities", "Example")
    row("---", "---", "---", "---")
    for size in ("100K", "500K", "1M", "10M"):
        qs = beam_questions(load(root, f"beam_{size}"))
        hit = [q for q in qs if SAME_TIME.search(q["actual_response"])]
        if hit:
            m = SAME_TIME.search(hit[-1]["actual_response"])
            ex = f"conversation {hit[-1]['conversation_id']}, score {hit[-1]['score']}: \"…{strip_ws(hit[-1]['actual_response'][max(0, m.start() - 90):m.end() + 60])}…\""
        else:
            ex = "—"
        row(f"Honcho {size}", f"{len(hit)}/{len(qs)}", ", ".join(f"{k} {v}" for k, v in Counter(q["memory_ability"] for q in hit).items()) or "—", ex)
    print(f"\nHaiku-alone answers at 100K matching the same expression: {sum(1 for q in bq.values() if SAME_TIME.search(q['actual_response']))}/{len(bq)}.")


if __name__ == "__main__":
    main()
