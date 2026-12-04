#!/usr/bin/env python3
"""Like-for-like checks: did Honcho and the baseline answer the same questions
with the same information?

Sections
  A. LoCoMo  - question sets, matched-question gap, image captions, transcript
               injection into Honcho's prompt
  B. LongMem - question sets for S / Oracle / M, the M-vs-S comparison
  C. BEAM    - question sets at 100K, baseline truncation, instruction-following
               path, missing baselines at 500K/1M/10M

Needs: the two benchmark repos under sources/, the LoCoMo dataset
(sources/locomo_dataset) and the BEAM dataset (sources/beam_official), plus the
`tiktoken` package (same tokenizer the Honcho harness uses: o200k_base).

Usage:
    python3 -I scripts/02_like_for_like.py [--root AUDIT_ROOT]
"""
import json
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (BEAM_ABILITIES, beam_questions, load, locomo_matched_pairs,  # noqa: E402
                    locomo_questions, longmem_questions, mcnemar_exact, mean, root_from_argv)

try:
    import tiktoken
    _ENC = tiktoken.get_encoding("o200k_base")

    def ntok(text):
        # Same call as tests/bench/*_common.py::calculate_tokens at commit a1d689b
        return len(_ENC.encode(text, disallowed_special=(_ENC.special_tokens_set - {"<|endoftext|>"})))
except Exception:  # pragma: no cover - reported in the output
    ntok = None


def row(*cells):
    print("| " + " | ".join(str(c) for c in cells) + " |")


def section_locomo(root):
    print("## A. LoCoMo\n")
    h, b = load(root, "locomo"), load(root, "locomo_base")
    hq, bq = locomo_questions(h), locomo_questions(b)

    print("### A1. Question sets\n")
    row("Category id", "Honcho run", "Baseline run")
    row("---", "---", "---")
    hc, bc = Counter(q["category"] for q in hq), Counter(q["category"] for q in bq)
    for cat in (1, 2, 3, 4, 5):
        row(cat, hc.get(cat, 0), bc.get(cat, 0))
    row("**total**", len(hq), len(bq))
    pairs = locomo_matched_pairs(h, b)
    print(f"\nAfter dropping category 5 from the baseline, all {len(pairs)} questions pair one-to-one "
          "(same conversation, same order, identical question text, category and gold answer — asserted).\n")

    print("### A2. Published comparison vs matched-question comparison\n")
    hp = [q["passed"] for q in hq]
    bp_all = [q["passed"] for q in bq]
    bp_m = [qb["passed"] for _, _, qb in pairs]
    bp_adv = [q["passed"] for q in bq if q["category"] == 5]

    def macro(data, keep=lambda q: True):
        return mean(mean(q["passed"] for q in c["question_results"] if keep(q)) for c in data["detailed_results"])

    row("Comparison", "Honcho", "Haiku alone", "Gap (points)")
    row("---", "---", "---", "---")
    row("As shown on the evals page", "89.9", "75.6", "14.3")
    row("Raw files, runner's own statistic (per-conversation mean), baseline on all 1,986", f"{100 * macro(h):.2f}",
        f"{100 * macro(b):.2f}", f"{100 * (macro(h) - macro(b)):.2f}")
    row("Same 1,540 questions, per-conversation mean", f"{100 * macro(h):.2f}", f"{100 * macro(b, lambda q: q['category'] != 5):.2f}",
        f"{100 * (macro(h) - macro(b, lambda q: q['category'] != 5)):.2f}")
    row("Same 1,540 questions, pooled", f"{100 * mean(hp):.2f} ({sum(hp)}/{len(hp)})", f"{100 * mean(bp_m):.2f} ({sum(bp_m)}/{len(bp_m)})",
        f"{100 * (mean(hp) - mean(bp_m)):.2f}")
    print(f"\nBaseline on the 446 adversarial questions it alone was asked: {sum(bp_adv)}/{len(bp_adv)} = {100 * mean(bp_adv):.2f}%.")
    tab = Counter((qh["passed"], qb["passed"]) for _, qh, qb in pairs)
    b01, b10 = tab[(True, False)], tab[(False, True)]
    print(f"Paired outcome on the 1,540: both pass {tab[(True, True)]}, Honcho only {b01}, baseline only {b10}, "
          f"neither {tab[(False, False)]}; net +{b01 - b10} questions; exact McNemar p = {mcnemar_exact(b01, b10):.2e}.")
    err = [q for q in hq if q["actual_response"].startswith("ERROR")]
    print(f"Honcho answers that are API errors counted as failures: {len(err)} (all `{err[0]['actual_response'][:40]}…`)." if err else "")

    print("\n### A3. Image captions: given to Honcho, withheld from the baseline\n")
    ds_path = os.path.join(root, "sources/locomo_dataset/data/locomo10.json")
    ds = json.load(open(ds_path))
    cap = {}
    row("Conversation", "Turns", "Turns with a caption", "Tokens incl. captions (mine)", "Honcho file `total_tokens`", "Tokens text only (mine)", "Baseline file `total_tokens`")
    row("---", "---", "---", "---", "---", "---", "---")
    ht = {c["sample_id"]: c["total_tokens"] for c in h["detailed_results"]}
    bt = {c["sample_id"]: c["total_tokens"] for c in b["detailed_results"]}
    tot_turns = tot_caps = 0
    all_equal = True
    for conv in ds:
        sid, c = conv["sample_id"], conv["conversation"]
        keys = sorted([k for k in c if re.fullmatch(r"session_\d+", k)], key=lambda x: int(x.split("_")[1]))
        with_cap = text_only = n = ncap = 0
        for k in keys:
            for m in c[k]:
                n += 1
                has = bool(m.get("blip_caption"))
                ncap += has
                cap[(sid, m["dia_id"])] = has
                if ntok:
                    text = m.get("text", "")
                    with_cap += ntok(f"{text}\n\n[Image shared: {m['blip_caption']}]" if has else text)
                    text_only += ntok(text)
        tot_turns += n
        tot_caps += ncap
        if ntok:
            all_equal &= (with_cap == ht[sid] and text_only == bt[sid])
        row(sid, n, ncap, with_cap if ntok else "n/a", ht[sid], text_only if ntok else "n/a", bt[sid])
    print(f"\n{tot_caps} of {tot_turns} turns ({100 * tot_caps / tot_turns:.1f}%) carry an image caption. "
          + ("My token counts equal the files' `total_tokens` for all 10 conversations in both columns: "
             f"{all_equal}." if ntok else "tiktoken not installed: token replication skipped."))
    share = 1 - sum(bt.values()) / sum(ht.values())
    print(f"Caption text is {100 * share:.1f}% of the tokens Honcho ingested ({sum(ht.values()):,} vs {sum(bt.values()):,}).\n")

    def uses_caption(sample_id, q):
        ids = []
        for e in q["evidence"]:
            ids += [x.strip() for x in re.split(r"[;,]\s*", e) if x.strip()]
        return any(cap.get((sample_id, e), False) for e in ids)

    row("Question group (1,540 matched)", "n", "Honcho", "Haiku alone", "Gap (points)")
    row("---", "---", "---", "---", "---")
    for name, keep in (("gold evidence includes a captioned turn", True), ("no captioned turn in gold evidence", False)):
        sub = [(qh, qb) for sid, qh, qb in pairs if uses_caption(sid, qh) == keep]
        ha, ba = mean(qh["passed"] for qh, _ in sub), mean(qb["passed"] for _, qb in sub)
        row(name, len(sub), f"{100 * ha:.1f}% ({sum(qh['passed'] for qh, _ in sub)})", f"{100 * ba:.1f}% ({sum(qb['passed'] for _, qb in sub)})",
            f"{100 * (ha - ba):+.1f}")

    print("\n### A4. The whole transcript was inside Honcho's prompt\n")
    md = h["metadata"]["dialectic_settings"]
    print(f"- Run metadata: `DIALECTIC.SESSION_HISTORY_MAX_TOKENS = {md['SESSION_HISTORY_MAX_TOKENS']}`, "
          f"`THINKING_BUDGET_TOKENS = {md['THINKING_BUDGET_TOKENS']}`, `MAX_TOOL_ITERATIONS = {md['MAX_TOOL_ITERATIONS']}`.")
    print(f"- Largest conversation (Honcho's own count, o200k tokens): {max(ht.values()):,}; smallest: {min(ht.values()):,}. "
          f"All {sum(v <= md['SESSION_HISTORY_MAX_TOKENS'] for v in ht.values())}/10 fit under the limit.")
    print(f"- The product default at the benchmark commit is 16,384 (`src/config.py:307-309`), which would hold "
          f"{sum(v <= 16384 for v in ht.values())}/10 conversations in full. One Honcho session holds the whole LoCoMo conversation "
          "(`tests/bench/locomo.py:396-397, 414-452`).")
    n_sh = sum(1 for q in hq if re.search(r"session history", q["actual_response"], re.I))
    print(f"- Honcho answers that explicitly cite \"session history\": {n_sh}/{len(hq)} "
          f"(in {len({q['sample_id'] for q in hq if re.search(r'session history', q['actual_response'], re.I)})}/10 conversations).")
    st = load(root, "locomo_stats")["aggregated_stats"]
    print(f"- Stats file: mean dialectic input tokens per question = {st['dialectic_chat_input_tokens']['mean']:,.0f} "
          f"(min {st['dialectic_chat_input_tokens']['min']:,.0f}); of which cache-read {st['dialectic_chat_cache_read_input_tokens']['mean']:,.0f}, "
          f"uncached {st['dialectic_chat_uncached_input_tokens']['mean']:,.0f}. Mean conversation size = {mean(ht.values()):,.0f} tokens.")
    print("- Code path: `tests/bench/locomo.py:555-557` passes `session=session_id`; `src/dialectic/core.py::_initialize_session_history` "
          "appends up to that many tokens of session messages to the system prompt.\n")

    print("### A5. Category labels: what each category id actually contains\n")
    print("Honcho's names come from `tests/bench/locomo_common.py:33-39`. The official meaning comes from the LoCoMo authors' code "
          "(`task_eval/evaluation.py:208-213`: ids 2, 3, 4 are \"single-hop, temporal, open-domain\", id 1 is \"multi-hop\"; "
          "`task_eval/gpt_utils.py:243-244`: id 2 gets the \"Use DATE of CONVERSATION\" instruction; `task_eval/hf_llm_utils.py:251-252`: "
          "a comment names id 2 temporal and id 5 adversarial; `task_eval/evaluation_stats.py:98` prints ids in the order 4, 1, 2, 3, 5). "
          "The code does not say which of ids 3 and 4 is single-hop and which is open-domain; the dataset columns and the paper's counts "
          "below settle that. The dataset columns are computed from `locomo10.json`.\n")
    row("Category id", "Questions", "Honcho / page label", "Official meaning", "Start with \"When\"", "Mean evidence turns", "≥2 evidence turns",
        "Contain \"would\" or \"likely\"", "Honcho", "Haiku alone", "Gap (points)")
    row("---", "---", "---", "---", "---", "---", "---", "---", "---", "---", "---")
    feats = defaultdict(lambda: {"n": 0, "when": 0, "ev": 0, "multi": 0, "would": 0})
    for conv in ds:
        for q in conv["qa"]:
            f = feats[q["category"]]
            ids = []
            for e in q.get("evidence", []):
                ids += [x.strip() for x in re.split(r"[;,]\s*", e) if x.strip()]
            f["n"] += 1
            f["when"] += q["question"].strip().lower().startswith("when")
            f["ev"] += len(ids)
            f["multi"] += len(ids) >= 2
            f["would"] += bool(re.search(r"\b(would|likely)\b", q["question"], re.I))
    from common import LOCOMO_HONCHO_LABELS, LOCOMO_OFFICIAL_LABELS
    for cat in (1, 2, 3, 4):
        f = feats[cat]
        sub = [(qh, qb) for _, qh, qb in pairs if qh["category"] == cat]
        kh, kb = sum(qh["passed"] for qh, _ in sub), sum(qb["passed"] for _, qb in sub)
        row(cat, f["n"], LOCOMO_HONCHO_LABELS[cat], LOCOMO_OFFICIAL_LABELS[cat], f"{100 * f['when'] / f['n']:.0f}%", f"{f['ev'] / f['n']:.2f}",
            f"{100 * f['multi'] / f['n']:.0f}%", f"{100 * f['would'] / f['n']:.0f}%", f"{100 * kh / len(sub):.1f}% ({kh}/{len(sub)})",
            f"{100 * kb / len(sub):.1f}% ({kb}/{len(sub)})", f"{100 * (kh - kb) / len(sub):+.1f}")
    f = feats[5]
    row(5, f["n"], LOCOMO_HONCHO_LABELS[5], LOCOMO_OFFICIAL_LABELS[5], f"{100 * f['when'] / f['n']:.0f}%", f"{f['ev'] / f['n']:.2f}",
        f"{100 * f['multi'] / f['n']:.0f}%", f"{100 * f['would'] / f['n']:.0f}%", "not run", f"{100 * mean(bp_adv):.1f}% ({sum(bp_adv)}/{len(bp_adv)})", "—")
    print()
    locomo_paper_check(root, {cat: feats[cat]["n"] for cat in (1, 2, 3, 4, 5)})


def locomo_paper_check(root, id_counts):
    """A5, second half: test the category mapping against the LoCoMo paper.

    The paper (arXiv 2402.17753v1) gives the number of questions of each type in the first,
    50-conversation release.  The public file (locomo10.json) is a 10-conversation subset of
    that release (sources/locomo_dataset/README.MD line 24), so shares should be similar, not
    equal.  This tries every way of assigning the four non-adversarial type names to ids 1-4
    and reports which assignment fits the paper's shares best.
    """
    from itertools import permutations
    path = os.path.join(root, "sources/web/arxiv_2402.17753v1.txt")
    if not os.path.exists(path):
        print("LoCoMo paper text not found (`sources/web/arxiv_2402.17753v1.txt`); run `sh scripts/fetch_sources.sh`. Paper cross-check skipped.\n")
        return
    lines = open(path, encoding="utf-8").read().split("\n")
    pats = (("single-hop", "single-hop retrieval"), ("multi-hop", "multi-hop retrieval"), ("temporal", "temporal reasoning"),
            ("open-domain", "open domain knowledge"), ("adversarial", "adversarial"))
    paper, where = {}, {}
    list_line = header_line = None
    for i, line in enumerate(lines, 1):
        for name, pat in pats:
            m = re.match(rf"# questions\. {pat} \| ([\d,]+) ", line)
            if m:
                paper[name], where[name] = int(m.group(1).replace(",", "")), i
        if list_line is None and re.search(r"\(1\) Single-hop.*\(2\) Multi-hop.*\(3\) Temporal.*\(4\) Open-domain.*\(5\) Adversarial", line):
            list_line = i
        if header_line is None and line.startswith("Single Hop | Multi Hop | Temporal | Open Domain | Adversarial | Overall"):
            header_line = i
    if len(paper) != 5:
        print("Could not parse the five question counts from the LoCoMo paper text; paper cross-check skipped.\n")
        return
    p_tot, d_tot = sum(paper.values()), sum(id_counts.values())
    print(f"**Cross-check against the LoCoMo paper** (`sources/web/arxiv_2402.17753v1.txt`). The paper counts {p_tot:,} questions in its first, "
          f"50-conversation release (lines {min(where.values())}-{max(where.values())}); the public file is a 10-conversation subset of it "
          f"(`sources/locomo_dataset/README.MD` line 24), with {d_tot:,} questions.\n")
    row("Type (paper's name)", "Paper: questions", "Paper: share", "Public file: id with that meaning in the authors' code", "Public file: questions", "Public file: share")
    row("---", "---", "---", "---", "---", "---")
    official = {"single-hop": 4, "multi-hop": 1, "temporal": 2, "open-domain": 3, "adversarial": 5}
    for name, _ in pats:
        cid = official[name]
        row(name, f"{paper[name]:,}", f"{100 * paper[name] / p_tot:.1f}%", cid, id_counts[cid], f"{100 * id_counts[cid] / d_tot:.1f}%")

    def misfit(assign):  # total absolute difference in share, in points, over the five types
        return sum(abs(100 * paper[n] / p_tot - 100 * id_counts[c] / d_tot) for n, c in assign.items())

    names4 = ("single-hop", "multi-hop", "temporal", "open-domain")
    ranked = sorted(((misfit({**dict(zip(names4, perm)), "adversarial": 5}), perm) for perm in permutations((1, 2, 3, 4))))
    honcho = (1, 2, 3, 4)   # the harness: 1 single_hop, 2 multi_hop, 3 temporal, 4 commonsense (= the paper's open-domain type)
    off = tuple(official[n] for n in names4)
    rank_of = {perm: r for r, (_, perm) in enumerate(ranked, 1)}
    print(f"\nTrying all 24 ways to give the four names to ids 1-4 (adversarial fixed on id 5), and adding up the differences in share:\n")
    row("Assignment (ids for single-hop, multi-hop, temporal, open-domain)", "Total difference in share (points)", "Rank of 24")
    row("---", "---", "---")
    row(f"authors' code: {off}", f"{misfit({**dict(zip(names4, off)), 'adversarial': 5}):.1f}", rank_of[off])
    row(f"second-best fit: {ranked[1][1]}", f"{ranked[1][0]:.1f}", 2)
    row(f"Honcho harness names: {honcho}", f"{misfit({**dict(zip(names4, honcho)), 'adversarial': 5}):.1f}", rank_of[honcho])
    print(f"\n- The best-fitting assignment is {ranked[0][1]}; it is{'' if ranked[0][1] == off else ' NOT'} the one the authors' code implies. "
          "The second-best fit only swaps multi-hop and temporal (ids 1 and 2), and on those two the authors' code is explicit. "
          "Every assignment that puts single-hop on id 4 and open-domain on id 3 beats every assignment that does not: "
          f"{max(m for m, perm in ranked if perm[0] == 4 and perm[3] == 3):.1f} points at worst against "
          f"{min(m for m, perm in ranked if not (perm[0] == 4 and perm[3] == 3)):.1f} at best.")
    if list_line:
        print(f"- The paper's text lists the five types numbered (1) to (5) in the order single-hop, multi-hop, temporal, open-domain, "
              f"adversarial (line {list_line})"
              + (f", and its result tables use the same column order (line {header_line})" if header_line else "")
              + ". The harness's docstring lists the categories 1 to 5 in that same order and gives the paper as its reference "
              "(`tests/bench/locomo_common.py:6-15`, with \"Commonsense/World knowledge\" for open-domain), and `CATEGORY_NAMES` follows it. "
              "The public data file is not numbered that way: the authors' own stats script prints ids in the order 4, 1, 2, 3, 5 "
              "(`task_eval/evaluation_stats.py:98`), which under the mapping above is the paper's column order. So the harness's names "
              "match the paper's prose and not the data file's `category` field.")
    print()


def section_longmem(root):
    print("## B. LongMemEval\n")
    ids = {k: [q["question_id"] for q in longmem_questions(load(root, k))] for k in
           ("longmem_s", "longmem_s_base", "longmem_oracle", "longmem_oracle_base", "longmem_m", "longmem_s_gemini", "longmem_s_gemini_base")}
    base = set(ids["longmem_s"])
    row("File", "Questions", "Same ID set as S-Honcho", "Subset of S")
    row("---", "---", "---", "---")
    for k, v in ids.items():
        row(k, len(v), set(v) == base, set(v) <= base)
    s = {q["question_id"]: q for q in longmem_questions(load(root, "longmem_s"))}
    sb = {q["question_id"]: q for q in longmem_questions(load(root, "longmem_s_base"))}
    tab = Counter((s[i]["passed"], sb[i]["passed"]) for i in s)
    print(f"\nS, Honcho vs Haiku alone (same 500 questions): both pass {tab[(True, True)]}, Honcho only {tab[(True, False)]}, "
          f"baseline only {tab[(False, True)]}, neither {tab[(False, False)]}; exact McNemar p = {mcnemar_exact(tab[(True, False)], tab[(False, True)]):.1e}.")

    print("\n### B1. LongMem M (the \"<2% drop-off\" claim)\n")
    m = longmem_questions(load(root, "longmem_m"))
    types = Counter(q["question_type"] for q in m)
    s_same = [s[q["question_id"]] for q in m]
    print(f"- M file: {len(m)} questions, types {dict(types)}; {sum(1 for q in m if not q['query_executed']['actual_response'])} "
          f"of {len(m)} have an empty `actual_response`; metadata has no deriver/dialectic/dream settings "
          f"(keys: {sorted(load(root, 'longmem_m')['metadata'].keys())}).")
    pm, ps = sum(q["passed"] for q in m), sum(q["passed"] for q in s_same)
    print(f"- M score: {pm}/{len(m)} = {100 * pm / len(m):.1f}%. S score on the *same {len(m)} question IDs*: {ps}/{len(m)} = {100 * ps / len(m):.1f}%. "
          f"S score on all 500 (what the blog compares against): 90.4%.")
    t2 = Counter((s[q["question_id"]]["passed"], q["passed"]) for q in m)
    print(f"- Paired on those {len(m)}: pass in both {t2[(True, True)]}, S only {t2[(True, False)]}, M only {t2[(False, True)]}, neither {t2[(False, False)]}; "
          f"exact McNemar p = {mcnemar_exact(t2[(True, False)], t2[(False, True)]):.2f}.")

    print("\n### B2. Per-question-type harness behaviour and config differences\n")
    n_asst = sum(1 for q in s.values() if q["question_type"] == "single-session-assistant")
    print(f"- `tests/bench/longmem.py:439-440,546-581,661-662,717-723`: for `single-session-assistant` questions the harness observes, "
          f"dreams over and queries the *assistant* peer instead of the user peer. Affects {n_asst}/500 S questions.")
    for k in ("longmem_s", "longmem_oracle", "longmem_s_gemini"):
        md = load(root, k)["metadata"]
        print(f"- {k}: dream ENABLED={md['dream_settings']['ENABLED']}, batch tokens={md['deriver_settings']['REPRESENTATION_BATCH_MAX_TOKENS']}, "
              f"deriver={md['deriver_settings']['MODEL']}, dialectic={md['dialectic_settings']['MODEL']}")
    print()


def beam_messages(chat):
    """Flatten a BEAM chat.json the way tests/bench/beam_common.py::extract_messages_from_chat_data does (100K-1M layout)."""
    msgs = []
    for batch in chat:
        for tg in batch.get("turns", []):
            for t in tg:
                msgs.append(t)
    return msgs


def flatten_ids(src):
    if src is None:
        return []
    if isinstance(src, dict):
        out = []
        for v in src.values():
            out += flatten_ids(v)
        return out
    if isinstance(src, list):
        out = []
        for v in src:
            out += flatten_ids(v)
        return out
    return [src]


def section_beam(root):
    print("## C. BEAM\n")
    h, b = load(root, "beam_100K"), load(root, "beam_100K_base")
    hq, bq = beam_questions(h), beam_questions(b)
    key = lambda q: (q["conversation_id"], q["memory_ability"], q["question"])  # noqa: E731
    print(f"### C1. 100K question sets\n\nHoncho {len(hq)} questions, baseline {len(bq)}; identical (conversation, ability, question) sets: "
          f"{sorted(map(key, hq)) == sorted(map(key, bq))}.\n")

    print("### C2. The 100K baseline did not always have the full conversation\n")
    chats = os.path.join(root, "sources/beam_official/chats/100K")
    if not ntok or not os.path.isdir(chats):
        print("SKIPPED: needs tiktoken and sources/beam_official.\n")
        return
    LIMIT = 140000  # tests/bench/beam_baseline.py:138 (max_tokens default), applied at line 360
    hs = defaultdict(list)
    bs = defaultdict(list)
    for q in hq:
        hs[q["conversation_id"]].append(q)
    for q in bq:
        bs[q["conversation_id"]].append(q)
    row("Conv", "Messages", "Transcript tokens (o200k)", "Over 140,000?", "Messages dropped from the start", "Tokens dropped", "Honcho", "Baseline", "Gap")
    row("---", "---", "---", "---", "---", "---", "---", "---", "---")
    truncated, dropped_ids = set(), {}
    conv_tokens = {}
    data_ok = True
    for cid in sorted(hs, key=int):
        chat = json.load(open(os.path.join(chats, cid, "chat.json")))
        msgs = beam_messages(chat)
        conv_rec = next(c for c in b["detailed_results"] if c["conversation_id"] == cid)
        data_ok &= (len(msgs) == conv_rec["total_messages"])
        toks = [ntok(f"{'User' if m['role'] == 'user' else 'Assistant'}: {m['content']}\n") for m in msgs]
        total = sum(toks)
        conv_tokens[cid] = total
        start = 0
        if total > LIMIT:  # replicate beam_baseline.py lines 166-174
            running = total
            for i, t in enumerate(toks):
                if running <= LIMIT:
                    break
                running -= t
                start = i + 1
            truncated.add(cid)
        dropped_ids[cid] = {m.get("id") for m in msgs[:start]}
        hm, bm = mean(q["score"] for q in hs[cid]), mean(q["score"] for q in bs[cid])
        row(cid, len(msgs), f"{total:,}", "**yes**" if total > LIMIT else "no", start, f"{sum(toks[:start]):,}", f"{hm:.3f}", f"{bm:.3f}", f"{hm - bm:+.3f}")
    print(f"\nMessage counts equal the baseline file's `total_messages` in every conversation: {data_ok}. "
          f"{len(truncated)} of {len(hs)} conversations exceed the limit, so the baseline lost their earliest messages.\n")
    # Could the model have taken the long conversations whole?  Claude counts tokens differently from o200k; the
    # LongMem S baseline file records both for 500 prompts, which gives a conversion factor.
    lb = longmem_questions(load(root, "longmem_s_base"))
    ratio = sum(int(q["query_executed"]["input_tokens"]) for q in lb) / sum(q["total_context_tokens"] for q in lb)
    over = sorted((c for c in truncated if conv_tokens[c] * ratio > 200000), key=int)
    errors = sum(1 for q in bq if q["actual_response"].startswith("ERROR") or not q["actual_response"].strip())
    print(f"The baseline result file does not record the truncation (the runner only prints it and writes a one-line notice into the prompt, "
          "`beam_baseline.py:176-189`), so it is inferred from the committed code and the conversation sizes. Supporting check: in the LongMem S "
          f"baseline file Claude's billed input tokens are {ratio:.3f}× the harness's o200k count, so the truncated conversations would be about "
          + ", ".join(f"{conv_tokens[c] * ratio / 1000:.0f}K" for c in sorted(truncated, key=int))
          + f" Claude tokens if sent whole; {len(over)} of them (conversations {', '.join(over)}) would exceed the 200,000-token window the "
          f"blog gives for Haiku (`sources/web/Benchmarking-Honcho.llms.md` line 166), yet the baseline file contains {errors} error answers. "
          f"The limit of 140,000 o200k tokens is about {LIMIT * ratio / 1000:.0f}K Claude tokens. The runner's own docstring gives the reason for "
          "the limit: it assumes Claude counts about 30% more tokens than o200k and leaves room for the prompt and question "
          f"(`beam_baseline.py:146-148`); at 30% more, {sum(1 for c in truncated if conv_tokens[c] * 1.3 > 200000)} of the "
          f"{len(truncated)} would exceed 200,000.\n")

    row("Conversations", "Questions", "Honcho", "Haiku alone", "Gap (points)")
    row("---", "---", "---", "---", "---")
    for name, ids in (("baseline truncated", truncated), ("baseline saw everything", set(hs) - truncated), ("all 20 (published)", set(hs))):
        hh = [q["score"] for c in ids for q in hs[c]]
        bb = [q["score"] for c in ids for q in bs[c]]
        row(f"{name} ({len(ids)})", len(hh), f"{mean(hh):.4f}", f"{mean(bb):.4f}", f"{100 * (mean(hh) - mean(bb)):+.1f}")
    # How much of the published gap is earned in each group (the two parts add up to the whole gap).
    n_all = sum(len(v) for v in hs.values())
    part = {name: (sum(q["score"] for c in ids for q in hs[c]) - sum(q["score"] for c in ids for q in bs[c])) / n_all
            for name, ids in (("truncated", truncated), ("full", set(hs) - truncated))}
    whole = part["truncated"] + part["full"]
    print(f"\nOf the {100 * whole:.1f}-point overall gap, {100 * part['truncated']:.1f} points ({100 * part['truncated'] / whole:.0f}%) are earned "
          f"in the {len(truncated)} truncated conversations, which hold {100 * sum(len(hs[c]) for c in truncated) / n_all:.0f}% of the questions, "
          f"and {100 * part['full']:.1f} points in the other {len(hs) - len(truncated)}.")

    print("\nPer ability, gap (Honcho − baseline, points) on the two groups, with the baseline's own score in each:\n")
    row("Ability", "Gap, truncated convs", "Gap, untruncated convs", "Baseline truncated", "Baseline untruncated")
    row("---", "---", "---", "---", "---")
    full = set(hs) - truncated
    for ab in BEAM_ABILITIES:
        def sc(src, ids):
            return mean(q["score"] for c in ids for q in src[c] if q["memory_ability"] == ab)
        row(ab, f"{100 * (sc(hs, truncated) - sc(bs, truncated)):+.1f}", f"{100 * (sc(hs, full) - sc(bs, full)):+.1f}",
            f"{100 * sc(bs, truncated):.1f}", f"{100 * sc(bs, full):.1f}")

    # Did the dropped messages contain the evidence?  Uses source_chat_ids from the official probing questions.
    # This is the test that could have disproved the truncation: if the baseline had really seen the whole
    # conversation, it should do about as well on questions about the dropped part as on the rest.
    lost, kept = [], []
    groups = defaultdict(list)   # "all" / "some" / "none" of the source messages dropped -> [(ability, baseline score, Honcho score)]
    for cid in truncated:
        pq = json.load(open(os.path.join(chats, cid, "probing_questions", "probing_questions.json")))
        src = {(ab, q["question"]): flatten_ids(q.get("source_chat_ids")) for ab, qs in pq.items() for q in qs}
        hmap = {(q["memory_ability"], q["question"]): q["score"] for q in hs[cid]}
        for q in bs[cid]:
            ids = src.get((q["memory_ability"], q["question"]), [])
            if not ids:
                continue
            (lost if any(i in dropped_ids[cid] for i in ids) else kept).append(q["score"])
            g = "all" if all(i in dropped_ids[cid] for i in ids) else "some" if any(i in dropped_ids[cid] for i in ids) else "none"
            groups[g].append((q["memory_ability"], q["score"], hmap[(q["memory_ability"], q["question"])]))
    print(f"\nWithin the {len(truncated)} truncated conversations (questions that list source message ids): baseline mean score "
          f"{mean(lost):.3f} when at least one source message was dropped (n={len(lost)}) vs {mean(kept):.3f} when all were kept (n={len(kept)}).\n")
    print("The same questions, split by how many of their source messages fall in the dropped part "
          "(message ids in `chat.json` are 0-based positions, and `source_chat_ids` use the same numbering):\n")
    row("Source messages dropped", "Questions", "Baseline", "Baseline scores of exactly 0", "Honcho")
    row("---", "---", "---", "---", "---")
    for g, label in (("all", "all of them"), ("some", "some of them"), ("none", "none of them")):
        rs = groups[g]
        row(label, len(rs), f"{mean(r[1] for r in rs):.3f}", sum(1 for r in rs if r[1] == 0), f"{mean(r[2] for r in rs):.3f}")
    print("\nQuestions whose source messages were all dropped, by ability:\n")
    row("Ability", "Questions", "Baseline", "Honcho")
    row("---", "---", "---", "---")
    for ab in BEAM_ABILITIES:
        rs = [r for r in groups["all"] if r[0] == ab]
        if rs:
            row(ab, len(rs), f"{mean(r[1] for r in rs):.3f}", f"{mean(r[2] for r in rs):.3f}")
    echo = sum(1 for c in truncated for q in bs[c] if re.search(r"truncat", q["actual_response"], re.I))
    print(f"\nBaseline answers in the truncated conversations that mention the truncation notice (\"truncat…\"): {echo} of "
          f"{sum(len(bs[c]) for c in truncated)}. So no answer states the truncation outright; the evidence is the score pattern above.\n")

    # The truncated conversations are also the longest ones.  Two checks on whether length alone could explain their larger gap.
    longest_full = max(conv_tokens[c] for c in full)
    shortest_cut = min(conv_tokens[c] for c in truncated)
    pts = [(conv_tokens[c], mean(q["score"] for q in hs[c]) - mean(q["score"] for q in bs[c])) for c in full]
    mx, my = mean(x for x, _ in pts), mean(y for _, y in pts)
    r = sum((x - mx) * (y - my) for x, y in pts) / (sum((x - mx) ** 2 for x, _ in pts) * sum((y - my) ** 2 for _, y in pts)) ** 0.5
    none = groups["none"]
    mix = Counter(a for a, _, _ in none)
    expected = sum(k * (mean(q["score"] for c in full for q in hs[c] if q["memory_ability"] == a)
                        - mean(q["score"] for c in full for q in bs[c] if q["memory_ability"] == a)) for a, k in mix.items()) / len(none)
    print("**Length is confounded with truncation.** "
          f"Every truncated conversation is longer than every untruncated one ({shortest_cut:,} tokens against {longest_full:,} at most), "
          "so these files cannot show what a baseline with the full text would have scored on the six. Two checks on whether length alone "
          "explains their larger gap:\n")
    print(f"- Across the {len(full)} untruncated conversations ({min(conv_tokens[c] for c in full):,} to {longest_full:,} tokens) the correlation "
          f"between conversation length and the Honcho − baseline gap is r = {r:+.2f}: no sign that the gap grows with length inside that range.")
    print(f"- The {len(none)} questions in truncated conversations whose source messages were all kept show a gap of "
          f"{100 * (mean(r_[2] for r_ in none) - mean(r_[1] for r_ in none)):+.1f} points. They are weighted toward contradiction_resolution "
          f"({mix['contradiction_resolution']}) and instruction_following ({mix['instruction_following']}); the untruncated conversations' "
          f"gap on the same mix of abilities is {100 * expected:+.1f} points. The difference between those two figures is not explained by dropped "
          f"source messages; with {len(none)} questions it may be chance, length, or context that the kept messages depend on.\n")

    # Gap on untruncated conversations excluding the two abilities with non-memory confounds
    excl = {"contradiction_resolution", "instruction_following"}
    hh = [q["score"] for c in full for q in hs[c] if q["memory_ability"] not in excl]
    bb = [q["score"] for c in full for q in bs[c] if q["memory_ability"] not in excl]
    print(f"On the {len(full)} untruncated conversations, excluding contradiction_resolution (answer format given in Honcho's prompt) and "
          f"instruction_following (answered by a different pipeline, see C3): Honcho {mean(hh):.4f} vs baseline {mean(bb):.4f} "
          f"(gap {100 * (mean(hh) - mean(bb)):+.1f} points, n={len(hh)}).\n")

    print("### C3. Instruction-following questions bypass the dialectic\n")
    row("Run", "Questions", "instruction_following questions", "Expected dialectic calls if bypassed", "`dialectic_chat` calls in stats file")
    row("---", "---", "---", "---", "---")
    for size in ("100K", "500K", "1M", "10M"):
        qs = beam_questions(load(root, f"beam_{size}"))
        n_if = sum(1 for q in qs if q["memory_ability"] == "instruction_following")
        st = load(root, f"beam_{size}_stats")["aggregated_stats"]
        row(f"BEAM {size}", len(qs), n_if, len(qs) - n_if, st["dialectic_chat_input_tokens"]["count"])
    print("\nCode: `tests/bench/beam.py:316-358` — for `ability == \"instruction_following\"` the answer is generated by "
          "`self.judge_model` (default `anthropic/claude-sonnet-4.5`, line 171-173) from `get_context`, with an extra system prompt; "
          "`beam_baseline.py:222-243` gives the baseline no such prompt and uses Haiku 4.5.\n")

    print("### C4. Baselines at 500K / 1M / 10M\n")
    present = sorted(f for f in os.listdir(os.path.join(root, "sources/honcho-benchmarks/a1d689b")) if "baseline" in f and f.startswith("beam"))
    print(f"BEAM baseline files in the repo: {present}. No baseline exists for 500K, 1M or 10M, and none can be derived from the published files.\n")


def main():
    root = root_from_argv(sys.argv)
    print("# 02 — Like-for-like checks\n")
    section_locomo(root)
    section_longmem(root)
    section_beam(root)


if __name__ == "__main__":
    main()
