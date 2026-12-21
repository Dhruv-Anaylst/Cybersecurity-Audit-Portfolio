# 06 / Risk decisions and remediation

[Open issues and evidence queue](REGISTER.md) · [Sortable register](risks.csv) · [Management assumptions](treatments.csv) · [Evidence requests](requests.csv)

**Decision at 1 July 2026** — escalate the three overdue critical issues to the technology risk committee. Five of fifteen open issues are past deadline. Two high-rated release findings are older than the ledger issue, so the release manager should address them in the same review.

| Priority | Open | Past due | Target from opening |
|---|---:|---:|---:|
| Critical | 3 | 3 | 7 calendar days |
| High | 8 | 2 | 30 calendar days |
| Medium | 4 | 0 | 60 calendar days |
| Low | 0 | 0 | 90 calendar days |

## How priority is assigned

The auditor supplies likelihood and impact for the current condition after considering observed safeguards. The product is an ordinal triage aid. Neither an annual probability nor an expected financial loss has been estimated.

| Rating | Likelihood anchor | Impact anchor |
|---:|---|---|
| 1 | Exceptional prerequisites and strong verified safeguards | Negligible local effect |
| 2 | Several prerequisites or meaningful limiting factors | Reversible team-level disruption |
| 3 | A credible exposure path under ordinary conditions | Limited service or process interruption |
| 4 | The adverse control behavior has been observed and recurrence is plausible | Material production, privileged access or data impact |
| 5 | Persistent or repeated adverse behavior with little containment | Critical authorization, release integrity or service continuity at stake |

Low 1–4 · Medium 5–9 · High 10–16 · Critical 17–25. The engine orders by descending score and then earliest due date. Due dates use the fictional tracker opening date. An item becomes overdue the day after its target. No item is treated as closed.

**Sensitivity check.** ITGC-04 scores 4 × 5 = 20 because the released identifier differs from the only recorded approval. If an independent compensating gate were evidenced and justified likelihood 3, the score would become 15. A revised 30-day target from 12 May would still be overdue on 1 July. Escalation remains justified even under that assumption. A new approval record requires reassessment of the original conclusion.

## Review and closure rules

1. Link each failed control and unit pair to exactly one treatment. Record the condition separately from any unverified cause.
2. Track inconclusive tests in the evidence queue. PBC means prepared by client. PBC-03 and PBC-04 each serve two tests, so six review rows become four requests.
3. An owner proposes closure with a fresh extract, evidence of implementation and the stated retest population. An independent reviewer should document exceptions and the decision.
4. Preserve the original result and use a new evidence date for retest. The [modeled scenario](../07-Audit-Automation/scenario-results.csv) cannot close an issue.
5. For risk acceptance, document rationale, accountable authority, compensating measures and an expiry. No acceptance has been assumed.

[Procedure matrix](../07-Audit-Automation/MATRIX.md) · [Dashboard](../08-Security-Dashboard/)
