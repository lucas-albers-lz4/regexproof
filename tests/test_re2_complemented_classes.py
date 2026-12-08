"""Synthetic native parity for Go's ASCII complemented class members."""

from __future__ import annotations

import pytest
import z3

from regexproof.compiler import compile_pattern
from regexproof.groundtruth.adapters import ReplayVerdict, replay_batch


@pytest.mark.parametrize("pattern", [r"[0\D]", r"[ \S]", r"[a\W]", r"[\s\S]"])
def test_re2_positive_complemented_class_matches_native_ascii(pattern):
    result = compile_pattern(pattern, "", "re2", "fullmatch", domain="ascii")
    assert result.declared_domain == "ascii"
    assert result.mirror_exact is True
    samples = ["", "aa", *(chr(code) for code in range(128))]
    native = replay_batch(pattern, "", "re2", "fullmatch", samples)
    for sample, replay in zip(samples, native):
        mirror = z3.simplify(z3.InRe(z3.StringVal(sample), result.mirror))
        assert z3.is_true(mirror) or z3.is_false(mirror)
        assert replay.verdict is (
            ReplayVerdict.ACCEPTED if z3.is_true(mirror) else ReplayVerdict.REJECTED
        ), repr(sample)


def test_re2_complemented_class_retains_native_search_semantics():
    pattern = r"A[\s\S]*?B"
    samples = ["xABx", "A\n\x00B", "A\vB", "BA", "AA"]
    result = compile_pattern(pattern, "", "re2", "search")
    assert result.mirror_exact is True
    for sample, replay in zip(samples, replay_batch(pattern, "", "re2", "search", samples)):
        mirror = z3.simplify(z3.InRe(z3.StringVal(sample), result.mirror))
        assert z3.is_true(mirror) or z3.is_false(mirror)
        assert replay.verdict is (
            ReplayVerdict.ACCEPTED if z3.is_true(mirror) else ReplayVerdict.REJECTED
        ), repr(sample)


@pytest.mark.parametrize(
    ("pattern", "flags", "dialect", "domain"),
    [
        (r"[a\W]", "i", "re2", "ascii"),
        (r"(?i:[a\W])", "", "re2", "ascii"),
        (r"[a\W]", "", "re2", "unicode"),
        (r"[a\W\v]", "", "re2", "ascii"),
        (r"[a\W][[:alpha:]]", "", "re2", "ascii"),
        (r"[a\W]", "", "yara", "ascii"),
    ],
)
def test_re2_positive_complemented_classes_keep_out_of_scope_rejections(
    pattern, flags, dialect, domain
):
    result = compile_pattern(pattern, flags, dialect, "fullmatch", domain=domain)
    assert result.unencodable_reason == "negated-shorthand"


def test_re2_checks_original_source_and_retains_branch_anchor_rejection():
    assert compile_pattern(r"[a\W]++", "", "re2", "fullmatch").unencodable_reason == "parse-error"
    assert (
        compile_pattern(r"^a|b[a\W]$", "", "re2", "search").unencodable_reason
        == "per-alternative-anchor"
    )
