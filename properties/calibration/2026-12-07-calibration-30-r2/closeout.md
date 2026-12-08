# Calibration close-out

- Decision: **inconclusive**
- Cohort: `2026-12-07-calibration-30-r2`
- Manifest digest: `05b38e16a3722dd4691da792b14dfbbe6886b4dd8720744f819bec1f9c07aad4`
- Continue to 20: **true**
- Continue to 30: **pending_20_repo_run**
- Human product-property denominator: **0**

Reason: incomplete calibration; rerun skipped repositories at their pins

Per-family outcomes:

- `ecma`: observed_but_closeout_blocked (8 repos)
- `go_re`: observed_but_closeout_blocked (7 repos)
- `posix-shell`: incomplete (6 repos)
- `py_re`: incomplete (7 repos)

Conversion checkpoint counts (separate from compiler saturation):

- Asked: 12; SAT: 2; ground-truthed: 2; filed: 2; private-first: 2; accepted: 0
- Product coverage digest: `f596cce61f215b71ec890d4d808daaa1717aa92e354e5acca900819f33b9ec58`
- Report SHA-256: `26614c7cbd354eabb92d7c7eff56d56ac1e0f96e76857fa8c5433827462af96b`
- Replay verification unavailable: 0 verified; 2 reported by checkpoint

Skipped/failed repositories:

- `flavordrake/mobissh`: failed — inventory skipped 7 oversized file(s)
- `tyxak/remotepower`: failed — inventory skipped 1 oversized file(s)
