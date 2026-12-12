"""Native Go parity for a leading case-insensitive search directive."""

from __future__ import annotations

import pytest
import z3

from regexproof.compiler import compile_pattern, re2
from regexproof.groundtruth.adapters import ReplayVerdict, replay_batch


@pytest.mark.parametrize(
    ("body", "prefix", "suffix"),
    [
        (r"^[a-z]$", "", ""),
        (r"^[^k-s\d]$", "", ""),
        (r"^[\x00-\x2fA-_]$", "", ""),
        (r"^[\[\]K-s]$", "", ""),
        (r"^[\d-a]$", "", ""),
        (r"^\x4b\x73$", "K", ""),
        (r"^a(\d|b){1,2}?c$", "Ab", "C"),
        (r"a.\w", "prefix A", "b suffix"),
        (r"a[^\s]\W$", "prefix A", "\x00"),
        (r"^\x00[a-z]\x7f$", "\x00", "\x7f"),
        (r"^tag$", "", ""),
        (r"^a\{b\}$", "", ""),
    ],
)
def test_go_leading_ignorecase_matches_native_ascii(body, prefix, suffix):
    pattern = "(?i)" + body
    result = compile_pattern(pattern, "", "re2", "search", domain="ascii")
    assert result.pattern == pattern
    assert result.flags == ""
    assert result.declared_domain == "ascii"
    assert result.mirror_exact is True
    assert result.wrap_kind == "search"
    assert result.leading_caret == body.startswith("^")
    assert result.trailing_dollar == body.endswith("$")

    samples = ["", "TAG", "TAG\n", "tag\r", "xTAG", "a{B}", "ABC", "Abbc", "Aggc"]
    samples.extend(f"{prefix}{chr(code)}{suffix}" for code in range(128))
    native = replay_batch(pattern, "", "re2", "search", samples)
    for sample, replay in zip(samples, native, strict=True):
        member = z3.simplify(z3.InRe(z3.StringVal(sample), result.mirror))
        assert z3.is_true(member) or z3.is_false(member)
        assert replay.verdict is (
            ReplayVerdict.ACCEPTED if z3.is_true(member) else ReplayVerdict.REJECTED
        ), repr(sample)


@pytest.mark.parametrize(
    ("pattern", "flags", "kind", "domain", "reason"),
    [
        (r"(?i)tag", "i", "search", "ascii", "inline-flag"),
        (r"(?i)tag", "m", "search", "ascii", "m-flag"),
        (r"(?i)tag", "", "search", "unicode", "inline-flag"),
        (r"(?i)tag", "", "match", "ascii", "inline-flag"),
        (r"(?i)tag", "", "fullmatch", "ascii", "inline-flag"),
        (r"(?i)tag", "", "exec", "ascii", "inline-flag"),
        (r"(?i)tag", "", "substitution", "ascii", "inline-flag"),
        (r"(?i)tag(?-i:END)", "", "search", "ascii", "inline-flag"),
        (r"(?i)tag(?i:END)", "", "search", "ascii", "inline-flag"),
        (r"(?i)tag(?i)END", "", "search", "ascii", "inline-flag"),
        (r"(?im)tag", "", "search", "ascii", "inline-flag"),
        (r"(?i)tag\b", "", "search", "ascii", "inline-flag"),
        (r"(?i)\v", "", "search", "ascii", "inline-flag"),
        (r"(?i)\123", "", "search", "ascii", "inline-flag"),
        (r"(?i)\x{004b}", "", "search", "ascii", "inline-flag"),
        (r"(?i)\x80", "", "search", "ascii", "inline-flag"),
        (r"(?i)é", "", "search", "ascii", "inline-flag"),
        (r"(?i)[[:alpha:]]", "", "search", "ascii", "inline-flag"),
        (r"(?i)[^]a]", "", "search", "ascii", "inline-flag"),
        (r"(?i)^a{02}$", "", "search", "ascii", "inline-flag"),
        (r"(?i)^a{1,02}$", "", "search", "ascii", "inline-flag"),
        (r"(?i)^a{{2}}$", "", "search", "ascii", "inline-flag"),
        (r"(?i)^a|b$", "", "search", "ascii", "per-alternative-anchor"),
        (r"(?i)a(?:b|$)", "", "search", "ascii", "inline-flag"),
        (r"^(?i)a(?:b|$)", "", "search", "ascii", "inline-flag"),
        (r"(?i)a++", "", "search", "ascii", "parse-error"),
        (r"(?i)a{1001}", "", "search", "ascii", "repeat-count"),
    ],
)
def test_go_leading_ignorecase_keeps_other_patterns_conservative(
    pattern, flags, kind, domain, reason
):
    result = compile_pattern(pattern, flags, "re2", kind, domain=domain)
    assert result.unencodable_reason == reason


def test_go_leading_ignorecase_keeps_original_length_budget():
    result = compile_pattern("(?i)tag", dialect="re2", max_length=6)
    assert result.unencodable_reason == "pattern-too-long"


@pytest.mark.parametrize(
    ("gate", "reason"),
    [
        ({}, "parse-error"),
        ({"ok": False, "error": "invalid syntax"}, "parse-error"),
        ({"ok": False, "unencodable_reason": "timeout"}, "timeout"),
        ({"ok": False, "helper": "go-re2-missing"}, "helper-unavailable"),
    ],
)
def test_go_leading_ignorecase_requires_original_native_parse(monkeypatch, gate, reason):
    pattern = r"(?i)[a-z]+?"
    seen = []

    def parse(candidate):
        seen.append(candidate)
        return gate

    monkeypatch.setattr(re2, "parse_with_helper", parse)
    result = compile_pattern(pattern, dialect="re2")
    assert result.unencodable_reason == reason
    assert seen == [pattern]


def test_go_leading_ignorecase_does_not_expand_yara():
    result = compile_pattern(r"(?i)tag", dialect="yara", call_kind="search")
    assert result.unencodable_reason == "inline-flag"
