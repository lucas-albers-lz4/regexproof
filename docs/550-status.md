# Admission measurement checkpoint

Reviewed against main at `9742bee` on 2026-12-28. The November 11
[maintainer decision](https://github.com/lucas-albers-lz4/regexproof/issues/550)
limits the remaining work to the default, measured performance and disposition.
Keep the issue open while the following evidence is incomplete.

| Acceptance criterion | Evidence | Decision |
|---|---|---|
| Rank and batch default | The [offline evaluation](../properties/generated/score_v15_flip_decision.json) reports AUC 0.5134 for v1 and 0.6995 for v1.5, with a 95% BCa interval of 0.0844–0.2770 for the difference. Both defaults on the reviewed main remain v1. | Pending [PR #682](https://github.com/lucas-albers-lz4/regexproof/pull/682). Preserve explicit v1, daily admission v1 and the existing daily cap. |
| Clone timing | [September 3 batch](../batch/state-funnel-drain-20-b4.json) has 19 measured clones from 20 rows. Median 1.386 s, p95 22.206 s. The timeout has no clone duration. | Historical reference. The November 11 archive adds 18 timed clones from two 10-probe batches, with cohort p95 values of 4.721 s and 14.048 s. Each is the maximum of nine timed clones. These are clone timings, with no verified allocator assignment for either cohort. |
| Operator time per human-reviewed survivor | [Five seed records](../properties/generated/operator_minutes.jsonl) provide zero active-time observations. The batch spans 160 seconds of wall time with 18 awaiting review, one automatic rejection and one timeout. | The November 11 archive also contains six stopwatch-labeled rows. Their timestamps conflict with the documented stopwatch interval. The historical baseline and 5× comparison remain unverified. |
| Close-out | No documented pre/post stopwatch comparison or explicit waiver. | Leave open. Record a maintainer disposition if historical measurements cannot be recovered. |

## November 11 archive review

The [archived commit](https://github.com/lucas-albers-lz4/regexproof/commit/a6faec0)
adds two 10-probe cohorts keyed by manifest digest. The batch state retains
another 30 historical rows without clone timings. The archived state alone
supplies no digest-to-allocator mapping.

| Manifest digest prefix | Probes | Clone samples | Clone p50 | Clone p95 |
|---|---:|---:|---:|---:|
| `527d34e333e6` | 10 | 9 | 1.921 s | 14.048 s |
| `35d711034199` | 10 | 9 | 1.325 s | 4.721 s |

Each cohort includes one clone timeout without a clone duration. Joining the
six stopwatch-labeled rows to terminal probe rows by URL and pin yields one
match each. The recorded active times range from 11 to 22 minutes, while
the associated measurements were recorded 12 to 182 seconds after probe
completion. The stopwatch procedure starts when the staged draft or probe
is opened for review. These timestamps need provenance clarification before
the rows can support a review-time claim. The archive supplies no verified
pre-rollout stopwatch baseline.

## Reproduce from the checkout

Run from the repository root. The archived batch has its own state file.
The default state at this revision has 30 rows and no clone p95.
To inspect the November archive, use
`git show a6faec0:batch/state.json` and
`git show a6faec0:properties/generated/operator_minutes.jsonl`
from a clone that includes `feat/550-a2-v15-drain`. Group state rows by
`manifest_digest` and compare timestamps only after joining on URL and pin.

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
