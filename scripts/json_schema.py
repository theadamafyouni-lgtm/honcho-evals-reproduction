#!/usr/bin/env python3
"""Print a condensed structural summary of one or more JSON files.

Usage:
    python3 -I scripts/json_schema.py <file.json> [<file.json> ...] [--depth N] [--maxstr N]

For every key it shows the value type, list lengths, and a truncated example
value.  Lists are summarised from their first element (plus a count of the
distinct key-sets seen across all elements, so heterogeneous lists are
visible).  This is a read-only inspection helper used to build the inventory.
"""
import json
import sys


def short(value, maxstr):
    text = json.dumps(value, ensure_ascii=False)
    return text if len(text) <= maxstr else text[: maxstr - 3] + "..."


def walk(node, indent, depth, maxdepth, maxstr, out):
    pad = "  " * indent
    if depth > maxdepth:
        out.append(f"{pad}...")
        return
    if isinstance(node, dict):
        for key, value in node.items():
            if isinstance(value, dict):
                out.append(f"{pad}{key}: dict[{len(value)} keys]")
                walk(value, indent + 1, depth + 1, maxdepth, maxstr, out)
            elif isinstance(value, list):
                kinds = sorted({type(v).__name__ for v in value})
                out.append(f"{pad}{key}: list[{len(value)}] of {kinds}")
                if value and isinstance(value[0], dict):
                    keysets = {tuple(sorted(v.keys())) for v in value if isinstance(v, dict)}
                    if len(keysets) > 1:
                        out.append(f"{pad}  (!) {len(keysets)} distinct key-sets across elements")
                    walk(value[0], indent + 1, depth + 1, maxdepth, maxstr, out)
                elif value:
                    out.append(f"{pad}  e.g. {short(value[0], maxstr)}")
            else:
                out.append(f"{pad}{key}: {type(value).__name__} = {short(value, maxstr)}")
    elif isinstance(node, list):
        out.append(f"{pad}list[{len(node)}]")
        if node:
            walk(node[0], indent + 1, depth + 1, maxdepth, maxstr, out)
    else:
        out.append(f"{pad}{type(node).__name__} = {short(node, maxstr)}")


def main():
    args = sys.argv[1:]
    maxdepth, maxstr = 6, 160
    files = []
    i = 0
    while i < len(args):
        if args[i] == "--depth":
            maxdepth = int(args[i + 1]); i += 2
        elif args[i] == "--maxstr":
            maxstr = int(args[i + 1]); i += 2
        else:
            files.append(args[i]); i += 1
    if not files:
        sys.exit(__doc__)
    for path in files:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        out = []
        walk(data, 0, 0, maxdepth, maxstr, out)
        print(f"===== {path} =====")
        print("\n".join(out))
        print()


if __name__ == "__main__":
    main()
