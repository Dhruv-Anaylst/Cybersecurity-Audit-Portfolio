# Evidence contract and decision logic

All extracts are synthetic. Northline's policy version DR-7 applies to the entire quarter. The observation period starts at 1 July 2026 00:00 UTC inclusive and ends at 1 October 2026 00:00 UTC exclusive. Timestamps are canonical UTC strings at one-second resolution. All test cases close within Q3. The model assumes no earlier open holds or prior case lifecycles.

## Source reconciliation

| Extract | Rows | Grain | Assumed source owner | Challenge before reliance |
|---|---:|---|---|---|
| [cases.csv](inputs/cases.csv) | 8 | One closure per case | Service operations | Compare case IDs and closure dates with an independently obtained closure ledger |
| [policy.csv](inputs/policy.csv) | 6 | Two classes × three copy types | Records governance | Validate scope and effective dates against the approved policy version |
| [holds.csv](inputs/holds.csv) | 8 | One preservation interval per order | Preservation desk | Reconcile hold authority, copy scope, release approvals and open orders |
| [events.csv](inputs/events.csv) | 15 | At most one summarized disposition event per copy | Data platform | Reconcile raw job history to the retained terminal status and its completion timestamp |
| [observations.csv](inputs/observations.csv) | 23 | At most one read per copy | Independent reconciliation team | Validate stable object identity, snapshot time and completeness of the storage inventory |

A closure and a rule determine the unit. Event and observation keys use the case ID plus copy name. The three copy names represent the operational store, search index and archive. The model treats each record as an indivisible copy. A system with restoration, recreation, multiple object versions or partial deletion would require event histories keyed by immutable object-version identifiers.

### Validation boundary

[Schema constraints](schema.sql) enforce record IDs, parent references, allowed states, a unique policy per class and copy, and positive hold duration. [Python](retention_engine.py) validates headers, timestamp format, quarter membership, source chronology, the eight-case control total, all six policy combinations and 24 distinct final units. These checks cannot detect deliberate substitution of one valid case for another. Production completeness requires independent corroboration.

## Decision precedence

The [SQL](lifecycle.sql) assigns one primary decision per copy. Additional findings require review of the underlying event and hold history. Blank event and read fields are missing evidence. A blank hold release means active through the cutoff.

| Order | Condition | Interpretation |
|---:|---|---|
| 1 | Confirmed purge inside a matching hold | Preservation failure even when independent observation is missing |
| 2 | Confirmed purge after adjusted deadline | Late completion |
| 3 | Later read shows presence after a confirmed purge | Receipt and storage disagree. The cause remains open |
| 4 | No confirmed purge and positive presence after deadline | Overdue evidence, including an earlier lapse before a later hold |
| 5 | Missing, stale or non-sequential read | Request a cutoff observation following the event |
| 6 | Absent without a confirmed purge | Completion time and authority are unproven |
| 7 | Confirmed purge and consistent independent absence | Verified removal in the modeled system |
| 8 | Present with open hold, or present within the permitted window | Preserve or track the pending deadline |

A receipt necessarily predating a later hold excludes that hold from the receipt's clock calculation. An object unexpectedly present after a receipt warrants fresh scope review before any action. A missing read never removes the expected object from the denominator.

## Trace one decision

For C06 index, [C06](inputs/cases.csv) selects [P05](inputs/policy.csv), a 45-day clock. [H06](inputs/holds.csv) protects the index from 25 August to 1 September. [E13](inputs/events.csv) confirms a purge at 09:00 UTC on 28 August. [O17](inputs/observations.csv) subsequently reports absence. The receipt and observation agree on removal, yet the preservation criterion fails. The [workpaper](outputs/WORKPAPER.md) traces these four IDs on one row.
