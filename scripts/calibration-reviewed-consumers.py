#!/usr/bin/env python3
"""Measure reviewed Python consumers alongside the frozen declaration labels."""

from __future__ import annotations

import argparse
import ast
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import tokenize

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from regexproof.compiler import compile_pattern, compiler_source_fingerprint  # noqa: E402
from regexproof.mine.calibration import (  # noqa: E402
    CalibrationError,
    _dogfood_module,
    _git_head,
    _records_for_family,
    _scan_family,
    _strict_load,
    dumps,
    validate_artifact,
)


def binding_name(node: ast.AST) -> str | None:
    if isinstance(node, ast.Name) and not isinstance(node.ctx, ast.Load):
        return node.id
    if isinstance(node, ast.arg):
        return node.arg
    if isinstance(node, ast.alias):
        return node.asname or node.name.split(".")[0]
    if isinstance(
        node,
        (
            ast.FunctionDef,
            ast.AsyncFunctionDef,
            ast.ClassDef,
            ast.ExceptHandler,
            ast.MatchAs,
            ast.MatchStar,
        ),
    ):
        return node.name
    if isinstance(node, ast.MatchMapping):
        return node.rest
    return None


_DIRECT_FLAGS = {
    "I": "i", "IGNORECASE": "i", "M": "m", "MULTILINE": "m",
    "S": "s", "DOTALL": "s", "X": "x", "VERBOSE": "x",
    "A": "a", "ASCII": "a",
}


def direct_flags(node: ast.AST) -> str:
    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
        if node.value.id == "re" and node.attr in _DIRECT_FLAGS:
            return _DIRECT_FLAGS[node.attr]
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
        return "".join(sorted(set(direct_flags(node.left) + direct_flags(node.right))))
    raise CalibrationError("unresolved declaration flags")


def checked_calls(
    source: ast.Module, line: int, consumer_lines: list[int], kind: str,
    *, expected_flags: str | None = None, expected_column: int | None = None,
    expected_pattern: str | None = None,
) -> str:
    declarations = [
        node
        for node in source.body
        if isinstance(node, ast.Assign)
        and len(node.targets) == 1
        and isinstance(node.targets[0], ast.Name)
        and isinstance(node.value, ast.Call)
        and node.value.lineno == line
        and isinstance(node.value.func, ast.Attribute)
        and node.value.func.attr == "compile"
        and isinstance(node.value.func.value, ast.Name)
        and node.value.func.value.id == "re"
    ]
    if len(declarations) != 1:
        raise CalibrationError(f"line {line}: expected one module-level re.compile assignment")
    declaration = declarations[0].value
    pattern_node = declaration.args[0] if declaration.args else None
    if (
        (expected_column is not None and declaration.col_offset != expected_column)
        or (expected_pattern is not None and (
            not isinstance(pattern_node, ast.Constant)
            or not isinstance(pattern_node.value, str)
            or pattern_node.value != expected_pattern
        ))
    ):
        raise CalibrationError("assigned compile call differs from frozen inventory")
    flag_nodes = declaration.args[1:] + [
        kw.value for kw in declaration.keywords if kw.arg == "flags"
    ]
    if len(flag_nodes) > 1 or any(kw.arg is None for kw in declaration.keywords):
        raise CalibrationError("ambiguous declaration flags")
    flags = direct_flags(flag_nodes[0]) if flag_nodes else ""
    if expected_flags is not None and flags != expected_flags:
        raise CalibrationError("declaration flags differ from frozen inventory")
    target = declarations[0].targets[0]
    nodes = list(ast.walk(source))
    if any(
        isinstance(node, ast.Attribute)
        and isinstance(node.value, ast.Name)
        and node.value.id == "re"
        and node.attr == "compile"
        and isinstance(node.ctx, (ast.Store, ast.Del))
        for node in nodes
    ):
        raise CalibrationError("re.compile is modified in the source file")
    if any(
        isinstance(node, ast.ImportFrom) and any(alias.name == "*" for alias in node.names)
        for node in nodes
    ):
        raise CalibrationError("wildcard import may replace a reviewed binding")
    native_imports = [
        alias
        for node in source.body
        if isinstance(node, ast.Import)
        for alias in node.names
        if alias.name == "re" and alias.asname in (None, "re") and node.lineno < line
    ]
    if len(native_imports) != 1 or any(
        binding_name(node) == "re" and node is not native_imports[0] for node in nodes
    ):
        raise CalibrationError("expected a unique module-level binding from import re")
    if any(binding_name(node) == target.id and node is not target for node in nodes):
        raise CalibrationError(f"{target.id}: another binding appears in the source file")
    for consumer in consumer_lines:
        calls = [
            node
            for node in nodes
            if isinstance(node, ast.Call)
            and node.lineno == consumer
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == kind
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id == target.id
        ]
        if len(calls) != 1:
            raise CalibrationError(f"line {consumer}: expected one direct {target.id}.{kind} call")
        if len(calls[0].args) != 1 or calls[0].keywords or isinstance(calls[0].args[0], ast.Starred):
            raise CalibrationError(f"line {consumer}: expected one whole-input argument")
    return target.id


def read_reviews(path: Path) -> dict[str, list[dict]]:
    rows = _strict_load(path)
    if not isinstance(rows, list) or not rows:
        raise CalibrationError("expected a nonempty list of reviewed declarations")
    groups = defaultdict(list)
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or any(
            not isinstance(row.get(key), str) or not row[key]
            for key in ("repo_id", "pin", "file", "inventory_call_kind", "verified_call_kind")
        ):
            raise CalibrationError("invalid reviewed declaration identity")
        if (
            type(row.get("inventory_index")) is not int
            or row["inventory_index"] < 0
            or type(row.get("declaration_line")) is not int
            or row["declaration_line"] < 1
            or not isinstance(row.get("reviewed_consumer_lines"), list)
            or not row["reviewed_consumer_lines"]
            or not all(type(line) is int and line > 0 for line in row["reviewed_consumer_lines"])
            or len(set(row["reviewed_consumer_lines"])) != len(row["reviewed_consumer_lines"])
            or row["verified_call_kind"] != "fullmatch"
        ):
            raise CalibrationError("invalid reviewed fullmatch measurement request")
        key = (row["repo_id"], row["inventory_index"])
        if key in seen:
            raise CalibrationError(f"duplicate reviewed declaration: {key}")
        seen.add(key)
        groups[row["repo_id"]].append(row)
    return groups


def measure(inventory: Path, checkouts: Path, reviews: Path) -> dict:
    artifact = validate_artifact(_strict_load(inventory))
    if artifact["failures"] or len(artifact["observations"]) != len(artifact["cohort"]["repos"]):
        raise CalibrationError("the frozen inventory must be complete")
    groups = read_reviews(reviews)
    dogfood = _dogfood_module()
    results = []
    for frozen in artifact["observations"]:
        repo_id = frozen["repo_id"]
        rows = groups.pop(repo_id, [])
        if not rows:
            continue
        if frozen["dialect_family"] != "py_re":
            raise CalibrationError(f"{repo_id}: reviewed consumer is outside the Python stratum")
        checkout = checkouts / repo_id.replace("/", "--")
        if _git_head(checkout) != frozen["pin"] or subprocess.check_output(
            ["git", "status", "--porcelain", "--untracked-files=all"], cwd=checkout, timeout=30
        ):
            raise CalibrationError(f"{repo_id}: checkout must be clean and at its frozen pin")
        scan = _scan_family(dogfood, frozen, checkout)
        records = _records_for_family(frozen, scan.records)
        identities = [list(dogfood._ident_of(row, canon_pat=True)) for row in records]
        if scan.oversized_files or identities != frozen["canonical_ids"]:
            raise CalibrationError(
                f"{repo_id}: ordered identities differ from the frozen inventory"
            )
        parsed = {}
        for row in sorted(rows, key=lambda item: item["inventory_index"]):
            index = row["inventory_index"]
            if row["pin"] != frozen["pin"] or index >= len(records):
                raise CalibrationError(f"{repo_id}: stale reviewed declaration {index}")
            record = records[index]
            if (
                record["file"] != row["file"]
                or record["line"] != row["declaration_line"]
                or record["call_kind"] != row["inventory_call_kind"]
                or record.get("unencodable_reason")
            ):
                raise CalibrationError(
                    f"{repo_id}: reviewed declaration {index} does not match inventory"
                )
            filename = record["file"]
            if filename not in parsed:
                with tokenize.open(checkout / filename) as source:
                    parsed[filename] = ast.parse(source.read(), filename=filename)
            kind = row["verified_call_kind"]
            binding = checked_calls(
                parsed[filename], record["line"], row["reviewed_consumer_lines"], kind,
                expected_flags=record.get("flags") or "",
                expected_column=record["column"],
                expected_pattern=record["pattern"],
            )
            outcome = {}
            for label, operation in (("inventory", record["call_kind"]), ("reviewed", kind)):
                result = compile_pattern(
                    record["pattern"], record.get("flags") or "", "py_re", operation
                )
                if result.unencodable_reason in {
                    "timeout",
                    "helper-unavailable",
                    "z3-exception",
                    "value-error",
                }:
                    raise CalibrationError(
                        f"{repo_id}: {label} compiler failed at declaration {index}"
                    )
                outcome[label] = (
                    ("exact" if result.mirror_exact is True else "inexact")
                    if result.encodable
                    else "rejected"
                )
            results.append(
                {
                    **{
                        key: row[key]
                        for key in (
                            "repo_id",
                            "pin",
                            "inventory_index",
                            "file",
                            "declaration_line",
                            "inventory_call_kind",
                            "verified_call_kind",
                            "reviewed_consumer_lines",
                        )
                    },
                    "binding": binding,
                    "outcomes": outcome,
                }
            )
    if groups:
        raise CalibrationError(
            f"review refers to repositories outside the frozen inventory: {sorted(groups)}"
        )
    return {
        "schema_version": "1",
        "cohort_id": artifact["cohort_id"],
        "manifest_digest": artifact["manifest_digest"],
        "inventory_sha256": sha256(inventory.read_bytes()).hexdigest(),
        "reviews_sha256": sha256(reviews.read_bytes()).hexdigest(),
        "compiler_fingerprint": compiler_source_fingerprint(),
        "python_version": sys.version.split()[0],
        "declarations": len(results),
        "reviewed_calls": sum(len(row["reviewed_consumer_lines"]) for row in results),
        "inventory_outcomes": dict(Counter(row["outcomes"]["inventory"] for row in results)),
        "reviewed_outcomes": dict(Counter(row["outcomes"]["reviewed"] for row in results)),
        "results": results,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("--checkout-root", required=True, type=Path)
    parser.add_argument("--reviews", required=True, type=Path)
    args = parser.parse_args()
    try:
        print(dumps(measure(args.inventory, args.checkout_root, args.reviews)), end="")
    except (CalibrationError, OSError, SyntaxError, subprocess.SubprocessError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()
