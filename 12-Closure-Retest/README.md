# 12 / Independent closure review

**Decision memo · 10 July 2026 · Synthetic follow-up.** The three [critical findings](../06-Risk-Register/REGISTER.md) require different decisions. Recommend closing the ledger issue, deny the release team's request and keep the identity question open until the missing decision is reconciled. These recommendations leave the original Q2 assessment intact.

[Decision register](recommendations.csv) · [Procedures](retest.py) · [Boundary tests](test_retest.py)

## ITGC-04 · Reject closure

[Deployment gate log](inputs/release_gate.csv) · [Original D06](../05-ITGC-Audit/WORKPAPERS.md#itgc-04)

The owner submitted ten subsequent releases and one controlled rebuild challenge. The gate blocked G11 as expected. However, release **G08 deployed v28b against approval v28a**. A successful demonstration cannot offset a recurring mismatch during normal operation. Nine of ten releases match, and the original criterion requires ten of ten.

Obtain the production build record and the specific gate configuration active during G08. Explain any alternate release path, then start a new ten-change window. These labels represent immutable identities in the exercise. Actual release review would require independently sourced build provenance.

## AC-05 · Hold for evidence

[Gateway daily reconciliation](inputs/gateways.csv) · [Original Q04](../01-Authentication-Audit/WORKPAPERS.md#ac-05)

Two serving paths × seven UTC days produce fourteen required path-day rows. Each includes a controlled post-revocation probe and an independent count of post-revocation requests. All probes returned deny. All 210 observed decisions were denials. Inventory shows **211 requests**.

On 6 July the API inventory has 27 requests but the gateway supplied 26 decisions. Neither the missing outcome nor its cause can be inferred. Under the adverse case, one request was allowed. Under the favorable case, all 211 were denied. Request the missing record or independently reconstruct the outcome before deciding.

The model assumes binary decisions, one per request, and accurate daily totals. Matching aggregates alone cannot rule out duplicate or substituted events. A live retest should reconcile unique request IDs and normalized times for all paths.

## ISO-02 · Recommend closure

[Witnessed exercises](inputs/ledger_drills.csv) · [Service objectives](../03-ISO27001-Gap-Assessment/inputs/services.csv) · [Original R03](../03-ISO27001-Gap-Assessment/WORKPAPERS.md#iso-02)

| Drill | Recovery time | Data gap | Result |
|---|---:|---:|---|
| DR1 | 60m 10s | 8m | Missed the recovery time by ten seconds |
| DR2 | 58m 45s | 9m | Both objectives met |
| DR3 | 60m | 10m | Both objectives met exactly |

The latest consecutive pair has distinct operator and witness identities, full workloads and verified integrity. Both meet the inclusive thresholds. DR3 has no margin. Keep the separate [correlated-outage scenario](../11-Resilience-Simulation/) on the resilience agenda. Restoring Ledger alone cannot establish performance during a shared dependency outage.

## Reperform

~~~sh
python 12-Closure-Retest/run.py --check
python -m unittest discover -s 12-Closure-Retest -v
~~~

The evaluator checks the critical control and unit pairs against the prior register, reads the original recovery objectives and rejects unexpected scope. Missing path-days, duplicate keys, a one-second overrun and an intervening failure are tested independently. Only formal owner and auditor sign-off would update a live issue register.
