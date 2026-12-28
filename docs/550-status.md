# Admission measurement checkpoint

Reviewed against main at `cdfaba1` on 2026-12-25. The November 11
[maintainer decision](https://github.com/lucas-albers-lz4/regexproof/issues/550)
limits the remaining work to the default, measured performance and disposition.
Keep the issue open while the following evidence is incomplete.

| Acceptance criterion | Evidence | Decision |
|---|---|---|
| Rank and batch default | The [offline evaluation](../properties/generated/score_v15_flip_decision.json) reports AUC 0.5134 for v1 and 0.6995 for v1.5, with a 95% BCa interval of 0.0844–0.2770 for the difference. Both defaults on the reviewed main remain v1. | Pending [PR #682](https://github.com/lucas-albers-lz4/regexproof/pull/682). Preserve explicit v1, daily admission v1 and the existing daily cap. |
| Clone timing | [September 3 batch](../batch/state-funnel-drain-20-b4.json) has 19 measured clones from 20 rows. Median 1.386 s, p95 22.206 s. The timeout has no clone duration. | Historical reference only. The p95 is the largest observed duration in this small sample. It cannot establish performance after the default changes or time spent walking files. |
| Operator time per human-reviewed survivor | [Five seed records](../properties/generated/operator_minutes.jsonl) provide zero active-time observations. The batch spans 160 seconds of wall time with 18 awaiting review, one automatic rejection and one timeout. | The 5× target is unmeasured. An item awaiting review does not count as an admission. |
| Close-out | No documented pre/post stopwatch comparison or explicit waiver. | Leave open. Record a maintainer disposition if historical measurements cannot be recovered. |

## Reproduce from the checkout

Run from the repository root. The archived batch has its own state file.
The default state at this revision has 30 rows and no clone p95.

```bash
python3 scripts/operator-minutes-report.py
python3 - <<'PY'
from collections import Counter
from datetime import datetime
import json
from pathlib import Path
from regexproof.mine.batch_state import projection

path = Path("batch/state-funnel-drain-20-b4.json")
rows = json.loads(path.read_text())["rows"].values()
print(Counter(row["outcome"] for row in rows))
print("clone samples", sum(row.get("clone_ms") is not None for row in rows))
summary = projection(path)
print({key: summary[key] for key in ("rows", "clone_ms_p50", "clone_ms_p95")})
print("elapsed", max(datetime.fromisoformat(r["completed_at"]) for r in rows)
      - min(datetime.fromisoformat(r["started_at"]) for r in rows))
PY
```

## Decision needed for the time comparison

Check for contemporaneous stopwatch records and a documented rollout date.
Use the [measurement procedure](metrics-operator-minutes.md) if both exist.
A new sample alone cannot recover historical active minutes. If there is no
baseline, record the target as unassessable or agree on a new prospective
comparison with a defined start date. Keep any new comparison separate from
the historical claim. Never impute review time from batch timestamps.
