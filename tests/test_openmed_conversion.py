"""Keep the projected token image bound to the admitted CPython source pattern."""

import json
import re
from pathlib import Path

from regexproof.harness.openmed import IBAN_PATTERN, IBAN_SITE, PATTERN, SITE


def _assert_pinned_inventory(site, pattern):
    generated = Path(__file__).resolve().parents[1] / "properties" / "generated"
    gate = json.loads((generated / "openmed_gate_decision.json").read_text())
    source = site.split("@", 1)[1]
    pin, path, line, _ = source.split(":")
    assert gate["corpus_pin"] == pin
    inventory = (generated / "openmed-inventory.ndjson").read_text().splitlines()
    rows = [
        row
        for row in map(json.loads, inventory)
        if row["site"].rsplit(":", 1)[0] == f"batch/corpora/openmed/rules/{path}:{line}"
    ]
    assert [(row["pattern"], row["call_kind"]) for row in rows] == [(pattern, "substitution")]


def test_checksum_normalizer_matches_pinned_inventory_and_native_image():
    _assert_pinned_inventory(SITE, PATTERN)
    bmp = "".join(map(chr, range(65536)))
    assert re.sub(PATTERN, "", bmp) == "0123456789"
    assert re.sub(PATTERN, "", bmp[::-1]) == "9876543210"


def test_iban_separator_normalizer_matches_pinned_inventory_and_native_image():
    _assert_pinned_inventory(IBAN_SITE, IBAN_PATTERN)
    bmp = "".join(map(chr, range(65536)))
    expected = "".join(char for char in bmp if not char.isspace() and char != "-")
    assert re.sub(IBAN_PATTERN, "", bmp) == expected
    assert re.sub(IBAN_PATTERN, "", bmp[::-1]) == expected[::-1]
