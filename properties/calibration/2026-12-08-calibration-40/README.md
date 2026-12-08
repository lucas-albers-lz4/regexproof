# Forty-repository calibration

This checkpoint preserves the ordered 34-repository scout and the original
30-r4 prefix. The next six slots were selected from existing exact-pin
admission evidence and successful inventory preflights. Selection preceded
novelty measurement. The developer-tools and parser candidates provide
contrast without duplicating a repository or an OpenWrt cluster.

| Family | Repository | Existing admission | Preflight sites |
|---|---|---|---:|
| Go | l3montree-dev/devguard | Triage-trial with same-pin Smith GO on the RE2 scope | 47 |
| Go | mole-ids/mole | Triage-trial with same-pin Smith GO on the YARA scope | 14 |
| ECMA | pass-culture/pass-culture-main | GO | 1,886 |
| ECMA | WangWilly/OctopusBeak | GO with same-pin Smith GO | 1,281 |
| ECMA | lintendo/Axhub-Make | GO with same-pin Smith GO | 3,046 |
| Python | Rizzy1857/SentryShield | Triage-trial with same-pin Smith GO on the YARA scope | 6 |

The Go inventory for Mole and Python inventory for SentryShield contribute
compiler-only measurements. Their YARA fraction decisions cover a different
surface. Pass Culture's earlier size failure belonged to the Python inventory.
Its ECMA inventory passed at the same pin.

Hippo was excluded because large vendored JavaScript bundles dominated its
inventory. LuCI was held out to avoid an OpenWrt cluster duplicate. Typenix
and Exchange API had later Smith no-go decisions. ServiceRadar's gate pin
was unavailable. The committed candidate evidence preserves the scores and
scopes used by the append command.

## Result

All 40 exact pins completed. The observation runner reproduced all 34
prefix rows and measured 23,712 sites overall. The compile-only pass
reported zero operational failures, 17,363 encodable sites, and 16,740
mirrors marked exact under their declared domains. The sole change in the
34-repository compiler prefix was the two Go sites recovered by the guarded
start-or-delimiter lowering.

| Family | Novelty in penultimate repository | Novelty in final repository |
|---|---:|---:|
| ECMA | 72.75% | 97.24% |
| Go | 100.00% | 100.00% |
| POSIX shell | 80.70% | 83.80% |
| Python | 88.44% | 100.00% |

The last six additions contributed 6,280 sites and one newly observed
compiler rejection label, ECMA `stateful`. It occurred twice at Axhub-Make.
The compiler report counts extractor pre-rejections separately. The trailing
site thresholds remain unmet in every family. Product conversion accounting
remains in the separate conversion ledger.

The evidence supports investigating the one new category before committing
to another ten repositories. More compiler acquisition in the existing
Python and shell slices needs a contrasting source or a question that the
existing pins cannot answer.
[Compiler results](../2026-12-08-calibration-40-rejects/compiler-rejections.json)
