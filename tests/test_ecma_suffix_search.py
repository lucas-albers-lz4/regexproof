"""Synthetic Node parity for paired ECMA start and end branch groups."""

from __future__ import annotations

import pytest
import z3

from regexproof.compiler import compile_pattern, ecma
from regexproof.groundtruth.adapters import ReplayVerdict, replay_batch


@pytest.mark.parametrize(
    "pattern",
    [
        r"(?:^|\/)AB(?:\/|$)",
        r"(?:^|[ /])AB(?:\s|$|[-.])",
        r"(?:^|[ /])(?:AB|BA)(?:\s|$|[-.])",
        r"(?:^|\x00)A[\s\S]B(?:\x00|$|[-.])",
    ],
)
def test_ecma_suffix_search_matches_node_ascii(pattern):
    result = compile_pattern(pattern, "", "ecma", "search", domain="ascii")
    assert result.mirror_exact is True
    assert result.pattern == pattern
    assert result.flags == ""
    assert result.declared_domain == "ascii"
    assert result.wrap_kind == "search"
    assert result.fullmatch_shaped is False
    assert result.leading_caret is False
    assert result.trailing_dollar is False

    samples = [
        "", "AB", "xAB", "/AB", "x/AB", "x/AB/", "x/ABx", "AB\n",
        "AB\r", "x AB.", "x BA-", "x\x00A\nB\x00", "x\x00A\rB.",
    ]
    samples.extend(f"left{chr(code)}AB" for code in range(128))
    samples.extend(f"left/AB{chr(code)}" for code in range(128))
    for sample, replay in zip(samples, replay_batch(pattern, "", "ecma", "search", samples), strict=True):
        member = z3.simplify(z3.InRe(z3.StringVal(sample), result.mirror))
        assert z3.is_true(member) or z3.is_false(member)
        assert replay.verdict is (
            ReplayVerdict.ACCEPTED if z3.is_true(member) else ReplayVerdict.REJECTED
        ), (pattern, repr(sample))


@pytest.mark.parametrize(
    ("sample", "mutant_source"),
    [
        ("x/AB/", r"^AB/$"),
        ("AB", r"(?:^|\/)AB\/"),
        ("ABx", r"(?:^|\/)AB"),
    ],
)
def test_ecma_suffix_search_mutations(sample, mutant_source):
    source = r"(?:^|\/)AB(?:\/|$)"
    original = compile_pattern(source, "", "ecma", "search")
    mutant = compile_pattern(mutant_source, "", "ecma", "search")
    assert original.mirror_exact is True and mutant.mirror_exact is True
    subject = z3.StringVal(sample)
    native = replay_batch(source, "", "ecma", "search", [sample])[0]
    original_accepts = z3.is_true(z3.simplify(z3.InRe(subject, original.mirror)))
    mutant_accepts = z3.is_true(z3.simplify(z3.InRe(subject, mutant.mirror)))
    assert original_accepts is (native.verdict is ReplayVerdict.ACCEPTED)
    assert original_accepts != mutant_accepts


@pytest.mark.parametrize(
    ("pattern", "flags", "kind", "domain"),
    [
        (r"(?:^|\/)AB(?:\/|$)", "", "search", "unicode"),
        (r"(?:^|\/)AB(?:\/|$)", "", "match", "ascii"),
        (r"(?:^|\/)AB(?:\/|$)", "", "fullmatch", "ascii"),
        (r"(?:^|\/)AB(?:\/|$)", "", "exec", "ascii"),
        (r"(?:^|\/)AB(?:\/|$)", "", "substitution", "ascii"),
        (r"(?:^|\/)AB(?:\/|$)", "i", "search", "ascii"),
        (r"(?:^|\/)AB(?:\/|$)", "m", "search", "ascii"),
        (r"(?:^|\n)AB(?:\/|$)", "", "search", "ascii"),
        (r"(?:^|\/)AB(C)(?:\/|$)", "", "search", "ascii"),
        (r"(?:^|\/)AB(?:\/|$|C$)", "", "search", "ascii"),
        (r"(?:^|\/)AB(?:$|\/)", "", "search", "ascii"),
        (r"(?:^|\/)AB(?:\/|$)|CD", "", "search", "ascii"),
        (r"(^|\/)AB(?:\/|$)", "", "search", "ascii"),
    ],
)
def test_ecma_suffix_search_keeps_other_profiles_rejected(pattern, flags, kind, domain):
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
def test_ecma_suffix_search_requires_original_parse(monkeypatch, gate, reason):
    calls = []

    def parse(source, flags):
        calls.append((source, flags))
        return gate

    monkeypatch.setattr(ecma, "_run_regexpp", parse)
    source = r"(?:^|\/)AB(?:\/|$)"
    assert compile_pattern(source, "", "ecma", "search").unencodable_reason == reason
    assert calls[0] == (source, "")


def test_ecma_suffix_search_cache_preserves_metadata(tmp_path):
    stats = {}
    options = {"dialect": "ecma", "cache_dir": str(tmp_path), "cache_stats": stats}
    source = r"(?:^|\/)AB(?:\/|$)"
    compiled = compile_pattern(source, **options)
    cached = compile_pattern(source, **options)
    assert compiled.mirror_exact is True
    assert cached.meta == compiled.meta
    assert cached.mirror.eq(compiled.mirror)
    assert not compile_pattern(source, domain="unicode", **options).encodable
    assert stats == {"hits": 1, "misses": 2}
