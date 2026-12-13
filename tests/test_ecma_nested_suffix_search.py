"""Boolean parity for the root-start captured optional-slash/question suffix."""

from __future__ import annotations

from itertools import product

import pytest
import z3

from regexproof.compiler import compile_pattern, ecma
from regexproof.compiler.base import any_char
from regexproof.groundtruth.adapters import ReplayVerdict, replay_batch


SOURCE = r"^\/users(\/?$|\?)"


def _accepts(mirror, subject):
    value = z3.simplify(z3.InRe(z3.StringVal(subject), mirror))
    assert z3.is_true(value) or z3.is_false(value)
    return z3.is_true(value)


def test_nested_suffix_search_matches_node_on_ascii():
    result = compile_pattern(SOURCE, "", "ecma", "search", domain="ascii")
    assert result.mirror_exact is True
    assert result.pattern == SOURCE
    assert result.flags == ""
    assert result.declared_domain == "ascii"
    assert result.wrap_kind == "search"
    assert result.leading_caret is True
    assert result.trailing_dollar is False
    assert result.fullmatch_shaped is False

    subjects = ["", *(chr(i) for i in range(128))]
    subjects += ["".join(chars) for n in (2, 3) for chars in product("/user?s\n\r", repeat=n)]
    subjects += [
        "/users", "/users/", "/users?", "/users?sort=x", "/users/?sort=x",
        "/usersx", "/users\n", "/users/\n", "/users?\n", "x/users",
        "/users\r", "/users\r\n", "/users\x00", "/users?\x00",
    ]
    for subject, replay in zip(
        subjects, replay_batch(SOURCE, "", "ecma", "search", subjects), strict=True
    ):
        assert _accepts(result.mirror, subject) is (
            replay.verdict is ReplayVerdict.ACCEPTED
        ), repr(subject)


@pytest.mark.parametrize(
    ("source", "subjects"),
    [
        (r"^abc(\/?$|\?)", ["abc", "abc/", "abc?x", "abc\n", "xabc", "abcx"]),
        (r"^a\?b(\/?$|\?)", ["a?b", "a?b/", "a?b?x", "a?b\r", "a?bx"]),
    ],
)
def test_nested_suffix_literal_body_variants(source, subjects):
    result = compile_pattern(source, "", "ecma", "search")
    assert result.mirror_exact is True
    for subject, replay in zip(
        subjects, replay_batch(source, "", "ecma", "search", subjects), strict=True
    ):
        assert _accepts(result.mirror, subject) is (
            replay.verdict is ReplayVerdict.ACCEPTED
        ), repr(subject)


@pytest.mark.parametrize("subject", ["/users?sort=x", "/users\n"])
def test_nested_suffix_mutations(subject):
    original = compile_pattern(SOURCE, "", "ecma", "search")
    real = replay_batch(SOURCE, "", "ecma", "search", [subject])[0]
    assert original.mirror_exact is True
    assert _accepts(original.mirror, subject) is (real.verdict is ReplayVerdict.ACCEPTED)
    if subject == "/users?sort=x":
        changed = compile_pattern(r"^\/users\/?$", "", "ecma", "search")
        assert changed.mirror_exact is True
        assert not _accepts(changed.mirror, subject)
    else:
        # Replace JS's final-line-terminator `$` acceptance with strict EOF.
        strict = z3.Union(
            z3.Re("/users"),
            z3.Re("/users/"),
            z3.Concat(z3.Re("/users?"), z3.Star(any_char())),
        )
        assert not _accepts(strict, subject)


@pytest.mark.parametrize(
    ("pattern", "flags", "kind", "domain"),
    [
        (SOURCE, "", "search", "unicode"),
        (SOURCE, "i", "search", "ascii"),
        (SOURCE, "", "match", "ascii"),
        (SOURCE, "", "exec", "ascii"),
        (SOURCE, "", "substitution", "ascii"),
        (r"^\/users(\/?$|\?)(x)", "", "search", "ascii"),
        (r"^\/users(\/?$|\?)|x", "", "search", "ascii"),
        (r"^\/users(\/?$|\?a)", "", "search", "ascii"),
        (r"^\/users(\/?$|\?)$", "", "search", "ascii"),
        (r"\/users(\/?$|\?)", "", "search", "ascii"),
    ],
)
def test_nested_suffix_keeps_other_profiles_conservative(pattern, flags, kind, domain):
    assert not compile_pattern(pattern, flags, "ecma", kind, domain=domain).encodable


@pytest.mark.parametrize(
    ("gate", "reason"),
    [
        ({}, "per-alternative-anchor"),
        ({"ok": True, "structure": {}}, "per-alternative-anchor"),
        ({"ok": False, "unencodable_reason": "timeout"}, "timeout"),
        ({"ok": False, "helper": "node-missing"}, "helper-unavailable"),
    ],
)
def test_nested_suffix_requires_native_parse(monkeypatch, gate, reason):
    calls = []

    def parse(source, flags):
        calls.append((source, flags))
        return gate

    monkeypatch.setattr(ecma, "_run_regexpp", parse)
    assert compile_pattern(SOURCE, "", "ecma", "search").unencodable_reason == reason
    assert calls[0] == (SOURCE, "")


def test_nested_suffix_cache_preserves_metadata(tmp_path):
    stats = {}
    options = {"dialect": "ecma", "cache_dir": str(tmp_path), "cache_stats": stats}
    compiled = compile_pattern(SOURCE, "", **options)
    cached = compile_pattern(SOURCE, "", **options)
    assert compiled.mirror_exact is True
    assert cached.meta == compiled.meta
    assert cached.mirror.eq(compiled.mirror)
    assert not compile_pattern(SOURCE, "", domain="unicode", **options).encodable
    assert stats == {"hits": 1, "misses": 2}
