"""Build an offline dashboard from reviewed CSV evidence. Python 3.10+."""
from pathlib import Path
from collections import Counter
from html import escape
import csv
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "08-Security-Dashboard" / "index.html"


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if not rows or any(None in r or not all(v and v.strip() for v in r.values()) for r in rows):
        raise ValueError(f"Empty or malformed data in {path}")
    return rows


def score(likelihood, impact):
    a, b = int(likelihood), int(impact)
    if not (1 <= a <= 5 and 1 <= b <= 5):
        raise ValueError("Ratings must be 1 to 5")
    n = a * b
    return n, "Low" if n < 5 else "Medium" if n < 10 else "High" if n < 17 else "Critical"


def validate(checks, risks):
    ids = [r["Control"] for r in checks]
    findings = [r["Control"] for r in risks]
    if len(set(ids)) != len(ids) or len(set(findings)) != len(findings):
        raise ValueError("Duplicate ID")
    if any(r["Status"] not in {"Pass", "Fail", "Review"} for r in checks):
        raise ValueError("Invalid control status")
    if set(findings) != {r["Control"] for r in checks if r["Status"] == "Fail"}:
        raise ValueError("Failed controls and risk IDs differ")
    for r in risks:
        if r["Status"] not in {"Open", "Closed"}:
            raise ValueError("Invalid risk status")
        r["score"], r["band"] = score(r["Likelihood"], r["Impact"])


def render():
    files = sorted(ROOT.glob("0[1-5]-*/evidence.csv"))
    if len(files) != 5:
        raise ValueError("Expected five audit samples")
    checks = [dict(r, folder=p.parent.name) for p in files for r in read(p)]
    risks = read(ROOT / "06-Risk-Register" / "risks.csv")
    validate(checks, risks)
    counts = Counter(r["Status"] for r in checks)
    cards = "".join(f"<div><b>{n}</b>{label}</div>" for label, n in [
        ("Controls", len(checks)), ("Passed", counts["Pass"]), ("Failed", counts["Fail"]),
        ("Awaiting evidence", counts["Review"]), ("Open risks", sum(r["Status"] == "Open" for r in risks))])
    rows = ""
    for risk in sorted(risks, key=lambda r: (r["Status"] == "Closed", -r["score"])):
        r = {k: escape(str(v)) for k, v in risk.items()}
        rows += f"""<article data-state="{r['Status']}"><aside class="{r['band']}">{r['score']}/25 · {r['band']}</aside>
<small>{r['Control']} / {r['Status']}</small><h3>{r['Finding']}</h3>
{r['Owner']} · {r['Action']}<details><summary>Closure test</summary>{r['Retest']}</details></article>"""
    pending = "".join(f"<li>{escape(r['Control'])} — {escape(r['Observation'])}</li>"
                      for r in checks if r["Status"] == "Review")
    template = OUT.with_name("template.html").read_text(encoding="utf8")
    return template.replace("<!--cards-->", cards).replace("<!--risks-->", rows).replace("<!--reviews-->", pending)


if __name__ == "__main__":
    page = render()
    if "--check" in sys.argv:
        if OUT.read_text(encoding="utf8") != page:
            raise SystemExit("Dashboard is stale. Run audit.py again.")
    else:
        OUT.write_text(page, encoding="utf8", newline="\n")
    print("Validated five audits and reconciled risk IDs.")
