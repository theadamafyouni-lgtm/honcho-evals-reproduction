"""Compare the Plastic Labs pages that fetch_sources.sh downloaded with the versions the audit read.

The repository does not ship copies of Plastic Labs' pages. Their sha256 fingerprints, taken when the
audit downloaded them (2026-12-01), are in notes/web_sources.tsv. This script fingerprints the fresh
downloads in sources/web/ and says, for each page, whether it is the same version.

If a page has changed, the scripts still run, but numbers read from the page (and line numbers cited
in the report) may differ from the audited version; the archive.org captures listed in the README
are the place to look for older versions.

    python3 -I scripts/check_pages.py [--root AUDIT_ROOT]

Exit status is 0 whether or not pages changed; the summary line says which.
"""
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import root_from_argv  # noqa: E402


def read_manifest(root):
    """Rows of notes/web_sources.tsv as dicts (comment lines start with '#')."""
    lines = [l.rstrip("\n") for l in open(os.path.join(root, "notes/web_sources.tsv"), encoding="utf-8") if not l.startswith("#")]
    header = lines[0].split("\t")
    return [dict(zip(header, l.split("\t"))) for l in lines[1:] if l.strip()]


def main():
    root = root_from_argv(sys.argv)
    web = os.path.join(root, "sources/web")
    changed, missing = [], []
    print("Plastic Labs pages: fresh download vs the version the audit read")
    for r in read_manifest(root):
        path = os.path.join(web, r["file"])
        if not os.path.exists(path):
            missing.append(r["file"])
            print(f"  MISSING   {r['file']}  (run sh scripts/fetch_sources.sh)")
            continue
        if r["check"] == "exact":
            same = hashlib.sha256(open(path, "rb").read()).hexdigest() == r["audited_sha256"]
            what = "whole file"
        else:  # lines:<text file>:<a>-<b>: compare only the lines the report cites
            _, text_file, rng = r["check"].split(":")
            a, b = map(int, rng.split("-"))
            lines = open(os.path.join(web, text_file), encoding="utf-8").read().split("\n")[a - 1:b]
            same = hashlib.sha256("\n".join(lines).encode()).hexdigest() == r["lines_sha256"]
            what = f"lines {a}-{b} of {text_file}"
        if not same:
            changed.append(r["file"])
        print(f"  {'same    ' if same else 'CHANGED '}  {r['file']}  ({what})")
    if missing:
        print(f"{len(missing)} page(s) missing.")
    elif changed:
        print(f"{len(changed)} page(s) differ from the audited version. The analysis still runs, but published numbers read from "
              "these pages and line numbers cited in the report may not match. See 'Sources' in README.md for archive.org captures.")
    else:
        print("All pages match the versions the audit read.")


if __name__ == "__main__":
    main()
