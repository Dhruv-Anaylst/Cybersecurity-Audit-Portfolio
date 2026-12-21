"""Reproduce the fixed paired review and exploratory threshold sweep."""
import argparse
import csv
import io
import json
from model_review import ROOT, outputs, population, read


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    raw = read()
    tables = outputs(raw)
    optional = {"disagreements.csv": ["record", "priority", "label", "current", "candidate", "effect"],
                "exclusions.csv": ["record", "reason", "eligible_on"]}
    for name, rows in tables.items():
        path = ROOT / "results" / name
        stream = io.StringIO()
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]) if rows else optional[name], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        if args.check:
            if path.read_text(encoding="utf8") != stream.getvalue():
                raise SystemExit(f"Stale review: {name}")
        else:
            path.parent.mkdir(exist_ok=True)
            path.write_text(stream.getvalue(), encoding="utf8", newline="\n")
    template = (ROOT / "template.html").read_text(encoding="utf8")
    payload = json.dumps(population(raw)[0], separators=(",", ":")).replace("<", r"\u003c")
    html = template.replace("%%ROWS%%", payload)
    out = ROOT / "experiment.html"
    if args.check:
        if out.read_text(encoding="utf8") != html:
            raise SystemExit("Stale experiment")
    else:
        out.write_text(html, encoding="utf8", newline="\n")
    for row in tables["thresholds.csv"]:
        if row["threshold"] == 50:
            print(row)


if __name__ == "__main__":
    main()
