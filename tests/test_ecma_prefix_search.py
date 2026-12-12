"""Synthetic native parity for a single ECMA start-or-delimiter group."""

from __future__ import annotations

import pytest
import z3

from regexproof.compiler import compile_pattern, ecma
from regexproof.groundtruth.adapters import ReplayVerdict, replay_batch


@pytest.mark.parametrize(
    "pattern",
    [
        r"(?:^|@)AB",
        r"(?:^|@)AB$",
        r"(?:^|\/)A[BC]+?",
        r"(?:^|[ /])A[^B]C$",
        r"(?:^|[^\w.])(?:AB|BA)\s*`",
        r"(?:^|\x00)\^[AB]\$",
        r"(?:^|[ \t])A[\s\S]B$",
        r"(?:^|:)tag$",
    ],
)
def test_ecma_prefix_search_matches_node_ascii(pattern):
    result = compile_pattern(pattern, "", "ecma", "search", domain="ascii")
    assert result.mirror_exact is True
    assert result.pattern == pattern
    assert result.flags == ""
    assert result.declared_domain == "ascii"
    assert result.wrap_kind == "search"
    assert result.fullmatch_shaped is False
    assert result.leading_caret is False
    assert result.trailing_dollar is (pattern.endswith("$") and not pattern.endswith(r"\$"))

    samples = [
        "", "AB", "xAB", "@AB", "x@AB", "x@ABx", "x/ABC", "A\nB",
        "x\rAB", "x\x00^A$", "x A C", "A B", "x@AB\n", "x@AB\r",
        "tag", "x:tag", "x:tag\n",
    ]
    samples.extend(f"left{chr(code)}AB" for code in range(128))
    for sample, replay in zip(samples, replay_batch(pattern, "", "ecma", "search", samples), strict=True):
        member = z3.simplify(z3.InRe(z3.StringVal(sample), result.mirror))
        assert z3.is_true(member) or z3.is_false(member)
        assert replay.verdict is (
            ReplayVerdict.ACCEPTED if z3.is_true(member) else ReplayVerdict.REJECTED
        ), (pattern, repr(sample))


def test_ecma_prefix_search_mutation_guards():
    original = compile_pattern(r"(?:^|@)AB", "", "ecma", "search")
    delimiter_only = compile_pattern(r"@AB", "", "ecma", "search")
    strict_start = compile_pattern(r"^(?:@)?AB", "", "ecma", "search")
    assert original.mirror_exact is True
    for sample, mutant in [("AB", delimiter_only), ("x@AB", strict_start)]:
        subject = z3.StringVal(sample)
        assert z3.is_true(z3.simplify(z3.InRe(subject, original.mirror)))
        assert z3.is_false(z3.simplify(z3.InRe(subject, mutant.mirror)))
        assert replay_batch(r"(?:^|@)AB", "", "ecma", "search", [sample])[0].verdict is ReplayVerdict.ACCEPTED


@pytest.mark.parametrize(
    ("pattern", "flags", "kind", "domain"),
    [
        (r"(?:^|@)AB", "", "search", "unicode"),
        (r"(?:^|@)AB", "", "match", "ascii"),
        (r"(?:^|@)AB", "", "fullmatch", "ascii"),
        (r"(?:^|@)AB", "", "exec", "ascii"),
        (r"(?:^|@)AB", "", "substitution", "ascii"),
        (r"(?:^|@)AB", "i", "search", "ascii"),
        (r"(?:^|@)AB", "m", "search", "ascii"),
        (r"(?:^|;\s*)AB", "", "search", "ascii"),
        (r"(?:^|\n)AB", "", "search", "ascii"),
        (r"(?:^|@)(AB)", "", "search", "ascii"),
        (r"(?:^|@)", "", "search", "ascii"),
        (r"(?:^|@)AB(?:$|C)", "", "search", "ascii"),
        (r"(?:^|@)A^B", "", "search", "ascii"),
        (r"(?:^|@)AB$C", "", "search", "ascii"),
        (r"(?:^A|@)AB", "", "search", "ascii"),
        (r"(^|@)AB", "", "search", "ascii"),
        (r"(?:@|^)AB", "", "search", "ascii"),
    ],
)
def test_ecma_prefix_search_keeps_other_profiles_rejected(pattern, flags, kind, domain):
    assert not compile_pattern(pattern, flags, "ecma", kind, domain=domain).encodable


@pytest.mark.parametrize(
    ("gate", "reason"),
    [
        ({}, "per-alternative-anchor"),
        ({"ok": True, "structure": {"prefix_search": {"delimiter": "@", "body": "AB"}}}, "per-alternative-anchor"),
        ({"ok": False, "unencodable_reason": "timeout"}, "timeout"),
        ({"ok": False, "helper": "node-missing"}, "helper-unavailable"),
    ],
)
def test_ecma_prefix_search_requires_original_parse(monkeypatch, gate, reason):
    calls = []

    def parse(source, flags):
        calls.append((source, flags))
        return gate

    monkeypatch.setattr(ecma, "_run_regexpp", parse)
    source = r"(?:^|@)AB"
    assert compile_pattern(source, "", "ecma", "search").unencodable_reason == reason
    assert calls == [(source, "")]


def test_ecma_prefix_search_cache_preserves_metadata(tmp_path):
    stats = {}
    options = {"dialect": "ecma", "cache_dir": str(tmp_path), "cache_stats": stats}
    compiled = compile_pattern(r"(?:^|@)AB$", **options)
    cached = compile_pattern(r"(?:^|@)AB$", **options)
    assert compiled.mirror_exact is True
    assert cached.meta == compiled.meta
    assert cached.mirror.eq(compiled.mirror)
    assert not compile_pattern(r"(?:^|@)AB$", domain="unicode", **options).encodable
    assert stats == {"hits": 1, "misses": 2}
