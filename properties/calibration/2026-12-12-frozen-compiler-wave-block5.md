# Regexproof frozen compiler wave, block 5

Two narrow ECMA search lowerings recovered **nine exact site instances** across **eight existing canonical IDs** on the unchanged 24,738 ordered sites at 41 pinned repositories. The corpus includes declarations and tests. These are compile-only Boolean mirror counts on the recorded ASCII domain. They do not establish the callers' input alphabet or add product properties. [Prior block](2026-12-12-frozen-compiler-wave-block1.md) · [Calibration procedure](../../docs/CALIBRATION.md) · [Property contracts](../../docs/CONTRACTS.md)

| Family | Sites | Exact before → after | Inexact | Compiler rejects before → after | Extractor rejects |
|---|---:|---:|---:|---:|---:|
| ECMA | 17,303 | 12,739 → 12,748 | 28 | 303 → 294 | 4,233 |
| Go | 429 | 358 → 358 | 3 | 68 → 68 | 0 |
| POSIX shell | 3,999 | 3,226 → 3,226 | 0 | 198 → 198 | 575 |
| Python | 3,007 | 1,205 → 1,205 | 770 | 1,032 → 1,032 | 0 |
| **Total** | **24,738** | **17,528 → 17,537** | **801** | **1,601 → 1,592** | **4,808** |

The ordered inventory, manifest prefix, site identities, and generated saturation stayed unchanged. Each exact squash tree matched its reviewed PR head and reproduced the per-repository outcome counts on fresh 41-pin runs. All runs had zero operational failures. The recomputed saturation, closeout and rejection-bucket files were byte-identical. Formal saturation and product-property counts are separate from these compiler gains.

## Compiler changes and checks

- **Start or delimiter.** regexpp validates one root `(?:^|D)` group, a single consuming literal or class delimiter, an exact bare body and optional final `$`. The compiler unions independently padded start and delimiter branches. Literal line-terminator delimiters, captures, other assertions, unsupported flags and non-search calls remain rejected. The six gains were five existing IDs across Visulima and SveltyCMS. Six original sources agreed with Node over 3,888 benign synthetic subjects; focused synthetic fixtures and two active mutations cover edge semantics. The reviewed head passed all six strict required CI contexts, expanded compiler diff-fuzz, CodeQL and Dependency Review. A stale cross-dialect test assertion caused one initial Golden failure and was corrected before the green head. [PR #702](https://github.com/lucas-albers-lz4/regexproof/pull/702) · [Tests](../../tests/test_ecma_prefix_search.py)
- **Paired delimiter and EOF.** regexpp validates a capture-free root shape with a start-or-delimiter group and a terminal `D|$` or `D|$|D` group. Bare fragment compilation and a narrow dispatcher precheck preserve strict EOF and the existing A1B fallback. The three gains are three existing IDs in Visulima. Four synthetic fixtures agreed with Node/Z3 across 30,060 comparisons; strict-start, drop-EOF and unconstrained-suffix mutations changed 114, 92 and 293 answers. The three original sources agreed on 1,953 benign synthetic subjects. [PR #703](https://github.com/lucas-albers-lz4/regexproof/pull/703) · [Tests](../../tests/test_ecma_suffix_search.py)

[Prefix CI](https://github.com/lucas-albers-lz4/regexproof/actions/runs/49036386879) · [Suffix CI](https://github.com/lucas-albers-lz4/regexproof/actions/runs/49037279779)

CPython 3.12.16 and 3.13.18 each passed the focused and Golden suites for both changes (330 tests on the corrected prefix head; 396 on the suffix head). Z3 was 5.0.0, Node 26.14.0, regexpp 3.2.0 and Go 1.27.4. Whole-tree Ruff and whitespace checks passed. The first prefix exploration appeared to gain eight rows; exact-ID review refuted that scope because a split consumer and a capture consumer were also admitted. The final native gate excludes both, leaving exactly six intended prefix gains. No other ECMA outcomes changed in the 17,303-row site comparison for each change.

## Corpus decisions and remaining questions

No repository was added to the immutable 41-pin baseline and no product-property denominator changed. The exact-pin first-party Adyen candidate remains **deferred** because its interesting interpolation consumers need capture or replacement semantics. The historical Atmos draft remains **held** without admission GO. The earlier TypeScript-Go hold and Ali-OSS defer remain in force. This block retried the exact-pin source-access gate for `nirholas/three-ui` and `drussell23/JARVIS`; both repository lookup and remote access remained unavailable, so neither could pass read-only preflight or justify a new scout. [Candidate shortlist](2026-12-09-next-candidate-shortlist.md)

The post-change rank has 57 path-screened ECMA per-alternative-anchor rejects, 422 Python word-boundary rows, 162 Python Unicode single-character-negation rows, 93 Python multiline rows, 47 Go inline-flag rows and 41 POSIX shell per-alternative-anchor rows. These are compiler inventory counts, not eligible product contracts. The Python Unicode profiles still lack caller input-domain evidence. The previously probed Go multiline callers use capture, split or replacement. Global substitution remains a transformation. A next compiler slice should first classify first-party consumers of the residual shell and ECMA anchor rows and run native parity on a specific recurrent shape; the current measurements do not justify broadening those gates.

## Reproduce the fixed-pin measurement

| Revision | Commit | Reviewed head |
|---|---|---|
| Block 1 published baseline | `60de3e9c52b9fc92bb5818a4b4204c39279330b2` | — |
| Start or delimiter | `a8a7d3da72f354728cb8ac295435e0832c66b88e` | `220c9de5698cfeb059ca631adca00dfe696d4913` |
| Paired delimiter and EOF | `29b2314d527742d09147e9b57ab19553385476dd` | `8cb32b2a694c2a4aec57da614a029fa46fc603e1` |

Prepare clean detached checkouts of the 41 recorded pins under `checkout_root` in `owner--repo` paths. Install locked regexpp dependencies and build the Go helper. Run each revision with its own `output_dir`:

```sh
python scripts/calibration-rejects.py \
  --inventory properties/calibration/2026-12-08-calibration-41-unicode-scout/canonical-observations.json \
  --prefix-manifest properties/calibration/2026-12-08-calibration-40/manifest.json \
  --checkout-root "$checkout_root" --output-dir "$output_dir" --jobs 6
```

The runner verifies every exact pin, clean checkout and ordered canonical ID before classifying. Inventory SHA-256: `c2cf7ae65e86d16279d264b9413c664e9a2fe20cbf35f2f01421d2eed5ad0cc5`. Manifest digest: `647ab03104a4e75424d446eb0d1ab2b9beb0f56f66013accd08abec417052bd5`. [Frozen inventory](2026-12-08-calibration-41-unicode-scout/canonical-observations.json) · [Measurement script](../../scripts/calibration-rejects.py)
