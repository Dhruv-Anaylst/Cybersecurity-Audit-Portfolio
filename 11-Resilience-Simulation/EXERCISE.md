# Facilitator plan / Joint recovery decision

**Purpose.** Test whether the continuity team can defend a 60-minute Ledger commitment and a ten-minute financial data allowance when four services fail together. Use a fictional tabletop or a separately approved isolated exercise. All observations in this repository are simulated.

## Before the session

Ask the continuity lead for an approved service dependency map, priority rules, crew capacity and time objectives. Ask Finance to define whether Ledger can reopen independently of Settlement and what reconciliation proves a consistent cutoff. Record the time zone, interruption origin and authority to declare service readiness. Preserve unresolved assumptions.

| Inject | Decision for participants | Expected evidence |
|---|---|---|
| One interruption affects all services. Reporting entered the queue first. | Which service should the archive crew handle first, and whose deadline changes? | A timestamped dispatch order with impacts on Ledger and Settlement |
| A second crew is offered for Ledger. | Which dependency controls Ledger readiness after that change? | A timed diagram including Directory verification and Ledger validation |
| Directory can be prestaged. | Can the team absorb a one-minute declaration delay? | Start and finish times for every limiting task, including detection and declaration |
| Ledger and Settlement report points eight and fourteen minutes old. | Which common point can be supported? | Business event watermarks, replay continuity and reconciled balances for that cutoff |
| Management proposes a joint reopening requirement. | Does the timing conclusion change? | A service-owner decision on independence and a recalculated readiness time |

## Evidence to request before recommending closure

| Owner | Request | Reperformance |
|---|---|---|
| Continuity lead | Two dated, representative joint exercise records with scope and interruption times | Reconstruct elapsed time from disruption through approved availability for all four services |
| Identity operations | Activation, readiness and independent verification timestamps | Confirm the directory milestone agrees with the dependency chain and that the same crew was never double-booked |
| Finance IT and Accounting IT | Recovery-point evidence for both stores, business cutoffs, totals and unmatched transaction list | Reconcile totals and exceptions at a common cutoff, then compare the ages with both RPOs |
| Data platform lead | Restoration and validation logs for Reporting | Verify that reprioritization preserved the 480-minute commitment |

## Decision rules

A model result earns no closure credit. Require witnessed evidence of both time and recovery-point compliance under the approved definition of readiness, plus reconciled data and service-owner sign-off. If a material timestamp, dependency or consistency assertion remains unsupported, record an evidence request. Preserve any observed exception separately.

For PAIR, the first unresolved decision is whether different service reopening times are permissible. A joint reopening rule would make minute 107 the earliest financial readiness time in that schedule. If independent reopening is approved, demonstrate that the Ledger milestone remains valid during Settlement recovery. Then test a five-minute declaration delay with the proposed 27-minute replay. No claim is made that this faster replay is achievable.

[Back to the case](README.md) · [Calculation method](MODEL.md) · [Q2 ledger finding](../06-Risk-Register/REGISTER.md#iso-02)
