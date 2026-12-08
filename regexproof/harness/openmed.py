"""Token images of OpenMed's input normalization before checksum arithmetic."""

from z3 import If, InRe, Range, Re, String, StringVal, Union

from regexproof.compiler import compile_pattern
from regexproof.harness.core import prop

FAMILY = "OM-openmed"
PATTERN = r"[^0-9]"
SOURCE = (
    "maziyarpanahi/openmed@353c81a6ef996b4b52eff555560efd2ac86922bf:"
    "openmed/core/anonymizer/providers/clinical_ids.py"
)
SITE = f"{SOURCE}:75:_digits_only"
DOMAIN = "Strings over U+0000 through U+FFFF, any length. One token per solver query."
CONTRACT = {
    "schema_version": "1",
    "site": SITE,
    "input_source": "Identifier text passed to validate_luhn and validate_npi.",
    "trust": "untrusted-input",
    "guarantee": "Checksum arithmetic receives the original ASCII digits in order, with every other character removed.",
    "declared_domain": DOMAIN,
    "provenance": "agent_derived",
    "adoption": {
        "status": "approved",
        "authority": "standing_user_delegation",
        "approved_on": "2026-12-07",
        "rationale": "Both consumers pass each retained character to int and depend on its position.",
        "evidence": [SITE, "clinical_ids.py:230-251 (Luhn and NPI checksum callers)"],
    },
}
IBAN_PATTERN = r"[\s-]"
IBAN_SITE = f"{SOURCE}:592:validate_iban"
IBAN_CONTRACT = {
    "schema_version": "1",
    "site": IBAN_SITE,
    "input_source": "Caller-supplied IBAN text, including candidate spans from the PII entity merger.",
    "trust": "untrusted-input",
    "guarantee": (
        "Before the IBAN grammar and MOD-97 path, the separator-removal step "
        "deletes every CPython whitespace character and ASCII hyphen and "
        "preserves every other character in order before uppercasing."
    ),
    "declared_domain": DOMAIN,
    "provenance": "agent_derived",
    "adoption": {
        "status": "approved",
        "authority": "standing_user_delegation",
        "approved_on": "2026-12-07",
        "rationale": (
            "Separator projection preserves the ordered account characters "
            "used by the grammar and positional checksum."
        ),
        "evidence": [
            IBAN_SITE,
            "clinical_ids.py:590-603 (normalization, grammar, and MOD-97 consumer)",
            "pii_entity_merger.py:130-134,398-408 (validator and input path)",
        ],
    },
}


def _token_image(pattern):
    # A one-character match with an empty replacement acts independently at
    # every position. Concatenating token outputs preserves relative order.
    compiled = compile_pattern(pattern, dialect="py_re", call_kind="fullmatch", domain="unicode")
    if compiled.mirror is None:
        raise ValueError(compiled.unencodable_reason)
    token = String("token")
    image = If(InRe(token, compiled.mirror), StringVal(""), token)
    required = If(InRe(token, Range("0", "9")), token, StringVal(""))
    return [InRe(token, Range(chr(0), chr(0xFFFF)))], image != required


@prop(
    "OM-openmed-checksum-digit-image",
    DOMAIN,
    family=FAMILY,
    input_domain="unicode",
    call_kind="substitution",
    contract=CONTRACT,
)
def checksum_digit_image():
    return _token_image(PATTERN)


@prop(
    "OM-openmed-mutated-drop-nine",
    DOMAIN,
    family=FAMILY,
    input_domain="unicode",
    kind="mutation_guard",
    expect_unsat=False,
)
def mutated_drop_nine():
    return _token_image(r"[^0-8]")


def _iban_separator_image(pattern):
    compiled = compile_pattern(pattern, dialect="py_re", call_kind="fullmatch", domain="unicode")
    if compiled.mirror is None or compiled.mirror_exact is not True:
        raise ValueError(
            f"IBAN separator class needs an exact mirror: {compiled.unencodable_reason}"
        )
    # Every match is one character and the replacement is empty. The product
    # substitutes globally, so equal token membership gives equal projection
    # for strings of any length. The oracle uses str.isspace rather than re.
    separators = [Re("-")]
    separators.extend(Re(chr(code)) for code in range(0x10000) if chr(code).isspace())
    token = String("token")
    return [InRe(token, Range(chr(0), chr(0xFFFF)))], (
        InRe(token, compiled.mirror) != InRe(token, Union(*separators))
    )


@prop(
    "OM-openmed-iban-separator-image",
    DOMAIN,
    family=FAMILY,
    input_domain="unicode",
    call_kind="substitution",
    contract=IBAN_CONTRACT,
)
def iban_separator_image():
    return _iban_separator_image(IBAN_PATTERN)


@prop(
    "OM-openmed-mutated-keep-iban-hyphen",
    DOMAIN,
    family=FAMILY,
    input_domain="unicode",
    kind="mutation_guard",
    expect_unsat=False,
)
def mutated_keep_iban_hyphen():
    return _iban_separator_image(r"\s")
