# Reviewer’s guide

The fastest way to evaluate this portfolio is to challenge a conclusion and then trace the result to the evidence. All examples are simulated.

## Follow a transaction

1. Compare [the three totals](14-Payment-Reconciliation/totals.csv) for USD. The three source counts are six each.
2. Locate US01/C04 in the [movement register](14-Payment-Reconciliation/results.csv). Two ledger records map to one platform movement.
3. Find US01/C05. A missing posting exactly offsets that extra posting. The [SQL](14-Payment-Reconciliation/reconcile.sql) starts from a union of keys across all three systems and groups at the movement level.
4. Inspect the [boundary tests](14-Payment-Reconciliation/test_settlement.py). A later refund cannot affect an earlier cutoff. A ledger posting before its source event requires follow-up.

## Challenge two apparently reassuring results

**A permission was removed.** The [entitlement workpaper](09-Entitlement-Graph/WORKPAPERS.md) still shows a conflict because a nested path remains. Compare the scope of changing an individual's membership with changing the shared role in the [sensitivity table](09-Entitlement-Graph/sensitivity.csv).

**The new model is more accurate.** The [paired disagreements](13-Model-Governance/results/disagreements.csv) show ten corrections and two regressions. Both regressions concern urgent evidence. Try a cutoff of 42 in the [model experiment](13-Model-Governance/). Then reduce daily capacity to four to see why a threshold adjustment alone cannot meet both constraints.

## Decide what would support closure

| Original finding | Subsequent evidence | Remaining decision |
|---|---|---|
| [ITGC-04](05-ITGC-Audit/WORKPAPERS.md#itgc-04) | [Release gate](12-Closure-Retest/inputs/release_gate.csv) | The rebuild probe was blocked. G08 still shows a different approved build. |
| [AC-05](01-Authentication-Audit/WORKPAPERS.md#ac-05) | [Gateway counts](12-Closure-Retest/inputs/gateways.csv) | The disposition of one expected request is unknown. |
| [ISO-02](03-ISO27001-Gap-Assessment/WORKPAPERS.md#iso-02) | [Witnessed drills](12-Closure-Retest/inputs/ledger_drills.csv) | The latest two isolated restores meet target. Challenge correlated outages in the [separate tabletop](11-Resilience-Simulation/). |

The Q2 register stays at its original date. [Subsequent recommendations](12-Closure-Retest/recommendations.csv) are recorded independently. Neither a modeled outcome nor a recommendation is approval to close an issue.

## Verify the evidence chain

Run **python verify.py**. It executes the seven project entry points in check mode, discovers each test suite in an isolated interpreter, checks Markdown links inside the repository and inspects CSV structure. It does not need internet access.

| Artifact | Which check covers it? |
|---|---|
| Q2 source extracts | [Source manifest](07-Audit-Automation/manifest.csv), schema and [expected units](07-Audit-Automation/scope.json) |
| Follow-up analyses | Each project compares its recomputed reports against its committed outputs |
| Presentation | The HTML files embed data and can be regenerated from templates. Screenshots and prose require human review. |
| Interpretation | Policy choices, ratings and scenario assumptions are explained in the individual assessments. The code cannot validate a professional judgment. |

The follow-up cases intentionally use different units of analysis. A person can have multiple paths to one right, a case can have three stored copies, and a payment can generate multiple postings. The proper denominator is part of each audit decision.

[Back to the full index](README.md)
