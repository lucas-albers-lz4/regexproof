"""Replay the pinned, dependency-free normalization function on synthetic text."""

import ast
import random
import re
import subprocess
import sys
from pathlib import Path

PIN = "353c81a6ef996b4b52eff555560efd2ac86922bf"
SOURCE = "openmed/core/anonymizer/providers/clinical_ids.py"
checkout = Path(sys.argv[1])
# Read the committed blob even if the operator's checkout has local changes.
source = subprocess.check_output(["git", "-C", checkout, "show", f"{PIN}:{SOURCE}"], text=True)
tree = ast.parse(source)
expected = ast.parse(
    'def _digits_only(text: str) -> str:\n    return re.sub(r"[^0-9]", "", text)'
).body[0]
functions = [node for node in tree.body if getattr(node, "name", "") == "_digits_only"]
if len(functions) != 1 or ast.dump(functions[0]) != ast.dump(expected):
    raise ValueError("Pinned normalization function differs from the reviewed implementation")
namespace = {"re": re}
exec(compile(ast.Module(body=functions, type_ignores=[]), SOURCE, "exec"), namespace)
normalize = namespace["_digits_only"]
alphabet = "".join(map(chr, range(65536)))
rng = random.Random(20261207)
samples = ["", alphabet, alphabet[::-1]]
samples.extend("".join(rng.choices(alphabet + "0123456789" * 5000, k=64)) for _ in range(1000))
for sample in samples:
    if normalize(sample) != "".join(c for c in sample if "0" <= c <= "9"):
        raise AssertionError("Checksum input differs from its digit projection")
print(f"Passed {len(samples)} source comparisons covering every BMP code point.")
