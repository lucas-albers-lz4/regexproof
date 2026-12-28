"""Static Boolean-use provenance and native multiline search membership."""

from __future__ import annotations

import re

import pytest
import z3

from regexproof.compiler import compile_pattern
from regexproof.extractors.python_ast import extract_python


@pytest.mark.parametrize(
    "source,expected",
    [
        ('P = re.compile(r"^a", re.M)\nif P.search(s): pass', True),
        ('P = re.compile(r"^a", re.M)\nx = bool(P.search(s))', True),
        ('P = re.compile(r"^a", re.M)\nx = P.search(s).group(0)', False),
        ('P = re.compile(r"^a", re.M)\nx = P.search(s)', False),
        ('P = re.compile(r"^a", re.M)\nx = P', False),
        ('P = re.compile(r"^a", re.M | other)\nif P.search(s): pass', False),
        ('P = re.compile(r"^a", re.M)\nP = other\nif P.search(s): pass', False),
        ('P = re.compile(r"^a", re.M)\nif P.search(s): pass\nx = P.findall(s)', False),
        ('P = re.compile(r"^a", re.M)\nif P.search: pass', False),
        ('P = re.compile(r"^a", re.M)\nif P.search(s): pass\nif P.search(t): pass', True),
        ('bool = lambda x: False\nP = re.compile(r"^a", re.M)\nx = bool(P.search(s))', False),
        ('PS: list = [re.compile(r"^a", re.M), re.compile(r"^b", re.M)]\n'
         'x = any(p.search(s) for p in PS)', True),
        ('PS = [re.compile(r"^a", re.M)]\nx = [p.search(s) for p in PS]', False),
        ('PS = [re.compile(r"^a", re.M)]\nx = any(p.findall(s) for p in PS)', False),
        ('any = lambda xs: False\nPS = [re.compile(r"^a", re.M)]\n'
         'x = any(p.search(s) for p in PS)', False),
    ],
)
def test_boolean_use_tag_is_fail_closed(source, expected):
    records = extract_python('import re\n' + source, repo="fixture/test", file="fixture.py")
    assert records
    assert all((rec.get("consumer_use") == "boolean_search") is expected for rec in records)
    if expected:
        assert all(rec["consumer_sites"] for rec in records)


def test_mixed_flag_list_tags_only_literal_multiline_members():
    source = ('import re\nPS = [re.compile(r"^a", re.M), '
              're.compile(r"^b", re.I)]\n'
              'x = any(p.search(s) for p in PS)')
    records = extract_python(source, repo="fixture/test", file="fixture.py")
    assert [rec.get("consumer_use") for rec in records] == ["boolean_search", None]


@pytest.mark.parametrize(
    "source,expected",
    [
        ('import re\nx = bool(re.search(r"^a", text, re.M))', True),
        ('import re\nx = bool(re.search(r"^a", text, re.MULTILINE))', True),
        ('import re\nx = re.search(r"^a", text, re.M)', False),
        ('import re\nx = re.search(r"^a", text, re.M).group(0)', False),
        ('import re\nx = bool(re.search(r"^a", text, re.M | re.I))', False),
        ('import re\nx = bool(re.search(pattern, text, re.M))', False),
        ('import re\nx = bool(re.search(r"^a", text, flags=re.M))', False),
        ('import re\nbool = lambda x: x\nx = bool(re.search(r"^a", text, re.M))', False),
        ('import re\ndef f(re): return bool(re.search(r"^a", text, re.M))', False),
        ('import re as regex\nx = bool(re.search(r"^a", text, re.M))', False),
        ('import re\nfrom other import re\nx = bool(re.search(r"^a", text, re.M))', False),
        ('import re\ndef bool(x): return x\nx = bool(re.search(r"^a", text, re.M))', False),
        ('import re\ndef re(): pass\nx = bool(re.search(r"^a", text, re.M))', False),
        ('import re\nfrom other import *\nx = bool(re.search(r"^a", text, re.M))', False),
        ('import re\nre.search = custom\nx = bool(re.search(r"^a", text, re.M))', False),
        ('import re\ntry: pass\nexcept Exception as re: '\
         'x = bool(re.search(r"^a", text, re.M))', False),
        ('import re\ntry: pass\nexcept Exception as bool: '\
         'x = bool(re.search(r"^a", text, re.M))', False),
        ('import re\nmatch value:\n case re: '\
         'x = bool(re.search(r"^a", text, re.M))', False),
    ],
)
def test_direct_boolean_search_tag_is_fail_closed(source, expected):
    records = extract_python(source, repo="fixture/test", file="fixture.py")
    assert len(records) == 1
    assert (records[0].get("consumer_use") == "boolean_search") is expected
    if expected:
        assert records[0]["consumer_sites"] == [
            {"line": records[0]["line"], "column": records[0]["column"]}
        ]


@pytest.mark.parametrize(
    "source,subjects",
    [
        (r"^BREAKING(?: CHANGE|-CHANGE):",
         ("", "BREAKING CHANGE:", "x\nBREAKING-CHANGE:", "x\rBREAKING-CHANGE:")),
        (r"^-\s*(def |class )[A-Za-z]",
         ("- def A", "x\n- class B", "x\r- class B", "x\n-\tdef é")),
        (r"^\s*(Args|Returns?|Raises?|Yields?|Attributes?|Examples?|Note|Notes|Todo)\s*:",
         ("Args:", "x\nReturns:", "x\rReturns:", "x\n\nNote:")),
        (r"^\s*([A-Z][A-Za-z ]+)[ \t]*\n[ \t]*[-=]+",
         ("Parameters\n----", "x\nParameters\n----", "x\rParameters\n----")),
    ],
)
def test_scoped_mirror_matches_native(source, subjects):
    result = compile_pattern(source, "m", "py_re", "search", boolean_search_use=True)
    assert result.mirror_exact is True and result.declared_domain == "unicode"
    assert result.wrap_kind == "search" and result.fullmatch_shaped is False
    native = re.compile(source, re.M)
    for subject in subjects:
        observed = z3.simplify(z3.InRe(z3.StringVal(subject), result.mirror))
        assert z3.is_true(observed) == (native.search(subject) is not None)


def test_boolean_use_gate_and_cache_isolation(tmp_path):
    source = r"^BREAKING(?: CHANGE|-CHANGE):"
    rejected = compile_pattern(source, "m", "py_re", "search", cache_dir=str(tmp_path))
    first = compile_pattern(
        source, "m", "py_re", "search", boolean_search_use=True, cache_dir=str(tmp_path)
    )
    second = compile_pattern(
        source, "m", "py_re", "search", boolean_search_use=True, cache_dir=str(tmp_path)
    )
    rejected_again = compile_pattern(source, "m", "py_re", "search", cache_dir=str(tmp_path))
    assert rejected.unencodable_reason == rejected_again.unencodable_reason == "m-flag"
    assert first.mirror_exact is second.mirror_exact is True
    assert first.meta == second.meta


@pytest.mark.parametrize(
    "source,flags,call_kind",
    [
        (r"^a$", "m", "search"),
        (r"^a|^b", "m", "search"),
        (r"a", "m", "search"),
        (r"^a", "im", "search"),
        (r"^a", "m", "match"),
        (r"(?m)^a", "", "search"),
        (r"^a(?=b)", "m", "search"),
    ],
)
def test_other_profiles_remain_rejected(source, flags, call_kind):
    result = compile_pattern(source, flags, "py_re", call_kind, boolean_search_use=True)
    assert result.mirror_exact is not True
