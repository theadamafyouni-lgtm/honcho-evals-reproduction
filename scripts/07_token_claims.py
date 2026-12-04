#!/usr/bin/env python3
"""Token and cost claims: homepage vs evals page vs blog vs raw stats files.

Published claims checked
  homepage   "60-90% token savings"                          (sources/web/honcho.dev.txt)
  evals page LongMem S 89% fewer (11.4% of context), LoCoMo 52% fewer,
             BEAM 100K 16% fewer; bundle tokenEfficiency for BEAM 500K/1M/10M
  blog       "median 5%, mean 11%", "$115 -> $18.40 -> $47.15", "0.5% at 10M"

Raw material: per-question `token_efficiency` blocks in the LongMem result
files and the `*_stats_*.json` metric dumps (dialectic, dreamer, deriver).

Usage:
    python3 -I scripts/07_token_claims.py [--root AUDIT_ROOT] [--beam-sizes]
`--beam-sizes` also tokenises the 500K/1M/10M BEAM conversations (slow: the
10M set is ~100M tokens) to report actual rather than nominal context sizes.
"""
import json
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import beam_questions, load, longmem_questions, mean, percentile, root_from_argv  # noqa: E402

# Public list prices used only for the cost illustrations below (USD per million input tokens).
# Claude Haiku 4.5: $1.00 input, cache read $0.10, 5-minute cache write $1.25 (Anthropic pricing page).
HAIKU_IN, HAIKU_CACHE_READ = 1.00, 0.10


def row(*cells):
    print("| " + " | ".join(str(c) for c in cells) + " |")


def st(stats, name, field="mean"):
    return stats["aggregated_stats"][name][field] if name in stats["aggregated_stats"] else float("nan")


def total(stats, name):
    a = stats["aggregated_stats"].get(name)
    return a["mean"] * a["count"] if a else 0.0


def main():
    root = root_from_argv(sys.argv)
    pub = json.load(open(os.path.join(root, "notes/published_numbers.json")))
    print("# 07 — Token and cost claims\n")

    # ------------------------------------------------------------------ claims
    print("## Claims as published\n")
    row("Where", "Claim", "Source")
    row("---", "---", "---")
    row("Homepage", "\"60-90% Token savings\" under \"Open Benchmarks — Verify on GitHub\"", "`sources/web/honcho.dev.txt` lines 201-206")
    row("Evals page", f"LongMem S: {100 - pub['longmem']['S']['tokenEfficiency']:.0f}% fewer tokens (uses {pub['longmem']['S']['tokenEfficiency']}% of context)", "bundle `E.S.tokenEfficiency`")
    row("Evals page", f"LoCoMo: {pub['locomo_fewer_tokens_headline']} fewer tokens (efficiency {pub['locomo_token_efficiency_pct']}%)", "bundle, `Ju` call in LoCoMo section")
    for s in ("100K", "500K", "1M", "10M"):
        te = pub["beam"][s]["tokenEfficiency"]
        row("Evals page", f"BEAM {s}: {100 - te:.1f}% fewer tokens (efficiency {te}%)", f"bundle `v[\"{s}\"].tokenEfficiency`")
    row("Evals page", f"LongMem Oracle efficiency {pub['longmem']['Oracle']['tokenEfficiency']}% (i.e. 2.6× the context)", "bundle `E.Oracle.tokenEfficiency`")
    row("Blog", "LongMem S: \"median 5%, mean 11%\"; \"~12,650 of the ~115,000 available tokens\"; BEAM 10M \"0.5%\"", "`Benchmarking-Honcho.llms.md` l.49, l.223")
    print("\nThe homepage range (60-90%) contains one of the three headline figures on the evals page (89%); the other two (52%, 16%) are below it.\n")

    # ------------------------------------------------------------------ LongMem S
    print("## LongMem S\n")
    d = load(root, "longmem_s")
    qs = longmem_questions(d)
    te = [q["query_executed"]["token_efficiency"] for q in qs if q["query_executed"] and q["query_executed"].get("token_efficiency")]
    ratios = sorted(t["efficiency_ratio"] for t in te)
    used = [t["tokens_used"] for t in te]
    avail = [t["total_available_tokens"] for t in te]
    base = load(root, "longmem_s_base")
    b_in = [q["query_executed"]["input_tokens"] for q in longmem_questions(base) if q["query_executed"]]
    stats = load(root, "longmem_s_stats")
    row("Quantity", "Value", "Source")
    row("---", "---", "---")
    row("Mean of per-question ratio (tokens used / tokens available)", f"{100 * mean(ratios):.2f}%", "result file, recomputed")
    row("Median ratio", f"{100 * percentile(ratios, 50):.2f}%", "recomputed")
    row("Questions where Honcho used more tokens than the whole haystack (ratio > 1)", sum(r > 1 for r in ratios), "recomputed")
    row("Mean tokens used by the dialectic (Claude tokens, uncached input)", f"{mean(used):,.0f}", "result file")
    row("Mean haystack size counted with o200k_base (the denominator)", f"{mean(avail):,.0f}", "result file")
    row("Mean input tokens the Haiku baseline was actually billed", f"{mean(b_in):,.0f}", "baseline file `input_tokens`")
    row("Ratio against the baseline's actual input tokens", f"{100 * mean(used) / mean(b_in):.2f}%", "recomputed")
    row("Cache-read tokens in this run", f"{total(stats, 'dialectic_chat_cache_read_input_tokens'):,.0f}", "stats file")
    row("Deriver (ingestion) LLM calls", f"{stats['aggregated_stats']['minimal_deriver_llm_call_duration']['count']:,} "
        f"({stats['aggregated_stats']['minimal_deriver_llm_call_duration']['count'] / len(qs):.1f} per question)", "stats file; token counts for these calls are not logged")
    dup = Counter(used)
    n_dup = sum(c for c in dup.values() if c > 1)
    consec = sum(1 for a, b in zip(used, used[1:]) if a == b)
    row("Per-question `tokens_used` values shared with another question", f"{n_dup} of {len(used)} ({consec} identical to the previous question)", "result file")
    print("\nHow `tokens_used` is measured: `tests/bench/longmem.py:214-247` reads the *most recent* `dialectic_chat_*` entry in a shared metrics file "
          "after each answer, while questions run concurrently (batch size 10, line 1108). Identical values on different questions are what a "
          "mis-attributed reading would look like; they can also occur when two answers used no tool calls and near-identical prompts.\n")
    print("Not in the numerator: output tokens, and every ingestion token. Each LongMem question has its own haystack, so the deriver must read "
          "all of it (≈101.6K tokens, on a cheaper model) to answer one question.\n")

    # ------------------------------------------------------------------ LoCoMo
    print("## LoCoMo\n")
    stats = load(root, "locomo_stats")
    h, b = load(root, "locomo"), load(root, "locomo_base")
    nq = sum(len(c["question_results"]) for c in h["detailed_results"])
    conv_h = [c["total_tokens"] for c in h["detailed_results"]]
    conv_b = [c["total_tokens"] for c in b["detailed_results"]]
    w_h = sum(c["total_tokens"] * len(c["question_results"]) for c in h["detailed_results"]) / nq
    w_b = sum(cb["total_tokens"] * len(ch["question_results"]) for ch, cb in zip(h["detailed_results"], b["detailed_results"])) / nq
    inp, cr, unc = st(stats, "dialectic_chat_input_tokens"), st(stats, "dialectic_chat_cache_read_input_tokens"), st(stats, "dialectic_chat_uncached_input_tokens")
    row("Quantity", "Value", "Source")
    row("---", "---", "---")
    row("Dialectic calls logged", f"{stats['aggregated_stats']['dialectic_chat_input_tokens']['count']:,} (1,540 questions; 5 returned HTTP 500)", "stats file")
    row("Mean total input tokens per question", f"{inp:,.0f}", "`dialectic_chat_input_tokens`")
    row("…of which read from cache", f"{cr:,.0f}", "`dialectic_chat_cache_read_input_tokens`")
    row("…of which uncached", f"{unc:,.0f}", "`dialectic_chat_uncached_input_tokens`")
    row("Minimum total input tokens on any question", f"{st(stats, 'dialectic_chat_input_tokens', 'min'):,.0f}", "stats file")
    row("Mean conversation size, Honcho run (with captions) / baseline run (text only)", f"{mean(conv_h):,.0f} / {mean(conv_b):,.0f}", "result files `total_tokens`")
    row("Same, weighted by number of questions", f"{w_h:,.0f} / {w_b:,.0f}", "recomputed")
    print()
    row("Candidate definition of \"token efficiency\"", "Value", "Published 47.9%?")
    row("---", "---", "---")
    cands = [
        ("uncached input ÷ mean conversation tokens (Honcho count)", unc / mean(conv_h)),
        ("uncached input ÷ question-weighted conversation tokens (Honcho count)", unc / w_h),
        ("uncached input ÷ mean conversation tokens (baseline count)", unc / mean(conv_b)),
        ("uncached input ÷ question-weighted conversation tokens (baseline count)", unc / w_b),
        ("**total** input ÷ question-weighted conversation tokens (Honcho count)", inp / w_h),
        ("**total** input ÷ question-weighted conversation tokens (baseline count)", inp / w_b),
        ("price-weighted input (uncached + 0.1 × cache-read) ÷ question-weighted conversation tokens (baseline count)", (unc + 0.1 * cr) / w_b),
    ]
    for name, v in cands:
        row(name, f"{100 * v:.1f}%", "≈ yes" if abs(100 * v - 47.9) < 3 else "no")
    dream_in = total(stats, "dreamer_deduction_input_tokens") + total(stats, "dreamer_induction_input_tokens")
    print(f"\nDreaming, which the page describes as ON for LoCoMo, consumed {dream_in:,.0f} Haiku input tokens "
          f"({stats['aggregated_stats']['dreamer_deduction_input_tokens']['count']} deduction + "
          f"{stats['aggregated_stats']['dreamer_induction_input_tokens']['count']} induction runs) — "
          f"{dream_in / sum(conv_h):.1f}× the {sum(conv_h):,} tokens in all ten conversations, or {dream_in / nq:,.0f} tokens per question asked. "
          f"The deriver made {stats['aggregated_stats']['minimal_deriver_llm_call_duration']['count']:,} further calls whose tokens are not logged.\n")
    base_cached = HAIKU_CACHE_READ * w_b + 30  # whole transcript read from cache + ~30 uncached question tokens
    honcho_cost = unc + HAIKU_CACHE_READ * cr
    print("Illustration at list prices (my arithmetic, not a measurement): the baseline asks ~154 questions against one fixed transcript, so with "
          f"the same prompt caching Honcho benefited from it would pay ≈ {base_cached:,.0f} full-price-token-equivalents per question "
          f"(0.1 × {w_b:,.0f} + the question), against Honcho's {honcho_cost:,.0f} (uncached {unc:,.0f} + 0.1 × {cr:,.0f}). "
          f"Without caching on either side: {inp:,.0f} for Honcho vs {w_b:,.0f} for the baseline. The published baseline run sent no cache-control "
          "markers (`tests/bench/locomo_baseline.py:252-265`), so the page compares Honcho-with-caching to baseline-without.\n")

    # ------------------------------------------------------------------ BEAM
    print("## BEAM\n")
    sizes = {"100K": 100_000, "500K": 500_000, "1M": 1_000_000, "10M": 10_000_000}
    actual = {}
    beam_dir = os.path.join(root, "sources/beam_official/chats")
    want_all = "--beam-sizes" in sys.argv
    try:
        import tiktoken
        enc = tiktoken.get_encoding("o200k_base")
        for s in sizes:
            if s != "100K" and not want_all:
                continue
            tot = []
            for cid in sorted(os.listdir(os.path.join(beam_dir, s))):
                p = os.path.join(beam_dir, s, cid, "chat.json")
                if not os.path.isfile(p):
                    continue
                chat = json.load(open(p))
                n = 0
                for batch in chat:
                    groups = []
                    if any(k.startswith("plan-") for k in batch):
                        for pn, pbs in batch.items():
                            if pn.startswith("plan-"):
                                for pb in pbs:
                                    groups += pb.get("turns", [])
                    else:
                        groups = batch.get("turns", [])
                    for tg in groups:
                        for t in tg:
                            n += len(enc.encode(t["content"], disallowed_special=(enc.special_tokens_set - {"<|endoftext|>"})))
                tot.append(n)
            actual[s] = mean(tot)
    except Exception as e:  # pragma: no cover
        print(f"(could not tokenise BEAM conversations: {e})\n")
    row("Size", "Published efficiency", "Dialectic calls / questions", "Mean dialectic input tokens", "÷ nominal size", "Mean actual conversation tokens (o200k)", "÷ actual size",
        "Dream input tokens logged", "Reproduces published?")
    row("---", "---", "---", "---", "---", "---", "---", "---", "---")
    for s, nominal in sizes.items():
        stats = load(root, f"beam_{s}_stats")
        nq = len(beam_questions(load(root, f"beam_{s}")))
        inp = st(stats, "dialectic_chat_input_tokens")
        dream = total(stats, "dreamer_deduction_input_tokens") + total(stats, "dreamer_induction_input_tokens")
        te = pub["beam"][s]["tokenEfficiency"]
        a = actual.get(s)
        ok = abs(100 * inp / nominal - te) < 0.15 * te or (a and abs(100 * inp / a - te) < 0.15 * te)
        row(s, f"{te}%", f"{stats['aggregated_stats']['dialectic_chat_input_tokens']['count']} / {nq}", f"{inp:,.0f}", f"{100 * inp / nominal:.2f}%",
            f"{a:,.0f}" if a else "(run with --beam-sizes)", f"{100 * inp / a:.2f}%" if a else "—", f"{dream:,.0f}", "yes" if ok else "**no**")
    print("\nThe dialectic call counts are lower than the question counts because instruction-following questions are answered outside the dialectic "
          "(see 02, C3); their tokens are in no stats file. Cache-read tokens are 0 in all four BEAM stats files.\n")

    # ------------------------------------------------------------------ Blog cost example
    print("## Blog cost example (Gemini 3 Pro on LongMem S)\n")
    g = load(root, "longmem_s_gemini")
    gte = g["token_efficiency"]
    gb = load(root, "longmem_s_gemini_base")
    print(f"- Blog: \"about $115 for input tokens alone\"; baseline file: {gb['token_usage']['total_input_tokens']:,} input tokens "
          f"→ ${gb['token_usage']['total_input_tokens'] / 1e6 * 2:.2f} at the $2/M the calculator uses.")
    print(f"- Blog: \"mean token efficiency of 16%\" → $18.40; result file: mean ratio {100 * gte['mean_efficiency_ratio']:.2f}% over "
          f"{gte['total_questions_with_metrics']} questions (5 timed out and have no metric), mean tokens used {gte['mean_tokens_used']:,.0f}.")
    print("- Blog: ingestion \"brings total cost up to $47.15 — a 60% cost reduction\". (115 − 47.15) / 115 = "
          f"{100 * (115 - 47.15) / 115:.0f}%. The ingestion token count behind the $28.75 difference is not in any published file (UNVERIFIED).")
    print("- The evals-page calculator multiplies context × efficiency × price (`function Ju`, bundle offset of `tokenEfficiency`), "
          "so its \"with Honcho\" figure contains no ingestion or dreaming cost at all.\n")

    # ------------------------------------------------------------------ Speed
    print("## Speed (the page says \"Pareto-dominant on accuracy, cost, speed and tokens\")\n")
    row("Benchmark", "Honcho", "Haiku alone", "Source")
    row("---", "---", "---", "---")
    s_ = load(root, "longmem_s")
    sb = load(root, "longmem_s_base")
    ls = load(root, "longmem_s_stats")
    row("LongMem S, mean seconds per question end-to-end (ingest + answer)", f"{s_['timing']['individual_test_durations']['mean_seconds']:.1f}",
        f"{sb['timing']['individual_test_durations']['mean_seconds']:.1f}", "result files `timing`")
    row("LongMem S, answer step only (dialectic mean / median, s)", f"{st(ls, 'dialectic_chat_total_duration') / 1000:.1f} / {st(ls, 'dialectic_chat_total_duration', 'median') / 1000:.1f}",
        f"{sb['timing']['individual_test_durations']['mean_seconds']:.1f} / {sb['timing']['individual_test_durations']['median_seconds']:.1f}", "stats file; baseline timing")
    row("LongMem S, total wall-clock for 500 questions (s)", f"{s_['timing']['total_duration_seconds']:,.0f}", f"{sb['timing']['total_duration_seconds']:,.0f}", "result files")
    b1, b1b, b1s = load(root, "beam_100K"), load(root, "beam_100K_base"), load(root, "beam_100K_stats")
    dur = lambda d: [c["duration_seconds"] for c in d["detailed_results"]]  # noqa: E731
    row("BEAM 100K, mean seconds per conversation end-to-end (ingest, dream, 20 answers, judging)", f"{mean(dur(b1)):.0f}", f"{mean(dur(b1b)):.0f}",
        "result files `duration_seconds`")
    row("BEAM 100K, total wall-clock for the run (s)", f"{b1['timing']['total_duration_seconds']:,.0f}", f"{b1b['timing']['total_duration_seconds']:,.0f}",
        "result files `timing`")
    row("BEAM 100K, answer step only (dialectic mean / median, s)", f"{st(b1s, 'dialectic_chat_total_duration') / 1000:.1f} / {st(b1s, 'dialectic_chat_total_duration', 'median') / 1000:.1f}",
        "not recorded per question", "stats file")
    print("\nBEAM 100K is the only BEAM size with a baseline, so the page's \"Pareto-dominant on accuracy, cost, speed and tokens across BEAM from 100K to 10M\" "
          "has comparison data at one size only. No latency or cost data for Mem0, Zep or any other system is published on any benchmark, so dominance over "
          "competitors is UNVERIFIED.")


if __name__ == "__main__":
    main()
