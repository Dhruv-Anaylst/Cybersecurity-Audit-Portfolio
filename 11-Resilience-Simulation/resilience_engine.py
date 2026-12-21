"""Exact small-instance recovery scheduling and consistency-group accounting."""
import csv
import itertools
from collections import defaultdict
from dataclasses import dataclass, replace
from graphlib import CycleError, TopologicalSorter
from math import factorial, prod
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LIMIT = 50_000


@dataclass(frozen=True)
class Task:
    name: str
    activity: str
    pool: str
    minutes: int
    needs: tuple[str, ...]
    queue: int


@dataclass(frozen=True)
class Service:
    id: str
    label: str
    ready: str
    rto: int
    rpo: int
    group: str
    base_age: int
    paired_age: int
    reference: str


@dataclass(frozen=True)
class Case:
    name: str
    ordering: str
    extra_lane: bool
    directory_minutes: int
    paired: bool
    description: str


@dataclass(frozen=True)
class Interval:
    start: int
    finish: int
    predecessor: str


@dataclass
class Schedule:
    tasks: dict[str, Task]
    timeline: dict[str, Interval]
    lower_bound: dict[str, Interval]
    examined: int
    feasible: int


def read_csv(folder, name, header):
    with (folder / name).open(encoding="utf8", newline="") as source:
        rows = list(csv.reader(source, strict=True))
    if len(rows) < 2 or rows[0] != header.split():
        raise ValueError(f"{name}: empty file or unexpected schema")
    ids = set()
    for values in rows[1:]:
        if len(values) != len(rows[0]) or not values[0].isalnum() or values[0] in ids:
            raise ValueError(f"{name}: malformed or duplicate record")
        ids.add(values[0])
        for key, value in zip(rows[0], values):
            if (not value and key != "requires") or value != value.strip():
                raise ValueError(f"{name}: missing or untrimmed {key}")
    return rows[1:]


def number(raw, minimum=1):
    if not raw.isascii() or not raw.isdecimal() or int(raw) < minimum:
        raise ValueError(f"Invalid quantity: {raw}")
    return int(raw)


def bit(raw):
    if raw not in ("0", "1"):
        raise ValueError(f"Invalid flag: {raw}")
    return raw == "1"


def load(folder=ROOT / "inputs"):
    tasks = {}
    for name, activity, pool, minutes, needs, queue in read_csv(
        folder, "tasks.csv", "task activity pool minutes requires queue"
    ):
        tasks[name] = Task(name, activity, pool, number(minutes), tuple(needs.split()), number(queue))
    if not {"M", "D", "L"} <= tasks.keys():
        raise ValueError("Missing a scenario intervention task")
    if len({(t.pool, t.queue) for t in tasks.values()}) != len(tasks):
        raise ValueError("Ambiguous queue order")
    services = []
    for sid, label, ready, rto, rpo, group, base, paired, ref in read_csv(
        folder, "services.csv",
        "id service ready_task rto_min rpo_min checkpoint_group base_age_min paired_age_min reference"
    ):
        if ready not in tasks:
            raise ValueError(f"Unknown service readiness milestone {ready}")
        services.append(Service(sid, label, ready, number(rto), number(rpo, 0),
                                group, number(base, 0), number(paired, 0), ref))
    cases = []
    for name, ordering, lane, minutes, paired, description in read_csv(
        folder, "cases.csv",
        "case ordering dedicated_ledger directory_min paired_snapshots description"
    ):
        if ordering not in {"fixed", "search"}:
            raise ValueError(f"Unsupported ordering: {ordering}")
        cases.append(Case(name, ordering, bit(lane), number(minutes), bit(paired), description))
    return tasks, services, cases


def earliest(tasks, orders=()):
    """Add serial edges for each single-capacity crew. Return None for a cycle."""
    parents = {key: set(t.needs) for key, t in tasks.items()}
    for order in orders:
        for before, after in zip(order, order[1:]):
            parents[after].add(before)
    if not set().union(*parents.values()) <= tasks.keys():
        raise ValueError("Unknown dependency")
    timeline = {}
    try:
        for key in TopologicalSorter(parents).static_order():
            # Alphabetical tie break makes the path repeatable under hash randomization.
            start, previous = max(
                ((timeline[p].finish, p) for p in parents[key]), default=(0, "")
            )
            timeline[key] = Interval(start, start + tasks[key].minutes, previous)
    except CycleError:
        return None
    return timeline


def objective(timeline, services):
    delays = [max(0, timeline[s.ready].finish - s.rto) for s in services]
    return (sum(d > 0 for d in delays), max(delays), sum(delays),
            max(slot.finish for slot in timeline.values()),
            sum(timeline[s.ready].finish for s in services))


def solve(base, services, case, limit=LIMIT):
    tasks = dict(base)
    tasks["D"] = replace(tasks["D"], minutes=case.directory_minutes)
    if case.extra_lane:
        tasks["L"] = replace(tasks["L"], pool="ledger_dedicated")
    lower_bound = earliest(tasks)
    if lower_bound is None:
        raise ValueError("Circular technical prerequisites")
    crews = defaultdict(list)
    for t in sorted(tasks.values(), key=lambda t: (t.pool, t.queue)):
        crews[t.pool].append(t.name)
    fixed = case.ordering == "fixed"
    examined = 1 if fixed else prod(factorial(len(v)) for v in crews.values())
    if examined > limit:
        raise ValueError(f"Search would exceed {limit} schedules")
    choices = [[tuple(v)] if fixed else itertools.permutations(v) for v in crews.values()]
    best, best_key, feasible = None, None, 0
    for orders in itertools.product(*choices):
        timeline = earliest(tasks, orders)
        if timeline is None:
            continue
        feasible += 1
        key = objective(timeline, services), orders
        if best_key is None or key < best_key:
            best, best_key = timeline, key
    if best is None:
        raise ValueError("No acyclic recovery order under the supplied queues")
    return Schedule(tasks, best, lower_bound, examined, feasible)


def assess(services, case, schedule):
    """Replay only to the newest cutoff available to every member of a group."""
    ages = {s.id: s.paired_age if case.paired else s.base_age for s in services}
    cutoff = defaultdict(int)
    for s in services:
        cutoff[s.group] = max(cutoff[s.group], ages[s.id])
    rows = []
    for s in services:
        ready = schedule.timeline[s.ready].finish
        floor = schedule.lower_bound[s.ready].finish
        age = cutoff[s.group]
        rows.append(dict(case=case.name, service_id=s.id, service=s.label, reference=s.reference,
                         ready_min=ready, floor_min=floor, capacity_delay_min=ready-floor,
                         rto_min=s.rto, time_over_min=max(0, ready-s.rto),
                         native_age_min=ages[s.id], common_age_min=age, rpo_min=s.rpo,
                         loss_over_min=max(0, age-s.rpo),
                         outcome="Meets" if ready <= s.rto and age <= s.rpo else "Miss"))
    return rows


def limiting_path(timeline, milestone):
    chain = []
    while milestone:
        chain.append(milestone)
        milestone = timeline[milestone].predecessor
    return list(reversed(chain))
