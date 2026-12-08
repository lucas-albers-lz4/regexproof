"""Replay the exact pinned IBAN separator-removal call on synthetic text."""

import ast
import random
import re
import subprocess
import sys
from pathlib import Path

PIN = "353c81a6ef996b4b52eff555560efd2ac86922bf"
SOURCE = "openmed/core/anonymizer/providers/clinical_ids.py"


def separator_args(checkout):
    source = subprocess.check_output(
        ["git", "-C", checkout, "show", f"{PIN}:{SOURCE}"], text=True, timeout=30
    )
    validators = [
        node
        for node in ast.parse(source).body
        if isinstance(node, ast.FunctionDef) and node.name == "validate_iban"
    ]
    expected = ast.parse(r'cleaned = re.sub(r"[\s-]", "", iban_text).upper()').body[0]
    if len(validators) != 1:
        raise ValueError("Expected one pinned IBAN validator")
    assignments = [
        statement for statement in validators[0].body if ast.dump(statement) == ast.dump(expected)
    ]
    if len(assignments) != 1:
        raise ValueError("Pinned IBAN separator removal differs from the reviewed call")
    substitution = assignments[0].value.func.value
    return tuple(ast.literal_eval(arg) for arg in substitution.args[:2])


def main(checkout):
    pattern, replacement = separator_args(checkout)
    alphabet = "".join(map(chr, range(0x10000)))
    population = alphabet + "A4-\t\u2003" * 5000
    rng = random.Random(20261207)
    samples = ["", alphabet, alphabet[::-1]]
    samples.extend("".join(rng.choices(population, k=96)) for _ in range(1000))
    for sample in samples:
        expected = "".join(char for char in sample if not char.isspace() and char != "-")
        if re.sub(pattern, replacement, sample) != expected:
            raise AssertionError("Pinned IBAN separator projection differs from the oracle")
    print(f"Passed {len(samples)} source comparisons covering every BMP code point.")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
