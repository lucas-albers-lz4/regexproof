# OpenMed IBAN separator normalization

At OpenMed pin `353c81a6ef996b4b52eff555560efd2ac86922bf`,
`openmed/core/anonymizer/providers/clinical_ids.py:592` removes whitespace and
ASCII hyphens from caller-supplied IBAN text. The validator uppercases the result
and uses it for the grammar and the positional MOD-97 checksum. The PII entity
merger at `pii_entity_merger.py:130–134,398–408` supplies candidate text through
the same validator.

The [initial OpenMed wave](openmed_conversion_wave.md) ranked the IBAN
substitution second and covered a distinct digit projection at rank one. The
closest alternatives, BIC whitespace removal and the ABHA and NINO separator
policies, feed separate identifier grammars. This wave adopts the IBAN
separator projection alone.

## Result

The substitution deletes exactly CPython whitespace and ASCII hyphens, retaining
all other BMP code points in order before uppercasing. The invariant covers
arbitrary-length strings over U+0000 through U+FFFF. Each match is a single code
point with an empty replacement, so agreement per code point extends to the full
substitution. Case conversion, grammar acceptance and checksum validity lie
outside the property domain.

The initial approximate whitespace mirror failed to match the native class.
With exact positive CPython whitespace lowering, Z3 5.0.0 returned UNSAT for the
difference between the compiled class and the independent `str.isspace()`
oracle. Removing the hyphen from the class returned SAT on `-`, the expected
mutation control. CPython 3.12.3 replayed the exact reviewed substitution from the
pinned Git blob on 1,003 synthetic strings, including both orders of all 65,536
BMP code points.

This adds one agent-adopted, shape-4 UNSAT row to the global ledger as
`openmed_w2`. The 30-repository human-only checkpoint retains its original
scope.

```sh
python sweep/openmed-conversion/replay-iban.py /path/to/openmed
python scripts/z3-verify.py OM-openmed-iban-separator-image OM-openmed-mutated-keep-iban-hyphen --require-domain --require-contract --require-ground-truth --fail-on-property-failure
python scripts/emit-conversion-ndjson.py --family OM-openmed --corpus openmed --wave-id openmed_w1 --idiom-bucket identifier-normalization
python scripts/conversion-ledger.py
```
