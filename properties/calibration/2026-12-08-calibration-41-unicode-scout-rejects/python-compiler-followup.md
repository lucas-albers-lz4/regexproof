# Python compiler follow-up on the 41-repository cohort

The compiler now handles positive Unicode decimal atoms in explicit
start- and end-anchored searches and prefix matches. The supported body
consumes only characters in the pinned solver's alphabet. Dollar can stop
before a final LF. The strict end anchor requires EOF. The recovered
scope comprises 67 search and 12 match mirrors. Native CPython and Z3
agreed on 4,452 synthetic comparisons. A strict-EOF mutation differed on
21 inputs in the dollar fixtures.

Scoped ASCII mode now changes shorthand and folding semantics independently
of the declared input alphabet. Python wildcards and complemented classes
use that declared alphabet, including NUL in ASCII. The correction replaces
an earlier regression assertion that treated scoped ASCII mode as an input
restriction. Scoped Unicode case-fold overrides within ASCII input retain
inexact metadata. The standalone alphabet correction produced identical
per-repository outcome counts on the frozen inventory.

The integrated rerun reconciled all 3,007 Python site identities across the
same 12 pins. Exact mirrors increased from 1,122 to 1,201 and inexact mirrors
fell from 853 to 774. Compiler rejections stayed at 1,032. The remaining
sole-decimal approximations comprise 195 searches, 25 prefix matches and 19
substitutions. Their surrounding input domain needs evidence before exact
certification. The cohort remains at 41.

Verification passed 106 integrated focused cases on CPython 3.12.3 and
40 dedicated cases on CPython 3.13.18.
[Integrated rerun](python-anchored-decimal-rerun.json)
