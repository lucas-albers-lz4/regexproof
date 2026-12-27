"""Exercise the installed Python gate workflow from a separate consumer tree."""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_python_consumer_gate(tmp_path: Path) -> None:
    source = tmp_path / "validators.py"
    pattern = r"^[a-z0-9._-]+$"
    original = (
        f"import re\n\ndef valid_label(value):\n"
        f"    return re.fullmatch({pattern!r}, value) is not None\n"
    )
    source.write_text(original, encoding="utf-8")

    # Match the generated workflow's working directory and explicit fuzz root.
    # With no PYTHONPATH override, the subprocess uses the package installation.
    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    env["REGEXPROOF_ROOT"] = str(ROOT)

    def run(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, *args],
            cwd=cwd,
            env=env,
            capture_output=True,
            text=True,
            check=False,
            timeout=150,
        )

    out = Path("gates/label")
    generated = run(
        tmp_path,
        "-m", "regexproof.newgate",
        "--slug", "label",
        "--out", out.as_posix(),
        "--fuzz-runs", "12",
        "--exhaust-max-len", "1",
        "--fuzz-max-len", "4",
        source.name, pattern,
    )
    assert generated.returncode == 0, generated.stdout + generated.stderr

    gate_directory = tmp_path / out
    gate_args = (
        "gate.py", "--all", "--require-ground-truth", "--require-domain",
        "--fail-on-property-failure",
    )
    baseline = run(gate_directory, *gate_args)
    assert baseline.returncode == 0, baseline.stdout + baseline.stderr
    assert "10/10 passed" in baseline.stdout

    coverage = run(gate_directory, "gate.py", "--check-mutation-coverage")
    assert coverage.returncode == 0, coverage.stdout + coverage.stderr

    fuzz = run(gate_directory, "fuzz.py")
    assert fuzz.returncode == 0, fuzz.stdout + fuzz.stderr
    assert re.search(r"(?m)^[1-9][0-9]* inputs, 0 mismatches", fuzz.stdout), fuzz.stdout

    source.write_text(original.replace(pattern, r"^[a-z]+$"), encoding="utf-8")
    drift = run(gate_directory, *gate_args)
    assert drift.returncode == 1, drift.stdout + drift.stderr
    assert drift.stdout == ""
    assert "source alignment unverified" in drift.stderr
    assert "pattern changed" in drift.stderr
