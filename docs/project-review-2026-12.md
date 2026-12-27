# Project review, December 2026

**Prioritize repeat use of a reviewed gate in a consumer repository.** Keep
the compiler and evidence checks. Spend the next development cycle measuring
whether a maintainer can define a useful property, install the gate and keep
it aligned with their application through a later edit.

## What the evidence supports

I regenerated the [conversion ledger](../properties/generated/conversion-ledger.md)
at `cdfaba1` and compared the Markdown byte for byte. The figures describe
this checkout. They are neither a representative sample of software nor
a count of users.

| Question | Evidence | Judgment |
|---|---|---|
| Can the toolkit check useful properties? | 35 UNSAT results and eight replayed SAT results across 44 distinct site/question pairs. The eight SAT results cover six sites. | Yes, within the declared domains. Leave the remaining question outside both totals. Replay confirms observed behavior. Product impact requires a separate judgment. |
| Is compiler reach the main constraint? | 201,097 of 326,723 extracted sites were encodable (61.55%). Only 44 product questions were recorded. | The raw counts give no reason to assume more coverage will produce more adopted guarantees. Multiple questions can share a site and many sites need no contract. |
| Is external impact established? | One curated upstream acceptance including own code, zero third-party public acceptances. | External impact remains unestablished by that measure. Private fixes and prevention need separate evidence. Preserve private-first handling. |
| Are operators saving time? | [Five seed records and zero active-time samples](550-status.md). | Unknown. Ranking AUC, clone latency and active review time measure different things. |
| Can a new user run a check? | The README example produced 10 passing checks in a Python 3.12 editable install. | The local example works. No user study, independent install or retained CI use follows from this run. |

## First five to six hours

| Elapsed | Deliverable | Stop condition |
|---|---|---|
| 0–45 min | Check both open PRs against main and verify the two-file scope of #681. | Keep the documentation close-out independent of #682. A clean integration simulation still needs final-head CI and applicable review. |
| 45–90 min | Reproduce #550 timings and record the missing baseline. | No historical reconstruction from idle time. Leave the speed claim open if genuine records are unavailable. |
| 90–180 min | Run the consumer quickstart and remove setup friction. | A fresh temporary example runs with explicit failure behavior and explains the mutation result. |
| 180–240 min | Rebuild the ledger and compare the claims in the project overview. | Separate compiler reach, answered questions and consumer outcomes. |
| 240–300 min | Verify the revised docs and focused tests. Summarize outstanding evidence. | Deliver the docs and decision record even if external reviews are pending. |
| Optional final hour | Observe a consenting maintainer trying the example without coaching. | Record where they need help. If unavailable, leave the usability outcome unmeasured. |

## Next experiment

Use three volunteer maintainers with their own Python validators. Follow the
[consumer pilot measurement protocol](NEWGATE-PILOT.md). Before opening the tool, each writes the specific
guarantee, input source, trust class and domain in their own words.

1. Time from starting installation to the first reviewed gate on the
   maintainer's own code. Record abandoned attempts and the first confusing
   instruction. Keep these times separate from #550 admission metrics.
2. Ask each maintainer to explain the property, the mutation result and
   what happens when their source pattern changes. Compare their answers
   with the actual generated file. The scaffold embeds a supplied pattern.
3. Check for a CI run on a subsequent change within 30 days. Count each
   repository once. Record consented aggregate outcomes only.

Proposed decision rule for this pilot: if fewer than two of three complete
an unaided reviewed gate within 30 minutes, fix the most common setup or
contract obstacle first. If they succeed but miss source changes, prioritize
a source synchronization check. If a required dialect blocks adoption, scope
compiler work around that specific consumer request. A maintained gate
requires evidence from a later run, even when setup goes well.

Keep [#571](https://github.com/lucas-albers-lz4/regexproof/issues/571) and
[#653](https://github.com/lucas-albers-lz4/regexproof/issues/653) parked
pending the maintainer's requested consumer and theorem scope.
