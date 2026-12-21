"""Paired decision audit for a synthetic control-evidence review queue."""
import csv
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CUTOFF = date(2026, 8, 31)
WINDOW = timedelta(days=7)
CAPACITY = 6
CUTOFF_SCORE = 50


def read():
    with (ROOT / "input/shadow.csv").open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, strict=True))


def population(rows):
    """Apply maturity without conditioning on early labels."""
    kept, excluded, identifiers = [], [], set()
    for raw in rows:
        row = raw.copy()
        uid = row["record"]
        if not uid or uid in identifiers:
            raise ValueError("Missing or duplicate pair identifier")
        identifiers.add(uid)
        if row["priority"] not in ("urgent", "standard") or row["channel"] not in ("portal", "email"):
            raise ValueError(f"Invalid cohort on {uid}")
        for metric in ("current", "candidate"):
            row[metric] = int(row[metric])
            if not 0 <= row[metric] <= 100:
                raise ValueError(f"Invalid score in {uid}")
        day = date.fromisoformat(row["day"])
        if day > CUTOFF or row["label"] not in ("0", "1", ""):
            raise ValueError(f"Invalid record {uid}")
        if bool(row["label"]) != bool(row["verified_on"]):
            raise ValueError("Verification date and label must be supplied together")
        if row["verified_on"] and not day <= date.fromisoformat(row["verified_on"]) <= CUTOFF:
            raise ValueError(f"Invalid verification chronology for {uid}")
        if day + WINDOW > CUTOFF:
            excluded.append(dict(record=uid, reason="Window open", eligible_on=(day + WINDOW).isoformat()))
        elif not row["label"]:
            raise ValueError(f"Mature label missing on {uid}")
        else:
            row["label"] = int(row["label"])
            kept.append(row)
    if not kept:
        raise ValueError("No eligible records")
    return kept, excluded


def summarize(rows, model, threshold, cohort="all"):
    subset = [r for r in rows if cohort == "all" or r["priority"] == cohort]
    cells = Counter((r["label"], int(r[model] >= threshold)) for r in subset)
    volume = Counter(r["day"] for r in subset if r[model] >= threshold)
    tp, fp, fn, tn = (cells[pair] for pair in ((1, 1), (0, 1), (1, 0), (0, 0)))

    def pct(n, d):
        return f"{100*n/d:.1f}" if d else "NA"

    return dict(model=model, threshold=threshold, cohort=cohort, n=len(subset),
                tp=tp, fp=fp, fn=fn, tn=tn, accuracy_pct=pct(tp+tn, len(subset)),
                precision_pct=pct(tp, tp+fp), recall_pct=pct(tp, tp+fn),
                referrals=tp+fp, peak_daily=max(volume.values(), default=0))


def gate(rows, model, threshold):
    overall = summarize(rows, model, threshold)
    urgent = summarize(rows, model, threshold, "urgent")
    reasons = []
    if urgent["tp"] + urgent["fn"] == 0:
        reasons.append("No urgent positives")
    if urgent["fn"]:
        reasons.append("Missed urgent cases")
    if overall["peak_daily"] > CAPACITY:
        reasons.append("Daily capacity exceeded")
    return dict(model=model, threshold=threshold, urgent_misses=urgent["fn"],
                referrals=overall["referrals"], peak_daily=overall["peak_daily"],
                decision="Hold" if reasons else "Meets sample gates",
                reason=" / ".join(reasons) or "No observed gate breach")


def outputs(rows):
    eligible, excluded = population(rows)
    metrics = [summarize(eligible, m, CUTOFF_SCORE, c)
               for m in ("current", "candidate") for c in ("all", "urgent", "standard")]
    sensitivity = [gate(eligible, "current", CUTOFF_SCORE)]
    sensitivity.extend(gate(eligible, "candidate", k) for k in range(0, 101))
    flips = []
    for row in eligible:
        current = int(row["current"] >= CUTOFF_SCORE)
        candidate = int(row["candidate"] >= CUTOFF_SCORE)
        if current != candidate:
            flips.append(dict(record=row["record"], priority=row["priority"], label=row["label"],
                              current=current, candidate=candidate,
                              effect="Correction" if candidate == row["label"] else "Regression"))
    return {"metrics.csv": metrics, "thresholds.csv": sensitivity,
            "disagreements.csv": flips, "exclusions.csv": excluded}
