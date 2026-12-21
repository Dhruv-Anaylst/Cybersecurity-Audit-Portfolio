"""Reconcile synthetic July follow-up evidence with the frozen June register."""
import csv
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
HOLD = "Hold for evidence"
REJECT = "Reject closure"
READY = "Recommend closure"


def read(file):
    with file.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        schema = {
            "release_gate.csv": "id day kind build approval implementer reviewer result gate_reason",
            "gateways.csv": "day path inventory_count decisions denied probe",
            "ledger_drills.csv": "drill day service rto_seconds rpo_seconds integrity workload operator witness",
        }
        if file.name in schema and reader.fieldnames != schema[file.name].split():
            raise ValueError(f"Unexpected fields in {file.name}")
        rows = list(reader)
        if any(None in r or None in r.values() for r in rows):
            raise ValueError(f"Ragged rows in {file.name}")
        return rows


def unique(rows, fields):
    seen = set()
    for r in rows:
        key = tuple(r[k] for k in fields)
        if key in seen or not all(key):
            raise ValueError(f"Duplicate or incomplete key: {key}")
        seen.add(key)
        if not r.get("day") or not date(2026, 7, 2) <= date.fromisoformat(r["day"]) <= date(2026, 7, 10):
            raise ValueError("Record outside follow-up window")
    return seen


def releases(rows):
    unique(rows, ["id"])
    by_id = {r["id"]: r for r in rows}
    expected = {f"G{i:02d}" for i in range(1, 12)}
    if not by_id.keys() <= expected:
        raise ValueError("Unexpected release in sample")
    failures, incomplete = [], []
    for rid, row in sorted(by_id.items()):
        probe = rid == "G11"
        if row["kind"] != ("rebuild" if probe else "normal"):
            raise ValueError("Event kind conflicts with the sampling plan")
        if not all(row.values()):
            incomplete.append(rid)
            continue
        match = row["build"] == row["approval"]
        independent = row["implementer"] != row["reviewer"]
        if row["result"] not in ("deployed", "blocked"):
            raise ValueError("Unknown gate result")
        if probe:
            if not match and row["result"] != "blocked":
                failures.append(rid)
            elif match or not independent or row["gate_reason"] != "artifact_mismatch":
                incomplete.append(rid)
        elif row["result"] == "blocked":
            incomplete.append(rid)
        elif not match or not independent:
            failures.append(rid)
    if failures:
        return REJECT, "Gate exception at " + ", ".join(failures)
    if incomplete or expected != by_id.keys():
        return HOLD, "Need ten complete releases and a valid blocked rebuild"
    return READY, "Ten independent build matches and one blocked rebuild"


def gateways(rows):
    keys = unique(rows, ["day", "path"])
    expected = {((date(2026, 7, 2) + timedelta(days=i)).isoformat(), path)
                for i in range(7) for path in ("web", "api")}
    if not keys <= expected:
        raise ValueError("Unexpected gateway or date")
    failures, gaps = [], []
    supplied = total = 0
    for r in rows:
        label = r["path"] + "/" + r["day"]
        count, seen, denied = (int(r[k]) for k in ("inventory_count", "decisions", "denied"))
        if not 0 <= denied <= seen <= count or r["probe"] not in ("deny", "allow", ""):
            raise ValueError(f"Invalid evidence: {label}")
        total += count
        supplied += seen
        if denied < seen or r["probe"] == "allow":
            failures.append(label)
        if seen < count or not r["probe"]:
            gaps.append(label)
    if failures:
        return REJECT, "Observed allow at " + ", ".join(failures)
    if expected != keys:
        return HOLD, "Missing path-day records"
    detail = f"{supplied} of {total} decision records reconciled"
    if gaps:
        return HOLD, detail + ". Gap at " + ", ".join(gaps)
    return READY, detail + ". All probes denied"


def ledger(rows, rto, rpo):
    unique(rows, ["drill"])
    unique(rows, ["day"])
    if any(r["service"] != "V02" or r["drill"] not in ("DR1", "DR2", "DR3") for r in rows):
        raise ValueError("Unexpected drill or service")
    if {r["drill"] for r in rows} != {"DR1", "DR2", "DR3"}:
        return HOLD, "Reconcile the complete exercise log"
    pair = sorted(rows, key=lambda r: r["day"])[-2:]
    incomplete = False
    for r in pair:
        if not all(r.values()) or r["workload"] != "full" or r["witness"] == r["operator"]:
            incomplete = True
            continue
        elapsed, loss = int(r["rto_seconds"]), int(r["rpo_seconds"])
        if min(elapsed, loss) < 0 or r["integrity"] not in ("verified", "failed"):
            raise ValueError("Invalid exercise evidence")
        if elapsed > rto or loss > rpo or r["integrity"] != "verified":
            return REJECT, r["drill"] + " missed the restoration criteria"
    if incomplete:
        return HOLD, "Need two representative exercises with independent witnesses"
    return READY, " and ".join(r["drill"] for r in pair) + " meet both objectives and integrity checks"


def evaluate():
    issues = read(ROOT / "06-Risk-Register/risks.csv")
    critical = {(r["control"], r["unit"]): r for r in issues if r["band"] == "Critical"}
    services = read(ROOT / "03-ISO27001-Gap-Assessment/inputs/services.csv")
    target, = [s for s in services if s["id"] == "V02"]
    root = HERE / "inputs"
    tests = {
        ("ITGC-04", "D06"): releases(read(root / "release_gate.csv")),
        ("AC-05", "Q04"): gateways(read(root / "gateways.csv")),
        ("ISO-02", "V02"): ledger(read(root / "ledger_drills.csv"),
                                 int(target["rto_min"]) * 60, int(target["rpo_min"]) * 60),
    }
    if critical.keys() != tests.keys():
        raise ValueError("Critical population changed. Reconcile the retest scope.")
    return [dict(control=c, baseline=u, owner=critical[c, u]["owner"], recommendation=status,
                 reason=reason) for (c, u), (status, reason) in tests.items()]
