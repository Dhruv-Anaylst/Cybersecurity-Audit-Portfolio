# Linux Security Audit · workpapers

Synthetic evidence · Q2 2026 · [Assessment](README.md) · [CSV](evidence.csv)

Select a procedure to inspect the executable SQL. Source labels show record ID and CSV line including the header.

## LIN-01

**Direct root login is disabled in every required SSH context** · Design · [Procedure](tests.sql#L1)

| Unit | Decision | Measured condition | Source records |
|---|---|---|---|
| H01/bastion | Pass | PermitRootLogin = no | [H01 · L2](inputs/hosts.csv) / [X02 · L3](inputs/ssh.csv) |
| H01/office | Pass | PermitRootLogin = no | [H01 · L2](inputs/hosts.csv) / [X01 · L2](inputs/ssh.csv) |
| H02/bastion | Fail | PermitRootLogin = prohibit-password | [H02 · L3](inputs/hosts.csv) / [X04 · L5](inputs/ssh.csv) |
| H02/office | Pass | PermitRootLogin = no | [H02 · L3](inputs/hosts.csv) / [X03 · L4](inputs/ssh.csv) |
| H03/bastion | Pass | PermitRootLogin = no | [H03 · L4](inputs/hosts.csv) / [X06 · L7](inputs/ssh.csv) |
| H03/office | Pass | PermitRootLogin = no | [H03 · L4](inputs/hosts.csv) / [X05 · L6](inputs/ssh.csv) |
| H04/bastion | Pass | PermitRootLogin = no | [H04 · L5](inputs/hosts.csv) / [X08 · L9](inputs/ssh.csv) |
| H04/office | Pass | PermitRootLogin = no | [H04 · L5](inputs/hosts.csv) / [X07 · L8](inputs/ssh.csv) |

## LIN-02

**Password and keyboard-interactive methods are disabled in each context** · Design · [Procedure](tests.sql#L5)

| Unit | Decision | Measured condition | Source records |
|---|---|---|---|
| H01/bastion | Pass | Password = no / interactive = no | [H01 · L2](inputs/hosts.csv) / [X02 · L3](inputs/ssh.csv) |
| H01/office | Pass | Password = no / interactive = no | [H01 · L2](inputs/hosts.csv) / [X01 · L2](inputs/ssh.csv) |
| H02/bastion | Pass | Password = no / interactive = no | [H02 · L3](inputs/hosts.csv) / [X04 · L5](inputs/ssh.csv) |
| H02/office | Pass | Password = no / interactive = no | [H02 · L3](inputs/hosts.csv) / [X03 · L4](inputs/ssh.csv) |
| H03/bastion | Pass | Password = no / interactive = no | [H03 · L4](inputs/hosts.csv) / [X06 · L7](inputs/ssh.csv) |
| H03/office | Pass | Password = no / interactive = no | [H03 · L4](inputs/hosts.csv) / [X05 · L6](inputs/ssh.csv) |
| H04/bastion | Pass | Password = no / interactive = no | [H04 · L5](inputs/hosts.csv) / [X08 · L9](inputs/ssh.csv) |
| H04/office | Pass | Password = no / interactive = no | [H04 · L5](inputs/hosts.csv) / [X07 · L8](inputs/ssh.csv) |

## LIN-03

**Host audit service is active** · Design · [Procedure](tests.sql#L11)

| Unit | Decision | Measured condition | Source records |
|---|---|---|---|
| H01 | Pass | Agent active = 1 | [H01 · L2](inputs/hosts.csv) / [L01 · L2](inputs/telemetry.csv) |
| H02 | Pass | Agent active = 1 | [H02 · L3](inputs/hosts.csv) / [L02 · L3](inputs/telemetry.csv) |
| H03 | Pass | Agent active = 1 | [H03 · L4](inputs/hosts.csv) / [L03 · L4](inputs/telemetry.csv) |
| H04 | Review | Agent active = unknown | [H04 · L5](inputs/hosts.csv) |

## LIN-04

**Collector received a host heartbeat within 15 minutes** · Operation · [Procedure](tests.sql#L16)

| Unit | Decision | Measured condition | Source records |
|---|---|---|---|
| H01 | Pass | Last receipt = 2026-06-30T23:58:00Z | [H01 · L2](inputs/hosts.csv) / [L01 · L2](inputs/telemetry.csv) |
| H02 | Pass | Last receipt = 2026-06-30T23:52:00Z | [H02 · L3](inputs/hosts.csv) / [L02 · L3](inputs/telemetry.csv) |
| H03 | Fail | Last receipt = 2026-06-30T23:15:00Z | [H03 · L4](inputs/hosts.csv) / [L03 · L4](inputs/telemetry.csv) |
| H04 | Review | Last receipt = unknown | [H04 · L5](inputs/hosts.csv) |
