# Next saturation wave

Use 40 repositories as the next measurement checkpoint, with 50 as the
documented ceiling. The frozen 30-r4 baseline measured 16,501 sites and three
new compiler rejection labels in the final ten additions. All four dialects
remain above the formal stopping threshold. The follow-up Python fix gained
147 exact mirrors on the same pins. [Frozen results](../properties/calibration/2026-12-07-calibration-30-r4-rejects/closeout.md)

## Run four workstreams

| Owner | First deliverable | Dependency |
|---|---|---|
| Coordinator | Land the calibration and measurement stack, run the worker pilot, and verify the final evidence. | Current-base CI and review results. |
| Sol | Spike Go support for complemented shorthand inside positive classes with synthetic native membership tests across the declared ASCII alphabet. | Baseline and Go helper pinned. |
| Terra | Screen independent candidates, close gate evidence gaps, and prepare a prefix-preserving manifest. | Documentary evidence for each gate decision, exact pins, and a clean inventory preflight. |
| Luna | Register the OpenMed IBAN normalization slice if the pinned implementation supports the contract. Rank at most 15 sites and adopt at most five contracts in this slice. | Python whitespace fix, pinned engine checks, and separate ledger accounting. |

Use one isolated worktree per writer. Keep cohort preparation, compiler
development and conversion source review active in parallel. Run one
conversion cluster at a time. Use one shared compilation pool across all
dialects. Measure 1, 4, 6 and 8 workers on the same cross-dialect sample
with equivalent cache settings. Record wall time, peak memory, tail latency,
and operational failures. Start full runs with six workers, the observed
failure-free setting. Use another pool size only when the pilot shows higher
throughput with the same coverage and acceptable resource use.

## Worker pilot

A single host run compiled the same 3,643 sites across 12 frozen repositories
with empty per-process caches. Each family contributed three repositories
selected by size among those with at most 1,020 sites. The compiler returned
identical site results without operational failures in all four trials.

| Workers | Wall time | Slowest repository |
|---:|---:|---:|
| 1 | 82.14 s | 40.81 s |
| 4 | 44.47 s | 38.10 s |
| 6 | 39.29 s | 38.34 s |
| 8 | 39.00 s | 38.47 s |

Keep six workers. Eight saved 0.29 seconds in this sample and the slowest
repository dominated the tail. This pilot measured child-process memory
high-water marks, so aggregate pool memory was outside the measurement.

## Compare on fixed inputs

1. Keep Go support scoped to the class semantics verified by the native
   engine. Keep ECMA internal anchors and Go per-alternative anchors
   fail-closed. Remeasure the same 30 pins with the changed compiler and
   publish exactness and rejection deltas by dialect.
2. Preserve the 30 manifest rows and their order byte for byte at the
   data level. Plan two independent additions per family and reserve two
   more for contrasting boundary idioms. Select all slots on eligibility
   evidence before measuring novelty. Use an explicitly smaller, pinned
   scout if any family lacks two eligible candidates.
3. Screen the Atmos and ali-oss leads against the documented gate. Neither
   has a formal admission decision. Continue looking for independent
   Python and shell repositories whose exact pins pass inventory. The
   existing gate and fork checks apply to all additions.
4. Measure the original prefix and every addition on the same compiler
   revision. Use `scripts/cohort-manifest.py --prefix-manifest` to preserve the prefix
   and compute the expanded digest before inventory. Record pin, engine and helper provenance, ordered site
   identities, per-family first-seen reasons, and all skips. Use a
   checkpoint bound to the expanded cohort or omit conversion context from
   the compiler-only report.
5. Apply the formal stop per family. Each of its last two repositories
   must have site novelty below 3% and no new rejection buckets. When
   categories flatten and the inventory is complete, fund a contrasting
   scout to test what the next corpus adds. Authorize expansion toward 50
   only for a named measurement question supported by eligible pins.

Keep adopted agent-authored contracts in the global conversion ledger.
Track the human-only cohort checkpoint with independently inventoried
eligible questions at exact pins. Include mutation and native-engine
evidence for the OpenMed transformation and document refuted assumptions,
timeouts, and excluded contracts in the conversion close-out.

## Scout intake status

The fresh Atmos draft tested `b9bd2767bc2021b7d4a50cf966f631beb1baf922`.
Its previous candidate pin is stale. The fresh probe found 1,063 sites and
16 extractor errors, so inventory review is needed before consideration for
the frozen cohort. The ali-oss historical pin
`fa263d22ca4c6599cb987c3db6325c86c7a5dc6b` reproduced 132 ECMA sites with
zero extractor errors. Both remain draft admission candidates. The 40-repository
manifest still needs eligible independent Python and shell pins.

## Integrated compiler remeasurement

The two compiler changes were remeasured together on all 30 original pins.
All 16,501 ordered identities reconciled with zero operational failures.
Python gained 147 exact mirrors and Go gained one. Encodable coverage
increased by one Go site. ECMA and shell counts matched the baseline.
The new run used compiler revision `c64e3e7` and exercised compile-only
reporting without a conversion checkpoint.
[Compiler report](../properties/calibration/2026-12-07-calibration-30-r4-compiler-followup/compiler-rejections.json)
