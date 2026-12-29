#!/usr/bin/env python3
"""Second, deliberately different implementation of Day 3.

day3_ref.py anchors on a top-left corner and extends down-right.
This one anchors on a COLUMN PAIR (c1,c2) with side s = c2-c1, and asks how
many row pairs (y, y+s) have trees at both columns. Structurally different
traversal, so agreement is real evidence rather than a shared bug.
"""
import sys
from itertools import combinations


def squares(grid):
    rows = [r for r in grid.split("\n") if r]
    n = len(rows)
    trees = [(y, x) for y, r in enumerate(rows) for x, c in enumerate(r) if c == "#"]
    col = {}
    for y, x in trees:
        col.setdefault(x, set()).add(y)

    total = 0
    for c1, c2 in combinations(sorted(col), 2):
        s = c2 - c1
        # rows where BOTH columns hold a tree
        both = sorted(col[c1] & col[c2])
        bs = set(both)
        total += sum(1 for y in both if (y + s) in bs)
    return total


if __name__ == "__main__":
    print(squares(open(sys.argv[1]).read()))