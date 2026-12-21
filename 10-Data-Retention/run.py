"""Build the Q3 retention workpaper or check it against the committed baseline."""
import argparse
from collections import Counter

from retention_engine import HERE, build


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare generated outputs without writing")
    args = parser.parse_args()
    files, rows = build()
    directory = HERE / "outputs"
    if args.check:
        changed = [name for name, body in files.items() if not (directory / name).is_file()
                   or (directory / name).read_text(encoding="utf8") != body]
        if changed:
            raise SystemExit("Missing or stale retention reports: " + ", ".join(changed))
    else:
        directory.mkdir(exist_ok=True)
        for name, body in files.items():
            (directory / name).write_text(body, encoding="utf8", newline="\n")
    print("Retention |", len(rows), "case-copy decisions", dict(Counter(r["status"] for r in rows)))


if __name__ == "__main__":
    main()
