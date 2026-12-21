# Audit automation

Run these commands from the repository root with Python 3.10+.

~~~sh
python 07-Audit-Automation/audit.py
python 07-Audit-Automation/audit.py --check
python -m unittest discover -s 07-Audit-Automation -v
~~~

The first command rebuilds the HTML using five reviewed CSVs, the risk register and the dashboard template. The second checks for a stale dashboard without writing files. Tests cover scoring, validation and the sample results.

Try changing a risk status to Closed in a disposable copy. The freshness check should fail until you rebuild. The number of open risks will drop while the baseline control results stay unchanged. Restore the sample after testing.

When replacing the sample, update the narrative reports and sample-specific test expectations manually. This tool cannot decide whether evidence is authentic or a control is effective.

[Portfolio](../README.md)
