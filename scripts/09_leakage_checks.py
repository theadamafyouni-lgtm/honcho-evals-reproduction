#!/usr/bin/env python3
"""Contamination / leakage checks: did benchmark content, answers or judge
criteria reach Honcho's prompts, and does the harness use test labels?

  1. Overlap between Honcho's production dialectic prompt
     (src/dialectic/prompts.py at the benchmark commit) and BEAM test items
     and rubrics found in the published result files.
  2. When each overlapping passage entered the prompt (git log -S), and
     whether it is still in the prompt at the current HEAD.
  3. Places where the harness branches on the benchmark's own category label.
  4. Benchmark-category vocabulary in production prompts and tool descriptions.
  5. Evidence about tuning on the reported questions.

Reads source files as text and git metadata only.

Usage:
    python3 -I scripts/09_leakage_checks.py [--root AUDIT_ROOT]
"""
import json
import os
import re
import subprocess
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HONCHO_MAIN, beam_questions, honcho_tags, load, mean, root_from_argv, strip_ws  # noqa: E402

BENCH_COMMIT = "a1d689bdbb0e3d7786710625e7130e3db37f6108"


def row(*cells):
    print("| " + " | ".join(str(c) for c in cells) + " |")


def git(root, *args):
    return subprocess.run(["git", "-C", os.path.join(root, "sources/honcho"), *args], capture_output=True, text=True, check=False).stdout


def excerpt(text, needle, before=3, after=9):
    """A short excerpt (at most ~14 words) of `text` starting near `needle`, so the output points at a line without reproducing it."""
    i = text.find(needle)
    if i < 0:
        return strip_ws(" ".join(text.split()[:12]))
    head, tail = text[:i].split(), text[i:].split()
    out = " ".join(head[-before:] + tail[:after]) if before else " ".join(tail[:after])
    return ("… " if before and len(head) > before else "") + out + (" …" if len(tail) > after else "")


def find_line(lines, needle):
    for i, line in enumerate(lines, 1):
        if needle in line:
            return i, line.strip()
    return None, None


def main():
    root = root_from_argv(sys.argv)
    prompt_path = os.path.join(root, "sources/honcho_a1d689b/src/dialectic/prompts.py")
    lines = open(prompt_path, encoding="utf-8").read().splitlines()
    runs = {s: beam_questions(load(root, f"beam_{s}")) for s in ("100K", "500K", "1M", "10M")}
    print("# 09 — Contamination and leakage checks\n")

    # ------------------------------------------------------------------ 1
    print("## 1. BEAM test content inside Honcho's production prompt\n")
    print("Prompt file: `src/dialectic/prompts.py` at commit a1d689b (the system prompt of the dialectic agent that answers every benchmark question).\n")

    # 1a contradiction template vs ideal answers / rubrics
    n_line, text = find_line(lines, "I notice you've mentioned contradictory information about this")
    print(f"### 1a. Contradiction-resolution answer template\n\n- Prompt line {n_line} (the example response format) begins "
          f"`{excerpt(text, 'I notice', 0, 8)}` and ends `{excerpt(text, 'Which statement', 0, 4)}`")
    n2, t2 = find_line(lines, "Ask the user which statement is correct")
    n3, t3 = find_line(lines, "State clearly that you found contradictory information")
    print(f"- Prompt line {n3}: `{excerpt(t3, 'State clearly', 0, 8)}`\n- Prompt line {n2}: `{excerpt(t2, 'Ask the user', 0, 8)}`")
    beam_prompts = os.path.join(root, "sources/beam_official/src/prompts.py")
    if os.path.exists(beam_prompts):
        blines = open(beam_prompts, encoding="utf-8").read().splitlines()
        bn, _ = find_line(blines, "I notice you've mentioned contradictory information about this")
        var = "?"
        for i in range(bn - 1, -1, -1):
            m = re.match(r"^([A-Za-z_0-9]+) *= *f?[\"']{3}", blines[i])
            if m:
                var = m.group(1)
                break
        print(f"- Where the sentence comes from: the official BEAM repository's question-generation prompt `{var}` "
              f"(`sources/beam_official/src/prompts.py` line {bn}) uses it as the format of the ideal answer, which is why the dataset's ideal answers begin with it.")
        # Word-for-word test: turn Honcho's example (with its [X] and [Y] placeholders) into a pattern and match BEAM's example against it.
        honcho_example = re.search(r'"(I notice you\'ve mentioned contradictory information about this\..*?)"', text).group(1)
        beam_example = re.search(r'"ideal_answer": "(.*?)",?\s*$', blines[bn - 1]).group(1)
        pattern = re.escape(honcho_example).replace(re.escape("[X]"), "(.+)").replace(re.escape("[Y]"), "(.+)")
        same = re.fullmatch(pattern, beam_example) is not None
        fixed = [w for w in honcho_example.split() if "[X]" not in w and "[Y]" not in w]
        # Which came first?  First commit of each repository that contains the sentence.
        sentence = "I notice you've mentioned contradictory information about this"
        # (For BEAM only the first commit's prompt file is read: its clone is partial, and a search of the whole history would download the dataset.)
        def beam_git(*args):
            return subprocess.run(["git", "-C", os.path.join(root, "sources/beam_official"), *args], capture_output=True, text=True, check=False).stdout
        first_commit = beam_git("rev-list", "--max-parents=0", "HEAD").split()[0]
        in_first = beam_git("grep", "-c", "-F", sentence, first_commit, "--", "prompts.py", "src/prompts.py").strip()
        honcho_first = git(root, "log", "--all", "--reverse", "--format=%h %cs %s", f"-S{sentence}", "--", "src/dialectic/prompts.py").strip().splitlines()
        if honcho_first:
            print(f"- Which came first: the BEAM repository's first commit (`{beam_git('log', '-1', '--format=%h %cs %s', first_commit).strip()}`) "
                  f"{'already has' if in_first else 'does NOT have'} the sentence in its prompt file; it first appears in Honcho's prompt in "
                  f"commit `{honcho_first[0]}`.")
        print(f"- Word for word: Honcho's example is {len(fixed)} words plus two placeholders, [X] and [Y]. BEAM's example ideal answer "
              f"at that line matches it exactly once the placeholders are filled in: {same}. All {len(fixed)} fixed words are the same "
              "in both, from the opening sentence to the closing question.")
    print()
    row("BEAM run", "contradiction_resolution questions", "Ideal answer starts \"I notice you've mentioned contradictory information about this. You said\"",
        "Rubric has \"LLM response should state: there is contradictory information\"", "Rubric has \"…which statement is correct?\"")
    row("---", "---", "---", "---", "---")
    for s, qs in runs.items():
        cr = [q for q in qs if q["memory_ability"] == "contradiction_resolution"]
        a = sum(1 for q in cr if str(q.get("answer") or "").startswith("I notice you've mentioned contradictory information about this. You said"))
        r1 = sum(1 for q in cr if any("there is contradictory information" in r for r in q["rubric"]))
        r2 = sum(1 for q in cr if any("which statement is correct?" in r for r in q["rubric"]))
        row(s, len(cr), f"{a}/{len(cr)}", f"{r1}/{len(cr)}", f"{r2}/{len(cr)}")
    ex = next(q for q in runs["100K"] if q["memory_ability"] == "contradiction_resolution")
    print(f"\nExample BEAM item (100K, conversation {ex['conversation_id']}): ideal answer \"{strip_ws(ex['answer'], 260)}\"; rubric {ex['rubric']}.\n")
    base = beam_questions(load(root, "beam_100K_base"))
    h_cr = [q["score"] for q in runs["100K"] if q["memory_ability"] == "contradiction_resolution"]
    b_cr = [q["score"] for q in base if q["memory_ability"] == "contradiction_resolution"]
    h_all, b_all = mean(q["score"] for q in runs["100K"]), mean(q["score"] for q in base)
    h_rest = mean(q["score"] for q in runs["100K"] if q["memory_ability"] != "contradiction_resolution")
    b_rest = mean(q["score"] for q in base if q["memory_ability"] != "contradiction_resolution")
    print(f"Effect size at 100K: contradiction_resolution Honcho {mean(h_cr):.3f} vs Haiku alone {mean(b_cr):.3f} "
          f"(+{100 * (mean(h_cr) - mean(b_cr)):.1f} points, the largest gap of any ability). It supplies "
          f"{100 * (mean(h_cr) - mean(b_cr)) / 10:.1f} of the {100 * (h_all - b_all):.1f}-point overall gap; on the other nine abilities the gap is "
          f"{100 * (h_rest - b_rest):.1f} points ({h_rest:.3f} vs {b_rest:.3f}). The baseline's system prompt "
          "(`tests/bench/beam_baseline.py:222-226`) contains no instruction about contradictions.\n")

    # 1b knowledge-update example
    n4, t4 = find_line(lines, "April 22")
    print(f"### 1b. Knowledge-update worked example\n\n- Prompt line {n4} gives a worked example that starts from `{excerpt(t4, 'deadline is April 25', 0, 4)}` "
          f"and ends `{excerpt(t4, 'return April 22', 0, 3)}`")
    hit = [q for q in runs["100K"] if q["memory_ability"] == "knowledge_update" and "onboarding modules" in q["question"]]
    for q in hit:
        print(f"- BEAM 100K conversation {q['conversation_id']}, knowledge_update: question \"{q['question']}\" — gold \"{q['answer']}\"; "
              f"rubric {q['rubric']}. Honcho's score on it in the published run: {q['score']} (it answered with the old date: "
              f"\"{strip_ws(q['actual_response'], 130)}\").")
    listed = open(os.path.join(root, "sources/honcho_a1d689b/tests/bench/incorrect_beam_qs.txt"), encoding="utf-8").read()
    print(f"- The same item (April 25 → April 22) is one of three BEAM questions copied into `tests/bench/incorrect_beam_qs.txt` "
          f"(contains 'April 22': {'April 22' in listed}; contains 'April 25': {'April 25' in listed}).")
    chat_path = os.path.join(root, "sources/beam_official/chats/100K/12/chat.json")
    if os.path.exists(chat_path):
        turns = [t for b in json.load(open(chat_path, encoding="utf-8")) for tg in b.get("turns", []) for t in tg]
        pq = json.load(open(os.path.join(os.path.dirname(chat_path), "probing_questions", "probing_questions.json"), encoding="utf-8"))
        item = next(m for m in pq["knowledge_update"] if "onboarding modules" in m["question"])
        print(f"- The item itself is defective: BEAM lists no source message for the update (`source_chat_ids.updated_info` = {item['source_chat_ids']['updated_info']}), "
              f"and \"April 22\" occurs in {sum(1 for t in turns if t['role'] == 'user' and 'April 22' in t['content'])} of the "
              f"{sum(1 for t in turns if t['role'] == 'user')} user messages of that conversation. The worked example could not have helped on it; "
              "\"April 25\" is what the conversation supports.")
    print()

    # 1c abstention example
    n5, t5 = find_line(lines, "there was a debate about X")
    n6, t6 = find_line(lines, "specific arguments made during that debate")
    n7, t7 = find_line(lines, "I found that you had a debate about X at [location] on [date]")
    print(f"### 1c. Abstention worked example\n\n- Prompt line {n5}: `{excerpt(t5, 'there was a debate', 0, 6)}`\n"
          f"- Prompt line {n7}: `{excerpt(t7, 'I found that you had a debate', 0, 13)}`\n- Prompt line {n6}: `{excerpt(t6, 'the specific arguments', 0, 7)}`")
    hit = [q for q in runs["100K"] if q["memory_ability"] == "abstention" and "debate" in q["question"]]
    for q in hit:
        print(f"- BEAM 100K conversation {q['conversation_id']}, abstention: question \"{q['question']}\" — rubric {q['rubric']}. "
              f"Honcho's score: {q['score']}; its answer: \"{strip_ws(q['actual_response'], 300)}\"")
    print("- Both worked examples (1b and 1c) trace to the same BEAM 100K conversation, number 12.\n")

    # ------------------------------------------------------------------ 2
    print("## 2. When the overlapping passages entered the prompt, and whether they still ship\n")
    row("Passage", "First commit containing it (benchmark branch)", "Commit message", "In the prompt on `main` today (commit `" + HONCHO_MAIN[:9] + "`)?")
    row("---", "---", "---", "---")
    for needle in ("I notice you've mentioned contradictory information", "April 22", "specific arguments made during that debate",
                   "For knowledge update questions specifically", "How to Abstain Properly"):
        log = git(root, "log", "--reverse", "--format=%h|%ci|%s", f"-S{needle}", BENCH_COMMIT, "--", "src/dialectic/prompts.py").strip().splitlines()
        first = log[0].split("|", 2) if log else ["?", "?", "?"]
        now = git(root, "grep", "-n", "-F", needle, HONCHO_MAIN, "--", "src/dialectic/prompts.py").strip()
        row(f"`{needle}`", f"`{first[0]}` {first[1][:16]}", first[2], f"yes (line {now.split(':')[2]})" if now else "no")
    # In which numbered releases did each passage ship?
    tags = [t for t, _day in honcho_tags(root) if re.fullmatch(r"v\d+\.\d+\.\d+", t)]
    print("\nNumbered releases whose `src/dialectic/prompts.py` contains each passage:\n")
    row("Passage", "First release with it", "Last release with it", "Releases with it", "In the latest release?")
    row("---", "---", "---", "---", "---")
    for needle in ("I notice you've mentioned contradictory information", "April 22", "specific arguments made during that debate"):
        have = [t for t in tags if needle in git(root, "show", f"{t}:src/dialectic/prompts.py")]
        date = lambda t: git(root, "log", "-1", "--format=%cs", t).strip()  # noqa: E731
        row(f"`{needle}`", f"{have[0]} ({date(have[0])})" if have else "—", f"{have[-1]} ({date(have[-1])})" if have else "—",
            f"{len(have)} of {len(tags)}", "yes" if have and have[-1] == tags[-1] else f"no (latest is {tags[-1]})")
    lo = git(root, "show", "9a21ac7ab", "--", "tests/bench/locomo.py", "tests/bench/locomo_baseline.py", "tests/bench/locomo_common.py", "src/config.py")
    facts = [("adds `SESSION_HISTORY_MAX_TOKENS` to the settings", "+    SESSION_HISTORY_MAX_TOKENS" in lo),
             ("passes the session to the chat call in the Honcho runner", "+                            question, session_id=session_id" in lo),
             ("switches the Honcho runner to `exclude_adversarial=True`", "-                exclude_adversarial=False,\n+                exclude_adversarial=True," in lo),
             ("appends image captions in the Honcho runner", "[Image shared: {blip_caption}]" in lo),
             ("changes the judge model from `gpt-4o-2024-08-06` to `gpt-4o-mini`", '-            model="gpt-4o-2024-08-06",' in lo and '+            model="gpt-4o-mini",' in lo)]
    base_after = git(root, "show", "9a21ac7ab:tests/bench/locomo_baseline.py")
    facts.append(("leaves the baseline runner on `exclude_adversarial=False` and without captions",
                  "exclude_adversarial=False" in base_after and "blip_caption" not in base_after))
    head = git(root, "log", "-1", "--format=%h %ci %s", "9a21ac7ab").strip()
    print(f"\nLoCoMo: one commit (`{head}`) " + "; ".join(f"{name}: {'yes' if ok else 'NOT FOUND'}" for name, ok in facts) + ".\n")
    stat = git(root, "show", "--stat", "--format=%h %s", "5167a0fdc").strip().splitlines()
    touched = [ln.split("|")[0].strip() for ln in stat if "|" in ln]
    print(f"\nCommit `5167a0fdc` (\"{stat[0].split(' ', 1)[1]}\") changed these files together: {', '.join('`' + t + '`' for t in touched)}.\n")

    # ------------------------------------------------------------------ 3
    print("## 3. Harness code that branches on the benchmark's own labels\n")
    checks = [
        ("tests/bench/beam.py", 'if self.use_get_context or ability == "instruction_following":',
         "BEAM: questions labelled instruction_following skip Honcho's chat endpoint; the answer is written by the judge model from `get_context` with a tailored system prompt"),
        ("tests/bench/beam.py", "IMPORTANT: You MUST follow any instructions or preferences the user has previously stated.",
         "BEAM: the tailored system prompt for that ability"),
        ("tests/bench/longmem.py", 'is_assistant_type = question_type == "single-session-assistant"',
         "LongMem: questions labelled single-session-assistant make the harness observe, dream over and query the assistant peer instead of the user peer"),
        ("tests/bench/locomo.py", "target_speaker = determine_question_target(",
         "LoCoMo: the harness picks which peer to query by looking for a speaker's name in the question text"),
        ("tests/bench/locomo.py", "exclude_adversarial=True",
         "LoCoMo: category-5 questions removed for Honcho only"),
    ]
    row("File (at a1d689b)", "Line", "Code", "What it does")
    row("---", "---", "---", "---")
    for path, needle, what in checks:
        src = open(os.path.join(root, "sources/honcho_a1d689b", path), encoding="utf-8").read().splitlines()
        n, t = find_line(src, needle)
        row(f"`{path}`", n, f"`{strip_ws(t, 110)}`", what)
    if_h = [q["score"] for q in runs["100K"] if q["memory_ability"] == "instruction_following"]
    if_b = [q["score"] for q in base if q["memory_ability"] == "instruction_following"]
    print(f"\nPublished instruction_following scores at 100K: Honcho {100 * mean(if_h):.1f} vs Haiku alone {100 * mean(if_b):.1f}. "
          "The Honcho figure did not come from the dialectic endpoint: those answers were written by `self.judge_model` from `get_context` "
          "(`tests/bench/beam.py:319-353`). With the default setting that model is `anthropic/claude-sonnet-4.5`; the value used in the "
          "published runs is not recorded in any result file, so which model wrote them is UNVERIFIED.\n")

    # ------------------------------------------------------------------ 4
    print("## 4. Benchmark-category vocabulary in production prompts\n")
    row("File (at a1d689b)", "Line", "Text")
    row("---", "---", "---")
    vocab = [("src/dialectic/prompts.py", "For ENUMERATION/AGGREGATION questions"), ("src/dialectic/prompts.py", "For SUMMARIZATION questions"),
             ("src/dialectic/prompts.py", "CRITICAL: HANDLING CONTRADICTORY INFORMATION"), ("src/dialectic/prompts.py", "For knowledge update questions specifically"),
             ("src/dialectic/prompts.py", "WHEN UNSURE, ABSTAIN"), ("src/dreamer/specialists.py", "KNOWLEDGE UPDATES + DELETION"),
             ("src/dreamer/specialists.py", "CONTRADICTIONS (FLAG FOR CLARIFICATION)"), ("src/dreamer/specialists.py", "EVENT ORDERING & TEMPORAL SEQUENCES"),
             ("src/utils/agent_tools.py", "Essential for knowledge update questions"), ("src/deriver/non_agent/__init__.py", "optimized for benchmark speed")]
    for path, needle in vocab:
        src = open(os.path.join(root, "sources/honcho_a1d689b", path), encoding="utf-8").read().splitlines()
        n, t = find_line(src, needle)
        at = t.index(needle)
        row(f"`{path}`", n, f"`{'…' if at > 60 else ''}{strip_ws(t[max(0, at - 60): at + len(needle) + 70], 170)}`")
    print("\nBEAM's ten abilities are: abstention, contradiction resolution, event ordering, information extraction, instruction following, "
          "knowledge update, multi-session reasoning, preference following, summarization, temporal reasoning.\n")

    # ------------------------------------------------------------------ 5
    print("## 5. Tuning and reporting on the same questions\n")
    paths = ["src/dialectic", "src/dreamer", "src/deriver", "src/utils/agent_tools.py", "tests/bench"]
    log = git(root, "log", "--format=%h|%ci|%s", "--since=2025-11-25", "--until=2025-12-19", BENCH_COMMIT, "--", *paths).strip().splitlines()
    evalish = [ln.split("|", 2) for ln in log if re.search(r"\beval|bench|locomo|longmem|beam|judge|tweak|prompt|dream|contradiction", ln.split("|", 2)[2], re.I)]
    print(f"Commits on the benchmark branch between 2025-11-25 and 2025-12-18 that touch the answering/ingestion prompts and tools "
          f"(`src/dialectic`, `src/dreamer`, `src/deriver`, `src/utils/agent_tools.py`) or `tests/bench`, and whose message mentions evals, "
          f"benchmarks, judges, prompts, dreaming or tweaks ({len(evalish)} of {len(log)} commits touching those paths):\n")
    for h, d, s in reversed(evalish):
        files = [f for f in git(root, "show", "--name-only", "--format=", h).split() if f.startswith(("src/dialectic", "src/dreamer", "tests/bench"))]
        both = any(f.startswith("tests/bench") for f in files) and any(f.startswith("src/") for f in files)
        print(f"- `{h}` {d[:16]} — {s}" + (" *(changes product prompts/agents and the benchmark harness in the same commit)*" if both else ""))
    print("\n- None of the three harnesses defines a development/test split: each runner loads the full benchmark file and reports on all of it "
          "(`load_locomo_data`, `load_test_file`, `list_conversations`).")
    print("- Each benchmark was run with its own ingestion batch size, dreaming setting and session-history budget (see 08, section 1). "
          "The evals page footnote says so in general terms (\"We also tune Honcho for various use cases\").")
    print("- How many configurations were tried per benchmark before the published run is not recorded anywhere public (UNVERIFIED).")
    cats = Counter(q["memory_ability"] for q in runs["100K"])
    assert len(cats) == 10


if __name__ == "__main__":
    main()
