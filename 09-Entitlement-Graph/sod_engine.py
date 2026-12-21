"""Effective entitlement graph for the synthetic Northline Q3 access review."""
import csv
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
AS_OF = date(2026, 9, 30)
SCOPES = ("EU", "US")
SCHEMA = {
    "directory": "id kind label active",
    "grants": "id source target scope start stop ticket",
    "rules": "id left right owner objective",
    "waivers": "id person scope rule approver start stop monitor",
    "controllers": "id scope office",
    "monitoring": "id waiver reviewed reviewer transactions unresolved",
}
TRANSITIONS = {
    "person": {"group", "role"},
    "group": {"group", "role"},
    "role": {"function"},
    "function": set(),
}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def day(text):
    parsed = date.fromisoformat(text)
    require(parsed.isoformat() == text, f"Noncanonical date {text}")
    return parsed


def active(row, at):
    return day(row["start"]) <= at and (not row["stop"] or at < day(row["stop"]))


def read_inputs():
    data = {}
    for name, columns in SCHEMA.items():
        with (ROOT / "inputs" / f"{name}.csv").open(encoding="utf8", newline="") as handle:
            source = csv.DictReader(handle, strict=True)
            require(source.fieldnames == columns.split(), f"Wrong columns in {name}")
            rows = {}
            for row in source:
                key = row["id"]
                require(key not in rows and None not in row, f"Duplicate or malformed row {key}")
                for column, raw in row.items():
                    if name == "grants" and column == "stop" and raw == "":
                        continue
                    require(raw and raw.strip() == raw and raw.isprintable()
                            and raw[0] not in "=+-@", f"Malformed {key} / {column}")
                rows[key] = row
            require(rows, f"Empty input {name}")
            data[name] = rows
    return data


def validate(data):
    nodes = data["directory"]
    for node in nodes.values():
        require(node["kind"] in TRANSITIONS and node["active"] in {"0", "1"}, node["id"])
    for e in data["grants"].values():
        require(e["source"] in nodes and e["target"] in nodes, f"Missing endpoint {e['id']}")
        src, dst = nodes[e["source"]], nodes[e["target"]]
        require(dst["kind"] in TRANSITIONS[src["kind"]], f"Invalid transition {e['id']}")
        require(e["scope"] in (*SCOPES, "ALL"), f"Unknown grant scope {e['id']}")
        start = day(e["start"])
        require(not e["stop"] or start < day(e["stop"]), f"Invalid interval {e['id']}")
    pairs = set()
    for rule in data["rules"].values():
        pair = frozenset((rule["left"], rule["right"]))
        require(len(pair) == 2 and pair not in pairs, "Duplicate or degenerate rule")
        require(all(k in nodes and nodes[k]["kind"] == "function" for k in pair), "Invalid right")
        pairs.add(pair)
    for actor in data["controllers"].values():
        require(actor["scope"] in SCOPES and actor["id"] not in nodes, "Invalid controller")
    for w in data["waivers"].values():
        require(w["person"] in nodes and nodes[w["person"]]["kind"] == "person", w["id"])
        require(w["scope"] in SCOPES and w["rule"] in data["rules"], w["id"])
        require(day(w["start"]) < day(w["stop"]), f"Invalid waiver period {w['id']}")
    for m in data["monitoring"].values():
        require(m["waiver"] in data["waivers"], f"Orphan monitoring {m['id']}")
        day(m["reviewed"])
        require(0 <= int(m["unresolved"]) <= int(m["transactions"]), "Invalid review count")


def adjacency(data, at, scope, removed):
    nodes = data["directory"]
    graph = defaultdict(list)
    for e in data["grants"].values():
        if e["id"] in removed or e["scope"] not in ("ALL", scope) or not active(e, at):
            continue
        if nodes[e["source"]]["active"] == nodes[e["target"]]["active"] == "1":
            graph[e["source"]].append(e)
    # Reject any enabled cycle, including disconnected ones, before issuing results.
    visited = set()

    def visit(node, stack):
        if node in visited:
            return
        require(node not in stack, f"Cycle in {scope}: {' / '.join((*stack, node))}")
        for edge in graph.get(node, []):
            visit(edge["target"], (*stack, node))
        visited.add(node)

    for key in nodes:
        visit(key, ())
    return graph


def paths(data, at=AS_OF, removed=()):
    """Retain every distinct edge sequence, including shared downstream edges."""
    validate(data)
    require(set(removed) <= data["grants"].keys(), "Unknown grant selected for removal")
    nodes = data["directory"]
    results = []
    for scope in SCOPES:
        graph = adjacency(data, at, scope, removed)
        for person in nodes.values():
            if person["kind"] != "person" or person["active"] != "1":
                continue
            stack = [((person["id"],), ())]
            while stack:
                route, edges = stack.pop()
                node = route[-1]
                if nodes[node]["kind"] == "function":
                    results.append(dict(person=person["id"], scope=scope, function=node,
                                        path=" > ".join(route), grants=" ".join(edges)))
                    require(len(results) <= 10000, "Too many paths for this case study")
                for e in graph.get(node, []):
                    stack.append(((*route, e["target"]), (*edges, e["id"])))
    return sorted(results, key=lambda r: (r["person"], r["scope"], r["function"], r["grants"]))


def waiver_decision(data, person, scope, rule, at):
    possible = [w for w in data["waivers"].values()
                if w["person"] == person and w["rule"] == rule]
    matched = [w for w in possible if w["scope"] == scope]
    valid = [w for w in matched if active(w, at)]
    ids = " ".join(sorted(w["id"] for w in (valid or matched or possible))) or "none"
    if not matched:
        return "Open", ids, "Scope mismatch" if possible else "No waiver"
    if not valid:
        return "Open", ids, "Outside waiver period"
    if len(valid) > 1:
        return "Review", ids, "Overlapping waiver periods"
    w = valid[0]
    allowed = {c["id"] for c in data["controllers"].values() if c["scope"] == scope}
    if w["approver"] == person or w["approver"] not in allowed:
        return "Open", ids, "No authorized independent approval"
    proof = data["monitoring"].get(w["monitor"])
    if not proof or proof["waiver"] != w["id"]:
        return "Review", ids, "Linked review evidence missing"
    refs = ids + " " + proof["id"]
    review_date = day(proof["reviewed"])
    if proof["reviewer"] not in allowed or not (day(w["start"]) <= review_date <= at):
        return "Review", refs, "Review authority or timing unverified"
    if (at - review_date).days > 7:
        return "Open", refs, "Review older than seven days"
    if int(proof["unresolved"]):
        return "Open", refs, "Unresolved monitoring exception"
    if not int(proof["transactions"]):
        return "Review", refs, "No reviewed transactions"
    return "Monitored", refs, "Current waiver with recorded review"


def decisions(data, routes, at=AS_OF):
    grants = defaultdict(lambda: defaultdict(list))
    for r in routes:
        grants[r["person"], r["scope"]][r["function"]].append(r["grants"])
    rows = []
    for (person, scope), rights in sorted(grants.items()):
        for key, rule in sorted(data["rules"].items()):
            left = rights.get(rule["left"], [])
            right = rights.get(rule["right"], [])
            if not left and not right:
                continue
            if left and right:
                status, evidence, reason = waiver_decision(data, person, scope, key, at)
            else:
                status, evidence, reason = "One side", "n/a", "Single function present"
            rows.append(dict(person=person, scope=scope, rule=key, status=status,
                             reason=reason, evidence=evidence, left_paths=" / ".join(left),
                             right_paths=" / ".join(right)))
    return rows
