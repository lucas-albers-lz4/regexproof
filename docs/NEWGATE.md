# Point regexproof at one regex and get a gate

This is the **consumer adoption** path: you have a regex on a security
boundary in *your* product, and you want a CI-ready Z3 property gate
(mirror, ground-truth, differential fuzz, mutation guard).

It is **not** a second onboarding story for corpus work. Operators who
discover and admit third-party repos still use
[`PIPELINE.md`](PIPELINE.md) (mine → rank → probe → gate → conversion
wave). `newgate` does not mine, probe, or write `*_gate_decision.json`.

## What you get

From `file` + `pattern`, `regexproof newgate` writes `gates/<slug>/`
(or `--out`):

| File | Role |
|---|---|
| `gate.py` | Source alignment check, shape-1 alphabet-disjointness properties and a mutation guard |
| `fuzz.py` | Argv-only call to `scripts/differential-fuzz.py` vs Python `re` (`helpers/python/match.py`) |
| `ci.yml` | GitHub Actions stub (same CI overlay: ground-truth + mutation coverage; TIMEOUT is a hard fail) |
| `run.sh` / `README.md` | How to run it |

First cut dialect is **Python `re` (`py_re`)**. Documented in the
generated README. Other dialects stay on the operator funnel + compiler
until a later newgate wave.

## Quickstart

Run the [disposable example in the README](../README.md) from a regexproof
checkout. The compatibility suite covers Python 3.12 and 3.13. The editable
install pulls in `z3-solver==5.0.0` and `requests==2.33.0`. The `dev` extra adds
pytest, pytest-xdist, jsonschema and PyYAML for running the repository tests.

A local checkout run on Apple silicon with fresh virtual environments and
pip's download cache disabled took 7.3 seconds on Python 3.12.13 and 6.4 seconds
on Python 3.13.18, from virtual environment creation through `10/10 passed`.
Both runs used the published commands with the corresponding interpreter.
Neither run needed a manual fix.

When you have a supported function in your own source, pass its file and
pattern to the same command. For example, if `path/to/validators.py` contains
a matching `re.fullmatch` call:

```bash
.venv/bin/python -m regexproof.newgate --out gates/username --slug username \
  path/to/validators.py '^[a-z0-9._-]+$'
```

The installed `.venv/bin/regexproof newgate` command accepts the same arguments.
You can also pass the file and pattern as one quoted argument,
`'path/to/validators.py:^[a-z0-9._-]+$'`.

(`--slug` must match `[A-Za-z0-9_]`; when using `--out gates/username`, set
`--slug username` so the workflow `name:` matches the directory. The CI
`working-directory` always follows `--out`.)

Use the output directory you chose above in each command.
From the checkout, run the following commands.

```bash
.venv/bin/python gates/username/gate.py --all --require-ground-truth --fail-on-property-failure
.venv/bin/python gates/username/gate.py --check-mutation-coverage
REGEXPROOF_ROOT="$PWD" .venv/bin/python gates/username/fuzz.py
```

The mutation coverage check can succeed silently. The differential run
starts a Python helper for each input and can stay quiet for over 45 seconds.
Wait for the final input count, `0 mismatches` and exit code 0. This checks
agreement on the tested inputs only.

`REGEXPROOF_ROOT` is required when regexproof is not an editable checkout
(fuzz locates `scripts/differential-fuzz.py` and the Python match helper).
The generated `ci.yml` obtains those paths by cloning
`lucas-albers-lz4/regexproof` at a **pinned** `ref:` (from
`--regexproof-ref`, defaulting to this checkout's `HEAD`), installs that
tree with `pip install -e`, and points `REGEXPROOF_ROOT` there. Fuzz never
uses `shell=True`.

## Source alignment

A new gate binds to the unique matching function in a Python `.py` file.
The supported form is an undecorated, top-level `def` with one return
statement and an optional docstring. It returns a direct call to
`re.fullmatch`, `re.match` or `re.search`, optionally followed by `is not None`.
Use a standalone top-level `import re`, a literal string pattern and
positional pattern and input arguments. Flags can be absent, zero or known
`re` constants joined with `|` and passed positionally or as `flags=`.
Pass the same flags and call kind when generating the gate.

The property run re-reads the function by name and compares the reviewed
pattern, flags and call kind. The source path is relative to `gate.py`, so
the checkout can move as a unit. A changed, missing, ambiguous or unsupported
site exits 1 before any property records are emitted. With `--json` the
diagnostic goes to stderr. The coverage-only check measures registration
coverage and the standalone fuzz command compares the generated mirror
against the generated replay pattern. Run the property gate first.

Patterns assembled at runtime, named constants, compiled pattern objects,
aliased imports and more complex function bodies are outside this check.
It reads syntax without importing the consumer file. Review the surrounding
code for runtime behavior, including where Python resolves the `re` module.
After an intentional change, regenerate to a fresh directory, review the
property and reapply any reviewed contract edits. Existing generated gates
gain source alignment when regenerated.

## What the mirror proves

The cookie-cutter encodes **shape 1** from
`scripts/z3-property-template.py`: for each injection character that is
*not* already in the pattern's singleton alphabet, "a length-1 string over
that alphabet equals the forbidden character" must be UNSAT. That is
alphabet disjointness — cheap, length-independent for the charset question.

It queries `InRe(s, ALPHABET)` where `ALPHABET` is the singleton char leaves
of the Z3 mirror (e.g. `[a-z0-9._-]`), **not** `InRe(s, full_pattern) ∧
Length(s)==1`. The full-pattern form is vacuous for quantifiers like
`{8,}` that admit no length-1 strings — newgate refuses to claim a
charset proof that way.

A **mutation guard** widens the alphabet with `Union(alphabet, Re('*'))`
and expects SAT. A harness that cannot fail proves nothing.

Ground-truth replay for SAT witnesses runs Python `re` on `ch*n` for
`n` in 1..32 (so `{8,}` still shows that the char is in the real language).
Differential fuzz compares the **full** mirror language to Python `re`
via `helpers/python/match.py`.

The emitter leaves contracts as `provenance: agent_derived`. Review the
surrounding source and proposed guarantee for adoption. After that review, an agent working in regexproof may adopt a supported contract under
the standing authority in [`CONTRACTS.md`](CONTRACTS.md), recording the
required `adoption` object and retaining `agent_derived` provenance. In a
separate consumer repository, follow that repository's own agent instructions.
UNSAT is not product without an adopted contract.

## Fail-closed

- Missing file, empty pattern, unknown dialect/call-kind → `SystemExit` with a message
- Pattern the compiler cannot encode → `SystemExit` with the unencodable reason
- Mirror too wide to emit as `--mirror-expr` (e.g. `.` expanded to a BMP union) → refuse; use a charset whitelist
- Pattern with no singleton char alphabet (fixed multi-char literals only) → refuse
- Wide `re.range` (≥128 code points) → refuse (partial extraction → false UNSAT)
- Approximate mirrors (`mirror_exact=False`, e.g. Unicode-default `\w`) → refuse;
  use `flags=a` / `re.ASCII` or an explicit charset
- `--slug` outside `[A-Za-z0-9_]{1,40}` → refuse (YAML injection)
- `--exhaust-max-len >= --fuzz-max-len` → refuse
- Existing scaffold files → refuse unless `--force`
- v1 dialect is `py_re` only

## Scaffolded gate exit codes (§10)

`python3 gates/<slug>/gate.py …` uses the same operator contract as the
stock harness (`regexproof.harness.cli`):

| Exit | Meaning |
|------|---------|
| 0 | Result recorded (proven, finding, or recorded fallback) |
| 1 | Source alignment unverified, not-proven (`unknown`/abstain), mutation/domain/contract coverage failure, or `--fail-on-property-failure` with `ok=False` |
| 2 | D15 disagreement hard fail (`disagreement` on any result record) |

Consumer CI that copies `ci.yml` should treat exit 2 as a hard fail, not a
soft skip. TIMEOUT / not-proven is never a silent pass.

## After the scaffold

1. Read 50–150 lines around the site. Edit the contract (`trust`,
   `input_source`, `guarantee`). Keep `agent_derived` for agent-authored
   guarantees and record adoption separately. Reserve `human` for a
   human-authored guarantee.
2. Drop injection chars that are *supposed* to match (`--chars` on the
   next scaffold, or edit `FORBIDDEN` in `gate.py`).
3. Copy `ci.yml` into your workflows and pin actions/python the way
   that repo already does.
4. If the property is not "this charset excludes `;`", do not pretend
   the cookie-cutter answered it — encode shape 3/4/5 by hand from
   `scripts/z3-property-template.py` and [`AGENTS.md`](../AGENTS.md).

Pinned solver: `z3-solver==5.0.0` (`regexproof.z3_pin`).
