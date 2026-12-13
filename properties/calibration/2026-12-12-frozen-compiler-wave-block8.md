# Regexproof frozen compiler wave, block 8

A narrow Python root-alternative path recovered **seven exact site instances** across **four existing canonical IDs** on the unchanged 24,738 ordered sites at 41 pinned repositories. These are compile-only Unicode Boolean membership mirrors. They do not establish product input domains or add properties. [Prior block](2026-12-12-frozen-compiler-wave-block7.md) · [Calibration procedure](../../docs/CALIBRATION.md) · [Property contracts](../../docs/CONTRACTS.md)

| Family | Sites | Exact before → after | Inexact | Compiler rejects before → after | Extractor rejects |
|---|---:|---:|---:|---:|---:|
| ECMA | 17,303 | 12,765 → 12,765 | 28 | 277 → 277 | 4,233 |
| Go | 429 | 358 → 358 | 3 | 68 → 68 | 0 |
| POSIX shell | 3,999 | 3,226 → 3,226 | 0 | 198 → 198 | 575 |
| Python | 3,007 | 1,205 → 1,212 | 770 | 1,032 → 1,025 | 0 |
| **Total** | **24,738** | **17,554 → 17,561** | **801** | **1,575 → 1,568** | **4,808** |

The ordered inventory, manifest prefix and site identities stayed fixed. The candidate compiler source was measured before the test and documentation commit; its compiler fingerprint matches the committed head and tree-identical squash merge. Both measurements reconciled all 41 pinned repositories with zero operational failures; exactly seven Python outcomes changed from `per-alternative-anchor` rejection to exact, with no other outcome changes. The exact merge reproduced all per-repository outcomes, family totals, compiler fingerprint, runner digest and engine versions. Its report differed from the candidate run only in revision and Go helper binary digest; recomputed saturation, closeout and reject-bucket files were byte-identical. Compiler coverage remains separate from formal saturation and product-property counts.

## Narrow compiler path

For unflagged Python `search`, the compiler recognizes two group-free source alternatives with independent `^` and `$` edges, validates the original expression with CPython, and compiles each arm separately. Each arm must be exact on the Unicode domain. Their individually search-wrapped languages are unioned, preserving Python's final-LF `$` behavior. Other flags, nested or extra alternatives, captures, complex escapes and other call kinds retain their conservative outcomes. CPython's parsed AST can factor common branch prefixes, so the gate checks the original source. [Compiler PR #709](https://github.com/lucas-albers-lz4/regexproof/pull/709) · [Required CI](https://github.com/lucas-albers-lz4/regexproof/actions/runs/49047184665) · [Tests](../../tests/test_py_re_root_search.py) · [Semantics](../../docs/SEMANTICS.md)

Four pinned source patterns agreed with CPython and Z3 on 4,916 benign Unicode subjects each, including NUL, LF, CR, U+2028, accented and non-BMP characters. Removing a branch-local start anchor changes acceptance. Original-source parse authority, unsupported profiles, metadata and cache isolation have focused regressions. CPython 3.12.16 and 3.13.18 each passed 215 focused and Golden tests. Ruff and whitespace checks passed. The frozen runner used Z3 5.0.0, Node 26.14.0, regexpp 3.2.0 and Go 1.27.4.

All six required GitHub Actions contexts passed on the reviewed head; the rollup had 26 successes and one advisory CodeRabbit skip, with no actionable review. The guarded squash merge has the same Git tree as the reviewed head.

All seven gains are in the pinned Forge repository: five first-party production declarations and two test instances. The source uses identifiers and model-name checks, but this measurement asserts only regex membership. The unchanged inventory SHA-256 is `c2cf7ae65e86d16279d264b9413c664e9a2fe20cbf35f2f01421d2eed5ad0cc5`; manifest digest is `647ab03104a4e75424d446eb0d1ab2b9beb0f56f66013accd08abec417052bd5`. No repository pin, new canonical ID or product denominator changed.

## Next compiler and corpus decisions

Fresh integrated residual ranking retains 422 path-screened Python word-boundary, 162 Unicode single-character negation, 93 multiline, 50 root-alternative, 49 negated-shorthand, 47 Go inline-flag, and 41 each ECMA and shell per-alternative-anchor rejects. Broad Unicode word-boundary and negation lack a justified representation or subject-domain case. A synthetic Python multiline root-line projection agreed on 4,284 CPython/Z3 Unicode comparisons; strict input-start and CR-as-line-start mutations disagreed 105 and 109 times. Of 60 explicit `m` search rows, 17 compile exactly with `m` removed, but source review mixes Boolean tests, capture extraction and `findall` counts. Generic admission is held until caller provenance can separate membership from result-consuming operations. The earlier shell GNU/BusyBox NUL divergence, Axhub capture provenance and global-substitution transformation holds stand.

Read-only preflight of rank-70 ungated `huggingface/pytorch-image-models` at clean detached `2836eb01ee3e668acfa0f06548d209ec0c786464` confirmed an independent nonfork repository. The registered Python extractor scanned 322 files, found 65 sites and zero oversize. Current compile-only outcomes were 15 exact, 49 inexact and one lookaround reject. Its first-party model-source prefix uses explicit ASCII `fullmatch` and is already exact; the other sites are mostly model checkpoint key extraction or substitution. **Defer** admission because the pin does not answer a new first-party Python Unicode or line-anchor question. RustPython and Cinder test-copy holds, NHS Hippo bundled-code defer, prior Adyen/Atmos/TypeScript-Go/Ali-OSS dispositions, and inaccessible three-ui/JARVIS holds stand. No scout, cohort increment, product property or external disclosure occurred.

## Reproduce the fixed-pin measurement

| Revision | Commit | Reviewed head |
|---|---|---|
| Block 7 published baseline | `225eb472920ce77fb934ebd9325f046de266728c` | — |
| Python root alternatives | `110d5c372644c0905edf54e24aca08aaf1688c7a` | `74c6791efc61ea33298117b0cf7a7848f6eb64ce` |

Prepare clean detached checkouts of the 41 recorded pins under `checkout_root` in `owner--repo` paths. Install locked regexpp dependencies and build the Go helper. Run each revision with its own `output_dir`:

```sh
python scripts/calibration-rejects.py \
  --inventory properties/calibration/2026-12-08-calibration-41-unicode-scout/canonical-observations.json \
  --prefix-manifest properties/calibration/2026-12-08-calibration-40/manifest.json \
  --checkout-root "$checkout_root" --output-dir "$output_dir" --jobs 6
```

The runner verifies every exact pin, clean checkout and ordered canonical ID before classifying. [Frozen inventory](2026-12-08-calibration-41-unicode-scout/canonical-observations.json) · [Measurement script](../../scripts/calibration-rejects.py)
