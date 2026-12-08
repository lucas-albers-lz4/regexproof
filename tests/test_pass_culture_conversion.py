"""Bind the reviewed phone normalizer and its Node evidence to the model."""

import json
from pathlib import Path

from regexproof.harness.pass_culture import PATTERN, PIN, SOURCE, SPACE_RANGES

ROOT = Path(__file__).resolve().parents[1]


def test_phone_normalizer_matches_pinned_inventory_and_replayed_alphabet():
    generated = ROOT / "properties" / "generated"
    corpus = "pass-culture-pass-culture-main"
    gate = json.loads((generated / f"{corpus}_gate_decision.json").read_text())
    assert gate["corpus_pin"] == PIN
    inventory_path = generated / f"{corpus}-inventory.ndjson"
    rows = [
        row
        for row in map(json.loads, inventory_path.read_text().splitlines())
        if row["site"].startswith(f"batch/corpora/{corpus}/rules/{SOURCE}:14:")
    ]
    assert [(row["pattern"], row["flags"]) for row in rows] == [(PATTERN, "g")]

    evidence = ROOT / "sweep" / "pass-culture-conversion" / "replay.json"
    replay = json.loads(evidence.read_text())
    assert replay["pin"] == PIN
    assert replay["node"] == "24.8.0"
    assert replay["code_units"] == 0x10000
    assert replay["result"] == "pass"
    whitespace = {code for lo, hi in SPACE_RANGES for code in range(lo, hi + 1)}
    assert replay["removed_code_units"] == sorted(whitespace | {ord("."), ord("-")})
