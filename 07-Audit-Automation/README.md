# 07 / Reproducible audit analytics

[Assessment plan](METHOD.md) · [Procedure matrix](MATRIX.md) · [Scope contract](scope.json) · [Evidence manifest](manifest.csv) · [Regression suite](test_audit.py)

Run from the repository root with Python 3.11+ linked to SQLite 3.38 or later. No extra libraries, network, cloud account, credentials or persistent database are needed.

~~~sh
python 07-Audit-Automation/audit.py --check
python -m unittest discover -s 07-Audit-Automation -v
python 07-Audit-Automation/audit.py --trace AC-05 Q04
python 07-Audit-Automation/audit.py --trace LIN-01 H02/bastion
python 07-Audit-Automation/audit.py --scenario
~~~

### What the pipeline does

| Component | Responsibility |
|---|---|
| [engine.py](engine.py) | Checks file hashes and input contracts, builds strict in-memory SQLite tables, executes SQL and checks coverage and source references |
| Domain tests.sql and views.sql | Define criteria, populations, joins, windows, cutoffs and decisions. Each procedure returns unit, status, measured condition and source IDs. |
| [report.py](report.py) | Reconciles management inputs, derives scores and deadlines, prepares workpapers and runs an isolated scenario |
| [audit.py](audit.py) | Exposes the CLI and embeds the snapshot in the offline dashboard |

With no options the CLI regenerates fifteen text outputs. The check mode compares them with committed files and exits nonzero on drift. Handwritten assessments, documentation and the dashboard screenshot require separate review. Management inputs and source extracts are never overwritten by the builder.

### Counterfactual replay

[Scenario SQL](scenario.sql) changes three values and inserts a hypothetical decision on a temporary savepoint. [Six results change](scenario-results.csv). The observed data stays intact.

| Input changed | Failed tests becoming Pass | Review tests becoming Pass |
|---|---:|---:|
| Q04 denied at the recorded time | 1 | 0 |
| T02 delivery ten minutes before cutoff | 1 | 0 |
| R03 completed exactly at 60 minutes | 1 | 0 |
| J13 independent decision for build06 | 1 | 2 |

The replay asks whether the procedures respond to better evidence. Changing historical inputs cannot establish effective remediation.

### Review a change safely

For a policy-only experiment, use a separate branch and inspect the difference in generated decisions. A new exception without a linked treatment will stop the build by design. For new evidence, independently reconcile the expected units, refresh the source manifest only after reviewing the changed extracts, and update case-specific regression expectations. Review diffs before replacing any baseline.

The [tests](test_audit.py) exercise exact cutoffs, missing evidence, inherited protection, a duplicate join, schema violations, replay rollback, issue coverage and deterministic reporting. The implementation trusts the SQL and HTML templates in the repo. Review those files before executing changes from an unfamiliar source.
