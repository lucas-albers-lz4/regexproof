# Semantics — dialects, `call_kind`, fold closures, shorthands

Z3's regex theory is the **regular-language theory**: languages of strings
over an alphabet. Backtracking engines (Python `re`, JS RegExp, PCRE, sed)
accept a *superset* of syntax but with **operational semantics** (priority
ordering, greediness, backtracking) that matter when you ask questions about
what a match *captures* — not just what matches.

Taxonomy source of truth: `regexproof/kinds.py` (`CALL_KINDS`, `DIALECTS`,
`PROPERTY_KINDS`).

## `call_kind` taxonomy

| `call_kind` | Real API (examples) | Z3 mirror wrapping |
|---|---|---|
| `fullmatch` | Python `re.fullmatch`, JS `^…$` with full-string intent | Bare body (whole-string `InRe`) |
| `match` | Python `re.match` (implicit `^`) | Prefix: `Concat(body, Star(any))` — **not** bare `InRe` |
| `search` | Python `re.search`, JS `RegExp.test` / unanchored RE2 | `Concat(Star(any), body, Star(any))` |
| `exec` | JS `RegExp.exec` (membership + captures) | Same wrap as `search` for membership; captures are string-ops (deferred) |
| `substitution` | `re.sub` / replace | Search-style wrap for “what matches”; replacement is string-ops |

**verified-finding: VF-009** — `InRe` is always whole-string membership.
`re.match(r"AND", "AND foo")` matches while `InRe("AND foo", Re("AND"))` is
unsat. Use `prefix_match()` / compiler `call_kind` wrappers
(`regexproof/compiler/base.py`, `lower.py`).

ECMAScript's `d` flag records match indices. Boolean `search` with `d`
alone uses the ordinary membership language and retains the flag for
native parsing and replay. Index-bearing result shapes and flag
combinations remain outside this compiler path.

Anchors `^` / `$` in the pattern are stripped into metadata and combined with
`call_kind` — do **not** equate “has `^`” with full-string membership when the
call is `search` or `match`.

Go ASCII search supports the unflagged start-or-delimiter form
`(?:^|L)S$` when `L` is one literal and `S` is a supported anchor-free
suffix. The mirror is the union of `S` and `ASCII*·L·S`. Go's final
`$` requires the actual end of input. This lowering validates the original
pattern natively and reports a search-shaped mirror with no global start
anchor.

Unflagged ECMA Boolean `search` over ASCII can lower anchors at the edges of
root alternatives. Each branch is search-wrapped independently, then the
compiler takes their union. An empty branch matches at every position. The
original regexpp AST must confirm that every anchor is the first `^` or last
`$` of a root branch. Anchors inside groups, anchors in the middle of a branch,
and result shapes other than Boolean search stay outside this path.

The single `i` flag is also supported for this root-alternative path when
regexpp confirms no captures. Each branch retains the original non-`u` case
folding. Other flags and non-search calls remain outside this path.

ECMA Boolean `search` over ASCII also accepts the single `m` flag when regexpp
confirms a single root branch with a direct leading `^`, trailing `$`, or both.
The exact body is wrapped with input or line edges. Under ASCII, `^` can follow
CR or LF and `$` can precede CR or LF. The resulting language is search-shaped
even when the source has both assertions.

Unflagged or `i`-only ECMA Boolean `search` over ASCII can also lower a final
noncapturing group with strict `$` first and one single-character delimiter,
or a three-way `D1|$|D2` group. The established A1B `D|$` and `D1|D2|$`
profiles retain their bounded metadata. regexpp must
confirm one root branch, no captures, and no
other input-edge assertions. The body and delimiters are compiled as exact
bare fragments under the original case-fold flag; the search mirror joins
the body to either EOF or a consumed delimiter and trailing text. Other call
kinds and flags remain outside this lowering.

For an `i`-only Boolean `search`, a final captured `([?#/]|$)` or `(\?|$)`
may use the same delimiter-or-EOF language when regexpp confirms one root
branch, a single-character delimiter arm, and no other assertions. Captures
in the body are ignored only for membership; the exact body and delimiter
fragments must compile under the original case fold. Other flags, result
consumers, domains, delimiter forms and anchor placements remain outside this
profile.

For `i`-only ASCII Boolean `search`, regexpp may also confirm the exact
source form `(^|_)body$` with one captured prefix and a nonempty ASCII-letter
body. Each branch is independently parsed with the original case fold as
`^body$` or `_body$`, and their exact search mirrors are unioned. The prefix
capture is discarded for membership; other captures, prefix forms, flags,
domains and result-consuming calls remain outside this path.

Unflagged ECMA Boolean `search` over ASCII also admits the native-validated
root-start form `^body(\/?$|\?)` when the body contains only literal
characters and the displayed suffix is the sole capture and only nested
assertion. The compiler separately parses and lowers the optional-slash
end branch and the question-mark continuation branch, then unions their
search languages. The capture is discarded only because the caller asks a
Boolean question. Other capture placements, flags, call kinds and domains
remain conservative. This is compile-only membership coverage, not a claim
about cache-policy safety or the subject's provenance.

## What carries over 1:1 (membership questions)

| Feature | Z3 encoding |
|---|---|
| literals | `Re(s)` — **literal**, not a pattern parse (`VF-004`) |
| char classes `[a-z]` | `Range` / `Union` |
| alternation / concat | `Union` / `Concat` |
| `*` `+` `{n,m}` | `Star`, `Plus`, `Loop` |
| `?` (optional) | `Union(r, Re(""))` — **not** `z3.Opt` (that is the optimizer class) |
| case-insensitive | **fold closures** per dialect (below) — Z3 has no flag |

## Per-dialect case-fold closures

Implementation: `regexproof/compiler/fold.py`. Closures, not pair lists.

| Dialect | Fold function | Distinguishing probes |
|---|---|---|
| `py_re` (default Unicode) | `python_fold_closure` | **İ** (U+0130) and **ı** (U+0131) fold into `[i]` |
| `py_re` + ASCII/`re.A` | `python_fold_closure(..., ascii_only=True)` | ASCII letter pairs only |
| `re2` | `re2_fold_closure` | İ/ı do **not** fold into `[i]`; residual `x` → `x-flag-unstripped`, `s` → `s-flag` (fail-closed; strip `(?x)` at extract via `strip_verbose_x`) |
| `ecma` (non-`u`) | `js_nonsu_fold_closure` | **ß** does not expand to `SS` (no multi-char folds) |
| `pcre` (encodable subset) | ASCII-style fold when `i` set | Same discipline as ASCII py-re for the subset |
| `java` (initial ASCII subset) | ASCII-style fold when `i` set | Real JDK `Pattern` parse/replay gate; Unicode properties, class intersection, Java-only escapes, unsupported flags, and `$` are rejected |
| `perl` (encodable subset) | ASCII-style fold when `i` set | POSIX `[[:alpha:]]` etc. rewritten; `\K` stripped; lookarounds / `(?{` / `\g{` / `\p{` / `\Q` rejected — see `PERL_REJECT_MARKERS` |
| `yara` | `re2_fold_closure` when `nocase`→`i` | Ascii-domain compile delegates to `compile_re2`; wide domain is NUL-interleaved literals (non-literals reject) |
| `posix-shell` | ASCII-style fold when `i` set (routes through the pcre path, P2b) | BRE/ERE syntax selector travels in the record `shell_flags` (`syntax`/`grep_mode`); BRE backslash-metas `\+ \? \|` are GNU/busybox quantifiers; ERE backslash-metas are literals — see `regexproof/compiler/posix_shell.py` |

**verified-finding: VF-008** — Python vs RE2 divergence on İ/ı is load-bearing
for any cross-dialect “same pattern” claim.

**verified-finding: VF-005** — a containment proof against `Re("bot")` under
`re.I` is a silently narrower language; use `ci()` / dialect fold tables.

Python's terminal `$` can match before a final LF under search or match.
Fullmatch still requires the entire input, and `\Z` requires strict EOF.
The Python compiler rejects multiline mode by default, including the inline
flag. A scoped exception accepts an explicit `re.M` or `re.MULTILINE` Python
`re.compile` declaration only when the extractor records source-local Boolean
`search` consumers. The AST gate accepts direct `if` or `bool(...)` use and a
literal list consumed only by `any(p.search(...) for p in patterns)`. It also
accepts literal `bool(re.search(pattern, subject, re.M))` calls with an
unshadowed native `re` import and builtin `bool`; `re.MULTILINE` is equivalent.
Aliases, rebinding, match-result use and mixed consumers remain untagged. This
`consumer_use` field does not enter the canonical ID and is a use assumption,
not proof about dynamic imports. The compiler independently requires exactly
the `m` flag, a CPython-parsed leading `^`, no other anchors and an exact
Unicode fullmatch mirror for the body. It permits the match to begin at input
start or just after LF, then permits any suffix. CR is not a Python line-start
edge. Other multiline forms stay rejected. This is Boolean membership only;
captures and match spans are not mirrored.
For unflagged Boolean search, two source-level alternatives with independent
`^` and `$` edges can be search-wrapped separately and unioned. This path
requires CPython to parse the original expression and each group-free arm,
and each arm must have an exact Unicode mirror. It preserves final-LF `$`
behavior; groups, complex escapes, extra alternatives, other flags, and
non-search calls remain outside the profile. CPython's factored parse tree
alone does not establish where the source-level alternatives began.

Unflagged Python `search` also recognizes the source shape `(^|D)body$`
for `D` equal to `/` or `_` when CPython confirms the exact prefix group.
The body may contain capturing groups and alternatives of literal characters,
but no assertions, flags, repetitions, or other operators. The body must
compile exactly over Unicode. The mirror unions the input-start body with the
delimiter-prefixed search branch; each keeps Python's final-LF `$` behavior.
Other flags and call kinds remain outside this path. This is Boolean
membership only; it does not mirror capture values.

## `\d` / `\s` / `\w` and line terminators

Compilers expand shorthands to dialect alphabets (see `py_re.py`, `ecma.py`,
`re2.py`, `pcre.py`). Approximate tables for the encodable subset:

| Class | `py_re` (ASCII-bound domain) | `ecma` | `re2` / `pcre` subset |
|---|---|---|---|
| `\d` | `[0-9]` when domain is ASCII; Unicode digits otherwise (state domain!) | `[0-9]` in common subset | `[0-9]` |
| `\w` | ASCII word or Unicode word per flags / domain | JS word class per flags | RE2/PCRE word class in subset |
| `\s` | CPython whitespace, six characters under `re.ASCII` | JS whitespace | dialect whitespace |
| `.` terminators | `\n` (`_PY_LINE_TERMINATORS`) | `\n`, `\r`, U+2028, U+2029 (`JS_TERMINATORS`) | `\n` (`RE2_TERMINATORS` / `PCRE_TERMINATORS`) |
| `[^…]` negated class | ASCII/BMP **range complement** (not `Star(Complement)` — [TRAPS #1](TRAPS.md#1-complement-is-language-complement-not-char-class-negation)) | same | same |
| Scoped `(?i:…)` | via `sre` flag bits when modeled | **reject** `inline-flag` (JS has no scoped flags) | encode via `Folded` + dialect `case_fold` |

Python's scoped ASCII flag changes shorthand categories and folding.
Wildcard and complemented-class bounds use the declared input domain.
For ASCII input that domain is U+0000–U+007F, including NUL.
A scoped Unicode case-fold override within ASCII input retains inexact
metadata pending full native fold parity.

Positive Python `\s` and classes containing it include the CPython Unicode
whitespace set by default, including U+001C–U+001F. Negated Unicode classes
still use a BMP-bounded complement and carry inexact mirror metadata.

Positive CPython Unicode `\d` uses contiguous decimal-digit ranges
when the pattern body consists of supported positive atoms that fit
the solver alphabet. This applies to genuine `fullmatch`, including redundant top-level anchors,
and to `search` or `match` with explicit top-level start and end anchors.
For anchored `search` and `match` calls, `$` also permits a final LF and `\Z` requires
strict end of input. The compiler records U+2FFFF as the solver alphabet's
upper limit. Native replay must check representability before converting
outside input to a Z3 string. CPython minor and Unicode database versions
participate in the mirror cache key. Calls with unrestricted text padding,
internal assertions, complements and case folding retain their approximation gates.

Unflagged ECMA membership can lower the positive pairs `[\s\S]` and `[\w\W]`,
in either order, to the full ASCII character range U+0000–U+007F. This path
requires ASCII input, a successful original-pattern regexpp parse, and source
whose escapes and quantifiers the shared parser can interpret. It applies to
ordinary `search`, `match`, and `fullmatch` mirrors. Capture results, replacement
output, and flagged expressions stay outside this admission path.

Go can lower `\D`, `\S`, and `\W` inside positive character classes on
the ASCII input domain. This path uses the original Go pattern for native
syntax validation and complements the Go shorthand over U+0000–U+007F.
Folded classes and expressions with unsupported escape or POSIX class
syntax remain outside this admission path.

Go boolean search can lower one leading `(?i)` directive for ASCII input
and supported ASCII pattern atoms. The compiler validates the original
expression with Go and applies case folding to the body while retaining
the original source and flags. The ordinary search wrapper retains Go's
strict end-of-input `$` behavior. Additional inline modes, Unicode atoms,
word assertions, ambiguous literal braces, and syntax outside the shared
parser remain outside this path.

Go Boolean search also supports one leading `(?s)` on the same ASCII source
profile. The original Go expression passes native parsing, and each wildcard
matches every ASCII character, including LF. Literal dots, character classes,
anchor handling, and the original source and flags retain their usual meanings.

**verified-finding: VF-006** — Unicode-aware Python classes vs ASCII Z3
mirrors can yield false safety (`\b`) or false findings (`\d`). Declare
`input_domain` and use `--require-domain` when proving ASCII-only boundaries.

## What does NOT carry over

| Feature | Problem | Workaround |
|---|---|---|
| Lookahead / lookbehind | not in regular-language theory | string ops or Z3-Noodler `re.from_ecma2020` (JS) |
| Backreferences | not regular | ReDoS / behavioral tooling (`docs/REDOS.md`) |
| Capture position / greediness | membership ignores match position | `IndexOf` / `SubString` (P3 pattern) |
| `re.sub` / `replace_all` | unsupported in stock z3 | string ops / unroll |
| Search-wrapped **shape-5** gap queries | Z3 times out / `unknown` | compile R1/R2 as `fullmatch` + tight length (`VF-007`) |

## Ground truth beats assumptions

Wherever match *position* or *capture* matters, run the real engine on
witnesses. Mirror the `call_kind` the code actually uses. See
`docs/REPORTING.md` and `--require-ground-truth`.

## ModSecurity negation

Negated `@rx` / selectors are **never** silent-positive. Per-dialect policy
table: [`docs/NEGATION.md`](NEGATION.md) / `regexproof.batch.negation_policy`.

## Java dialect and prior PCRE approximation (Wave 4 / #133)

Java `Pattern.compile` sites remain counted as dialect label `java` on the P1
probe path. The native `java` compiler currently accepts a deliberately narrow
ASCII subset and validates it against `java.util.regex.Pattern` via
`helpers/java`; it does not change existing records tagged `approximation:
java→pcre`. `$` is rejected because Java accepts a match before either CR or
LF while the shared lowerer only models the LF case. The corpus-wave-4 survey
records the earlier pcre approximation and its boundaries:
[`sweep/corpus-wave4/java-features.md`](../sweep/corpus-wave4/java-features.md).
Extracted sites use `call_kind=fullmatch` to mirror
`Pattern.matcher(value).matches()` (HtmlPolicyBuilder attribute policies).
Unicode `\p{…}`, `\Q…\E` quote escapes, truncated/unbalanced literals, and
`"…" + "…"` concatenations (not folded) reject — never silent widen
([#103](https://github.com/lucas-albers-lz4/regexproof/issues/103)).
The current extractor still emits the prior `java→pcre` records. Treat native
compilation as a candidate check until each record is re-extracted with its
original Java call site, accepted by the native compiler, and differentially
replayed against the pinned JDK over its declared input domain. Do not add a
PCRE fallback for native rejects. The native parser also intentionally rejects
valid Java constructs it cannot lower, including possessive quantifiers,
atomic/named groups, control/octal/Unicode escapes, `\R`, and `\X`; the
compiler tests assert these stay fail-closed. Hex escapes `\xhh` and `\x{…}`
are lowered as literals and have JDK replay coverage.

## Practical rules

1. **Ask the question the code asks** (`call_kind` first).
2. **Restrict the alphabet to the input domain** and declare it.
3. **Lookahead?** Prefer string-ops rewrite; use Noodler when you prove JS as written.
4. **Capture correctness** is string-ops, never pure membership.
