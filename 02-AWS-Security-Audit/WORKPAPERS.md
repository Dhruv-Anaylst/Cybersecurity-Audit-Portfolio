# AWS Security Audit · workpapers

Synthetic evidence · Q2 2026 · [Assessment](README.md) · [CSV](evidence.csv)

Select a procedure to inspect the executable SQL. Source labels show record ID and CSV line including the header.

## AWS-01

**All four public access blocks apply to each production bucket** · Design · [Procedure](tests.sql#L1)

| Unit | Decision | Measured condition | Source records |
|---|---|---|---|
| B01 | Pass | Effective flags 1 / 1 / 1 / 1 | [A01 · L2](inputs/accounts.csv) / [B01 · L2](inputs/buckets.csv) |
| B02 | Pass | Effective flags 1 / 1 / 1 / 1 | [A01 · L2](inputs/accounts.csv) / [B02 · L3](inputs/buckets.csv) |
| B03 | Pass | Effective flags 1 / 1 / 1 / 1 | [A02 · L3](inputs/accounts.csv) / [B03 · L4](inputs/buckets.csv) |
| B04 | Fail | Effective flags 1 / 1 / 1 / 0 | [A02 · L3](inputs/accounts.csv) / [B04 · L5](inputs/buckets.csv) |
| B06 | Pass | Effective flags 1 / 1 / 1 / 1 | [A02 · L3](inputs/accounts.csv) / [B06 · L7](inputs/buckets.csv) |

## AWS-02

**Critical production buckets have versioning enabled** · Design · [Procedure](tests.sql#L11)

| Unit | Decision | Measured condition | Source records |
|---|---|---|---|
| B01 | Pass | Versioning = Enabled | [A01 · L2](inputs/accounts.csv) / [B01 · L2](inputs/buckets.csv) |
| B02 | Fail | Versioning = Suspended | [A01 · L2](inputs/accounts.csv) / [B02 · L3](inputs/buckets.csv) |
| B03 | Pass | Versioning = Enabled | [A02 · L3](inputs/accounts.csv) / [B03 · L4](inputs/buckets.csv) |

## AWS-03

**Each production account has a logging multi-region trail with management reads and writes** · Design · [Procedure](tests.sql#L17)

| Unit | Decision | Measured condition | Source records |
|---|---|---|---|
| A01 | Pass | 1 qualifying trails of 1 | [A01 · L2](inputs/accounts.csv) / [T01 · L2](inputs/trails.csv) |
| A02 | Pass | 1 qualifying trails of 2 | [A02 · L3](inputs/accounts.csv) / [T02 · L3](inputs/trails.csv) / [T03 · L4](inputs/trails.csv) |

## AWS-04

**At least one qualifying trail delivered within the last 60 minutes** · Operation · [Procedure](tests.sql#L26)

| Unit | Decision | Measured condition | Source records |
|---|---|---|---|
| A01 | Pass | Latest qualifying delivery = 2026-06-30T23:55:00Z | [A01 · L2](inputs/accounts.csv) / [T01 · L2](inputs/trails.csv) |
| A02 | Fail | Latest qualifying delivery = 2026-06-30T21:30:00Z | [A02 · L3](inputs/accounts.csv) / [T02 · L3](inputs/trails.csv) |
