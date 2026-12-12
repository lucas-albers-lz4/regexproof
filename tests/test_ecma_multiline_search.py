"""Synthetic native parity for ECMA ASCII line-edge search."""

from __future__ import annotations

import pytest
import z3

from regexproof.compiler import compile_pattern, ecma
from regexproof.groundtruth.adapters import ReplayVerdict, replay_batch


@pytest.mark.parametrize(
    "pattern",
    [
        r"^A",
        r"B$",
        r"^AB$",
        r"^A.B$",
        r"^A[\s\S]B$",
        r"^(?:A|B)+?$",
        r"^$",
        r"^",
        r"$",
        r"^\x00$",
        r"^\^A\$$",
    ],
)
def test_ecma_multiline_search_matches_node_ascii(pattern):
    result = compile_pattern(pattern, "m", "ecma", "search", domain="ascii")
    assert result.pattern == pattern
    assert result.flags == "m"
    assert result.declared_domain == "ascii"
    assert result.mirror_exact is True
    assert result.wrap_kind == "search"
    assert result.fullmatch_shaped is False
    assert result.leading_caret is False
    assert result.trailing_dollar is False

    samples = [
        "",
        "AB",
        "xABx",
        "x\rAB\rx",
        "x\nAB\nx",
        "\r\nAB\r\n",
        "A\nB",
        "A\rB",
        "x\rA\nB\rx",
        "\r\nx",
        "\x00",
        "x\r\x00\nx",
        "^A$",
    ]
    samples.extend(f"{chr(code)}\rAB\n{chr(code)}" for code in range(128))
    for subject, replay in zip(
        samples, replay_batch(pattern, "m", "ecma", "search", samples), strict=True
    ):
        member = z3.simplify(z3.InRe(z3.StringVal(subject), result.mirror))
        assert z3.is_true(member) or z3.is_false(member)
        assert replay.verdict is (
            ReplayVerdict.ACCEPTED if z3.is_true(member) else ReplayVerdict.REJECTED
        ), repr(subject)


def test_ecma_multiline_search_requires_cr_as_well_as_lf():
    pattern = r"^AB$"
    sample = "prefix\rAB\rsuffix"
    native = replay_batch(pattern, "m", "ecma", "search", [sample])
    assert native[0].verdict is ReplayVerdict.ACCEPTED
    mirror = compile_pattern(pattern, "m", "ecma", "search").mirror
    subject = z3.StringVal(sample)
    assert z3.is_true(z3.simplify(z3.InRe(subject, mirror)))

    any_text = z3.Star(z3.AllChar(z3.Re("").sort()))
    lf = z3.Re("\n")
    lf_prefix = z3.Union(z3.Re(""), z3.Concat(any_text, lf))
    lf_suffix = z3.Union(z3.Re(""), z3.Concat(lf, any_text))
    lf_only = z3.Concat(lf_prefix, z3.Re("AB"), lf_suffix)
    assert z3.is_false(z3.simplify(z3.InRe(subject, lf_only)))


@pytest.mark.parametrize(
    ("pattern", "flags", "kind", "domain"),
    [
        (r"^A$", "m", "search", "unicode"),
        (r"^A$", "m", "fullmatch", "ascii"),
        (r"^A$", "m", "match", "ascii"),
        (r"^A$", "m", "exec", "ascii"),
        (r"^A$", "m", "substitution", "ascii"),
        (r"^A$", "im", "search", "ascii"),
        (r"^A$", "ms", "search", "ascii"),
        (r"^A$", "mm", "search", "ascii"),
        (r"A", "m", "search", "ascii"),
        (r"^A|B$", "m", "search", "ascii"),
        (r"(?:^A)$", "m", "search", "ascii"),
        (r"^A(?:B|C$)", "m", "search", "ascii"),
        (r"^A$B", "m", "search", "ascii"),
        (r"^\bA$", "m", "search", "ascii"),
        (r"^\vA$", "m", "search", "ascii"),
        (r"^é$", "m", "search", "ascii"),
        (r"^A\u2028$", "m", "search", "ascii"),
        (r"^[\d-a]$", "m", "search", "ascii"),
    ],
)
def test_ecma_multiline_search_leaves_other_profiles_rejected(pattern, flags, kind, domain):
    assert (
        compile_pattern(pattern, flags, "ecma", kind, domain=domain).unencodable_reason == "m-flag"
    )


@pytest.mark.parametrize(
    ("gate", "reason"),
    [
        ({}, "parse-error"),
        ({"ok": True, "structure": {}}, "m-flag"),
        ({"ok": False, "unencodable_reason": "timeout"}, "timeout"),
        ({"ok": False, "helper": "node-missing"}, "helper-unavailable"),
    ],
)
def test_ecma_multiline_search_validates_original_flags_and_source(monkeypatch, gate, reason):
    calls = []

    def parse(pattern, flags, *, multiline_search=False):
        calls.append((pattern, flags, multiline_search))
        return gate

    monkeypatch.setattr(ecma, "_run_regexpp", parse)
    source = r"^A[\s\S]B$"
    assert compile_pattern(source, "m", "ecma", "search").unencodable_reason == reason
    assert calls == [(source, "m", True)]
