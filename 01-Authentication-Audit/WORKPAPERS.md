# Authentication Audit · workpapers

Synthetic evidence · Q2 2026 · [Assessment](README.md) · [CSV](evidence.csv)

Select a procedure to inspect the executable SQL. Source labels show record ID and CSV line including the header.

## AC-01

**Active administrators use phishing-resistant MFA** · Design · [Procedure](tests.sql#L1)

| Unit | Decision | Measured condition | Source records |
|---|---|---|---|
| U01 | Pass | MFA method = phishing_resistant | [U01 · L2](inputs/principals.csv) |
| U02 | Fail | MFA method = otp | [U02 · L3](inputs/principals.csv) |
| U04 | Pass | MFA method = phishing_resistant | [U04 · L5](inputs/principals.csv) |
| U07 | Pass | MFA method = phishing_resistant | [U07 · L8](inputs/principals.csv) |

## AC-02

**Active administrators have independent, current approval** · Governance · [Procedure](tests.sql#L6)

| Unit | Decision | Measured condition | Source records |
|---|---|---|---|
| U01 | Pass | Owner P01 / approver P09 / due 2026-07-30 | [U01 · L2](inputs/principals.csv) |
| U02 | Pass | Owner P02 / approver P09 / due 2026-07-15 | [U02 · L3](inputs/principals.csv) |
| U04 | Review | Owner P04 / approver unknown / due 2026-07-15 | [U04 · L5](inputs/principals.csv) |
| U07 | Fail | Owner P07 / approver P09 / due 2026-06-15 | [U07 · L8](inputs/principals.csv) |

## AC-03

**Privileged sessions have a maximum lifetime of 900 seconds** · Design · [Procedure](tests.sql#L12)

| Unit | Decision | Measured condition | Source records |
|---|---|---|---|
| S01 | Pass | Lifetime 900 seconds | [S01 · L2](inputs/sessions.csv) / [U01 · L2](inputs/principals.csv) |
| S02 | Pass | Lifetime 900 seconds | [S02 · L3](inputs/sessions.csv) / [U02 · L3](inputs/principals.csv) |
| S04 | Pass | Lifetime 900 seconds | [S04 · L5](inputs/sessions.csv) / [U04 · L5](inputs/principals.csv) |
| S05 | Pass | Lifetime 900 seconds | [S05 · L6](inputs/sessions.csv) / [U05 · L6](inputs/principals.csv) |
| S06 | Fail | Lifetime 1800 seconds | [S06 · L7](inputs/sessions.csv) / [U07 · L8](inputs/principals.csv) |
| S07 | Pass | Lifetime 900 seconds | [S07 · L8](inputs/sessions.csv) / [U01 · L2](inputs/principals.csv) |

## AC-04

**No allowed request at or after expiration** · Operation · [Procedure](tests.sql#L19)

| Unit | Decision | Measured condition | Source records |
|---|---|---|---|
| Q01 | Pass | allow / -1 seconds relative to expiry | [Q01 · L2](inputs/decisions.csv) / [S01 · L2](inputs/sessions.csv) / [U01 · L2](inputs/principals.csv) |
| Q02 | Pass | deny / +0 seconds relative to expiry | [Q02 · L3](inputs/decisions.csv) / [S01 · L2](inputs/sessions.csv) / [U01 · L2](inputs/principals.csv) |
| Q03 | Pass | allow / -660 seconds relative to expiry | [Q03 · L4](inputs/decisions.csv) / [S02 · L3](inputs/sessions.csv) / [U02 · L3](inputs/principals.csv) |
| Q04 | Pass | allow / -510 seconds relative to expiry | [Q04 · L5](inputs/decisions.csv) / [S02 · L3](inputs/sessions.csv) / [U02 · L3](inputs/principals.csv) |
| Q05 | Pass | deny / -480 seconds relative to expiry | [Q05 · L6](inputs/decisions.csv) / [S02 · L3](inputs/sessions.csv) / [U02 · L3](inputs/principals.csv) |
| Q06 | Pass | allow / -1080 seconds relative to expiry | [Q06 · L7](inputs/decisions.csv) / [S03 · L4](inputs/sessions.csv) / [U03 · L4](inputs/principals.csv) |
| Q07 | Pass | deny / -420 seconds relative to expiry | [Q07 · L8](inputs/decisions.csv) / [S04 · L5](inputs/sessions.csv) / [U04 · L5](inputs/principals.csv) |
| Q08 | Pass | allow / -60 seconds relative to expiry | [Q08 · L9](inputs/decisions.csv) / [S05 · L6](inputs/sessions.csv) / [U05 · L6](inputs/principals.csv) |
| Q09 | Pass | allow / -840 seconds relative to expiry | [Q09 · L10](inputs/decisions.csv) / [S06 · L7](inputs/sessions.csv) / [U07 · L8](inputs/principals.csv) |
| Q10 | Pass | deny / +0 seconds relative to expiry | [Q10 · L11](inputs/decisions.csv) / [S07 · L8](inputs/sessions.csv) / [U01 · L2](inputs/principals.csv) |
| Q11 | Pass | allow / -421 seconds relative to expiry | [Q11 · L12](inputs/decisions.csv) / [S04 · L5](inputs/sessions.csv) / [U04 · L5](inputs/principals.csv) |
| Q12 | Pass | allow / -180 seconds relative to expiry | [Q12 · L13](inputs/decisions.csv) / [S07 · L8](inputs/sessions.csv) / [U01 · L2](inputs/principals.csv) |

## AC-05

**Deny requests from the instant of revocation** · Operation · [Procedure](tests.sql#L25)

| Unit | Decision | Measured condition | Source records |
|---|---|---|---|
| Q04 | Fail | allow / 90 seconds after revocation | [Q04 · L5](inputs/decisions.csv) / [S02 · L3](inputs/sessions.csv) / [U02 · L3](inputs/principals.csv) |
| Q05 | Pass | deny / 120 seconds after revocation | [Q05 · L6](inputs/decisions.csv) / [S02 · L3](inputs/sessions.csv) / [U02 · L3](inputs/principals.csv) |
| Q07 | Pass | deny / 0 seconds after revocation | [Q07 · L8](inputs/decisions.csv) / [S04 · L5](inputs/sessions.csv) / [U04 · L5](inputs/principals.csv) |
