"""Read a supported Python regex site without importing consumer code."""

from __future__ import annotations

import ast
from pathlib import Path
from tokenize import open as open_python

_CALL_KINDS = {"fullmatch", "match", "search"}
_FLAG_NAMES = {
    "A": "a", "ASCII": "a",
    "I": "i", "IGNORECASE": "i",
    "M": "m", "MULTILINE": "m",
    "S": "s", "DOTALL": "s",
    "U": "u", "UNICODE": "u",
    "X": "x", "VERBOSE": "x",
    "NOFLAG": "",
}


def _re_attribute(node: ast.AST) -> str | None:
    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
        if node.value.id == "re":
            return node.attr
    return None


def _flags(node: ast.AST | None) -> set[str]:
    if node is None or (isinstance(node, ast.Constant) and type(node.value) is int and node.value == 0):
        return set()
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
        return _flags(node.left) | _flags(node.right)
    flag = _FLAG_NAMES.get(_re_attribute(node))
    if flag is None:
        raise ValueError("flags must be zero or known re flag constants joined with |")
    return set(flag)


def _binds_name(node: ast.AST, name: str) -> bool:
    if isinstance(node, ast.Name):
        return node.id == name and isinstance(node.ctx, (ast.Store, ast.Del))
    if isinstance(node, ast.arg):
        return node.arg == name
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef,
                         ast.ExceptHandler, ast.MatchAs, ast.MatchStar)):
        return node.name == name
    if isinstance(node, ast.MatchMapping):
        return node.rest == name
    if isinstance(node, (ast.Import, ast.ImportFrom)):
        return any(
            alias.name == "*" or (alias.asname or alias.name.split(".", 1)[0]) == name
            for alias in node.names
        )
    # Type parameters also introduce bindings on Python 3.12 and later.
    return type(node).__name__ in {"TypeVar", "TypeVarTuple", "ParamSpec"} and node.name == name


def _read_module(source: Path) -> ast.Module:
    if source.suffix != ".py":
        raise ValueError("expected a Python .py source file")
    try:
        with open_python(source) as stream:
            tree = ast.parse(stream.read(), filename=str(source))
    except (OSError, SyntaxError, UnicodeError) as exc:
        raise ValueError(f"could not read Python source: {exc}") from exc
    imports = [
        node for node in tree.body
        if isinstance(node, ast.Import)
        and len(node.names) == 1 and node.names[0].name == "re" and node.names[0].asname is None
    ]
    if len(imports) != 1 or sum(
        _binds_name(node, "re") or (
            _re_attribute(node) is not None and isinstance(node.ctx, (ast.Store, ast.Del))
        )
        for node in ast.walk(tree)
    ) != 1:
        raise ValueError("expected one top-level import re and no rebinding of re")
    return tree


def _signature(function: ast.FunctionDef) -> tuple[str, str, str]:
    body = function.body
    if ast.get_docstring(function, clean=False) is not None:
        body = body[1:]
    if function.decorator_list or len(body) != 1 or not isinstance(body[0], ast.Return):
        raise ValueError("expected an undecorated function with one return statement")
    call = body[0].value
    if (
        isinstance(call, ast.Compare) and len(call.ops) == 1
        and isinstance(call.ops[0], ast.IsNot) and isinstance(call.comparators[0], ast.Constant)
        and call.comparators[0].value is None
    ):
        call = call.left
    kind = _re_attribute(call.func) if isinstance(call, ast.Call) else None
    if not isinstance(call, ast.Call) or kind is None or kind not in _CALL_KINDS:
        raise ValueError("expected a direct re.fullmatch, re.match, or re.search return")
    if not (
        len(call.args) in (2, 3)
        and not any(isinstance(arg, ast.Starred) for arg in call.args)
        and (
            not call.keywords
            or (len(call.args) == 2 and len(call.keywords) == 1 and call.keywords[0].arg == "flags")
        )
    ):
        raise ValueError("expected positional pattern and input, with optional flags")
    pattern = call.args[0]
    if not isinstance(pattern, ast.Constant) or not isinstance(pattern.value, str):
        raise ValueError("expected a literal string pattern")
    flags = call.args[2] if len(call.args) == 3 else None
    if call.keywords:
        flags = call.keywords[0].value
    return pattern.value, "".join(sorted(_flags(flags))), kind


def _reviewed_signature(pattern: str, flags: str, kind: str) -> tuple[str, str, str]:
    return pattern, "".join(sorted(set(flags))), kind


def select_source_function(source: Path, pattern: str, flags: str, kind: str) -> str:
    """Bind a new gate to the unique supported function matching its inputs."""
    tree = _read_module(source)
    expected = _reviewed_signature(pattern, flags, kind)
    matches = []
    reasons = []
    for node in tree.body:
        if not isinstance(node, ast.FunctionDef):
            continue
        try:
            actual = _signature(node)
        except ValueError as exc:
            reasons.append(f"{node.name}: {exc}")
            continue
        if actual == expected:
            matches.append(node.name)
    if len(matches) > 1:
        raise ValueError("multiple functions match the supplied pattern, flags, and call kind")
    if not matches:
        message = "no supported function matches the supplied pattern, flags, and call kind"
        if reasons:
            message += " (" + "; ".join(reasons) + ")"
        raise ValueError(message)
    name = matches[0]
    if sum(_binds_name(node, name) for node in ast.walk(tree)) != 1:
        raise ValueError(f"ambiguous binding for function {name}")
    return name


def verify_source(source: Path, function: str, pattern: str, flags: str, kind: str) -> None:
    """Compare the current named site with the gate's reviewed inputs."""
    try:
        _verify_source(source, function, _reviewed_signature(pattern, flags, kind))
    except ValueError as exc:
        raise ValueError(f"{source} ({function}): {exc}") from exc


def _verify_source(source: Path, function: str, reviewed: tuple[str, str, str]) -> None:
    tree = _read_module(source)
    functions = [
        node for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == function
    ]
    if not functions:
        raise ValueError("reviewed function is missing")
    if sum(_binds_name(node, function) for node in ast.walk(tree)) != 1:
        raise ValueError("reviewed function binding is ambiguous")
    current = _signature(functions[0])
    changes = [
        f"{field} changed from {before!r} to {after!r}"
        for field, before, after in zip(("pattern", "flags", "call kind"), reviewed, current)
        if before != after
    ]
    if changes:
        raise ValueError("; ".join(changes))
