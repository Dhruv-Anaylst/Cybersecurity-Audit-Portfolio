# Procedure results

Q2 2026 · Synthetic case · [Method](METHOD.md) · [Issue register](../06-Risk-Register/REGISTER.md)

Each count represents a procedure applied to one unit. The same unit can appear in several rows.

| Procedure | Criterion | Lens | Pass | Fail | Review | Total |
|---|---|---|---:|---:|---:|---:|
| [AC-01](../01-Authentication-Audit/WORKPAPERS.md#ac-01) | Active administrators use phishing-resistant MFA | Design | 3 | 1 | 0 | 4 |
| [AC-02](../01-Authentication-Audit/WORKPAPERS.md#ac-02) | Active administrators have independent, current approval | Governance | 2 | 1 | 1 | 4 |
| [AC-03](../01-Authentication-Audit/WORKPAPERS.md#ac-03) | Privileged sessions have a maximum lifetime of 900 seconds | Design | 5 | 1 | 0 | 6 |
| [AC-04](../01-Authentication-Audit/WORKPAPERS.md#ac-04) | No allowed request at or after expiration | Operation | 12 | 0 | 0 | 12 |
| [AC-05](../01-Authentication-Audit/WORKPAPERS.md#ac-05) | Deny requests from the instant of revocation | Operation | 2 | 1 | 0 | 3 |
| [AWS-01](../02-AWS-Security-Audit/WORKPAPERS.md#aws-01) | All four public access blocks apply to each production bucket | Design | 4 | 1 | 0 | 5 |
| [AWS-02](../02-AWS-Security-Audit/WORKPAPERS.md#aws-02) | Critical production buckets have versioning enabled | Design | 2 | 1 | 0 | 3 |
| [AWS-03](../02-AWS-Security-Audit/WORKPAPERS.md#aws-03) | Each production account has a logging multi-region trail with management reads and writes | Design | 2 | 0 | 0 | 2 |
| [AWS-04](../02-AWS-Security-Audit/WORKPAPERS.md#aws-04) | At least one qualifying trail delivered within the last 60 minutes | Operation | 1 | 1 | 0 | 2 |
| [ISO-01](../03-ISO27001-Gap-Assessment/WORKPAPERS.md#iso-01) | Latest recorded exercise is within the internal calendar-day interval | Governance | 3 | 1 | 0 | 4 |
| [ISO-02](../03-ISO27001-Gap-Assessment/WORKPAPERS.md#iso-02) | Latest restore meets the service recovery time objective | Operation | 3 | 1 | 0 | 4 |
| [ISO-03](../03-ISO27001-Gap-Assessment/WORKPAPERS.md#iso-03) | Latest recovery point meets the service data loss objective | Operation | 4 | 0 | 0 | 4 |
| [ISO-04](../03-ISO27001-Gap-Assessment/WORKPAPERS.md#iso-04) | Latest restore has documented review | Governance | 3 | 0 | 1 | 4 |
| [ISO-05](../03-ISO27001-Gap-Assessment/WORKPAPERS.md#iso-05) | Latest restore has verified integrity | Operation | 4 | 0 | 0 | 4 |
| [LIN-01](../04-Linux-Security-Audit/WORKPAPERS.md#lin-01) | Direct root login is disabled in every required SSH context | Design | 7 | 1 | 0 | 8 |
| [LIN-02](../04-Linux-Security-Audit/WORKPAPERS.md#lin-02) | Password and keyboard-interactive methods are disabled in each context | Design | 8 | 0 | 0 | 8 |
| [LIN-03](../04-Linux-Security-Audit/WORKPAPERS.md#lin-03) | Host audit service is active | Design | 3 | 0 | 1 | 4 |
| [LIN-04](../04-Linux-Security-Audit/WORKPAPERS.md#lin-04) | Collector received a host heartbeat within 15 minutes | Operation | 2 | 1 | 1 | 4 |
| [ITGC-01](../05-ITGC-Audit/WORKPAPERS.md#itgc-01) | Normal deployments have approval for the deployed build strictly before release | Operation | 7 | 1 | 1 | 9 |
| [ITGC-02](../05-ITGC-Audit/WORKPAPERS.md#itgc-02) | The authorizing reviewer is independent of the implementer | Operation | 9 | 1 | 1 | 11 |
| [ITGC-03](../05-ITGC-Audit/WORKPAPERS.md#itgc-03) | Emergency changes have retrospective sign-off within 24 hours | Operation | 1 | 1 | 0 | 2 |
| [ITGC-04](../05-ITGC-Audit/WORKPAPERS.md#itgc-04) | Approval register includes the exact released artifact | Operation | 10 | 1 | 0 | 11 |
| [ITGC-05](../05-ITGC-Audit/WORKPAPERS.md#itgc-05) | Departing users are disabled within 24 hours | Operation | 2 | 0 | 0 | 2 |
| **All** | | | **99** | **15** | **6** | **120** |
