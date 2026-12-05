"""Render a Plan as plain text, Markdown, JSON, or an .ics calendar."""

from __future__ import annotations

import json

from .planner import Plan


def _header(plan: Plan) -> list[str]:
    first = plan.exams[0]
    lines = [
        f"Exam-gap revision plan (from {plan.start.isoformat()})",
        f"First paper: {first.subject} on {first.day.isoformat()} "
        f"({max(0, (first.day - plan.start).days)} days away)",
        "",
        "Lock-in subjects — finish these BEFORE the exams start:",
    ]
    for exam in plan.lock_ins:
        lines.append(f"  - {exam.subject} ({exam.day.isoformat()})")
    lines.append("")
    lines.append("Before the exams (spaced touches):")
    for step in plan.run_up:
        lines.append(f"  - {step}")
    return lines


def render_text(plan: Plan) -> str:
    lines = _header(plan)
    lines.append("")
    lines.append("Day by day during the exams:")
    for idx, gap in enumerate(plan.gaps):
        exam = gap.exam
        lines.append("")
        if idx == 0:
            lines.append(f"{exam.subject} — {exam.day.isoformat()} ({len(gap.free)} run-up day(s) before it)")
        else:
            lines.append(f"{exam.subject} — {exam.day.isoformat()} ({len(gap.free)} free day(s) before it)")
        for step in gap.steps:
            lines.append(f"  {step}")
        lines.append(f"  {exam.day.isoformat()}: EXAM — {exam.subject}. Light morning review only.")
    lines.append("")
    lines.append("Golden rules: sleep beats one extra chapter. Last 24 hours = light revision only.")
    return "\n".join(lines) + "\n"


def render_markdown(plan: Plan) -> str:
    first = plan.exams[0]
    lines = [
        "# Exam-gap revision plan",
        "",
        f"Planning from **{plan.start.isoformat()}**. "
        f"First paper: **{first.subject}** on **{first.day.isoformat()}**.",
        "",
        "## Lock-in subjects (finish before exams start)",
        "",
    ]
    for exam in plan.lock_ins:
        lines.append(f"- {exam.subject} — {exam.day.isoformat()}")
    lines += ["", "## Before the exams (spaced touches)", ""]
    for step in plan.run_up:
        lines.append(f"- {step}")
    lines += ["", "## Day by day during the exams", ""]
    for idx, gap in enumerate(plan.gaps):
        exam = gap.exam
        label = "run-up days" if idx == 0 else "free days"
        lines.append(f"### {exam.subject} — {exam.day.isoformat()} ({len(gap.free)} {label} before it)")
        lines.append("")
        for step in gap.steps:
            lines.append(f"- {step}")
        lines.append(f"- {exam.day.isoformat()}: **EXAM — {exam.subject}**")
        lines.append("")
    lines.append("> Golden rules: sleep beats one extra chapter. Last 24 hours = light revision only.")
    return "\n".join(lines) + "\n"


def render_json(plan: Plan) -> str:
    data = {
        "start": plan.start.isoformat(),
        "lock_ins": [
            {"subject": e.subject, "date": e.day.isoformat()} for e in plan.lock_ins
        ],
        "run_up": plan.run_up,
        "exams": [
            {
                "subject": gap.exam.subject,
                "date": gap.exam.day.isoformat(),
                "free_days": [d.isoformat() for d in gap.free],
                "lock_in": gap.lock_in,
                "steps": gap.steps,
            }
            for gap in plan.gaps
        ],
    }
    return json.dumps(data, indent=2) + "\n"


def render_ics(plan: Plan) -> str:
    """One all-day event per exam, plus one per free day with its step text."""
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//exam-gap-planner//EN"]
    uid = 0
    for gap in plan.gaps:
        exam = gap.exam
        uid += 1
        lines += [
            "BEGIN:VEVENT",
            f"UID:exam-{uid}@exam-gap-planner",
            f"DTSTART;VALUE=DATE:{exam.day.strftime('%Y%m%d')}",
            f"SUMMARY:EXAM — {exam.subject}",
            "END:VEVENT",
        ]
        for step in gap.steps:
            # Steps start with "YYYY-MM-DD:" when they name a day.
            if len(step) >= 11 and step[4] == "-" and step[10] == ":":
                day = step[:10].replace("-", "")
                text = step[12:].replace(",", "\\,").replace(";", "\\;")
                uid += 1
                lines += [
                    "BEGIN:VEVENT",
                    f"UID:rev-{uid}@exam-gap-planner",
                    f"DTSTART;VALUE=DATE:{day}",
                    f"SUMMARY:Revise {exam.subject}",
                    f"DESCRIPTION:{text}",
                    "END:VEVENT",
                ]
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"
