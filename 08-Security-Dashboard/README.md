# 08 / Interactive audit dashboard

[Download or open the HTML file](index.html) · [Browse findings on GitHub](../06-Risk-Register/REGISTER.md) · [Browse all procedures](../07-Audit-Automation/MATRIX.md)

Open the downloaded **index.html** locally. GitHub's code viewer displays its source. The single HTML file includes its complete synthetic snapshot. It requires JavaScript but no server, network connection or installation.

![Dashboard with 120 procedure results, three critical findings and filtered risk register](preview.png)

## Three review paths

1. **Risk committee** — Select Overdue and inspect the five late items. Expand a row for dates, rating rationale, owner and closure evidence. Export the current filtered CSV.
2. **Audit reviewer** — Open Evidence explorer and search for J06. The same record supports one failure and two unresolved decisions. Each entry shows file locations and source line numbers.
3. **Control owner** — In What-if replay, select Review. Two entries would become conclusive if the correct authorization record were supplied. No real closure is claimed.

The headline metrics and bars retain the full baseline while the record count follows filters. Bar widths show each domain's own mix of results. Use the printed counts when comparing population sizes.

Edit [template.html](template.html) and run [the builder](../07-Audit-Automation/) to update the embedded dashboard. The screenshot is a separate preview.
