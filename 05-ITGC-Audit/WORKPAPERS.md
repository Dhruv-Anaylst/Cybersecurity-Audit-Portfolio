# ITGC Audit · workpapers

Synthetic evidence · Q2 2026 · [Assessment](README.md) · [CSV](evidence.csv)

Select a procedure to inspect the executable SQL. Source labels show record ID and CSV line including the header.

## ITGC-01

**Normal deployments have approval for the deployed build strictly before release** · Operation · [Procedure](tests.sql#L1)

| Unit | Decision | Measured condition | Source records |
|---|---|---|---|
| D01 | Pass | Approval minus deployment = -3600 seconds | [D01 · L2](inputs/deployments.csv) / [J01 · L2](inputs/approvals.csv) |
| D02 | Fail | Approval minus deployment = 1500 seconds | [D02 · L3](inputs/deployments.csv) / [J02 · L3](inputs/approvals.csv) |
| D03 | Pass | Approval minus deployment = -600 seconds | [D03 · L4](inputs/deployments.csv) / [J03 · L4](inputs/approvals.csv) |
| D05 | Pass | Approval minus deployment = -3600 seconds | [D05 · L6](inputs/deployments.csv) / [J05 · L6](inputs/approvals.csv) |
| D06 | Review | Exact approval unavailable | [D06 · L7](inputs/deployments.csv) / [J06 · L7](inputs/approvals.csv) |
| D07 | Pass | Approval minus deployment = -3600 seconds | [D07 · L8](inputs/deployments.csv) / [J07 · L8](inputs/approvals.csv) |
| D09 | Pass | Approval minus deployment = -3000 seconds | [D09 · L10](inputs/deployments.csv) / [J09 · L10](inputs/approvals.csv) |
| D10 | Pass | Approval minus deployment = -1200 seconds | [D10 · L11](inputs/deployments.csv) / [J10 · L11](inputs/approvals.csv) / [J11 · L12](inputs/approvals.csv) |
| D12 | Pass | Approval minus deployment = -7200 seconds | [D12 · L13](inputs/deployments.csv) / [J12 · L13](inputs/approvals.csv) |

## ITGC-02

**The authorizing reviewer is independent of the implementer** · Operation · [Procedure](tests.sql#L6)

| Unit | Decision | Measured condition | Source records |
|---|---|---|---|
| D01 | Pass | Implementer P01 / approver P07 | [D01 · L2](inputs/deployments.csv) / [J01 · L2](inputs/approvals.csv) |
| D02 | Pass | Implementer P02 / approver P07 | [D02 · L3](inputs/deployments.csv) / [J02 · L3](inputs/approvals.csv) |
| D03 | Fail | Implementer P03 / approver P03 | [D03 · L4](inputs/deployments.csv) / [J03 · L4](inputs/approvals.csv) |
| D04 | Pass | Implementer P03 / approver P08 | [D04 · L5](inputs/deployments.csv) / [J04 · L5](inputs/approvals.csv) |
| D05 | Pass | Implementer P04 / approver P08 | [D05 · L6](inputs/deployments.csv) / [J05 · L6](inputs/approvals.csv) |
| D06 | Review | Implementer P01 / approver unknown | [D06 · L7](inputs/deployments.csv) / [J06 · L7](inputs/approvals.csv) |
| D07 | Pass | Implementer P03 / approver P09 | [D07 · L8](inputs/deployments.csv) / [J07 · L8](inputs/approvals.csv) |
| D08 | Pass | Implementer P05 / approver P09 | [D08 · L9](inputs/deployments.csv) / [J08 · L9](inputs/approvals.csv) |
| D09 | Pass | Implementer P01 / approver P09 | [D09 · L10](inputs/deployments.csv) / [J09 · L10](inputs/approvals.csv) |
| D10 | Pass | Implementer P02 / approver P07 | [D10 · L11](inputs/deployments.csv) / [J10 · L11](inputs/approvals.csv) / [J11 · L12](inputs/approvals.csv) |
| D12 | Pass | Implementer P04 / approver P09 | [D12 · L13](inputs/deployments.csv) / [J12 · L13](inputs/approvals.csv) |

## ITGC-03

**Emergency changes have retrospective sign-off within 24 hours** · Operation · [Procedure](tests.sql#L11)

| Unit | Decision | Measured condition | Source records |
|---|---|---|---|
| D04 | Pass | Retrospective lag = 86400 seconds | [D04 · L5](inputs/deployments.csv) / [J04 · L5](inputs/approvals.csv) |
| D08 | Fail | Retrospective lag = 93600 seconds | [D08 · L9](inputs/deployments.csv) / [J08 · L9](inputs/approvals.csv) |

## ITGC-04

**Approval register includes the exact released artifact** · Operation · [Procedure](tests.sql#L16)

| Unit | Decision | Measured condition | Source records |
|---|---|---|---|
| D01 | Pass | Deployed build01 / approved build01 | [D01 · L2](inputs/deployments.csv) / [J01 · L2](inputs/approvals.csv) |
| D02 | Pass | Deployed build02 / approved build02 | [D02 · L3](inputs/deployments.csv) / [J02 · L3](inputs/approvals.csv) |
| D03 | Pass | Deployed build03 / approved build03 | [D03 · L4](inputs/deployments.csv) / [J03 · L4](inputs/approvals.csv) |
| D04 | Pass | Deployed build04 / approved build04 | [D04 · L5](inputs/deployments.csv) / [J04 · L5](inputs/approvals.csv) |
| D05 | Pass | Deployed build05 / approved build05 | [D05 · L6](inputs/deployments.csv) / [J05 · L6](inputs/approvals.csv) |
| D06 | Fail | Deployed build06 / approved build06-old | [D06 · L7](inputs/deployments.csv) / [J06 · L7](inputs/approvals.csv) |
| D07 | Pass | Deployed build07 / approved build07 | [D07 · L8](inputs/deployments.csv) / [J07 · L8](inputs/approvals.csv) |
| D08 | Pass | Deployed build08 / approved build08 | [D08 · L9](inputs/deployments.csv) / [J08 · L9](inputs/approvals.csv) |
| D09 | Pass | Deployed build09 / approved build09 | [D09 · L10](inputs/deployments.csv) / [J09 · L10](inputs/approvals.csv) |
| D10 | Pass | Deployed build10 / approved build10, build10-old | [D10 · L11](inputs/deployments.csv) / [J10 · L11](inputs/approvals.csv) / [J11 · L12](inputs/approvals.csv) |
| D12 | Pass | Deployed build12 / approved build12 | [D12 · L13](inputs/deployments.csv) / [J12 · L13](inputs/approvals.csv) |

## ITGC-05

**Departing users are disabled within 24 hours** · Operation · [Procedure](tests.sql#L21)

| Unit | Decision | Measured condition | Source records |
|---|---|---|---|
| E01 | Pass | Elapsed 7200 seconds | [E01 · L2](inputs/departures.csv) / [Z01 · L2](inputs/disablements.csv) |
| E02 | Pass | Elapsed 86400 seconds | [E02 · L3](inputs/departures.csv) / [Z02 · L3](inputs/disablements.csv) |
