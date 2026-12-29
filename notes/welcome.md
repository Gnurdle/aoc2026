# aoc2026

Created by grog. Put notes, decisions, and handoffs here.

## Status (2026-12-18): exercise running; capsule path verified

- Device was reflashed; kit pushed back to `dinger:/data/`: `capsule`, `libjank-core.so`, `day1a.so`, `day1b.so`, `day2.so`, `day1.txt`, `day2.txt`, `day3.txt` (md5s match local `data/`).
- All three applets run clean via `/data/capsule /data/<name>.so`:
  - day1a => **26547168** (172×218×708, most common IDs)
  - day1b => **44242704** (318×372×374, least common IDs)
  - day2  => **3914** (Fulminating Farmland, 1076 instructions) — independently re-derived in Python, identical.
- Applets export `jank_repl_load` / `jank_applet_ns` (built by `jank-cross/tools/armv7-build-applet.py`); capsule (`armv7-build-capsule.py`) dlopens and calls them.
- day3 input (`data/day3.txt`, 20022 B) staged on device.

## Status (2027-01-xx): Day 3 solved

- Day 3 (Foggy Forest) part 1 => **298**, verified on dinger via `/data/capsule /data/day3.so /data/day3.txt` (6.9 s).
- Statement recovered from https://adventofcode.com/2026/day/3 (saved in `scratch/day3_statement.txt`): count axis-aligned squares whose FOUR CORNERS are trees; interior is irrelevant.
- CONFIRMED CORRECT by the owner.
- Method: for each column pair (c1,c2) with side s = c2-c1, intersect the two columns' tree-row sets, then count rows y where y+s is also in that intersection.
- The first `day3.jank` I wrote (before I had the statement) counted `(contains? csB (- cA d))` as well as `(+ cA d)` -- an extra phantom corner -- and under-reported 272. Discarded.
- Runtime gotcha worth remembering: `(sort (keys m))` yields a LAZY sequence; indexing it inside a `for` segfaults the jank runtime partway through. Wrap in `vec` to materialise it. First armv7 build of the un-fixed code segfaulted (rc=139) and reproduced on the host with `jank run`, which is how I told a code bug apart from a cross-compile bug.
- Still TODO: Day 3 part 2 -- I only ever saw the part-1 text.
- Repo `origin` = https://github.com/Gnurdle/aoc2026.git; commits: 820d6ce (day1a), b0cd49d (day1b), plus README. Uncommitted: day1a.jank rewritten to capsule form + new files (day2.jank/day2.so/capsule/data day2+day3) — needs a commit + push.

## Status (2026-12-16): pre-exercise

- Project: solve Advent of Code 2026 with jank (ClojureNative) on am335x (armv7hf, `dinger`, root@dinger).
- Files: `dayN{a,b}.jank` in this project; common tools allowed (e.g. one-number-per-line inputs).
- Harness being enhanced to give the agent more context; we start the exercise once it's in place. I am the test subject.
- Environment verified working: jank-cross device host at /data/jank-device-host; `tools/rr-repl-server.sh` start/repl/stop; `(+ 1 2)` => 3; `(str "hello" " " 42)` => "hello 42".
- Cheatsheet at `cheatsheet.md`: jank basics + C++ extensions + fence-straddling rules.
- Key constraints (recap):
  - Each REPL form = own module; no cross-form def, no namespaces, no clojure.string.
  - Only clojure.core in prelude; `a`=7 and `b`=3 bound in forms (use let, don't rely on them).
  - ~4 s/form latency; keep forms compact.
  - cpp/raw discouraged; Boost header-only OK; keep code Clojure-shaped.
- rr-repl-server.sh is RUNNING (started 2026-12-16; ready on 127.0.0.1:47381). Stop it if idle: `./rr-repl-server.sh stop`.

## Day 4: Perilous Pier -- 8005

- Part 1 => **8005**, verified on dinger: `/data/capsule /data/day4.so /data/day4.txt` (4.1 s).
- Rule: a barcode of length n printed from a length-p instruction list has position i written by instruction (mod i p). Period p is valid iff all KNOWN chars sharing a residue mod p agree ('?' matches anything). Each barcode costs the smallest valid p; sum over all barcodes.
- Validated the rule against all six worked examples on the page (3+2+5+4+1+1=16) via `scratch/day4check.jank` before running it on the real data.
- Two jank gotchas hit here:
  - String indexing `(bc i)` is INVALID -- use `(nth bc i)`. Error is "Invalid call to `persistent_string` with 1 args".
  - My first attempt tracked one "current" color and got nil for most barcodes; period p needs a color PER RESIDUE CLASS (a map), not a single slot. The examples caught it immediately -- that is what they are for.

## Day 4: DISPUTED -- 8005 vs 5707 (open)

Owner says 8005 is NOT the accepted answer, and suspects **5707** may be
correct but has not verified (timeout). Do not treat either as final.

The rule itself is solid and is NOT in doubt:
  - Reproduces all six page examples exactly (3+2+5+4+1+1 = 16).
  - Confirmed by an independent brute force in jank (scratch/day4brute.jank,
    day4brute2.jank) that actually simulates the printer: for each period p,
    enumerate every length-p instruction list over the six colours, print it
    repeatedly, keep it if output agrees at every known position. Agrees with
    the residue-class shortcut on every barcode sampled.

So the disagreement is about WHAT IS SUMMED, not how cost is computed.

Two candidate readings:
  - cost every line of the file        -> 8005  (what I shipped)
  - cost each UNIQUE barcode once      -> 5707  (owner's current suspicion)

Supporting fact for the dedup reading: the file has 3948 lines but only
**1968 unique** barcodes. Top duplicates: "??" x240, "???" x140, "????" x107.

STILL AN OPEN DATA QUESTION -- possibly the real cause:
  data/day4.txt content is EXACTLY 20000 characters (23948 bytes minus 3948
  newlines). That roundness is implausible by chance; /tmp/day4.txt may be
  truncated or padded versus the real puzzle input. If the input is wrong,
  both numbers above are computed on the wrong data and neither will ever
  match. Re-pull the input before trusting either.

Also unexplained: the Day 4 story says the Elves want a shipment of
"parabolas", but part 1 never mentions them. Part 2 is probably where they
appear -- if the number under dispute is a part-2 answer, neither of these
totals is the right comparison.
