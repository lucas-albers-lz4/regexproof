# Compiler follow-up on the 30-r4 cohort

The frozen baseline found three new rejection labels in the increment. Its
exactness metadata also identified 658 encodable Python sites with inexact
mirrors. Review of the pinned OpenMed source identified a concrete proof
blocked by the approximate positive Unicode whitespace class. The first fix
therefore targets positive CPython whitespace and retains the existing
fail-closed treatment for the newly measured anchor and shorthand cases.

## Python whitespace

The report's baseline compiler revision is `e27b86a`. The follow-up compiler
revision is `e1c5162`. Re-extracting and compiling the same eight Python
repositories reconciled all 1,823 ordered site identities and produced
[147 additional exact mirrors](python-whitespace-delta.json). The exact total
rose from 573 to 720. Encodable sites stayed at 1,231 and the rejection
histograms were identical. These are compiler metadata counts under the
declared domains.

The regression test compares the one-character language to CPython `re`
across every code point supported by Python. It tests both a standalone
whitespace class and a mixed class, with and without `re.ASCII`. Negated
Unicode classes retain their inexact classification.

## OpenMed source check

At the frozen OpenMed pin, `validate_iban` removes whitespace and hyphens
before uppercasing, the IBAN grammar, and the MOD-97 computation. The patched
mirror passed the per-token BMP check. Removing the hyphen from the deletion
set triggered the expected mutation failure. CPython 3.12.3 matched the
independent deletion rule on all BMP code points and 1,003 synthetic strings.
This was a compiler and native-engine spike. Product contract adoption,
a registered IBAN proof, and a conversion ledger row remain pending.

The source review also examined BIC whitespace normalization, ABHA separator
removal and the UK NINO separator policy in the same provider module. The
BIC path lacks the IBAN checksum consumer. ABHA and NINO implement different
format policies.

## New rejection categories

The synthetic native-engine checks establish that the Go complemented
shorthand classes are accepted with the expected ASCII membership. A
narrow Go lowering is the next candidate for design and exactness tests.
For ECMA internal anchors and Go per-alternative anchors, retain the current
rejection until the compiler can preserve the position and branch semantics.

## Corpus screening

| Candidate | Evidence and disposition |
|---|---|
| ali-oss | Exact-pin probe found 132 ECMA sites and a public bucket-name validator. Keep as a candidate for the admission gate. Its independent proof timed out. |
| Atmos | Prior exact-pin probe found 508 sites and a reviewed Go boundary. Keep as a candidate for the admission gate. Its decision is still a draft. |
| SmolLM | Prior source review recommended no-go because the examined regexes handled internal logic or optional data hygiene. |
| Bahmni apps | Prior source review recommended no-go for this workflow after reviewing dynamic search patterns and template placeholders. |

Visulima already contributed to 30-r4 and cannot serve as an independent
scout. Pass Culture was admitted but failed the Python inventory limit at
its frozen pin. Neither is an addition to the next manifest.

The screened GO non-rules list yielded no independent shell candidate.
JARVIS has ledger-to-probe pin drift, and the other Python candidates still
need boundary screening. A new shell or Python cohort is pending an eligible
pinned candidate.

The Go follow-up implements positive complemented shorthand within its
declared ASCII input domain. All 368 site identities in the eight frozen Go
repositories reconciled. Exact mirrors increased from 242 to 243, with
inexact mirrors holding at three. The one admission replaced a
`negated-shorthand` rejection. Both branch-anchor rejections remained and the
run recorded zero operational failures. Native regression tests compare the
one-character language for each shorthand and the combined whitespace
wildcard across all ASCII code points.

## Go start-or-delimiter follow-up

Both branch-anchor rejections share the grammar `(?:^|L)S$`, where `L` is
one literal and `S` is an anchor-free suffix. The narrow Go ASCII search
lowering covers `S ∪ ASCII*·L·S` and checks the original source with the Go
parser. The final anchor requires strict end of input. Fixtures for folded,
non-ASCII, non-search, and general branch-anchor cases verify that those cases
retain the prior rejection behavior.

The [Go stratum rerun](go-prefix-alternative-delta.json) at compiler revision
`db36e97` reconciled all 368 ordered identities across the eight frozen Go pins
with zero operational failures. Both branch-anchor rows moved to exact
mirrors. The Go total increased from 243 to 245 exact mirrors from the
integrated baseline. The run changed only the two measured Go compiler
outcomes. It did not recompute cohort saturation.

On Go 1.27.4 and Z3 5.0.0, the production mirror agreed with native Go on
7,556 synthetic comparisons. A test mirror with the delimiter arm's prefix
omitted disagreed on 44 inputs. The focused suites passed 92 tests.
