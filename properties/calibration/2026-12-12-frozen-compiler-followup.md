# Compiler follow-up on the frozen 41-repository calibration

The two compiler changes recovered **251 exact site instances** across
**231 existing canonical IDs**. Each run reconciled the same 24,738 ordered
site instances at all 41 repository pins with zero operational failures.
The inventory includes declaration and test sites. These are compiler
classifications on the recorded domains, with ASCII as the calibration
default. Product conversion has its own property-contract denominator.
[Calibration procedure](../../docs/CALIBRATION.md) · [Property contracts](../../docs/CONTRACTS.md)

| Dialect | Sites | Exact, before → after | Inexact | Compiler rejects, before → after | Extractor rejects |
|---|---:|---:|---:|---:|---:|
| ECMA | 17,303 | 12,458 → 12,656 | 28 | 584 → 386 | 4,233 |
| Go | 429 | 294 → 347 | 3 | 132 → 79 | 0 |
| POSIX shell | 3,999 | 3,226 → 3,226 | 0 | 198 → 198 | 575 |
| Python | 3,007 | 1,205 → 1,205 | 770 | 1,032 → 1,032 | 0 |
| **Total** | **24,738** | **17,183 → 17,434** | **801** | **1,946 → 1,695** | **4,808** |

## Merged changes and native evidence

- **ECMA.** For unflagged Boolean membership over ASCII, the compiler lowers
  positive `[\s\S]` and `[\w\W]` pairs in either order after validating the
  original source and its surrounding syntax. The 198 gains cover 178
  existing IDs in seven repositories. The `negated-shorthand` bucket fell
  from 231 to 31, with two rows now classified as `internal-anchor`.
  Synthetic Node/Z3 agreed on 35,399 comparisons, including NUL and line
  terminators. Substituting ordinary dot disagreed 372 times. Each focused
  CPython run passed 106 tests.
  [PR #695](https://github.com/lucas-albers-lz4/regexproof/pull/695) · [Native regression](../../tests/test_ecma_complement_pairs.py)
- **Go.** For ordinary Boolean search over ASCII, the compiler handles one
  leading `(?i)` on supported syntax. Native validation uses the original
  expression, and the mirror retains the original source, flags and call
  label. All 53 gains came from `inline-flag`, across 53 existing IDs in six
  repositories. Synthetic Go/Z3 agreed on 121,104 comparisons across 156
  patterns. Removing case folding disagreed 5,587 times. Each focused
  CPython run passed 314 tests.
  [PR #696](https://github.com/lucas-albers-lz4/regexproof/pull/696) · [Native regression](../../tests/test_re2_leading_ignorecase.py)

All six required GitHub Actions checks passed on each reviewed head.
Git tree comparison confirmed each squash merge matches its reviewed head.
CodeRabbit skipped both automatic reviews and supplied no code findings.
The checked-in semantics describe the admitted Boolean paths. Stateful
substitution and replacement output remain outside those paths.
[Semantics](../../docs/SEMANTICS.md) · [ECMA CI](https://github.com/lucas-albers-lz4/regexproof/actions/runs/48941056083) · [Go CI](https://github.com/lucas-albers-lz4/regexproof/actions/runs/48945897429)

## Shortlist decisions

Read-only preflight used the recorded, clean pins and first-party callers.
Both follow-ups were compile-only. The calibration still has 41 repositories.
[Exact-pin shortlist](2026-12-09-next-candidate-shortlist.md)

- **Hold Microsoft TypeScript-Go** at
  `34ffe2a2531a226da0046d213899ae0b721229b0`. Do production version and range
  readers expose another Go blocker? Of 51 Go sites inventoried, 11 were in
  scope. #696 moved their result from 3/11 to 11/11 exact. The repository is
  archived, one generated test source exceeded the scan size limit, and
  its lineage overlap with `ryanrasti/typenix` remains unresolved.
- **Defer Ali-OSS** at `fa263d22ca4c6599cb987c3db6325c86c7a5dc6b`. Do first-party
  endpoint and region configuration checks add an ECMA contrast? Of 132 ECMA
  sites inventoried, all three scoped checks compiled exactly throughout.
  The historical admission record is a draft.

## Remaining compiler gaps

| Dialect | Largest final compiler reject buckets | Follow-up evidence |
|---|---|---|
| ECMA | `per-alternative-anchor` 102, `m-flag` 87 | Of 29 root-alternation rows, 14 fit the unflagged ASCII search profile. A synthetic branch-union projection agreed on 10,395 comparisons and a hoisted-start-anchor mutation disagreed 467 times. The projection remains unshipped. |
| Go | `inline-flag` 78 | Eleven of 25 leading `(?s)` rows fit the shared source profile and parse natively. This is structural evidence for a possible dot-all slice. |
| POSIX shell | `gnu-extension` 82, `per-alternative-anchor` 81 | These remain the largest measured shell compiler gaps. |
| Python | `word-boundary` 466, `unicode-not-literal` 193, `m-flag` 108 | Unicode mode accounts for 463 boundary rows and all 193 single-character negation rows. Broad admission is held pending an exact treatment of the subject domain. |

## Reproduce the calibration

Measure at `af66a9eb65a4fa5f560986a1056daed3742ffcbe` (before both changes),
`f256d3bfb4586c5c910ea5c25020c55871a696e9` (ECMA squash merge), and
`c387f7ba12f206bb6248428910c9ae777b315841` (Go squash merge).
The corresponding reviewed heads were
`34ef3330076e668670e8330596ac54278c271377` and
`d0ab743867e52daaba3cec52f763ed761a6ec6fc`.
The calibration used CPython 3.12.3, Z3 5.0.0, Node 26.14.0, regexpp 3.2.0,
and Go 1.27.4. Focused tests also ran on CPython 3.13.18.

Prepare clean checkouts of the 41 exact pins under `checkout_root`, with
each `owner/repo` in `owner--repo`. Install the locked ECMA helper
dependencies and use the same Go helper binary across runs. From each
revision's repository root, set `output_dir` to a distinct directory
outside the frozen inventory and run the compiler rejection measurement.

```sh
python scripts/calibration-rejects.py \
  --inventory properties/calibration/2026-12-08-calibration-41-unicode-scout/canonical-observations.json \
  --prefix-manifest properties/calibration/2026-12-08-calibration-40/manifest.json \
  --checkout-root "$checkout_root" --output-dir "$output_dir" --jobs 6
```

The inventory file SHA-256 is
`c2cf7ae65e86d16279d264b9413c664e9a2fe20cbf35f2f01421d2eed5ad0cc5`.
The canonical manifest digest is
`647ab03104a4e75424d446eb0d1ab2b9beb0f56f66013accd08abec417052bd5`.
The runner checks ordered identities and emits `compiler-rejections.json`.
A fresh run on the final compiler squash reproduced the reviewed head's
per-repository outcomes. The recalculated `saturation-report.json` was
byte-identical across the comparison runs. The exact-site gains use existing
identities, so canonical novelty retains the original calibration denominator.
[Frozen inventory](2026-12-08-calibration-41-unicode-scout/canonical-observations.json) · [Measurement script](../../scripts/calibration-rejects.py)
