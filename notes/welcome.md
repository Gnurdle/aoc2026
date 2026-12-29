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
| 2  | 3914     | confirmed (Fulminating Farmland) |
| 3  | 298      | confirmed (Foggy Forest) |
| 4  | 8005     | CONFIRMED by owner (Perilous Pier, part 1) |

TODO: part 2 for days 1-4; only part-1 text has ever been provided.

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
