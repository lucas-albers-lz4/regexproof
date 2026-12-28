# Regexproof frozen compiler wave, block 11

Two native-parsed Boolean search profiles recover **five exact site instances** across five existing canonical IDs on the unchanged 24,738 ordered sites at 41 pinned repositories. These are compile-only membership mirrors, not product properties. [Prior block](2026-12-12-frozen-compiler-wave-block10.md) · [Calibration procedure](../../docs/CALIBRATION.md) · [Property contracts](../../docs/CONTRACTS.md)

| Family | Sites | Exact before → after | Inexact | Compiler rejects before → after | Extractor rejects |
|---|---:|---:|---:|---:|---:|
| ECMA | 17,303 | 12,779 → 12,781 | 28 | 263 → 261 | 4,233 |
| Go | 429 | 358 → 358 | 3 | 68 → 68 | 0 |
| POSIX shell | 3,999 | 3,226 → 3,226 | 0 | 198 → 198 | 575 |
| Python | 3,007 | 1,222 → 1,225 | 770 | 1,015 → 1,012 | 0 |
| **Total** | **24,738** | **17,585 → 17,590** | **801** | **1,544 → 1,539** | **4,808** |

The Python gains are one Forge identifier-name classifier and two Bernstein path detectors. Their pinned first-party callers use `.search` only as a Boolean. The ECMA gains are two SveltyCMS `fieldTest` `.test` callers. All other 3,004 Python and 17,301 ECMA site outcomes and the other two family aggregates are unchanged. All 41 clean exact pins and ordered identities were verified with zero operational failures. The inventory SHA-256 remains `c2cf7ae65e86d16279d264b9413c664e9a2fe20cbf35f2f01421d2eed5ad0cc5`; manifest digest remains `647ab03104a4e75424d446eb0d1ab2b9beb0f56f66013accd08abec417052bd5`. Both exact merged-tree runs reproduced reviewed 41-repository outcomes, compiler fingerprints, runner digests and engine versions; only revision and Go helper binary SHA differed. Recomputed saturation, closeout and reject-bucket artifacts are byte-identical. Compiler coverage remains separate from formal saturation and the product-property denominator.

## Narrow compiler path

For unflagged Unicode Boolean `search`, CPython confirms the exact source shape `(^|D)body$` with `D` equal to slash or underscore. The body contains only literal characters, unnamed capturing groups and literal alternatives; it has no nested assertion, flags, repetition or other operator. A separately compiled `fullmatch` child must be exact over Unicode. The mirror unions the input-start and delimiter-prefixed search languages, preserving Python's final-LF `$` semantics. Captured values are not mirrored. Other flags, call kinds and unsupported body shapes remain conservative; capture-result properties are outside this membership claim. [Tests](../../tests/test_py_re_captured_prefix.py) · [Semantics](../../docs/SEMANTICS.md)

The independent projection agreed with CPython 3.12.16 on 4,206 benign Unicode subjects; removing the delimiter arm or replacing `$` with strict `\Z` changed nine and three answers. The implemented original-source mirror agreed on the same 4,206 subjects under both CPython 3.12.16 and 3.13.18. Both versions passed 252 focused/Golden tests including malformed-source parse authority, cache isolation, metadata, empty body branch and conservative gates. Ruff and whitespace checks passed. The frozen runner used Z3 5.0.0, regexpp 3.2.0, Node 26.14.0 and Go 1.27.4. [Compiler PR #716](https://github.com/lucas-albers-lz4/regexproof/pull/716)

For `i`-only ASCII Boolean `search`, regexpp confirms one captured `(^|_)` prefix, a nonempty literal ASCII-letter body and terminal `$` on the original source. The compiler independently reparses `^body$` and `_body$` with the original case fold, requires exact search mirrors, and unions them. Capture values are outside this membership claim. An independent projection and the implemented original-source mirror each agreed with Node 26.14.0 on 2,854 benign ASCII subjects; dropping the underscore branch or terminal end changed 18 and 120 answers. CPython 3.12.16 and 3.13.18 each passed 227 focused/Golden tests; Ruff, Node syntax and whitespace checks passed. [Tests](../../tests/test_ecma_captured_prefix_search.py) · [Compiler PR #717](https://github.com/lucas-albers-lz4/regexproof/pull/717)

## Remaining questions

The fresh 24,738-site integrated stream retains 422 path-screened Python word-boundary, 162 Unicode not-literal, 93 Python multiline, 92 lookaround, 49 negated-shorthand, 47 Go inline-flag and 37 Python per-alternative-anchor rejects. These are compiler counts, not product findings. Python per-alternative-anchor declined 40→37 and ECMA per-alternative-anchor declined 33→31 after these changes.

Broad Unicode boundary and negation remain held without a supported subject-domain or representation argument. The previously probed Python multiline root-anchor projection agreed on 4,284 Unicode synthetic comparisons, but declaration-level `call_kind=search` includes match extraction (`.group`) and `findall` consumers as well as Boolean uses in the pinned source. Generic admission needs reliable caller provenance. Go multiline, shell NUL divergence and global substitution remain held under the prior documented reasons. The committed corpus shortlist still holds archived TypeScript-Go, Atmos, inaccessible three-ui/JARVIS and test-copy RustPython/Cinder; Ali-OSS, Hippo, Adyen and TIMM remain deferred. No scout, cohort increment, product property or external disclosure occurred.

No additional residual profile was selected in this block. Source review refuted treating declaration-level `call_kind=search` as proof of a Boolean caller: the 17 otherwise-exact explicit Python multiline rows mix Boolean consumers with `.group` and `findall`. Remaining ECMA per-alternative rejects include capture extraction, result consumers, and unsupported body syntax. Future work should use caller provenance and an independently justified Unicode representation before opening those broader gates.

## Reproduce the fixed-pin measurement

| Revision | Commit | Reviewed head |
|---|---|---|
| Block 10 published baseline | `c03c72739cb5fec8b971a879d6d7e160bf3558b0` | — |
| Python captured prefix | `d38733d7e532865fd5b5be419a7150245cf98e4c` | `ca620996dbfa8e4e9fa86586705d5a56e39e3b57` |
| ECMA captured prefix | `32a1824faf95c44a1c2956b222070bb38360a01b` | `7695f03e5261b37e72ee531bea6d302548be5591` |

Prepare clean detached checkouts of the 41 recorded pins under `checkout_root` in `owner--repo` paths. Install locked regexpp dependencies and build the Go helper. Run each compiler revision with a separate `output_dir`:

```sh
python scripts/calibration-rejects.py \
  --inventory properties/calibration/2026-12-08-calibration-41-unicode-scout/canonical-observations.json \
  --prefix-manifest properties/calibration/2026-12-08-calibration-40/manifest.json \
  --checkout-root "$checkout_root" --output-dir "$output_dir" --jobs 6
```

The runner verifies every exact pin, clean checkout and ordered canonical ID before classifying. [Frozen inventory](2026-12-08-calibration-41-unicode-scout/canonical-observations.json) · [Measurement script](../../scripts/calibration-rejects.py)
