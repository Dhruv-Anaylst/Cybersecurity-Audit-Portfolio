# Authentication and access control

**Simulated engagement · Windows laptop W01**

The local password policy allows shorter passwords than the training baseline. Whether both administrators still need access remains open.

## Procedure

Compare the local account list with approved access records. Read the minimum length and lockout threshold from the policy snapshot. Review all three firewall profiles and both audit outcomes.

[Evidence and assessment](evidence.csv) · Synthetic observations supplied for this exercise.

| ID | Internal criterion | Observation | Result |
|---|---|---|---|
| AC-01 | Guest must be disabled | Guest enabled = false | Pass |
| AC-02 | Every administrator needs recorded approval | Admin A approved, Admin B approval file unavailable | Review |
| AC-03 | Enabled human accounts must require passwords | 3 of 3 require passwords | Pass |
| AC-04 | Minimum password length must be at least 14 | Local minimum = 8 characters | Fail |
| AC-05 | Lockout threshold must be 1 to 10 | Threshold = 5 attempts | Pass |
| AC-06 | Enable all firewall profiles | Domain, Private and Public enabled | Pass |
| AC-07 | Real-time endpoint protection must be active | Real-time protection active | Pass |
| AC-08 | Audit successful and failed logons | Logon = Success and Failure | Pass |

## Finding AC-04 · Short local passwords permitted

Likelihood **3/5** × impact **4/5** = **12/25**. Password-only local access makes guessing plausible. Administrative access could expose the entire workstation, though lockout limits repeated attempts.

- **Owner** — Endpoint lead
- **Action** — Set the approved 14-character minimum and review existing accounts.
- **Closure test** — Collect a fresh policy export and verify the effective minimum is at least 14.

## Limits and follow-up

Request Admin B’s signed access approval. The configured minimum alone cannot establish the length of any existing password.

[Risk register](../06-Risk-Register/) · [Portfolio](../README.md)
