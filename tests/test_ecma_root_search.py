"""Synthetic Node parity for individually wrapped root alternatives."""

from __future__ import annotations

import pytest
import z3

from regexproof.compiler import compile_pattern, ecma
from regexproof.groundtruth.adapters import ReplayVerdict, replay_batch


@pytest.mark.parametrize(
    ("pattern", "prefix", "suffix", "leading", "trailing"),
    [
        (r"^a|b$", "", "b", False, False),
        (r"^a|^b", "", "b", True, False),
        (r"a$|b$", "a", "", False, True),
        (r"^a$|^b$", "", "", True, True),
        (r"^|b$", "", "", False, False),
        (r"^$|b$", "", "", False, True),
        (r"|^a$", "", "", False, False),
        (r"^a$||b$", "", "", False, False),
        (r"^a$|", "", "", False, False),
        (r"^A[^b]+?B|a\|b$", "A", "B", False, False),
        (r"^a[\s\S]b|[\x00-\x7f]\|$", "a", "b", False, False),
        (r"^(?:a|b).|c(?:a|b)$", "b", "", False, False),
        (r"^a\/b|a{1,2}?b$", "a", "b", False, False),
    ],
)
def test_ecma_root_search_matches_node_ascii(pattern, prefix, suffix, leading, trailing):
    result = compile_pattern(pattern, "", "ecma", "search", domain="ascii")
    assert result.mirror_exact is True
    assert result.pattern == pattern
    assert result.flags == ""
    assert result.declared_domain == "ascii"
    assert result.wrap_kind == "search"
    assert result.leading_caret is leading
    assert result.trailing_dollar is trailing
    assert result.fullmatch_shaped is False

    samples = ["", "ax", "xa", "xb", "xb\n", "xb\r", "A\x00B", "cab", "cb"]
    samples.extend(f"{prefix}{chr(code)}{suffix}" for code in range(128))
    native = replay_batch(pattern, "", "ecma", "search", samples)
    for sample, replay in zip(samples, native, strict=True):
        member = z3.simplify(z3.InRe(z3.StringVal(sample), result.mirror))
        assert z3.is_true(member) or z3.is_false(member)
        assert replay.verdict is (
            ReplayVerdict.ACCEPTED if z3.is_true(member) else ReplayVerdict.REJECTED
        ), repr(sample)


def test_ecma_root_search_hoisted_start_mutation():
    original, mutant = r"^a|b", r"^(?:a|b)"
    native = replay_batch(original, "", "ecma", "search", ["xb"])
    assert native[0].verdict is ReplayVerdict.ACCEPTED
    subject = z3.StringVal("xb")
    exact = compile_pattern(original, "", "ecma", "search")
    hoisted = compile_pattern(mutant, "", "ecma", "search")
    assert z3.is_true(z3.simplify(z3.InRe(subject, exact.mirror)))
    assert z3.is_false(z3.simplify(z3.InRe(subject, hoisted.mirror)))


@pytest.mark.parametrize(
    "pattern",
    [
        r"high|^1|^2",
        r"^/|^[A-Z]:\\",
        r"^multipart/.+|application/x-www-form-urlencoded$",
        r"^[a-f\d]{3}$|^[a-f\d]{6}$",
        r"^a$|",
    ],
)
def test_ecma_i_root_search_matches_node_ascii(pattern):
    result = compile_pattern(pattern, "i", "ecma", "search", domain="ascii")
    assert result.mirror_exact is True
    assert result.pattern == pattern
    assert result.flags == "i"
    assert result.wrap_kind == "search"
    assert result.fullmatch_shaped is False
    samples = ["", "abc", "xHIGH", "c:\\path", "multipart/a", "ABC", "\n", "\x00"]
    samples.extend(f"x{chr(code)}A" for code in range(128))
    native = replay_batch(pattern, "i", "ecma", "search", samples)
    for sample, replay in zip(samples, native, strict=True):
        member = z3.simplify(z3.InRe(z3.StringVal(sample), result.mirror))
        assert z3.is_true(member) or z3.is_false(member)
        assert replay.verdict is (
            ReplayVerdict.ACCEPTED if z3.is_true(member) else ReplayVerdict.REJECTED
        ), repr(sample)


def test_ecma_i_root_search_hoisted_start_mutation():
    original = compile_pattern(r"^a|b", "i", "ecma", "search")
    mutant = compile_pattern(r"^(?:a|b)", "i", "ecma", "search")
    subject = z3.StringVal("xB")
    assert z3.is_true(z3.simplify(z3.InRe(subject, original.mirror)))
    assert z3.is_false(z3.simplify(z3.InRe(subject, mutant.mirror)))
    assert replay_batch(r"^a|b", "i", "ecma", "search", ["xB"])[0].verdict is ReplayVerdict.ACCEPTED


@pytest.mark.parametrize(
    ("pattern", "flags", "kind", "domain"),
    [
        (r"^a|b$", "", "search", "unicode"),
        (r"^a|b$", "", "match", "ascii"),
        (r"^a|b$", "", "fullmatch", "ascii"),
        (r"^a|b$", "", "exec", "ascii"),
        (r"^a|b$", "", "substitution", "ascii"),
        (r"^a|b$", "d", "search", "ascii"),
        (r"^a|(b$)", "i", "search", "ascii"),
        (r"^a|(b)c$", "i", "search", "ascii"),
        (r"^a|b$", "s", "search", "ascii"),
        (r"(?:^a|b$)", "", "search", "ascii"),
        (r"(^a)|b$", "", "search", "ascii"),
        (r"^a|(b$)", "", "search", "ascii"),
        (r"^a|b(?:c|d$)", "", "search", "ascii"),
        (r"^a|b$c", "", "search", "ascii"),
        (r"^a|\bb$", "", "search", "ascii"),
        (r"^a|\v$", "", "search", "ascii"),
        (r"^a|[\d-a]$", "", "search", "ascii"),
        (r"^a|b{12x}$", "", "search", "ascii"),
        (r"^a|é$", "", "search", "ascii"),
    ],
)
def test_ecma_root_search_keeps_other_paths_conservative(pattern, flags, kind, domain):
    result = compile_pattern(pattern, flags, "ecma", kind, domain=domain)
    assert result.unencodable_reason == "per-alternative-anchor"


def test_ecma_i_root_search_keeps_multiline_rejected():
    result = compile_pattern(r"^a|b$", "im", "ecma", "search")
    assert result.unencodable_reason == "m-flag"


def test_ecma_i_root_search_requires_capture_free_native_fact(monkeypatch):
    gate = ecma._run_regexpp(r"^a|b$", "i")
    gate["structure"].pop("root_search_capture_free")
    monkeypatch.setattr(ecma, "_run_regexpp", lambda pattern, flags: gate)
    result = compile_pattern(r"^a|b$", "i", "ecma", "search")
    assert result.unencodable_reason == "per-alternative-anchor"


@pytest.mark.parametrize(
    ("gate", "reason"),
    [
        ({}, "per-alternative-anchor"),
        ({"ok": True, "structure": {}}, "per-alternative-anchor"),
        ({"ok": False, "unencodable_reason": "timeout"}, "timeout"),
        ({"ok": False, "helper": "node-missing"}, "helper-unavailable"),
    ],
)
def test_ecma_root_search_requires_original_parse_and_root_structure(monkeypatch, gate, reason):
    original = r"^a|b$|"
    calls = []

    def parse(source, flags):
        calls.append((source, flags))
        return gate

    monkeypatch.setattr(ecma, "_run_regexpp", parse)
    result = compile_pattern(original, "", "ecma", "search")
    assert result.unencodable_reason == reason
    assert calls == [(original, "")]


def test_ecma_root_search_cache_preserves_composite_metadata(tmp_path):
    pattern = "^a|b$|"
    stats = {}
    options = {"dialect": "ecma", "cache_dir": str(tmp_path), "cache_stats": stats}
    compiled = compile_pattern(pattern, **options)
    cached = compile_pattern(pattern, **options)
    assert compiled.mirror_exact is True
    assert cached.meta == compiled.meta
    assert cached.mirror.eq(compiled.mirror)
    assert not compile_pattern(pattern, domain="unicode", **options).encodable
    assert not compile_pattern(pattern, call_kind="fullmatch", **options).encodable
    assert stats == {"hits": 1, "misses": 3}
