"""Native parity for Go's narrow start-or-delimiter search lowering."""

from __future__ import annotations

import pytest
import z3

from regexproof.compiler import compile_pattern
from regexproof.compiler import re2
from regexproof.compiler.pcre_strip import strip_language_transparent
from regexproof.groundtruth.adapters import ReplayVerdict, replay_batch


@pytest.mark.parametrize(
    ("pattern", "delimiter", "word"),
    [
        (r"(?:^|:)tag$", ":", "tag"),
        (r"(?:^|,)[a-c]{1,2}$", ",", "ac"),
        (r"(?:^|;)[^;\n]+[01]$", ";", "ba0"),
        (r"(?:^|\|)[xy][0-2]$", "|", "x0"),
        (r"(?:^|:)[a]+?$", ":", "aa"),
    ],
)
def test_go_prefix_alternative_matches_native_search(pattern, delimiter, word):
    result = compile_pattern(pattern, "", "re2", "search", domain="ascii")
    assert result.declared_domain == "ascii"
    assert result.mirror_exact is True
    assert result.leading_caret is False
    assert result.trailing_dollar is True
    assert result.fullmatch_shaped is False
    assert result.wrap_kind == "search"

    decorated = f"prefix{delimiter}{word}"
    samples = [
        "", "prefix", word, decorated, decorated + "\n",
        "\x00\n" + decorated, f"{delimiter}{word}", "\n",
    ]
    native = replay_batch(pattern, "", "re2", "search", samples)
    for sample, replay in zip(samples, native):
        member = z3.simplify(z3.InRe(z3.StringVal(sample), result.mirror))
        assert z3.is_true(member) or z3.is_false(member)
        assert replay.verdict is (
            ReplayVerdict.ACCEPTED if z3.is_true(member) else ReplayVerdict.REJECTED
        ), repr(sample)


@pytest.mark.parametrize(
    ("pattern", "flags", "dialect", "call_kind", "domain"),
    [
        (r"^a|b$", "", "re2", "search", "ascii"),
        (r"(?:^|:)tag", "", "re2", "search", "ascii"),
        (r"(?:^|:)ta(?:g|b)$", "", "re2", "search", "ascii"),
        (r"(?:^|:)tag\v$", "", "re2", "search", "ascii"),
        (r"(?:^|:)tag[[:alpha:]]$", "", "re2", "search", "ascii"),
        (r"(?:^|:)tag$", "i", "re2", "search", "ascii"),
        (r"(?:^|:)tag$", "m", "re2", "search", "ascii"),
        (r"(?:^|:)tag$", "", "re2", "search", "unicode"),
        (r"(?:^|:)tag$", "", "re2", "fullmatch", "ascii"),
        (r"(?:^|:)tag$", "", "ecma", "search", "ascii"),
    ],
)
def test_go_prefix_alternative_preserves_out_of_scope_rejections(
    pattern, flags, dialect, call_kind, domain
):
    result = compile_pattern(pattern, flags, dialect, call_kind, domain=domain)
    assert not result.encodable


def test_go_prefix_alternative_requires_original_native_parse(monkeypatch):
    pattern = r"(?:^|:)[a]+?$"
    stripped = strip_language_transparent(pattern)
    assert stripped != pattern
    seen = []

    def parse(candidate):
        seen.append(candidate)
        if candidate == stripped:
            return {"ok": True}
        return {"ok": False, "error": "native parse rejected original"}

    monkeypatch.setattr(re2, "parse_with_helper", parse)
    result = compile_pattern(pattern, "", "re2", "search", domain="ascii")
    assert result.unencodable_reason == "parse-error"
    assert seen == [stripped, pattern]
