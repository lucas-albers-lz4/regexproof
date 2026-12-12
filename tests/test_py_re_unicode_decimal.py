"""CPython parity for positive Unicode decimal atoms in genuine fullmatches."""

from __future__ import annotations

import re
import sys

import pytest
import z3

import regexproof.compiler as compiler
from regexproof.compiler.fold import python_fold_closure


def test_unicode_decimal_character_language_matches_cpython():
    cr = compiler.compile_pattern(r"\d", dialect="py_re", call_kind="fullmatch")
    assert cr.mirror_exact is True
    assert cr.meta["unicode_decimal_alphabet_max"] == 0x2FFFF

    alphabet = "".join(map(chr, range(sys.maxunicode + 1)))
    ranges = []
    for digit in re.finditer(r"\d", alphabet):
        code = digit.start()
        if ranges and ranges[-1][1] + 1 == code:
            ranges[-1][1] = code
        else:
            ranges.append([code, code])
    assert ranges and ranges[-1][1] <= cr.meta["unicode_decimal_alphabet_max"]

    char = z3.String("decimal_char")
    code = z3.StrToCode(char)
    expected = z3.Or(*[z3.And(code >= low, code <= high) for low, high in ranges])
    solver = z3.Solver()
    solver.set(timeout=10000)
    solver.add(z3.Xor(z3.InRe(char, cr.mirror), expected))
    assert solver.check() == z3.unsat


@pytest.mark.parametrize(
    ("pattern", "samples"),
    [
        (r"(\d{2})-[\dX]", ["\u0662\u0663-\U0001d7dc", "01-X", "1-X", "12-\u2165", "12-\u00b2"]),
        (
            r"(?:\d\s|\d{2})",
            ["\U00011068\u3000", "\u0966\u096d", "\u0660\x1c", "\u2165\u3000", "\x00"],
        ),
    ],
)
def test_unicode_decimal_fullmatch_composition_parity(pattern, samples):
    cr = compiler.compile_pattern(pattern, dialect="py_re", call_kind="fullmatch")
    assert cr.mirror_exact is True
    for sample in samples:
        observed = z3.simplify(z3.InRe(z3.StringVal(sample), cr.mirror))
        assert z3.is_true(observed) or z3.is_false(observed)
        assert z3.is_true(observed) == bool(re.fullmatch(pattern, sample))


@pytest.mark.parametrize("call_kind", ["search", "match"])
@pytest.mark.parametrize(("start", "end"), [(r"^", "$"), (r"\A", r"\Z")])
def test_top_level_anchored_unicode_decimal_matches_cpython(call_kind, start, end):
    pattern = start + r"[\dX]{1,2}" + end
    native = getattr(re, call_kind)
    cr = compiler.compile_pattern(pattern, "", "py_re", call_kind)
    assert cr.mirror_exact is True
    assert cr.leading_caret is True and cr.trailing_dollar is True
    assert cr.meta["unicode_decimal_alphabet_max"] == 0x2FFFF
    for sample in (
        "",
        "X",
        "3",
        "\u0661",
        "\U0001d7dc\u096d",
        "X\n",
        "3\n",
        "3\n\n",
        "3\r\n",
        "\x003",
        "\n3",
        "33x",
        "333",
    ):
        observed = z3.simplify(z3.InRe(z3.StringVal(sample), cr.mirror))
        assert z3.is_true(observed) or z3.is_false(observed)
        assert z3.is_true(observed) == bool(native(pattern, sample))


@pytest.mark.parametrize(
    ("pattern", "flags", "call_kind"),
    [
        (r"\d", "", "search"),
        (r"^\d", "", "search"),
        (r"\d$", "", "search"),
        (r"\d$", "", "match"),
        (r"^\d$", "", "exec"),
        (r"^\d$", "", "substitution"),
        (r"^\d.$", "", "search"),
        (r"^\d[^x-z]$", "", "search"),
        (r"^\d\U00030000$", "", "search"),
        (r"^\d", "i", "search"),
        (r"\d", "", "match"),
        (r"\d", "", "substitution"),
        (r"\d", "", "exec"),
        (r"\d(?:x|$)", "", "search"),
        (r"\d(?:x|$)", "", "fullmatch"),
        (r"\d.", "", "fullmatch"),
        (r"\d[^x-z]", "", "fullmatch"),
        (r"\d\w", "", "fullmatch"),
        (r"\d(?a:x)", "", "fullmatch"),
        (r"\d\u00e9", "i", "fullmatch"),
        (r"\dI", "i", "fullmatch"),
        (r"\d[A-Z]", "i", "fullmatch"),
        (r"\d\U00030000", "", "fullmatch"),
        (r"\d[\U0002FFFF-\U00030000]", "", "fullmatch"),
    ],
)
def test_unicode_decimal_composites_outside_exact_scope(pattern, flags, call_kind):
    cr = compiler.compile_pattern(pattern, flags, "py_re", call_kind)
    assert cr.mirror_exact is False
    assert "unicode-decimal" in cr.meta["inexact_reasons"]
    assert "unicode_decimal_alphabet_max" not in cr.meta


@pytest.mark.parametrize(
    "pattern",
    [
        r"\d{4}-\d{2}-\d{2}[T ]\d{1,2}:\d{2}(?::\d{2}(?:\.\d{1,6})?)?(?:Z|[+-]\d{2}:?\d{2})?",
        r"(?P<hour>0?[1-9]|1[0-2])(?::(?P<minute>[0-5]\d))?\s*(?P<period>a\.?m\.?|p\.?m\.?)",
    ],
)
def test_openmed_ignorecase_decimal_fullmatches(pattern):
    cr = compiler.compile_pattern(pattern, "i", "py_re", "fullmatch")
    assert cr.mirror_exact is True
    samples = (
        "2024-12-09T10:30Z", "\U00000662\U00000660\U00000662\U00000664-\U00000661\U00000662-\U00000660\U00000669t\U00000661\U00000660:\U00000663\U00000660z",
        "\U0001d7da\U0001d7d8\U0001d7da\U0001d7dc-\U0001d7d9\U0001d7da-\U0001d7d8\U0001d7e1T\U0001d7d9\U0001d7d8:\U0001d7db\U0001d7d8Z", "2024-12-09T10:30Zx",
        "9:30 AM", "\U00000669:\U00000663\U00000660 am", "\U0001d7e1:\U0001d7db\U0001d7d8 p.m.", "9:30 A.M.x",
    )
    for sample in samples:
        observed = z3.simplify(z3.InRe(z3.StringVal(sample), cr.mirror))
        assert z3.is_true(observed) or z3.is_false(observed)
        assert z3.is_true(observed) == bool(re.fullmatch(pattern, sample, re.IGNORECASE))


def test_ignorecase_decimal_ascii_gate_against_native_cpython():
    alphabet = "".join(map(chr, range(sys.maxunicode + 1)))
    for char in map(chr, range(128)):
        native = {match.group() for match in re.finditer(re.escape(char), alphabet, re.IGNORECASE)}
        if char.lower() in "iks":
            assert native != python_fold_closure(char)
        else:
            assert native == python_fold_closure(char)


def test_unicode_decimal_cache_key_includes_python_engine(tmp_path, monkeypatch):
    kwargs = {"dialect": "py_re", "call_kind": "fullmatch", "cache_dir": tmp_path}
    original_stats = {}
    original = compiler.compile_pattern(r"\d", cache_stats=original_stats, **kwargs)
    assert original.mirror_exact is True
    assert original_stats == {"misses": 1}

    hit_stats = {}
    cached = compiler.compile_pattern(r"\d", cache_stats=hit_stats, **kwargs)
    assert hit_stats == {"hits": 1}
    assert cached.meta == original.meta

    monkeypatch.setattr(compiler, "python_re_engine_version", lambda: "cpython-3.13/ucd-test")
    changed_stats = {}
    changed = compiler.compile_pattern(r"\d", cache_stats=changed_stats, **kwargs)
    assert changed.mirror_exact is True
    assert changed_stats == {"misses": 1}


@pytest.mark.parametrize("pattern", [r"\d$", r"^\d$", r"\A\d\Z", r"^\d"])
def test_explicit_outer_anchors_preserve_decimal_fullmatch(pattern):
    result = compiler.compile_pattern(pattern, "", "py_re", "fullmatch")
    assert result.mirror_exact is True
    for sample in ("2", "٢", "\U0001d7da", "2\n", "٢\n", "x2", "", "22"):
        membership = z3.simplify(z3.InRe(z3.StringVal(sample), result.mirror))
        assert z3.is_true(membership) or z3.is_false(membership)
        assert z3.is_true(membership) == bool(re.fullmatch(pattern, sample))
