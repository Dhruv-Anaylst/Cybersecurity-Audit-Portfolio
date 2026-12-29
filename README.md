# Cybersecurity Audit Portfolio

[**One-page brief (PDF)**](PROJECT-BRIEF.pdf) · [Trace the four differences](14-Payment-Reconciliation/results.csv) · [Inspect reconciliation SQL](14-Payment-Reconciliation/reconcile.sql)

**Northline · A simulated payments company · Python & SQLite**

Three systems each report **six USD entries totaling $301**. The counts agree. The totals agree. Should the controller sign off?

[![Four movement differences of minus 5, plus 5, plus 18 and minus 18 dollars cancel at the batch level](14-Payment-Reconciliation/variance.svg)](14-Payment-Reconciliation/)

**Hold sign-off.** One payment posted twice and another never reached the ledger by cutoff. Two more were off by five dollars in opposite directions. The four absolute differences total $46. The amounts alone cannot establish cash loss. [Trace the postings](14-Payment-Reconciliation/results.csv) · [Read the SQL](14-Payment-Reconciliation/reconcile.sql) · [Review the decision](14-Payment-Reconciliation/)

## Choose a starting point

| If you want to assess… | Start here | What you can inspect |
|---|---|---|
| Identity governance | [Inherited access](09-Entitlement-Graph/) | Why removing one direct grant leaves the same payment conflict |
| Data analytics | [Payment reconciliation](14-Payment-Reconciliation/) | How a duplicate and missing posting disappear in the total |
| Model oversight | [Shadow model evaluation](13-Model-Governance/) | Why the more accurate model misses two urgent cases |
| Audit judgment | [Independent closure review](12-Closure-Retest/) | How to distinguish a failed fix from missing evidence |
| Engineering quality | [Verification command](verify.py) | Rebuild calculations in memory, compare saved outputs and run 110 tests |

[Download the portfolio](https://github.com/Dhruv-Anaylst/Cybersecurity-Audit-Portfolio/archive/refs/heads/main.zip) · [Review guide](REVIEW.md) · [Case files and offline tools](https://github.com/Dhruv-Anaylst/Cybersecurity-Audit-Portfolio/releases/latest)

## Six follow-up projects

These Q3 case studies use separate populations. Their results should not be added to the Q2 baseline.

| Project | Scope | Evidence and output |
|---|---|---|
| [09 · Entitlement graph](09-Entitlement-Graph/) | 35 grants, 19 paths and 18 distinct rights | [Five open conflicts and a monitored waiver](09-Entitlement-Graph/WORKPAPERS.md) · [Change impact](09-Entitlement-Graph/sensitivity.csv) |
| [10 · Retention and preservation](10-Data-Retention/) | 8 cases across 3 systems | [24 copy decisions](10-Data-Retention/outputs/WORKPAPER.md) · [Hold calendar SQL](10-Data-Retention/lifecycle.sql) |
| [11 · Operational resilience](11-Resilience-Simulation/) | 6 outage scenarios and 24 sensitivity cases | [Recovery timeline](11-Resilience-Simulation/results/sequence.svg) · [Drill plan](11-Resilience-Simulation/EXERCISE.md) |
| [12 · Closure retesting](12-Closure-Retest/) | All 3 critical Q2 issues | [Recommendations](12-Closure-Retest/recommendations.csv) · [Reperformance logic](12-Closure-Retest/retest.py) |
| [13 · Model governance](13-Model-Governance/) | 48 mature pairs and 101 candidate thresholds | [Decision changes](13-Model-Governance/results/disagreements.csv) · [Threshold explorer](13-Model-Governance/experiment.html) |
| [14 · Payment reconciliation](14-Payment-Reconciliation/) | 12 movements across 3 currencies | [Source-level discrepancies](14-Payment-Reconciliation/results.csv) · [Currency totals](14-Payment-Reconciliation/totals.csv) |

## Original assurance engagement

At 1 July 2026, the fictional technology risk committee faced three overdue critical issues. The [release register](05-ITGC-Audit/WORKPAPERS.md#itgc-04) referred to the wrong build. The [gateway](01-Authentication-Audit/WORKPAPERS.md#ac-05) allowed a request 90 seconds after revocation. The [ledger exercise](03-ISO27001-Gap-Assessment/WORKPAPERS.md#iso-02) took 87 minutes against a 60-minute objective.

**92 source records · 23 SQL procedures · 120 results** across five domains. The 99 passes, 15 failures and 6 unresolved decisions describe procedure and unit pairs. Several tests involve the same asset. A single compliance percentage would hide that distinction.

| Workstream | Procedure | Workpapers |
|---|---|---|
| [01 · Identity and sessions](01-Authentication-Audit/) | Separate revocation from expiration | [29 results](01-Authentication-Audit/WORKPAPERS.md) |
| [02 · AWS security](02-AWS-Security-Audit/) | Combine effective protection settings and measure qualifying trail delivery | [12 results](02-AWS-Security-Audit/WORKPAPERS.md) |
| [03 · ISO 27001 readiness](03-ISO27001-Gap-Assessment/) | Test the latest recovery exercise against service objectives | [20 results](03-ISO27001-Gap-Assessment/WORKPAPERS.md) |
| [04 · Linux security](04-Linux-Security-Audit/) | Compare SSH contexts and retain missing hosts in the population | [24 results](04-Linux-Security-Audit/WORKPAPERS.md) |
| [05 · IT general controls](05-ITGC-Audit/) | Reconcile build, ticket, reviewer, deployment and HR events | [35 results](05-ITGC-Audit/WORKPAPERS.md) |
| [06 · Risk register](06-Risk-Register/) | Assign owners, deadlines and independent closure criteria | [15 issues](06-Risk-Register/REGISTER.md) |
| [07 · Audit automation](07-Audit-Automation/) | Validate populations and rerun a scenario without changing the underlying records | [Assessment method](07-Audit-Automation/METHOD.md) · [Matrix](07-Audit-Automation/MATRIX.md) |
| [08 · Security dashboard](08-Security-Dashboard/) | Filter, trace and export Q2 findings | [Offline dashboard](08-Security-Dashboard/index.html) |

[![Audit register with evidence drill-down and overdue findings](08-Security-Dashboard/preview.png)](08-Security-Dashboard/)

## Reproduce the work

From the extracted repository root, use Python 3.11+ with SQLite 3.38+. No packages, credentials or network access are needed.

~~~sh
python verify.py
python 07-Audit-Automation/audit.py --trace AC-05 Q04
python 09-Entitlement-Graph/run.py --trace P11 EU SD01
python 14-Payment-Reconciliation/run.py --check
~~~

Open the downloaded HTML files in a browser to interact with the [audit dashboard](08-Security-Dashboard/) and [model experiment](13-Model-Governance/). The GitHub file viewer displays their source.

**Scope and attribution** · A learning portfolio developed with AI assistance. The company, records, policies and audit decisions are fictional. No client engagement, live environment assessment, certification or professional attestation is claimed.
