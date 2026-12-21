# 03 / ISO 27001 readiness · Recovery assurance

**Decision — require a repeat ledger exercise and an updated settlement exercise.** Ledger's latest recovery took 87 minutes against a 60-minute objective. Settlement has an older successful result, but its exercise is 31 days beyond the internal interval.

[20 decisions](WORKPAPERS.md) · [Latest-exercise selection](views.sql) · [SQL](tests.sql) · [Source pack](inputs/)

## Applicability and scope

This limited readiness assessment considers recovery evidence for four fictional services. The mappings below use ISO/IEC 27001:2022 Annex A as a reference. Applicability is assumed for the exercise. Northline defines every target in its [service inventory](inputs/services.csv).

| Reference | Reason for inclusion | Procedure | Additional evidence needed for wider assurance |
|---|---|---|---|
| A.8.13 · Information backup | Service owners rely on restorable data | ISO-01, ISO-03, ISO-05 | Backup scope, retention, failed jobs, recovery-point catalog and integrity procedure |
| A.5.30 · ICT readiness for business continuity | Service interruption affects settlement and reporting | ISO-01, ISO-02, ISO-04 | Approved business impact analysis, dependency map, exercise plan and signed results |

The exercise does not evaluate the complete management system, a full Statement of Applicability or certification eligibility. [ISO's overview](https://www.iso.org/standard/27001) describes the management-system context.

## Reperform the objectives

Rank attempts by start time for each service **before** testing the result. Keep old observations for comparison. The exercise uses start as the simulated interruption instant, ready as service availability and recovery point as the newest recoverable business timestamp. Production timing must also account for detection and declaration delays.

| Service / latest exercise | Elapsed / objective | Data gap / objective | Other evidence |
|---|---:|---:|---|
| Settlement / R01 | 102 / 120 min | 10 / 15 min | 121 calendar days old, limit 90 |
| Ledger / R03 | **87 / 60 min** | 10 / 10 min | Earlier R02 took 52 minutes |
| Reporting / R04 | 180 / 480 min | 195 / 240 min | Reviewer absent from extract |
| Directory / R05 | 90 / 90 min | 14 / 15 min | Meets elapsed target exactly |

**Ledger calculation.** R03 started 09:00 UTC and became ready at 10:27. Elapsed time is 5,220 seconds, 1,620 seconds above the 3,600-second limit. The data timestamp was 08:50. The ten-minute loss window meets the separate recovery point objective. The most recent trial was 35 minutes slower than R02. Two attempts cannot establish a trend or explain the cause.

## Challenge management's conclusion

A claim that all restores were successful because integrity was verified overlooks timeliness and currency. Ask for a phase-level timeline covering dependencies, provisioning, restore, validation and application release. Reconcile R04 to a signed independent review (PBC-02). The register requires two representative ledger exercises within objectives before closure.

[Ledger treatment and retest](../06-Risk-Register/REGISTER.md#iso-02) · [Settlement treatment](../06-Risk-Register/REGISTER.md#iso-01)
