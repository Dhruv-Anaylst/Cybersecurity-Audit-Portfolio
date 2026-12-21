"""Build or verify the Northline recovery tabletop. No network or external packages."""
import argparse
import csv
import io
from dataclasses import replace
from html import escape
from itertools import product

from resilience_engine import ROOT, assess, limiting_path, load, solve


def csv_text(rows):
    handle = io.StringIO()
    writer = csv.DictWriter(handle, fieldnames=rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return handle.getvalue()


def sensitivity(tasks, services, case):
    rows = []
    for mobilize, directory, replay in product((8, 9, 13), (15, 25, 26, 35), (32, 27)):
        changed = dict(tasks)
        changed["M"] = replace(tasks["M"], minutes=mobilize)
        changed["L"] = replace(tasks["L"], minutes=replay)
        alternate = replace(case, directory_minutes=directory)
        plan = solve(changed, services, alternate)
        outcomes = assess(services, alternate, plan)
        ledger = next(row for row in outcomes if row["service_id"] == "V02")
        rows.append(dict(mobilization_min=mobilize, directory_min=directory,
                         ledger_replay_min=replay, ledger_ready_min=ledger["ready_min"],
                         ledger_headroom_min=ledger["rto_min"] - ledger["ready_min"],
                         objectives_met=sum(r["outcome"] == "Meets" for r in outcomes)))
    return rows


def chart(details):
    """Show tasks on one axis so switching constraints are visible."""
    labels = ["M", "N", "D", "QD", "L", "QL", "S", "QS", "R", "QR"]
    colors = {"command": "#736796", "platform": "#396aab",
              "archive": "#007869", "assurance": "#b66126"}
    panels = [("BASE", "Fixed queue"), ("ORDER", "Optimized queue"),
              ("PAIR", "Warm directory + paired snapshots")]
    width = 1060
    edge = 250
    scale = 3.15
    elements = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="1140" viewBox="0 0 {width} 1140">',
        '<title>Recovery plans for the simulated Q3 outage</title>',
        '<rect width="100%" height="100%" fill="#f6f9fb"/>',
        '<g font-family="Segoe UI, Arial, sans-serif" fill="#153349">',
    ]

    def text(x, y, label, size=15, weight=400, color="#153349", anchor="start"):
        elements.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                        f'fill="{color}" text-anchor="{anchor}">{escape(label)}</text>')

    text(32, 40, "Northline   /   Recovery sequence", 26, 700)
    text(32, 70, "Minutes from interruption. Each color represents a single crew. Dashed lines show deadlines.", 16)
    for index, (name, color) in enumerate(colors.items()):
        x = 32 + 165 * index
        elements.append(f'<rect x="{x}" y="88" width="15" height="15" rx="3" fill="{color}"/>')
        text(x+22, 101, name.capitalize())
    for index, (code, name) in enumerate(panels):
        plan, outcomes = details[code]
        top = 120 + index * 336
        elements.append(f'<rect x="20" y="{top}" width="1020" height="322" fill="#fff" rx="10"/>')
        text(36, top + 30, name, 19, 700)
        ledger = next(r for r in outcomes if r["service_id"] == "V02")
        text(1018, top+30, f"Ledger ready at {ledger['ready_min']} min    /    "
             f"Common data age {ledger['common_age_min']} min", 16, 600, anchor="end")
        for tick in range(0, 241, 30):
            x = edge + scale*tick
            elements.append(f'<path d="M{x} {top+60}v250" stroke="#d9e4ed"/>')
            text(x, top+53, str(tick), 14, 400, "#506270", "middle")
        for r in outcomes:
            if r["rto_min"] <= 240:
                x = edge + scale*r["rto_min"]
                elements.append(f'<path d="M{x} {top+60}v250" stroke="#b13e4a" stroke-width="1.5" '
                                'stroke-dasharray="5,5"/>')
        for i, key in enumerate(labels):
            y = top + 65 + 24*i
            task, slot = plan.tasks[key], plan.timeline[key]
            text(36, y + 14, f"{key}   {task.activity}", 14)
            x = edge + slot.start*scale
            elements.append(f'<rect x="{x}" y="{y}" width="{task.minutes*scale}" height="17" '
                            f'fill="{colors[task.pool]}" rx="3"/>')
            text(edge + slot.finish*scale + 5, y + 14, str(slot.finish), 14, 600)
    text(32, 1128, "Targets in minutes     Ledger 60    ·    Directory 90    ·    Settlement 120    ·    Reporting 480 (off scale)", 15)
    return "\n".join(elements + ["</g>", "</svg>", ""])


def build():
    tasks, services, cases = load()
    plans, deadlines, timing, summary = {}, [], [], []
    ledger_task = next(s.ready for s in services if s.id == "V02")
    for case in cases:
        plan = solve(tasks, services, case)
        outcomes = assess(services, case, plan)
        plans[case.name] = plan, outcomes
        deadlines.extend(outcomes)
        for key in sorted(plan.tasks, key=lambda k: (plan.timeline[k].start, k)):
            slot, task = plan.timeline[key], plan.tasks[key]
            prerequisites = max((plan.timeline[p].finish for p in task.needs), default=0)
            timing.append(dict(case=case.name, task=key, activity=task.activity, pool=task.pool,
                               start_min=slot.start, finish_min=slot.finish,
                               wait_after_prerequisites_min=slot.start-prerequisites,
                               driving_predecessor=slot.predecessor))
        summary.append(dict(case=case.name, intervention=case.description,
                            orders_examined=plan.examined, feasible_orders=plan.feasible,
                            rto_misses=sum(r["time_over_min"] > 0 for r in outcomes),
                            rpo_misses=sum(r["loss_over_min"] > 0 for r in outcomes),
                            both_met=sum(r["outcome"] == "Meets" for r in outcomes),
                            last_ready_min=max(r["ready_min"] for r in outcomes),
                            ledger_min=plan.timeline[ledger_task].finish,
                            ledger_chain=" ".join(limiting_path(plan.timeline, ledger_task))))
    paired = next(c for c in cases if c.name == "PAIR")
    return {"scenarios.csv": csv_text(summary), "deadlines.csv": csv_text(deadlines),
            "schedule.csv": csv_text(timing), "sensitivity.csv": csv_text(sensitivity(tasks, services, paired)),
            "sequence.svg": chart(plans)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Report stale or missing outputs without writes")
    args = parser.parse_args()
    files = build()
    folder = ROOT / "results"
    if args.check:
        stale = [name for name, text in files.items() if not (folder/name).is_file()
                 or (folder/name).read_text(encoding="utf8") != text]
        if stale:
            raise SystemExit("Stale recovery outputs: " + ", ".join(stale))
        print(f"Verified {len(files)} recovery outputs")
    else:
        folder.mkdir(exist_ok=True)
        for name, text in files.items():
            (folder/name).write_text(text, encoding="utf8", newline="\n")
    print(files["scenarios.csv"], end="")


if __name__ == "__main__":
    main()
