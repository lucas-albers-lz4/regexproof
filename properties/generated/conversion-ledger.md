# Conversion ledger

Product funnel: sites → properties asked → SAT → ground-truthed → disclosed → accepted upstream.

Heap's-law / singleton novelty saturates **compiler coverage**. This artifact saturates **conversion**. TIMEOUT / `unknown` is not a pass. `docs/verified-findings.jsonl` VF-* rows are toolkit traps, not this numerator.

## Funnel

| stage | count |
|---|---|
| sites extracted (batch summaries) | 326,723 |
| sites encodable | 201,097 |
| non-current batch summary site totals excluded | none |
| scanner NDJSON rows | 15,777 |
| planned inventory stubs | 386 |
| classification rows (usage/intent/triage kinds) | 14,103 |
| mutation guards (hygiene) | 644 |
| properties asked (non-planned product kinds) | 44 |
| properties asked distinct `(site, question_id)` | 44 |
| properties UNSAT (holds in declared domain) | 35 |
| properties SAT | 8 |
| properties SAT distinct `(site, question_id)` | 8 |
| SAT unique sites | 6 |
| SAT ground-truthed (`reproduced` / `PASS`) | 8 |
| rule_diff report SAT (dedicated pilots) | 10 |
| rule_diff report SAT + ground-truth | 10 |
| disclosed `private_first` (scanner product+classification, skip planned) | 2,198 |
| disclosed `public_ok` | 0 |
| dry-run `private_first` (includes planned stubs) | 2,386 |
| dry-run would open public upstream | 0 |
| accepted upstream (curated `fixed_upstream`) | 1 |
| existence proofs (`fixed_upstream` + `private_first`) | 3 |
| filed false positives | 7 |
| third-party public accepted | 0 |

## Rates

| rate | value |
|---|---|
| encodable / extracted | 0.6155 |
| properties asked / encodable | 0.0002 |
| SAT / properties asked | 0.1818 |
| ground-truthed / SAT | 1.0000 |
| pipeline accepted (incl. own-code) / SAT GT | 0.1250 |
| pipeline accepted / extracted | 3.00e-06 |
| encodable / extracted excluding YARA inventories | 0.6475 |
| non-current fraction artifacts excluded from inventory aggregate | none |
| YARA share of inventory unencodable | 0.7892 |
| `fullword-boundary` share of inventory unencodable | 0.7735 |

## Headline conversion yield (#551)

Unit: distinct `(corpus, canonical_site)` with an adopted boundary contract;
a finding is a site with at least one ground-truthed SAT property.
- contracted boundary sites: **39** (per-10k threshold: 50)
- ground-truthed finding sites: **6**
- reported yield: **raw count 6; Clopper-Pearson exact 95% interval: proportion [0.058624, 0.305280]; raw-count scale [2.2863, 11.9059]**
- findings per site (Wilson score 95%): **0.1538**; interval [0.072475, 0.297295]

## Time-to-acceptance (#551)

Kaplan-Meier estimate from `filed_at`; `fixed_upstream` is the acceptance event.
Open filing dispositions are right-censored at the deterministic artifact cutoff;
dated non-accepting closures are censored at `resolved_at` or a known
`disposition_date`. Backfilled `unknown_date` rows are excluded.
- artifact cutoff: **2026-09-13**
- observations: 2; accepted events: 0; right-censored: 2
- excluded unknown-date rows: 6; excluded without usable dates: 8
- median time to acceptance: **not reached**

| days from filing | at risk | accepted | censored | KM survival |
|---:|---:|---:|---:|---:|
| 0 | 2 | 0 | 2 | 1.000000 |

## Security-tool split (scanner product kinds)

Asked in tools: 10. Asked elsewhere: 34. SAT in tools: 4. SAT elsewhere: 4.

## Upstream (curated)

Rows: 16. Language-membership: 15. fixed_upstream: 1. filed_plan: 1. false_positive: 7. out_of_scope_redos: 1. private_first: 2. wont_file: 4.

Source: [`docs/conversion-upstream.jsonl`](../../docs/conversion-upstream.jsonl).

## Corpora with properties asked

| corpus | security tool | asked | unsat | sat | sat GT | unique SAT sites |
|---|---|---|---|---|---|---|
| openwrt_packages | false | 14 | 11 | 3 | 3 | 3 |
| aidevops | false | 5 | 5 | 0 | 0 | 0 |
| forge-cli | true | 5 | 5 | 0 | 0 | 0 |
| openwrt_luci | false | 4 | 3 | 1 | 1 | 1 |
| claude-code-plugins | false | 3 | 3 | 0 | 0 | 0 |
| coreruleset | true | 3 | 0 | 2 | 2 | 0 |
| mycelium | false | 3 | 3 | 0 | 0 | 0 |
| Doberman-Core | true | 2 | 0 | 2 | 2 | 2 |
| dogfood_shell | false | 2 | 2 | 0 | 0 | 0 |
| openmed | false | 2 | 2 | 0 | 0 | 0 |
| pass-culture-pass-culture-main | false | 1 | 1 | 0 | 0 | 0 |

## Per-wave conversion hops (#554)

asked → SAT → GT → filed → accepted per `(wave_id, idiom_bucket)`.
**GT→filed is the currently empty hop** — highlighted. Join: curated
`(site, question_id)`; filed = status filed/private_first/fixed_upstream
(or filed_at set); accepted = fixed_upstream.

| wave | idiom bucket | asked | SAT | GT | filed | accepted | GT→filed |
|---|---|---|---|---|---|---|---|
| aidevops_w1 | shell-hook-guards | 5 | 0 | 0 | **0** | 0 | **n/a** |
| claude-code-plugins_w1 | plugin-hook-guards | 3 | 0 | 0 | **0** | 0 | **n/a** |
| doberman_w1 | command-execution | 2 | 2 | 2 | **2** | 0 | **1.0000** |
| dogfood_shell_w1 | normalize-fixpoint | 2 | 0 | 0 | **0** | 0 | **n/a** |
| forge-cli_helper_image | helper-image | 1 | 0 | 0 | **0** | 0 | **n/a** |
| forge-cli_w1 | secret-redaction | 4 | 0 | 0 | **0** | 0 | **n/a** |
| mycelium_w1 | control-failclosed | 3 | 0 | 0 | **0** | 0 | **n/a** |
| openmed_w1 | identifier-normalization | 1 | 0 | 0 | **0** | 0 | **n/a** |
| openmed_w2 | iban-separator-normalization | 1 | 0 | 0 | **0** | 0 | **n/a** |
| openwrt_luci_w1 | form-validator-alphabets | 4 | 1 | 1 | **0** | 0 | **0.0000** |
| openwrt_packages_w1 | validator-charsets-and-captures | 5 | 1 | 1 | **0** | 0 | **0.0000** |
| openwrt_packages_w2 | image-and-ddns-json | 5 | 1 | 1 | **0** | 0 | **0.0000** |
| openwrt_packages_w3 | ddns-query-and-escape-image | 4 | 1 | 1 | **0** | 0 | **0.0000** |
| pass_culture_phone_w1 | ecma-phone-separator-normalization | 1 | 0 | 0 | **0** | 0 | **n/a** |

## Starvation & queue pressure (#554)

- demand_open (open gated:go clusters lacking a closed wave): **60**
- admission_per_week (GO gate-decision artifacts, last 7-day window ending 2026-08-26): **2**
- backlog_weeks = demand_open / admission_per_week = **30.0**
- mine_queue_pressure = queue_len / queue_cap = 100 / 100 = **1.0000**
- alert (backlog_weeks increased >= 2 consecutive windows): **no** (consecutive increases: 0)

Admission is bounded by the ~10/day mine cap regardless of #550 batch
flush, so backlog_weeks reflects mine-cap pressure by design — read it
alongside mine_queue_pressure, not as a batch-health metric.

## Contract-queue health (#551 Phase C states)

artifacts present: False · emitted: 0 · claimed: 0 · contracted: 0 · skipped: 0 · median age: n/a days. Phase C queue artifacts not yet shipped

## Property-shape mix (#554)

Share of asked properties per shape, per wave (conversion rows).

| wave | idiom bucket | asked | shape mix (%) |
|---|---|---|---|
| aidevops_w1 | shell-hook-guards | 5 | shape 1: 0.6000, shape 3: 0.4000 |
| claude-code-plugins_w1 | plugin-hook-guards | 3 | shape 1: 1.0000 |
| doberman_w1 | command-execution | 2 | shape 2: 1.0000 |
| dogfood_shell_w1 | normalize-fixpoint | 2 | shape 3: 1.0000 |
| forge-cli_helper_image | helper-image | 1 | shape 2: 1.0000 |
| forge-cli_w1 | secret-redaction | 4 | shape 1: 0.7500, shape 2: 0.2500 |
| mycelium_w1 | control-failclosed | 3 | shape 1: 1.0000 |
| openmed_w1 | identifier-normalization | 1 | shape 4: 1.0000 |
| openmed_w2 | iban-separator-normalization | 1 | shape 4: 1.0000 |
| openwrt_luci_w1 | form-validator-alphabets | 4 | shape 1: 0.7500, shape 3: 0.2500 |
| openwrt_packages_w1 | validator-charsets-and-captures | 5 | shape 1: 0.6000, shape 3: 0.4000 |
| openwrt_packages_w2 | image-and-ddns-json | 5 | shape 1: 0.4000, shape 3: 0.4000, shape 4: 0.2000 |
| openwrt_packages_w3 | ddns-query-and-escape-image | 4 | shape 1: 0.2500, shape 3: 0.5000, shape 4: 0.2500 |
| pass_culture_phone_w1 | ecma-phone-separator-normalization | 1 | shape 4: 1.0000 |

## Denominator notes

`crs-inventory.ndjson` is the @rx-only CRS measure (346 rows) from `regexproof.batch.crs_measure`; it is **not** the batch corpus. `coreruleset-inventory.ndjson` + `coreruleset_batch_summary.json` are the batch extractor (338 extracted). Do not glob `crs-inventory` into the conversion ledger sample.

Synthesis considers at most `synth_max_sites` (default 0 — untargeted
synthesis is compute control; opt-in corpora set an explicit value, sort
by `regex_id`) per corpus. Corpora with properties asked are listed
in the table above; their batch summaries record `synth_max_sites`.
