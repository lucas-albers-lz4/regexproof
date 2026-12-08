# Positive Unicode decimal fullmatch follow-up

CPython Unicode `\d` accepts decimal characters rather than every numeric
character. On the tested CPython 3.12 and 3.13 runtimes, native scans found
680 decimal members in 64 contiguous intervals. The final member is
U+1FBF9. All intervals fit in the Z3 5.0.0 alphabet, whose last supported code
point is U+2FFFF. Z3 string construction needs a representability check
before it receives external text beyond that alphabet.

The lowering admits exact positive decimal atoms in a genuine `fullmatch`
whose complete body uses supported positive literals, classes,
concatenation, alternatives, groups and repetition. Anchor patterns,
arbitrary-character atoms, case folding, scoped flags and complements keep
their prior certification behavior. The compiler cache key includes Python
implementation, minor version and Unicode database version.

## Frozen Python rerun

The [before report](inexact-reasons.json) and [after report](decimal-fullmatch-rerun.json)
share the 40-repository manifest and inventory digests. The Python slice
contains 1,981 ordered site identities across the same 11 repository pins.
Compiler revision `eec8792` moved all 59 sole-decimal fullmatch sites from
inexact to exact. The 625 compiler rejections stayed constant. The runner
reconciled every identity and reported no operational failures.

| Mirror outcome | Before | After |
|---|---:|---:|
| Exact | 764 | 823 |
| Inexact | 592 | 533 |
| Compiler rejection | 625 | 625 |

The 23 `match`, 170 `search` and 11 `substitution` sites whose only
approximation was Unicode decimal stayed inexact. This is compiler
coverage evidence. The cohort's site novelty measurement still uses the
same frozen inventory.

CPython native membership agreed with the Z3 decimal character relation
derived from every Unicode code point. Tests also covered composition,
cache round-tripping, cache misses when the engine signature changes and
conservative handling of unsupported bodies. The focused group passed
154 tests on CPython 3.12.3. The dedicated suite passed 18 tests on
CPython 3.13.18. Both used Z3 5.0.0.
