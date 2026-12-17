# aoc2026

Created by grog. Put notes, decisions, and handoffs here.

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
