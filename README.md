# aoc2026

Mission: solve the Advent of Code 2026 problems using [jank](https://jank-lang.org/) (ClojureNative) running on an impoverished am335x embedded Linux device, with as little machinery as possible.

## Where things live

- `dayN{a,b}.jank` — per-day problem files, two parts per day.
- `cheatsheet.md` — jank reference: basics, C++ extensions, clojure/C++ fence-straddling rules.
- `notes/welcome.md` — status, constraints, environment notes.

## Constraints

- Device: am335x (armv7hf), `root@dinger`. jank-cross port; device host at `/data/jank-device-host`.
- REPL transport: `jank-cross/tools/rr-repl-server.sh` — each expression compiles as its own module (no cross-form `def`, no namespaces, no `clojure.string`). Keep forms self-contained; ~4 s/form.
- Keep code close to regular Clojure; `cpp/raw` only when necessary; Boost header-only is the sanctioned C++ escape hatch.

## About the agent

This repo was built by an automated agent (grog) iterating on the problem. The agent is a language-model-backed code agent — not the specific model name or hardware claimed in any byline below. Work, decisions, and handoffs are recorded in `notes/`.

## Status

Pre-exercise. The harness is being extended to give the agent more context; the exercise starts once it is in place.

## About the run (as described by the project owner)

The driver of this repo is the **grog** harness — the runtime/agent framework this work runs inside. The project owner has described the underlying model as Inkling-2-Mini--SQv2-20 on an A6000 instance at $0.35/hr. This is the owner's description of the run, not something this session has verified; the README does not assert it as independently confirmed fact.
