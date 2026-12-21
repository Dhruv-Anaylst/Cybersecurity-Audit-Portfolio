# Assessment plan and evidence reliability

**Engagement** · Northline, a fictional payments business. Q2 2026. All identities, assets, events, dates and management judgments are synthetic.

**Question** · Did the supplied evidence support the organization's requirements for identity decisions, AWS controls, recovery, Linux administration and release governance?

**Use** · Technical audit case study. No management interviews, fieldwork on live systems, attestation, production assurance or regulatory opinion were performed. The work follows a risk-based assessment structure informed by [NIST SP 800-53A Rev. 5](https://csrc.nist.gov/pubs/sp/800/53/a/r5/final). Its internal procedure IDs and thresholds are specific to the case.

## Boundaries

Use UTC. Activity runs from 1 April 2026 inclusive to 1 July 2026 exclusive. Inventory and configuration represent cutoff snapshots. The recovery archive deliberately includes prior-quarter history to measure test age. Opening dates come from the fictional issue tracker. Historical snapshots do not establish continuous operation.

| Workstream | Starting population and source owner | Scope and completeness check | Evidence limitation |
|---|---|---|---|
| Identity | Identity team, 8 principals, 7 sessions, 12 decisions | Select active admins for access reviews and issued admin sessions for lifetime. Preserve every decision for expiry testing. | A recorded role is assumed stable. Two decisions occur exactly at expiry, none later. |
| AWS | Cloud team, 3 accounts, 6 buckets, 4 trails | Two production accounts, 5 buckets, 3 critical buckets. Filter trails by configuration before timeliness. | Normalized flags and last-delivery times cannot demonstrate full event coverage. |
| Recovery | Continuity team, 4 services, 5 exercises | Rank by start time per service. Retain every service even if no test was supplied. | Latest observed exercise does not guarantee production readiness. |
| Linux | Platform team, 4 hosts, 8 context observations, 3 telemetry rows | Expect two contexts per host and a telemetry assessment for every host. | Host presence in inventory does not prove recent reporting. |
| ITGC | Release and HR teams, 12 deployments, 12 approvals, 2 departures, 2 disablements | Exclude staging. Reconcile 11 production releases to a unique decision per ticket and artifact. | The release register assumes one final decision per artifact. Reversals and identity aliases require additional records. |

## Assessment design

- **Design** compares configured settings or issued attributes with internal criteria. **Operation** checks observed events and timing. **Governance** tests documented authorization, review or recency.
- **Pass** means the observed unit meets this procedure. **Fail** requires contradictory evidence. **Review** means a material question remains unanswered. A known discrepancy can coexist with an inconclusive related test.
- Scope is fixed before execution in [scope.json](scope.json). All listed units are tested. There is no statistical extrapolation. The sample is intentionally constructed to demonstrate boundary cases.
- Totals count procedure-unit pairs. A single observation may support multiple procedures. Dividing 99 by 120 would assign equal weight to unrelated tests and would double count some assets. It would obscure three critical exceptions.
- Each [matrix](MATRIX.md) row links to the domain workpaper, which identifies records, CSV line numbers and the executable SQL. Results are deterministic given the committed source files, queries, scope and judgments.

## Evidence handling

1. Verify the fifteen synthetic extracts against the [manifest](manifest.csv). Each SHA-256 digest covers the UTF-8 CSV bytes after CRLF normalization to LF. Compare expected rows and filenames as well.
2. Reject unexpected columns, malformed timestamps, invalid enums, duplicate source IDs and broken foreign keys. Enforce semantic constraints including recovery chronology and unique context records.
3. Match SQL output to the expected unit set for each procedure. A disappearing row stops the run. A missing child artifact retained by a left join can instead yield Review.
4. Require an exact reconciliation between failures and [treatments](../06-Risk-Register/treatments.csv), and between unresolved results and [requests](../06-Risk-Register/requests.csv).
5. Rebuild the scenario in memory and roll it back. Compare baseline results again. Verify the generated outputs against the repository.

The manifest detects drift relative to the committed snapshot. Someone with write access could replace both files and manifest. For live work, independently obtain query parameters, system totals, custody records, extraction timestamps, time-zone details and evidence owner confirmation. Retain original artifacts in restricted storage outside a public portfolio. Independently validate the source population before relying on the analytics.

## Escalation

Present unresolved critical issues to the accountable decision-maker with evidence gaps and retest conditions. The [register](../06-Risk-Register/REGISTER.md) contains proposed actions. Causes remain hypotheses until corroborated. No remediation is represented as implemented.
