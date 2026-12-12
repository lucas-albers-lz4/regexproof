# Regexproof frozen compiler wave, block 1

The compiler recovered **94 site instances** across
**77 existing canonical IDs** on 24,738 ordered sites at 41 pins.
The corpus includes declaration and test sites. Counts describe Boolean mirror
coverage on the recorded domains, with ASCII as the calibration default.
Product properties use their separate contract denominator.
[Calibration procedure](../../docs/CALIBRATION.md) · [Property contracts](../../docs/CONTRACTS.md)

| Family | Sites | Exact before → after | Inexact | Compiler rejects before → after | Extractor rejects |
|---|---:|---:|---:|---:|---:|
| ECMA | 17,303 | 12,656 → 12,739 | 28 | 386 → 303 | 4,233 |
| Go | 429 | 347 → 358 | 3 | 79 → 68 | 0 |
| POSIX shell | 3,999 | 3,226 → 3,226 | 0 | 198 → 198 | 575 |
| Python | 3,007 | 1,205 → 1,205 | 770 | 1,032 → 1,032 | 0 |
| **Total** | 24,738 | 17,434 → 17,528 | 801 | 1,695 → 1,601 | 4,808 |

The frozen inventory and site order stayed byte-identical. The priority changes
below each passed the six required GitHub Actions contexts on their reviewed
heads, and each squash tree matched its reviewed tree. Fresh runs on those
squash trees reproduced the per-repository counts with zero operational
failures. The recomputed saturation report was byte-identical across these
runs.
[ECMA root CI](https://github.com/lucas-albers-lz4/regexproof/actions/runs/48995715119) ·
[Go CI](https://github.com/lucas-albers-lz4/regexproof/actions/runs/48996800435) ·
[ECMA multiline CI](https://github.com/lucas-albers-lz4/regexproof/actions/runs/48997641219)

## Compiler changes

- **ECMA root alternatives.** Individually wrap true root branches for
  unflagged ASCII Boolean search. Empty branches are supported. Two of the 14
  initial projections remained rejected because their anchors are within
  groups. The 12 gains span 12 canonical IDs and six repositories. Synthetic
  Node/Z3 agreed in 10,395 comparisons. A hoisted start anchor changed 467
  answers. [PR #698](https://github.com/lucas-albers-lz4/regexproof/pull/698) ·
  [Native tests](../../tests/test_ecma_root_search.py)
- **Go dot-all.** Validate the complete leading `(?s)` source using Go, then
  include LF at wildcard positions in the ASCII Boolean search language. The 11
  gains span nine canonical IDs and four repositories. Eight of those site
  instances have native wildcard operations. Synthetic Go/Z3 agreed in 22,248
  comparisons. Ordinary dot changed 354 answers. Cache isolation and original
  source and metadata retention are covered by the focused tests.
  [PR #699](https://github.com/lucas-albers-lz4/regexproof/pull/699) ·
  [Native tests](../../tests/test_re2_leading_dotall.py)
- **ECMA multiline.** Wrap a single root branch with direct line assertions
  for `m`-only ASCII Boolean search. CR and LF both delimit lines on the
  declared domain. The 71 gains span 56 canonical IDs in five repositories.
  Synthetic Node/Z3 agreed in 23,543 comparisons. LF-only and strict
  input-edge mutations changed 2,031 and 3,922 answers, respectively.
  [PR #700](https://github.com/lucas-albers-lz4/regexproof/pull/700) ·
  [Native tests](../../tests/test_ecma_multiline_search.py)

## Remaining compiler and corpus questions

The integrated run after the first two changes yielded 51 ECMA `m`-only
root-line-edge projections on the ASCII search profile across five pins after
path exclusions. Static caller review classified 20 as Boolean-only, four as
mixed Boolean and replacement, and 27 as capture, split, exec, or replacement
consumers. The compiler inventory labels and caller classification answer
separate questions. All 67 retained Python multiline root-edge candidates
used Unicode-default mode under CPython parsing. Python multiline, broad
Unicode boundary and negation, and global substitution require their own
representation, domain or transformation evidence.

A remaining ECMA start-or-delimiter shape has six observed Boolean consumers
with one consuming literal or character-class delimiter and no additional
nested assertions. A synthetic feasibility run agreed across 39,464 Node/Z3
comparisons. The corresponding Go leading `(?m)` feasibility run agreed
across 23,543 comparisons with LF-only line edges. The screened Go callers
use captures, substitution or split, so that slice remains lower priority.

| Read-only candidate | Exact pin | Question and disposition |
|---|---|---|
| Adyen/agent-marketplace | `5b4d0e295a2da6d123cae766bf5e0809bfc86316` | **Defer.** Production configuration names and interpolation declarations yielded eight exact ASCII membership mirrors. The registered Go inventory contains 112 sites. Several interpolation consumers use captures or replacement. |
| cloudposse/atmos | `b9bd2767bc2021b7d4a50cf966f631beb1baf922` | **Hold.** The historical draft pin has 320 sites under the registered Go inventory. The scoped first-party options-reference declaration compiled exactly for membership. Production extracts captures. The prior wider admission draft reported extractor errors and has no GO. |

Both preflights used clean exact checkouts and independent non-fork repository
identities. The 41-repository manifest remains the baseline. TypeScript-Go
remains held and Ali-OSS remains deferred.
[Previous shortlist](2026-12-09-next-candidate-shortlist.md) ·
[Prior follow-up](2026-12-12-frozen-compiler-followup.md)

## Reproduce the calibration

| Revision | Commit | Reviewed head |
|---|---|---|
| Baseline | `4c1b0bd38ad5da30d75c10cf582151f56125773b` | — |
| ECMA root alternatives | `d5e5eeb2d06ce85426d070b818afaf5117207d0e` | `43f0f63a59ee59c3abed488b240a90caa02fd50d` |
| Go dot-all | `2ceb80b129819e511943a7fc5e0307b474d62eeb` | `6b7e1beb20c219f56667433b3ae5c2e99e8799fb` |
| ECMA multiline | `56402581b3b9898d1f7c943bd5d1b1f0093abb6a` | `8ecbf877fe33766d93c8589081076266950accde` |

At each revision prepare clean checkouts of the 41 pins under `checkout_root`,
with each `owner/repo` in `owner--repo`. Install locked regexpp dependencies and
use the same Go helper across runs. The measurements used CPython 3.12.3 and
Z3 5.0.0 with Node 26.14.0, regexpp 3.2.0 and Go 1.27.4. Focused tests also ran
on CPython 3.13.18.

```sh
python scripts/calibration-rejects.py \
  --inventory properties/calibration/2026-12-08-calibration-41-unicode-scout/canonical-observations.json \
  --prefix-manifest properties/calibration/2026-12-08-calibration-40/manifest.json \
  --checkout-root "$checkout_root" --output-dir "$output_dir" --jobs 6
```

Use a distinct `output_dir` outside the frozen inventory for each revision.
The runner verifies each pin, clean checkout and ordered canonical ID before
classifying site instances. The inventory SHA-256 is
`c2cf7ae65e86d16279d264b9413c664e9a2fe20cbf35f2f01421d2eed5ad0cc5`.
The manifest digest is
`647ab03104a4e75424d446eb0d1ab2b9beb0f56f66013accd08abec417052bd5`.
The Go helper binary used for these runs has SHA-256
`1cbc7d2f995d4d65b811b8db9be3d4ec4d1acbf90cb9c08be70b84d8eaa9ed9d`.
[Frozen inventory](2026-12-08-calibration-41-unicode-scout/canonical-observations.json) ·
[Measurement script](../../scripts/calibration-rejects.py)
