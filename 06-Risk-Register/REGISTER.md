# Open issues · 1 July 2026

Fictional management tracker · [Scoring](README.md) · [CSV](risks.csv) · [Evidence queue](#evidence-queue)

| Finding | Unit | Rating | Owner | Target | Days overdue |
|---|---|---|---|---|---:|
| [Approved build differs from deployed build](#itgc-04) | D06 | Critical · 20 | Release engineering lead | 2026-05-19 | 43 |
| [Revoked session still authorized](#ac-05) | Q04 | Critical · 20 | Identity platform lead | 2026-06-10 | 21 |
| [Ledger recovery target missed](#iso-02) | V02 | Critical · 20 | Ledger service owner | 2026-06-26 | 5 |
| [Settlement exercise overdue](#iso-01) | V01 | High · 15 | Continuity lead | 2026-07-02 | 0 |
| [Routine release approved after deployment](#itgc-01) | D02 | High · 12 | Release manager | 2026-05-13 | 49 |
| [Implementer approved own release](#itgc-02) | D03 | High · 12 | Engineering controls lead | 2026-05-23 | 39 |
| [Critical archive versioning paused](#aws-02) | B02 | High · 12 | Storage owner | 2026-07-12 | 0 |
| [Privileged review overdue](#ac-02) | U07 | High · 12 | Access governance lead | 2026-07-16 | 0 |
| [Privileged factor below policy](#ac-01) | U02 | High · 12 | Identity lead | 2026-07-20 | 0 |
| [Direct root access policy differs by context](#lin-01) | H02/bastion | High · 12 | Systems lead | 2026-07-25 | 0 |
| [Management trail delivery stale](#aws-04) | A02 | High · 12 | Cloud operations lead | 2026-07-29 | 0 |
| [Privileged lifetime exceeds limit](#ac-03) | S06 | Medium · 9 | Identity platform lead | 2026-08-07 | 0 |
| [Collector heartbeat outside tolerance](#lin-04) | H03 | Medium · 9 | Monitoring lead | 2026-08-29 | 0 |
| [Incomplete public access guardrail](#aws-01) | B04 | Medium · 8 | Cloud security lead | 2026-08-27 | 0 |
| [Emergency review beyond deadline](#itgc-03) | D08 | Medium · 6 | Incident manager | 2026-08-02 | 0 |

## ITGC-04

**Approved build differs from deployed build** · [Trace D06](../05-ITGC-Audit/WORKPAPERS.md#itgc-04) · D06 J06

**Judgment** · 4 × 5 = 20. The supplied approval refers to a different build. Unreviewed content could reach production even when ticket identifiers match.

**Treatment** · Bind approvals to an immutable artifact identity, require reapproval after rebuild and reconcile D06 independently.

**Closure evidence** · Match the production artifact, approval and release record for ten changes and inspect a controlled rebuild requiring reapproval.

## AC-05

**Revoked session still authorized** · [Trace Q04](../01-Authentication-Audit/WORKPAPERS.md#ac-05) · Q04 S02 U02

**Judgment** · 4 × 5 = 20. An observed privileged allow contradicts a revocation decision. A later denial narrows the observed window but cannot bound every path.

**Treatment** · Check authorization state propagation and clock alignment. Enforce the revocation cutoff on every decision path.

**Closure evidence** · Trace controlled revocations through each serving path and inspect seven days of decisions for zero post-cutoff allows.

## ISO-02

**Ledger recovery target missed** · [Trace V02](../03-ISO27001-Gap-Assessment/WORKPAPERS.md#iso-02) · R03 V02

**Judgment** · 4 × 5 = 20. An actual exercise exceeded the agreed outage window by 27 minutes. The earlier pass cannot offset a recent failure.

**Treatment** · Measure recovery phases, remove the longest delay and validate the dependency sequence.

**Closure evidence** · Witness two successive representative restores within 60 minutes each, with at most ten minutes of loss and verified integrity.

## ISO-01

**Settlement exercise overdue** · [Trace V01](../03-ISO27001-Gap-Assessment/WORKPAPERS.md#iso-01) · R01 V01

**Judgment** · 3 × 5 = 15. The 121-day-old result cannot demonstrate readiness under the current service design. Settlement interruption has broad business impact.

**Treatment** · Schedule an isolated exercise, record timings and tie subsequent exercises to a named owner.

**Closure evidence** · Inspect a fresh signed exercise with measured objectives, integrity verification and a next due date within policy.

## ITGC-01

**Routine release approved after deployment** · [Trace D02](../05-ITGC-Audit/WORKPAPERS.md#itgc-01) · D02 J02

**Judgment** · 3 × 4 = 12. The recorded decision was 25 minutes late. The review could not prevent that production release.

**Treatment** · Require exact-build approval before the deployment job starts and retain the gate decision.

**Closure evidence** · Trace the next ten normal releases to earlier approvals and inspect one controlled blocked release.

## ITGC-02

**Implementer approved own release** · [Trace D03](../05-ITGC-Audit/WORKPAPERS.md#itgc-02) · D03 J03

**Judgment** · 3 × 4 = 12. The same principal performed both roles on a production change. Secondary review is unproven.

**Treatment** · Enforce independent review using stable identity IDs and check delegated roles.

**Closure evidence** · Inspect role separation in the next ten releases and verify a controlled self-approval is refused.

## AWS-02

**Critical archive versioning paused** · [Trace B02](../02-AWS-Security-Audit/WORKPAPERS.md#aws-02) · A01 B02

**Judgment** · 3 × 4 = 12. A future overwrite could remove recoverable history for critical records. The observation says nothing about prior version loss.

**Treatment** · Resume versioning and verify retention requirements for the affected interval.

**Closure evidence** · Inspect status and recover a known prior synthetic object version with a matching integrity record.

## AC-02

**Privileged review overdue** · [Trace U07](../01-Authentication-Audit/WORKPAPERS.md#ac-02) · U07

**Judgment** · 3 × 4 = 12. The expired review affects an active privileged identity. Continued business need is unknown.

**Treatment** · Obtain independent recertification or remove the grant. Assign an escalation owner for missed deadlines.

**Closure evidence** · Reconcile the grant list to dated independent decisions and verify removal in a fresh export if rejected.

## AC-01

**Privileged factor below policy** · [Trace U02](../01-Authentication-Audit/WORKPAPERS.md#ac-01) · U02

**Judgment** · 3 × 4 = 12. One of four active administrators uses OTP. A weaker method could expose high-impact privileges. The export does not establish which method a session used.

**Treatment** · Require the approved phishing-resistant method for every privileged sign-in and review recovery exceptions.

**Closure evidence** · Inspect all active admin policies and a dated sign-in record per admin showing the method enforced.

## LIN-01

**Direct root access policy differs by context** · [Trace H02/bastion](../04-Linux-Security-Audit/WORKPAPERS.md#lin-01) · H02 X04

**Judgment** · 3 × 4 = 12. A privileged route permits a direct identity under some methods. Key availability and successful login are unverified.

**Treatment** · Validate named administration and recovery paths, then align the bastion context under approved change control.

**Closure evidence** · Inspect effective configuration for both contexts and verify attributed administration in the audit trail.

## AWS-04

**Management trail delivery stale** · [Trace A02](../02-AWS-Security-Audit/WORKPAPERS.md#aws-04) · A02 T02

**Judgment** · 3 × 4 = 12. The only qualifying trail is 150 minutes behind. The recent trail covers a narrower scope, so continuity remains uncertain.

**Treatment** · Reconcile event activity with delivery health and validate the central destination and delay alerts.

**Closure evidence** · Reconcile a controlled management event to its destination and review seven days of per-trail delivery health.

## AC-03

**Privileged lifetime exceeds limit** · [Trace S06](../01-Authentication-Audit/WORKPAPERS.md#ac-03) · S06 U07

**Judgment** · 3 × 3 = 9. The lifetime is double policy and Q09 shows actual use beyond 15 minutes. No unauthorized actor is established.

**Treatment** · Align privileged session lifetime across issuance paths and verify server enforcement.

**Closure evidence** · Reperform all privileged lifetimes for a new week and confirm denial at the 900-second boundary in an approved test.

## LIN-04

**Collector heartbeat outside tolerance** · [Trace H03](../04-Linux-Security-Audit/WORKPAPERS.md#lin-04) · H03 L03

**Judgment** · 3 × 3 = 9. A local service is active but receipt is 45 minutes old. Delay could postpone detection without proving log loss.

**Treatment** · Check forwarding queues, time synchronization and collector health. Reconcile buffered records.

**Closure evidence** · Trace a synthetic event to the collector and inspect a day of heartbeat gaps against the 15-minute limit.

## AWS-01

**Incomplete public access guardrail** · [Trace B04](../02-AWS-Security-Audit/WORKPAPERS.md#aws-01) · A02 B04

**Judgment** · 2 × 4 = 8. The final block is absent at both modeled layers. Actual public exposure depends on other policies and data sensitivity.

**Treatment** · Apply the missing restriction at the appropriate layer after reviewing intended sharing.

**Closure evidence** · Reconcile all production buckets against effective settings and obtain separate policy analysis for intended external access.

## ITGC-03

**Emergency review beyond deadline** · [Trace D08](../05-ITGC-Audit/WORKPAPERS.md#itgc-03) · D08 J08

**Judgment** · 2 × 3 = 6. Sign-off occurred two hours late. It exists, but delayed independent review prolongs the exception period.

**Treatment** · Set escalation before the deadline and assign an alternate reviewer.

**Closure evidence** · Review the next three emergencies for independent recorded sign-off within 24 hours or retain open if evidence is insufficient.

## Evidence queue

| Request | Test | Unit | Owner | Due | Evidence needed |
|---|---|---|---|---|---|
| PBC-01 | [AC-02](../01-Authentication-Audit/WORKPAPERS.md#ac-02) | U04 | Access governance lead | 2026-07-03 | Provide the dated independent approval and source grant identifier for U04. |
| PBC-02 | [ISO-04](../03-ISO27001-Gap-Assessment/WORKPAPERS.md#iso-04) | V03 | Continuity lead | 2026-07-06 | Provide the reviewer attestation for R04 and evidence of their authority. |
| PBC-03 | [LIN-03](../04-Linux-Security-Audit/WORKPAPERS.md#lin-03) | H04 | Monitoring lead | 2026-07-02 | Provide an inventory-linked agent status and collector receipt for H04. |
| PBC-03 | [LIN-04](../04-Linux-Security-Audit/WORKPAPERS.md#lin-04) | H04 | Monitoring lead | 2026-07-02 | Provide an inventory-linked agent status and collector receipt for H04. |
| PBC-04 | [ITGC-01](../05-ITGC-Audit/WORKPAPERS.md#itgc-01) | D06 | Release manager | 2026-07-02 | Provide the build06 decision history, reviewer identity and immutable deployment record. |
| PBC-04 | [ITGC-02](../05-ITGC-Audit/WORKPAPERS.md#itgc-02) | D06 | Release manager | 2026-07-02 | Provide the build06 decision history, reviewer identity and immutable deployment record. |
