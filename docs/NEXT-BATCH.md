# Next corpus batch after the 30-repository calibration

The [30-r4 calibration](../properties/calibration/2026-12-07-calibration-30-r4/closeout.md)
froze 30 repositories and inventoried 16,501 regex sites. All four families
remain above the site-novelty stopping threshold. The human-only product
checkpoint contains 12 questions. This batch adds compiler rejection evidence,
completes one product conversion slice, and prepares an independently pinned
shortlist for a later cohort.

## Parallel work

| Workstream | Model and assignment | Acceptance |
|---|---|---|
| Compiler measurement | Sol builds the compile-only runner and reducer. Split execution by dialect, with ECMA further split by repository under a shared worker cap. | Complete observations for the frozen 30, reproducible per-repository histograms, and first appearances in manifest order. |
| Product conversion | Luna reads an unused idiom on one admitted corpus, starting with OpenMed's IBAN normalization and checksum-input boundary. Sol implements the approved proof if the source supports a distinct guarantee. | Read and decide up to the documented 15-site shortlist, adopt up to five contracts, and publish one close-out with skips, proof results, mutation guards, native-engine checks and the ledger delta. |
| Corpus shortlist | Terra screens candidates and records their actual boundary call sites. Use the gate evidence and verify pins and independence before selecting a scout. | Four candidate decisions with source references and at least one eligible candidate or a documented reason to broaden the search. |
| Evidence review | Terra checks manifest order, pin binding, branch provenance and coverage. Luna reviews whether the compiler results justify the proposed next budget. | Regenerate reports from the same evidence, reconcile counts, and record a decision per family. |

Start measurement tooling, source reading and shortlist screening together.
Give each writing workstream a separate worktree. The coordinator integrates
validated outputs after reviewing the compiler, product and admission evidence.

## Measure compiler yield on the frozen cohort

1. Pin the regexproof revision, compiler fingerprint, solver, helper versions
   and compile settings. Extract raw regex records from the exact checkouts and
   reconcile their canonical IDs, order and site counts with 30-r4. Compile the
   raw patterns using their extraction metadata and the declared domains.
2. Run independent shards. The expected site counts are ECMA 11,090, shell
   3,220, Python 1,823 and Go 368. Pilot a small shard to measure cost before
   setting the shared worker budget. Record compiler rejections, extractor
   pre-rejections and operational failures separately. Retry recoverable failures
   and report any remaining missing coverage.
3. Reduce in frozen manifest order. Produce coverage and reason histograms per
   repository, show which reasons first appear in the original 20 and the ten
   additions, and validate a complete 30-key reject-bucket map. Write a sibling
   report with the measured inputs and reuse the bound product checkpoint.
4. Apply the documented per-family stop rule. Each of the last two repositories
   must have site novelty strictly below 3% and zero new reject buckets. When
   novel sites remain common but actionable reject categories flatten, document
   the compiler resource decision and keep the formal saturation status. Any
   cohort expansion needs a specific measurement question. The documented ceiling
   is 50 repositories.

## Conversion and candidate decisions

For OpenMed, inspect the pinned grammar, normalization, and arithmetic caller
before committing to a property. Use independent input and output expectations
and validate positive invariants with synthetic data. If the grammar and
callers support only the already-proved digit projection, close the candidate
slice with that source evidence. Progress toward the 50-question human
checkpoint comes from independently inventoried human-authored questions at
matching pins. Delegated adoption contributes to the ordinary conversion ledger.

Screen `cloudposse/atmos`, `huggingface/smollm`, `ali-sdk/ali-oss` and
`Bahmni/openmrs-module-bahmniapps` as leads. Verify the recorded pins before
reading source. Focus on first-party parsers, validators and redactors with a
traceable input and downstream use. Use the standard rank, probe and gate
sequence for evidence gaps. The next frozen manifest can include an eligible
scout once the family decision is recorded.

Track admission throughput under [#550](https://github.com/lucas-albers-lz4/regexproof/issues/550).
Use review-time provenance from [#678](https://github.com/lucas-albers-lz4/regexproof/pull/678)
and allocator evidence from [#682](https://github.com/lucas-albers-lz4/regexproof/pull/682)
after those changes land. The repository's conversion milestones govern when
to scale batch probing and cache work.
