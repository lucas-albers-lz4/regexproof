#!/usr/bin/env node
/**
 * ECMA regex parse helper via regexpp (Phase 1).
 * Usage: node parse.mjs <pattern> <flags> [--ascii-multiline-search]
 * Prints JSON {ok, ast_type} or {ok:false, error, unencodable_reason}.
 */
import { parseRegExpLiteral, visitRegExpAST } from "regexpp";

const pattern = process.argv[2] ?? "";
const flags = process.argv[3] ?? "";
const multilineSearch = flags === "m" && process.argv[4] === "--ascii-multiline-search";

const rejectFlags = new Set(["u", "v", "m", "g", "y"]);
for (const f of flags) {
  if (rejectFlags.has(f) && !(f === "m" && multilineSearch)) {
    console.log(
      JSON.stringify({
        ok: false,
        unencodable_reason: f === "u" || f === "v" ? `${f}-flag` : f === "m" ? "m-flag" : "stateful",
        error: `rejected flag ${f}`,
      }),
    );
    process.exit(1);
  }
}

try {
  const literal = `/${escapeForLiteral(pattern)}/${flags}`;
  const ast = parseRegExpLiteral(literal);
  const reason = findReject(ast.pattern);
  if (reason) {
    console.log(JSON.stringify({ ok: false, unencodable_reason: reason }));
    process.exit(1);
  }
  console.log(
    JSON.stringify({
      ok: true,
      helper: "ecma-regexpp",
      ast_type: ast.type,
      flags: ast.flags.raw,
      structure: structureReport(ast.pattern),
    }),
  );
} catch (err) {
  console.log(
    JSON.stringify({
      ok: false,
      unencodable_reason: "parse-error",
      error: String(err.message || err),
    }),
  );
  process.exit(1);
}

// Escape only *unescaped* slashes; existing escape sequences (including `\/`)
// pass through verbatim. Escaping `\` first would corrupt source-text
// semantics (`\d` would become `\\d` — literal backslash + "d").
function escapeForLiteral(p) {
  let out = "";
  for (let i = 0; i < p.length; i++) {
    if (p[i] === "\\" && i + 1 < p.length) {
      out += p[i] + p[i + 1];
      i++;
    } else if (p[i] === "/") {
      out += "\\/";
    } else {
      out += p[i];
    }
  }
  return out;
}

function findReject(node, seen = new Set()) {
  if (!node || typeof node !== "object") return null;
  // regexpp ASTs are cyclic (parent / Backreference.resolved back-edges) —
  // without a visited set this walk overflows the stack on every pattern.
  if (seen.has(node)) return null;
  seen.add(node);
  if (node.type === "Assertion") {
    if (node.kind === "lookahead" || node.kind === "lookbehind") return "lookaround";
    // word/start/end: handled in compiler (ASCII edge \b encode; mid-pattern
    // \b and \B are honest rejects there — TRAPS #25).
    if (node.kind === "word" || node.kind === "start" || node.kind === "end") return null;
  }
  if (node.type === "Backreference") return "backref";
  for (const v of Object.values(node)) {
    if (Array.isArray(v)) {
      for (const item of v) {
        const r = findReject(item, seen);
        if (r) return r;
      }
    } else if (v && typeof v === "object") {
      const r = findReject(v, seen);
      if (r) return r;
    }
  }
  return null;
}

// Per-alternative structural facts for the D7 registration gate (design #213
// S1 + S1-parser). Facts are AST-derived (never string-regex on the pattern):
// each alternative reports whether it is fully anchored (^ first, $ last), has
// a leading/trailing `.*` wrap element, and how many top-level alternatives
// exist (top-level alternation is a registration-check input).
function dotStar(el) {
  return (
    el &&
    el.type === "Quantifier" &&
    el.min === 0 &&
    el.max === Infinity &&
    el.element &&
    el.element.raw === "."
  );
}

function structureReport(pattern) {
  return {
    alternatives: pattern.alternatives.map((alt) => {
      const els = alt.elements;
      const first = els[0];
      const last = els[els.length - 1];
      return {
        leading_anchor:
          first && first.type === "Assertion" && first.kind === "start",
        trailing_anchor:
          last && last.type === "Assertion" && last.kind === "end",
        leading_dotstar: dotStar(first),
        trailing_dotstar: dotStar(last),
        element_count: els.length,
      };
    }),
    top_level_alternation: pattern.alternatives.length > 1,
    root_search_edge_anchors:
      (multilineSearch || pattern.alternatives.length > 1) && hasOnlyRootSearchEdgeAnchors(pattern),
    root_search_capture_free: hasNoCaptures(pattern),
    prefix_search: prefixSearchShape(pattern),
    captured_prefix_search: capturedPrefixSearchShape(pattern),
    suffix_search: suffixSearchShape(pattern),
    terminal_search: terminalSearchShape(pattern),
    captured_terminal_search: capturedTerminalSearchShape(pattern),
    nested_suffix_search: nestedSuffixSearchShape(pattern),
  };
}

function hasNoCaptures(pattern) {
  let capture = false;
  visitRegExpAST(pattern, {
    onCapturingGroupEnter() { capture = true; },
  });
  return !capture;
}

// Boolean root-start search with the observed capturing suffix
// (optional slash + EOF) | question mark. The capture is discarded only by
// the Boolean compiler path. Keep body and suffix structure character-only
// so the branch projections cannot change precedence or assertion scope.
function nestedSuffixSearchShape(pattern) {
  if (pattern.alternatives.length !== 1) return null;
  const elements = pattern.alternatives[0].elements;
  if (elements.length < 3) return null;
  const start = elements[0];
  const group = elements.at(-1);
  if (start?.type !== "Assertion" || start.kind !== "start"
      || group?.type !== "CapturingGroup" || group.alternatives.length !== 2) return null;
  const body = elements.slice(1, -1);
  if (body.some((node) => node.type !== "Character")) return null;
  const left = group.alternatives[0].elements;
  const right = group.alternatives[1].elements;
  if (left.length !== 2 || right.length !== 1) return null;
  const optional = left[0];
  const end = left[1];
  const question = right[0];
  if (optional.type !== "Quantifier" || optional.min !== 0 || optional.max !== 1
      || optional.element?.type !== "Character" || optional.element.value !== 47
      || end.type !== "Assertion" || end.kind !== "end"
      || question.type !== "Character" || question.value !== 63) return null;
  let captures = 0;
  let otherAssertion = false;
  visitRegExpAST(pattern, {
    onCapturingGroupEnter() { captures++; },
    onAssertionEnter(node) {
      if (node !== start && node !== end) otherAssertion = true;
    },
  });
  if (captures !== 1 || otherAssertion) return null;
  return {
    body: body.map((node) => node.raw).join(""),
    slash: optional.element.raw,
    question: question.raw,
  };
}

// Boolean search with one terminal noncapturing group containing exactly one
// strict EOF assertion and one or two single-character consuming alternatives.
// The group may order those branches either way. Captures and every other
// input-edge assertion remain outside this shape.
function terminalSearchShape(pattern) {
  if (pattern.alternatives.length !== 1) return null;
  const elements = pattern.alternatives[0].elements;
  if (elements.length < 2) return null;
  const last = elements.at(-1);
  if (last?.type !== "Group" || ![2, 3].includes(last.alternatives.length)) return null;
  const branches = last.alternatives.map((alt) => alt.elements);
  if (branches.some((branch) => branch.length !== 1)) return null;
  const ends = branches.map((branch) => branch[0]).filter(
    (node) => node.type === "Assertion" && node.kind === "end",
  );
  if (ends.length !== 1) return null;
  // The established A1B path owns D|$ and D1|D2|$ with bounded metadata.
  // The measured terminal shapes place EOF first or between delimiters.
  if (branches.length === 2 && branches[0][0] !== ends[0]) return null;
  if (branches.length === 3 && branches[1][0] !== ends[0]) return null;
  const delimiters = branches.map((branch) => branch[0]).filter((node) => node !== ends[0]);
  if (delimiters.some((node) => !["Character", "CharacterClass", "CharacterSet"].includes(node.type))) return null;
  if (delimiters.some((node) => node.type === "CharacterSet" && (node.kind !== "space" || node.negate))) return null;
  let otherAnchor = false;
  let capture = false;
  visitRegExpAST(pattern, {
    onAssertionEnter(node) {
      if ((node.kind === "start" || node.kind === "end") && node !== ends[0]) otherAnchor = true;
    },
    onCapturingGroupEnter() { capture = true; },
  });
  if (otherAnchor || capture) return null;
  return {
    body: elements.slice(0, -1).map((node) => node.raw).join(""),
    delimiters: delimiters.map((node) => node.raw),
  };
}

// A Boolean-only captured terminal D|$ group. The observed i-flag callers
// use [? # /] or a literal question mark as D. Other assertions are outside
// this profile; captures in the body are harmless only to Boolean membership.
function capturedTerminalSearchShape(pattern) {
  if (pattern.alternatives.length !== 1) return null;
  const elements = pattern.alternatives[0].elements;
  if (elements.length < 2) return null;
  const group = elements.at(-1);
  if (group?.type !== "CapturingGroup" || group.alternatives.length !== 2) return null;
  const left = group.alternatives[0].elements;
  const right = group.alternatives[1].elements;
  if (left.length !== 1 || right.length !== 1) return null;
  const delimiter = left[0];
  const end = right[0];
  const routeClass = delimiter.type === "CharacterClass" && !delimiter.negate
    && delimiter.elements.length === 3
    && delimiter.elements.every((node) => node.type === "Character")
    && new Set(delimiter.elements.map((node) => node.value)).size === 3
    && delimiter.elements.every((node) => [35, 47, 63].includes(node.value));
  if (!routeClass && !(delimiter.type === "Character" && delimiter.value === 63)) return null;
  if (end.type !== "Assertion" || end.kind !== "end") return null;
  let otherAssertion = false;
  visitRegExpAST(pattern, {
    onAssertionEnter(node) {
      if (node !== end) otherAssertion = true;
    },
  });
  if (otherAssertion) return null;
  return {
    body: elements.slice(0, -1).map((node) => node.raw).join(""),
    delimiters: [delimiter.raw],
  };
}

// A single root branch may start with (?:^|D), where D consumes exactly one
// character. Keep line-delimiter and capture consumers outside this Boolean
// slice. Report AST slices only; the compiler independently compiles both
// slices as bare languages. No other assertions may occur in this shape.
function prefixSearchShape(pattern) {
  if (pattern.alternatives.length !== 1) return null;
  const elements = pattern.alternatives[0].elements;
  const group = elements[0];
  if (group?.type !== "Group" || group.alternatives.length !== 2) return null;
  const start = group.alternatives[0].elements;
  const delimiter = group.alternatives[1].elements;
  if (start.length !== 1 || start[0].type !== "Assertion" || start[0].kind !== "start") return null;
  if (delimiter.length !== 1 || !["Character", "CharacterClass"].includes(delimiter[0].type)) return null;
  if (delimiter[0].type === "Character" && [10, 13, 0x2028, 0x2029].includes(delimiter[0].value)) return null;
  const trailing = elements.at(-1);
  const strictEnd = trailing?.type === "Assertion" && trailing.kind === "end";
  const body = elements.slice(1, strictEnd ? -1 : undefined);
  if (body.length === 0) return null;
  let otherAnchor = false;
  let capture = false;
  visitRegExpAST(pattern, {
    onAssertionEnter(node) {
      if ((node.kind === "start" || node.kind === "end")
        && node !== start[0] && !(strictEnd && node === trailing)) {
        otherAnchor = true;
      }
    },
    onCapturingGroupEnter() {
      capture = true;
    },
  });
  if (otherAnchor || capture) return null;
  return {
    delimiter: delimiter[0].raw,
    body: body.map((node) => node.raw).join(""),
    strict_end: strictEnd,
  };
}

// The pinned Boolean i-only captured prefix has one literal underscore arm,
// a literal ASCII letter body and a strict terminal end assertion. Report
// the body only after regexpp validates the complete original expression.
function capturedPrefixSearchShape(pattern) {
  if (pattern.alternatives.length !== 1) return null;
  const elements = pattern.alternatives[0].elements;
  if (elements.length < 3) return null;
  const group = elements[0];
  const end = elements.at(-1);
  if (group?.type !== "CapturingGroup" || group.raw !== "(^|_)" ||
      end?.type !== "Assertion" || end.kind !== "end" || end.raw !== "$") return null;
  const body = elements.slice(1, -1);
  if (!body.every((node) => node.type === "Character" && node.raw.length === 1 &&
      ((node.value >= 65 && node.value <= 90) || (node.value >= 97 && node.value <= 122)))) return null;
  return { body: body.map((node) => node.raw).join("") };
}

// The terminal group consumes one delimiter character or asserts strict EOF.
// Keep the exact observed branch order D|$ and D|$|D; no captures, repeated
// assertions, or interior edge assertions are admitted.
function suffixSearchShape(pattern) {
  if (pattern.alternatives.length !== 1) return null;
  const elements = pattern.alternatives[0].elements;
  if (elements.length < 3) return null;
  const first = elements[0];
  const last = elements.at(-1);
  if (first?.type !== "Group" || first.alternatives.length !== 2 || last?.type !== "Group") return null;
  const start = first.alternatives[0].elements;
  const left = first.alternatives[1].elements;
  if (start.length !== 1 || start[0].type !== "Assertion" || start[0].kind !== "start") return null;
  if (left.length !== 1 || !["Character", "CharacterClass"].includes(left[0].type)) return null;
  if (left[0].type === "Character" && [10, 13, 0x2028, 0x2029].includes(left[0].value)) return null;
  if (![2, 3].includes(last.alternatives.length)) return null;
  const branches = last.alternatives.map((alt) => alt.elements);
  if (branches.some((branch) => branch.length !== 1)) return null;
  const end = branches[1][0];
  if (end.type !== "Assertion" || end.kind !== "end") return null;
  const right = branches.filter((_, index) => index !== 1).map((branch) => branch[0]);
  if (right.some((node) => !["Character", "CharacterClass", "CharacterSet"].includes(node.type))) return null;
  if (right.some((node) => node.type === "CharacterSet" && (node.kind !== "space" || node.negate))) return null;
  let otherAnchor = false;
  let capture = false;
  visitRegExpAST(pattern, {
    onAssertionEnter(node) {
      if ((node.kind === "start" || node.kind === "end") && node !== start[0] && node !== end) {
        otherAnchor = true;
      }
    },
    onCapturingGroupEnter() { capture = true; },
  });
  if (otherAnchor || capture) return null;
  return {
    prefix_delimiter: left[0].raw,
    body: elements.slice(1, -1).map((node) => node.raw).join(""),
    suffix_delimiters: right.map((node) => node.raw),
  };
}

function hasOnlyRootSearchEdgeAnchors(pattern) {
  const edges = new Set();
  for (const { elements } of pattern.alternatives) {
    const first = elements[0];
    const last = elements[elements.length - 1];
    if (first?.type === "Assertion" && first.kind === "start") edges.add(first);
    if (last?.type === "Assertion" && last.kind === "end") edges.add(last);
  }
  if (!edges.size) return false;

  let onlyEdges = true;
  visitRegExpAST(pattern, {
    onAssertionEnter(node) {
      if ((node.kind === "start" || node.kind === "end") && !edges.has(node)) {
        onlyEdges = false;
      }
    },
  });
  return onlyEdges;
}
