# aoc2026

Created by grog. Notes, decisions, and handoffs.

## Mission

Solve Advent of Code 2026 in jank (ClojureNative), cross-compiled to armv7hf
and run on the am335x board `dinger` (root@dinger, ssh key ~/.ssh/dinger).
Files live in this project as `dayN{a,b}.jank`; inputs in `data/`.

Deployment path: `jank-cross/tools/armv7-build-applet.py . <ns>` builds a thin
applet `.so`; the device runs it under the runtime capsule:
`/data/capsule /data/<name>.so /data/<name>.txt`.

Method that works: write jank, cross-compile, run on dinger. The device is the
oracle. No Python cross-checks -- that was a detour the owner called out.

## Scoreboard

| day | answer | status |
|---|---|---|
| 1a | 26547168 | confirmed (172x218x708, most common IDs) |
| 1b | 44242704 | confirmed (318x372x374, least common IDs) |
| 2  | 3914     | confirmed (Fulminating Farmland; no part 2) |
| 3  | 298      | confirmed (Foggy Forest; no part 2) |
| 4  | 8005     | CONFIRMED by owner (Perilous Pier, part 1) |
| 4b | 1965     | CONFIRMED by owner (Perilous Pier, part 2) |
| 5  | 14771    | CONFIRMED by owner (Rhythmic Factory, part 1) |
| 5b | 43203833 | CONFIRMED by owner (Rhythmic Factory, part 2) |

Days 1-3 are single-part puzzles -- there is no part 2 (owner confirmed).
Days 4 and 5 are complete. So all eight available stars for days 1-5 are done.

Next up: day 6.

## Day 5: Rhythmic Factory -- 14771 (confirmed)

Buttons: [bksp] [0->3] [*6] [7] [oct] [*8] [1] [1->9] [/2]
BFS to depth 3 from 0, 88 distinct values, sum **14771**. Verified on dinger
(3.1 s).

Values are held as STRINGS: append / replace / oct / bksp are natural string
ops, and only * and / need parse-long. Input parsing tolerates both the
bracketed puzzle form and bare one-per-line.

Validated on the page's worked example first: 22 values, sum 4268, values
matching the page's list exactly.

### The 14771-vs-14458 detour (keep the lesson)

I wrote a second solver holding values as INTEGERS to cross-check, and it
disagreed (88/14771 vs 82/14458). The bug was in the INTEGER version:
`digits-of` returns least-significant-first (`10 -> [0 1]`) but `rebuild`
reversed before accumulating, so it didn't even round-trip a plain number
(`rebuild [0 1]` = 1, `rebuild [9 3]` = 93) and `0->3` on 10 gave 31 instead
of 30. Fixed by not reversing. After the fix all nine buttons agree on every
probe and both solvers return 88 / 14771 with an empty symmetric difference.

Lesson: when two implementations disagree, the disagreement is not evidence
that one is right -- localise it per-operation before trusting either.

## Day 4 Part 2 -- 1965 (confirmed)

The "list of barcodes" is actually ONE barcode: strip the newlines (giving the
20000-char document) and find the fewest instructions to reprint it.

Same invariant as part 1, so it was a small change: period p is valid iff no
two positions i and i+p that are both known hold different colours. Cost =
smallest valid p. Answer **1965** (the barcode is 20000 chars).

- Validated on the page's example first: strip newlines -> 70 chars, cost 16,
  and the resulting string matches the page byte for byte
  (`scratch/day4b_check.jank`).
- Two formulations agree on the real data: `day4b.jank` scans adjacent pairs
  (i, i+p); `scratch/day4b_alt.jank` groups by residue class mod p and requires
  one known colour per class (the part-1 rule). Both give 1965.
- Runs on dinger in 3.6 s: `/data/capsule /data/day4b.so /data/day4b.txt`
  (prints the length 20000 then the cost).
- jank gotcha: `recur` cannot appear in a `cond` test -- "invalid recur
  position". Hoist the comparison into a `let` binding and branch on that.

## Day 4: Perilous Pier -- 8005

- Rule: a barcode of length n printed from a length-p instruction list has
  position i written by instruction (mod i p). Period p is valid iff all KNOWN
  chars sharing a residue mod p agree ('?' matches anything). Each barcode
  costs the smallest valid p; sum over all barcodes (every line, duplicates
  included).
- Validated against all six page examples (3+2+5+4+1+1=16) via
  `scratch/day4check.jank`, and against `scratch/day4brute.jank` /
  `day4brute2.jank`, which brute-force the printer by actually enumerating
  every length-p instruction list over the six colours and simulating it.
- Cost distribution over the 3948 barcodes:
  1:2114  2:671  3:574  4:284  5:188  6:74  7:37  8:6

### How the day-4 answer was pinned down (keep the lessons)

- 5707 was tried (sum over UNIQUE barcodes) and AoC rejected it as too low.
  So duplicates DO get reprinted: sum every line. 8005 accepted.
- A dead end worth not repeating: `data/day4.txt` content is exactly 20000
  chars and I called that "suspiciously round", suspecting truncation. It is
  not evidence of anything -- barcode lengths are 2-8 with near-uniform counts,
  so the total has mean ~19740 and std ~162; exactly 20000 is ~1.6 sigma. The
  input was fine. Don't chase round numbers again.
- The file has 3948 lines but only 1968 unique barcodes; that is structural
  (length-2 barcodes over a 7-symbol alphabet only have 49 values), not a
  data artifact.

## jank gotchas (accumulated)

- Each REPL form is its own module: no cross-form def, no namespaces, no
  `clojure.string`. Write self-contained code, or use the applet path where a
  real `-main` in a namespace is fine.
- String indexing `(s i)` is INVALID -- use `(nth s i)`. Failure mode is
  "Invalid call to `persistent_string` with 1 args provided".
- `(sort (keys m))` yields a LAZY sequence; indexing it inside a `for`
  segfaults the runtime partway through. Wrap in `vec` to materialise it. The
  first armv7 day3 build died with rc=139; it reproduced under `jank run` on
  the host, which is how a code bug was told apart from a cross-compile bug.
- `\r` is the carriage-return escape, so the letter r in a set literal must be
  written as a string: `#{"r" "?"}`.
- `(int "123")` crashes the device server; use `parse-long`.
- cpp/raw discouraged unless unavoidable; Boost header-only is OK. Keep code
  Clojure-shaped.


## Day 5 Part 2 -- 43203833 (confirmed)

Every number reachable with ANY number of presses, screen capped at four
digits. A button whose result would need a fifth digit does nothing.

Reachable set = least fixed point containing "0" and closed under every
button. Expand from a frontier of not-yet-expanded values so each value is
expanded once; terminates because the state space is finite (<= 9999).

- 9114 distinct values, sum **43203833**. Verified on dinger (13.5 s).
- Page example reproduces exactly: 8040 values, sum **35332647**.
- Cross-checked with `scratch/day5b_alt.jank` (values as INTEGERS, explicit
  digit-count guard). Both give 9114 / 43203833 on the real input AND both
  independently give 35332647 on the example. The day-5-part-1 endianness bug
  (digits-of is least-significant-first; rebuild must NOT reverse) was already
  fixed here, so the two agreed first time.
