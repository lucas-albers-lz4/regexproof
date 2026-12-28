"""ECMAScript dialect compiler — regexpp parse gate + simple AST → Z3."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from z3 import Concat, Range, Re, Star, Union

from regexproof.compiler.base import (
    CompileResult,
    Unencodable,
    add_compiler_meta,
    any_char,
    composite_meta,
    helper_gate_missing,
)
from regexproof.compiler.fold import js_nonsu_fold_closure
from regexproof.compiler.lower import lower, space_codes_from_chars
from regexproof.compiler.pcre_strip import strip_language_transparent
from regexproof.compiler.simple_parse import Alt, parse_pattern

HELPER = Path(__file__).resolve().parents[2] / "helpers" / "ecma"
JS_TERMINATORS = frozenset(["\n", "\r", "\u2028", "\u2029"])
_ECMA_SPACE_CHARS = " \t\n\r\f\v\u00a0\u2028\u2029"
DEFAULT_MAX_LENGTH = 256
HELPER_TIMEOUT_S = 30

# regexpp validates ECMA syntax. The shared parser must also agree with its
# interpretation of the surrounding pattern before admitting a new mirror.
# Restrict escapes to their shared meanings, omit word assertions, and avoid
# legacy shorthand-as-range syntax and ambiguous literal braces.
_ASCII_SHARED_SOURCE = re.compile(
    r"(?:[^\\{}]|\{[0-9]+(?:,[0-9]*)?\}|"
    r"\\(?:[dDwWsS](?!-)|[ntr\\/.^$*+?()[\]{}|\-]|"
    r"x[0-7][0-9a-fA-F]|u00[0-7][0-9a-fA-F]))*"
)


def _run_regexpp(pattern: str, flags: str, *, multiline_search: bool = False) -> dict:
    parse_js = HELPER / "parse.mjs"
    if not parse_js.is_file():
        return helper_gate_missing("node")
    args = ["node", str(parse_js), pattern, flags]
    if multiline_search:
        args.append("--ascii-multiline-search")
    try:
        proc = subprocess.run(
            args,
            capture_output=True,
            text=True,
            shell=False,
            timeout=HELPER_TIMEOUT_S,
            check=False,
        )
    except FileNotFoundError:
        return helper_gate_missing("node")
    except subprocess.TimeoutExpired:
        return {"ok": False, "unencodable_reason": "timeout", "error": "timeout"}
    try:
        return json.loads(proc.stdout.strip() or "{}")
    except json.JSONDecodeError:
        return {"ok": False, "unencodable_reason": "parse-error"}


def _raise_from_gate(gate: dict) -> None:
    """Fail-closed: missing helper / timeout / reject reasons all Unencodable."""
    if gate.get("ok") is not False:
        return
    err = str(gate.get("error") or "")
    helper = str(gate.get("helper") or "")
    reason = gate.get("unencodable_reason")
    if reason == "timeout" or err == "timeout":
        raise Unencodable("timeout")
    if helper.endswith("-missing") or "helper unavailable" in err:
        raise Unencodable("helper-unavailable")
    if reason:
        raise Unencodable(reason)
    raise Unencodable("parse-error")


def _lower_root_search(ast, structure, lower_options):
    """Union the independently search-wrapped languages of native root branches."""
    native_branches = structure.get("alternatives", ())
    if (
        not isinstance(ast, Alt)
        or structure.get("root_search_edge_anchors") is not True
        or len(native_branches) != len(ast.items)
    ):
        raise Unencodable("per-alternative-anchor")

    mirrors = []
    metas = []
    for branch, native in zip(ast.items, native_branches, strict=True):
        mirror, meta = lower(branch, **lower_options)
        if (
            meta["leading_caret"] != bool(native.get("leading_anchor"))
            or meta["trailing_dollar"] != bool(native.get("trailing_anchor"))
            or meta["word_boundary_wrap"]
            or meta.get("mirror_exact", True) is not True
        ):
            raise Unencodable("per-alternative-anchor")
        mirrors.append(mirror)
        metas.append(meta)

    meta = composite_meta(
        leading_caret=all(branch["leading_caret"] for branch in metas),
        trailing_dollar=all(branch["trailing_dollar"] for branch in metas),
        word_boundary_wrap=False,
        wrap_kind="search",
        mirror_exact=True,
    )
    return Union(*mirrors), meta


def _lower_multiline_search(ast, structure, lower_options):
    native_branches = structure.get("alternatives", ())
    if len(native_branches) != 1 or structure.get("root_search_edge_anchors") is not True:
        raise Unencodable("m-flag")
    native = native_branches[0]
    leading = bool(native.get("leading_anchor"))
    trailing = bool(native.get("trailing_anchor"))
    try:
        body, meta = lower(ast, **{**lower_options, "call_kind": "fullmatch"})
    except Unencodable:
        raise Unencodable("m-flag") from None
    if (
        not (leading or trailing)
        or meta["leading_caret"] != leading
        or meta["trailing_dollar"] != trailing
        or not meta["fullmatch_shaped"]
        or meta.get("mirror_exact", True) is not True
    ):
        raise Unencodable("m-flag")

    # On ASCII, lines may begin after CR or LF and end before CR or LF.
    # Either assertion also accepts at its corresponding input edge.
    padding = Star(any_char())
    line_terminator = Union(Re("\r"), Re("\n"))
    prefix = Union(Re(""), Concat(padding, line_terminator)) if leading else padding
    suffix = Union(Re(""), Concat(line_terminator, padding)) if trailing else padding
    return Concat(prefix, body, suffix), composite_meta(
        leading_caret=False,
        trailing_dollar=False,
        word_boundary_wrap=False,
        wrap_kind="search",
        mirror_exact=True,
    )


def _exact_bare_fragment(source, *, max_length, flags="", allow_complement_pairs=True):
    result = compile_ecma(
        source, flags, "fullmatch", max_length=max_length,
        allow_ascii_complement_pairs=allow_complement_pairs,
    )
    if result.mirror_exact is not True or result.fullmatch_shaped is not True:
        raise Unencodable("per-alternative-anchor")
    return result.mirror


def _lower_prefix_search(structure, *, max_length):
    """Search an exact body at input start or after one consumed delimiter."""
    if not isinstance(structure, dict):
        raise Unencodable("per-alternative-anchor")
    shape = structure.get("prefix_search")
    if not isinstance(shape, dict):
        raise Unencodable("per-alternative-anchor")
    delimiter = shape.get("delimiter")
    body = shape.get("body")
    strict_end = shape.get("strict_end")
    if not isinstance(delimiter, str) or not delimiter or not isinstance(body, str) or not body:
        raise Unencodable("per-alternative-anchor")
    if not isinstance(strict_end, bool):
        raise Unencodable("per-alternative-anchor")

    delimiter_mirror = _exact_bare_fragment(delimiter, max_length=max_length)
    body_mirror = _exact_bare_fragment(body, max_length=max_length)
    padding = Star(any_char())
    tail = body_mirror if strict_end else Concat(body_mirror, padding)
    mirror = Union(tail, Concat(padding, delimiter_mirror, tail))
    return mirror, composite_meta(
        leading_caret=False,
        trailing_dollar=strict_end,
        word_boundary_wrap=False,
        wrap_kind="search",
        mirror_exact=True,
    )


def _lower_captured_prefix_search(structure, *, max_length):
    """Union independently exact i-folded start and underscore search arms."""
    if not isinstance(structure, dict):
        raise Unencodable("per-alternative-anchor")
    shape = structure.get("captured_prefix_search")
    if not isinstance(shape, dict):
        raise Unencodable("per-alternative-anchor")
    body = shape.get("body")
    if not isinstance(body, str) or not body or not body.isascii() or not body.isalpha():
        raise Unencodable("per-alternative-anchor")
    children = tuple(
        compile_ecma(source, "i", "search", max_length=max_length)
        for source in (f"^{body}$", f"_{body}$")
    )
    if not all(child.mirror_exact is True and child.declared_domain == "ascii"
               and child.wrap_kind == "search" for child in children):
        raise Unencodable("per-alternative-anchor")
    return Union(*(child.mirror for child in children)), composite_meta(
        leading_caret=False, trailing_dollar=True, word_boundary_wrap=False,
        wrap_kind="search", mirror_exact=True,
        components=tuple(child.meta or {} for child in children),
    )


def _lower_suffix_search(structure, *, max_length):
    """Search a bare body between start/delimiter and delimiter/EOF edges."""
    if not isinstance(structure, dict):
        raise Unencodable("per-alternative-anchor")
    shape = structure.get("suffix_search")
    if not isinstance(shape, dict):
        raise Unencodable("per-alternative-anchor")
    left = shape.get("prefix_delimiter")
    body = shape.get("body")
    right = shape.get("suffix_delimiters")
    if not isinstance(left, str) or not left or not isinstance(body, str) or not body:
        raise Unencodable("per-alternative-anchor")
    if not isinstance(right, list) or len(right) not in (1, 2):
        raise Unencodable("per-alternative-anchor")
    if any(not isinstance(value, str) or not value for value in right):
        raise Unencodable("per-alternative-anchor")

    left_mirror = _exact_bare_fragment(left, max_length=max_length)
    body_mirror = _exact_bare_fragment(body, max_length=max_length)
    right_mirrors = [_exact_bare_fragment(value, max_length=max_length) for value in right]
    right_mirror = right_mirrors[0] if len(right_mirrors) == 1 else Union(*right_mirrors)
    padding = Star(any_char())
    prefix = Union(Re(""), Concat(padding, left_mirror))
    suffix = Union(Re(""), Concat(right_mirror, padding))
    return Concat(prefix, body_mirror, suffix), composite_meta(
        leading_caret=False,
        trailing_dollar=False,
        word_boundary_wrap=False,
        wrap_kind="search",
        mirror_exact=True,
    )


def _lower_terminal_search(structure, *, max_length, flags, shape_key="terminal_search"):
    """Search an exact body followed by one delimiter or strict EOF."""
    if not isinstance(structure, dict):
        raise Unencodable("per-alternative-anchor")
    shape = structure.get(shape_key)
    if not isinstance(shape, dict):
        raise Unencodable("per-alternative-anchor")
    body = shape.get("body")
    delimiters = shape.get("delimiters")
    if not isinstance(body, str) or not body:
        raise Unencodable("per-alternative-anchor")
    if not isinstance(delimiters, list) or len(delimiters) not in (1, 2):
        raise Unencodable("per-alternative-anchor")
    if any(not isinstance(value, str) or not value for value in delimiters):
        raise Unencodable("per-alternative-anchor")

    body_mirror = _exact_bare_fragment(
        body, max_length=max_length, flags=flags, allow_complement_pairs=False,
    )
    delimiter_mirrors = [
        _exact_bare_fragment(
            value, max_length=max_length, flags=flags, allow_complement_pairs=False,
        )
        for value in delimiters
    ]
    padding = Star(any_char())
    suffixes = [Re("")]
    suffixes.extend(Concat(delimiter, padding) for delimiter in delimiter_mirrors)
    return Concat(padding, body_mirror, Union(*suffixes)), composite_meta(
        leading_caret=False,
        trailing_dollar=False,
        word_boundary_wrap=False,
        wrap_kind="search",
        mirror_exact=True,
    )


def _lower_nested_suffix_search(structure, *, max_length):
    """Union two native-validated Boolean branches of a captured suffix."""
    if not isinstance(structure, dict):
        raise Unencodable("per-alternative-anchor")
    shape = structure.get("nested_suffix_search")
    if not isinstance(shape, dict):
        raise Unencodable("per-alternative-anchor")
    body = shape.get("body")
    slash = shape.get("slash")
    question = shape.get("question")
    if not all(isinstance(value, str) and value for value in (body, slash, question)):
        raise Unencodable("per-alternative-anchor")

    # The helper admits character-only body elements and exactly the two
    # observed suffix arms. Reparse each independent branch with regexpp and
    # demand an exact search mirror before discarding the capture.
    branches = (f"^{body}{slash}?$", f"^{body}{question}")
    results = [compile_ecma(source, "", "search", max_length=max_length) for source in branches]
    if any(result.mirror_exact is not True for result in results):
        raise Unencodable("per-alternative-anchor")
    return Union(*(result.mirror for result in results)), composite_meta(
        leading_caret=True,
        trailing_dollar=False,
        word_boundary_wrap=False,
        wrap_kind="search",
        mirror_exact=True,
    )


def compile_ecma(
    pattern: str,
    flags: str = "",
    call_kind: str = "search",
    *,
    max_length: int = DEFAULT_MAX_LENGTH,
    allow_ascii_complement_pairs: bool = False,
    allow_ascii_root_search: bool = False,
    allow_ascii_multiline_search: bool = False,
    allow_ascii_prefix_search: bool = False,
    allow_ascii_captured_prefix_search: bool = False,
    allow_ascii_suffix_search: bool = False,
    allow_ascii_terminal_search: bool = False,
    allow_ascii_captured_terminal_search: bool = False,
    allow_ascii_nested_suffix_search: bool = False,
) -> CompileResult:
    indices_search = flags == "d" and call_kind == "search"
    multiline_only = flags == "m"
    flags = "".join(sorted(set(flags)))
    try:
        if len(pattern) > max_length:
            raise Unencodable("pattern-too-long")
        multiline_search = (
            allow_ascii_multiline_search
            and multiline_only
            and call_kind == "search"
            and pattern.isascii()
            and "\x00" not in pattern
            and _ASCII_SHARED_SOURCE.fullmatch(pattern) is not None
        )
        for f in flags:
            # Explicit reject-list — never silently ASCII-approximate these.
            # u/v → Unicode stock-Z3 limit; g/y → lastIndex state.
            if f in "uv":
                raise Unencodable(f"{f}-flag")
            if f == "m":
                if not multiline_search:
                    raise Unencodable("m-flag")
                continue
            if f in "gy":
                raise Unencodable("stateful")
            if f == "d" and not indices_search:
                raise Unencodable("stateful")
            if f not in "dis":
                raise Unencodable(f"unknown-flag:{f}")
        # Local AST reject first so scoped `(?i:…)` stays `inline-flag`
        # (regexpp alone reports a generic parse-error).
        stripped = strip_language_transparent(pattern)
        # P3 folds (luna gate 1 + re-gate 3): \uXXXX/\u{...} escapes are
        # ECMAScript-only, and the BRACED form additionally requires the
        # u/v mode flags — without them the real engine treats \u as an
        # identity escape (\u{2} matches "uu", not U+0002).
        ast = parse_pattern(
            stripped,
            allow_scoped_i=False,
            unicode_escapes=True,
            allow_braced=("u" in flags or "v" in flags),
        )
        gate = (
            _run_regexpp(pattern, flags, multiline_search=True)
            if multiline_search
            else _run_regexpp(pattern, flags)
        )
        # regexpp is a required capability gate (#172 fail-closed) — never
        # soft-open on missing node / timeout.
        _raise_from_gate(gate)
        if (indices_search or multiline_search) and gate.get("ok") is not True:
            raise Unencodable("parse-error")
        ignorecase = "i" in flags
        fold = js_nonsu_fold_closure if ignorecase else None
        shared_ascii_source = (
            (
                allow_ascii_complement_pairs or allow_ascii_root_search
                or allow_ascii_prefix_search or allow_ascii_suffix_search
            )
            and not flags
            and call_kind in {"search", "match", "fullmatch"}
            and gate.get("ok") is True
            and pattern.isascii()
            and _ASCII_SHARED_SOURCE.fullmatch(pattern) is not None
        )
        root_ascii_source = (
            allow_ascii_root_search
            and flags in {"", "i"}
            and call_kind == "search"
            and gate.get("ok") is True
            and (
                not flags
                or (
                    isinstance(gate.get("structure"), dict)
                    and gate["structure"].get("root_search_capture_free") is True
                )
            )
            and pattern.isascii()
            and _ASCII_SHARED_SOURCE.fullmatch(pattern) is not None
        )
        terminal_ascii_source = (
            allow_ascii_terminal_search
            and flags in {"", "i"}
            and call_kind == "search"
            and gate.get("ok") is True
            and pattern.isascii()
            and "\x00" not in pattern
            and _ASCII_SHARED_SOURCE.fullmatch(pattern) is not None
        )
        captured_terminal_ascii_source = (
            allow_ascii_captured_terminal_search
            and flags == "i"
            and call_kind == "search"
            and gate.get("ok") is True
            and pattern.isascii()
            and "\x00" not in pattern
            and _ASCII_SHARED_SOURCE.fullmatch(pattern) is not None
        )
        captured_prefix_ascii_source = (
            allow_ascii_captured_prefix_search
            and flags == "i"
            and call_kind == "search"
            and gate.get("ok") is True
            and pattern.isascii()
            and "\x00" not in pattern
            and _ASCII_SHARED_SOURCE.fullmatch(pattern) is not None
        )
        nested_suffix_ascii_source = (
            allow_ascii_nested_suffix_search
            and not flags
            and call_kind == "search"
            and gate.get("ok") is True
            and pattern.isascii()
            and "\x00" not in pattern
            and _ASCII_SHARED_SOURCE.fullmatch(pattern) is not None
        )
        lower_options = dict(
            fold=fold,
            case_fold=js_nonsu_fold_closure,
            dot_terminators=JS_TERMINATORS,
            digit=lambda: Range("0", "9"),
            space=lambda: Union(*[Re(c) for c in _ECMA_SPACE_CHARS]),
            word=lambda: Union(Range("a", "z"), Range("A", "Z"), Range("0", "9"), Re("_")),
            trailing_dollar_nl=False,
            call_kind=call_kind,
            allow_ascii_word_boundary=True,
            space_codes=space_codes_from_chars(_ECMA_SPACE_CHARS),
            allow_ascii_complement_pairs=(
                allow_ascii_complement_pairs and (shared_ascii_source or multiline_search)
            ),
        )
        if multiline_search:
            mirror, meta = _lower_multiline_search(ast, gate.get("structure", {}), lower_options)
        else:
            try:
                mirror, meta = lower(ast, **lower_options)
            except Unencodable as exc:
                if exc.reason != "per-alternative-anchor" or not (
                    shared_ascii_source or root_ascii_source or terminal_ascii_source
                    or captured_terminal_ascii_source or nested_suffix_ascii_source
                    or captured_prefix_ascii_source
                ) or call_kind != "search":
                    raise
                structure = gate.get("structure")
                if not isinstance(structure, dict):
                    structure = {}
                mirror = None
                if root_ascii_source:
                    try:
                        mirror, meta = _lower_root_search(ast, structure, lower_options)
                    except Unencodable:
                        pass
                if mirror is None and shared_ascii_source and allow_ascii_prefix_search:
                    try:
                        mirror, meta = _lower_prefix_search(structure, max_length=max_length)
                    except Unencodable:
                        pass
                if mirror is None and captured_prefix_ascii_source:
                    try:
                        mirror, meta = _lower_captured_prefix_search(
                            structure, max_length=max_length,
                        )
                    except Unencodable:
                        pass
                if mirror is None and shared_ascii_source and allow_ascii_suffix_search:
                    try:
                        mirror, meta = _lower_suffix_search(structure, max_length=max_length)
                    except Unencodable:
                        pass
                if mirror is None and terminal_ascii_source:
                    try:
                        mirror, meta = _lower_terminal_search(
                            structure, max_length=max_length, flags=flags,
                        )
                    except Unencodable:
                        pass
                if mirror is None and captured_terminal_ascii_source:
                    try:
                        mirror, meta = _lower_terminal_search(
                            structure, max_length=max_length, flags=flags,
                            shape_key="captured_terminal_search",
                        )
                    except Unencodable:
                        pass
                if mirror is None and nested_suffix_ascii_source:
                    try:
                        mirror, meta = _lower_nested_suffix_search(
                            structure, max_length=max_length,
                        )
                    except Unencodable:
                        pass
                if mirror is None:
                    raise exc from None
        # C1 (luna re-gate 7): respect a lowering-level mirror_exact verdict
        # (mixed \b alternations set False) — the entry defaults True.
        add_compiler_meta(meta, mirror_exact=bool(meta.get("mirror_exact", True)))
        return CompileResult(
            mirror=mirror,
            unencodable_reason=None,
            dialect="ecma",
            call_kind=call_kind,
            flags=flags,
            pattern=pattern,
            declared_domain="ascii",
            meta=meta,
        )
    except Unencodable as exc:
        return CompileResult(
            mirror=None,
            unencodable_reason=exc.reason,
            dialect="ecma",
            call_kind=call_kind,
            flags=flags,
            pattern=pattern,
            declared_domain="ascii",
        )


def replay_argv(pattern: str, flags: str) -> list[str]:
    return ["node", str(HELPER / "match.mjs"), pattern, flags]


def helper_used_for_parse(pattern: str = "a+", flags: str = "") -> bool:
    """Acceptance: regexpp helper participates in parse (when node+deps present)."""
    gate = _run_regexpp(pattern, flags)
    return gate.get("helper") == "ecma-regexpp" and gate.get("ok") is True
