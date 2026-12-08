"""CPython parity for ASCII input and type-flag overrides."""

import re

import pytest
import z3

from regexproof.compiler import compile_pattern


def _check_membership(pattern, flags, samples):
    compiled = compile_pattern(pattern, flags, "py_re", "fullmatch")
    assert compiled.encodable
    native = re.compile(pattern, re.ASCII if flags == "a" else 0)
    for sample in samples:
        member = z3.simplify(z3.InRe(z3.StringVal(sample), compiled.mirror))
        assert z3.is_true(member) or z3.is_false(member)
        assert z3.is_true(member) == bool(native.fullmatch(sample))
    return compiled


@pytest.mark.parametrize("pattern", [r"[^x]", r"(?i:[^x])", r"(?u:[^x])", r".", r"(?u:\s)"])
def test_ascii_domain_includes_nul_and_honors_scoped_unicode(pattern):
    result = _check_membership(pattern, "a", map(chr, range(128)))
    assert result.declared_domain == "ascii"
    assert result.mirror_exact is True


@pytest.mark.parametrize(
    ("pattern", "reason"),
    [
        (r"(?a:[^x])", "unicode-negated-class"),
        (r"(?a:[^x-z])", "unicode-negated-class"),
        (r"(?a:.)", "unicode-dot"),
    ],
)
def test_scoped_ascii_mode_does_not_narrow_the_input_domain(pattern, reason):
    result = _check_membership(pattern, "", ["x", "z", "\n", "\x00", "é", "\u3000"])
    assert result.declared_domain == "unicode"
    assert result.mirror_exact is False
    assert result.meta["inexact_reasons"] == [reason]


def test_unicode_casefold_override_preserves_inexact_metadata():
    result = compile_pattern(r"(?u:(?i:i))", "a", "py_re", "fullmatch")
    assert result.encodable
    assert result.declared_domain == "ascii"
    assert result.mirror_exact is False
    assert result.meta["inexact_reasons"] == ["unicode-fold"]
