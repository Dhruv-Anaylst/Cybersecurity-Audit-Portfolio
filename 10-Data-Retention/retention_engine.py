"""Northline retention audit. The only database is an in-memory copy of five extracts."""
import csv
import io
import re
import sqlite3
from collections import Counter
from contextlib import closing
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
CUTOFF = "2026-10-01T00:00:00Z"
START = "2026-07-01T00:00:00Z"
UTC = "%Y-%m-%dT%H:%M:%SZ"
TABLES = {"cases": "C", "policy": "P", "holds": "H", "events": "E", "observations": "O"}
TIMES = ("closed_at", "started_at", "released_at", "at_time", "observed_at")


def load(db, folder=HERE / "inputs"):
    """Reject broken extracts before missing observations can affect the result."""
    db.executescript((HERE / "schema.sql").read_text(encoding="utf8"))
    db.execute("INSERT INTO assessment VALUES (?)", (CUTOFF,))
    for table, prefix in TABLES.items():
        fields = [r[1] for r in db.execute(f"PRAGMA table_info({table})")]
        with (folder / f"{table}.csv").open(encoding="utf8", newline="") as handle:
            reader = csv.reader(handle, strict=True)
            if next(reader, None) != fields:
                raise ValueError(f"Unexpected columns for {table}")
            for n, values in enumerate(reader, 2):
                label = f"{table}.csv line {n}"
                if len(fields) != len(values) or not re.fullmatch(prefix + r"[0-9]{2,}", values[0]):
                    raise ValueError(f"Bad row or key at {label}")
                for field, value in zip(fields, values):
                    if field in TIMES and value:
                        parsed = datetime.strptime(value, UTC)
                        if parsed.strftime(UTC) != value or not START <= value < CUTOFF:
                            raise ValueError(f"Check UTC and quarter at {label}")
                db.execute(f"INSERT INTO {table} VALUES ({','.join('?' for _ in values)})",
                           [v or None for v in values])
    if db.execute("SELECT count(*) FROM policy").fetchone()[0] != 6:
        raise ValueError("Policy matrix incomplete")
    if db.execute("SELECT count(*) FROM cases").fetchone()[0] != 8:
        raise ValueError("Closure control total differs from eight")
    for source, stamp in (("holds", "started_at"), ("events", "at_time"),
                          ("observations", "observed_at")):
        query = f"SELECT 1 FROM {source} JOIN cases USING(case_id) WHERE {stamp}<closed_at"
        if db.execute(query).fetchone():
            raise ValueError(f"{source} precedes closure")
    db.executescript((HERE / "lifecycle.sql").read_text(encoding="utf8"))


def results(db):
    cursor = db.execute("SELECT * FROM findings ORDER BY case_id,copy_name")
    fields = [column[0] for column in cursor.description]
    rows = [dict(zip(fields, row)) for row in cursor]
    if len(rows) != 24 or len({(r["case_id"], r["copy_name"]) for r in rows}) != 24:
        raise ValueError("Expected 24 distinct case-copy pairs")
    return rows


def csv_text(rows):
    target = io.StringIO()
    writer = csv.DictWriter(target, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return target.getvalue()


def workpaper(rows):
    counts = Counter(r["status"] for r in rows)
    lines = [
        "# Disposition workpaper", "",
        "Northline · synthetic Q3 2026 · [Policy and interpretation](../README.md) · [Decision SQL](../lifecycle.sql)", "",
        " / ".join(f"**{counts[s]}** {s}" for s in ("Pass", "Fail", "Review", "Held", "Pending")), "",
        "Source IDs follow each case from rule through hold, event and independent observation. "
        "An open hold can extend the deadline again. A deadline breach never authorizes deletion.", "",
        "| Case | Copy | Decision | Reason | Deadline assessed in UTC | Source IDs |",
        "|---|---|---|---|---|---|",
    ]
    for r in rows:
        keys = " ".join(filter(None, [r["rule_id"], r["holds"], r["event_id"], r["read_id"]]))
        deadline = r["assessed_due_utc"].replace("T", " ")[:-1]
        lines.append(f"| {r['case_id']} | {r['copy_name']} | **{r['status']}** | "
                     f"{r['reason'].replace('_', ' ')} | {deadline} | {keys} |")
    return "\n".join(lines) + "\n"


def build():
    with closing(sqlite3.connect(":memory:")) as db:
        load(db)
        rows = results(db)
    return {"decisions.csv": csv_text(rows), "WORKPAPER.md": workpaper(rows)}, rows
