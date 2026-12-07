"""Token image of OpenMed's ASCII digit projection before checksum arithmetic."""

from z3 import If, InRe, Range, String, StringVal

from regexproof.compiler import compile_pattern
from regexproof.harness.core import prop

FAMILY = "OM-openmed"
PATTERN = r"[^0-9]"
SITE = (
    "maziyarpanahi/openmed@353c81a6ef996b4b52eff555560efd2ac86922bf:"
    "openmed/core/anonymizer/providers/clinical_ids.py:75:_digits_only"
)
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
