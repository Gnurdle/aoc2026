# jank cheatsheet (device, armv7hf am335x)

jank = Clojure dialect with C++ interop. Keep code as close to regular Clojure as
possible. `cpp/raw` is discouraged unless absolutely necessary. Header-only Boost
libraries are an acceptable C++ escape hatch.

## Device REPL transport (per RUN-THE-REPL.md, jank-cross)
- Each expression is its OWN module: no cross-form `def`, no `clojure.string`,
  no namespaces. Everything needed to compute must be in one form.
- Only `clojure.core` is in the prelude.
- Side effects persist (long-lived process), but the code of each form is independent.
- Latency ~4 s/form. Keep forms compact.
- Server: `cd ~/grog-projects/jank-cross/tools && ./rr-repl-server.sh ...`
  - start / repl / `<file.jank` (one expr per line) / stop
  - env vars `a`=7 and `b`=3 are bound in every form (fixed argument shape) — use `let` to be safe.
- The host machine can compile and run natively; the device is the target.

## Clojure-ish essentials (known to work on device)
- literals: `[1 2 3]`, `{:k v}`, `#{1 2}`, `"str"`, nested/mixed
- `(+ - * / mod quot rem inc dec)`, `(= < > <= >= not zero?)`, `(compare x y)`
- `(map f xs)`, `(mapv f xs)`, `(filter pred xs)`, `(reduce f coll)`, `(reduce f init coll)`
- `(into [] xs)`, `(vec xs)`, `(range n)`, `(range lo hi)`, `(range lo step hi)`
- `(nth xs i)`, `(first xs)`, `(rest xs)`, `(rest xs)`, `(count xs)`, `(seq xs)`
- `(assoc m k v)`, `(get m k)`, `(keys m)`, `(vals m)`, `(frequencies coll)`
- `(if c then else)`, `(cond p1 e1 p2 e2 ...)`, `(case x v1 r1 v2 r2 ... :default)`
- `(let [x 1 y 2] body)`, `(letfn [(f [x] ...)] body)`, `(fn [x] body)`
- `(loop [i 0 acc []] (if (= i n) acc (recur (inc i) (conj acc i))))`
- `(conj xs x)`, `(concat a b)`, `(reverse xs)`, `(sort xs)`, `(take n xs)`, `(drop n xs)`
- `(str ...)` — concatenates; `(str [1 2] "-" {:k 1})` works. For numbers/strings: `(str x)`.
- strings: `"hello"`; `(.length "abc")`? — untested; prefer pure code (no clojure.string).
- `(meta ^:foo {:a 1})` now works (returns `{:foo true}`).

## Things NOT available / known-broken on device
- `def` across forms — does NOT persist. Inline everything in one form, or use let/loop.
- `clojure.string` — unavailable. Write your own string ops or avoid string manipulation.
- `clojure.set` / `clojure.math` — untested; prefer core only.
- `(clojure.string/upper-case ...)` → unresolved symbol.
- `(7 8)` bare is an analyzer error (expected).
- `(meta ...)` on arbitrary metadata — mostly works.
- No `require`/namespace loading.

## Rules of thumb
- Keep each REPL form self-contained: `(let [input (slurp "/data/input.txt") ...] answer)`.
- Prefer functional code; avoid `cpp/raw`.
- For file I/O use what works (untested on device — verify first); otherwise
  slurp/parse on the host and feed literals.
- Avoid huge single forms; split by file/line where the transport allows.
- Use `let`-bound locals for the multi-argument shape; don't rely on `a`/`b` being bound.

## C++ (cpp) extensions — the primary interest
Keep code as close to regular Clojure as possible; `cpp/raw` is the escape hatch, not the default.

### Naming
- C++ types live in the `cpp/` namespace; `::` becomes `.` — `std::string` → `cpp/std.string`.
- Type aliases work too.

### Constructing values
- Calling the type constructs a value: `(cpp/int)`, `(cpp/std.string "hi")`.
- Supports constructor overload resolution and aggregate initialization.
- No C++ initializer lists.

### The C++ DSL (type position, implicit or #cpp tag)
- `(:* t)` pointer; `(:& t)` lvalue ref; `(:&& t)` rvalue ref
- `(:const t)`, `(:volatile t)`, `(:signed t)`, `(:unsigned t)`, `(:long t)`, `(:short t)` qualifiers
- `(:array t s?)` sized/unsized C-style array
- `(:fn ret [a1 a2...])` function type
- `(t a1 a2 ...)` template instantiation — e.g. `(std.map std.string (:* int))`
- `(:member t name)` nested type; `(:member* t mt)` pointer-to-member; `(:&member t mt)` pointer-to-member-value
- Values MUST be tagged `#cpp` — never inferred: `#cpp (:member (std.basic_string char) npos)`

### cpp/raw — last resort
- String of C++ code, compiled in global JIT scope.
- Not for routine work; prefer header files + `(:include "foo.hpp")` in an `ns`.
- Enables custom types, trait conversions, inline C++.

### Native values
- `let` binds a native value without conversion (lexical scope; destructors run at the end of the let).
- Crossing a Clojure boundary (arg/return) triggers conversions:
  - trait-convertible: ints, bools, C strings, std::string → implicit, no fuss.
  - non-trait-convertible (e.g. structs): compiler error returning/passing — must box.
- `cpp/nullptr`, `cpp/new`, `cpp/box`, `cpp/unbox` for opaque pointers.
- Member access: `.-foo` syntax; members through pointers work without explicit deref.
- Trait conversions: you can add trait `convert<T>` in a cpp/raw block to make your types map-like.

### cpp/box / cpp/unbox (opaque boxes)
- Stores a `void*`, dynamically allocated, type tracked at compile time.
- `(cpp/box p)` then `(cpp/unbox (:* my_db.connection) box)` — wrong type = runtime error.

### Prefer regular Clojure
- `cpp/raw` is for including headers / defining C++ types; keep the jank side Clojure-shaped.
- Header-only Boost libraries are an acceptable C++ escape hatch.
- No namespace loading on device — cpp/raw included headers must be on the device or pre-built.

## Straddling the clojure/C++ fence
- Default lane: pure Clojure — persistent data structures, `map`/`reduce`/`let`/`loop`.
- Crossing to C++: only when Clojure can't do it well. Usual moves:
  - type-position DSL for C++ values/types: `(:* int)`, `(std.vector int)`
  - trait-convertible calls (std::string, ints) — just call and return
  - `cpp/box`/`cpp/unbox` for opaque handles (e.g. DB, threads)
  - `cpp/raw` to define types or trait conversions — keep the jank side Clojure-shaped
- Rule: no cpp/raw just to do what Clojure does; no Clojure gymnastics just because you fear C++. Use C++ for what it does well (memory, performance, real libs like Boost).
- On device: each form is its own module (no shared namespaces), so straddle inside a single `let`, not across REPL forms.
