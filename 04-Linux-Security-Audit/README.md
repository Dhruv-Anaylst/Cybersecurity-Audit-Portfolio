# 04 / Linux privileged access and telemetry

**Decision — resolve the context-specific SSH exception on H02 and the monitoring uncertainty on H03 and H04.** A single default SSH snapshot would miss the exception. Starting the audit from the collector would omit H04 entirely.

[24 decisions](WORKPAPERS.md) · [Population construction](views.sql) · [SQL](tests.sql) · [Source pack](inputs/)

## Population and evidence reliability

Start with the [four-host inventory](inputs/hosts.csv), then construct the Cartesian product of hosts and two required connection contexts. Left-join the eight supplied effective configuration records using the host and context pair. The model treats each pair as a unique observation. It rejects duplicate pairs and preserves missing observations as Review.

| Observation | Interpretation | Additional evidence |
|---|---|---|
| H02 / X03 / office | Direct root policy is disabled in this context | Confirm collection included the effective user and source context |
| H02 / X04 / bastion | The value is prohibit-password. The stricter direct-root prohibition is unmet | Obtain effective configuration provenance and named administrative access records |
| H03 / L03 | Agent active, last receipt 23:15 UTC | Compare host queue, collector records and time source at cutoff |
| H04 / no telemetry row | Neither local status nor receipt can be concluded | Request both artifacts once under PBC-03 |

[OpenSSH's configuration manual](https://man.openbsd.org/sshd_config#PermitRootLogin) distinguishes disabling password-based root login from disabling direct root login. X04 does not establish that a functional key exists or that anyone logged in.

## Why the denominator matters

- **Host configuration** — three observed agents are active. Four hosts require coverage. Report three evidenced passes and one review.
- **Delivery** — two hosts are within 15 minutes, one is stale by 30 minutes beyond tolerance, and one lacks evidence. Activity at the host cannot prove timely receipt.
- **Attribution** — H02 belongs to Ledger (V02). Its recovery exception deserves coordinated follow-up, but the evidence shows no causal connection between these observations.

## Change and retest plan

The systems lead should validate named administration and recovery access before any change. Recollect both effective contexts after an approved change and reconcile a named administrative event to the central log. For H03, trace delivery across one complete day and identify any buffered or dropped events. For H04, a collector receipt alone leaves the local service question unresolved.

[Root access treatment](../06-Risk-Register/REGISTER.md#lin-01) · [Monitoring treatment](../06-Risk-Register/REGISTER.md#lin-04)
