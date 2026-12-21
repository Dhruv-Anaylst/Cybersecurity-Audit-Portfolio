"""Offline acceptance checks for the complete audit portfolio. Python 3.11+."""
import csv
import os
import re
import sqlite3
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECTS = {
    "07-Audit-Automation": "audit.py",
    "09-Entitlement-Graph": "run.py",
    "10-Data-Retention": "run.py",
    "11-Resilience-Simulation": "run.py",
    "12-Closure-Retest": "run.py",
    "13-Model-Governance": "run.py",
    "14-Payment-Reconciliation": "run.py",
}


def execute(*args):
    result = subprocess.run(
        [sys.executable, "-B", *args], cwd=ROOT, capture_output=True, text=True,
        encoding="utf8", env={**os.environ, "PYTHONUTF8": "1"},
    )
    text = result.stdout + result.stderr
    if result.returncode:
        raise SystemExit(text)
    return text


def navigation():
    count = 0
    for project in range(1, 15):
        folder, = ROOT.glob(f"{project:02d}-*")
        if not (folder / "README.md").is_file():
            raise ValueError(f"No introduction in {folder}")
    for doc in ROOT.rglob("*.md"):
        text = doc.read_text(encoding="utf8")
        for url in re.findall(r"\]\(([^)]+)\)", text):
            if url.startswith("https://"):
                continue
            loc, _, fragment = url.partition("#")
            path = (doc.parent / loc if loc else doc).resolve()
            if not path.is_relative_to(ROOT) or not path.exists():
                raise ValueError(f"Missing reference: {doc.name} -> {url}")
            if fragment:
                target = path.read_text(encoding="utf8")
                if re.fullmatch(r"L[0-9]+", fragment):
                    line = int(fragment[1:])
                    if not 1 <= line <= len(target.splitlines()):
                        raise ValueError(f"Missing line: {url}")
                else:
                    headers = re.findall(r"^#+ (.+)$", target, re.M)
                    anchors = [re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headers]
                    if fragment not in anchors:
                        raise ValueError(f"Missing section: {url}")
            count += 1
    return count


def csv_contracts():
    count = 0
    for file in ROOT.rglob("*.csv"):
        with file.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.reader(stream, strict=True)
            header = next(reader)
            if not all(header) or len(header) != len(set(header)):
                raise ValueError(f"Bad header in {file}")
            for row in reader:
                if len(row) != len(header):
                    raise ValueError(f"Column mismatch at {file}:{reader.line_num}")
                for field in row:
                    cell = field.lstrip()
                    if cell.startswith(("=", "@", "+", "-")) and not re.fullmatch(r"[+-]\d+(?:\.\d+)?", cell):
                        raise ValueError(f"Unexpected formula prefix at {file}:{reader.line_num}")
        count += 1
    return count


def main():
    if sys.version_info < (3, 11) or sqlite3.sqlite_version_info < (3, 38):
        raise SystemExit("Use Python 3.11+ with SQLite 3.38+")
    total = 0
    for folder, script in PROJECTS.items():
        execute(f"{folder}/{script}", "--check")
        result = execute("-m", "unittest", "discover", "-s", folder)
        match = re.search(r"Ran (\d+) tests?", result)
        if not match or int(match[1]) == 0:
            raise SystemExit(f"No tests collected in {folder}")
        total += int(match[1])
        print(f"{folder:<32} {int(match[1]):>3} passed, generated outputs current", flush=True)
    print(f"{total} tests | {navigation()} local links | {csv_contracts()} CSV files")


if __name__ == "__main__":
    main()
