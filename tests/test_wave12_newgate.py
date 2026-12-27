"""Wave 12 (#581): regexproof newgate cookie-cutter."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

from regexproof.cli import main as dispatcher_main
from regexproof.fuzz.adapters import reject_shell_subprocess_usage
from regexproof.newgate.cli import main as newgate_main
from regexproof.newgate.mirror_expr import mirror_to_py
from regexproof.newgate.scaffold import default_slug, family_ident

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "regexproof" / "newgate"


def _write_validator(src: Path, pattern: str) -> None:
    src.write_text(
        f"import re\n\ndef validate(value):\n    return re.fullmatch({pattern!r}, value)\n",
        encoding="utf-8",
    )


def test_docs_are_consumer_adoption_not_a_third_funnel():
    newgate = (ROOT / "docs" / "NEWGATE.md").read_text(encoding="utf-8")
    pipeline = (ROOT / "docs" / "PIPELINE.md").read_text(encoding="utf-8")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "docs/NEWGATE.md" in readme
    assert "regexproof.newgate" in readme
    assert "NEWGATE.md" in pipeline
    assert "mine → rank → probe → gate → wave" in pipeline
    assert "not a substitute" in pipeline.lower() or "not a third" in pipeline.lower()
    assert "consumer" in newgate.lower()
    assert "PIPELINE.md" in newgate
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert "regexproof.cli:main" in pyproject


def test_help_exits_zero():
    assert newgate_main(["--help"]) == 0
    assert newgate_main([]) == 0
    assert dispatcher_main(["--help"]) == 0
    assert dispatcher_main(["newgate", "--help"]) == 0


def test_dispatcher_rejects_unknown_command(capsys):
    assert dispatcher_main(["batch"]) == 2
    assert "unknown command" in capsys.readouterr().err


def test_missing_file_fails_closed():
    with pytest.raises(SystemExit, match="not a file"):
        newgate_main(["/no/such/validators.py", r"^[a-z]+$"])


def test_empty_pattern_fails_closed(tmp_path: Path):
    src = tmp_path / "validators.py"
    _write_validator(src, '^[a-z]+$')
    with pytest.raises(SystemExit, match="empty pattern"):
        newgate_main([str(src), ""])


def test_unencodable_pattern_fails_closed(tmp_path: Path):
    src = tmp_path / "validators.py"
    src.write_text("pat = r'(?<=x)y'\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="not encodable"):
        newgate_main(["--out", str(tmp_path / "out"), str(src), r"(?<=x)y"])


def test_non_py_re_dialect_fails_closed(tmp_path: Path):
    src = tmp_path / "validators.py"
    src.write_text("pat = r'[a-z]+'\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="py_re"):
        newgate_main(
            ["--dialect", "ecma", "--out", str(tmp_path / "out"), str(src), r"[a-z]+"]
        )


def test_file_colon_pattern_split(tmp_path: Path):
    src = tmp_path / "validators.py"
    _write_validator(src, '^[a-z0-9._-]+$')
    out = tmp_path / "gate"
    token = f"{src}:^[a-z0-9._-]+$"
    assert newgate_main(["--out", str(out), "--fuzz-runs", "1", token]) == 0
    assert (out / "gate.py").is_file()
    text = (out / "gate.py").read_text(encoding="utf-8")
    assert "py_re" in text
    assert "mutation_guard" in text
    assert "ALPHABET_CHARS" in text
    assert "InRe(s, ALPHABET)" in text
    assert '"provenance": "agent_derived"' in text
    assert "do not relabel agent-authored guarantees as ``human``" in text
    assert "shell=True" not in text
    assert (out / "fuzz.py").is_file()
    assert (out / "ci.yml").is_file()
    ci = (out / "ci.yml").read_text(encoding="utf-8")
    assert "regexproof-src" in ci
    assert "REGEXPROOF_ROOT" in ci
    assert "lucas-albers-lz4/regexproof" in ci
    assert "github.workspace" in ci
    assert "ref:" in ci
    assert "pip install" in ci and "-e ./regexproof-src" in ci
    readme = (out / "README.md").read_text(encoding="utf-8")
    assert "follow the host repository's contract-adoption policy" in readme
    assert "standing adoption record in `docs/CONTRACTS.md`" in readme
    assert "change that to `human`" not in readme
    fuzz = (out / "fuzz.py").read_text(encoding="utf-8")
    assert "differential-fuzz.py" in fuzz
    assert "shell=False" in fuzz
    assert "shell=True" not in fuzz.replace("shell=False", "")


def test_out_path_drives_ci_workdir(tmp_path: Path):
    src = tmp_path / "validators.py"
    _write_validator(src, '^[a-z]+$')
    # Absolute --out: CI stub falls back to gates/<slug>.
    out_abs = tmp_path / "gates" / "username"
    assert (
        newgate_main(
            [
                "--out",
                str(out_abs),
                "--slug",
                "username",
                "--fuzz-runs",
                "1",
                str(src),
                r"^[a-z]+$",
            ]
        )
        == 0
    )
    ci = (out_abs / "ci.yml").read_text(encoding="utf-8")
    assert "working-directory: gates/username" in ci
    assert "name: regexproof-gate-username" in ci
    assert "ref:" in ci


def test_relative_out_matches_ci_workdir(tmp_path: Path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    src = Path("validators.py")
    _write_validator(src, '^[a-z]+$')
    assert (
        newgate_main(
            [
                "--out",
                "gates/username",
                "--slug",
                "username",
                "--fuzz-runs",
                "1",
                str(src),
                r"^[a-z]+$",
            ]
        )
        == 0
    )
    ci = Path("gates/username/ci.yml").read_text(encoding="utf-8")
    assert "working-directory: gates/username" in ci
    assert "name: regexproof-gate-username" in ci


def test_bad_slug_fails_closed(tmp_path: Path):
    src = tmp_path / "validators.py"
    _write_validator(src, '[a-z]+')
    with pytest.raises(SystemExit, match="--slug"):
        newgate_main(
            [
                "--slug",
                "bad slug!",
                "--out",
                str(tmp_path / "out"),
                str(src),
                r"[a-z]+",
            ]
        )


def test_exhaust_ge_max_len_fails_closed(tmp_path: Path):
    src = tmp_path / "validators.py"
    _write_validator(src, '[a-z]+')
    with pytest.raises(SystemExit, match="exhaust-max-len"):
        newgate_main(
            [
                "--out",
                str(tmp_path / "out"),
                "--exhaust-max-len",
                "8",
                "--fuzz-max-len",
                "8",
                str(src),
                r"[a-z]+",
            ]
        )


def test_wide_range_fails_closed(tmp_path: Path):
    src = tmp_path / "validators.py"
    # [\x01-\x81] spans 129 code points with single-char Z3 bounds.
    src.write_text("WIDE = r'^[\\x01-\\x81]+$'\n", encoding="utf-8")
    with pytest.raises(SystemExit, match=r"spans|false UNSAT"):
        newgate_main(
            [
                "--out",
                str(tmp_path / "out"),
                "--fuzz-runs",
                "1",
                str(src),
                r"^[\x01-\x81]+$",
            ]
        )


def test_newline_in_charset_not_false_unsat(tmp_path: Path):
    """Charset that admits ``\\n`` must not emit excludes-newline UNSAT."""
    src = tmp_path / "validators.py"
    _write_validator(src, '^[\\n;]+$')
    out = tmp_path / "out"
    assert (
        newgate_main(
            [
                "--out",
                str(out),
                "--fuzz-runs",
                "1",
                "--chars",
                "\n;",
                str(src),
                r"^[\n;]+$",
            ]
        )
        == 0
    )
    text = (out / "gate.py").read_text(encoding="utf-8")
    assert "excludes-newline" not in text


def test_no_forbidden_outside_alphabet_fails_closed():
    from regexproof.newgate.scaffold import pick_forbidden

    alphabet = set(";\x00 |`$\x7f")
    with pytest.raises(SystemExit, match="nothing to prove"):
        pick_forbidden(alphabet, "\x00;")


def test_inexact_mirror_fails_closed(tmp_path: Path):
    src = tmp_path / "validators.py"
    src.write_text(r"WORD = r'^\w+$'" + "\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="mirror_exact"):
        newgate_main(
            [
                "--out",
                str(tmp_path / "out"),
                "--fuzz-runs",
                "1",
                str(src),
                r"^\w+$",
            ]
        )


def test_mutation_sentinel_outside_star_alphabet(tmp_path: Path):
    src = tmp_path / "validators.py"
    _write_validator(src, '^[a-z*]+$')
    out = tmp_path / "out"
    assert newgate_main(["--out", str(out), "--fuzz-runs", "1", str(src), r"^[a-z*]+$"]) == 0
    text = (out / "gate.py").read_text(encoding="utf-8")
    assert "MUTATION_CH" in text
    assert "MUTATION_CH = '*'" not in text


def test_min_length_quantifier_uses_alphabet_not_full_mirror(tmp_path: Path):
    """`{{8,}}` must not vacuous-pass via InRe(full_mirror) ∧ Length==1."""
    src = tmp_path / "validators.py"
    _write_validator(src, '^[0-9]{8,}$')
    out = tmp_path / "gate"
    rc = newgate_main(
        [
            "--out",
            str(out),
            "--fuzz-runs",
            "1",
            "--chars",
            ";",
            str(src),
            r"^[0-9]{8,}$",
        ]
    )
    assert rc == 0
    gate = out / "gate.py"
    text = gate.read_text(encoding="utf-8")
    assert "ALPHABET_CHARS" in text
    assert "InRe(s, MIRROR)" not in text
    proc = subprocess.run(
        [
            sys.executable,
            str(gate),
            "--all",
            "--require-ground-truth",
            "--require-domain",
            "--fail-on-property-failure",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "UNSAT" in proc.stdout


def test_no_singleton_alphabet_fails_closed(tmp_path: Path):
    src = tmp_path / "validators.py"
    src.write_text("EMPTY = r'(?:)'\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="singleton char alphabet"):
        newgate_main(
            ["--out", str(tmp_path / "out"), "--fuzz-runs", "1", str(src), r"(?:)"]
        )


def test_refuse_overwrite_without_force(tmp_path: Path):
    src = tmp_path / "validators.py"
    _write_validator(src, '[a-z]+')
    out = tmp_path / "gate"
    args = ["--out", str(out), "--fuzz-runs", "1", str(src), r"[a-z]+"]
    assert newgate_main(args) == 0
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        newgate_main(args)
    assert newgate_main([*args, "--force"]) == 0


def test_no_shell_true_in_newgate_package():
    violations = reject_shell_subprocess_usage([PKG])
    assert violations == [], "\n".join(violations)


def test_slug_and_family_are_stable():
    path = Path("app/validators.py")
    slug = default_slug(path, r"^[a-z]+$")
    assert slug.startswith("validators_")
    fam = family_ident(slug)
    assert fam.startswith("NG_")
    assert fam.replace("_", "").isalnum()


def test_mirror_to_py_roundtrip_charset():
    from regexproof.compiler import compile_pattern
    import z3

    compiled = compile_pattern(
        r"^[a-z0-9._-]+$", flags="", dialect="py_re", call_kind="fullmatch"
    )
    assert compiled.encodable and compiled.mirror is not None
    expr = mirror_to_py(compiled.mirror)
    ns = {
        "Concat": z3.Concat,
        "Union": z3.Union,
        "Range": z3.Range,
        "Re": z3.Re,
        "Star": z3.Star,
        "Plus": z3.Plus,
        "Loop": z3.Loop,
    }
    rebuilt = eval(expr, {"__builtins__": {}}, ns)
    assert isinstance(rebuilt, z3.ReRef)


def test_scaffold_gate_passes_harness(tmp_path: Path):
    src = tmp_path / "validators.py"
    _write_validator(src, '^[a-z0-9._-]+$')
    out = tmp_path / "gates" / "username"
    rc = newgate_main(
        [
            "--out",
            str(out),
            "--fuzz-runs",
            "1",
            "--exhaust-max-len",
            "1",
            "--fuzz-max-len",
            "3",
            "--mutations",
            ";",
            "--chars",
            " ;|",
            str(src),
            r"^[a-z0-9._-]+$",
        ]
    )
    assert rc == 0
    gate = out / "gate.py"
    proc = subprocess.run(
        [
            sys.executable,
            str(gate),
            "--all",
            "--require-ground-truth",
            "--require-domain",
            "--fail-on-property-failure",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "UNSAT" in proc.stdout
    cov = subprocess.run(
        [sys.executable, str(gate), "--check-mutation-coverage"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )
    assert cov.returncode == 0, cov.stderr
    fuzz = subprocess.run(
        [sys.executable, str(out / "fuzz.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
        timeout=90,
        env={**os.environ, "REGEXPROOF_ROOT": str(ROOT)},
    )
    assert fuzz.returncode == 0, fuzz.stdout + fuzz.stderr


def test_module_entry_help():
    proc = subprocess.run(
        [sys.executable, "-m", "regexproof.newgate", "--help"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
        timeout=20,
    )
    assert proc.returncode == 0, proc.stderr
    assert "FILE PATTERN" in proc.stdout
    probe = subprocess.run(
        [sys.executable, "-m", "regexproof.probe", "--help"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
        timeout=20,
    )
    assert probe.returncode == 0, probe.stderr


def test_newgate_runner_exit_2_on_disagreement(monkeypatch):
    """Scaffolded gate CLI hard-fails on D15 disagreement (§10 exit 2)."""
    from regexproof.harness import core
    from regexproof.newgate import runner

    def fake_run(names, *, require_gt=False, as_json=False):
        return [
            {
                "name": names[0] if names else "x",
                "ok": True,
                "not_proven": False,
                "disagreement": True,
            }
        ]

    monkeypatch.setattr(runner, "run_named_properties", fake_run)
    monkeypatch.setattr(runner, "check_mutation_coverage", lambda: 0)
    monkeypatch.setattr(runner, "check_domain_coverage", lambda require=False: 0)
    monkeypatch.setattr(runner, "check_contract_coverage", lambda require=False: 0)
    monkeypatch.setattr(runner, "validate_registry", lambda: ([], 0))
    core.REGISTRY["NG_fixture"] = {
        "expect_unsat": True,
        "kind": "property",
        "family": "NG_fixture",
    }
    try:
        assert runner.main(["NG_fixture"]) == 2
    finally:
        core.REGISTRY.pop("NG_fixture", None)


def test_scaffolded_gate_registry_only_ng_properties(tmp_path: Path):
    """After REGISTRY.clear(), a generated gate must not keep built-in suites."""
    src = tmp_path / "validators.py"
    _write_validator(src, '^[a-z0-9._-]+$')
    out = tmp_path / "gate"
    assert (
        newgate_main(
            ["--out", str(out), "--fuzz-runs", "1", "--chars", ";", str(src), r"^[a-z0-9._-]+$"]
        )
        == 0
    )
    gate = out / "gate.py"
    text = gate.read_text(encoding="utf-8")
    assert "REGISTRY.clear()" in text
    # Import order: prop then clear (harness/__init__ side effect).
    prop_idx = text.index("from regexproof.harness.core import REGISTRY, prop")
    clear_idx = text.index("REGISTRY.clear()")
    assert prop_idx < clear_idx
    # Load gate in a subprocess so REGISTRY isolation is real.
    probe = subprocess.run(
        [
            sys.executable,
            "-c",
            (
                "import runpy, sys;\n"
                f"sys.path.insert(0, {str(out)!r});\n"
                "ns = runpy.run_path('gate.py');\n"
                "from regexproof.harness.core import REGISTRY;\n"
                "names = sorted(REGISTRY);\n"
                "bad = [n for n in names if not n.startswith('NG_') "
                "and 'mutated' not in n.lower()];\n"
                # Mutation guards keep family prefix; allow NG_* only.
                "bad = [n for n in names if not n.startswith('NG_')];\n"
                "print('NAMES', ','.join(names));\n"
                "sys.exit(1 if bad else 0)\n"
            ),
        ],
        cwd=out,
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )
    assert probe.returncode == 0, probe.stdout + probe.stderr
    assert "NAMES NG_" in probe.stdout
    assert "P1-" not in probe.stdout


@pytest.mark.parametrize(
    ("edit", "reason"),
    [
        ("", "reviewed function is missing"),
        ("duplicate", "binding is ambiguous"),
        ("pattern", "pattern changed"),
        ("flags", "flags changed"),
        ("call kind", "call kind changed"),
        ("dynamic pattern", "expected a literal string pattern"),
        ("dynamic flags", "flags must be zero or known re flag constants"),
        ("shadowed re", "no rebinding of re"),
        ("deleted file", "could not read Python source"),
    ],
)
def test_source_drift_fails_before_reporting_properties(tmp_path, edit, reason):
    src = tmp_path / "validators.py"
    pattern = "^[a-z]+$"
    _write_validator(src, pattern)
    original = src.read_text()
    out = tmp_path / "gates" / "validator"
    assert newgate_main(["--out", str(out), str(src), pattern]) == 0
    gate = out / "gate.py"
    generated = gate.read_bytes()
    changed = {
        "": "import re\n",
        "duplicate": original + original.removeprefix("import re\n"),
        "pattern": original.replace("a-z", "a-z0-9"),
        "flags": original.replace("value)", "value, flags=re.ASCII)"),
        "call kind": original.replace("fullmatch", "search"),
        "dynamic pattern": original.replace(repr(pattern), "PATTERN"),
        "dynamic flags": original.replace("value)", "value, flags=FLAGS)"),
        "shadowed re": original.replace("validate(value)", "validate(value, re)"),
        "deleted file": None,
    }[edit]
    if changed is None:
        src.unlink()
    else:
        src.write_text(changed)
    result = subprocess.run(
        [sys.executable, str(gate), "--all", "--json"],
        cwd=out,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 1
    assert result.stdout == ""
    assert "source alignment unverified" in result.stderr
    assert reason in result.stderr
    assert gate.read_bytes() == generated


def test_source_drift_unchanged_site_survives_relocation_and_formatting(tmp_path):
    src = tmp_path / "validators.py"
    pattern = "^[a-z]+$"
    original = (
        "import re\n"
        "def label(value):\n"
        "    return re.fullmatch(r'^[a-z]+$', value, re.A | re.S) is not None\n"
    )
    src.write_text(original)
    out = tmp_path / "gates" / "label"
    assert newgate_main(["--flags", "as", "--out", str(out), str(src), pattern]) == 0
    src.write_text(
        "# unrelated edit\n" + original.replace("re.A | re.S", "flags=re.DOTALL | re.ASCII")
        + "\nraise RuntimeError('consumer code must never run')\n"
    )
    relocated = tmp_path.parent / f"{tmp_path.name}-relocated"
    tmp_path.rename(relocated)
    gate = relocated / "gates" / "label" / "gate.py"
    result = subprocess.run(
        [sys.executable, str(gate), "--all", "--fail-on-property-failure"],
        cwd=relocated,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stderr
    assert "10/10 passed" in result.stdout


@pytest.mark.parametrize("form", ["dynamic", "ambiguous"])
def test_source_drift_unverified_at_scaffold_time(tmp_path, form):
    src = tmp_path / "validators.py"
    pattern = "^[a-z]+$"
    _write_validator(src, pattern)
    original = src.read_text()
    if form == "dynamic":
        src.write_text(original.replace(repr(pattern), "PATTERN"))
        reason = "expected a literal string pattern"
    else:
        src.write_text(original + original.removeprefix("import re\n").replace("validate", "other"))
        reason = "multiple functions match"
    out = tmp_path / "gate"
    with pytest.raises(SystemExit, match=f"source alignment unverified.*{reason}"):
        newgate_main(["--out", str(out), str(src), pattern])
    assert not out.exists()
