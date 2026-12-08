# Calibration close-out

- Decision: **inconclusive**
- Cohort: `2026-12-07-calibration-30`
- Manifest digest: `a9486875791d2ab9ae9550aa8e0fd5986eb52c5c0d851009e854957e4f400818`
- Continue to 20: **true**
- Continue to 30: **pending_20_repo_run**
- Human product-property denominator: **0**

Reason: incomplete calibration; rerun skipped repositories at their pins

Per-family outcomes:

- `ecma`: observed_but_closeout_blocked (8 repos)
- `go_re`: incomplete (6 repos)
- `posix-shell`: incomplete (5 repos)
- `py_re`: incomplete (7 repos)

Conversion checkpoint counts (separate from compiler saturation):

- Asked: 12; SAT: 2; ground-truthed: 2; filed: 2; private-first: 2; accepted: 0
- Product coverage digest: `574f966575b1adb263321f2be91a25df2946a33e0719a1dd7fb883b2102cab34`
- Report SHA-256: `781792afa70c1baed347a5b6e1313cb22eeb928ed27064db218e4433f0a8a4ed`
- Replay verification unavailable: 0 verified; 2 reported by checkpoint

Skipped/failed repositories:

- `microsoft/typescript-go`: failed — inventory skipped 1 oversized file(s)
- `ajohnsonnow/vet-rate-org`: failed — invalid non-printable character U+FEFF (<unknown>, line 1)
- `Tarcoin/tarcoin`: failed — Missing parentheses in call to 'print'. Did you mean print(...)? (<unknown>, line 125)
- `pass-culture/pass-culture-main`: failed — inventory skipped 1 oversized file(s)
