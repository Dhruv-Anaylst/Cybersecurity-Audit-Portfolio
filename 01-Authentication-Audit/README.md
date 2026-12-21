# 01 / Identity and session enforcement

**Decision — escalate the revocation exception.** The authorization log includes an allowed request for an administrator 90 seconds after revocation. Testing expiration alone would have missed it. The sample shows a policy failure. It cannot establish who made the request or whether any data changed.

[29 decisions](WORKPAPERS.md) · [SQL](tests.sql) · [Source pack](inputs/) · [Treatment](../06-Risk-Register/REGISTER.md#ac-05)

## Scope and evidence model

Northline's simulated identity service issues a session after authentication. At the gateway each request receives an allow or deny decision. Three exports cover different questions.

| Export | Unit and purpose | Blind spot |
|---|---|---|
| [Principals](inputs/principals.csv) | 8 identities at cutoff. Four active admins require independently approved access and a phishing-resistant method. | Configuration cannot prove the method used during a particular sign-in. |
| [Sessions](inputs/sessions.csv) | 7 issued sessions, 6 privileged. The maximum privileged lifetime is 900 seconds. | No token contents, password material or live credentials are present. |
| [Decisions](inputs/decisions.csv) | 12 gateway decisions. Three fall on or after recorded revocation. | A decision record cannot establish downstream side effects. |

The exercise treats roles as stable during the quarter. Current status applies only to the entitlement review. S05 remains in the lifetime population even though U05 was subsequently disabled. Production testing would need effective-dated role history and the full list of authorization paths.

## Reconstruct the S02 decision

| UTC on 2 June | Record | Observation | Audit implication |
|---|---|---|---|
| 09:00:00 | S02 | Session issued to U02 | Expiry at 09:15:00 meets the lifetime rule |
| 09:04:00 | Q03 | Allowed | Before revocation |
| 09:05:00 | S02 | Revocation recorded | Policy requires denial from this instant |
| 09:06:30 | Q04 | Allowed | **AC-05 fails** while AC-04 passes |
| 09:07:00 | Q05 | Denied | One later decision, with no recorded denial reason |

The observed allow is 510 seconds before expiry. The next denial cannot establish the exact moment enforcement resumed. A reviewer should compare the authoritative revocation event, decision-service clocks and propagation records before attributing a cause. An unsynchronized timestamp or a late export could alter the sequence.

~~~sh
python 07-Audit-Automation/audit.py --trace AC-05 Q04
python 07-Audit-Automation/audit.py --trace AC-04 Q04
~~~

## Other exceptions and follow-up

- **U02** has OTP configured. This misses the stronger internal requirement. Its association with S02 does not establish a causal relationship with Q04.
- **U07** has a review due 15 June. Its session S06 has a 30-minute lifetime. Q09 was allowed 16 minutes after issue, beyond the 15-minute policy and within the recorded expiry. These are separate governance and issuance decisions.
- **U04** has no reviewer in the supplied record. Request PBC-01 before concluding that access was unapproved.

Ask the identity lead to reconcile all revocation events with gateway decisions for the affected interval. Closure requires time-aligned records from each serving path and the [specified retest window](../06-Risk-Register/REGISTER.md#ac-05).

**Technical reference** · [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) discusses server-side invalidation. The 900-second rule and immediate cutoff are Northline criteria.
