# Python Unicode exactness classification

The compile-only diagnostic reconciled 11 Python checkouts and all 1,981
ordered site identities. It reproduced 764 exact mirrors, 592 inexact mirrors
and 625 compiler rejections. A mirror can have several sources of inexactness,
so these categories overlap.

| Source of inexactness | Sites | Sites with this sole recorded cause |
|---|---:|---:|
| Unicode decimal class | 283 | 263 |
| Unicode negated class | 232 | 224 |
| Unicode wildcard | 87 | 63 |
| Unicode word class | 22 | 14 |

Of the 263 sites with decimal expansion as the sole recorded cause, 59 use
full match. The rest use search, prefix match or substitution. The full-match
subset gives a bounded next compiler target because it avoids arbitrary prefix
or suffix input outside the Z3 alphabet. CPython's decimal category is fully
representable on the pinned solver. The unrestricted Unicode word category
contains characters above the solver alphabet limit.

The scout screen found no pair of admitted independent repositories that both
passed unchanged exact-pin inventory and exposed documented production
Unicode normalization. Bernstein has a first-party NFKD slug normalizer at
its GO pin. Its Python cookiecutter templates prevent a clean inventory.
The frozen cohort stays at 40 for the compiler work.

[Machine-readable classification](inexact-reasons.json)

```sh
python scripts/calibration-python-inexact.py \
  properties/calibration/2026-12-08-calibration-40/canonical-observations.json \
  --checkout-root /path/to/pinned-checkouts
```
