# Cybersecurity Audit Portfolio

**Northline · Q2 2026 technology risk review**

A simulated audit of a payments business using Python, SQLite and 15 synthetic evidence extracts. Every finding links to a decision, source records, executable SQL and a proposed closure test.

[Executive findings](06-Risk-Register/REGISTER.md) · [Procedure matrix](07-Audit-Automation/MATRIX.md) · [Assessment method](07-Audit-Automation/METHOD.md) · [Interactive dashboard](08-Security-Dashboard/)

## Executive decision

Escalate three overdue critical issues. The release process cannot demonstrate approval for the deployed build, a gateway allowed a revoked session, and ledger recovery exceeded its business target. These observations warrant independent follow-up. The exercise supplies no evidence of an actual compromise.

| Critical issue | Evidence | Decision requested |
|---|---|---|
| [Release integrity](05-ITGC-Audit/WORKPAPERS.md#itgc-04) | D06 deployed build06. J06 approved build06-old. | Reconcile the deployed artifact and require independent approval of that exact build. |
| [Session revocation](01-Authentication-Audit/WORKPAPERS.md#ac-05) | Q04 was allowed 90 seconds after revocation and 510 seconds before expiry. | Trace revocation across decision paths and retest enforcement at the cutoff. |
| [Ledger recovery](03-ISO27001-Gap-Assessment/WORKPAPERS.md#iso-02) | R03 took 87 minutes against a 60-minute target. The data loss objective was met. | Identify the recovery phase causing delay and witness two representative restores. |

## Evidence and results

**92 source records → 23 SQL procedures → 120 individual results**

99 passes · 15 failures · 6 inconclusive results linked to four evidence requests. Results overlap across assets, so these counts cannot be interpreted as an overall compliance percentage.

[![Northline audit dashboard with domain results and three critical issues](08-Security-Dashboard/preview.png)](08-Security-Dashboard/)

## Explore the eight workstreams

| Assessment | Audit technique | Workpapers |
|---|---|---|
| [01 · Identity and sessions](01-Authentication-Audit/) | Reconstruct a revocation timeline independently of expiration | [29 results](01-Authentication-Audit/WORKPAPERS.md) |
| [02 · AWS security](02-AWS-Security-Audit/) | Combine account and bucket restrictions and qualify trails before measuring delivery | [12 results](02-AWS-Security-Audit/WORKPAPERS.md) |
| [03 · ISO 27001 readiness](03-ISO27001-Gap-Assessment/) | Test the latest recovery exercise against service-specific objectives | [20 results](03-ISO27001-Gap-Assessment/WORKPAPERS.md) |
| [04 · Linux security](04-Linux-Security-Audit/) | Compare SSH contexts and preserve missing hosts in the population | [24 results](04-Linux-Security-Audit/WORKPAPERS.md) |
| [05 · IT general controls](05-ITGC-Audit/) | Reconcile ticket, build, reviewer, deployment and HR events | [35 results](05-ITGC-Audit/WORKPAPERS.md) |
| [06 · Risk register](06-Risk-Register/) | Prioritize issues, derive deadlines and define independent closure tests | [15 issues](06-Risk-Register/REGISTER.md) |
| [07 · Audit automation](07-Audit-Automation/) | Verify source integrity, expected populations, risk coverage and replay isolation | [Regression suite](07-Audit-Automation/test_audit.py) |
| [08 · Security dashboard](08-Security-Dashboard/) | Filter, trace and export findings or review a counterfactual replay | [Offline HTML](08-Security-Dashboard/index.html) |

## Reproduce one finding

Download the repository and run from its root with Python 3.11+ and SQLite 3.38+. Only the Python standard library is used.

~~~sh
python 07-Audit-Automation/audit.py --trace ITGC-04 D06
python 07-Audit-Automation/audit.py --scenario
python 07-Audit-Automation/audit.py --check
python -m unittest discover -s 07-Audit-Automation
~~~

Compare the [deployment](05-ITGC-Audit/inputs/deployments.csv) with the [approval](05-ITGC-Audit/inputs/approvals.csv). A ticket-only join produces 12 rows for 11 production releases. An exact inner join drops D06. The [release view](05-ITGC-Audit/views.sql) keeps all 11 releases and exposes the mismatch.

The [modeled replay](07-Audit-Automation/scenario-results.csv) shows what would change if an independent, contemporaneous approval existed. It preserves the original evidence and closes no issues.

**Scope** · Fictional case study. All records, ratings and deadlines are simulated. No live systems, client data or professional attestations are represented. The ISO section covers selected recovery controls only.
