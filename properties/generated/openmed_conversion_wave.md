# OpenMed checksum input normalization

The pinned OpenMed gate identifies first-party clinical identifier processing. The
selected slice covers normalization before checksum arithmetic in
`openmed/core/anonymizer/providers/clinical_ids.py` at
`353c81a6ef996b4b52eff555560efd2ac86922bf`. The product engine is CPython
`re`. A caller supplies identifier text. The Luhn and NPI functions convert
the retained characters to integers and use their positions in checksum arithmetic.

## Reading decisions

From the pinned OpenMed inventory, take encodable rows in this provider module,
sort substitutions first, then by source line, and retain the first 15. This
gives normalization precedence and puts nearby validators in the reading set.

| Rank | Line | Decision |
|---:|---:|---|
| 1 | 75 | Adopt the output guarantee shared by the Luhn and NPI consumers. |
| 2 | 592 | IBAN separator removal feeds an alphanumeric grammar, outside the numeric checksum slice. |
| 3 | 610 | BIC whitespace removal feeds an alphanumeric grammar. |
| 4 | 1082 | ABHA separator removal implements a different input-format policy. |
| 5 | 2278 | UK NINO separator removal feeds an alphanumeric grammar. |
| 6 | 2739 | Synthetic Tanzanian identifier generator repeats the selected alphabet. |
| 7 | 133 | Phone format recognition precedes mobile prefix matching. |
| 8 | 594 | IBAN grammar belongs with its country and checksum policy. |
| 9 | 611 | BIC grammar checks a code format. |
| 10 | 626 | Country code guard selects generator output. |
| 11 | 728 | ABHA address syntax belongs to a separate string-valued identifier. |
| 12 | 732 | HPR/HFR registry grammar checks a prefix. |
| 13 | 743 | ABHA format recognition precedes its separate identifier policy. |
| 14 | 905 | Postal code grammar checks a format. |
| 15 | 948 | PAN body grammar precedes a separate check-letter calculation. |

## Result

For any sequence of BMP code points, the normalizer passes precisely the
original ASCII digits to checksum arithmetic, in order. Each one-character
match is independently deleted by CPython's global substitution. The shape-4
per-token query returned UNSAT with Z3 5.0.0. Changing the last digit in the
deletion class from 9 to 8 flipped the query to SAT on `9`. The declared domain
includes NUL and surrogates. The proof covers arbitrary lengths within it.

The [source replay](../../sweep/openmed-conversion/replay.py) reads the exact
Git blob and runs the reviewed function without importing the clinical stack.
CPython 3.12.3 passed 1,003 synthetic comparisons, including both orders of
all 65,536 BMP code points and deterministic mixed strings. This property
covers the input to arithmetic. Checksum validity and detector recall require
their own contracts.

Reproduce with the OpenMed clone as the replay argument:

```sh
python sweep/openmed-conversion/replay.py /path/to/openmed
python scripts/z3-verify.py OM-openmed-checksum-digit-image OM-openmed-mutated-drop-nine --require-domain --require-contract --require-ground-truth --fail-on-property-failure
python scripts/emit-conversion-ndjson.py --family OM-openmed --corpus openmed --wave-id openmed_w1 --idiom-bucket identifier-normalization
```

Close this slice after one adopted property. The global conversion ledger
counts it under delegated adoption. The historical human-only calibration
checkpoint excludes it. The invariant held, so there is no filing.
