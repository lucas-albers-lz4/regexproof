# Regexproof frozen compiler wave, block 7

A capture-free, case-insensitive ECMA root-alternative lowering recovered **nine exact site instances** across **eight existing canonical IDs** on the unchanged 24,738 ordered sites at 41 pinned repositories. These are compile-only Boolean mirrors over the recorded ASCII domain. They do not establish the callers' input alphabets or add product properties. [Prior block](2026-12-12-frozen-compiler-wave-block6.md) · [Calibration procedure](../../docs/CALIBRATION.md) · [Property contracts](../../docs/CONTRACTS.md)

| Family | Sites | Exact before → after | Inexact | Compiler rejects before → after | Extractor rejects |
|---|---:|---:|---:|---:|---:|
| ECMA | 17,303 | 12,756 → 12,765 | 28 | 286 → 277 | 4,233 |
| Go | 429 | 358 → 358 | 3 | 68 → 68 | 0 |
| POSIX shell | 3,999 | 3,226 → 3,226 | 0 | 198 → 198 | 575 |
| Python | 3,007 | 1,205 → 1,205 | 770 | 1,032 → 1,032 | 0 |
| **Total** | **24,738** | **17,545 → 17,554** | **801** | **1,584 → 1,575** | **4,808** |

The ordered inventory, manifest prefix, site identities and generated saturation stayed unchanged. The reviewed compiler head and its tree-identical squash merge each reconciled all 41 pinned repositories with zero operational failures and identical per-repository outcomes. Recomputed saturation and closeout files were byte-identical to the prior merged tree. Formal saturation and product-property counts remain separate from these compiler gains.

## Narrow compiler change

The existing ECMA ASCII Boolean `search` lowering unions individually search-wrapped root alternatives. This change admits the single `i` flag for that lowering only when regexpp validates the complete original source and reports no captures. Shared parser and regexpp must agree on the root edges; nested anchors, captures, unsupported syntax, other flags, and non-search calls stay outside the profile. The original source and `i` flag are preserved for replay and metadata. The existing unflagged root path and other special paths keep their prior gates. [Compiler PR #707](https://github.com/lucas-albers-lz4/regexproof/pull/707) · [Required CI](https://github.com/lucas-albers-lz4/regexproof/actions/runs/49044834881) · [Tests](../../tests/test_ecma_root_search.py) · [Semantics](../../docs/SEMANTICS.md)

Eight benign synthetic fixtures agreed with Node 26.14.0 and Z3 5.0.0 over 10,880 comparisons. Hoisting the start anchor above the alternatives changed 454 results, an active sensitivity check. All nine pinned source instances agreed with Node over 2,457 benign synthetic ASCII subjects. CPython 3.12.16 and 3.13.18 each passed 319 focused and Golden tests, including nested-anchor, capture, metadata and fail-closed native-fact regressions. Ruff and whitespace checks passed. regexpp was 3.2.0 and Go was 1.27.4 in the frozen run.

Exactly nine of 17,303 ordered ECMA sites changed `per-alternative-anchor` rejection to exact, with no other ECMA outcome changes. Eight first-party instances were in Visulima and one was a SveltyCMS test-path instance. The unchanged inventory SHA-256 is `c2cf7ae65e86d16279d264b9413c664e9a2fe20cbf35f2f01421d2eed5ad0cc5`; manifest digest is `647ab03104a4e75424d446eb0d1ab2b9beb0f56f66013accd08abec417052bd5`. No repository pin or product denominator changed.

## Held leads and corpus scope

Seven Axhub-Make extension rows have captured terminal groups and Boolean `.test()` consumers in the exact pinned source review. The frozen `js_babel` extractor labels regex literals as `search` heuristically and does not preserve a stable Boolean-only fact for named declarations. A generic capture-bearing compiler gate could admit capture consumers elsewhere, so this lead remains held. The post-change path-screened rank retains 41 ECMA and 41 POSIX shell per-alternative-anchor rejects. The earlier shell `(^|` profile remains held on GNU grep/BusyBox NUL divergence. Python Unicode word-boundary (422), single-character negation (162), and multiline (93) still lack a justified subject-domain or representation case; Go no-anchor `(?m)` rows in Snyk use capture extraction. Global substitution remains a transformation. These are inventory leads, not product properties.

A separate Python root-alternative feasibility probe agreed with CPython/Z3 over 7,935 benign ASCII comparisons on five fixtures; hoisting the start anchor changed 131 results. Python's default compiler domain is Unicode, so this ASCII-only probe does not establish a shippable gate. First-party Forge identifier rows are a next candidate after native AST structure and the full subject domain are justified.

The committed candidate shortlist and block 6 exact-pin decisions were rechecked before selecting more corpus work. RustPython and Cinder remain held because copied test paths dominate their probes; NHS Hippo remains deferred because bundled paths dominate. The previous Adyen defer, Atmos and archived TypeScript-Go holds, Ali-OSS defer, and unavailable three-ui/JARVIS access stand. No new first-party question justifies an additional scout from the reviewed evidence. The 41 pins remain the immutable baseline; no cohort increment, product property or external disclosure occurred. [Candidate shortlist](2026-12-09-next-candidate-shortlist.md)

## Reproduce the fixed-pin measurement

| Revision | Commit | Reviewed head |
|---|---|---|
| Block 6 published baseline | `9865182ba3843904146b1f5ef7ae7899c886a030` | — |
| Case-insensitive root search | `3f7ee27125d9f29769000d88292fcb6f896d6be8` | `c441b4b6761abf2fb3717bf34122cf78032630a7` |

Prepare clean detached checkouts of the 41 recorded pins under `checkout_root` in `owner--repo` paths. Install locked regexpp dependencies and build the Go helper. Run each revision with its own `output_dir`:

```sh
python scripts/calibration-rejects.py \
  --inventory properties/calibration/2026-12-08-calibration-41-unicode-scout/canonical-observations.json \
  --prefix-manifest properties/calibration/2026-12-08-calibration-40/manifest.json \
  --checkout-root "$checkout_root" --output-dir "$output_dir" --jobs 6
```

The runner verifies every exact pin, clean checkout and ordered canonical ID before classifying. [Frozen inventory](2026-12-08-calibration-41-unicode-scout/canonical-observations.json) · [Measurement script](../../scripts/calibration-rejects.py)
