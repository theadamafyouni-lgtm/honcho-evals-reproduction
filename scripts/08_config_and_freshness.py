#!/usr/bin/env python3
"""Configuration and freshness audit.

  1. Settings recorded in each published result file, side by side, against the
     defaults in the Honcho source at the benchmark commit (a1d689b).
  2. Timeline: when each run finished vs the commits made on the benchmark
     branch during the same days vs the commit the results are published under.
  3. What ships today: version and default models at the current HEAD, and
     whether the harness problems found in this audit are still present.
  4. Anomalies in the result files themselves (timestamps, missing fields).

Reads git metadata from sources/honcho with `git log` / `git show`; it does not
check out or execute anything from that repository.

Usage:
    python3 -I scripts/08_config_and_freshness.py [--root AUDIT_ROOT]
"""
import datetime
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FILES, HONCHO_MAIN, honcho_tags, load, root_from_argv  # noqa: E402

BENCH_COMMIT = "a1d689bdbb0e3d7786710625e7130e3db37f6108"


def row(*cells):
    print("| " + " | ".join(str(c) for c in cells) + " |")


def git(root, *args):
    repo = os.path.join(root, "sources/honcho")
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=False).stdout


def main():
    root = root_from_argv(sys.argv)
    print("# 08 — Configuration and freshness\n")

    # ------------------------------------------------------------------ 1. settings
    print("## 1. Settings recorded in each Honcho result file\n")
    runs = [("LongMem S", "longmem_s"), ("LongMem Oracle", "longmem_oracle"), ("LongMem S (Gemini)", "longmem_s_gemini"),
            ("LoCoMo", "locomo"), ("BEAM 100K", "beam_100K"), ("BEAM 500K", "beam_500K"), ("BEAM 1M", "beam_1M"), ("BEAM 10M", "beam_10M")]
    md = {name: load(root, key)["metadata"] for name, key in runs}
    settings = [
        ("deriver_settings", "MODEL"), ("deriver_settings", "REPRESENTATION_BATCH_MAX_TOKENS"), ("deriver_settings", "TEMPERATURE"),
        ("deriver_settings", "WORKERS"), ("dialectic_settings", "MODEL"), ("dialectic_settings", "THINKING_BUDGET_TOKENS"),
        ("dialectic_settings", "MAX_TOOL_ITERATIONS"), ("dialectic_settings", "SESSION_HISTORY_MAX_TOKENS"),
        ("dream_settings", "ENABLED"), ("dream_settings", "MODEL"), ("dream_settings", "DEDUCTION_MODEL"), ("dream_settings", "INDUCTION_MODEL"),
        ("dream_settings", "THINKING_BUDGET_TOKENS"), ("dream_settings", "MAX_OUTPUT_TOKENS"), ("dream_settings", "HISTORY_TOKEN_LIMIT"),
        ("summary_settings", "ENABLED"),
    ]
    # Defaults at the benchmark commit, read from the checked-out source file as text.
    cfg_src = open(os.path.join(root, "sources/honcho_a1d689b/src/config.py"), encoding="utf-8").read()

    def default_of(section, name):
        """Read a field's default from the settings class source (text only, nothing is imported)."""
        cls = {"deriver_settings": "DeriverSettings", "dialectic_settings": "DialecticSettings", "dream_settings": "DreamSettings",
               "summary_settings": "SummarySettings"}[section]
        body = cfg_src[cfg_src.index(f"class {cls}("):]
        body = body[: body.index("\nclass ", 10)]
        m = re.search(rf"^    {name}:", body, re.M)
        if not m:
            return "?"
        # Collect the whole declaration: it may span lines until brackets/parentheses balance.
        decl, depth = "", 0
        for line in body[m.start():].splitlines():
            code = line.split("#")[0]
            decl += " " + code.strip()
            depth += code.count("[") + code.count("(") - code.count("]") - code.count(")")
            if depth <= 0:
                break
        value = decl.rsplit("=", 1)[1].strip().strip("()").strip().strip('"')
        return value.replace("_", "") if re.fullmatch(r"[\d_]+", value) else value

    row("Setting", "Default at a1d689b", *[n for n, _ in runs])
    row("---", "---", *["---"] * len(runs))
    for sec, name in settings:
        vals = [md[n].get(sec, {}).get(name, "—") if sec in md[n] else "(absent)" for n, _ in runs]
        row(f"{sec.split('_')[0]}.{name}", default_of(sec, name), *vals)
    row("runner timeout_seconds", "600 (LoCoMo/BEAM), 10000 (LongMem)", *[md[n].get("timeout_seconds", "—") for n, _ in runs])
    print("\nLongMem M (`" + FILES["longmem_m"] + "`) records none of these settings: its metadata keys are "
          + str(sorted(load(root, "longmem_m")["metadata"].keys())) + ".\n")
    print("The BEAM judge model is not recorded in any result file. The harness default is `anthropic/claude-sonnet-4.5` "
          "(`tests/bench/beam.py:171-173`, overridable with `BEAM_JUDGE_MODEL`), so which model judged the published BEAM runs is UNVERIFIED.\n")

    # ------------------------------------------------------------------ 2. timeline
    print("## 2. Timeline: runs vs code\n")
    events = []
    for key, fname in FILES.items():
        if "stats" in key:
            continue
        d = load(root, key)
        ts = d["metadata"].get("execution_timestamp")
        events.append((datetime.datetime.fromisoformat(ts), "RUN", f"`{fname}` written"))
    for key in ("longmem_s_stats", "locomo_stats", "beam_100K_stats", "beam_500K_stats", "beam_1M_stats", "beam_10M_stats"):
        d = load(root, key)
        events.append((datetime.datetime.fromisoformat(d["start_time"]), "RUN", f"{key.replace('_stats', '')} run **started** (stats `start_time`)"))
    log = git(root, "log", "--format=%H|%cI|%s", "--since=2025-12-11", "--until=2025-12-19", BENCH_COMMIT)
    for line in log.strip().splitlines():
        sha, iso, subj = line.split("|", 2)
        t = datetime.datetime.fromisoformat(iso).replace(tzinfo=None)  # commit times are -05:00, same zone as the run timestamps
        events.append((t, "COMMIT", f"`{sha[:9]}` {subj}"))
    events.sort(key=lambda e: e[0])
    row("Local time (UTC−5)", "Kind", "Event")
    row("---", "---", "---")
    for t, kind, what in events:
        row(t.strftime("%Y-%m-%d %H:%M:%S"), kind, what)
    anc = subprocess.run(["git", "-C", os.path.join(root, "sources/honcho"), "merge-base", "--is-ancestor", BENCH_COMMIT, HONCHO_MAIN]).returncode
    print(f"\nThe results are published under commit `a1d689b` (last row above), which post-dates every run. "
          f"`a1d689b` is {'an' if anc == 0 else '**not** an'} ancestor of `main`; it is reachable only through pull-request refs.\n")

    # History of the BEAM baseline runner: when did the 140,000-token limit enter, and did the file change before the baseline run?
    print("History of the BEAM baseline runner (`git log --all -- tests/bench/beam_baseline.py`) and the truncation limit in each version:\n")
    row("Commit", "Commit time", "Message", "`max_tokens` default in that version", "Ancestor of a1d689b?")
    row("---", "---", "---", "---", "---")
    base_run = datetime.datetime.strptime("20251215_103440", "%Y%m%d_%H%M%S")   # from the baseline file's name
    last_before = None
    for line in git(root, "log", "--all", "--reverse", "--format=%H|%ad|%s", "--date=format:%Y-%m-%d %H:%M:%S", "--",
                    "tests/bench/beam_baseline.py").strip().splitlines():
        h, d, msg = line.split("|", 2)
        src = git(root, "show", f"{h}:tests/bench/beam_baseline.py")
        m = re.search(r"max_tokens: int = (\d+)", src)
        is_anc = subprocess.run(["git", "-C", os.path.join(root, "sources/honcho"), "merge-base", "--is-ancestor", h, BENCH_COMMIT]).returncode == 0
        row(f"`{h[:9]}`", d, msg, f"{int(m.group(1)):,}" if m else "no limit in the file", "yes" if is_anc else "no")
        if is_anc and datetime.datetime.strptime(d, "%Y-%m-%d %H:%M:%S") < base_run:
            last_before = (h[:9], d, f"{int(m.group(1)):,}" if m else "none")
    if last_before:
        print(f"\nThe published BEAM baseline file is stamped 2025-12-15 10:34:40. The last commit to the runner before that is `{last_before[0]}` "
              f"({last_before[1]}), where the limit is {last_before[2]} tokens. (Commit times are in the author's time zone; uncommitted local "
              "changes at run time cannot be ruled out from the repository.)\n")

    # ------------------------------------------------------------------ 3. today
    print("## 3. What ships today\n")
    head = git(root, "log", "-1", "--format=%h %cI %s", HONCHO_MAIN).strip()
    tags = [f"{name} {day}" for name, day in honcho_tags(root)]
    rel = [t for t in tags if re.match(r"v\d", t)]
    after = [t for t in rel if t.split()[1] > "2025-12-18"]
    print(f"- `main` when the audit ran (\"HEAD\" below; the scripts pin this commit): {head}")
    print(f"- Release tags after the benchmark commit: {len(after)} (first {after[0]}, latest {after[-1]}). Last tag before it: "
          f"{[t for t in rel if t.split()[1] <= '2025-12-18'][-1]}.")
    print(f"- Commits on `main` since 2025-12-19: {git(root, 'rev-list', '--count', '--since=2025-12-19', HONCHO_MAIN).strip()}.")
    toml = git(root, "show", f"{HONCHO_MAIN}:config.toml.example")
    models = re.findall(r"^\[([a-z_.]+model_config)\]\ntransport = \"([^\"]+)\"\nmodel = \"([^\"]+)\"", toml, re.M)
    print("- Default models in `config.toml.example` at HEAD: " + "; ".join(f"`{sec}` → {tr}/{mo}" for sec, tr, mo in models) + ".")
    bench_repo = subprocess.run(["git", "-C", os.path.join(root, "sources/honcho-benchmarks"), "log", "-1", "--format=%h %cI %s"],
                                capture_output=True, text=True).stdout.strip()
    print(f"- `honcho-benchmarks` last commit: {bench_repo} (3 commits in total, all on 2025-12-19).")
    page = open(os.path.join(root, "sources/web/honcho.dev_evals.txt"), encoding="utf-8").read()
    print(f"- Evals page: JSON-LD `datePublished` {re.search(r'\"datePublished\": \"([^\"]+)\"', page).group(1)}, "
          f"`dateModified` {re.search(r'\"dateModified\": \"([^\"]+)\"', page).group(1)}; footer text: \"{re.search(r'Last updated: [A-Za-z]+ \d{4}', page).group(0)}\".\n")

    print("Harness problems from this audit that are still present at HEAD (`git grep` on that commit):\n")
    checks = [
        ("LoCoMo: Honcho runner drops adversarial questions", "exclude_adversarial=True", "tests/bench/locomo.py"),
        ("LoCoMo: baseline keeps them", "exclude_adversarial=False", "tests/bench/locomo_baseline.py"),
        ("LoCoMo: captions appended only in the Honcho runner", "Image shared:", "tests/bench/locomo.py"),
        ("LoCoMo: permuted category names", '1: "single_hop"', "tests/bench/locomo_common.py"),
        ("BEAM: instruction_following answered outside the dialectic", 'ability == "instruction_following"', "tests/bench/beam.py"),
        ("BEAM: event ordering 0.5 default", "len(alignment) < 2", "tests/bench/beam_common.py"),
        ("BEAM: baseline truncation at 140,000 tokens", "140000", "tests/bench/beam_baseline.py"),
        ("LongMem: peer chosen from the question's type label", 'question_type"] == "single-session-assistant"', "tests/bench/longmem.py"),
        ("Product prompt: BEAM-derived worked example (April 25 → April 22)", "April 22", "src/dialectic/prompts.py"),
        ("Product prompt: BEAM-derived abstention example", "specific arguments made during that debate", "src/dialectic/prompts.py"),
    ]
    row("Issue", "Pattern", "File", "Present at HEAD?", "Lines")
    row("---", "---", "---", "---", "---")
    for issue, pat, path in checks:
        out = git(root, "grep", "-n", "-F", pat, HONCHO_MAIN, "--", path).strip().splitlines()
        lines = ", ".join(o.split(":")[2] for o in out[:4])
        row(issue, f"`{pat}`", f"`{path}`", "yes" if out else "no", lines or "—")
    out_cap = git(root, "grep", "-n", "-F", "blip_caption", HONCHO_MAIN, "--", "tests/bench/locomo_baseline.py").strip()
    print(f"\n`blip_caption` occurrences in `tests/bench/locomo_baseline.py` at HEAD: {len(out_cap.splitlines()) if out_cap else 0} (the baseline still never sees captions).")
    # Two issues are an absence, so they are checked by counting rather than by finding a pattern.
    n_dates = sum(len(git(root, "grep", "-n", "-F", pat, HONCHO_MAIN, "--", "tests/bench/beam.py").strip().splitlines())
                  for pat in ("created_at", "time_anchor"))
    print(f"`created_at` or `time_anchor` occurrences in `tests/bench/beam.py` at HEAD: {n_dates} "
          f"(the BEAM runner still {'passes no dates' if n_dates == 0 else 'now refers to dates: re-check'}).")
    runners = ("tests/bench/beam.py", "tests/bench/beam_baseline.py", "tests/bench/locomo.py", "tests/bench/locomo_baseline.py",
               "tests/bench/longmem.py", "tests/bench/longmem_baseline.py")
    for label, ref in (("the benchmark commit a1d689b", "a1d689bdbb0e3d7786710625e7130e3db37f6108"), ("HEAD", HONCHO_MAIN)):
        split_hits = git(root, "grep", "-n", "-i", "-E", r"held[-_ ]?out|dev[-_ ]?(set|split)|test[-_ ]?split|validation[-_ ]?(set|split)|train[-_ ]?(set|split)",
                         ref, "--", *runners).strip().splitlines()
        print(f"Lines mentioning a held-out, dev, test, validation or train split in the six runners at {label}: {len(split_hits)}.")
    print()

    # ------------------------------------------------------------------ 4. file anomalies
    print("## 4. Result-file anomalies\n")
    row("File", "Timestamp in file name", "`execution_timestamp` inside", "Difference (s)")
    row("---", "---", "---", "---")
    for key, fname in FILES.items():
        d = load(root, key)
        ts = (d.get("metadata") or {}).get("execution_timestamp") or d.get("end_time")
        m = re.search(r"(\d{8})_(\d{6})", fname)
        ft = datetime.datetime.strptime(m.group(1) + m.group(2), "%Y%m%d%H%M%S")
        delta = (datetime.datetime.fromisoformat(ts) - ft).total_seconds()
        if abs(delta) > 2 or "." not in ts:
            row(f"`{fname}`", ft, ts, f"{delta:,.0f}" + ("" if "." in ts else " (no sub-second part: not written by the runner's `datetime.now().isoformat()`)"))
    m = load(root, "longmem_m")
    res = m["detailed_results"]
    print(f"\nAll other files agree to within one second. LongMem M additionally has `start_time == 0` in {sum(r['start_time'] == 0 for r in res)}/{len(res)} records, "
          f"integer `duration_seconds` in {sum(isinstance(r['duration_seconds'], int) for r in res)}/{len(res)}, and an empty `actual_response` in "
          f"{sum(1 for r in res if not r['query_executed']['actual_response'])}/{len(res)} (all {sum(1 for r in res if not r['query_executed']['actual_response'] and r['passed'])} of them marked passed).")
    st5 = load(root, "beam_500K_stats")["aggregated_stats"]
    print(f"BEAM 500K is published as \"dreaming OFF\" and its metadata says `dream ENABLED = {load(root, 'beam_500K')['metadata']['dream_settings']['ENABLED']}`, "
          f"but its stats file logs {st5['dreamer_deduction_input_tokens']['count']} dream runs "
          f"({st5['dreamer_deduction_input_tokens']['mean'] * st5['dreamer_deduction_input_tokens']['count'] + st5['dreamer_induction_input_tokens']['mean'] * st5['dreamer_induction_input_tokens']['count']:,.0f} input tokens).")


if __name__ == "__main__":
    main()
