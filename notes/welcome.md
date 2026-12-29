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
- Cross-checked three ways: `day3.so` on device = 298, `scratch/day3_ref.py` (anchor top-left, extend down-right) = 298, `scratch/day3_brute.py` (anchor column-pair, count qualifying row pairs) = 298. The two Python references use deliberately different traversals.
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
