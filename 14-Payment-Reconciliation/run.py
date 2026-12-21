"""Run the standalone Northline three-way settlement review offline."""
import argparse
from collections import Counter
from contextlib import closing
import csv
from datetime import datetime
from io import StringIO
from pathlib import Path
import sqlite3

from variance_chart import bridge

ROOT = Path(__file__).resolve().parent
CUTOFF = "2026-10-02T00:00:00Z"
SCHEMA = {
    "platform": "id merchant batch movement kind parent currency amount_minor at due",
    "processor": "id merchant batch movement currency net_minor at",
    "ledger": "id merchant batch movement currency posted_minor at",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def timestamp(raw):
    fmt = "%Y-%m-%dT%H:%M:%SZ"
    require(datetime.strptime(raw, fmt).strftime(fmt) == raw, "Timestamp must be canonical UTC")
    return raw


def read():
    data = {}
    for table, spec in SCHEMA.items():
        with (ROOT / "inputs" / f"{table}.csv").open(encoding="utf8", newline="") as stream:
            rows = csv.DictReader(stream, strict=True)
            require(rows.fieldnames == spec.split(), "Unexpected fields in " + table)
            data[table] = list(rows)
            require(data[table], "Empty file " + table)
    return data


def populate(db, data):
    ids = set()
    for table, spec in SCHEMA.items():
        fields = spec.split()
        types = [k + (" INTEGER" if k.endswith("_minor") else " TEXT") for k in fields]
        if table != "ledger":
            types.append("UNIQUE(merchant,batch,movement)")
        db.execute(f"CREATE TABLE {table} ({','.join(types)}) STRICT")
        for r in data[table]:
            require(set(r) == set(fields), "Unexpected input shape")
            for key, value in r.items():
                if key.endswith("_minor"):
                    require(str(int(value)) == value, "Amount must use integer minor units")
                elif key != "parent" or value:
                    require(value and value.strip() == value and value[0] not in "=+-@"
                            and value.isprintable(), "Invalid text field")
            require(r["id"] not in ids, "Duplicate source ID")
            ids.add(r["id"])
            require(r["merchant"] in {"US01","EU01","LAB1"}, "Unknown merchant")
            require(r["currency"] in {"USD","GBP","EUR"}, "Unknown currency")
            timestamp(r["at"])
            if table == "platform":
                require(r["kind"] in ("capture","refund") and int(r["amount_minor"]) > 0,
                        "Expected positive amount and known movement type")
                require((r["kind"] == "refund") == bool(r["parent"]), "Check refund parent")
                require(timestamp(r["due"]) >= r["at"], "Due before creation")
            db.execute(f"INSERT INTO {table} VALUES ({','.join('?' for _ in fields)})",
                       [r[k] for k in fields])


def reconcile(data, cutoff=CUTOFF):
    with closing(sqlite3.connect(":memory:")) as db:
        db.row_factory = sqlite3.Row
        populate(db, data)
        db.execute("CREATE TABLE settings(batch_id TEXT, cutoff TEXT)")
        db.execute("INSERT INTO settings VALUES ('B930',?)", (timestamp(cutoff),))
        db.executescript((ROOT / "reconcile.sql").read_text(encoding="utf8"))
        require(not db.execute("SELECT 1 FROM invalid_refunds LIMIT 1").fetchone(),
                "Unresolved or excessive refund")
        rows = [dict(r) for r in db.execute("SELECT * FROM verdicts ORDER BY merchant,movement")]
        totals = [dict(r) for r in db.execute("SELECT * FROM totals ORDER BY currency")]
        require(rows, "No in-scope movements")
        for r in rows:
            r["records"] = " ".join(sorted(r["records"].split()))
        return rows, totals


def as_csv(rows):
    buf = StringIO()
    writer = csv.DictWriter(buf, fieldnames=rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    rows, totals = reconcile(read())
    for name, output in (("results.csv", rows), ("totals.csv", totals)):
        path = ROOT / name
        expected = as_csv(output)
        if args.check:
            if not path.exists() or path.read_text(encoding="utf8") != expected:
                raise SystemExit("Stale or missing " + name)
        else:
            path.write_text(expected, encoding="utf8", newline="\n")
    image = ROOT / "variance.svg"
    chart = bridge(rows, totals)
    if args.check:
        if not image.exists() or image.read_text(encoding="utf8") != chart:
            raise SystemExit("Stale movement chart")
    else:
        image.write_text(chart, encoding="utf8", newline="\n")
    print(len(rows), "movements", dict(Counter(r["decision"] for r in rows)))


if __name__ == "__main__":
    main()
