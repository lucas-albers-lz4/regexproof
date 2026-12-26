# Caller evidence for residual Python decimal mirrors

The audit recompiled the 3,007 Python sites at the same 12 frozen pins on
compiler revision `ab529b9`. It reproduced the existing 239-site residual
set, including 195 recorded searches, 25 prefix matches, and 19 substitutions.
The location export uses the zero-based position in the ordered inventory.
All 239 records carry the extractor's default ASCII label. Product input
domains require source evidence independent of that label.
[Indexed source locations](python-decimal-sites.json)

## Verified bounds

| Repository and exact source | Bound on the reviewed caller path | Evidence |
|---|---|---|
| Vet-Rate at `1e9b252ca541f7a6b7f9eff7f82a99a4a055b8a7`, `llm-compiler/scrapers/real_sources/ecfr_gap_filler.py:127,253` | ASCII on the shipped CLI path | The CLI iterates `TARGET_SECTIONS` and forwards the original URLs through `scrape_section`. Both regex arguments retain those literal URLs. |
| OpenMed at `353c81a6ef996b4b52eff555560efd2ac86922bf`, `openmed/clinical/exporters/dhis2.py:1023` | Decimal characters and fixed ASCII letters and punctuation | The argument is the suffix captured by the date regular expression at lines 46–50 and 1007. Native ISO parsing also precedes the suffix search. |
| OpenMed at the same pin, `openmed/clinical/temporal_normalizer.py:913` | Decimal characters, ASCII punctuation, and the simple folds of T and Z | The internal caller first applies the ISO datetime fullmatch at lines 353–354, using the grammar at lines 92–96. The downstream consumer reads a capture and needs a separate capture check. |

In Vet-Rate, static evaluation of the pinned source found 34 ASCII URL
literals. CPython agreed on match spans with and without ASCII mode for
all 34 literals at each of the two sites. The evidence covers one producer
shared by two measured occurrences. The helpers also expose general string
inputs.

The two OpenMed grammars establish a solver-representable input range.
CPython 3.12's decimal category ends at U+1FBF9, within the U+2FFFF
solver alphabet. These findings establish the domain at the cited calls.
They carry no new exact-mirror certification.

## Actual use of compiled declarations

Ten OpenMed declarations in the residual set have reviewed consumers that
use full match. Seven compile exactly when given the reviewed operation.
The pinned patterns agreed with CPython in 77 synthetic comparisons using
ASCII, Arabic-Indic, and supplementary decimal characters, as well as
rejected prefixes and suffixes. The other three declarations use case
folding or a terminal anchor outside the current positive decimal
fullmatch gate. [Seven reviewed declarations and consumer lines](openmed-fullmatch-review.json)

At least 122 residual rows are compiled definitions recorded with the
extractor's search default. Actual operation evidence offers a concrete
route to coverage on the existing pins. Review and bind each consumer
before applying any change to a measured call kind. The declarations and
their reviewed consumers are distinct measurement scopes.

## Remaining uncertainty

The 54 OpenMed rows comprise two verified caller bounds, seven exact
after reviewed call-kind correction, three still approximate under actual
full match, nine test fixtures, and 33 unresolved source rows. The
remaining 185 rows include 98 Bernstein and 46 Vet-Rate occurrences.
The inspected Bernstein inputs include decoded Git output, ticket or
path text, and UTF-8 fixtures. Those reviewed paths provided no caller
alphabet bound. Vet-Rate's reviewed HTML, PDF, and general text paths
likewise supplied no bound comparable to its literal URL producer.
Length caps and ordinary text normalization leave the charset question open.

The frozen compiler report, product ledger, and cohort membership carry
their previous scope. The evidence supports a consumer-resolution follow-up
before a broader decimal lowering or more corpus intake.

```sh
python scripts/calibration-python-inexact.py \
  properties/calibration/2026-12-08-calibration-41-unicode-scout/canonical-observations.json \
  --checkout-root /path/to/pinned-checkouts \
  --sole-reason-sites unicode-decimal
```
