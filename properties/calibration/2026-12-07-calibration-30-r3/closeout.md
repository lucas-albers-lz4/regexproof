# Calibration close-out

- Decision: **inconclusive**
- Cohort: `2026-12-07-calibration-30-r3`
- Manifest digest: `dc4ddc84937a8c5a4ac14e85ac06471ff1ddf3641df03cc62146e95d81f6c833`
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
- Product coverage digest: `dc4a6648a2efa5cb9d7317a3fda0a0514cd3150584c4c588890beda4dcd1099c`
- Report SHA-256: `70f0495a05c36d8c430cecc0d935d437caf436a692ff5892014b7b68fddfca0d`
- Replay verification unavailable: 0 verified; 2 reported by checkpoint

Skipped/failed repositories:

- `markpasternak/canvas-drop`: failed — inventory skipped 1 oversized file(s)
- `ag-michael/Inboxscanner`: failed — source code string cannot contain null bytes
