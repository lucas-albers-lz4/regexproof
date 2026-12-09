# Reviewed operation measurement

The Python extractor records bare compiled declarations as searches. This
measurement reads a reviewed list tied to the frozen repository pin,
zero-based inventory index, source path, and declaration line. It checks
the exact checkout, verifies the ordered source identities, and confirms
that each reviewed source line makes a direct fullmatch call on the named
module-level pattern. The static binding check rejects wildcard imports anywhere
in the source AST, including nested module-level statements, and accepts only
whole-input calls with one positional argument. Source review must also check
for dynamic rebinding of that pattern and remains the authority for which
consumers the list covers. Results are per declaration in the reviewed
scope.

The OpenMed pilot covers 11 calls on 10 declarations at the exact frozen
pin. All 10 remain inexact under their declaration-level search label.
Seven compile exactly under the reviewed operation with the prior compiler.
The guarded fullmatch extension raises that total to eight. The additional
mirror accepts Unicode decimal digits in the pinned release-date grammar
and keeps fullmatch's strict input-consumption behavior when a final LF is
present. The two still-inexact reviewed patterns use case folding.

| Measured view | Prior compiler | Updated compiler |
|---|---:|---:|
| Exact under the frozen declaration labels | 0 of 10 | 0 of 10 |
| Exact for the reviewed fullmatch operation | 7 of 10 | 8 of 10 |

The guard accepts only top-level start or end anchors that fullmatch
already supplies. Other decimal eligibility rules still apply. Synthetic
native parity checked ordinary, Arabic-Indic, and supplementary decimal
characters and final LF behavior. The 3,007-site frozen Python report
reproduced 1,201 exact mirrors, 774 inexact mirrors, and 1,032 rejections.

[Reviewed input](openmed-reviewed-consumers.json) · [Prior measurement](openmed-reviewed-consumers-before.json) · [Updated measurement](openmed-reviewed-consumers-after.json)

The checkout root must contain a clean OpenMed checkout named
`maziyarpanahi--openmed` at the frozen commit
`353c81a6ef996b4b52eff555560efd2ac86922bf`. For example, clone to
`/tmp/pinned-checkouts/maziyarpanahi--openmed`, check out that commit in
detached HEAD state, then use `/tmp/pinned-checkouts` below.

```sh
python scripts/calibration-reviewed-consumers.py \
  properties/calibration/2026-12-08-calibration-41-unicode-scout/canonical-observations.json \
  --checkout-root /tmp/pinned-checkouts \
  --reviews properties/calibration/2026-12-08-calibration-41-unicode-scout-rejects/openmed-reviewed-consumers.json
```
