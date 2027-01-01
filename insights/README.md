# Which checks catch a balanced posting error?

[Project overview](../README.md) · [Platform](../14-Payment-Reconciliation/inputs/platform.csv) · [Ledger](../14-Payment-Reconciliation/inputs/ledger.csv) · [Three-way SQL](../14-Payment-Reconciliation/reconcile.sql)

**Two entries pass the count test but fail the value test.** C02 is short by $5 and C03 is over by $5. A check for missing and duplicated postings alone would have missed both.

![Batch totals flag no IDs. Movement counts flag two and signed movement values flag four.](result.svg)

The batch contains six entries and $301 on each side. I isolate US01, USD and B930 before matching IDs. Refunds reverse the platform sign. The value test sums all postings for a movement and compares that signed total with the source. The count test compares how many records exist on each side, even for IDs missing from one side.

**Why keep both tests?** A payment split into two postings can still have the right dollar amount. The second test case builds exactly that example. Flag the combined set for investigation and retain the source IDs before asking for any adjustment.

This is a diagnostic on the supplied USD batch. The full reconciliation handles the processor, currencies and timing. An exception is a reason to investigate, and the cash impact still needs evidence.

## Reproduce the comparison

Run from the repository root with Python 3.11 or newer. The [calculation](review.py) reads the committed data directly and uses only the standard library.

```sh
python -m insights.review
python -m unittest insights.test_review
python -m insights.review --check
```

The [tests](test_review.py) cover the calculation and invalid inputs. The final command checks the saved figure. After reviewing a change to the data or method, run `python -m insights.review --write` to refresh it.
