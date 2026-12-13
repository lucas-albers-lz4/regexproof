"""Python `re` dialect → Z3 regex AST (via sre_parse).

Never constructs z3.Re(pattern_string) as a pattern parse.
"""

from __future__ import annotations

import re
import sys
import unicodedata
from functools import lru_cache
from typing import Any

# Prefer re._parser (3.11+); fall back to deprecated sre_* for older minors.
try:
    from re import _constants as sc
    from re import _parser as sre_parse
except ImportError:  # pragma: no cover
    import sre_constants as sc  # type: ignore
    import sre_parse  # type: ignore

from z3 import Concat, Range, Re, Star, Union

from regexproof.compiler.base import (
    CompileResult,
    Unencodable,
    add_compiler_meta,
    any_char,
    composite_meta,
    python_trailing_dollar,
    repeat_z3,
    wrap_call_kind,
    wrap_kind_for_call,
)
from regexproof.compiler.fold import python_fold_closure

# Pattern length limit — never truncate (unencodable instead).
DEFAULT_MAX_LENGTH = 256
_Z3_ALPHABET_MAX = 0x2FFFF

# Python `.` fails only on `\n` unless DOTALL.
_PY_LINE_TERMINATORS = frozenset("\n")

_ASCII_WHITESPACE = " \t\n\r\f\v"
# CPython Unicode whitespace includes the C0 information separators, which
# are outside the Unicode White_Space property and Python's ASCII mode.
_UNICODE_WHITESPACE = (
    _ASCII_WHITESPACE + "\x1c\x1d\x1e\x1f\x85\xa0\u1680"
    + "".join(chr(code) for code in range(0x2000, 0x200B))
    + "\u2028\u2029\u202f\u205f\u3000"
)


def _flags_from_string(flags: str) -> int:
    mapping = {
        "i": re.IGNORECASE,
        "m": re.MULTILINE,
        "s": re.DOTALL,
        "x": re.VERBOSE,
        "a": re.ASCII,
        "u": re.UNICODE,
    }
    acc = 0
    for ch in flags:
        if ch not in mapping:
            raise Unencodable(f"unknown-flag:{ch}")
        acc |= mapping[ch]
    return acc


def _normalize_flags(flags: str) -> str:
    return "".join(sorted(set(flags.lower())))


def _contains_anchor(parsed: sre_parse.SubPattern | list) -> bool:
    for op, value in parsed:
        if op is sc.AT:
            return True
        if op is sc.SUBPATTERN and _contains_anchor(value[-1]):
            return True
        if op is sc.BRANCH and any(_contains_anchor(arm) for arm in value[1]):
            return True
        if op in (sc.MAX_REPEAT, sc.MIN_REPEAT) and _contains_anchor(value[2]):
            return True
    return False


def python_re_engine_version() -> str:
    """Version Python parser and Unicode database inputs to a cached mirror."""
    minor = f"{sys.version_info.major}.{sys.version_info.minor}"
    return f"{sys.implementation.name}-{minor}/ucd-{unicodedata.unidata_version}"


def _decimal_fullmatch_body(pattern: sre_parse.SubPattern, ignorecase: bool = False) -> bool:
    """Recognize positive bodies whose accepted strings fit the Z3 alphabet."""
    def bounded_literal(code: int) -> bool:
        if code > _Z3_ALPHABET_MAX:
            return False
        if not ignorecase:
            return True
        # The current fold helper omits CPython's extra I/K/S closures.
        # Permit only audited ASCII atoms until that helper is repaired.
        return code < 128 and chr(code).lower() not in "iks" and all(
            ord(ch) <= _Z3_ALPHABET_MAX for ch in python_fold_closure(chr(code))
        )

    for op, value in pattern:
        if op is sc.LITERAL and bounded_literal(value):
            continue
        if op is sc.CATEGORY and value in (sc.CATEGORY_DIGIT, sc.CATEGORY_SPACE):
            continue
        if op is sc.IN and all(
            (member is sc.LITERAL and bounded_literal(arg))
            or (member is sc.RANGE and arg[1] <= _Z3_ALPHABET_MAX
                and (not ignorecase or all(bounded_literal(code) for code in range(arg[0], arg[1] + 1))))
            or (member is sc.CATEGORY and arg in (sc.CATEGORY_DIGIT, sc.CATEGORY_SPACE))
            for member, arg in value
        ):
            continue
        if op in (sc.MAX_REPEAT, sc.MIN_REPEAT) and _decimal_fullmatch_body(value[2], ignorecase):
            continue
        if op is sc.BRANCH and all(_decimal_fullmatch_body(branch, ignorecase) for branch in value[1]):
            continue
        if (
            op is sc.SUBPATTERN
            and len(value) == 4
            and not (value[1] or value[2])
            and _decimal_fullmatch_body(value[3], ignorecase)
        ):
            continue
        return False
    return True


def _decimal_closed_body(pattern: sre_parse.SubPattern, call_kind: str, ignorecase: bool = False) -> bool:
    """Require a positive body without a wrapper over unrestricted text."""
    starts_at_input = bool(pattern) and pattern[0] in (
        (sc.AT, sc.AT_BEGINNING), (sc.AT, sc.AT_BEGINNING_STRING)
    )
    ends_at_input = bool(pattern) and pattern[-1] in (
        (sc.AT, sc.AT_END), (sc.AT, sc.AT_END_STRING)
    )
    if call_kind != "fullmatch" and (
        call_kind not in ("search", "match") or not (starts_at_input and ends_at_input)
    ):
        return False
    # Fullmatch already requires both input edges. Strip only the
    # redundant outer anchors for the positive-atom eligibility check.
    body = pattern[int(starts_at_input) : len(pattern) - int(ends_at_input)]
    return _decimal_fullmatch_body(body, ignorecase)


def _simple_root_alternatives(pattern: str) -> tuple[str, str] | None:
    """Find two source-level anchored arms without relying on parser factoring.

    CPython's parser can hoist a shared ``^`` and character class across arms.
    This deliberately small source gate excludes groups, inline flags and
    complex escapes. The original expression and each arm are parsed again
    by CPython before any mirror is certified.
    """
    if any(ch in pattern for ch in "()"):
        return None
    in_class = False
    escaped = False
    separators: list[int] = []
    for index, char in enumerate(pattern):
        if escaped:
            if char not in r"[]\.^$-+?{}|":
                return None
            escaped = False
        elif char == "\\":
            escaped = True
        elif char == "[" and not in_class:
            in_class = True
        elif char == "]" and in_class:
            in_class = False
        elif char == "|" and not in_class:
            separators.append(index)
    if escaped or in_class or len(separators) != 1:
        return None
    left, right = pattern[: separators[0]], pattern[separators[0] + 1 :]
    if not all(arm.startswith("^") and arm.endswith("$") and len(arm) > 2
               for arm in (left, right)):
        return None
    # Internal source anchors remain on the existing rejection path. An
    # escaped anchor or a class member is already handled by the arm parser.
    for arm in (left, right):
        in_class = escaped = False
        for index, char in enumerate(arm):
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == "[" and not in_class:
                in_class = True
            elif char == "]" and in_class:
                in_class = False
            elif not in_class and char in "^$" and index not in (0, len(arm) - 1):
                return None
    return left, right


def _literal_capture_body(pattern: sre_parse.SubPattern) -> bool:
    """Allow captures and alternation of literals, with no body assertions."""
    for op, value in pattern:
        if op is sc.LITERAL:
            continue
        if op is sc.SUBPATTERN:
            group, add_flags, del_flags, body = value
            if group is None or add_flags or del_flags or not _literal_capture_body(body):
                return False
            continue
        if op is sc.BRANCH:
            if not all(_literal_capture_body(branch) for branch in value[1]):
                return False
            continue
        return False
    return True


def _start_or_delimiter_body(
    pattern: str, parsed: sre_parse.SubPattern,
) -> tuple[str, str] | None:
    """Recognize source-level ``(^|D)body$`` for literal D `/` or `_`.

    Check the original parsed shape, since factoring another source expression
    can produce a similar AST. Body captures are ignored for Boolean search;
    only literal and grouped-literal alternatives are eligible.
    """
    if not pattern.endswith("$"):
        return None
    delimiter = next((d for d in "/_" if pattern.startswith(f"(^|{d})")), None)
    if delimiter is None:
        return None
    prefix = f"(^|{delimiter})"
    body = pattern[len(prefix):-1]
    if not body or "(?" in body:
        return None
    if len(parsed) < 3:
        return None
    first_op, first_arg = parsed[0]
    if first_op is not sc.SUBPATTERN or len(first_arg) != 4:
        return None
    group, add_flags, del_flags, group_body = first_arg
    if (group, add_flags, del_flags) != (1, 0, 0):
        return None
    if len(group_body) != 1 or group_body[0][0] is not sc.BRANCH:
        return None
    _, branches = group_body[0][1]
    if [list(branch) for branch in branches] != [
        [(sc.AT, sc.AT_BEGINNING)],
        [(sc.LITERAL, ord(delimiter))],
    ]:
        return None
    if parsed[-1] != (sc.AT, sc.AT_END):
        return None
    if not _literal_capture_body(parsed[1:-1]):
        return None
    return delimiter, body


def compile_py_re(
    pattern: str,
    flags: str = "",
    call_kind: str = "search",
    *,
    max_length: int = DEFAULT_MAX_LENGTH,
    allow_exact_unicode_decimal: bool = True,
    boolean_search_use: bool = False,
) -> CompileResult:
    flags = _normalize_flags(flags)
    try:
        if len(pattern) > max_length:
            raise Unencodable("pattern-too-long")
        if "m" in flags and not boolean_search_use:
            raise Unencodable("m-flag")
        flag_bits = _flags_from_string(flags)
        # VERBOSE: let sre_parse preprocess whitespace/comments.
        # Inline (?i)/(?s)/(?a) update State.flags (fix-wave #70).
        state = sre_parse.State()
        state.flags = flag_bits
        parsed = sre_parse.parse(pattern, flag_bits, state=state)
        effective = int(getattr(state, "flags", flag_bits) or flag_bits)
        if effective & re.MULTILINE:
            if (
                flags == "m" and boolean_search_use and call_kind == "search"
                and pattern.startswith("^") and parsed
                and parsed[0] == (sc.AT, sc.AT_BEGINNING)
                and not _contains_anchor(parsed[1:])
            ):
                child = compile_py_re(
                    pattern[1:], "", "fullmatch", max_length=max_length,
                    allow_exact_unicode_decimal=False,
                )
                if child.mirror_exact is True and child.declared_domain == "unicode":
                    prefix = Union(Re(""), Concat(Star(any_char()), Re("\n")))
                    return CompileResult(
                        mirror=Concat(prefix, child.mirror, Star(any_char())),
                        unencodable_reason=None, dialect="py_re", call_kind=call_kind,
                        flags=flags, pattern=pattern, declared_domain="unicode",
                        meta=composite_meta(
                            leading_caret=False, trailing_dollar=False,
                            word_boundary_wrap=False, wrap_kind="search",
                            mirror_exact=True, components=(child.meta or {},),
                        ),
                    )
            raise Unencodable("m-flag")
        if not flags and call_kind == "search":
            arms = _simple_root_alternatives(pattern)
            if arms is not None:
                children = tuple(
                    compile_py_re(arm, "", "search", max_length=max_length,
                                  allow_exact_unicode_decimal=False)
                    for arm in arms
                )
                if all(child.mirror_exact is True and child.declared_domain == "unicode"
                       and child.leading_caret is True and child.trailing_dollar is True
                       for child in children):
                    return CompileResult(
                        mirror=Union(*(child.mirror for child in children)),
                        unencodable_reason=None,
                        dialect="py_re", call_kind=call_kind, flags=flags,
                        pattern=pattern, declared_domain="unicode",
                        meta=composite_meta(
                            leading_caret=True, trailing_dollar=True,
                            word_boundary_wrap=False, wrap_kind="search",
                            mirror_exact=True,
                            components=tuple(child.meta or {} for child in children),
                        ),
                    )
            prefix_body = _start_or_delimiter_body(pattern, parsed)
            if prefix_body is not None:
                delimiter, body_source = prefix_body
                child = compile_py_re(
                    body_source, "", "fullmatch", max_length=max_length,
                    allow_exact_unicode_decimal=False,
                )
                if child.mirror_exact is True and child.declared_domain == "unicode":
                    final_lf = python_trailing_dollar(child.mirror)
                    mirror = Union(
                        final_lf,
                        Concat(Star(any_char()), Re(delimiter), final_lf),
                    )
                    return CompileResult(
                        mirror=mirror, unencodable_reason=None,
                        dialect="py_re", call_kind=call_kind, flags=flags,
                        pattern=pattern, declared_domain="unicode",
                        meta=composite_meta(
                            leading_caret=False, trailing_dollar=True,
                            word_boundary_wrap=False, wrap_kind="search",
                            mirror_exact=True, components=(child.meta or {},),
                        ),
                    )
        ascii_only = bool(effective & re.ASCII)
        ignorecase = bool(effective & re.IGNORECASE)
        dotall = bool(effective & re.DOTALL)
        ctx = _Ctx(
            ascii_only=ascii_only,
            input_ascii=ascii_only,
            ignorecase=ignorecase,
            dotall=dotall,
            call_kind=call_kind,
            exact_unicode_decimal=(
                allow_exact_unicode_decimal
                and sys.implementation.name == "cpython"
                and not ascii_only
                and _decimal_closed_body(parsed, call_kind, ignorecase)
            ),
        )
        body, meta = _translate(parsed, ctx)
        if meta.get("has_internal_anchor"):
            raise Unencodable("internal-anchor")
        # Search and match may stop before a final LF at $. Fullmatch
        # must consume the entire input, and \Z always requires strict EOF.
        if meta.pop("trailing_line_end", False) and call_kind != "fullmatch":
            body = python_trailing_dollar(body)
        # Leading/trailing anchors already stripped into meta; apply call_kind.
        if meta.get("leading_caret") and call_kind == "search":
            # search with ^ : no leading Star(any)
            pass
        mirror = _apply_wrappers(body, call_kind, meta)
        # C1 (issue #426): derived wrapper metadata — must agree with what
        # `_apply_wrappers` actually returned (bare body == whole-string).
        meta["fullmatch_shaped"] = mirror is body
        meta["wrap_kind"] = wrap_kind_for_call(call_kind)
        # Context tracks approximations that prevent exactness certification.
        add_compiler_meta(meta, mirror_exact=not ctx.inexact_reasons)
        if ctx.inexact_reasons:
            meta["inexact_reasons"] = sorted(ctx.inexact_reasons)
        if ctx.exact_unicode_decimal_used:
            meta["unicode_decimal_alphabet_max"] = _Z3_ALPHABET_MAX
        domain = "ascii" if ascii_only else "unicode"
        return CompileResult(
            mirror=mirror,
            unencodable_reason=None,
            dialect="py_re",
            call_kind=call_kind,
            flags=flags,
            pattern=pattern,
            declared_domain=domain,
            meta=meta,
        )
    except Unencodable as exc:
        return CompileResult(
            mirror=None,
            unencodable_reason=exc.reason,
            dialect="py_re",
            call_kind=call_kind,
            flags=flags,
            pattern=pattern,
            declared_domain="ascii" if "a" in flags else "unicode",
        )
    except (re.error, TypeError, ValueError, OverflowError, RecursionError) as exc:
        return CompileResult(
            mirror=None,
            unencodable_reason=f"parse-error:{type(exc).__name__}",
            dialect="py_re",
            call_kind=call_kind,
            flags=flags,
            pattern=pattern,
            declared_domain="unicode",
        )


class _Ctx:
    def __init__(
        self, ascii_only, ignorecase, dotall, call_kind, *, input_ascii, exact_unicode_decimal=False
    ):
        self.ascii_only = ascii_only
        self.input_ascii = input_ascii
        self.ignorecase = ignorecase
        self.dotall = dotall
        self.call_kind = call_kind
        self.inexact_reasons: set[str] = set()
        self.exact_unicode_decimal = exact_unicode_decimal
        self.exact_unicode_decimal_used = False


def _apply_wrappers(body, call_kind: str, meta: dict):
    any_c = any_char()
    leading = meta.get("leading_caret", False)
    trailing = meta.get("trailing_dollar", False)

    if call_kind == "fullmatch":
        return body
    if call_kind == "match":
        # Implicit prefix; strip leading ^ (already removed). Trailing $ means
        # no Star suffix; else Concat(body, Star(any)).
        if trailing:
            return body
        return Concat(body, Star(any_c))
    if call_kind in ("search", "exec", "substitution"):
        parts = []
        if not leading:
            parts.append(Star(any_c))
        parts.append(body)
        if not trailing:
            parts.append(Star(any_c))
        if len(parts) == 1:
            return parts[0]
        return Concat(*parts)
    raise Unencodable(f"unsupported-call_kind:{call_kind}")


def _translate(pattern: sre_parse.SubPattern, ctx: _Ctx):
    """Return (z3_regex, meta_dict)."""
    parts: list[Any] = []
    meta = {
        "leading_caret": False,
        "trailing_dollar": False,
        "has_internal_anchor": False,
        "word_boundary_wrap": False,  # py_re \b is Unencodable — never set
    }
    items = list(pattern)
    for idx, (op, av) in enumerate(items):
        is_first = idx == 0
        is_last = idx == len(items) - 1
        if op in (sc.AT, getattr(sc, "AT_BEGINNING", object()), getattr(sc, "AT_END", object())):
            # sre encodes AT with av in (AT_BEGINNING, AT_END, ...)
            pass
        if op is sc.AT:
            if av in (sc.AT_BEGINNING, sc.AT_BEGINNING_STRING):
                if is_first:
                    meta["leading_caret"] = True
                else:
                    meta["has_internal_anchor"] = True
                continue
            if av in (sc.AT_END, sc.AT_END_STRING):
                if is_last:
                    meta["trailing_dollar"] = True
                    meta["trailing_line_end"] = av == sc.AT_END
                else:
                    meta["has_internal_anchor"] = True
                continue
            if av == sc.AT_BOUNDARY or av == getattr(sc, "AT_NON_BOUNDARY", None):
                raise Unencodable("word-boundary")
            raise Unencodable(f"anchor:{av}")
        if op is sc.LITERAL:
            parts.append(_lit(chr(av), ctx))
        elif op is sc.NOT_LITERAL:
            # Single excluded char over declared alphabet — encode as range union.
            parts.append(_not_literal(chr(av), ctx))
        elif op is sc.ANY:
            parts.append(_dot(ctx))
        elif op is sc.IN:
            parts.append(_in_class(av, ctx))
        elif op is sc.BRANCH:
            # av = (None, [subpattern, ...])
            alts = []
            for sub in av[1]:
                sub_body, sub_meta = _translate(sub, ctx)
                if sub_meta.get("has_internal_anchor"):
                    meta["has_internal_anchor"] = True
                # Per-alternative anchors: leading/trailing on a branch are
                # branch-local; for v1 reject mixed anchor branches that would
                # need per-alt wrappers (encode union of bodies only when no
                # per-alt caret/dollar divergence across branches).
                if sub_meta.get("leading_caret") or sub_meta.get("trailing_dollar"):
                    # Mark for caller — simplify: reject for now if any branch
                    # has anchors (safe under-approx avoidance).
                    raise Unencodable("per-alternative-anchor")
                alts.append(sub_body)
            parts.append(Union(*alts) if len(alts) > 1 else alts[0])
        elif op is sc.SUBPATTERN:
            # (group, add_flags, del_flags, subpattern) on 3.11+
            if len(av) >= 4:
                _group, add_flags, del_flags, sub = av[0], av[1], av[2], av[3]
            else:
                add_flags, del_flags, sub = 0, 0, av[-1]
            child_ignore = ctx.ignorecase
            if add_flags & re.IGNORECASE:
                child_ignore = True
            if del_flags & re.IGNORECASE:
                child_ignore = False
            child_dotall = ctx.dotall
            if add_flags & re.DOTALL:
                child_dotall = True
            if del_flags & re.DOTALL:
                child_dotall = False
            child_ascii = ctx.ascii_only
            if add_flags & re.ASCII:
                child_ascii = True
            if (del_flags & re.ASCII) or (add_flags & re.UNICODE):
                child_ascii = False
            # Reject scoped flags we do not model (m/x).
            if (add_flags | del_flags) & (re.MULTILINE | re.VERBOSE):
                raise Unencodable("inline-flag")
            child_ctx = _Ctx(
                ascii_only=child_ascii,
                input_ascii=ctx.input_ascii,
                ignorecase=child_ignore,
                dotall=child_dotall,
                call_kind=ctx.call_kind,
                exact_unicode_decimal=ctx.exact_unicode_decimal,
            )
            if ctx.input_ascii and not child_ascii and child_ignore:
                child_ctx.inexact_reasons.add("unicode-fold")
            sub_body, sub_meta = _translate(sub, child_ctx)
            if sub_meta.get("has_internal_anchor"):
                meta["has_internal_anchor"] = True
            ctx.inexact_reasons.update(child_ctx.inexact_reasons)
            ctx.exact_unicode_decimal_used |= child_ctx.exact_unicode_decimal_used
            parts.append(sub_body)
        elif op is sc.MAX_REPEAT or op is sc.MIN_REPEAT:
            # greedy/non-greedy — same language
            lo, hi, sub = av
            sub_body, sub_meta = _translate(sub, ctx)
            if sub_meta.get("has_internal_anchor"):
                meta["has_internal_anchor"] = True
            parts.append(_repeat(sub_body, lo, hi))
        elif op is sc.GROUPREF or op is sc.GROUPREF_EXISTS:
            raise Unencodable("backref")
        elif op is sc.ASSERT or op is sc.ASSERT_NOT:
            raise Unencodable("lookaround")
        elif op is sc.CATEGORY:
            parts.append(_category(av, ctx))
        elif op is sc.RANGE:
            # Should appear inside IN only
            raise Unencodable("bare-range")
        else:
            # ATOMIC_GROUP etc.
            name = getattr(op, "name", str(op))
            if "LOCALE" in name:
                raise Unencodable("locale")
            raise Unencodable(f"unsupported:{name}")
    if not parts:
        body: Any = Re("")
    elif len(parts) == 1:
        body = parts[0]
    else:
        body = Concat(*parts)
    return body, meta


def _lit(ch: str, ctx: _Ctx):
    if ctx.ignorecase:
        chars = sorted(python_fold_closure(ch, ascii_only=ctx.ascii_only))
        if len(chars) == 1:
            return Re(chars[0])
        return Union(*[Re(c) for c in chars])
    return Re(ch)


def _not_literal(ch: str, ctx: _Ctx):
    from regexproof.compiler.lower import ranges_excluding

    if not ctx.input_ascii and not ctx.ascii_only:
        raise Unencodable("unicode-not-literal")
    excluded = python_fold_closure(ch, ascii_only=ctx.ascii_only) if ctx.ignorecase else {ch}
    if not ctx.input_ascii:
        ctx.inexact_reasons.add("unicode-negated-class")
    return ranges_excluding({ord(c) for c in excluded}, hi=127 if ctx.input_ascii else 0xFFFF)


def _dot(ctx: _Ctx):
    from regexproof.compiler.lower import ranges_excluding

    if not ctx.input_ascii:
        ctx.inexact_reasons.add("unicode-dot")
    if ctx.dotall:
        return any_char()
    return ranges_excluding(
        {ord(char) for char in _PY_LINE_TERMINATORS}, hi=127 if ctx.input_ascii else 0xFFFF
    )


def _in_class(items, ctx: _Ctx):
    from regexproof.compiler.lower import ranges_excluding

    negate = False
    options = []
    forbidden: set[int] = set()
    saw_member = False
    for op, av in items:
        if op is sc.NEGATE:
            negate = True
            continue
        saw_member = True
        if negate:
            if op is sc.LITERAL:
                chars = (
                    python_fold_closure(chr(av), ascii_only=ctx.ascii_only)
                    if ctx.ignorecase
                    else {chr(av)}
                )
                forbidden.update(ord(c) for c in chars if len(c) == 1)
            elif op is sc.RANGE:
                lo, hi = av
                for code in range(lo, hi + 1):
                    chars = (
                        python_fold_closure(chr(code), ascii_only=ctx.ascii_only)
                        if ctx.ignorecase
                        else {chr(code)}
                    )
                    forbidden.update(ord(c) for c in chars if len(c) == 1)
            elif op is sc.CATEGORY:
                forbidden |= _category_codes(av, ctx)
            else:
                raise Unencodable(f"class-op:{op}")
            continue
        if op is sc.LITERAL:
            options.append(_lit(chr(av), ctx))
        elif op is sc.RANGE:
            lo, hi = av
            options.append(_range(chr(lo), chr(hi), ctx))
        elif op is sc.CATEGORY:
            options.append(_category(av, ctx))
        else:
            raise Unencodable(f"class-op:{op}")
    if negate:
        if not saw_member:
            raise Unencodable("empty-class")
        # C1 fold (luna re-gate 3): a unicode negated class excludes only the
        # BMP subset of the forbidden chars — the complement mirror is
        # approximate, so mirror_exact must be False.
        if not ctx.input_ascii:
            ctx.inexact_reasons.add("unicode-negated-class")
        hi = 127 if ctx.input_ascii else 0xFFFF
        return ranges_excluding(forbidden, hi=hi)
    if not options:
        raise Unencodable("empty-class")
    return Union(*options) if len(options) > 1 else options[0]


def _category_codes(av, ctx: _Ctx) -> set[int]:
    """Codepoints matched by a positive category (for negated-class complement)."""
    if av in (sc.CATEGORY_DIGIT,):
        if ctx.ascii_only:
            return set(range(ord("0"), ord("9") + 1))
        return set(range(ord("0"), ord("9") + 1)) | {ord("\u0660")}
    if av in (sc.CATEGORY_NOT_DIGIT,):
        raise Unencodable("negated-shorthand")
    if av in (sc.CATEGORY_SPACE,):
        return {ord(c) for c in _space_chars(ctx)}
    if av in (sc.CATEGORY_NOT_SPACE,):
        raise Unencodable("negated-shorthand")
    if av in (sc.CATEGORY_WORD,):
        if ctx.ascii_only:
            return (
                set(range(ord("a"), ord("z") + 1))
                | set(range(ord("A"), ord("Z") + 1))
                | set(range(ord("0"), ord("9") + 1))
                | {ord("_")}
            )
        # Unicode word — too large for explicit complement; reject.
        raise Unencodable("negated-class")
    if av in (sc.CATEGORY_NOT_WORD,):
        raise Unencodable("negated-shorthand")
    raise Unencodable(f"category:{av}")


def _range(lo: str, hi: str, ctx: _Ctx):
    if ord(lo) > ord(hi):
        raise Unencodable("bad-range")
    if ctx.ignorecase:
        parts = []
        for code in range(ord(lo), ord(hi) + 1):
            parts.append(_lit(chr(code), ctx))
        return Union(*parts)
    return Range(lo, hi)


def _category(av, ctx: _Ctx):
    # CATEGORY_DIGIT, CATEGORY_WORD, CATEGORY_SPACE, and NOT_ variants
    if av in (sc.CATEGORY_DIGIT,):
        return _digit(ctx)
    if av in (sc.CATEGORY_NOT_DIGIT,):
        raise Unencodable("negated-shorthand")
    if av in (sc.CATEGORY_SPACE,):
        return _space(ctx)
    if av in (sc.CATEGORY_NOT_SPACE,):
        raise Unencodable("negated-shorthand")
    if av in (sc.CATEGORY_WORD,):
        return _word(ctx)
    if av in (sc.CATEGORY_NOT_WORD,):
        raise Unencodable("negated-shorthand")
    if av in (sc.CATEGORY_LINEBREAK,):
        return Re("\n")
    raise Unencodable(f"category:{av}")


@lru_cache(maxsize=1)
def _unicode_decimal_codes() -> tuple[int, ...]:
    return tuple(code for code in range(sys.maxunicode + 1) if chr(code).isdecimal())


def _digit(ctx: _Ctx):
    if ctx.ascii_only:
        return Range("0", "9")
    if ctx.exact_unicode_decimal:
        from regexproof.compiler.lower import _codes_to_union

        codes = _unicode_decimal_codes()
        if codes and codes[-1] <= _Z3_ALPHABET_MAX:
            ctx.exact_unicode_decimal_used = True
            return _codes_to_union(list(codes))
    ctx.inexact_reasons.add("unicode-decimal")
    # Unicode decimal digits — include ASCII + a distinguishing probe char.
    # Full Nd category is large; encode ASCII + common extras and document
    # that golden probes cover \\u0660.
    return Union(Range("0", "9"), Re("\u0660"))


def _space_chars(ctx: _Ctx) -> str:
    return _ASCII_WHITESPACE if ctx.ascii_only else _UNICODE_WHITESPACE


def _space(ctx: _Ctx):
    return Union(*[Re(char) for char in _space_chars(ctx)])


def _word(ctx: _Ctx):
    if ctx.ascii_only:
        return Union(Range("a", "z"), Range("A", "Z"), Range("0", "9"), Re("_"))
    ctx.inexact_reasons.add("unicode-word")
    # Unicode word — ASCII + note; full \\w is huge. Include ASCII alnum + _
    # and rely on ascii flag for precise; for unicode default, expand lightly.
    base = Union(Range("a", "z"), Range("A", "Z"), Range("0", "9"), Re("_"))
    return base


def _is_maxrepeat(hi) -> bool:
    return hi is sc.MAXREPEAT or hi == sc.MAXREPEAT or repr(hi) == "MAXREPEAT"


def _repeat(body, lo, hi):
    """Dialect wrapper — behavior owned by ``repeat_z3`` (fix-wave #73)."""
    unbounded = hi is None or _is_maxrepeat(hi)
    return repeat_z3(body, lo, None if unbounded else int(hi))


# Silence unused import warning for wrap helpers re-exported conceptually
_ = wrap_call_kind
