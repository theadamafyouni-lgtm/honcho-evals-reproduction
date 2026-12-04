"""Check that a fresh run reproduced the audit's outputs exactly.

notes/EXPECTED_OUTPUTS.sha256 lists a sha256 fingerprint for every file under notes/ as published with
the audit. After `sh scripts/run_all.sh` has regenerated the outputs, this script fingerprints them again
and reports any file that differs.

    python3 -I scripts/check_outputs.py [--root AUDIT_ROOT]          # compare
    python3 -I scripts/check_outputs.py [--root AUDIT_ROOT] --write  # (maintainer) record the current files

A difference usually means one of the downloaded pages has changed since the audit (see
scripts/check_pages.py) or a package version tokenizes differently. Exit status 1 if anything differs.
"""
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import root_from_argv  # noqa: E402

EXPECTED = "notes/EXPECTED_OUTPUTS.sha256"


def fingerprints(root):
    """sha256 of every file under notes/, except the expected-fingerprints file itself, keyed by relative path."""
    out = {}
    for dirpath, _dirs, files in os.walk(os.path.join(root, "notes")):
        for fn in files:
            rel = os.path.relpath(os.path.join(dirpath, fn), root).replace(os.sep, "/")
            if rel != EXPECTED:
                out[rel] = hashlib.sha256(open(os.path.join(root, rel), "rb").read()).hexdigest()
    return out


def main():
    root = root_from_argv([a for a in sys.argv if a != "--write"])
    now = fingerprints(root)
    path = os.path.join(root, EXPECTED)
    if "--write" in sys.argv:
        with open(path, "w", encoding="utf-8") as fh:
            fh.writelines(f"{h}  {rel}\n" for rel, h in sorted(now.items()))
        print(f"wrote {EXPECTED} ({len(now)} files)")
        return
    expected = {}
    for line in open(path, encoding="utf-8"):
        h, rel = line.rstrip("\n").split("  ", 1)
        expected[rel] = h
    differ = sorted(rel for rel in expected if now.get(rel) != expected[rel])
    extra = sorted(set(now) - set(expected))
    print(f"Outputs: {len(expected) - len(differ)} of {len(expected)} files identical to the published audit.")
    for rel in differ:
        print(f"  DIFFERS  {rel}" if rel in now else f"  MISSING  {rel}")
    for rel in extra:
        print(f"  (new file, not in the published audit)  {rel}")
    sys.exit(1 if differ else 0)


if __name__ == "__main__":
    main()
