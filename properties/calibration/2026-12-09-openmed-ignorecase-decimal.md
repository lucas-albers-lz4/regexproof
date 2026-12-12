# OpenMed case-insensitive decimal fullmatch scout

Source pin: `maziyarpanahi/openmed@353c81a6ef996b4b52eff555560efd2ac86922bf`.
Compiler base: `92b7e477bee3f3eadebb5b9a6a72d23c4c38bc2a`.
This is a reviewed-consumer diagnostic, not a change to the frozen 41-repository cohort or its search-labelled inventory.

| Declaration | First-party consumer | Actual operation | Baseline | Narrow candidate |
|---|---:|---|---|---|
| `openmed/clinical/temporal_normalizer.py:92` `_ISO_DATETIME_RE` | `:353` | `fullmatch`, `re.IGNORECASE` | inexact `unicode-decimal` | exact |
| `openmed/clinical/temporal_normalizer.py:121` `_TIME_12_RE` | `:408` | `fullmatch`, `re.IGNORECASE` | inexact `unicode-decimal` | exact |

The grammar of each declaration is positive and consumes the whole input. Its only case-folded literal letters are `T`, `Z`, `a`, `m`, and `p`. On CPython 3.12.3 (UCD 15.0.0), 3.13.18 (UCD 15.1.0), and 3.15.2 (UCD 17.0.0), a full-codepoint scan using `re.finditer(re.escape(c), alphabet, re.I)` agreed with the compiler fold closure for every ASCII atom except `I/i`, `K/k`, and `S/s`; the gate excludes those six atoms. Each runtime's last decimal codepoint is U+1FBF9, below the solver's U+2FFFF alphabet maximum. The focused regression compares native `re.fullmatch` with Z3 membership on ASCII, Arabic-Indic, supplementary decimal, and rejected suffix inputs.

The scan **refuted** the broader claim that every ASCII literal has an exact compiler fold: the current helper omits native `İ` and `ı` for `I/i`, Kelvin sign for `K/k`, and long s for `S/s`. The narrow gate excludes these atoms, including ranges containing them; non-ASCII case-folded literals remain inexact. Search and prefix match require explicit outer anchors on both sides. Substitution, negation, and unrestricted wrappers remain outside this exact-decimal extension. This is a compiler mirror result, not a product property or a capture-equivalence proof.

Local commands: `pytest -q tests/test_py_re_unicode_decimal.py` (36 passed, pinned CPython 3.12/Z3 5.0.0; broader focused suite 86 passed with `GOCACHE=/tmp/rp-go-build`); `ruff check regexproof/compiler/py_re.py tests/test_py_re_unicode_decimal.py` (passed). Frozen inventories have not been regenerated; their site IDs and search call kinds remain the baseline.

## Frozen inventory recompile

The script `scripts/calibration-python-inexact.py` re-scanned all 12 pinned Python repositories in the 41-repository cohort, verified their canonical IDs against the unchanged inventory, and compiled all 3,007 rows with the same options on base `92b7e477` and candidate `7102510`. Both reports have the same inventory SHA-256 and manifest digest. Base: 1,201 exact / 774 inexact / 1,032 rejected. Candidate: 1,205 exact / 770 inexact / 1,032 rejected. The four gains are one anchored match in Bernstein (`security/compliance.py:481`), two anchored search declarations in OpenMed (`model_registry.py:283-284`), and one anchored search declaration in forge-cli (`_test_mapping.py:258`). None changes an inventory call kind or site ID. The two target OpenMed declarations retain their frozen `search` labels and therefore do not appear in this four-site inventory delta; their reviewed `fullmatch` diagnostic is the separate table above. No new reject bucket appeared. The 41-cohort membership and canonical novelty metrics remain unchanged.
