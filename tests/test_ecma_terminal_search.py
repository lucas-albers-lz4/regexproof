"""Synthetic Boolean parity for one terminal delimiter-or-EOF group."""

from __future__ import annotations

import pytest
import z3

from regexproof.compiler import compile_pattern, ecma
from regexproof.groundtruth.adapters import ReplayVerdict, replay_batch


@pytest.mark.parametrize(
    ("pattern", "flags"),
    [
        (r"\.tag(?:$|[?#/])", "i"),
        (r"tag(?:$|[?#/])", ""),
        (r"tag(?:[?#/]|$|:)", "i"),
        (r"\.tag(?:$|\s)", "i"),
    ],
)
def test_terminal_search_matches_node_on_ascii(pattern, flags):
    result = compile_pattern(pattern, flags, "ecma", "search", domain="ascii")
    assert result.mirror_exact is True
    assert result.pattern == pattern
    assert result.flags == flags
    assert result.declared_domain == "ascii"
    assert result.wrap_kind == "search"
    assert result.fullmatch_shaped is False
    assert result.leading_caret is False
    assert result.trailing_dollar is False

    samples = ["", "tag", ".tag", "x.tag", "x.tag?", "x.tagx", "TAG", ".TaG/", ".tag\n", ".tag\r", "x\x00tag:"]
    samples.extend(f"left{chr(code)}tag" for code in range(128))
    samples.extend(f"left.tag{chr(code)}" for code in range(128))
    for sample, replay in zip(samples, replay_batch(pattern, flags, "ecma", "search", samples), strict=True):
        member = z3.simplify(z3.InRe(z3.StringVal(sample), result.mirror))
        assert z3.is_true(member) or z3.is_false(member)
        assert replay.verdict is (
            ReplayVerdict.ACCEPTED if z3.is_true(member) else ReplayVerdict.REJECTED
        ), (pattern, repr(sample))


@pytest.mark.parametrize(
    ("subject", "mutant"),
    [
        ("x.tag", r"\.tag[?#/]"),
        ("x.tagx", r"\.tag"),
    ],
)
def test_terminal_search_mutations(subject, mutant):
    source = r"\.tag(?:$|[?#/])"
    original = compile_pattern(source, "i", "ecma", "search")
    changed = compile_pattern(mutant, "i", "ecma", "search")
    assert original.mirror_exact is True and changed.mirror_exact is True
    sample = z3.StringVal(subject)
    real = replay_batch(source, "i", "ecma", "search", [subject])[0]
    original_yes = z3.is_true(z3.simplify(z3.InRe(sample, original.mirror)))
    changed_yes = z3.is_true(z3.simplify(z3.InRe(sample, changed.mirror)))
    assert original_yes is (real.verdict is ReplayVerdict.ACCEPTED)
    assert original_yes != changed_yes


@pytest.mark.parametrize(
    ("pattern", "flags", "kind", "domain"),
    [
        (r"\.tag(?:$|[?#/])", "i", "match", "ascii"),
        (r"\.tag(?:$|[?#/])", "i", "fullmatch", "ascii"),
        (r"\.tag(?:$|[?#/])", "i", "exec", "ascii"),
        (r"\.tag(?:$|[?#/])", "i", "substitution", "ascii"),
        (r"\.tag(?:$|[?#/])", "i", "search", "unicode"),
        (r"\.tag(?:$|[?#/])", "m", "search", "ascii"),
        (r"\.tag(?:$|[?#/])", "im", "search", "ascii"),
        (r"\.ta(g)(?:$|[?#/])", "i", "search", "ascii"),
        (r"\.tag(?:$|[?#/])|x", "i", "search", "ascii"),
        (r"\.tag(?:$|[?#/]|x$)", "i", "search", "ascii"),
        (r"\.tag(?:$|[?#/])x", "i", "search", "ascii"),
    ],
)
def test_terminal_search_keeps_other_profiles_rejected(pattern, flags, kind, domain):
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
def test_terminal_search_requires_native_parse(monkeypatch, gate, reason):
    calls = []

    def parse(source, flags):
        calls.append((source, flags))
        return gate

    monkeypatch.setattr(ecma, "_run_regexpp", parse)
    source = r"\.tag(?:$|[?#/])"
    assert compile_pattern(source, "i", "ecma", "search").unencodable_reason == reason
    assert calls[0] == (source, "i")


def test_terminal_search_cache_preserves_metadata(tmp_path):
    stats = {}
    options = {"dialect": "ecma", "cache_dir": str(tmp_path), "cache_stats": stats}
    source = r"\.tag(?:$|[?#/])"
    compiled = compile_pattern(source, "i", **options)
    cached = compile_pattern(source, "i", **options)
    assert compiled.mirror_exact is True
    assert cached.meta == compiled.meta
    assert cached.mirror.eq(compiled.mirror)
    assert not compile_pattern(source, "i", domain="unicode", **options).encodable
    assert stats == {"hits": 1, "misses": 2}


@pytest.mark.parametrize("source", [r"x(?:a|$)", r"x(?:a|b|$)"])
def test_eof_last_preserves_a1b_metadata(source):
    result = compile_pattern(source, "", "ecma", "search")
    assert result.mirror_exact is True
    assert "a1b_suffix_bound=128" in result.declared_domain
