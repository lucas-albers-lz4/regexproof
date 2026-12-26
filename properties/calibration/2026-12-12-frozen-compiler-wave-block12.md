# Regexproof frozen compiler wave, block 12

A source-use-gated CPython multiline search mirror recovers **five exact site instances** across five existing canonical IDs on the unchanged 24,738 ordered sites at 41 pinned repositories. These are compile-only membership mirrors, not product properties. [Prior block](2026-12-12-frozen-compiler-wave-block11.md) · [Calibration procedure](../../docs/CALIBRATION.md) · [Property contracts](../../docs/CONTRACTS.md)

| Family | Sites | Exact before → after | Inexact | Compiler rejects before → after | Extractor rejects |
|---|---:|---:|---:|---:|---:|
| ECMA | 17,303 | 12,781 → 12,781 | 28 | 261 → 261 | 4,233 |
| Go | 429 | 358 → 358 | 3 | 68 → 68 | 0 |
| POSIX shell | 3,999 | 3,226 → 3,226 | 0 | 198 → 198 | 575 |
| Python | 3,007 | 1,225 → 1,230 | 770 | 1,012 → 1,007 | 0 |
| **Total** | **24,738** | **17,590 → 17,595** | **801** | **1,539 → 1,534** | **4,808** |

Exactly one OpenMed and four Bernstein first-party production declarations change `m-flag`→exact. All other 3,002 Python outcomes, all other family aggregates and the remaining 39 repository outcome objects are unchanged. The immutable inventory SHA-256 is `c2cf7ae65e86d16279d264b9413c664e9a2fe20cbf35f2f01421d2eed5ad0cc5`; the manifest digest is `647ab03104a4e75424d446eb0d1ab2b9beb0f56f66013accd08abec417052bd5`. The frozen runner confirmed every clean exact pin and ordered identity with zero operational failures. The exact merged-tree run reproduced all 41 reviewed repository outcomes, input settings, compiler fingerprint, runner digest and engine versions; only revision and Go helper binary SHA differed. Recomputed saturation, closeout and reject-bucket artifacts are byte-identical. Formal saturation and product-property counting remain separate from these compiler numbers.

## Narrow use and language gate

The Python extractor now records `consumer_use=boolean_search` and invocation line/column only for source-local `re.compile` declarations with a literal pattern and literal `re.M`/`re.MULTILINE` flag. The pattern must be assigned once. Every same-file read must be a `.search` call used directly in an `if` or `bool(...)`, or the declaration must be in a literal pattern list consumed only by `any(p.search(...) for p in patterns)`. The latter permits non-`m` list members but tags only the literal `m` members. Aliases, rebinding, shadowed `bool`/`any`, extraction/counting and mixed uses remain untagged. This source-local tag does not claim anything about dynamic imports; it is a compiler use assumption and does not enter the canonical ID. [Extractor](../../regexproof/extractors/python_ast.py) · [Record schema](../../regexproof/schemas/extractor_record.schema.json)

The compiler independently requires exactly the `m` flag, Boolean search use, one CPython-parsed leading `^`, no other anchor and an exact Unicode fullmatch body. Its mirror allows the body at input start or immediately after LF, followed by any suffix. CR is not a Python line-start edge. Captures and match spans are outside this membership claim. Other multiline shapes and untagged declarations remain conservative. The use bit is part of the mirror cache key. [Compiler](../../regexproof/compiler/py_re.py) · [Semantics](../../docs/SEMANTICS.md) · [Tests](../../tests/test_py_re_multiline_boolean.py)

An independent projection and the implemented original-source mirror each agreed with CPython 3.12.16 and 3.13.18 on 11,560 benign synthetic comparisons per runtime across the five patterns. Replacing line-start with strict input start changed six outcomes; adding CR as a line-start edge changed one. Both Python versions passed 218 focused, Golden, extractor and cache tests. Ruff and whitespace checks passed. The frozen runner used Z3 5.0.0, regexpp 3.2.0, Node 26.14.0 and Go 1.27.4. [Compiler PR #719](https://github.com/lucas-albers-lz4/regexproof/pull/719)

## Held questions and corpus

The same declaration-level `call_kind=search` can represent `.group`, `.findall` and unused patterns; the AST tag distinguishes the five admitted Boolean uses. The fresh path-screened rank retains 422 Python word-boundary, 162 Unicode not-literal, 92 lookaround, 88 multiline, 49 negated-shorthand, 47 Go inline-flag, 41 shell per-alternative-anchor and 31 ECMA per-alternative-anchor rejects. Seven static Boolean `m` declarations were tagged; the two remaining rejects include Bernstein's first-party GitLab log indicator with `\w` and a packaging test pattern with a boundary. Both still require an independently justified Unicode representation or subject domain. A source check refuted treating EverClaw's residual `(?:^|\n)\s{4}-\s` ECMA row as Boolean search: its pinned caller uses `.split`, a transformation. Generic Python multiline, broad Unicode boundary/negation, Go multiline, shell NUL divergence and global substitution as a transformation remain held. The committed corpus shortlist already contains the current first-party question. Archived TypeScript-Go, historical Atmos, inaccessible three-ui/JARVIS and test-copy RustPython/Cinder remain holds; Ali-OSS, Hippo, Adyen and TIMM remain deferred under prior evidence. No scout, cohort increment, product property or external disclosure occurred.

## Reproduce the fixed-pin measurement

| Revision | Commit | Reviewed head |
|---|---|---|
| Block 11 baseline | `b688e3303f2079684871fead227c95afd8f2b21e` | — |
| Boolean Python multiline | `7d6fba4db1aa825886070e2520fe102224753c76` | `d7d02ce68a4e9cd215bdae4907e3beb55662aba7` |

Prepare clean detached checkouts of the 41 recorded pins under `checkout_root` in `owner--repo` paths. Install locked regexpp dependencies and build the Go helper. Run the compiler revision with a separate `output_dir`:

```sh
python scripts/calibration-rejects.py \
  --inventory properties/calibration/2026-12-08-calibration-41-unicode-scout/canonical-observations.json \
  --prefix-manifest properties/calibration/2026-12-08-calibration-40/manifest.json \
  --checkout-root "$checkout_root" --output-dir "$output_dir" --jobs 6
```

The runner verifies each pin and ordered canonical identity before classifying; it does not match corpus inputs. [Frozen inventory](2026-12-08-calibration-41-unicode-scout/canonical-observations.json) · [Measurement script](../../scripts/calibration-rejects.py)
