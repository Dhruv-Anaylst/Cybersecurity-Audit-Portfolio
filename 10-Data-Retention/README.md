# 10 / Data retention and preservation assurance

**Decision for the simulated risk committee** — Escalate a confirmed index deletion during preservation hold H06. Reconcile an archive that appears absent under H07 and an index still present after a confirmed purge. Preserve affected evidence while owners investigate. This audit produces no deletion instructions or live system changes.

Northline · Q3 2026 · Fictional internal policy DR-7 · 8 closed cases across 3 systems

[Decision workpaper](outputs/WORKPAPER.md) · [Analyst CSV](outputs/decisions.csv) · [Findings and retests](FOLLOW-UP.md) · [SQL](lifecycle.sql) · [Data contract](DATA.md)

## Executive assessment

| Outcome | Copies | Evidence meaning |
|---|---:|---|
| Pass | 7 | A timely confirmed purge and subsequent end-of-period absence agree |
| Fail | 6 | Positive evidence of a timing, preservation or reconciliation exception |
| Review | 4 | A missing receipt or inadequate independent observation limits the conclusion |
| Held | 3 | An observed copy remains subject to an open hold while the policy clock is paused |
| Pending | 4 | Present at quarter-end and still within the original or extended window |

A case can contain different outcomes. C04 alone includes a timely index purge, an overdue primary copy and a legitimately held archive. Six exceptions among 24 copy-level decisions cannot be interpreted as an organization-wide noncompliance rate. The events and controls are fictional. No law, jurisdiction or external retention schedule is asserted.

## Why the clock matters

C02 closed on 10 July at 00:00 UTC. The primary copy had a 30-day window, ending 9 August. Three applicable holds overlap.

| Hold | Scope | Start through release, UTC | Duration |
|---|---|---|---:|
| H01 | All systems | 15 July to 25 July | 10 days |
| H02 | Primary only | 20 July to 1 August | 12 days |
| H03 | Primary only | 22 July to 23 July | 1 day |

Summing the three durations gives 23 days and a 1 September deadline. The distinct protected interval spans **17 days**, from 15 July through the start of 1 August. The correct deadline was 26 August. E04 confirms deletion on 27 August, **one day late**. Only H01 applied to the index. E05 met its 19 August deadline exactly.

The SQL takes the maximum prior interval end over every preceding row, merges overlapping and adjacent holds, then extends the clock by each qualifying segment's duration. A hold beginning at or after an already elapsed deadline protects the copy going forward while leaving the historical deadline unchanged. For disjoint intervals, the next start less prior covered seconds never decreases. Once one segment arrives too late, later segments cannot revive the clock.

## What the rules test

- **DR-7a · Timeliness.** Measure elapsed seconds after closure. The primary and index windows are 30 days for support and 45 days for identity. Archive windows are 60 and 90 days respectively. A purge at the deadline meets the timing criterion.
- **DR-7b · Preservation.** A hold applies from the inclusive start until the exclusive release. The system scope must match. For open holds the workpaper credits elapsed time through 1 October 00:00 UTC. The resulting deadline is provisional. Never infer permission to delete from a date.
- **DR-7c · Independent verification.** A confirmed receipt requires a later observation of absence at the final second of Q3. A queued request or failed attempt cannot substantiate completion.
- **DR-7d · Coverage.** Start with case closures and the policy matrix. Preserve each expected copy when event or observation extracts have no matching row. Population and time-boundary assumptions are documented in the [evidence contract](DATA.md).

## Reperform

Run these commands from the portfolio root with Python 3.11+ and SQLite 3.38+. The scripts use the standard library and a temporary in-memory database.

~~~sh
python 10-Data-Retention/run.py --check
python -m unittest discover -s 10-Data-Retention -v
python 10-Data-Retention/run.py
~~~

The first command compares the two generated outputs with their committed versions. The last command rebuilds only those outputs. The [15 tests](test_retention.py) include a separate day-by-day reference model that challenges the window function with 40 deterministic sets of overlapping holds. Explicit tests cover second-level boundaries, retrospective holds, missing observations, contradictory evidence and duplicate receipts.

The workpaper identifies which records to challenge. An auditor would still need independent evidence of inventory completeness, clock accuracy, source authenticity and downstream copies outside the modeled systems.
