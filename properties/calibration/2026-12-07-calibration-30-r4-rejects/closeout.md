# Compiler rejection measurement for 30-r4

The complete compile-only run matched all 30 checkouts to their manifest pins
and reconciled 16,501 ordered canonical site identities to the frozen
inventory. It recorded 12,925 encodable sites, 1,207 compiler rejections,
2,369 extractor pre-rejections, and zero operational failures. Of the
encodable mirrors, the compiler marked 12,243 exact and 682 inexact under
their declared domains. Python accounted for 658 inexact encodable mirrors,
ECMA for 21, and Go for three.

| Family | Repositories | Sites | Encodable | Compiler rejects | Extractor pre-rejects | New reasons in ten additions |
|---|---:|---:|---:|---:|---:|---|
| ECMA | 8 | 11,090 | 8,748 | 324 | 2,018 | `internal-anchor` |
| Go | 8 | 368 | 245 | 123 | 0 | `per-alternative-anchor`, `negated-shorthand` |
| POSIX shell | 6 | 3,220 | 2,701 | 168 | 351 | None |
| Python | 8 | 1,823 | 1,231 | 592 | 0 | None |

The ECMA reason first appeared in visulima and accounts for three sites.
The Go reasons first appeared in octo-server and kubilitics and account for
two and one sites respectively. First appearances follow the frozen manifest
order within each family. The histogram reflects the first reason emitted by
the compiler at each site. Extractor pre-rejections never contribute to a
compiler bucket.

All four families remain productive under the formal rule. The last two
repositories in each family both exceed the 3% site-novelty threshold. The
separate checkpoint remains at 12 human questions and zero independently
verified replays.

## Compiler follow-up

- Go positive character classes containing a complemented ASCII shorthand
  are the narrowest newly observed follow-up. The three synthetic classes
  exercised digit, word and whitespace shorthands. Native Go compiled each
  class and returned the expected ASCII membership. The current compiler
  refused to emit a mirror for each.
- Go per-alternative anchors require branch-aware search semantics. The
  synthetic native example showed that the left branch admits a suffix and
  the right branch admits a prefix. Keep the compiler rejection until a
  lowering can preserve those semantics per branch.
- ECMA internal anchors can occur in an empty-language concatenation or in
  an alternative in a native-valid expression that matches. Keep the general
  compiler rejection and classify source idioms before selecting a sound,
  narrower lowering.
- Shell and Python added no reason strings in the increment. Favor a
  contrasting pinned slice over repeating the same sampling mix when another
  compiler measurement has a defined question. Existing coverage limitations
  can independently justify compiler work.

The [synthetic checks](synthetic-native-checks.json) used Node and Go and
covered six compiler rejections and 22 native membership cases. They establish
the status of those synthetic constructs. The run did not examine native
acceptance at the extracted cohort sites.

## Reproduction

Use the exact pins and a checkout directory named `owner--repository` per
repository. Install the ECMA dependency from its lockfile with
`npm ci --prefix helpers/ecma`. The runner builds the Go helper if missing
and verifies all four compiler preflights. Run it with the recorded Python
and Z3 version.

```sh
python scripts/calibration-rejects.py \
  --inventory properties/calibration/2026-12-07-calibration-30-r4/canonical-observations.json \
  --prefix-manifest properties/calibration/2026-09-12-calibration-20-r2/manifest.json \
  --conversion-report properties/calibration/2026-12-07-calibration-30-r4/conversion-report.json \
  --checkout-root /path/to/pinned-checkouts \
  --output-dir /path/to/new-report-dir \
  --jobs 6
```

The [compiler report](compiler-rejections.json) records the source revision,
compiler fingerprint, runner hash, helper versions, exactness metadata, and
per-pin reason histograms. It counts encodable mirrors by the compiler's
explicit exactness status under the declared domain. Mirror metadata does
not establish a product proof or native-engine equivalence on its own.
The [reject-bucket map](reject-buckets.json) is compatible with the standard
calibration CLI. The [saturation report](saturation-report.json) and
[close-out](closeout.json) use the existing rules and checkpoint.
