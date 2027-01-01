"""Which checks catch a balanced posting error?"""

from collections import Counter

from .figure import Bar, read, report

SOURCE = "14-Payment-Reconciliation/inputs/platform.csv"


def compare(platform, ledger):
    """Run independent tests on the USD side of one closed sample batch."""
    count, amount = Counter(), Counter()

    def in_scope(r):
        return (r["batch"], r["merchant"], r["currency"]) == ("B930", "US01", "USD")

    first = [r for r in platform if in_scope(r)]
    second = [r for r in ledger if in_scope(r)]
    if not first or not second:
        raise ValueError("Missing USD source")
    for r in first:
        sign = {"refund": -1, "capture": 1}[r["kind"]]
        count[r["movement"]] -= 1
        amount[r["movement"]] -= sign * int(r["amount_minor"])
    for r in second:
        count[r["movement"]] += 1
        amount[r["movement"]] += int(r["posted_minor"])
    if sum(count.values()) or sum(amount.values()):
        raise ValueError("This scenario requires balanced batch totals and counts")

    def row(label, keys):
        names = sorted(keys)
        return Bar(
            label, len(names), str(len(names)), ", ".join(names) or "No IDs flagged"
        )

    rows = {k for k, v in count.items() if v}
    values = {k for k, v in amount.items() if v}
    return [
        row("Batch checks", []),
        row("Rows per movement", rows),
        row("Value per movement", values),
        row("Either movement test", rows | values),
    ]


def calculate():
    return compare(read(SOURCE), read("14-Payment-Reconciliation/inputs/ledger.csv"))


if __name__ == "__main__":
    report(
        "Which checks catch a balanced posting error?",
        "Simulated settlement  /  USD movements flagged",
        calculate(),
    )
