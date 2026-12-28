"""Go RE2 dialect compiler — go-re2 helper for parse+replay + Z3 lower."""

from __future__ import annotations

import json
import os
import re
import subprocess
from dataclasses import replace
from pathlib import Path

from z3 import Concat, Range, Re, Star, Union

from regexproof.compiler import simple_parse as sp
from regexproof.compiler.base import (
    CompileResult,
    DialectSpec,
    Unencodable,
    compile_dialect_template,
    composite_meta,
    helper_gate_missing,
)
from regexproof.compiler.fold import re2_fold_closure
from regexproof.compiler.pcre_strip import strip_language_transparent
from regexproof.compiler.reject_markers import unicode_prop_unencodable

HELPER_DIR = Path(__file__).resolve().parents[2] / "helpers" / "go-re2"
DEFAULT_MAX_LENGTH = 256
HELPER_TIMEOUT_S = 30
RE2_TERMINATORS = frozenset(["\n"])
_RE2_SPACE_CHARS = " \t\n\f\r"
# The shared parser treats unrecognized escapes as literals and does not lower
# POSIX character classes. Limit the ASCII special cases to the escape forms
# the parser handles.
_ASCII_CLASS_SOURCE = re.compile(
    r"(?:[^\\]|\\(?:[dDwWsSntr\\.^$*+?()[\]{}|]|x[0-9a-fA-F]{2}))*"
)

# Go treats leading-zero counts as literal text, and allows a literal "]"
# as the first class member. Keep the new path within the shared grammar.
_REPEAT_COUNT = r"(?:0|[1-9][0-9]*)"
_ASCII_LEADING_MODE_SOURCE = re.compile(
    rf"(?:[^\\[{{}}]|\[(?!\^?\])|\{{{_REPEAT_COUNT}(?:,{_REPEAT_COUNT}?)?\}}|"
    r"\\(?:[dDwWsSntr\\.^$*+?()[\]{}|]|x[0-7][0-9a-fA-F]))*"
)

_START_OR_LITERAL = re.compile(
    r"\(\?:\^\|([^\\.^$*+?()\[\]{}|]|\\[\\.^$*+?()\[\]{}|])\)"
)


def _helper_bin() -> Path:
    env = os.environ.get("REGEXPROOF_GO_RE2")
    if env:
        candidate = Path(env).expanduser().resolve()
        allowed = HELPER_DIR.resolve()
        if not candidate.is_relative_to(allowed):
            raise ValueError(
                f"REGEXPROOF_GO_RE2 must resolve under {allowed}, got {candidate}"
            )
        return candidate
    local = HELPER_DIR / "go-re2"
    if local.is_file():
        return local
    return HELPER_DIR / "go-re2"


def ensure_built() -> Path:
    binary = _helper_bin()
    if binary.is_file():
        return binary
    subprocess.run(
        ["go", "build", "-o", str(binary), "."],
        cwd=str(HELPER_DIR),
        check=True,
        shell=False,
        timeout=HELPER_TIMEOUT_S,
    )
    return binary


def parse_with_helper(pattern: str) -> dict:
    try:
        binary = ensure_built()
    except FileNotFoundError:
        return helper_gate_missing("go-re2")
    except subprocess.CalledProcessError:
        return helper_gate_missing("go-re2")
    except subprocess.TimeoutExpired:
        return {"ok": False, "unencodable_reason": "timeout", "error": "timeout"}
    except ValueError:
        # REGEXPROOF_GO_RE2 outside helpers/go-re2/ — treat as unavailable.
        return helper_gate_missing("go-re2")
    try:
        proc = subprocess.run(
            [str(binary), "parse", pattern],
            capture_output=True,
            text=True,
            shell=False,
            check=False,
            timeout=HELPER_TIMEOUT_S,
        )
    except subprocess.TimeoutExpired:
        return {"ok": False, "unencodable_reason": "timeout", "error": "timeout"}
    try:
        return json.loads(proc.stdout.strip() or "{}")
    except json.JSONDecodeError:
        return {"ok": False, "error": proc.stderr}


def _raise_from_gate(gate: dict) -> None:
    """Map a fail-closed helper gate to Unencodable (including timeout)."""
    if gate.get("ok") is not False:
        return
    err = str(gate.get("error") or "")
    helper = str(gate.get("helper") or "")
    ureason = gate.get("unencodable_reason")
    if ureason == "timeout" or err == "timeout":
        raise Unencodable("timeout")
    if helper.endswith("-missing") or "helper unavailable" in err:
        raise Unencodable("helper-unavailable")
    # Go RE2 caps repeats at 1000 — classify so wave gates don't treat
    # this as an unclassified parse-error (e.g. Nosey Parker `{20,1024}`).
    if "invalid repeat count" in err:
        raise Unencodable("repeat-count")
    raise Unencodable("parse-error")


def _compile_prefix_alternative(
    result: CompileResult, spec: DialectSpec, max_length: int
) -> CompileResult:
    """Lower unflagged ASCII search for a start-or-delimiter suffix."""
    pattern = result.pattern
    prefix = _START_OR_LITERAL.match(pattern)
    if prefix is None or not pattern.endswith("$"):
        return result
    suffix = pattern[prefix.end() : -1]
    try:
        body = sp.parse_pattern(suffix)
    except Unencodable:
        return result
    items = body.items if isinstance(body, sp.Seq) else (body,)
    if not items or not all(
        isinstance(item, (sp.Lit, sp.Cls))
        or (isinstance(item, sp.Repeat) and isinstance(item.item, sp.Cls))
        for item in items
    ):
        return result

    # The baseline helper validates stripped syntax. Check the original Go
    # expression before admitting a previously rejected pattern.
    gate = parse_with_helper(pattern)
    if gate.get("ok") is not True:
        try:
            _raise_from_gate(gate)
        except Unencodable as exc:
            return replace(result, unencodable_reason=exc.reason)
        return result

    compiled = compile_dialect_template(suffix, "", "fullmatch", spec=spec, max_length=max_length)
    if compiled.mirror_exact is not True or not compiled.fullmatch_shaped:
        return result

    # Go's unflagged $ is strict EOF. The start arm requires the whole
    # input to match S, while the delimiter arm admits an ASCII prefix.
    delimiter = prefix.group(1)[-1]
    preceded = Concat(Star(Range(chr(0), chr(127))), Re(delimiter), compiled.mirror)
    return replace(
        result,
        mirror=Union(compiled.mirror, preceded),
        unencodable_reason=None,
        meta=composite_meta(
            leading_caret=False,
            trailing_dollar=True,
            word_boundary_wrap=False,
            wrap_kind="search",
            mirror_exact=True,
        ),
    )


def compile_re2(
    pattern: str,
    flags: str = "",
    call_kind: str = "search",
    *,
    max_length: int = DEFAULT_MAX_LENGTH,
    allow_ascii_complemented_classes: bool = False,
    allow_ascii_prefix_alternative: bool = False,
    allow_ascii_leading_ignorecase: bool = False,
    allow_ascii_leading_dotall: bool = False,
) -> CompileResult:
    """Compile a Go-RE2 pattern to a Z3 mirror.

    Fail-closed on residual ``x`` (``x-flag-unstripped``) and ``s``
    (``s-flag``). Verbose ``(?x)`` must be stripped at extraction via
    ``strip_verbose_x``. The ASCII Go search path supports a single leading
    ``(?s)`` directive in native source.
    """

    def flag_reject(fl: str) -> None:
        if "x" in fl:
            raise Unencodable("x-flag-unstripped")
        if "s" in fl:
            raise Unencodable("s-flag")
        if "m" in fl:
            raise Unencodable("m-flag")

    def helper_gate(stripped: str, _flags: str) -> dict:
        return parse_with_helper(stripped)

    spec = DialectSpec(
        dialect="re2",
        declared_domain="ascii",
        default_max_length=DEFAULT_MAX_LENGTH,
        terminators=RE2_TERMINATORS,
        space_chars=_RE2_SPACE_CHARS,
        trailing_dollar_nl=False,
        allow_ascii_word_boundary=True,
        strip_fn=strip_language_transparent,
        local_reject_fn=unicode_prop_unencodable,
        flag_reject_fn=flag_reject,
        helper_gate_fn=helper_gate,
        raise_from_gate_fn=_raise_from_gate,
        fold_fn=re2_fold_closure,
        case_fold_fn=re2_fold_closure,
    )
    directive = pattern[:4]
    ignorecase = allow_ascii_leading_ignorecase and directive == "(?i)"
    dotall = allow_ascii_leading_dotall and directive == "(?s)"
    body = pattern[4:]
    if (
        (ignorecase or dotall)
        and not flags
        and call_kind == "search"
        and len(pattern) <= max_length
        and pattern.isascii()
        and "\x00" not in pattern
        and "[:" not in pattern
        and _ASCII_LEADING_MODE_SOURCE.fullmatch(body) is not None
    ):
        def validate_original_mode(_body: str, _flags: str) -> None:
            gate = parse_with_helper(pattern)
            _raise_from_gate(gate)
            if gate.get("ok") is not True:
                raise Unencodable("parse-error")

        # A leading directive covers the entire Go expression. Dot-all
        # removes the wildcard's LF exclusion. Keep the original source and
        # flags for replay and indexing.
        compiled = compile_dialect_template(
            body,
            "i" if ignorecase else "",
            call_kind,
            spec=replace(
                spec,
                terminators=frozenset() if dotall else RE2_TERMINATORS,
                strip_fn=None,
                helper_gate_fn=validate_original_mode,
                parse_kwargs={"allow_scoped_i": False},
            ),
            max_length=max_length,
        )
        if not compiled.encodable or compiled.mirror_exact is True:
            return replace(compiled, pattern=pattern, flags=flags)

    result = compile_dialect_template(
        pattern, flags, call_kind, spec=spec, max_length=max_length
    )
    if (
        result.unencodable_reason not in {"negated-shorthand", "per-alternative-anchor"}
        or flags
        or not pattern.isascii()
        or "[:" in pattern
        or _ASCII_CLASS_SOURCE.fullmatch(pattern) is None
    ):
        return result

    if result.unencodable_reason == "per-alternative-anchor":
        if allow_ascii_prefix_alternative and call_kind == "search":
            return _compile_prefix_alternative(result, spec, max_length)
        return result
    if not allow_ascii_complemented_classes:
        return result

    # The ordinary path validates after syntax stripping. New admissions
    # also require the original source to compile under native Go semantics.
    def validate_original(_stripped: str, _flags: str) -> dict:
        return parse_with_helper(pattern)

    return compile_dialect_template(
        pattern,
        flags,
        call_kind,
        spec=replace(
            spec,
            allow_ascii_complemented_classes=True,
            helper_gate_fn=validate_original,
        ),
        max_length=max_length,
    )



def replay_argv(pattern: str, flags: str) -> list[str]:
    try:
        binary = ensure_built()
    except FileNotFoundError as exc:
        raise RuntimeError("go-re2 helper unavailable") from exc
    except subprocess.CalledProcessError as exc:
        raise RuntimeError("go-re2 helper build failed") from exc
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError("go-re2 helper build timed out") from exc
    except ValueError as exc:
        raise RuntimeError(str(exc)) from exc
    return [str(binary), "match", pattern, flags]


def helper_used_for_parse_and_replay() -> bool:
    gate = parse_with_helper("a+")
    if gate.get("helper") != "go-re2" or gate.get("ok") is not True:
        return False
    try:
        binary = ensure_built()
    except Exception:
        return False
    try:
        proc = subprocess.run(
            [str(binary), "match", "a+", ""],
            input="aaa",
            capture_output=True,
            text=True,
            shell=False,
            check=False,
            timeout=HELPER_TIMEOUT_S,
        )
    except subprocess.TimeoutExpired:
        return False
    return proc.returncode == 0
