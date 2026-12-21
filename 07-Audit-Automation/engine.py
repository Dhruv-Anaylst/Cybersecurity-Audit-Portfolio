"""Load the frozen evidence pack into SQLite and reperform control procedures."""
import csv
import hashlib
import io
import json
import re
import sqlite3
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOMAINS = sorted(ROOT.glob("0[1-5]-*"))
RISK = ROOT / "06-Risk-Register"
CODE = Path(__file__).resolve().parent
WEB = ROOT / "08-Security-Dashboard"
START = "2026-04-01T00:00:00Z"
CUT = "2026-07-01T00:00:00Z"
STATES = ("Pass", "Fail", "Review")

# '?' marks a nullable column. The type language is restricted to these trusted definitions.
SCHEMA = {
    "principals": "id role:admin/automation/analyst state:active/disabled owner approved_by? mfa:phishing_resistant/otp/none review_due:date",
    "sessions": "id principal:@principals issued_at:event expires_at:time revoked_at?:time",
    "decisions": "id session:@sessions at:event decision:allow/deny",
    "accounts": "id environment:production/development block_acls:bit ignore_acls:bit block_policy:bit restrict_buckets:bit",
    "buckets": "id account:@accounts tier:critical/standard block_acls:bit ignore_acls:bit block_policy:bit restrict_buckets:bit versioning:Enabled/Suspended/Off",
    "trails": "id account:@accounts logging:bit multi_region:bit management_reads:bit management_writes:bit last_delivery?:time",
    "services": "id service owner rto_min:int rpo_min:int test_interval_days:int",
    "restores": "id service_id:@services started_at:time ready_at:time recovery_point:time integrity:verified/failed reviewer?",
    "hosts": "id service_id:@services criticality:tier1/tier2",
    "ssh": "id host:@hosts context:office/bastion root_login:no/yes/prohibit-password password:no/yes kbd_interactive:no/yes",
    "telemetry": "id host:@hosts audit_active:bit last_receipt?:time",
    "deployments": "id ticket environment:production/staging kind:normal/emergency artifact implementer deployed_at:event",
    "approvals": "id ticket artifact approver approved_at:time",
    "departures": "id principal:@principals left_at:event",
    "disablements": "id principal:@principals disabled_at:time",
}
CONSTRAINTS = {
    "sessions": "CHECK(issued_at < expires_at AND (revoked_at IS NULL OR revoked_at >= issued_at))",
    "restores": "UNIQUE(service_id,started_at), CHECK(recovery_point <= started_at AND started_at <= ready_at)",
    "ssh": "UNIQUE(host,context)",
    "telemetry": "UNIQUE(host)",
    "approvals": "UNIQUE(ticket,artifact)",
    "departures": "UNIQUE(principal)",
    "disablements": "UNIQUE(principal)",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle, strict=True))
    require(len(rows) > 1 and len(set(rows[0])) == len(rows[0]), f"Bad header or empty file: {path}")
    require(all(len(r) == len(rows[0]) for r in rows), f"Ragged rows: {path}")
    return [dict(zip(rows[0], row)) for row in rows[1:]]


def csv_text(rows):
    target = io.StringIO()
    writer = csv.DictWriter(target, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return target.getvalue()


def manifest():
    """Hash canonical LF bytes so Windows checkouts give the same results."""
    items = []
    for folder in DOMAINS:
        for path in sorted((folder / "inputs").glob("*.csv")):
            data = path.read_bytes().replace(b"\r\n", b"\n")
            items.append(dict(source=path.relative_to(ROOT).as_posix(), rows=len(read_csv(path)),
                              sha256=hashlib.sha256(data).hexdigest()))
    return csv_text(items)


def value(raw, kind, name):
    if not raw and name.endswith("?"):
        return None
    require(raw and raw.strip() == raw and raw[0] not in "=+-@" and raw.isprintable(),
            f"Unsafe or missing value in {name}")
    if name == "id":
        require(re.fullmatch(r"[A-Z][0-9]{2,}", raw), "Invalid record ID")
    if kind in ("time", "event"):
        stamp = datetime.strptime(raw, "%Y-%m-%dT%H:%M:%SZ")
        require(stamp.strftime("%Y-%m-%dT%H:%M:%SZ") == raw, f"Noncanonical UTC: {raw}")
        require(raw < CUT or name == "expires_at", f"Future evidence: {raw}")
        require(kind != "event" or raw >= START, f"Outside quarter: {raw}")
    elif kind == "date":
        require(date.fromisoformat(raw).isoformat() == raw, "Noncanonical date")
    elif kind == "bit":
        require(raw in ("0", "1"), f"Expected binary flag for {name}")
        return int(raw)
    elif kind == "int":
        require(re.fullmatch("[1-9][0-9]*", raw), f"Expected positive integer for {name}")
        return int(raw)
    elif "/" in kind:
        require(raw in kind.split("/"), f"Unknown {name} value: {raw}")
    return raw


def load(db):
    require(sqlite3.sqlite_version_info >= (3, 38), "SQLite 3.38+ required for unixepoch")
    require(len(DOMAINS) == 5, "Expected five audit directories")
    require(manifest() == (CODE / "manifest.csv").read_text(encoding="utf8"),
            "Source pack differs from the committed manifest")
    db.execute("PRAGMA foreign_keys=ON")
    db.execute("CREATE TABLE engagement (cut TEXT)")
    db.execute("INSERT INTO engagement VALUES (?)", (CUT,))
    sources = {}
    for table, spec in SCHEMA.items():
        path, = ROOT.glob(f"0[1-5]-*/inputs/{table}.csv")
        fields = [s.partition(":") for s in spec.split()]
        names = [k.rstrip("?") for k, _, _ in fields]
        records = read_csv(path)
        require(list(records[0]) == names, f"Unexpected columns: {table}")
        columns = []
        for key, _, kind in fields:
            sql_type = "INTEGER" if kind in ("bit", "int") else "TEXT"
            flag = "" if key.endswith("?") else " NOT NULL"
            if kind.startswith("@"):
                flag += f" REFERENCES {kind[1:]}(id)"
            if key == "id":
                flag += " PRIMARY KEY"
            columns.append(f"{key.rstrip('?')} {sql_type}{flag}")
        if table in CONSTRAINTS:
            columns.append(CONSTRAINTS[table])
        db.execute(f"CREATE TABLE {table} ({','.join(columns)}) STRICT")
        for number, row in enumerate(records, 2):
            record_id = row["id"]
            require(record_id not in sources, f"Duplicate ID: {record_id}")
            sources[record_id] = (path.relative_to(ROOT).as_posix(), number)
            values = [value(row[k.rstrip("?")], t, k) for k, _, t in fields]
            db.execute(f"INSERT INTO {table} VALUES ({','.join('?' for _ in fields)})", values)
    require(not db.execute("SELECT 1 FROM decisions d JOIN sessions s ON d.session=s.id "
                           "WHERE d.at < s.issued_at").fetchone(), "Decision precedes issuance")
    for folder in DOMAINS:
        views = folder / "views.sql"
        if views.exists():
            db.executescript(views.read_text(encoding="utf8"))
    return sources


@dataclass(frozen=True)
class Test:
    domain: str
    control: str
    criterion: str
    lens: str
    sql: str
    line: int


def procedures():
    tests = []
    for folder in DOMAINS:
        data = (folder / "tests.sql").read_text(encoding="utf8")
        for match in re.finditer(r"^-- ([A-Z]+-\d+) \| (.+?) \| (\w+)\n([^;]+);", data, re.M):
            key, text, lens, sql = match.groups()
            tests.append(Test(folder.name, key, text, lens, sql, data[:match.start()].count("\n")+1))
    require(len({t.control for t in tests}) == len(tests), "Duplicate procedure")
    return tests


def evaluate(db, tests, sources):
    expected = json.loads((CODE / "scope.json").read_text(encoding="utf8"))
    require(set(expected) == {t.control for t in tests}, "Procedure list differs from scope")
    output = []
    for test in tests:
        rows = sorted(db.execute(test.sql, {"cut": CUT}))
        units = [row[0] for row in rows]
        require(units and units == sorted(set(expected[test.control])),
                f"{test.control}: missing, duplicate or unexpected units")
        for unit, status, detail, refs in rows:
            require(status in STATES and detail and refs, f"Invalid output for {test.control}")
            ids = sorted(refs.split())
            require(set(ids) <= sources.keys() and unit.split("/")[0] in ids, "Missing lineage")
            output.append(dict(control=test.control, unit=unit, status=status,
                               detail=detail, sources=" ".join(ids)))
    return output
