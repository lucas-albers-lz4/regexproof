# Regexproof frozen compiler wave, block 6

A capture-free ECMA terminal search lowering recovered **eight exact site instances** across **six existing canonical IDs** on the unchanged 24,738 ordered sites at 41 pinned repositories. These are compile-only Boolean mirror counts on the recorded ASCII domain. They do not establish callers' input alphabets or add product properties. [Prior block](2026-12-12-frozen-compiler-wave-block5.md) · [Calibration procedure](../../docs/CALIBRATION.md) · [Property contracts](../../docs/CONTRACTS.md)

| Family | Sites | Exact before → after | Inexact | Compiler rejects before → after | Extractor rejects |
|---|---:|---:|---:|---:|---:|
| ECMA | 17,303 | 12,748 → 12,756 | 28 | 294 → 286 | 4,233 |
| Go | 429 | 358 → 358 | 3 | 68 → 68 | 0 |
| POSIX shell | 3,999 | 3,226 → 3,226 | 0 | 198 → 198 | 575 |
| Python | 3,007 | 1,205 → 1,205 | 770 | 1,032 → 1,032 | 0 |
| **Total** | **24,738** | **17,537 → 17,545** | **801** | **1,592 → 1,584** | **4,808** |

The ordered inventory, manifest prefix, site identities and generated saturation stayed unchanged. The reviewed head and its tree-identical squash merge each reconciled all 41 pinned repositories with zero operational failures and identical per-repository outcomes. The recomputed saturation, closeout and rejection-bucket files were byte-identical to the prior merged compiler tree. Formal saturation and product-property counts remain separate from these compiler gains.

## Terminal search compiler change

regexpp validates one root branch ending in a noncapturing group with strict `$` first and one single-character delimiter, or a three-way `D1|$|D2` group. Existing A1B `D|$` and `D1|D2|$` shapes keep their bounded metadata. It rejects captures and any other edge assertion. The compiler requires unflagged or `i`-only ASCII `search`, validates the complete original source, and compiles the body and delimiters as exact bare fragments under the original case-fold flag. Complement-pair lowering stays outside this new fragment path. [PR #705](https://github.com/lucas-albers-lz4/regexproof/pull/705) · [Required CI](https://github.com/lucas-albers-lz4/regexproof/actions/runs/49041925053) · [Tests](../../tests/test_ecma_terminal_search.py) · [Semantics](../../docs/SEMANTICS.md)

Four synthetic fixtures agreed with Node 26.14.0/Z3 5.0.0 over 8,000 comparisons. Dropping the EOF branch and admitting an arbitrary suffix changed 18 and 85 results. The eight pinned patterns agreed with Node over 2,136 benign synthetic ASCII subjects, with zero disagreements. Six sites call `.test()` directly; two are named declarations used only through `.test()` in the scoped source review. CPython 3.12.16 and 3.13.18 each passed 399 focused and Golden tests, including existing ECMA edge and complement-pair regressions. Whole-tree Ruff and whitespace checks passed. regexpp was 3.2.0 and Go was 1.27.4 for the frozen run.

Exactly eight of 17,303 ordered ECMA sites changed `per-alternative-anchor` rejection to exact, with no other ECMA outcome changes. Six sites were in Axhub-Make and two in Visulima. The initial candidate admitted a separate `[\s\S]` complement-pair fixture that an existing regression holds; narrowing terminal bare-fragment compilation restored that rejection before publication. The first PR head also preempted an existing A1B `D1|D2|$` test and changed its bounded-domain metadata; the corrected head leaves both EOF-last A1B forms on their established path. No repository pin or product denominator changed.

## Held shell lead and corpus scope

The post-block-5 path screen had 24 POSIX shell search rows beginning `(^|` across 23 canonical IDs. Exact-pin source review found 17 Bash `=~` consumers, two grep extraction consumers, and five Boolean grep consumers. A benign synthetic `(^|\.)tag` feasibility probe compared a line-aware Z3 mirror with GNU grep 3.11 and BusyBox grep 1.36.1 over 633 subjects (1,266 comparisons). GNU grep accepted six NUL-containing subjects the mirror rejected; BusyBox agreed. Both strict-start and wildcard-delimiter mutations were active. Because the declared ASCII domain includes NUL and these native engines diverge, this shape remains held pending a justified caller domain and engine-specific encoding. No third-party guard pattern or input was replayed.

The post-change rank retains 49 path-screened ECMA per-alternative-anchor rejects and 41 POSIX shell per-alternative-anchor rejects. Seven remaining Axhub-Make extension rows have captured terminal groups and Boolean `.test()` consumers in the reviewed source, but the current extractor assigns `search` heuristically; a wider compiler gate needs reliable caller provenance before treating capture use as irrelevant. Python Unicode word-boundary (422) and single-character negation (162) still lack caller input-domain evidence; Python multiline (93) and Go inline-flag (47) remain held on their documented subject/caller semantics. Global substitution remains a transformation. These are inventory leads, not product properties.

No scout was admitted and no new repository was added. The committed score-v1 GO rank was rechecked before selecting another candidate. RustPython (`24bd3b3`) and Cinder (`1d5a99b`) have prior GO artifacts, but 1,079/1,507 and 1,100/1,572 probe sites respectively are test paths, including the same 924-site `Lib/test/test_re.py` copy. They are **held** as independent Python evidence until a first-party caller slice answers a question absent from the 41 pins. NHS Hippo (`4879bd4`) is **deferred**: 2,772/2,899 probe sites sit in bundled CKEditor, Swagger UI, RapiDoc, highlight.js or jQuery paths, leaving no scoped first-party question from the committed artifact. These dispositions are based on the committed gate evidence; no new exact-pin clone was warranted. Earlier exact-pin Adyen defer and Atmos hold remain; archived TypeScript-Go and Ali-OSS stay held/deferred, and three-ui/JARVIS source access remains unresolved. [Candidate shortlist](2026-12-09-next-candidate-shortlist.md)

## Reproduce the fixed-pin measurement

| Revision | Commit | Reviewed head |
|---|---|---|
| Block 5 published baseline | `884954079d650b6c35cf25a4f212716acd9ce8f3` | — |
| Terminal search | `7a16b3beea99d2791e35a275b56895ebefa49a34` | `38de23d0d14cbf4b07d1bf49c7d34d5b9bce561a` |

Prepare clean detached checkouts of the 41 recorded pins under `checkout_root` in `owner--repo` paths. Install locked regexpp dependencies and build the Go helper. Run each revision with its own `output_dir`:

```sh
python scripts/calibration-rejects.py \
  --inventory properties/calibration/2026-12-08-calibration-41-unicode-scout/canonical-observations.json \
  --prefix-manifest properties/calibration/2026-12-08-calibration-40/manifest.json \
  --checkout-root "$checkout_root" --output-dir "$output_dir" --jobs 6
```

The runner verifies every exact pin, clean checkout and ordered canonical ID before classifying. Inventory SHA-256: `c2cf7ae65e86d16279d264b9413c664e9a2fe20cbf35f2f01421d2eed5ad0cc5`. Manifest digest: `647ab03104a4e75424d446eb0d1ab2b9beb0f56f66013accd08abec417052bd5`. [Frozen inventory](2026-12-08-calibration-41-unicode-scout/canonical-observations.json) · [Measurement script](../../scripts/calibration-rejects.py)
