# Scheduling method and scope limits

## Inputs and lineage

All durations and data ages are whole minutes. Time zero represents the moment of service interruption. Each case assumes a single common outage affecting the same four services. No outage probabilities or loss distribution are estimated.

| Extract | Meaning | Source or assumption |
|---|---|---|
| [services.csv](inputs/services.csv) | Service ID, readiness milestone, RTO, RPO, consistency group, native checkpoint ages and prior reference | IDs and objectives match the [Q2 service inventory](../03-ISO27001-Gap-Assessment/inputs/services.csv). Reference IDs identify prior exercises for context. Ages and group memberships are Q3 assumptions. |
| [tasks.csv](inputs/tasks.csv) | Task, crew, duration, space-separated prerequisites and rank within crew | Hypothetical continuity plan. Each task consumes one dedicated crew until completion. Queue rank applies to fixed order only. |
| [cases.csv](inputs/cases.csv) | Fixed or searched dispatch, additional ledger crew, Directory duration, paired data points | Intervention designs for comparison. An additional crew is exclusive to Ledger replay and cannot validate services. |

A crew can handle one task at a time. The engine allows different crews to work concurrently. A task must finish before another begins on that crew. There are no context-switch penalties, task interruptions, shift changes or additional bandwidth limits. Validation duration includes the assumed readiness check. Porting these assumptions to operational planning would require measured durations and evidence of available personnel.

## Exact search for a small task graph

The technical graph establishes what must finish before each task. Crew queues add resource dependencies. Consider the assurance crew. A queue putting Ledger validation before Directory verification contradicts the technical graph. The engine discards that cycle instead of publishing an impossible schedule.

1. Build the technical graph and compute the earliest completion of each task with unlimited crew capacity. The service completion time from that calculation is a lower bound.
2. For fixed dispatch, apply each crew's queue literally, including idle time waiting on prerequisites. For optimized dispatch, enumerate every within-crew permutation.
3. For each candidate, append an edge from each task to its immediate successor on that crew. Discard cyclic candidates. In topological order, the start of each task is the maximum finish among its predecessors or zero for a source. Finish equals start plus duration.
4. Minimize the following quantities in order. First minimize the number of missed RTOs, then worst lateness, total lateness, final task completion and sum of service completion times. The tuple of crew orders resolves remaining ties alphabetically. RPO has no dispatch effect because snapshot availability is fixed within each scenario.
5. The earliest start for a feasible ordering is optimal for that ordering under this monotone objective. Every non-overlapping schedule implies an order for each crew. Enumeration therefore covers an optimum under the stated assumptions. This does not establish an optimal design outside the selected interventions.

In ORDER, the four crew sizes are one, two, three and four. Their factorial product is 288 possible combinations. Only 12 are acyclic. LANE moves Ledger onto a separate crew, reducing the search to 96 candidates and four feasible combinations. The solver rejects a search above 50,000 combinations before enumerating it. A larger engagement would need a different optimization method.

## Independent check of Ledger's lower bound

Let **m** be mobilization, **d** Directory recovery and **l** Ledger replay. Network preparation takes ten minutes. Directory verification adds seven and Ledger validation adds ten. With unlimited capacity, the earliest Ledger completion is

~~~text
m + 10 + max(d + 7, l) + 10
~~~

For ORDER and LANE the expression evaluates to 8 + 10 + max(42, 32) + 10 = 70. For PAIR it is 8 + 10 + max(22, 32) + 10 = 60. The selected schedules reach those lower bounds. In BASE, Ledger has 140 minutes of capacity delay relative to the 70-minute bound. The replay task itself waits 150 minutes because its first ten minutes of queue delay overlap the longer Directory branch.

## Checkpoint model

Ages measure the gap between the interruption and the latest recoverable business event. Each service is assumed capable of replay to any earlier cutoff within the modeled interval. The newest common point for a consistency group is therefore the **largest** age among its members. For financial records, max(8, 14) = 14. Reporting and Directory are separate groups. Recovery duration is measured independently of checkpoint age.

A shared timestamp is insufficient evidence of actual transaction consistency. The exercise assumes ordered events, aligned clocks, uninterrupted replay history and a known cutoff for all financial systems before replay. Ledger can provide service once it is verified against that agreed point. Settlement can come online later. If the business requires simultaneous reopening or final cross-system reconciliation before Ledger is declared available, this model understates Ledger's RTO exposure. For example, PAIR would move from minute 60 to at least minute 107 under a joint reopening rule.

## How to read the outputs

- [scenarios.csv](results/scenarios.csv) reports search coverage and summarizes misses by dimension. A service missing both dimensions is counted once when calculating services meeting both.
- [deadlines.csv](results/deadlines.csv) holds 24 assessments. Capacity delay compares the selected plan with the technical floor. Time and loss overages are clipped at zero.
- [schedule.csv](results/schedule.csv) holds 60 tasks. Immediate wait is start minus the latest technical prerequisite completion. A driving predecessor is one selected longest-path contributor. Alphabetically greatest task ID breaks a finish-time tie.
- [sensitivity.csv](results/sensitivity.csv) varies mobilization across 8, 9 and 13 minutes, Directory across 15, 25, 26 and 35, and Ledger replay across 32 and 27. Other PAIR inputs stay fixed. A negative headroom denotes lateness.
- [sequence.svg](results/sequence.svg) compares three schedules using the same time scale. Reporting's 480-minute deadline falls outside the plot.

The sensitivity grid tests boundaries. The fraction of successful grid points has no probabilistic interpretation.
