"""Review measurements must bind a declaration to a real direct call."""

import ast
import importlib.util
from pathlib import Path

import pytest

script = Path(__file__).resolve().parents[1] / "scripts/calibration-reviewed-consumers.py"
spec = importlib.util.spec_from_file_location("calibration_reviewed_consumers", script)
assert spec and spec.loader
review = importlib.util.module_from_spec(spec)
spec.loader.exec_module(review)


def test_checks_bound_fullmatch_call():
    source = ast.parse("import re\nRULE = re.compile(r'\\d')\nRULE.fullmatch(text)")
    assert review.checked_calls(
        source, 2, [3], "fullmatch", expected_column=7, expected_pattern=r"\d"
    ) == "RULE"


def test_rejects_inner_compile_inventory_record():
    source = ast.parse(
        "import re\nRULE = re.compile(re.compile(r'\\d').pattern + 'X')\n"
        "RULE.fullmatch(text)"
    )
    inner = source.body[1].value.args[0].left.value
    with pytest.raises(review.CalibrationError, match="differs from frozen inventory"):
        review.checked_calls(
            source, 2, [3], "fullmatch", expected_column=inner.col_offset,
            expected_pattern=r"\d",
        )


def test_rejects_inventory_pattern_mismatch_at_assigned_call():
    source = ast.parse("import re\nRULE = re.compile(r'\\d')\nRULE.fullmatch(text)")
    with pytest.raises(review.CalibrationError, match="differs from frozen inventory"):
        review.checked_calls(
            source, 2, [3], "fullmatch", expected_column=7, expected_pattern=r"\w",
        )


@pytest.mark.parametrize(
    ("tail", "reason"),
    [
        ("OTHER.fullmatch(text)", "expected one direct"),
        ("RULE.search(text)", "expected one direct"),
        ("RULE = custom\nRULE.fullmatch(text)", "another binding"),
        ("def check(RULE):\n    RULE.fullmatch(text)", "another binding"),
    ],
)
def test_rejects_unrelated_or_shadowed_call(tail, reason):
    source = ast.parse("import re\nRULE = re.compile(r'\\d')\n" + tail)
    with pytest.raises(review.CalibrationError, match=reason):
        review.checked_calls(source, 2, [len(source.body) + (tail.count("\n") > 0)], "fullmatch")


def test_rejects_rebound_regex_module():
    source = ast.parse("import re\nre = custom\nRULE = re.compile(r'\\d')\nRULE.fullmatch(text)")
    with pytest.raises(review.CalibrationError, match="unique module-level binding"):
        review.checked_calls(source, 3, [4], "fullmatch")


def test_rejects_wildcard_import_that_may_rebind_rule():
    source = ast.parse(
        "import re\nRULE = re.compile(r'\\d')\nfrom overrides import *\nRULE.fullmatch(text)"
    )
    with pytest.raises(review.CalibrationError, match="wildcard import"):
        review.checked_calls(source, 2, [4], "fullmatch")


def test_rejects_nested_wildcard_import_that_may_rebind_rule():
    source = ast.parse(
        "import re\nRULE = re.compile(r'\\d')\nif enabled:\n    from overrides import *\nRULE.fullmatch(text)"
    )
    with pytest.raises(review.CalibrationError, match="wildcard import"):
        review.checked_calls(source, 2, [5], "fullmatch")


@pytest.mark.parametrize("write", ["re.compile = replacement", "del re.compile"])
def test_rejects_native_compile_write(write):
    source = ast.parse("import re\n" + write + "\nRULE = re.compile(r'\\d$')\nRULE.fullmatch(text)")
    with pytest.raises(review.CalibrationError, match=r"re\.compile is modified"):
        review.checked_calls(source, 3, [4], "fullmatch")


@pytest.mark.parametrize(
    "call",
    ["RULE.fullmatch(text, 1)", "RULE.fullmatch(text, endpos=1)",
     "RULE.fullmatch(*args)", "RULE.fullmatch(text, **kwargs)"],
)
def test_rejects_fullmatch_windows_and_unpacking(call):
    source = ast.parse("import re\nRULE = re.compile(r'\\d$')\n" + call)
    with pytest.raises(review.CalibrationError, match="one whole-input argument"):
        review.checked_calls(source, 2, [3], "fullmatch")


def test_allows_unrelated_explicit_import():
    source = ast.parse(
        "import re\nRULE = re.compile(r'\\d')\nfrom overrides import OTHER\nRULE.fullmatch(text)"
    )
    assert review.checked_calls(source, 2, [4], "fullmatch") == "RULE"


@pytest.mark.parametrize("flags", ["FLAGS", "re.I | FLAGS", "re.UNICODE", "0"])
def test_rejects_unresolved_declaration_flags(flags):
    source = ast.parse(f"import re\nRULE = re.compile(r'\\dX', {flags})\nRULE.fullmatch(text)")
    with pytest.raises(review.CalibrationError, match="unresolved declaration flags"):
        review.checked_calls(source, 2, [3], "fullmatch")


def test_accepts_direct_flags_only_when_frozen_flags_agree():
    source = ast.parse("import re\nRULE = re.compile(r'\\dX', re.I | re.S)\nRULE.fullmatch(text)")
    assert review.checked_calls(source, 2, [3], "fullmatch", expected_flags="is") == "RULE"
    with pytest.raises(review.CalibrationError, match="flags differ"):
        review.checked_calls(source, 2, [3], "fullmatch", expected_flags="")
