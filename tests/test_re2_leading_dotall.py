"""Synthetic native Go parity for a leading dot-all search directive."""

from __future__ import annotations

import pytest
import z3

from regexproof.compiler import compile_pattern, re2
from regexproof.groundtruth.adapters import ReplayVerdict, replay_batch


@pytest.mark.parametrize(
    ("body", "prefix", "suffix"),
    [
        (r"^.$", "", ""),
        (r"A.B", "left A", "B right"),
        (r"^A.*?B$", "A", "B"),
        (r"^A.{2,3}?B$", "A\n", "B"),
        (r"^(?:A.|.B)$", "A", ""),
        (r"^(?:A.B|)$", "A", "B"),
        (r"^\.[.]b$", ".", "b"),
        (r"^[^.]\x00$", "", "\x00"),
        (r"^\s.\w$", "\t", "A"),
        (r"^(?:a|b)$", "", ""),
        (r"", "", ""),
    ],
)
def test_go_leading_dotall_matches_native_ascii(body, prefix, suffix):
    pattern = "(?s)" + body
    result = compile_pattern(pattern, "", "re2", "search", domain="ascii")
    ordinary = compile_pattern(body, "", "re2", "search", domain="ascii")
    assert (result.pattern, result.flags, result.call_kind, result.declared_domain) == (
        pattern,
        "",
        "search",
        "ascii",
    )
    assert result.mirror_exact is True
    assert result.meta == ordinary.meta

    samples = ["", "A\nB", "A\nBB", "A\nB\n", "A\r\nB", "..b", "a", "b\n"]
    samples.extend(f"{prefix}{chr(code)}{suffix}" for code in range(128))
    native = replay_batch(pattern, "", "re2", "search", samples)
    for sample, replay in zip(samples, native, strict=True):
        member = z3.simplify(z3.InRe(z3.StringVal(sample), result.mirror))
        assert z3.is_true(member) or z3.is_false(member)
        assert replay.verdict is (
            ReplayVerdict.ACCEPTED if z3.is_true(member) else ReplayVerdict.REJECTED
        ), repr(sample)


def test_go_leading_dotall_lf_mutation_and_cache_isolation(tmp_path):
    stats = {}
    options = {"dialect": "re2", "cache_dir": str(tmp_path), "cache_stats": stats}
    original = compile_pattern(r"(?s)^.$", **options)
    mutant = compile_pattern(r"^.$", **options)
    assert stats == {"misses": 2}

    native = replay_batch(r"(?s)^.$", "", "re2", "search", ["\n"])
    assert native[0].verdict is ReplayVerdict.ACCEPTED
    assert z3.is_true(z3.simplify(z3.InRe(z3.StringVal("\n"), original.mirror)))
    assert z3.is_false(z3.simplify(z3.InRe(z3.StringVal("\n"), mutant.mirror)))

    cached = compile_pattern(r"(?s)^.$", **options)
    assert stats == {"misses": 2, "hits": 1}
    assert cached.meta == original.meta
    assert cached.mirror.eq(original.mirror)
    assert cached.pattern == original.pattern
    assert not compile_pattern(r"(?s)^.$", domain="unicode", **options).encodable
    assert not compile_pattern(r"(?s)^.$", call_kind="fullmatch", **options).encodable
    assert not compile_pattern(r"(?s)^.$", max_length=5, **options).encodable
    assert stats == {"misses": 5, "hits": 1}


@pytest.mark.parametrize(
    ("pattern", "flags", "kind", "reason"),
    [
        (r"(?s)a.b", "i", "search", "inline-flag"),
        (r"a.b", "s", "search", "s-flag"),
        (r"(?s)a.b", "", "match", "inline-flag"),
        (r"(?s)a.b", "", "exec", "inline-flag"),
        (r"(?s)a.b", "", "substitution", "inline-flag"),
        (r"(?is)a.b", "", "search", "inline-flag"),
        (r"(?s)(?s)a.b", "", "search", "inline-flag"),
        (r"a(?s).b", "", "search", "inline-flag"),
        (r"(?s:a.b)", "", "search", "inline-flag"),
        (r"(?s)a(?-s:.)b", "", "search", "inline-flag"),
        (r"(?s)a(?i:.b)", "", "search", "inline-flag"),
        (r"(?s)\b.x", "", "search", "inline-flag"),
        (r"(?s)[[:alpha:]].", "", "search", "inline-flag"),
        (r"(?s)[^]a].", "", "search", "inline-flag"),
        (r"(?s)\v.", "", "search", "inline-flag"),
        (r"(?s)\x80.", "", "search", "inline-flag"),
        (r"(?s)é.", "", "search", "inline-flag"),
        (r"(?s)^.{02}$", "", "search", "inline-flag"),
        (r"(?s)^a|b.$", "", "search", "per-alternative-anchor"),
        (r"(?s)a.++", "", "search", "parse-error"),
        (r"(?s).{1001}", "", "search", "repeat-count"),
    ],
)
def test_go_leading_dotall_keeps_other_paths_conservative(pattern, flags, kind, reason):
    assert compile_pattern(pattern, flags, "re2", kind).unencodable_reason == reason


def test_go_leading_dotall_requires_successful_original_parse(monkeypatch):
    original = r"(?s)^a.b$"
    parsed = []

    def no_parse_result(pattern):
        parsed.append(pattern)
        return {}

    monkeypatch.setattr(re2, "parse_with_helper", no_parse_result)
    result = compile_pattern(original, dialect="re2", call_kind="search")
    assert result.unencodable_reason == "parse-error"
    assert parsed == [original]
