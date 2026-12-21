# 14 / Three-way payment reconciliation

**Northline · Synthetic quarter-end settlement batch B930**

**Decision** — hold sign-off on the simulated USD reconciliation. The platform, processor and ledger each report **six entries totaling USD 301.00**, yet four movements disagree. The net difference is zero. Absolute differences sum to **USD 46.00**. These differences measure mismatched entries. Cash loss remains unverified.

[Movement results](results.csv) · [Currency totals](totals.csv) · [Reconciliation SQL](reconcile.sql) · [Python runner](run.py) · [Boundary tests](test_settlement.py)

![Four posting gaps offset to zero in the USD batch](variance.svg)

## Reperform the USD tie-out

For each movement, subtract the signed platform amount from the total ledger postings. The processor agrees with the platform on all six USD entries.

| Movement | Platform USD | Ledger USD | Difference USD | Explanation |
|---|---:|---:|---:|---|
| C01 | 100.00 | 100.00 | 0.00 | Parent capture |
| R01 | −25.00 | −25.00 | 0.00 | Valid partial refund against C01 |
| C02 | 70.00 | 65.00 | −5.00 | L03 below source |
| C03 | 120.00 | 125.00 | +5.00 | L04 offsets the preceding difference |
| C04 | 18.00 | 36.00 | +18.00 | L05 and L06 both posted |
| C05 | 18.00 | 0.00 | −18.00 | No posting by cutoff |
| **Total** | **301.00** | **301.00** | **0.00** | **Four exceptions** |

A row-count check also passes because C04 has two ledger rows and C05 has none. Joining all three sources before aggregation would repeat C04's platform amount. An inner join would also remove C05. The SQL stacks the independent streams, preserves every source ID and compares conditional aggregates at the merchant and movement level within one batch.

## Scope, evidence and decision logic

| Source | Supplied | In scope | Record grain |
|---|---:|---:|---|
| [Payment platform](inputs/platform.csv) | 13 | 11 | One capture or refund per merchant, batch and movement |
| [Processor statement](inputs/processor.csv) | 12 | 11 | One final signed clearing line per movement |
| [Settlement ledger](inputs/ledger.csv) | 12 | 10 | One posting expected, duplicates retained for testing |

- Scope includes US01 and EU01, batch B930, with events strictly before **2 October 2026 at 00:00 UTC**. Exclusions are sandbox A11 and P12, prior-batch A12 and L12, and later posting L08. The exercise supplies the later row to test hindsight bias.
- The 32 in-scope rows resolve to 12 movement keys. Two match, nine require investigation and one awaits its posting deadline. A missing processor line is immediately reportable under this batch's final-statement assumption.
- All three currencies use integer hundredths in this fixture. Signed refunds are derived once from positive platform amounts. The runner checks extract structure across all rows. It then matches only in-scope refunds against earlier in-scope captures for the same merchant, batch and currency. An absent parent or cumulative refunds exceeding the capture stop the assessment at that cutoff.
- This simulated process requires the platform event first, processor clearing next and ledger posting last. Equal timestamps are permissible at one-second resolution. A sequence exception calls for independent timestamp, clock and event-definition checks. The earliest ledger entry tests sequencing, while the latest tests timeliness. Both timestamps remain visible when duplicates occur.
- Currency is a test attribute. Adding it to the join key would split one misclassified movement into two apparent omissions. An incompatible currency or absent platform amount suppresses the difference. A missing ledger amount contributes zero to the arithmetic gap only. Its due date controls whether that gap is overdue.
- The first matching decision rule wins. Source counts, IDs, amounts and timestamps remain visible for secondary review. A posting at its exact deadline is on time. The model assumes no fees, FX conversions, partial settlements or split-ledger entries. Those cases need explicit allocation rules before using this method.

## EU01 follow-up

| Movement | Evidence | Owner and procedure |
|---|---|---|
| C01 | A07 and P07 say EUR. L07 says GBP. | Finance systems should trace the currency mapping before any amount adjustment. |
| C07 | GBP 24.00 remains due at 04:00 UTC on 2 October. | Settlement operations should revisit after cutoff. L08 appears at 02:30 and clears the later replay. |
| C08 | A09 lacks both downstream records. | Payments operations should verify handoff acknowledgments and reconcile the missing population. |
| C09 | P09 and L09 are EUR 0.01 above A10. | The processor liaison should inspect the first differing source. The ledger agrees with the processor. |
| C10 | P10 and L10 have no matching platform event. | The source owner should inspect batch attribution and source completeness before proposing reversal. |
| C11 | L11 arrived five minutes beyond the deadline. | Operations should reconcile scheduler timing and escalation logs. |

For US01, obtain posting lineage and independent approval for corrections. Retest all affected movements against a fresh extract and repeat the duplicate check in the next completed batch. A case can close only when the individual differences are explained, the accounting effect is supported and any corrections are independently verified. This exercise cannot establish bank receipt or prove a historical incident.

## Reproduction

From the portfolio root, use Python 3.11+ and SQLite 3.38+ with no external packages.

~~~sh
python 14-Payment-Reconciliation/run.py --check
python -m unittest discover -s 14-Payment-Reconciliation -v
~~~

Omit the check flag to regenerate the two CSV outputs and the movement chart. The cutoff test replays C07 exactly at L08's timestamp and one second later, preserving the original reporting boundary.
