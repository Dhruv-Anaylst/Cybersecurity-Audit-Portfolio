# Disposition workpaper

Northline · synthetic Q3 2026 · [Policy and interpretation](../README.md) · [Decision SQL](../lifecycle.sql)

**7** Pass / **6** Fail / **4** Review / **3** Held / **4** Pending

Source IDs follow each case from rule through hold, event and independent observation. An open hold can extend the deadline again. A deadline breach never authorizes deletion.

| Case | Copy | Decision | Reason | Deadline assessed in UTC | Source IDs |
|---|---|---|---|---|---|
| C01 | archive | **Pass** | verified removal | 2026-08-30 00:00:00 | P03 E03 O03 |
| C01 | index | **Fail** | late purge | 2026-07-31 00:00:00 | P02 E02 O02 |
| C01 | primary | **Pass** | verified removal | 2026-07-31 00:00:00 | P01 E01 O01 |
| C02 | archive | **Pass** | verified removal | 2026-09-18 00:00:00 | P03 H01 E06 O06 |
| C02 | index | **Pass** | verified removal | 2026-08-19 00:00:00 | P02 H01 E05 O05 |
| C02 | primary | **Fail** | late purge | 2026-08-26 00:00:00 | P01 H01 H02 H03 E04 O04 |
| C03 | archive | **Pass** | verified removal | 2026-09-29 00:00:00 | P06 E08 O09 |
| C03 | index | **Fail** | present after purge | 2026-08-15 00:00:00 | P05 E07 O08 |
| C03 | primary | **Held** | preserve | 2026-10-27 00:00:00 | P04 H04 O07 |
| C04 | archive | **Held** | preserve | 2026-10-29 00:00:00 | P03 H05 O12 |
| C04 | index | **Pass** | verified removal | 2026-08-31 00:00:00 | P02 E09 O11 |
| C04 | primary | **Fail** | overdue present | 2026-08-31 00:00:00 | P01 H05 O10 |
| C05 | archive | **Pending** | within window | 2026-10-09 00:00:00 | P03 O15 |
| C05 | index | **Fail** | overdue present | 2026-09-09 00:00:00 | P02 E11 O14 |
| C05 | primary | **Review** | unproven absence | 2026-09-09 00:00:00 | P01 E10 O13 |
| C06 | archive | **Pending** | within window | 2026-11-03 00:00:00 | P06 O18 |
| C06 | index | **Fail** | purge during hold | 2026-09-26 00:00:00 | P05 H06 E13 O17 |
| C06 | primary | **Review** | stale read | 2026-09-19 00:00:00 | P04 E12 O16 |
| C07 | archive | **Review** | unproven absence | 2026-11-15 00:00:00 | P03 H07 O21 |
| C07 | index | **Review** | missing read | 2026-09-30 00:00:00 | P02 |
| C07 | primary | **Pass** | verified removal | 2026-09-30 00:00:00 | P01 E14 O19 |
| C08 | archive | **Pending** | within window | 2026-12-09 00:00:00 | P06 O24 |
| C08 | index | **Pending** | within window | 2026-10-25 00:00:00 | P05 E15 O23 |
| C08 | primary | **Held** | preserve | 2026-11-09 00:00:00 | P04 H08 O22 |
