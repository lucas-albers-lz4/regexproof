"""Python ast extractor scaffold for re.compile/match/search/fullmatch/sub."""

from __future__ import annotations

import ast
from pathlib import Path
from typing import Any

from regexproof.extractors.record import make_record

_CALL_MAP = {
    "compile": "search",  # compile itself is not a match kind — consumer decides;
    # we still record compile as search-shaped default unless fullmatch flags.
    "match": "match",
    "search": "search",
    "fullmatch": "fullmatch",
    "sub": "substitution",
    "subn": "substitution",
    "split": None,  # unencodable multi-match
}


def _flags_to_str(node: ast.AST | None) -> str:
    if node is None:
        return ""
    # re.I | re.M etc.
    names = []

    def walk(n):
        if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id == "re":
            mapping = {
                "I": "i",
                "IGNORECASE": "i",
                "M": "m",
                "MULTILINE": "m",
                "S": "s",
                "DOTALL": "s",
                "X": "x",
                "VERBOSE": "x",
                "A": "a",
                "ASCII": "a",
            }
            if n.attr in mapping:
                names.append(mapping[n.attr])
        elif isinstance(n, ast.BinOp) and isinstance(n.op, ast.BitOr):
            walk(n.left)
            walk(n.right)

    walk(node)
    return "".join(sorted(set(names)))


def _boolean_search_consumers(tree: ast.AST) -> dict[ast.Call, list[dict[str, int]]]:
    """Certify a small, local declaration-to-Boolean-use AST shape.

    Every syntactic read of a bound name must be a search call whose result is
    tested directly.  Unknown aliasing, rebinding, extraction and mixed uses
    leave the declaration untagged.  The tag records source use, not a regex
    language property or a claim about dynamic imports.
    """
    parents = {child: node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}

    def literal_compile(call: ast.Call) -> bool:
        return (
            isinstance(call.func, ast.Attribute) and call.func.attr == "compile"
            and isinstance(call.func.value, ast.Name) and call.func.value.id == "re"
            and len(call.args) in (1, 2) and not call.keywords
            and isinstance(call.args[0], ast.Constant)
            and isinstance(call.args[0].value, str)
        )

    def literal_multiline_compile(call: ast.Call) -> bool:
        flags = call.args[1] if len(call.args) == 2 else None
        return (
            literal_compile(call) and len(call.args) == 2
            and isinstance(flags, ast.Attribute)
            and isinstance(flags.value, ast.Name) and flags.value.id == "re"
            and flags.attr in {"M", "MULTILINE"}
        )

    def boolean_result(call: ast.Call) -> bool:
        parent = parents.get(call)
        return (
            isinstance(parent, ast.If) and parent.test is call
        ) or (
            isinstance(parent, ast.Call)
            and isinstance(parent.func, ast.Name) and parent.func.id == "bool"
            and len(parent.args) == 1 and parent.args[0] is call
            and not parent.keywords
        )

    def search_call(name: ast.Name) -> ast.Call | None:
        attr = parents.get(name)
        call = parents.get(attr)
        if (isinstance(attr, ast.Attribute) and attr.value is name and attr.attr == "search"
                and isinstance(call, ast.Call) and call.func is attr):
            return call
        return None

    result: dict[ast.Call, list[dict[str, int]]] = {}
    shadowed_builtins = {
        n.id for n in ast.walk(tree)
        if isinstance(n, ast.Name) and n.id in {"bool", "any"}
        and isinstance(n.ctx, (ast.Store, ast.Del))
    }
    shadowed_builtins.update(
        n.arg for n in ast.walk(tree)
        if isinstance(n, ast.arg) and n.arg in {"bool", "any"}
    )
    shadowed_builtins.update(
        alias.asname or alias.name.split(".", 1)[0]
        for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom))
        for alias in n.names
        if (alias.asname or alias.name.split(".", 1)[0]) in {"bool", "any"}
    )
    for stmt in getattr(tree, "body", ()):
        if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1:
            target, value = stmt.targets[0], stmt.value
        elif isinstance(stmt, ast.AnnAssign):
            target, value = stmt.target, stmt.value
        else:
            continue
        if not isinstance(target, ast.Name):
            continue
        name = target.id
        binding_nodes = [n for n in ast.walk(tree)
                         if isinstance(n, ast.Name) and n.id == name
                         and isinstance(n.ctx, (ast.Store, ast.Del))]
        if binding_nodes != [target]:
            continue
        reads = [n for n in ast.walk(tree)
                 if isinstance(n, ast.Name) and n.id == name and isinstance(n.ctx, ast.Load)]
        if not reads:
            continue
        if isinstance(value, ast.Call) and literal_multiline_compile(value):
            calls = [search_call(read) for read in reads]
            if "bool" not in shadowed_builtins and all(
                call is not None and boolean_result(call) for call in calls
            ):
                result[value] = [
                    {"line": call.lineno, "column": call.col_offset} for call in calls
                    if call is not None
                ]
            continue
        if "any" in shadowed_builtins or not isinstance(value, (ast.List, ast.Tuple)) or not value.elts:
            continue
        calls = value.elts
        if not all(isinstance(call, ast.Call) and literal_compile(call)
                   for call in calls):
            continue
        sites: list[dict[str, int]] = []
        for read in reads:
            gen = parents.get(read)
            if not isinstance(gen, ast.comprehension) or gen.iter is not read:
                break
            expression = parents.get(gen)
            outer = parents.get(expression)
            if (not isinstance(expression, ast.GeneratorExp) or len(expression.generators) != 1
                    or not isinstance(gen.target, ast.Name) or gen.ifs
                    or not isinstance(outer, ast.Call) or not isinstance(outer.func, ast.Name)
                    or outer.func.id != "any" or outer.args != [expression] or outer.keywords):
                break
            variable = gen.target.id
            variable_nodes = [n for n in ast.walk(expression)
                              if isinstance(n, ast.Name) and n.id == variable]
            if len(variable_nodes) != 2 or gen.target not in variable_nodes:
                break
            used = search_call(next(n for n in variable_nodes if n is not gen.target))
            if used is None or expression.elt is not used:
                break
            sites.append({"line": used.lineno, "column": used.col_offset})
        else:
            for call in calls:
                if literal_multiline_compile(call):
                    result[call] = sites

    # A direct re.search call has no reusable match object when its immediate
    # consumer is the builtin bool. Require an unshadowed, literal native re
    # import and literal multiline flags before sharing the membership gate.
    native_re = sum(
        alias.name == "re" and alias.asname is None
        for stmt in getattr(tree, "body", ()) if isinstance(stmt, ast.Import)
        for alias in stmt.names
    ) == 1
    def opaque_name_binding(node: ast.AST, name: str) -> bool:
        return (
            (isinstance(node, ast.ExceptHandler) and node.name == name)
            or (isinstance(node, (ast.MatchAs, ast.MatchStar)) and node.name == name)
            or (isinstance(node, ast.MatchMapping) and node.rest == name)
        )

    re_shadowed = any(
        (isinstance(node, ast.Name) and node.id == "re"
        and isinstance(node.ctx, (ast.Store, ast.Del)))
        or (isinstance(node, ast.arg) and node.arg == "re")
        or (isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
        and node.name == "re")
        or (isinstance(node, (ast.Import, ast.ImportFrom))
        and any((alias.asname or alias.name.split(".", 1)[0]) == "re"
                and not (isinstance(node, ast.Import) and alias.name == "re"
                         and alias.asname is None)
                for alias in node.names))
        or (isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name)
            and node.value.id == "re" and node.attr in {"search", "M", "MULTILINE"}
            and isinstance(node.ctx, (ast.Store, ast.Del)))
        or opaque_name_binding(node, "re")
        for node in ast.walk(tree)
    )
    opaque_import = any(
        isinstance(node, ast.ImportFrom) and any(alias.name == "*" for alias in node.names)
        for node in ast.walk(tree)
    )
    bool_shadowed = "bool" in shadowed_builtins or any(
        (isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
        and node.name == "bool") or opaque_name_binding(node, "bool")
        for node in ast.walk(tree)
    )
    if native_re and not re_shadowed and not bool_shadowed and not opaque_import:
        for call in (node for node in ast.walk(tree) if isinstance(node, ast.Call)):
            if not (
                isinstance(call.func, ast.Attribute) and call.func.attr == "search"
                and isinstance(call.func.value, ast.Name) and call.func.value.id == "re"
                and len(call.args) == 3 and not call.keywords
                and isinstance(call.args[0], ast.Constant)
                and isinstance(call.args[0].value, str)
                and isinstance(call.args[2], ast.Attribute)
                and isinstance(call.args[2].value, ast.Name)
                and call.args[2].value.id == "re"
                and call.args[2].attr in {"M", "MULTILINE"}
            ):
                continue
            parent = parents.get(call)
            if (isinstance(parent, ast.Call) and isinstance(parent.func, ast.Name)
                    and parent.func.id == "bool" and parent.args == [call]
                    and not parent.keywords):
                result[call] = [{"line": call.lineno, "column": call.col_offset}]
    return result


def extract_python(source: str, *, repo: str, file: str) -> list[dict[str, Any]]:
    tree = ast.parse(source)
    boolean_consumers = _boolean_search_consumers(tree)
    out: list[dict[str, Any]] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name) and func.value.id == "re":
            method = func.attr
        else:
            continue
        if method == "split":
            # multi-match — emit unencodable
            out.append(
                make_record(
                    repo=repo,
                    pattern="",
                    flags="",
                    dialect="py_re",
                    call_kind="search",
                    file=file,
                    line=node.lineno,
                    column=node.col_offset,
                    unencodable_reason="multi-match",
                )
            )
            continue
        call_kind = _CALL_MAP.get(method)
        if call_kind is None:
            continue
        if method == "compile":
            call_kind = "search"
        if not node.args:
            continue
        pat_node = node.args[0]
        if isinstance(pat_node, ast.Constant) and isinstance(pat_node.value, str):
            pattern = pat_node.value
            reason = None
        elif isinstance(pat_node, ast.JoinedStr) or (
            isinstance(pat_node, ast.BinOp) and isinstance(pat_node.op, ast.Add)
        ):
            pattern = ""
            reason = "composite-pattern"
        else:
            pattern = ""
            reason = "composite-pattern"
        flags = ""
        if method == "compile" and len(node.args) > 1:
            flags = _flags_to_str(node.args[1])
        elif len(node.args) > 2:
            flags = _flags_to_str(node.args[2])
        for kw in node.keywords:
            if kw.arg == "flags":
                flags = _flags_to_str(kw.value)
        snippet = ast.get_source_segment(source, node) or ""
        out.append(
            make_record(
                repo=repo,
                pattern=pattern,
                flags=flags,
                dialect="py_re",
                call_kind=call_kind,
                file=file,
                line=node.lineno,
                column=node.col_offset,
                context_snippet=snippet,
                unencodable_reason=reason,
                extra_fields=(
                    {"consumer_use": "boolean_search", "consumer_sites": boolean_consumers[node]}
                    if method in {"compile", "search"} and node in boolean_consumers else None
                ),
            )
        )
    return out


def extract_python_file(path: Path, *, repo: str) -> list[dict[str, Any]]:
    return extract_python(path.read_text(encoding="utf-8"), repo=repo, file=str(path))
