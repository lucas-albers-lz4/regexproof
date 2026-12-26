# Regexproof frozen compiler wave, block 10

Two narrowly native-validated ECMA Boolean search profiles recover **14 exact site instances** across **seven existing canonical IDs** on the unchanged 24,738 ordered sites at 41 pinned repositories. These are compile-only ASCII membership mirrors, not product properties. [Prior block](2026-12-12-frozen-compiler-wave-block9.md) · [Calibration procedure](../../docs/CALIBRATION.md) · [Property contracts](../../docs/CONTRACTS.md)

| Family | Sites | Exact before → after | Inexact | Compiler rejects before → after | Extractor rejects |
|---|---:|---:|---:|---:|---:|
| ECMA | 17,303 | 12,765 → 12,779 | 28 | 277 → 263 | 4,233 |
| Go | 429 | 358 → 358 | 3 | 68 → 68 | 0 |
| POSIX shell | 3,999 | 3,226 → 3,226 | 0 | 198 → 198 | 575 |
| Python | 3,007 | 1,222 → 1,222 | 770 | 1,015 → 1,015 | 0 |
| **Total** | **24,738** | **17,571 → 17,585** | **801** | **1,558 → 1,544** | **4,808** |

All 41 exact pins and ordered identities were verified with zero operational failures. The first six changes are one existing canonical ID at the pinned first-party real-router SSR cache-policy `.test` callers. The next eight are six existing canonical IDs at seven Axhub-Make and one SveltyCMS first-party production `.test` callers. There are no other outcome changes. The inventory SHA-256 remains `c2cf7ae65e86d16279d264b9413c664e9a2fe20cbf35f2f01421d2eed5ad0cc5`; the manifest digest remains `647ab03104a4e75424d446eb0d1ab2b9beb0f56f66013accd08abec417052bd5`. Both exact merged-tree runs reproduced their reviewed candidates' 41 repository outcomes, compiler fingerprints, runner digests and engine versions; only revision and the Go helper binary digest differed. Recomputed saturation, closeout and reject-bucket artifacts are byte-identical. Compiler coverage remains separate from formal saturation and the product-property denominator.

## Narrow compiler paths

For unflagged ASCII Boolean `search`, regexpp confirms one root branch shaped `^body(\/?$|\?)`: a literal-character body, sole capture at the suffix, exact optional-slash/end and question-mark arms, and no other assertions. Each branch is independently reparsed and compiled exact, then their search languages are unioned. Captures and result transforms are outside this mirror.

For `i`-only ASCII Boolean `search`, regexpp confirms a final captured `D|$` group where `D` is either the `?#/` character class or a literal question mark, one root branch and no other assertions. The body and delimiter compile as exact fragments under the original ECMA case fold, and the search mirror accepts either a consumed delimiter plus trailing text or strict EOF. Body captures are ignored only for Boolean membership. Other flags, call kinds, delimiter forms, anchors and Unicode domains remain conservative. [Tests for root-start suffix](../../tests/test_ecma_nested_suffix_search.py) · [Tests for captured terminal suffix](../../tests/test_ecma_captured_terminal_search.py) · [Semantics](../../docs/SEMANTICS.md)

The first implemented mirror agreed with Node 26.14.0 on 7,514 benign synthetic ASCII subjects; dropping the question arm or adding end after it changed four and three answers. The second independent projection and implemented mirror each agreed with Node on 15,872 benign comparisons over the eight pinned first-party patterns; dropping the delimiter and EOF arms changed 1,088 and 208 answers. CPython 3.12.16 and 3.13.18 each passed 298 focused and Golden tests for the first profile and 213 for the second; Ruff and whitespace checks passed. The frozen runner used Z3 5.0.0, regexpp 3.2.0, Node 26.14.0 and Go 1.27.4. Both compiler PRs passed all six required exact-head contexts (verify runs `49051893648` and `49052778728`), with 26 successes and one advisory CodeRabbit skip on each rollup; no actionable review was available. Both guarded squash merges have the same Git tree as their reviewed heads. [Compiler PR #713](https://github.com/lucas-albers-lz4/regexproof/pull/713) · [Compiler PR #714](https://github.com/lucas-albers-lz4/regexproof/pull/714)

Source review refuted an earlier mutation-test claim: a final-LF input made both the original and proposed strict-end mutant reject under Node without `m`, so it did not test mutation sensitivity. The guard now changes the question-mark arm and flips the answer on a benign query suffix. The similar unflagged visulima packem config declarations remain outside this profile because their downstream Boolean consumer was not established.

## Remaining questions

The path-screened residual ranking now retains 422 Python word-boundary, 162 Unicode single-character negation, 93 Python multiline, 92 Python lookaround, 49 Python negated-shorthand, 47 Go inline-flag, 41 shell per-alternative-anchor, 40 Python per-alternative-anchor, and 33 ECMA per-alternative-anchor rejects. These are compiler-rejection counts, not product findings. ECMA path-screened per-alternative-anchor declined 41→33 from the `i` captured terminal path; the six real-router example gains are excluded by the provisional path screen but counted in the all-site metric.

Broad Unicode boundary and negation remain held without a justified subject-domain or representation argument. Generic Python multiline remains held on result-consuming callers; Go multiline consumers use captures, replacement or split. The shell grouped-prefix case remains held on GNU/BusyBox NUL divergence. Global substitution remains a transformation. Four similar visulima packem regex declarations have no established Boolean consumer. The committed corpus shortlist still holds archived TypeScript-Go, Atmos, inaccessible three-ui/JARVIS and test-copy RustPython/Cinder; Ali-OSS, Hippo, Adyen and TIMM remain deferred. No scout, cohort increment, product property or external disclosure occurred.

A subsequent Python grouped-prefix question remains for the next block: three pinned first-party Boolean searches have `(^|D)` prefixes and additional body captures. Extending the prior gate requires original CPython parse checks for those captures and inner assertions, exact Unicode body lowering, metadata/cache regression and another fixed-pin run. Forge's larger PII classifier family uses word boundaries on arbitrary string names and remains held under the Unicode-domain rule.

## Reproduce the fixed-pin measurement

| Revision | Commit | Reviewed head |
|---|---|---|
| Block 9 published baseline | `dd2fe6e624b521b508782a4f6929315b97e48cfd` | — |
| ECMA root-start nested suffix | `2db6ba5c7f915591bef2527b569eb2d3cf77cf13` | `29410d71728bfa857f4c0536dd0dd6f4f63ae485` |
| ECMA `i` captured terminal suffix | `cb6174f5be58cdfcb5d855007732a9656f934724` | `4fb940219d5923e16ecd4d7e699a8aa9eecf9358` |

Prepare clean detached checkouts of the 41 recorded pins under `checkout_root` in `owner--repo` paths. Install locked regexpp dependencies and build the Go helper. Run each compiler revision with a separate `output_dir`:

```sh
python scripts/calibration-rejects.py \
  --inventory properties/calibration/2026-12-08-calibration-41-unicode-scout/canonical-observations.json \
  --prefix-manifest properties/calibration/2026-12-08-calibration-40/manifest.json \
  --checkout-root "$checkout_root" --output-dir "$output_dir" --jobs 6
```

The runner verifies every exact pin, clean checkout and ordered canonical ID before classifying. [Frozen inventory](2026-12-08-calibration-41-unicode-scout/canonical-observations.json) · [Measurement script](../../scripts/calibration-rejects.py)
