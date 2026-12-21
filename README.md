# Cybersecurity Audit Portfolio

Five simulated audits trace a control requirement through evidence, a risk decision and a closure test. All observations are fictional training data. No live systems were assessed.

**20 controls** · 13 passed · 5 failed · 2 awaiting evidence

The most urgent issue is recovery assurance. The last successful restore test was 121 days ago against a 90-day internal target. The recommended next step is an isolated restore with an integrity check. Two missing approvals remain open evidence questions.

## Explore the work

| Project | What to look for |
|---|---|
| [01 · Authentication](01-Authentication-Audit/) | Distinguish a weak password policy from an unverified administrator approval |
| [02 · AWS security](02-AWS-Security-Audit/) | Evaluate S3 recovery controls separately from public access |
| [03 · ISO 27001 gap assessment](03-ISO27001-Gap-Assessment/) | Map internal tests to Annex A and identify overdue recovery testing |
| [04 · Linux security](04-Linux-Security-Audit/) | Interpret SSH root login restrictions |
| [05 · IT general controls](05-ITGC-Audit/) | Reconstruct release approval timing and check offboarding |
| [06 · Risk register](06-Risk-Register/risks.csv) | Follow each finding to an owner and a closure test |
| [07 · Audit automation](07-Audit-Automation/) | Validate the reviewed evidence and reconcile risk IDs with Python |
| [08 · Security dashboard](08-Security-Dashboard/) | Filter remediation work by status and expand closure tests |

## Reproduce the results

Download the repository using **Code → Download ZIP**, extract it and open [the dashboard](08-Security-Dashboard/index.html) locally in a browser. GitHub shows the HTML source in its file viewer.

To verify the dashboard from the repository root, use Python 3.10 or newer. No packages, cloud credentials or administrator privileges are required.

~~~sh
python -m unittest discover -s 07-Audit-Automation -v
python 07-Audit-Automation/audit.py --check
~~~

## How to read the evidence

Each case includes a CSV with the criterion, synthetic observation and analyst decision. A failed control has a documented exception. A review item needs additional evidence. The Python script checks consistency and computes risk scores from human judgments. It does not inspect devices or cloud accounts.

For a personal lab extension, start with AC-04. Compare an authorized local policy export with the stated minimum, record the collection date and explain the limits of the evidence. Keep raw exports private and remove identifying details before sharing.
