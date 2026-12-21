"""Rebuild the follow-up register or check the committed result."""
import argparse
import csv
import io
from retest import HERE, evaluate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rows = evaluate()
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    report = HERE / "recommendations.csv"
    if args.check:
        if report.read_text(encoding="utf8") != out.getvalue():
            raise SystemExit("Stale closure recommendations")
    else:
        report.write_text(out.getvalue(), encoding="utf8", newline="\n")
    print(out.getvalue(), end="")


if __name__ == "__main__":
    main()
