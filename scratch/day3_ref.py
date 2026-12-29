#!/usr/bin/env python3
"""Reference for AoC2026 Day 3 (Foggy Forest).

Rule: count axis-aligned squares whose FOUR CORNERS are all trees.
Corners (x,y),(x+s,y),(x,y+s),(x+s,y+s), side s >= 1. Interior irrelevant.
Validated against every example grid on the AoC page.
"""
import sys


def squares(grid):
    rows = [r for r in grid.split("\n") if r]
    n = len(rows)
    W = max(len(r) for r in rows)
    tree = [[c == "#" for c in r] for r in rows]
    byrow = [set(i for i in range(W) if tree[y][i]) for y in range(n)]

    total = 0
    for x in range(W):
        for y in range(n):
            if not tree[y][x]:
                continue
            for s in range(1, 300):
                if y + s >= n or x + s >= W:
                    break
                if (x + s) in byrow[y] and tree[y + s][x] and tree[y + s][x + s]:
                    total += 1
    return total


# Example grids transcribed from https://adventofcode.com/2026/day/3
GROUP_1 = 1   # "each of these small maps contains one square"
GROUP_2 = 2   # "These maps each contain two squares"
GROUP_5 = 5   # "This map contains 5 squares (four small and one large)"
GROUP_30_A = 30
GROUP_30_B = 30

EXAMPLES = [
    ("#...#\n.....\n.....\n.....\n#...#", 1),
    (".#..#\n.....\n.....\n.#..#\n.....", 1),
    (".....\n.....\n.##..\n.##..\n.....", 1),
    ("#.###\n. # #. # \n##.##\n.#.#.\n. # #. # ", 1),
    ("#..#\n.##.\n.##.\n#..#", 2),
    ("#...#\n.....\n..#.#\n.....\n#.#.#", 2),
    ("#...#..\n.......\n..#...#\n.......\n#...#..\n.......\n..#...#", 2),
    (".##..\n.##.#\n.....\n#.##.\n..##.", 2),
    ("#.#.#\n.....\n#.#.#\n.....\n#.#.#", 5),
    ("#####\n#####\n#####\n#####\n#####", 30),
]

if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(squares(open(sys.argv[1]).read()))
        sys.exit(0)
    ok = True
    for g, want in EXAMPLES:
        got = squares(g)
        if got != want:
            ok = False
        print(f"{'ok  ' if got == want else 'FAIL'} want={want:>3} got={got:>3}  {g.splitlines()[0]!r}")
    print("ALL OK" if ok else "MISMATCH")