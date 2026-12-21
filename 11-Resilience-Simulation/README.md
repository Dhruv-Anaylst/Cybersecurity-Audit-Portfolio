# 11 / Operational resilience under a shared outage

**Northline · Q3 2026 · Synthetic tabletop**

**Recommendation to the continuity lead.** Run a joint recovery drill with Ledger first in the archive queue, a prestaged Directory and synchronized financial snapshots. Adding an archive crew alone leaves Ledger ten minutes late. The combined proposal meets every modeled target, but a one-minute declaration delay would break Ledger's time commitment.

[Six scenarios](results/scenarios.csv) · [Service workpapers](results/deadlines.csv) · [Model and assumptions](MODEL.md) · [Drill plan](EXERCISE.md)

## The audit question

The earlier [Q2 recovery review](../03-ISO27001-Gap-Assessment/) measured one restore at a time. Its latest Ledger test took 87 minutes. What happens if one interruption takes down all four services and they compete for people, recovery infrastructure and validation time?

This simulation carries forward the service IDs and objectives. It introduces a **hypothetical** outage, task durations, shared crews and checkpoint ages. The Q2 result remains an observation in the original case. A simulated improvement cannot close that finding.

## Decision table

Time is measured in minutes from interruption, including declaration. Ledger has a 60-minute recovery time objective (RTO) and a ten-minute recovery point objective (RPO). Each service must meet both its own limits.

| Scenario | Ledger ready | Shared financial data age | Last service ready | Services meeting both |
|---|---:|---:|---:|---:|
| BASE · assumed queue | 210 | 14 | 237 | 2 of 4 |
| ORDER · resequence work | 70 | 14 | 215 | 3 of 4 |
| LANE · ORDER with extra ledger crew | 70 | 14 | 183 | 3 of 4 |
| WARM · ORDER with prestaged directory | 60 | 14 | 215 | 3 of 4 |
| PAIR · WARM with paired snapshots | 60 | 8 | 215 | 4 of 4 |
| DATA · ORDER with paired snapshots | 70 | 8 | 215 | 3 of 4 |

![Recovery schedules with shared crew assignments and deadlines](results/sequence.svg)

### Why the proposed staffing change misses the objective

1. **The queue matters.** In BASE, the restore crew spends 105 minutes on Reporting and 45 on Settlement before reaching Ledger. Ledger replay ends at minute 200. Validation adds ten. Moving Ledger to the front reduces its recovery time by 140 minutes, while Settlement moves from minute 222 to minute 107.
2. **The constraint moves to identity.** In ORDER, Ledger replay ends at minute 50. Directory verification finishes at minute 60. Ledger's final ten-minute validation must wait for both. Even unlimited crew capacity cannot break that 70-minute technical dependency chain with the assumed cold recovery times.
3. **The recovery point is a separate decision.** Ledger's individual snapshot is eight minutes old. Settlement can only reach minute −14. A common cutoff under the assumed replay model costs Ledger six additional minutes of data and exceeds its allowance by four. WARM meets time targets but leaves that data gap. PAIR changes the available cutoff to minute −8.

### How much margin is available?

The [24 sensitivity cases](results/sensitivity.csv) vary declaration, Directory and Ledger replay durations. At eight minutes to mobilize and 32 to replay, Directory must recover within 25 minutes. A 26-minute recovery produces a 61-minute Ledger result. Reducing replay to 27 minutes alongside a 15-minute Directory restore creates five minutes of modeled headroom. Validate that assumption before relying on it.

## Reproduce from the portfolio root

~~~sh
python 11-Resilience-Simulation/run.py --check
python -m unittest discover -s 11-Resilience-Simulation -v
python 11-Resilience-Simulation/run.py
~~~

Python 3.11 standard library only. The first command verifies five committed outputs without changing them. The last command rebuilds only this project's results. The [solver](resilience_engine.py) searches all crew orderings for this small problem. [Tests](test_resilience.py) check timing boundaries, cycles, exclusivity, data age and deterministic selection.

The [task schedule](results/schedule.csv) records each start, finish, immediate wait and driving predecessor. Use it to challenge the timing assumptions before following the [facilitator plan](EXERCISE.md).
