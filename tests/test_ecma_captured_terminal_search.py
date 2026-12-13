"""Boolean parity for an i-flag captured delimiter-or-EOF suffix."""

from __future__ import annotations

from itertools import product

import pytest
import z3

from regexproof.compiler import compile_pattern, ecma
from regexproof.groundtruth.adapters import ReplayVerdict, replay_batch


SOURCE = r"\.(png|jpe?g|gif|webp|bmp|ico|avif|svg)([?#/]|$)"


def _accepts(mirror, subject):
    value = z3.simplify(z3.InRe(z3.StringVal(subject), mirror))
    assert z3.is_true(value) or z3.is_false(value)
    return z3.is_true(value)


def test_captured_terminal_search_matches_node_on_ascii():
    result = compile_pattern(SOURCE, "i", "ecma", "search", domain="ascii")
    assert result.mirror_exact is True
    assert result.pattern == SOURCE
    assert result.flags == "i"
    assert result.declared_domain == "ascii"
    assert result.wrap_kind == "search"
    assert not result.leading_caret and not result.trailing_dollar
    assert result.fullmatch_shaped is False

    subjects = ["", *(chr(i) for i in range(128))]
    subjects += ["".join(chars) for n in (2, 3) for chars in product(".png?#/\n", repeat=n)]
    subjects += [
        "x.png", "x.PNG", "x.png?", "x.png?sort=1", "x.png#id", "x.png/path",
        "x.pngx", "x.png\n", "x.png\r", "x.png\x00", "x.svg", "x.jpeg",
    ]
    for subject, replay in zip(
        subjects, replay_batch(SOURCE, "i", "ecma", "search", subjects), strict=True
    ):
        assert _accepts(result.mirror, subject) is (
            replay.verdict is ReplayVerdict.ACCEPTED
        ), repr(subject)


@pytest.mark.parametrize("mutation", ["drop-delimiter", "drop-end"])
def test_captured_terminal_mutations(mutation):
    original = compile_pattern(SOURCE, "i", "ecma", "search")
    body = r"\.(png|jpe?g|gif|webp|bmp|ico|avif|svg)"
    direct = compile_pattern(body + r"[?#/]", "i", "ecma", "search")
    ended = compile_pattern(body + "$", "i", "ecma", "search")
    assert original.mirror_exact is direct.mirror_exact is ended.mirror_exact is True
    subject = "x.png?sort=1" if mutation == "drop-delimiter" else "x.png"
    real = replay_batch(SOURCE, "i", "ecma", "search", [subject])[0]
    assert real.verdict is ReplayVerdict.ACCEPTED
    assert _accepts(original.mirror, subject)
    changed = ended.mirror if mutation == "drop-delimiter" else direct.mirror
    assert not _accepts(changed, subject)


@pytest.mark.parametrize(
    ("source", "flags", "kind", "domain"),
    [
        (SOURCE, "", "search", "ascii"),
        (SOURCE, "m", "search", "ascii"),
        (SOURCE, "i", "match", "ascii"),
        (SOURCE, "i", "exec", "ascii"),
        (SOURCE, "i", "substitution", "ascii"),
        (SOURCE, "i", "search", "unicode"),
        (SOURCE + "x", "i", "search", "ascii"),
        (r"\.png([?]|$|#)", "i", "search", "ascii"),
        (r"\.png([?#/]|x$)", "i", "search", "ascii"),
    ],
)
def test_captured_terminal_other_profiles_remain_conservative(source, flags, kind, domain):
    assert not compile_pattern(source, flags, "ecma", kind, domain=domain).encodable


@pytest.mark.parametrize(
    ("gate", "reason"),
    [
        ({}, "per-alternative-anchor"),
        ({"ok": True, "structure": {}}, "per-alternative-anchor"),
        ({"ok": False, "unencodable_reason": "timeout"}, "timeout"),
        ({"ok": False, "helper": "node-missing"}, "helper-unavailable"),
    ],
)
def test_captured_terminal_requires_native_parse(monkeypatch, gate, reason):
    calls = []

    def parse(source, flags):
        calls.append((source, flags))
        return gate

    monkeypatch.setattr(ecma, "_run_regexpp", parse)
    assert compile_pattern(SOURCE, "i", "ecma", "search").unencodable_reason == reason
    assert calls[0] == (SOURCE, "i")


def test_captured_terminal_cache_preserves_metadata(tmp_path):
    stats = {}
    options = {"dialect": "ecma", "cache_dir": str(tmp_path), "cache_stats": stats}
    compiled = compile_pattern(SOURCE, "i", **options)
    cached = compile_pattern(SOURCE, "i", **options)
    assert compiled.mirror_exact is True
    assert cached.meta == compiled.meta
    assert cached.mirror.eq(compiled.mirror)
    assert not compile_pattern(SOURCE, "i", domain="unicode", **options).encodable
    assert stats == {"hits": 1, "misses": 2}
