r"""ECMA parse helper (helpers/ecma/parse.mjs) regression tests — issue #141.

Guard 1: pre-escaped slashes must survive literal construction (the
js/incomplete-sanitization bug: `\/` became `\\/` → "Invalid flag '/'").
Guard 2: the AST walk must terminate (regexpp ASTs are cyclic via
parent/resolved back-edges — the walk stack-overflowed on every pattern).
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest
import z3

from regexproof.compiler import compile_pattern
from regexproof.compiler import ecma as ecma_mod
from regexproof.groundtruth.adapters import ReplayVerdict, replay_batch

HELPER_DIR = Path(__file__).resolve().parents[1] / "helpers" / "ecma"
PARSE = HELPER_DIR / "parse.mjs"
MATCH = HELPER_DIR / "match.mjs"

_HELPER_AVAILABLE = (
    shutil.which("node") is not None and (HELPER_DIR / "node_modules" / "regexpp").is_dir()
)

pytestmark = pytest.mark.skipif(
    not _HELPER_AVAILABLE, reason="node or helpers/ecma deps not installed"
)


def _parse(pattern: str, flags: str = "") -> dict:
    proc = subprocess.run(
        ["node", str(PARSE), pattern, flags],
        capture_output=True,
        text=True,
        shell=False,
        timeout=30,
        check=False,
    )
    raw = (proc.stdout or "").strip()
    assert raw, (
        f"ecma parse helper produced empty stdout (rc={proc.returncode}): "
        f"stderr={proc.stderr!r}"
    )
    data = json.loads(raw)
    assert "ok" in data, data
    # Success path must exit 0; reject paths intentionally exit 1 with JSON.
    if data.get("ok") is True:
        assert proc.returncode == 0, (
            f"ok:true but rc={proc.returncode}: stderr={proc.stderr!r}"
        )
    return data


def _matches(pattern: str, s: str, flags: str = "") -> bool:
    proc = subprocess.run(
        ["node", str(MATCH), pattern, flags],
        input=s,
        capture_output=True,
        text=True,
        shell=False,
        timeout=30,
        check=False,
    )
    return proc.returncode == 0


def test_escaped_slash_pattern_parses():
    r = _parse(r"\/")
    assert r.get("ok") is True
    assert r.get("helper") == "ecma-regexpp"
    assert r.get("ast_type") == "RegExpLiteral"


def test_digit_pattern_parses():
    """Guards the findReject stack-overflow (cyclic AST walk)."""
    r = _parse(r"\d+")
    assert r.get("ok") is True


def test_plain_slash_pattern_parses():
    r = _parse("a/b")
    assert r.get("ok") is True


def test_match_helper_keeps_metacharacter_semantics():
    """Guard: match.mjs must compile argv as a regex, not an escaped literal."""
    assert _matches("a.b", "axb")
    assert not _matches("a.b", "ab")
    assert _matches("a+", "aaa")


def test_escaped_slash_roundtrip_meaning():
    r"""Real-engine replay: `\/` denotes a plain slash; `\\/` denotes backslash+slash."""
    assert _matches(r"\/", "/")
    assert not _matches(r"\/", "a")
    assert _matches(r"\\/", "\\/")
    assert not _matches(r"\\/", "/")
    assert _matches("a/b", "a/b")
    assert not _matches("a/b", "ab")


def test_reject_reasons_intact():
    assert _parse(r"(?=a)b").get("unencodable_reason") == "lookaround"
    assert _parse(r"(a)\1").get("unencodable_reason") == "backref"
    assert _parse("a+", "u").get("unencodable_reason") == "u-flag"
    assert _parse("(").get("unencodable_reason") == "parse-error"


def test_compile_ecma_word_boundary_still_encodes():
    r"""The working gate must not pre-empt the compiler's ASCII edge-\b encode
    (word-boundary wave, #67): \b is handled in the compiler, not the helper."""
    cr = ecma_mod.compile_ecma(r"\bfoo\b", "")
    assert cr.mirror is not None
    cr_mid = ecma_mod.compile_ecma(r"foo\bbar", "")
    assert cr_mid.mirror is None
    assert cr_mid.unencodable_reason == "word-boundary"


@pytest.mark.parametrize(
    ("pattern", "samples"),
    [
        ("tag[0-2]", ["", "tag", "tag1", "prefix-tag2", "tag9", "\x00tag0"]),
        ("(ta)(g|x)", ["ta", "tag", "tax", "prefix-tax", "tag\n", ""]),
        ("^tag$", ["", "tag", "prefix-tag", "tag\n", "tag\x00"]),
    ],
)
def test_has_indices_preserves_boolean_search_membership(pattern, samples):
    result = compile_pattern(pattern, "d", "ecma", "search")
    assert result.flags == "d"
    assert result.mirror_exact is True
    assert result.wrap_kind == "search"
    replayed = replay_batch(pattern, result.flags, "ecma", "search", samples)
    for sample, replay in zip(samples, replayed, strict=True):
        accepted = z3.simplify(z3.InRe(z3.StringVal(sample), result.mirror))
        assert z3.is_true(accepted) or z3.is_false(accepted)
        assert replay.verdict is (
            ReplayVerdict.ACCEPTED if z3.is_true(accepted) else ReplayVerdict.REJECTED
        )


@pytest.mark.parametrize(
    ("pattern", "flags", "call_kind"),
    [
        ("tag", "d", "exec"),
        ("tag", "d", "match"),
        ("tag", "d", "fullmatch"),
        ("tag", "d", "substitution"),
        ("tag", "dd", "search"),
        ("tag", "di", "search"),
        ("tag", "ds", "search"),
        ("tag", "dg", "search"),
        ("tag", "dy", "search"),
        ("tag", "g", "search"),
        ("tag", "y", "search"),
        ("(?:|$)", "d", "exec"),
        ("(?:|$)", "dg", "search"),
    ],
)
def test_has_indices_keeps_results_and_stateful_flags_rejected(pattern, flags, call_kind):
    assert compile_pattern(pattern, flags, "ecma", call_kind).unencodable_reason == "stateful"


def test_has_indices_requires_positive_native_parse(monkeypatch):
    seen = []

    def parse(pattern, flags):
        seen.append((pattern, flags))
        return {}

    monkeypatch.setattr(ecma_mod, "_run_regexpp", parse)
    result = compile_pattern("tag", "d", "ecma", "search")
    assert seen == [("tag", "d")]
    assert result.unencodable_reason == "parse-error"
