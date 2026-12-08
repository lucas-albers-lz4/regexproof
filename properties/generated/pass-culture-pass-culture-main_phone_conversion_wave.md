# Pass Culture phone separator normalization

At Pass Culture pin `14917fd0f8753933083fd379a7f9a0cc90bcc473`,
`pro/src/commons/utils/stripPhoneSeparators.ts:14` removes conventional
formatting from user-entered phone text. The Yup schema transforms the text
before passing it to libphonenumber at
`pro/src/commons/utils/yup/phoneNumberSchema.ts:13–17,50–62`.
`PhoneNumberInput.tsx:116–149` also calls the helper before combining the
country code with the local input and emitting the form value. The profile
form submits Yup-resolved values through its API client.

The trust map treats the form text as untrusted. Phone parsing and country
selection are downstream consumers. The [ranked shortlist](../../sweep/pass-culture-conversion/rank.json)
has one unique substitution in the selected idiom. The shortlist records the validation predicate and the second consumer
as separate scope decisions.

## Result

For arbitrary-length JavaScript strings, the substitution deletes
ECMAScript whitespace, ASCII periods, and ASCII hyphens. The original order
of every other UTF-16 code unit is preserved. The product substitutes
globally, with one code unit per match and an empty replacement. Agreement
at one position therefore gives the image of the whole string.

Z3 5.0.0 returned UNSAT for the difference between the lowered class and the
independent Unicode category policy. Leaving periods in place returned SAT
on a period as the intended mutation control. The full ECMA compiler
declines the global flag and has a reduced whitespace table. This proof
uses a directly replayed per-token model.

The [native replay](../../sweep/pass-culture-conversion/replay.json) imported
the exact reviewed TypeScript helper from its pinned Git blob under the
project's Node 24.8.0 runtime. It verified all 65,536 individual UTF-16 code
units and nine strings or nullish values, including both full-alphabet
orders, ordinary formatted input and surrogate units. The test binds the
snapshot of removed units to the solver model.

The helper's examples on lines 8–10 show leading zeros disappearing. The
actual substitution and the profile form test at
`UserPhoneForm.spec.tsx:55–64` both preserve the leading zero. The property covers client-side
separator projection before parsing.

The wave adds one adopted shape-4 UNSAT row to the global ledger as
`pass_culture_phone_w1`. Close the phone separator slice after this
property.

```sh
node sweep/pass-culture-conversion/replay.mjs /path/to/pass-culture-main
python scripts/z3-verify.py PC-pass-culture-phone-separator-image PC-pass-culture-mutated-keep-phone-period --require-domain --require-contract --require-ground-truth --fail-on-property-failure
python scripts/emit-conversion-ndjson.py --family PC-pass-culture --corpus pass-culture-pass-culture-main --wave-id pass_culture_phone_w1 --idiom-bucket ecma-phone-separator-normalization
python scripts/conversion-ledger.py
```
