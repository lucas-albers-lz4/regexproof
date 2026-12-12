"""Synthetic Node membership parity for paired ECMA shorthand classes."""

from __future__ import annotations

import pytest
import z3

from regexproof.compiler import compile_pattern
from regexproof.compiler import ecma as ecma_compiler
from regexproof.groundtruth.adapters import ReplayVerdict, replay_batch


@pytest.mark.parametrize(
    ("pattern", "call_kind", "prefix", "suffix"),
    [
        (r"[\s\S]", "fullmatch", "", ""),
        (r"[\S\s]", "fullmatch", "", ""),
        (r"[\w\W]", "fullmatch", "", ""),
        (r"[\W\w]", "fullmatch", "", ""),
        (r"A([\s\S]*?)B", "search", "zA", "Bz"),
        (r"^A[\w\W]{1,2}B$", "search", "A", "B"),
        (r"(?:A[\s\S]|B[^a][\w\W])", "match", "A", "tail"),
        (r"\x00[\w\W]\u007f\-", "fullmatch", "\x00", "\x7f-"),
    ],
)
def test_ecma_complement_pairs_match_node_ascii(pattern, call_kind, prefix, suffix):
    result = compile_pattern(pattern, "", "ecma", call_kind, domain="ascii")
    assert result.pattern == pattern
    assert result.declared_domain == "ascii"
    assert result.mirror_exact is True
    samples = ["", "AA", "BA", "A\r\nB", "AaB\n", "xAaB", "BBx", "Bax"]
    samples.extend(f"{prefix}{chr(code)}{suffix}" for code in range(128))
    native = replay_batch(pattern, "", "ecma", call_kind, samples)
    for sample, replay in zip(samples, native, strict=True):
        mirror = z3.simplify(z3.InRe(z3.StringVal(sample), result.mirror))
        assert z3.is_true(mirror) or z3.is_false(mirror)
        assert replay.verdict is (
            ReplayVerdict.ACCEPTED if z3.is_true(mirror) else ReplayVerdict.REJECTED
        ), repr(sample)


@pytest.mark.parametrize(
    ("pattern", "flags", "call_kind", "domain", "reason"),
    [
        (r"[\s\S]", "", "search", "unicode", "negated-shorthand"),
        (r"[\s\S]", "i", "search", "ascii", "negated-shorthand"),
        (r"[\s\S]", "s", "search", "ascii", "negated-shorthand"),
        (r"[\s\S]", "d", "search", "ascii", "negated-shorthand"),
        (r"[\s\S]", "u", "search", "ascii", "u-flag"),
        (r"[\s\S]", "v", "search", "ascii", "v-flag"),
        (r"[\s\S]", "m", "search", "ascii", "m-flag"),
        (r"[\s\S]", "g", "substitution", "ascii", "stateful"),
        (r"[\s\S]", "y", "search", "ascii", "stateful"),
        (r"[\s\S]", "", "exec", "ascii", "negated-shorthand"),
        (r"[\s\S]", "", "substitution", "ascii", "negated-shorthand"),
        (r"[a\S]", "", "search", "ascii", "negated-shorthand"),
        (r"[\w\Wx]", "", "search", "ascii", "negated-shorthand"),
        (r"[^\s\S]", "", "search", "ascii", "empty-class"),
        (r"[\D-a][\s\S]", "", "search", "ascii", "negated-shorthand"),
        (r"[\d-a][\s\S]", "", "search", "ascii", "negated-shorthand"),
        (r"[\s\S]\cA", "", "search", "ascii", "negated-shorthand"),
        (r"[\s\S]\v", "", "search", "ascii", "negated-shorthand"),
        (r"[\s\S]a{12b}", "", "search", "ascii", "negated-shorthand"),
        (r"[\s\S]é", "", "search", "ascii", "negated-shorthand"),
        (r"[\s\S]X(?:Y|$)", "", "search", "ascii", "negated-shorthand"),
        (r"[\s\S]++", "", "search", "ascii", "parse-error"),
    ],
)
def test_ecma_complement_pairs_keep_other_paths_conservative(
    pattern, flags, call_kind, domain, reason
):
    result = compile_pattern(pattern, flags, "ecma", call_kind, domain=domain)
    assert result.unencodable_reason == reason


def test_ecma_complement_pairs_require_a_successful_parse_gate(monkeypatch):
    monkeypatch.setattr(ecma_compiler, "_run_regexpp", lambda pattern, flags: {})
    result = compile_pattern(r"[\s\S]", "", "ecma", "search")
    assert result.unencodable_reason == "negated-shorthand"
