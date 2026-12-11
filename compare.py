#!/usr/bin/env python3
"""shiplist compare: what improved and what slipped between two scorecards.

    python3 compare.py OLDER_SCORECARD.md NEWER_SCORECARD.md

Works on saved scorecards and on saved scan results. It only reads the two files.
"""
import argparse
import re
import sys

import scan

# | number | touch-point | status | ...
ROW = re.compile(r"^\|\s*\**(\d{1,2})\**\s*\|([^|]*)\|[^|A-Za-z]*(green|orange|red|black|n/a|not tested)\b", re.I | re.M)
STATUS = {"green": "green", "orange": "orange", "red": "red", "black": "black", "n/a": "na", "not tested": "untested"}
MARK = dict(scan.MARK, na="⚪ N/A")
RANK = {"green": 0, "orange": 1, "red": 2, "black": 3}  # N/A and Not tested are neither better nor worse


def read_report(text):
    """{number: (touch-point, status)} for the rows of a scorecard or scan table."""
    rows = {}
    for number, name, status in ROW.findall(text):
        rows.setdefault(int(number), (name.strip().strip("*").strip(), STATUS[status.lower()]))
    return rows


def score(rows):
    """The score out of 100, worked out from the colours. None unless all 25 are there."""
    if not all(n in rows for n in range(1, 26)):
        return None
    earned = possible = 0
    for n in range(1, 26):
        status = rows[n][1]
        if status in RANK:
            points = 6 if n <= 10 else 3 if n <= 20 else 2
            possible += points
            earned += points * {"green": 1, "orange": 0.5}.get(status, 0)
    return int(earned * 100 / possible + 0.5) if possible else None


def compare(old, new):
    """Returns (the comparison as Markdown, how many items slipped)."""
    groups = {"Slipped": [], "Improved": [], "Still Red or Black": [], "Can't compare": []}
    same = 0
    for n in sorted(set(old) | set(new)):
        name = (new.get(n) or old.get(n))[0]
        before = old[n][1] if n in old else None
        after = new[n][1] if n in new else None
        row = "| %d | %s | %s | %s |" % (n, name, MARK.get(before, "–"), MARK.get(after, "–"))
        if before == after:
            if after in ("red", "black"):
                groups["Still Red or Black"].append(row)
            else:
                same += 1
        elif before in RANK and after in RANK:
            groups["Slipped" if RANK[after] > RANK[before] else "Improved"].append(row)
        else:
            groups["Can't compare"].append(row)

    out = ["# What changed"]
    before, after = score(old), score(new)
    if before is not None and after is not None:
        out.append("**Score %d → %d** (worked out from the colours)" % (before, after))
    out.append("Slipped %d · Improved %d · Unchanged %d"
               % (len(groups["Slipped"]), len(groups["Improved"]), same + len(groups["Still Red or Black"])))
    for title, rows in groups.items():
        if rows:
            out.append("## %s\n\n| # | Touch-point | Before | After |\n|---|---|---|---|\n%s" % (title, "\n".join(rows)))
    return "\n\n".join(out), len(groups["Slipped"])


def main(argv=None):
    parser = argparse.ArgumentParser(description="shiplist compare. Exits 1 if anything slipped.")
    parser.add_argument("older", help="the earlier scorecard")
    parser.add_argument("newer", help="the later scorecard")
    args = parser.parse_args(argv)
    reports = []
    for path in (args.older, args.newer):
        try:
            with open(path, encoding="utf-8") as f:
                rows = read_report(f.read())
        except (OSError, UnicodeDecodeError) as e:
            parser.exit(2, "Could not read %s (%s)\n" % (path, type(e).__name__))
        if not rows:
            print("No scorecard table found in %s" % path, file=sys.stderr)
            return 2
        reports.append(rows)
    text, slipped = compare(*reports)
    print(text)
    return 1 if slipped else 0


if __name__ == "__main__":
    sys.exit(main())
