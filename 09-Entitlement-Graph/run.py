"""Reproduce, verify or trace the Q3 Northline entitlement review."""
import argparse
from collections import Counter
import csv
import io

from sod_engine import ROOT, AS_OF, paths, read_inputs, decisions, require


def as_csv(rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def rights(routes):
    return {(r["person"], r["scope"], r["function"]) for r in routes}


def scenarios(data, routes):
    """Model access loss by changing only the in-memory graph."""
    baseline = rights(routes)
    for removed in (("E03",), ("E02",), ("E02", "E03"), ("E30",)):
        alternate = paths(data, removed=removed)
        lost = sorted(baseline - rights(alternate))
        target = sum(r["person"] == "P11" and r["scope"] == "EU" and r["function"] == "F02"
                     for r in alternate)
        yield dict(omit=" ".join(removed), remaining_P11_EU_F02_paths=target,
                   rights_lost=len(lost), affected_people=len({p for p, _, _ in lost}),
                   losses=" / ".join(" ".join(x) for x in lost) or "none")


def workpapers(data, routes, rows, simulations):
    counts = Counter(r["status"] for r in rows)
    lines = [
        "# Workpaper EG-01 / Effective access",
        "",
        f"Northline · Synthetic snapshot {AS_OF} · [Method and limitations](README.md)",
        "",
        f"From {len(data['grants'])} grant records, the traversal returned {len(routes)} paths "
        f"and {len(rights(routes))} distinct person / scope / function tuples.",
        "",
        f"Of {len(rows)} applicable comparisons, {counts['One side']} have only one side present. "
        f"The remaining combinations include {counts['Open']} open, {counts['Review']} pending "
        f"further evidence and {counts['Monitored']} monitored.",
        "",
        "## Incompatible combinations",
        "",
        "| Person | Unit | Rule | Result | Basis | Evidence |",
        "|---|---|---|---|---|---|",
    ]
    for r in rows:
        if r["status"] == "One side":
            continue
        lines.append(f"| {r['person']} | {r['scope']} | {r['rule']} | {r['status']} | "
                     f"{r['reason']} | {r['evidence']} |")
    lines.extend([
        "", "## Sensitivity analysis", "",
        "Each row independently omits grant records in memory at the original cutoff. Lost rights "
        "are distinct person / scope / function tuples. A scope change can affect several users.", "",
        "| Omit | P11 EU release paths left | Rights lost | People affected | Lost rights |",
        "|---|---:|---:|---:|---|",
    ])
    for s in simulations:
        lines.append("| " + " | ".join(map(str, s.values())) + " |")
    lines.extend(["", "## Source trails", "",
                  "Each sequence lists [grant IDs](inputs/grants.csv) from person to function. "
                  "A slash separates independent paths.", ""])
    for r in rows:
        if r["status"] == "One side":
            continue
        rule = data["rules"][r["rule"]]
        lines.extend([f"### {r['person']} / {r['scope']} / {r['rule']}", "",
                      f"**{rule['owner']}** · {rule['objective']}", ""])
        for side in ("left", "right"):
            label = data["directory"][rule[side]]["label"]
            lines.append(f"- {label} · {r[side+'_paths']}")
        lines.append("")
    return "\n".join(lines)


def build():
    data = read_inputs()
    routes = paths(data)
    rows = decisions(data, routes)
    seen = {r["person"] for r in routes}
    expected = {n["id"] for n in data["directory"].values()
                if n["kind"] == "person" and n["active"] == "1"}
    require(seen == expected, "Investigate active people missing from functional paths")
    simulations = list(scenarios(data, routes))
    files = {
        "paths.csv": as_csv(routes),
        "decisions.csv": as_csv(rows),
        "sensitivity.csv": as_csv(simulations),
        "WORKPAPERS.md": workpapers(data, routes, rows, simulations),
    }
    return data, rows, files


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="fail on missing or stale outputs")
    mode.add_argument("--trace", nargs=3, metavar=("PERSON", "SCOPE", "RULE"))
    args = cli.parse_args()
    data, rows, files = build()
    if args.trace:
        person, scope, rule = args.trace
        row = next((r for r in rows if (r["person"], r["scope"], r["rule"]) ==
                    (person, scope, rule)), None)
        if not row:
            cli.error("No applicable comparison for this tuple")
        print(f"{person} / {scope} / {rule} / {row['status']} / {row['reason']}")
        print("Waiver evidence:", row["evidence"])
        for side in ("left", "right"):
            function = data["rules"][rule][side]
            print(data["directory"][function]["label"])
            for chain in row[side+"_paths"].split(" / "):
                print("  " + " > ".join(f"{e} ({data['grants'][e]['ticket']})"
                                         for e in chain.split()) if chain else "  Absent")
        return
    changed = []
    for filename, text in files.items():
        path = ROOT / filename
        if not args.check:
            path.write_text(text, encoding="utf8", newline="\n")
        elif not path.exists() or path.read_text(encoding="utf8") != text:
            changed.append(filename)
    if changed:
        raise SystemExit("Stale outputs: " + ", ".join(changed))
    print(AS_OF, dict(Counter(r["status"] for r in rows)))


if __name__ == "__main__":
    main()
