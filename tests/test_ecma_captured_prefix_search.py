"""Boolean i-folded search for an exact captured start-or-underscore prefix."""

from __future__ import annotations

from itertools import product

import pytest
import z3

from regexproof.compiler import compile_pattern, ecma
from regexproof.groundtruth.adapters import ReplayVerdict, replay_batch


SOURCES = (r"(^|_)name$", r"(^|_)phone$")


def _accepts(mirror, subject):
    value = z3.simplify(z3.InRe(z3.StringVal(subject), mirror))
    assert z3.is_true(value) or z3.is_false(value)
    return z3.is_true(value)


@pytest.mark.parametrize("source", SOURCES)
def test_original_source_node_ascii_parity(source):
    result = compile_pattern(source, "i", "ecma", "search", domain="ascii")
    assert result.mirror_exact is True
    assert result.pattern == source and result.flags == "i"
    assert result.declared_domain == "ascii"
    assert result.wrap_kind == "search" and result.fullmatch_shaped is False
    assert result.leading_caret is False and result.trailing_dollar is True
    subjects = ["", *(chr(code) for code in range(128))]
    subjects += ["".join(chars) for size in (2, 3)
                 for chars in product("_namephox\n\r\x00", repeat=size)]
    subjects += [
        "name", "NAME", "phone", "PHONE", "x_name", "x_PHONE",
        "x_namex", "x_phone\n", "x_phone\r", "x_phone\x00",
    ]
    for subject, replay in zip(
        subjects, replay_batch(source, "i", "ecma", "search", subjects), strict=True
    ):
        assert _accepts(result.mirror, subject) is (
            replay.verdict is ReplayVerdict.ACCEPTED
        ), repr(subject)


def test_delimiter_and_end_mutations_are_active():
    source = SOURCES[0]
    original = compile_pattern(source, "i", "ecma", "search")
    root = compile_pattern("^name$", "i", "ecma", "search")
    no_end_root = compile_pattern("^name", "i", "ecma", "search")
    no_end_after = compile_pattern("_name", "i", "ecma", "search")
    assert all(x.mirror_exact is True for x in (original, root, no_end_root, no_end_after))
    assert _accepts(original.mirror, "x_name")
    assert not _accepts(root.mirror, "x_name")
    assert _accepts(z3.Union(no_end_root.mirror, no_end_after.mirror), "x_namex")
    assert not _accepts(original.mirror, "x_namex")
    assert replay_batch(source, "i", "ecma", "search", ["x_name", "x_namex"])[0].verdict is ReplayVerdict.ACCEPTED


@pytest.mark.parametrize(
    "source,flags,kind,domain",
    [
        (SOURCES[0], "", "search", "ascii"),
        (SOURCES[0], "m", "search", "ascii"),
        (SOURCES[0], "i", "match", "ascii"),
        (SOURCES[0], "i", "exec", "ascii"),
        (SOURCES[0], "i", "substitution", "ascii"),
        (SOURCES[0], "i", "search", "unicode"),
        (r"(^|-)name$", "i", "search", "ascii"),
        (r"(^|_)na(me)$", "i", "search", "ascii"),
        (r"(^|_)na[mb]e$", "i", "search", "ascii"),
        (r"(^|_)name", "i", "search", "ascii"),
        (r"(^|_)na^me$", "i", "search", "ascii"),
        (r"(^|_)name$tail", "i", "search", "ascii"),
        (r"(?:^|_)name$", "i", "search", "ascii"),
    ],
)
def test_other_profiles_remain_conservative(source, flags, kind, domain):
    assert compile_pattern(source, flags, "ecma", kind, domain=domain).mirror_exact is not True


@pytest.mark.parametrize(
    "gate,reason",
    [
        ({}, "per-alternative-anchor"),
        ({"ok": True, "structure": {}}, "per-alternative-anchor"),
        ({"ok": False, "unencodable_reason": "timeout"}, "timeout"),
        ({"ok": False, "helper": "node-missing"}, "helper-unavailable"),
    ],
)
def test_original_native_parse_is_required(monkeypatch, gate, reason):
    calls = []

    def parse(source, flags):
        calls.append((source, flags))
        return gate

    monkeypatch.setattr(ecma, "_run_regexpp", parse)
    assert compile_pattern(SOURCES[0], "i", "ecma", "search").unencodable_reason == reason
    assert calls == [(SOURCES[0], "i")]


def test_cache_isolation_and_metadata(tmp_path):
    stats = {}
    options = {"dialect": "ecma", "cache_dir": str(tmp_path), "cache_stats": stats}
    first = compile_pattern(SOURCES[0], "i", **options)
    hit = compile_pattern(SOURCES[0], "i", **options)
    other = compile_pattern(SOURCES[0], "i", domain="unicode", **options)
    assert first.mirror_exact is hit.mirror_exact is True
    assert first.meta == hit.meta and hit.mirror.eq(first.mirror)
    assert other.mirror_exact is not True
    assert stats == {"hits": 1, "misses": 2}
