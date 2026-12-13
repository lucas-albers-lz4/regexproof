# Regexproof frozen compiler wave close-out

The 41 pinned repositories and 24,738 ordered site instances stayed fixed throughout this wave. Exact compile-only mirrors rose **17,434 → 17,597** (+163); the final inventory has 801 inexact mirrors, 1,532 compiler rejects and 4,808 extractor rejects. The frozen diagnostic completed with zero operational failures. Recomputed formal saturation, closeout and reject-bucket artifacts were unchanged. These compiler counts are not product properties. [Prior block](2026-12-12-frozen-compiler-wave-block12.md) · [Frozen inventory](2026-12-08-calibration-41-unicode-scout/canonical-observations.json) · [Compiler procedure](../../docs/CALIBRATION.md)

## Final narrow increment

The final compiler change recognizes literal `bool(re.search(pattern, subject, re.M|re.MULTILINE))` calls with a native, unshadowed `re` import, unshadowed builtin `bool`, no star imports or same-file `re` attribute writes, literal pattern and literal positional flag. It records a Boolean consumer use without changing the canonical ID. The existing compiler gate still requires exactly `m`, a CPython-parsed leading `^`, no other anchors and an exact Unicode fullmatch body. It mirrors Boolean membership after the input start or LF; it does not mirror captures, spans or transformations. [Extractor](../../regexproof/extractors/python_ast.py) · [Compiler](../../regexproof/compiler/py_re.py) · [Tests](../../tests/test_py_re_multiline_boolean.py)

| Metric | Before block 13 | After block 13 |
|---|---:|---:|
| Exact | 17,595 | 17,597 |
| Inexact | 801 | 801 |
| Compiler rejects | 1,534 | 1,532 |
| Extractor rejects | 4,808 | 4,808 |

Only two existing canonical IDs in Bernstein's first-party `comment_quality.py:211,220` change from `m-flag` rejection to exact. The other 3,005 Python site outcomes, all other 40 repository outcome objects and all 24,738 ordered identities remain unchanged. The inventory SHA-256 is `c2cf7ae65e86d16279d264b9413c664e9a2fe20cbf35f2f01421d2eed5ad0cc5`; manifest digest `647ab03104a4e75424d446eb0d1ab2b9beb0f56f66013accd08abec417052bd5`. [Compiler PR #721](https://github.com/lucas-albers-lz4/regexproof/pull/721)

CPython 3.12.16 and 3.13.18 each passed 217 focused, Golden, extractor and cache tests. The implemented mirror agreed with native CPython on 1,896/1,896 benign synthetic comparisons per runtime on the two pinned patterns. A strict-input-start mutation changed four answers; treating CR as a line edge changed one. The exact-head frozen run used Z3 5.0.0, regexpp 3.2.0, Node 26.14.0 and Go 1.27.4. The exact merged tree at `e35ca2e91afd4751e5f6bd8e755e7e7642fd3753` reproduced every reviewed repository outcome, input setting, engine version and saturation artifact. Only revision and the locally built Go helper SHA differed.

## Dispositions

A declaration's default `call_kind=search` does not certify Boolean use; the source-local consumer tag does. Bernstein's direct calls pass that narrow source test. An apparent ECMA search lead in EverClaw was refuted by its `.split` caller, and CR is not a Python multiline `^` line edge. Broad Unicode boundary and negation need independent subject-domain or representation evidence; generic multiline, shell NUL divergence and global substitution remain held. The committed corpus shortlist has no additional specific first-party question that justifies a new scout. The 41-pin manifest prefix, observation order and product-property denominator remain unchanged. No new admission or external disclosure occurred.

To reproduce the compile-only measurement on a clean checkout of `e35ca2e91afd4751e5f6bd8e755e7e7642fd3753`, prepare the same 41 exact pinned repositories under `owner--repo` directories and the locked regexpp/Go helpers, then run:

```sh
python scripts/calibration-rejects.py \
  --inventory properties/calibration/2026-12-08-calibration-41-unicode-scout/canonical-observations.json \
  --prefix-manifest properties/calibration/2026-12-08-calibration-40/manifest.json \
  --checkout-root "$checkout_root" --output-dir "$output_dir" --jobs 6
```
