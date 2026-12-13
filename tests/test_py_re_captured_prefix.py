"""Unicode Boolean search for a captured literal terminal body."""

from __future__ import annotations

import re
from itertools import product

import pytest
import z3

from regexproof.compiler import compile_pattern


SOURCES = (
    r"(^|_)(id|uuid|guid|key|pk|sk)$",
    r"(^|/)id_(rsa|dsa|ecdsa|ed25519)$",
    r"(^|/)id_(rsa|dsa|ecdsa|ed25519)\.pub$",
    r"(^|/)(foo)$",
    r"(^|_)(a|)$",
)


@pytest.mark.parametrize("source", SOURCES)
def test_original_source_unicode_parity(source):
    result = compile_pattern(source, "", "py_re", "search")
    assert result.mirror_exact is True
    assert result.declared_domain == "unicode"
    assert result.pattern == source and result.flags == ""
    assert result.leading_caret is False and result.trailing_dollar is True
    assert result.wrap_kind == "search" and result.fullmatch_shaped is False
    subjects = ["", *(chr(code) for code in range(128))]
    subjects += ["".join(chars) for size in (2, 3)
                 for chars in product("_/idrsakp.\n\r\x00é𝄞", repeat=size)]
    subjects += [
        "id", "x_id", "é_id", "x_id\n", "x/id_rsa", "é/id_rsa.pub",
        "x/id_rsa.pub\n", "x/id_rsa\r", "x/id_rsa\x00",
    ]
    for subject in subjects:
        observed = z3.simplify(z3.InRe(z3.StringVal(subject), result.mirror))
        assert z3.is_true(observed) or z3.is_false(observed)
        assert z3.is_true(observed) == (re.search(source, subject) is not None)


def test_delimiter_and_python_dollar_mutations_are_active():
    source = SOURCES[1]
    result = compile_pattern(source, "", "py_re", "search")
    subject = "x/id_rsa\n"
    assert z3.is_true(z3.simplify(z3.InRe(z3.StringVal(subject), result.mirror)))
    assert re.search(source, subject) is not None
    assert re.search(r"^id_(rsa|dsa|ecdsa|ed25519)$", subject) is None
    assert re.search(r"(^|/)id_(rsa|dsa|ecdsa|ed25519)\Z", subject) is None


@pytest.mark.parametrize(
    "source,flags,call_kind",
    [
        (SOURCES[0], "i", "search"),
        (SOURCES[0], "m", "search"),
        (SOURCES[0], "", "match"),
        (SOURCES[0], "", "findall"),
        (SOURCES[0], "", "substitution"),
        (r"(^|-)(id|key)$", "", "search"),
        (r"(^|_)(id|^key)$", "", "search"),
        (r"(^|_)(id|key\Z)$", "", "search"),
        (r"(^|_)(id|k.y)$", "", "search"),
        (r"(^|_)(id|\w)$", "", "search"),
        (r"(^|_)(id|key)+$", "", "search"),
        (r"(^|_)(id|key)(?=x)$", "", "search"),
    ],
)
def test_other_profiles_stay_conservative(source, flags, call_kind):
    result = compile_pattern(source, flags, "py_re", call_kind)
    assert result.mirror_exact is not True


def test_native_parse_authority_and_cache_isolation(tmp_path):
    malformed = compile_pattern(r"(^|_)(id|key){2,1}$", "", "py_re", "search")
    assert malformed.encodable is False
    assert malformed.unencodable_reason.startswith("parse-error:")
    source = SOURCES[0]
    first = compile_pattern(source, "", "py_re", "search", cache_dir=str(tmp_path))
    hit = compile_pattern(source, "", "py_re", "search", cache_dir=str(tmp_path))
    other = compile_pattern(source, "i", "py_re", "search", cache_dir=str(tmp_path))
    assert first.mirror_exact is hit.mirror_exact is True
    assert first.meta == hit.meta
    assert first.declared_domain == hit.declared_domain == "unicode"
    assert other.mirror_exact is not True
