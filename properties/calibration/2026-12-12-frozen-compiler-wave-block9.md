# Regexproof frozen compiler wave, block 9

A narrow Python path-search profile recovers **ten exact site instances** across **ten existing canonical IDs** on the unchanged 24,738 ordered sites at 41 pinned repositories. These are compile-only Unicode Boolean membership mirrors, not product properties. [Prior block](2026-12-12-frozen-compiler-wave-block8.md) · [Calibration procedure](../../docs/CALIBRATION.md) · [Property contracts](../../docs/CONTRACTS.md)

| Family | Sites | Exact before → after | Inexact | Compiler rejects before → after | Extractor rejects |
|---|---:|---:|---:|---:|---:|
| ECMA | 17,303 | 12,765 → 12,765 | 28 | 277 → 277 | 4,233 |
| Go | 429 | 358 → 358 | 3 | 68 → 68 | 0 |
| POSIX shell | 3,999 | 3,226 → 3,226 | 0 | 198 → 198 | 575 |
| Python | 3,007 | 1,212 → 1,222 | 770 | 1,025 → 1,015 | 0 |
| **Total** | **24,738** | **17,561 → 17,571** | **801** | **1,568 → 1,558** | **4,808** |

All 41 exact pins and ordered identities were verified with zero operational failures. The ten changes are all in the pinned first-party Bernstein path detector at `src/bernstein/core/security/sensitive_file_detector.py`: ten `per-alternative-anchor` rejections became exact, with no other outcome change. Its caller uses `if pattern.search(path)` only as a Boolean. Capture values and result transforms are outside the claim. The inventory SHA-256 remains `c2cf7ae65e86d16279d264b9413c664e9a2fe20cbf35f2f01421d2eed5ad0cc5`; the manifest digest remains `647ab03104a4e75424d446eb0d1ab2b9beb0f56f66013accd08abec417052bd5`. The exact merged-tree run reproduced all 41 candidate repository outcomes, compiler fingerprint, runner digest and engine versions. Its report differs from the candidate only in revision and Go helper binary digest; recomputed saturation, closeout and reject-bucket artifacts are byte-identical. Compiler coverage remains separate from formal saturation and the product-property denominator.

## Narrow compiler path

For unflagged Python `search`, the compiler recognizes the source shape `(^|/)body$` only when the original CPython parse confirms that prefix group as the sole capture and the final `$`. The body contains no groups, alternatives or anchors and compiles exact over Unicode. The mirror unions the input-start and slash-prefixed branches, preserving Python's final-LF `$`. Other flags, call kinds, captured bodies, nested anchors and inexact Unicode bodies retain conservative outcomes. Internal `\Z` and `\A` assertions are explicitly excluded after a source-shape review identified a possible false final-LF acceptance.

The implemented mirror agreed with native CPython on 6,348 benign synthetic comparisons and 2,460 benign pinned-source comparisons, including NUL, LF, CR and non-ASCII subjects. Removing the slash arm or requiring strict end changes 16 and five answers respectively. CPython 3.12.16 and 3.13.18 each passed 189 focused and Golden tests; Ruff and whitespace checks passed. The frozen runner used Z3 5.0.0, Node 26.14.0, regexpp 3.2.0 and Go 1.27.4. [Compiler PR #711](https://github.com/lucas-albers-lz4/regexproof/pull/711) · [Tests](../../tests/test_py_re_start_or_slash.py) · [Semantics](../../docs/SEMANTICS.md)

All six required GitHub Actions contexts passed on the reviewed head; the rollup had 26 successes and one advisory CodeRabbit skip, with no actionable review. The guarded squash merge has the same Git tree as the reviewed head.

## Remaining questions

The exact site overlay of the frozen cohort leaves 422 path-screened Python
word-boundary, 162 Unicode single-character negation, 93 Python multiline,
92 Python lookaround, 49 Python negated-shorthand, 47 Go inline-flag, and
40 Python per-alternative-anchor rejects. These are compiler-rejection counts,
not ranked product findings. The grouped-prefix gain removes ten of the prior
50 path-screened Python per-alternative-anchor rejects.

Broad Unicode boundary and negation remain held without a justified subject-domain or representation argument. Generic Python multiline remains held on caller provenance; Go multiline consumers use captures, replacement or split. The shell grouped-prefix case remains held on GNU/BusyBox NUL divergence. Global substitution remains a transformation, not Boolean membership. The committed corpus shortlist and exact-pin holds/defer decisions remain in force. No scout, cohort increment, product property or external disclosure occurred.

Source review refuted a tempting multiline promotion: three Bernstein `^...`
patterns in `src/bernstein/core/git/git_basic.py` appear as `search` in the
declaration inventory, but the production caller uses `.findall(diff)` counts.
An exact Boolean search projection would not certify those counts. Other
retained multiline rows also mix Boolean uses with captures and transforms.

## Reproduce the fixed-pin measurement

| Revision | Commit | Reviewed head |
|---|---|---|
| Block 8 published baseline | `de2798cda0b9e104ecbb1fda0ce2ae25529460fc` | — |
| Python grouped prefix | `7a405293d970958a8f613831c8db344e368f61c9` | `6f96d848979daefa17e3b68c89667dc024b448b0` |

Prepare clean detached checkouts of the 41 recorded pins under `checkout_root` in `owner--repo` paths. Install locked regexpp dependencies and build the Go helper. Run the baseline and compiler revisions with separate `output_dir` values:

```sh
python scripts/calibration-rejects.py \
  --inventory properties/calibration/2026-12-08-calibration-41-unicode-scout/canonical-observations.json \
  --prefix-manifest properties/calibration/2026-12-08-calibration-40/manifest.json \
  --checkout-root "$checkout_root" --output-dir "$output_dir" --jobs 6
```

The runner verifies every exact pin, clean checkout and ordered canonical ID before classifying. [Frozen inventory](2026-12-08-calibration-41-unicode-scout/canonical-observations.json) · [Measurement script](../../scripts/calibration-rejects.py)
