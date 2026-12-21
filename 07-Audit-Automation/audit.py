"""Build or verify the complete offline portfolio. Run with --help for options."""
import argparse
from collections import Counter
from contextlib import closing
import json
import sqlite3

from engine import (ROOT, CODE, RISK, WEB, DOMAINS, CUT, csv_text, read_csv, load,
                    procedures, evaluate, require)
from report import reconcile, workpaper, matrix, register, scenario


def build():
    with closing(sqlite3.connect(":memory:")) as db:
        sources = load(db)
        tests = procedures()
        rows = evaluate(db, tests, sources)
        changes = scenario(db, rows, tests, sources)
        require(evaluate(db, tests, sources) == rows, "Scenario escaped isolation")
    requests = read_csv(RISK / "requests.csv")
    risks = reconcile(rows, read_csv(RISK / "treatments.csv"), requests)
    output = {RISK / "risks.csv": csv_text(risks),
              RISK / "REGISTER.md": register(tests, risks, requests),
              CODE / "MATRIX.md": matrix(tests, rows),
              CODE / "scenario-results.csv": csv_text(changes)}
    catalog = {t.control: dict(domain=t.domain, criterion=t.criterion, lens=t.lens,
                              line=t.line) for t in tests}
    for folder in DOMAINS:
        subset = [r for r in rows if catalog[r["control"]]["domain"] == folder.name]
        output[folder / "evidence.csv"] = csv_text(subset)
        output[folder / "WORKPAPERS.md"] = workpaper(folder, tests, subset, sources)
    snapshot = dict(cut=CUT, tests=catalog, records=sources, results=rows,
                    risks=risks, requests=requests, changes=changes)
    template = (WEB / "template.html").read_text(encoding="utf8")
    require(template.count("%%DATA%%") == 1, "Missing dashboard data marker")
    payload = json.dumps(snapshot, separators=(",", ":"), ensure_ascii=True).replace("<", r"\u003c")
    output[WEB / "index.html"] = template.replace("%%DATA%%", payload)
    return output, snapshot


def verify(files):
    return [p for p, text in files.items() if not p.exists() or p.read_text(encoding="utf8") != text]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="detect stale outputs without writing")
    mode.add_argument("--trace", nargs=2, metavar=("CONTROL", "UNIT"), help="explain one result")
    mode.add_argument("--scenario", action="store_true", help="show modeled decision changes")
    args = parser.parse_args()
    files, snap = build()
    if args.trace:
        control, unit = args.trace
        hit = next((r for r in snap["results"] if (r["control"],r["unit"]) == (control,unit)), None)
        if not hit:
            parser.error("Unknown control/unit pair. See MATRIX.md and the domain workpapers.")
        test = snap["tests"][control]
        print(f"{control} / {unit} / {hit['status']}\n{test['criterion']}\n{hit['detail']}")
        print(f"{test['domain']}/tests.sql:{test['line']}")
        for ref in hit["sources"].split():
            path, line = snap["records"][ref]
            print(f"{path}:{line} {read_csv(ROOT / path)[line-2]}")
        return
    if args.scenario:
        print(files[CODE / "scenario-results.csv"], end="")
        return
    if args.check:
        stale = verify(files)
        if stale:
            raise SystemExit("Stale outputs: " + ", ".join(str(p.relative_to(ROOT)) for p in stale))
    else:
        for path, text in files.items():
            path.write_text(text, encoding="utf8", newline="\n")
    print(f"{len(snap['records'])} records / {len(snap['tests'])} procedures / {len(snap['results'])} tests")
    print(dict(Counter(r["status"] for r in snap["results"])))
    print(dict(Counter(r["band"] for r in snap["risks"])))
    print(sum(bool(r["overdue_days"]) for r in snap["risks"]), "overdue")


if __name__ == "__main__":
    main()
