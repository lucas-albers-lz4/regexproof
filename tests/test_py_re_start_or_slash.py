"""Narrow Python start-or-slash path search membership."""

from __future__ import annotations

import re
from itertools import product

import pytest
import z3

from regexproof.compiler import compile_pattern


SOURCES = (
    r"(^|/)foo$",
    r"(^|/)foo/bar$",
    r"(^|/)\.env\.local$",
    r"(^|/)é$",
    r"(^|/)a$",
    r"(^|/)ab$",
)


@pytest.mark.parametrize("source", SOURCES)
def test_native_unicode_search_parity(source):
    result = compile_pattern(source, dialect="py_re", call_kind="search")
    assert result.mirror_exact is True
    assert result.declared_domain == "unicode"
    assert result.pattern == source and result.flags == ""
    assert result.leading_caret is False and result.trailing_dollar is True
    assert result.wrap_kind == "search" and result.fullmatch_shaped is False
    subjects = ["", *(chr(code) for code in range(128))]
    subjects += ["".join(chars) for size in (2, 3)
                 for chars in product("ab/f.\n\r\u2028\x00é𝄞", repeat=size)]
    subjects += ["x/foo", "x/foo\n", "/foo\n", "foo\n", "x\rfoo", "x\u2028foo"]
    for subject in subjects:
        observed = z3.simplify(z3.InRe(z3.StringVal(subject), result.mirror))
        assert z3.is_true(observed) or z3.is_false(observed)
        assert z3.is_true(observed) == (re.search(source, subject) is not None)


def test_slash_and_final_lf_branches_are_active():
    source = r"(^|/)foo$"
    result = compile_pattern(source, dialect="py_re", call_kind="search")
    assert result.mirror_exact is True
    assert z3.is_true(z3.simplify(z3.InRe(z3.StringVal("x/foo\n"), result.mirror)))
    assert re.search(source, "x/foo\n") is not None
    assert re.search(r"^foo$", "x/foo\n") is None  # slash-arm mutation
    assert re.search(r"(^|/)foo\Z", "x/foo\n") is None  # strict-end mutation


def test_original_source_has_native_parse_authority():
    result = compile_pattern(r"(^|/)a{2,1}$", dialect="py_re", call_kind="search")
    assert result.encodable is False
    assert result.unencodable_reason.startswith("parse-error:")


@pytest.mark.parametrize(
    "source,flags,call_kind",
    [
        (r"(^|/)foo$", "i", "search"),
        (r"(^|/)foo$", "m", "search"),
        (r"(^|/)foo$", "", "match"),
        (r"(^|/)foo$", "", "substitution"),
        (r"(^|/)(foo)$", "", "search"),
        (r"(^|/)(?:foo)$", "", "search"),
        (r"(^|/)foo|bar$", "", "search"),
        (r"(^|/)foo^bar$", "", "search"),
        (r"(^|/)foo$bar$", "", "search"),
        (r"(^|/)foo\Z$", "", "search"),
        (r"(^|/)\Afoo$", "", "search"),
        (r"(^|/)foo.$", "", "search"),
        (r"(^|/)\w$", "", "search"),
    ],
)
def test_other_profiles_remain_conservative(source, flags, call_kind):
    result = compile_pattern(source, flags, "py_re", call_kind)
    assert result.mirror_exact is not True


def test_cache_isolation_and_metadata(tmp_path):
    source = r"(^|/)foo$"
    first = compile_pattern(source, dialect="py_re", cache_dir=str(tmp_path))
    hit = compile_pattern(source, dialect="py_re", cache_dir=str(tmp_path))
    other = compile_pattern(source, "i", "py_re", cache_dir=str(tmp_path))
    assert first.mirror_exact is hit.mirror_exact is True
    assert first.meta == hit.meta
    assert first.declared_domain == hit.declared_domain == "unicode"
    assert other.mirror_exact is not True
