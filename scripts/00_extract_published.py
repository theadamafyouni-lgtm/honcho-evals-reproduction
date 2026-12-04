#!/usr/bin/env python3
"""Pull every published benchmark number out of the saved evals page.

The evals page (https://honcho.dev/evals/) is a single-page app; the numbers
it shows live as JavaScript object literals inside its bundle
(sources/web/evals_assets_index.js).  This script extracts those literals,
converts them to JSON and writes notes/published_numbers.json, so the
"published" side of every comparison in the audit is traceable to a saved
file rather than typed in by hand.

Usage:
    python3 -I scripts/00_extract_published.py [--root AUDIT_ROOT]
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import root_from_argv  # noqa: E402


def js_literal_to_json(text):
    """Convert a minified JS object/array literal to JSON text."""
    text = text.replace("!0", "true").replace("!1", "false").replace("void 0", "null")
    # Quote bare keys:  {label:"x",score:1}  ->  {"label":"x","score":1}
    text = re.sub(r'([{,])\s*([A-Za-z_$][A-Za-z0-9_$]*)\s*:', r'\1"\2":', text)
    # Leading-dot numbers:  :.5  ->  :0.5
    text = re.sub(r'([:\[,])\.(\d)', r'\g<1>0.\2', text)
    return text


def balanced(src, start):
    """Return the balanced {...} or [...] literal that starts at src[start]."""
    open_ch = src[start]
    close_ch = {"{": "}", "[": "]"}[open_ch]
    depth, i, in_str = 0, start, None
    while i < len(src):
        ch = src[i]
        if in_str:
            if ch == "\\":
                i += 1
            elif ch == in_str:
                in_str = None
        elif ch in "\"'`":
            in_str = ch
        elif ch == open_ch:
            depth += 1
        elif ch == close_ch:
            depth -= 1
            if depth == 0:
                return src[start : i + 1]
        i += 1
    raise ValueError("unbalanced literal")


def grab(src, anchor, open_ch):
    """Find `anchor` in the bundle and parse the literal that follows it."""
    idx = src.index(anchor) + len(anchor)
    idx = src.index(open_ch, idx - 1)
    return json.loads(js_literal_to_json(balanced(src, idx)))


def main():
    root = root_from_argv(sys.argv)
    bundle = os.path.join(root, "sources/web/evals_assets_index.js")
    src = open(bundle, encoding="utf-8", errors="replace").read()

    out = {"source_file": "sources/web/evals_assets_index.js"}

    # BEAM per-size data:  const v={"100K":{source:...},...}
    out["beam"] = grab(src, 'const v={"100K":', "{") if False else None
    idx = src.index('v={"100K":{source:')
    out["beam"] = json.loads(js_literal_to_json(balanced(src, idx + 2)))

    # BEAM 100K baseline per ability:  z=[{label:"Preference Following",score:80},...]
    idx = src.index('z=[{label:"Preference Following",score:80}')
    out["beam_100K_baseline_by_ability"] = json.loads(js_literal_to_json(balanced(src, idx + 2)))

    # Default set of abilities drawn on the BEAM chart (7 of 10)
    idx = src.index('m=["Preference Following","Instruction Following"')
    out["beam_default_chart_abilities"] = json.loads(js_literal_to_json(balanced(src, idx + 2)))

    # Hard-coded BEAM baseline figure used in the legend and prose
    out["beam_100K_baseline_hardcoded_in_text"] = sorted(set(re.findall(r'baseline \((\d+\.\d)\)', src) + re.findall(r'HAIKU 4\.5 \((\d+\.\d)\)', src)))

    # LongMem data:  E={S:{...},Oracle:{...},M:{...}}
    idx = src.index("E={S:{name:")
    out["longmem"] = json.loads(js_literal_to_json(balanced(src, idx + 2)))

    # LoCoMo chart data:  Qt=[{category:"Overall",scores:{...}},...]
    idx = src.index('Qt=[{category:"Overall"')
    out["locomo_chart"] = json.loads(js_literal_to_json(balanced(src, idx + 3)))

    # LoCoMo token-efficiency figure passed to the calculator, and the headline "52%"
    m = re.search(r'fewer tokens on average than baseline across all LoCoMo questions"\}\)\]\}\),f\.jsx\(Ju,\{tokenEfficiency:([\d.]+)', src)
    out["locomo_token_efficiency_pct"] = float(m.group(1)) if m else None
    m = re.search(r'children:"(\d+%)"\}\),f\.jsx\("div",\{className:"text-\[11px\] tracking-wider opacity-70",children:"fewer tokens on average than baseline across all LoCoMo questions"', src)
    out["locomo_fewer_tokens_headline"] = m.group(1) if m else None

    # Summary table at the top of the page
    idx = src.index('[["LongMem S","90.4%","62.6%"]')
    out["summary_table"] = json.loads(js_literal_to_json(balanced(src, idx)))

    # Cost-calculator price list
    idx = src.index('Qu={"haiku-4.5"')
    out["calculator_models"] = json.loads(js_literal_to_json(balanced(src, idx + 3)))

    dst = os.path.join(root, "notes/published_numbers.json")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print(f"wrote {dst}")
    print("summary table:", out["summary_table"])
    print("BEAM overall by size:", {k: v["overall"] for k, v in out["beam"].items()})
    print("BEAM source files cited by the page:", {k: v["source"] for k, v in out["beam"].items()})
    print("BEAM 100K baseline hard-coded in text:", out["beam_100K_baseline_hardcoded_in_text"], "| in data:", out["beam"]["100K"].get("baseline"))
    print("LongMem:", {k: (v["overall"], v.get("baseline"), v.get("tokenEfficiency"), v["source"]) for k, v in out["longmem"].items()})
    print("LoCoMo chart:", out["locomo_chart"])
    print("LoCoMo token efficiency:", out["locomo_token_efficiency_pct"], "headline:", out["locomo_fewer_tokens_headline"])
    print("default chart abilities:", out["beam_default_chart_abilities"])


if __name__ == "__main__":
    main()
