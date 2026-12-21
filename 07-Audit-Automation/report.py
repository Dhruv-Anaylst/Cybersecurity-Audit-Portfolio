"""Reconcile auditor judgments, derive deadlines and produce GitHub workpapers."""
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

from engine import CUT, RISK, STATES, read_csv, require

AS_OF = date.fromisoformat(CUT[:10])
SLA = {"Critical": 7, "High": 30, "Medium": 60, "Low": 90}


def rating(likelihood, impact):
    a, b = int(likelihood), int(impact)
    require(1 <= a <= 5 and 1 <= b <= 5, "Invalid rating")
    score = a * b
    band = "Low" if score < 5 else "Medium" if score < 10 else "High" if score < 17 else "Critical"
    return score, band


def key(row):
    return row["control"], row["unit"]


def reconcile(rows, plans, requests):
    index = {key(r): r for r in rows}
    for label, items in (("Fail", plans), ("Review", requests)):
        expected = {key(r) for r in rows if r["status"] == label}
        require(len(items) == len(expected) and {key(r) for r in items} == expected,
                f"Incorrect {label} coverage")
        require(all(v.strip() and v[0] not in "=+-@" and v.isprintable()
                    for r in items for v in r.values()), "Invalid management input")
    grouped = {}
    for r in requests:
        values = r["owner"], date.fromisoformat(r["due"]), r["requested"]
        require(grouped.setdefault(r["request"], values) == values, "Inconsistent evidence request")
    risks = []
    for plan in plans:
        score, band = rating(plan["likelihood"], plan["impact"])
        opening = date.fromisoformat(plan["opened"])
        require(opening <= AS_OF, "Future opening date")
        due = opening + timedelta(days=SLA[band])
        risks.append(dict(control=plan["control"], unit=plan["unit"], title=plan["title"],
                          band=band, score=score, due=due.isoformat(), overdue_days=max(0, (AS_OF-due).days),
                          age_days=(AS_OF-opening).days, sources=index[key(plan)]["sources"], **{
                              k: v for k, v in plan.items() if k not in ("control","unit","title")}))
    return sorted(risks, key=lambda r: (-r["score"], r["due"], key(r)))


def workpaper(folder, tests, rows, sources):
    lines = [f"# {folder.name[3:].replace('-', ' ')} · workpapers", "",
             "Synthetic evidence · Q2 2026 · [Assessment](README.md) · [CSV](evidence.csv)", "",
             "Select a procedure to inspect the executable SQL. Source labels show record ID and CSV line including the header.", ""]
    for t in tests:
        if t.domain != folder.name:
            continue
        lines.extend([f"## {t.control}", "", f"**{t.criterion}** · {t.lens} · [Procedure](tests.sql#L{t.line})", "",
                      "| Unit | Decision | Measured condition | Source records |",
                      "|---|---|---|---|"])
        for r in rows:
            if r["control"] != t.control:
                continue
            links = []
            for ref in r["sources"].split():
                path, n = sources[ref]
                links.append(f"[{ref} · L{n}](inputs/{Path(path).name})")
            lines.append(f"| {r['unit']} | {r['status']} | {r['detail']} | {' / '.join(links)} |")
        lines.append("")
    return "\n".join(lines)


def matrix(tests, rows):
    lines = ["# Procedure results", "", "Q2 2026 · Synthetic case · [Method](METHOD.md) · [Issue register](../06-Risk-Register/REGISTER.md)", "",
             "Each count represents a procedure applied to one unit. The same unit can appear in several rows.", "",
             "| Procedure | Criterion | Lens | Pass | Fail | Review | Total |",
             "|---|---|---|---:|---:|---:|---:|"]
    for t in tests:
        c = Counter(r["status"] for r in rows if r["control"] == t.control)
        link = f"../{t.domain}/WORKPAPERS.md#{t.control.lower()}"
        lines.append(f"| [{t.control}]({link}) | {t.criterion} | {t.lens} | {c['Pass']} | {c['Fail']} | {c['Review']} | {sum(c.values())} |")
    c = Counter(r["status"] for r in rows)
    lines.extend([f"| **All** | | | **{c['Pass']}** | **{c['Fail']}** | **{c['Review']}** | **{len(rows)}** |",""])
    return "\n".join(lines)


def register(tests, risks, requests):
    links = {t.control: f"../{t.domain}/WORKPAPERS.md#{t.control.lower()}" for t in tests}
    lines = ["# Open issues · 1 July 2026", "", "Fictional management tracker · [Scoring](README.md) · [CSV](risks.csv) · [Evidence queue](#evidence-queue)", "",
             "| Finding | Unit | Rating | Owner | Target | Days overdue |",
             "|---|---|---|---|---|---:|"]
    for r in risks:
        lines.append(f"| [{r['title']}](#{r['control'].lower()}) | {r['unit']} | {r['band']} · {r['score']} | {r['owner']} | {r['due']} | {r['overdue_days']} |")
    for r in risks:
        control = r["control"]
        lines.extend(["", f"## {control}", "", f"**{r['title']}** · [Trace {r['unit']}]({links[control]}) · {r['sources']}", "",
                      f"**Judgment** · {r['likelihood']} × {r['impact']} = {r['score']}. {r['rationale']}", "",
                      f"**Treatment** · {r['action']}", "", f"**Closure evidence** · {r['closure']}"])
    lines.extend(["", "## Evidence queue", "", "| Request | Test | Unit | Owner | Due | Evidence needed |", "|---|---|---|---|---|---|"])
    for r in requests:
        lines.append(f"| {r['request']} | [{r['control']}]({links[r['control']]}) | {r['unit']} | {r['owner']} | {r['due']} | {r['requested']} |")
    return "\n".join(lines) + "\n"


def scenario(db, rows, tests, sources):
    from engine import CODE, evaluate
    # SQLite executescript commits outstanding transactions, so put SAVEPOINT in the script.
    db.executescript("SAVEPOINT replay;\n" + (CODE / "scenario.sql").read_text(encoding="utf8"))
    try:
        alternate = evaluate(db, tests, {**sources, "J13": ("scenario.sql", 0)})
        before = {key(r): r for r in rows}
        return [dict(control=r["control"], unit=r["unit"], baseline=before[key(r)]["status"],
                     modeled=r["status"], observation=r["detail"]) for r in alternate
                if r["status"] != before[key(r)]["status"]]
    finally:
        db.execute("ROLLBACK TO replay")
        db.execute("RELEASE replay")
