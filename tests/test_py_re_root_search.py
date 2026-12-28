"""Source-level Python root arms with exact Unicode search membership."""

from __future__ import annotations

import re
from itertools import product

import pytest
import z3

from regexproof.compiler import compile_pattern


SOURCES = (
    r"^[a-z0-9_][a-z0-9_.-]*[a-z0-9_]$|^[a-z0-9_]$",
    r"^[A-Za-z0-9_][A-Za-z0-9_.-]*[A-Za-z0-9_]$|^[A-Za-z0-9_]$",
    r"^[a-z0-9][a-z0-9-]*[a-z0-9]$|^[a-z0-9]$",
    r"^[a-z0-9][a-z0-9-_.]*[a-z0-9]$|^[a-z0-9]$",
)


@pytest.mark.parametrize("source", SOURCES)
def test_root_arms_match_cpython_over_unicode(source):
    result = compile_pattern(source, dialect="py_re", call_kind="search")
    assert result.mirror_exact is True
    assert result.declared_domain == "unicode"
    assert result.pattern == source and result.flags == ""
    assert result.leading_caret is True and result.trailing_dollar is True
    assert result.wrap_kind == "search" and result.fullmatch_shaped is False
    subjects = ["", *(chr(code) for code in range(128))]
    subjects += ["".join(chars) for size in (2, 3)
                 for chars in product("aZ_-.\n\r\x00é𝄞", repeat=size)]
    for subject in subjects:
        observed = z3.simplify(z3.InRe(z3.StringVal(subject), result.mirror))
        assert z3.is_true(observed) or z3.is_false(observed)
        assert z3.is_true(observed) == (re.search(source, subject) is not None)


def test_each_arm_keeps_its_own_start_edge():
    source = r"^a$|^b$"
    result = compile_pattern(source, dialect="py_re", call_kind="search")
    assert result.mirror_exact is True
    assert z3.is_false(z3.simplify(z3.InRe(z3.StringVal("xb"), result.mirror)))
    assert re.search(source, "xb") is None
    assert re.search(source.replace("|^", "|"), "xb") is not None


def test_original_source_has_native_parse_authority():
    result = compile_pattern(r"^a{2,1}$|^b$", dialect="py_re", call_kind="search")
    assert result.encodable is False
    assert result.unencodable_reason.startswith("parse-error:")


@pytest.mark.parametrize(
    "source,flags,call_kind",
    [
        (r"^a$|^b$", "i", "search"),
        (r"^a$|^b$", "", "match"),
        (r"^a$|^b$", "", "substitution"),
        (r"^(a)$|^b$", "", "search"),
        (r"^a$|^(?:b)$", "", "search"),
        (r"^a$|^b$|^c$", "", "search"),
        (r"^a$|^\w$", "", "search"),
        (r"^a$|^b.$", "", "search"),
    ],
)
def test_outside_narrow_profile_stays_conservative(source, flags, call_kind):
    result = compile_pattern(source, flags, "py_re", call_kind)
    assert result.mirror_exact is not True


def test_cache_isolation_and_metadata(tmp_path):
    source = r"^a$|^b$"
    first = compile_pattern(source, dialect="py_re", cache_dir=str(tmp_path))
    hit = compile_pattern(source, dialect="py_re", cache_dir=str(tmp_path))
    other = compile_pattern(source, "i", "py_re", cache_dir=str(tmp_path))
    assert first.mirror_exact is hit.mirror_exact is True
    assert first.meta == hit.meta
    assert first.declared_domain == hit.declared_domain == "unicode"
    assert other.mirror_exact is not True
