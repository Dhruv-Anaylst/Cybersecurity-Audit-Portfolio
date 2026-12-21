# ISO27001 Gap Assessment · workpapers

Synthetic evidence · Q2 2026 · [Assessment](README.md) · [CSV](evidence.csv)

Select a procedure to inspect the executable SQL. Source labels show record ID and CSV line including the header.

## ISO-01

**Latest recorded exercise is within the internal calendar-day interval** · Governance · [Procedure](tests.sql#L1)

| Unit | Decision | Measured condition | Source records |
|---|---|---|---|
| V01 | Fail | Age 121 days / limit 90 | [R01 · L2](inputs/restores.csv) / [V01 · L2](inputs/services.csv) |
| V02 | Pass | Age 13 days / limit 90 | [R03 · L4](inputs/restores.csv) / [V02 · L3](inputs/services.csv) |
| V03 | Pass | Age 51 days / limit 180 | [R04 · L5](inputs/restores.csv) / [V03 · L4](inputs/services.csv) |
| V04 | Pass | Age 9 days / limit 90 | [R05 · L6](inputs/restores.csv) / [V04 · L5](inputs/services.csv) |

## ISO-02

**Latest restore meets the service recovery time objective** · Operation · [Procedure](tests.sql#L6)

| Unit | Decision | Measured condition | Source records |
|---|---|---|---|
| V01 | Pass | Restore 6120 seconds / limit 7200 | [R01 · L2](inputs/restores.csv) / [V01 · L2](inputs/services.csv) |
| V02 | Fail | Restore 5220 seconds / limit 3600 | [R03 · L4](inputs/restores.csv) / [V02 · L3](inputs/services.csv) |
| V03 | Pass | Restore 10800 seconds / limit 28800 | [R04 · L5](inputs/restores.csv) / [V03 · L4](inputs/services.csv) |
| V04 | Pass | Restore 5400 seconds / limit 5400 | [R05 · L6](inputs/restores.csv) / [V04 · L5](inputs/services.csv) |

## ISO-03

**Latest recovery point meets the service data loss objective** · Operation · [Procedure](tests.sql#L11)

| Unit | Decision | Measured condition | Source records |
|---|---|---|---|
| V01 | Pass | Data gap 600 seconds / limit 900 | [R01 · L2](inputs/restores.csv) / [V01 · L2](inputs/services.csv) |
| V02 | Pass | Data gap 600 seconds / limit 600 | [R03 · L4](inputs/restores.csv) / [V02 · L3](inputs/services.csv) |
| V03 | Pass | Data gap 11700 seconds / limit 14400 | [R04 · L5](inputs/restores.csv) / [V03 · L4](inputs/services.csv) |
| V04 | Pass | Data gap 840 seconds / limit 900 | [R05 · L6](inputs/restores.csv) / [V04 · L5](inputs/services.csv) |

## ISO-04

**Latest restore has documented review** · Governance · [Procedure](tests.sql#L16)

| Unit | Decision | Measured condition | Source records |
|---|---|---|---|
| V01 | Pass | Reviewer = P12 | [R01 · L2](inputs/restores.csv) / [V01 · L2](inputs/services.csv) |
| V02 | Pass | Reviewer = P12 | [R03 · L4](inputs/restores.csv) / [V02 · L3](inputs/services.csv) |
| V03 | Review | Reviewer = unknown | [R04 · L5](inputs/restores.csv) / [V03 · L4](inputs/services.csv) |
| V04 | Pass | Reviewer = P13 | [R05 · L6](inputs/restores.csv) / [V04 · L5](inputs/services.csv) |

## ISO-05

**Latest restore has verified integrity** · Operation · [Procedure](tests.sql#L20)

| Unit | Decision | Measured condition | Source records |
|---|---|---|---|
| V01 | Pass | Integrity = verified | [R01 · L2](inputs/restores.csv) / [V01 · L2](inputs/services.csv) |
| V02 | Pass | Integrity = verified | [R03 · L4](inputs/restores.csv) / [V02 · L3](inputs/services.csv) |
| V03 | Pass | Integrity = verified | [R04 · L5](inputs/restores.csv) / [V03 · L4](inputs/services.csv) |
| V04 | Pass | Integrity = verified | [R05 · L6](inputs/restores.csv) / [V04 · L5](inputs/services.csv) |
