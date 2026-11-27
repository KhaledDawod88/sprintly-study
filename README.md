# study-sprint-planner

Give it an exam date, your topics and how many hours a day you have. Get a day-by-day plan and a calendar file.

**What it is:** one Python script, standard library only.
**When to use it:** you are preparing for a certification or exam and want a realistic schedule, not a vague promise.

## 3 steps

1. Copy `samples/exam.json` and edit the goal, exam date, hours and topics.
2. Run: `python src/plan.py my_exam.json --start 2026-12-01`
3. Open `plan.md` to read it. Import `plan.ics` into Google, Outlook or Apple Calendar.

## How the time is split

- Each topic gets time in proportion to `weight x difficulty` (both are numbers you choose, 1 and up).
- The last 10 percent of study days are revision only, cycling through your topics.
- Days in `days_off` (for example `["Fri"]`) get nothing. Keep one catch-up day per week.

## Notes

- Calendar events use your local time with no time zone, so they land at `start_time` wherever your calendar is set.
- The plan is a starting point. If you fall behind, change `--start` to today and run it again.

`samples/` holds an example config and its output. By Khaled Dawod. MIT license.
