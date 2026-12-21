# IT general controls

**Simulated engagement · Release approvals and employee departures**

One production release preceded approval by 25 minutes. Both sampled employee accounts were disabled on time.

## Procedure

Compare timestamps on the same UTC day for each release. Match approver and implementer IDs, then compare elapsed departure times with the 24-hour threshold.

[Evidence and assessment](evidence.csv) · Synthetic observations supplied for this exercise.

| ID | Internal criterion | Observation | Result |
|---|---|---|---|
| ITGC-01 | Approve every routine release before deployment | CH01 approved 09:00 deployed 10:00, CH02 approved 11:25 deployed 11:00 | Fail |
| ITGC-02 | Separate approver from implementer | CH01 A/B and CH02 C/D are distinct pairs | Pass |
| ITGC-03 | Disable accounts within 24 hours of departure | EX01 disabled after 2 hours, EX02 after 5 hours | Pass |

## Finding ITGC-01 · Release approval after deployment

Likelihood **3/5** × impact **4/5** = **12/25**. One of two releases bypassed timely review. An unreviewed change could disrupt the production service.

- **Owner** — Release manager
- **Action** — Require recorded approval before routine deployment and document emergency exceptions separately.
- **Closure test** — Review the next five routine releases for distinct approvers and approval timestamps earlier than deployment.

## Limits and follow-up

The sample includes two routine changes and two departures. Do not extrapolate the observed exception rate to the entire year.

[Risk register](../06-Risk-Register/) · [Portfolio](../README.md)
