"""Token image of Pass Culture's separator projection before phone parsing."""

from unicodedata import category

from z3 import InRe, Range, Re, String, Union

from regexproof.harness.core import prop

FAMILY = "PC-pass-culture"
PIN = "14917fd0f8753933083fd379a7f9a0cc90bcc473"
SOURCE = "pro/src/commons/utils/stripPhoneSeparators.ts"
SITE = f"pass-culture/pass-culture-main@{PIN}:{SOURCE}:14:stripPhoneSeparators"
PATTERN = r"(\s|\.|-)"
DOMAIN = (
    "Arbitrary-length JavaScript strings over UTF-16 code units "
    "U+0000 through U+FFFF. One code unit per solver query."
)
CONTRACT = {
    "schema_version": "1",
    "site": SITE,
    "input_source": "User-entered contact phone text before Yup validation and phone parsing.",
    "trust": "untrusted-input",
    "guarantee": (
        "Before phone parsing, the normalization step removes ECMAScript "
        "whitespace, ASCII periods and ASCII hyphens and preserves every "
        "other input code unit in order."
    ),
    "declared_domain": DOMAIN,
    "provenance": "agent_derived",
    "adoption": {
        "status": "approved",
        "authority": "standing_user_delegation",
        "approved_on": "2026-12-07",
        "rationale": (
            "The contact form accepts conventional separators before parsing "
            "the original phone digits. The positive projection also covers "
            "the original order and preservation of a leading zero."
        ),
        "evidence": [
            SITE,
            "pro/src/commons/utils/yup/phoneNumberSchema.ts:13-17,50-62",
            "pro/src/ui-kit/form/PhoneNumberInput/PhoneNumberInput.tsx:116-149",
            "pro/src/pages/User/UserProfile/UserPhoneForm/UserPhoneForm.spec.tsx:55-64",
        ],
    },
}

# Finite one-code-unit language for ECMAScript \s. The pinned Node source
# replay checks these ranges exhaustively, independent of the generic
# compiler's global-flag rejection and partial whitespace alphabet.
SPACE_RANGES = (
    (0x0009, 0x000D),
    (0x0020, 0x0020),
    (0x00A0, 0x00A0),
    (0x1680, 0x1680),
    (0x2000, 0x200A),
    (0x2028, 0x2029),
    (0x202F, 0x202F),
    (0x205F, 0x205F),
    (0x3000, 0x3000),
    (0xFEFF, 0xFEFF),
)


def _separator_image(*, remove_period: bool = True):
    whitespace = [Range(chr(lo), chr(hi)) for lo, hi in SPACE_RANGES]
    lowered = Union(*whitespace, Re("-"), *([Re(".")] if remove_period else []))

    # Derive the specified separator class independently from Unicode's
    # space-separator category plus ECMAScript's explicit additions.
    explicit = "\t\n\v\f\r\u2028\u2029\ufeff.-"
    specified = Union(
        *[Re(char) for char in explicit],
        *[Re(chr(code)) for code in range(0x10000) if category(chr(code)) == "Zs"],
    )
    token = String("phone_code_unit")
    # The pinned replacement is global, deletes one code unit per match
    # and inserts nothing. Equal token behavior lifts by concatenation.
    return [InRe(token, Range(chr(0), chr(0xFFFF)))], (
        InRe(token, lowered) != InRe(token, specified)
    )


@prop(
    "PC-pass-culture-phone-separator-image",
    DOMAIN,
    family=FAMILY,
    input_domain="unicode",
    call_kind="substitution",
    contract=CONTRACT,
)
def phone_separator_image():
    return _separator_image()


@prop(
    "PC-pass-culture-mutated-keep-phone-period",
    DOMAIN,
    family=FAMILY,
    input_domain="unicode",
    kind="mutation_guard",
    expect_unsat=False,
)
def mutated_keep_phone_period():
    return _separator_image(remove_period=False)
