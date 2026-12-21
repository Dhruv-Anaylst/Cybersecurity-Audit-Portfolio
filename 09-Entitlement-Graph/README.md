# 09 / Segregation of duties through inherited access

**Northline · 30 September 2026 · Separate Q3 simulation**

**Decision for Treasury** — reconcile both payment-release grants for P11 before signing the quarter-end access review. The direct assignment expires on 1 October. A nested quarter-end assignment continues until 5 October under the same schedule. Waiting for the direct assignment to expire leaves the underlying conflict in place.

[Workpaper and source trails](WORKPAPERS.md) · [Effective paths](paths.csv) · [Decisions](decisions.csv) · [Change impact](sensitivity.csv)

## Why the assignment list is insufficient

A staff member can hold two incompatible business functions through different groups. This case uses a directed graph to evaluate the complete grant chain in a single operating entity. EU and US are fictional accounting scopes. All identifiers and events are synthetic.

~~~mermaid
flowchart LR
    P[P11] -->|E01| T[Treasury operations]
    T -->|E22| M[Payment maker]
    M -->|E29| A[Create payment]
    P -->|E03| R[Payment releaser]
    P -->|E02| C[Quarter end cover]
    C -->|E24| B[Regional backup]
    B -->|E25 EU| G[Payment reviewers]
    G -->|E23| R
    R -->|E30| F[Release payment]
~~~

Three paths give P11 two distinct functions. The independent unit of assessment is **person × entity × rule**. Counting both release paths as separate conflicts would overstate the finding. Keeping only the shortest path would obscure the inherited access.

## Reproduce from the repository root

~~~sh
python 09-Entitlement-Graph/run.py --check
python 09-Entitlement-Graph/run.py --trace P11 EU SD01
python -m unittest discover -s 09-Entitlement-Graph -v
~~~

Python 3.11 or later, standard library only. The trace prints every contributing assignment and ticket. Without options, [run.py](run.py) regenerates four local outputs. The [tests](test_sod.py) include cross-entity assignments, duplicate paths, effective dates, cyclic nesting, stale reviews and ambiguous waivers. No command changes real permissions.

## Scope and method

1. Reconcile the [directory](inputs/directory.csv) to ten people, seven groups, seven roles and seven functions. Nine people are active. P20 remains in the extract as a disabled-person control. The two recorded assignments to P20 warrant a separate cleanup review if the account is ever reactivated.
2. Evaluate the [35 grants](inputs/grants.csv) separately for EU and US. A path exists only where every edge permits the entity and every node is active. An ALL edge cannot expand a preceding EU-only edge. Start dates are inclusive, stop dates exclusive. A blank grant stop is open-ended.
3. Reject missing endpoints, invalid transitions, malformed periods and enabled cycles. Enumerate every path from an active person to a business function with [sod_engine.py](sod_engine.py). Check all nine active people have functional coverage. For this small exercise, stop if the traversal produces over 10,000 terminal paths.
4. Apply the [four business rules](inputs/rules.csv) only where at least one function exists. The 19 paths resolve to 18 distinct rights and 16 applicable comparisons. Ten comparisons have one side only. Six have both functions. P12 holds creation rights in EU and release rights in US, so no single entity contains both.
5. For each combination with both functions, match the [waiver](inputs/waivers.csv) on person, rule, entity and date. Require an independent [authorized controller](inputs/controllers.csv) for approval and review. The [monitoring record](inputs/monitoring.csv) must reference the same waiver, fall within its life, be no more than seven days old, cover at least one transaction and show zero unresolved exceptions. The controller may perform both oversight tasks under this fictional policy.
6. Keep monitored conflicts visible. Multiple current waivers, an absent review record or uncertain review authority require follow-up. An expired, self-approved, out-of-scope or stale exception remains open.

## Management actions and retest

| Owner | Case | Evidence-driven action | Closure or monitoring evidence |
|---|---|---|---|
| Treasury | P11 / EU | Confirm which function the job requires and review IAM-215 and IAM-221 together. | Fresh role export and repeated traversal show one incompatible side absent, with expected duties preserved. |
| Controllership | P14 / EU | W02 expired on 30 September while E09 remained active. Review the uncovered interval. | Reconcile journal activity to independent sign-off and confirm current grants. |
| Vendor management | P15 / EU | W03 applies only to US. Independently check EU beneficiary edits and payment releases. | Dated entity-specific decision and evidence of separate release authority. |
| Disputes | P16 / US | The beneficiary also approved W04. Escalate to the independent controller. | Prior activity reviewed and new authority independently documented or access removed. |
| Controllership | P18 / US | M05 is 12 days old, five days beyond policy. | Reconcile transactions since the last review and confirm the next scheduled check. |
| Disputes | P13 / US | W01 is current and M01 records 17 transactions. Retain oversight. | Obtain the transaction population and reperform the recorded review before relying on it. |

## Compare candidate changes

The [sensitivity analysis](sensitivity.csv) recalculates the graph in memory. Omitting only E03 or only E02 removes **zero** distinct rights. Omitting both removes one EU release right for P11. Omitting the shared role mapping E30 removes release rights for four people. These estimates measure lost functions within the supplied graph. Check staffing coverage and unmodeled permissions before approving changes.

**Assurance boundary** — This is a point-in-time review of positive grants. It does not evaluate explicit denials, transaction-level workflow restrictions, emergency delegation, actual misuse or the completeness of a live directory. A monitored combination still grants both functions. Independent transaction evidence is needed to assess whether the compensating control operated effectively.
