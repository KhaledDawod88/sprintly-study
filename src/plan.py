#!/usr/bin/env python3
"""Build a day-by-day study plan from an exam date, your topics and your weekly hours.
Outputs a Markdown plan and a calendar file (.ics). Standard library only.

Plan shape: topics get time in proportion to weight x difficulty. The last 10 percent of days are revision only.
"""
import argparse, json, math, sys
from datetime import date, datetime, timedelta

def parse(d):
    return datetime.strptime(d, "%Y-%m-%d").date()

def make_plan(cfg, start):
    exam = parse(cfg["exam_date"])
    days = [start + timedelta(n) for n in range((exam - start).days)]
    off = set(cfg.get("days_off", []))
    weekday_hours = cfg["hours_per_day"]
    study_days = [d for d in days if d.strftime("%a") not in off]
    if not study_days:
        raise SystemExit("No study days before the exam date.")
    n_rev = max(1, math.ceil(len(study_days) * 0.10))
    learn_days, rev_days = study_days[:-n_rev], study_days[-n_rev:]
    if not learn_days:
        learn_days, rev_days = study_days, []
    topics = cfg["topics"]
    w = [t.get("weight", 1) * t.get("difficulty", 1) for t in topics]
    total_w = sum(w)
    total_hours = len(learn_days) * weekday_hours
    plan = []
    day_i, left = 0, weekday_hours
    for t, wt in zip(topics, w):
        need = total_hours * wt / total_w
        while need > 0.01 and day_i < len(learn_days):
            put = min(need, left)
            plan.append((learn_days[day_i], t["name"], round(put, 2), "learn"))
            need -= put; left -= put
            if left <= 0.01:
                day_i += 1; left = weekday_hours
    names = [t["name"] for t in topics]
    for k, d in enumerate(rev_days):
        plan.append((d, names[k % len(names)], weekday_hours, "revise"))
    return plan, total_hours, len(learn_days), len(rev_days)

def to_markdown(cfg, plan, total, nl, nr):
    out = [f"# Study plan: {cfg['goal']}", "", f"Exam: {cfg['exam_date']}. {nl} learning days, {nr} revision days, {total:g} learning hours.", "",
           "| Date | Day | Topic | Hours | Type |", "|---|---|---|---|---|"]
    for d, name, h, kind in plan:
        out.append(f"| {d} | {d.strftime('%a')} | {name} | {h:g} | {kind} |")
    by = {}
    for _, name, h, kind in plan:
        by[name] = by.get(name, 0) + h
    out += ["", "## Hours per topic (learn + revise)", ""] + [f"- {n}: {h:g} h" for n, h in by.items()]
    out += ["", "Plans fail when they are too tight. Keep one free catch-up day per week (add it to `days_off`)."]
    return "\n".join(out) + "\n"

def to_ics(cfg, plan):
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//study-sprint-planner//EN"]
    hh, mm = map(int, cfg.get("start_time", "19:00").split(":"))
    for i, (d, name, h, kind) in enumerate(plan):
        s = datetime(d.year, d.month, d.day, hh, mm)
        e = s + timedelta(hours=h)
        lines += ["BEGIN:VEVENT", f"UID:study-{i}-{d}@sprint", f"DTSTAMP:{s:%Y%m%dT%H%M%S}",
                  f"DTSTART:{s:%Y%m%dT%H%M%S}", f"DTEND:{e:%Y%m%dT%H%M%S}",
                  f"SUMMARY:{kind.title()}: {name}", "END:VEVENT"]
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("config")
    p.add_argument("--start", default=None, help="YYYY-MM-DD, default today")
    p.add_argument("--out-prefix", default="plan")
    a = p.parse_args()
    cfg = json.load(open(a.config, encoding="utf-8"))
    start = parse(a.start) if a.start else date.today()
    plan, total, nl, nr = make_plan(cfg, start)
    open(a.out_prefix + ".md", "w", encoding="utf-8").write(to_markdown(cfg, plan, total, nl, nr))
    open(a.out_prefix + ".ics", "w", encoding="utf-8", newline="").write(to_ics(cfg, plan))
    print(f"Wrote {a.out_prefix}.md and {a.out_prefix}.ics ({len(plan)} sessions)")

if __name__ == "__main__":
    sys.exit(main())
