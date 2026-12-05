"""Core planning logic: lock-in detection and per-gap revision plans.

Assumptions (stated plainly, per the project rules):
- "Gap" means full free days between two papers. Exam days are not counted.
- A subject with 0 or 1 free days before it cannot be revised during the
  exams, so it must be finished *before* the first paper. We call these
  "lock-in" subjects.
- Chapter weights and weak flags are optional. Without them, time is split
  evenly and the plan still works.
- The plan is a sensible default, not a promise. Sleep and the last-24-hours
  light-revision rule always win over any plan.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta

from .dates import days_until, free_day_dates, free_days, parse_date


@dataclass
class Chapter:
    name: str
    weight: float = 1.0  # relative size (marks or size); 1.0 = average
    weak: bool = False


@dataclass
class Exam:
    subject: str
    day: date
    chapters: list[Chapter] = field(default_factory=list)


@dataclass
class GapPlan:
    """Revision plan for the free days before one exam."""

    exam: Exam
    free: list[date]  # the free days available before this exam
    lock_in: bool  # True if this subject must be finished before exams start
    steps: list[str]  # human-readable day-by-day steps


@dataclass
class Plan:
    exams: list[Exam]  # sorted by date
    start: date  # planning start (usually today)
    gaps: list[GapPlan]
    lock_ins: list[Exam]
    run_up: list[str]  # spaced touches before the first exam


def exam_from_dict(raw: dict) -> Exam:
    subject = str(raw["subject"]).strip()
    if not subject:
        raise ValueError("Every exam needs a subject name.")
    day = parse_date(str(raw["date"]))
    chapters: list[Chapter] = []
    for item in raw.get("chapters", []) or []:
        if isinstance(item, str):
            chapters.append(Chapter(name=item))
        else:
            chapters.append(
                Chapter(
                    name=str(item["name"]),
                    weight=float(item.get("weight", 1.0)),
                    weak=bool(item.get("weak", False)),
                )
            )
    return Exam(subject=subject, day=day, chapters=chapters)


def _sorted_chapters(exam: Exam) -> list[Chapter]:
    """Weak chapters first, then heavier chapters first."""
    return sorted(exam.chapters, key=lambda c: (not c.weak, -c.weight, c.name))


def _chapter_slots(exam: Exam, n_days: int) -> list[list[Chapter]]:
    """Split chapters across n_days, weak/heavy chapters earliest.

    Returns one list per day. If there are no chapters, returns empty lists
    and the caller falls back to generic steps.
    """
    chapters = _sorted_chapters(exam)
    if not chapters or n_days <= 0:
        return [[] for _ in range(max(n_days, 0))]
    slots: list[list[Chapter]] = [[] for _ in range(n_days)]
    # Round-robin by weight order keeps heavy chapters spread, not stacked.
    for i, ch in enumerate(chapters):
        slots[i % n_days].append(ch)
    # Weak chapters must land in the first half; pull them forward.
    first_half = max(1, n_days // 2)
    for day_idx in range(first_half, n_days):
        moved = [c for c in slots[day_idx] if c.weak]
        for ch in moved:
            slots[day_idx].remove(ch)
            slots[0].append(ch)
    return slots


def _names(chapters: list[Chapter]) -> str:
    return ", ".join(c.name for c in chapters)


def gap_steps(exam: Exam, free: list[date]) -> list[str]:
    """Day-by-day steps for the free days before ``exam``."""
    n = len(free)
    subject = exam.subject
    if n == 0:
        return [
            f"No free day before {subject}. Revise it before the exams start "
            f"(see lock-in list) and only glance at formula sheets the night before."
        ]
    if n == 1:
        slots = _chapter_slots(exam, 1)
        focus = _names(slots[0]) if slots and slots[0] else "weak chapters and formula sheets"
        return [
            f"{free[0].isoformat()}: Light day only — {focus}. "
            f"No new chapters. Sleep early; {subject} is tomorrow."
        ]
    if n <= 3:
        revision_idx = [i for i in range(n) if i != n - 1]
        slots = _chapter_slots(exam, len(revision_idx))
        slot_by_idx = dict(zip(revision_idx, slots))
        steps = []
        for i, day in enumerate(free):
            if i == n - 1:
                steps.append(
                    f"{day.isoformat()}: Timed mock / previous-year paper for {subject}, "
                    f"then fix mistakes. Light evening, sleep early."
                )
            else:
                day_chapters = slot_by_idx.get(i, [])
                focus = _names(day_chapters) if day_chapters else f"{subject} weak chapters"
                steps.append(f"{day.isoformat()}: {focus} (weak chapters first).")
        return steps
    if n <= 6:
        revision_idx = [i for i in range(n) if i not in (n - 1, n - 2)]
        slots = _chapter_slots(exam, len(revision_idx))
        slot_by_idx = dict(zip(revision_idx, slots))
        steps = []
        for i, day in enumerate(free):
            if i == n - 1:
                steps.append(
                    f"{day.isoformat()}: Error correction + formula/important-points sheets "
                    f"for {subject}. Light evening, sleep early."
                )
            elif i == n - 2:
                steps.append(
                    f"{day.isoformat()}: Full timed mock for {subject} in exam conditions, "
                    f"then mark it honestly."
                )
            else:
                day_chapters = slot_by_idx.get(i, [])
                focus = _names(day_chapters) if day_chapters else f"{subject} revision"
                steps.append(f"{day.isoformat()}: {focus}.")
        return steps
    # 7+ days: full cycle with a rest day and two mocks.
    mock_idx = {n - 1, n - 2, n // 2}
    revision_idx = [i for i in range(n) if i not in mock_idx]
    slots = _chapter_slots(exam, len(revision_idx))
    slot_by_idx = dict(zip(revision_idx, slots))
    steps = []
    for i, day in enumerate(free):
        if i == n - 1:
            steps.append(
                f"{day.isoformat()}: Light revision only for {subject} — "
                f"formula sheets, diagrams, key dates. Sleep early."
            )
        elif i == n - 2:
            steps.append(
                f"{day.isoformat()}: Second timed mock for {subject} + fix every mistake."
            )
        elif i == n // 2:
            steps.append(
                f"{day.isoformat()}: Half rest day. One timed mock for {subject} "
                f"in the morning, then rest — a {n}-day gap burns out without a break."
            )
        else:
            day_chapters = slot_by_idx.get(i, [])
            focus = _names(day_chapters) if day_chapters else f"{subject} revision"
            steps.append(f"{day.isoformat()}: {focus}.")
    return steps


def build_plan(exams: list[Exam], start: date) -> Plan:
    """Build the full plan from unsorted exams."""
    if not exams:
        raise ValueError("No exams given. Add at least one subject with a date.")
    ordered = sorted(exams, key=lambda e: (e.day, e.subject))
    # Duplicate subject on different dates is almost certainly a typo.
    seen: dict[str, date] = {}
    for exam in ordered:
        if exam.subject in seen and seen[exam.subject] != exam.day:
            raise ValueError(
                f"{exam.subject!r} appears on two different dates "
                f"({seen[exam.subject].isoformat()} and {exam.day.isoformat()}). "
                f"Keep one date per subject."
            )
        seen[exam.subject] = exam.day
    # Same subject + same date twice: keep one.
    deduped: list[Exam] = []
    for exam in ordered:
        if deduped and deduped[-1].subject == exam.subject and deduped[-1].day == exam.day:
            continue
        deduped.append(exam)

    gaps: list[GapPlan] = []
    lock_ins: list[Exam] = []
    for idx, exam in enumerate(deduped):
        if idx == 0:
            # Free days before the first paper, counted from the planning start.
            # The first subject is always a lock-in: there is no "during exams"
            # time before it by definition.
            free = [start + timedelta(days=i) for i in range(days_until(exam.day, start))]
            # Cap the printed run-up list: steps are generated from the tail.
            lock = True
            steps = _first_exam_steps(exam, free)
            gaps.append(GapPlan(exam=exam, free=free, lock_in=lock, steps=steps))
            lock_ins.append(exam)
        else:
            prev = deduped[idx - 1]
            free = free_day_dates(prev.day, exam.day)
            lock = len(free) <= 1
            if lock:
                lock_ins.append(exam)
            gaps.append(
                GapPlan(exam=exam, free=free, lock_in=lock, steps=gap_steps(exam, free))
            )

    run_up = _run_up_steps(deduped, start)
    return Plan(exams=deduped, start=start, gaps=gaps, lock_ins=lock_ins, run_up=run_up)


def _first_exam_steps(exam: Exam, free: list[date]) -> list[str]:
    """Steps for the first paper: finish it before exam week."""
    if not free:
        return [
            f"{exam.subject} is on {exam.day.isoformat()} and there is no run-up time left. "
            f"Only light revision now — formula sheets and sleep."
        ]
    if len(free) <= 3:
        return [
            f"Only {len(free)} day(s) before {exam.subject}. "
            f"Revise weak chapters and formula sheets only; no new chapters."
        ]
    return [
        f"Finish {exam.subject} in the run-up (see spaced touches above). "
        f"Keep the last 2 days before {exam.day.isoformat()} for a timed mock, "
        f"error correction, and light revision."
    ]


def _run_up_steps(exams: list[Exam], start: date) -> list[str]:
    """Spaced touches for lock-in subjects before the first exam.

    Simple, honest rule: every lock-in subject gets touched at least twice in
    the run-up — once early, once in the final week — so nothing is left to
    the exam week. Subjects with normal gaps get one early touch each.
    """
    first_day = exams[0].day
    total = days_until(first_day, start)
    if total <= 0:
        return ["Exams have started (or start today). Follow the per-gap plan below."]
    steps: list[str] = []
    # Recompute lock-ins the same way build_plan does.
    lock_subjects: list[Exam] = [exams[0]]
    for idx in range(1, len(exams)):
        if free_days(exams[idx - 1].day, exams[idx].day) <= 1:
            lock_subjects.append(exams[idx])
    others = [e for e in exams if e not in lock_subjects]
    if total >= 14:
        mid = start + timedelta(days=total // 2)
        final_week = first_day - timedelta(days=7)
        for exam in lock_subjects:
            steps.append(
                f"By {mid.isoformat()}: finish first full revision of {exam.subject} "
                f"(lock-in — no time during exams)."
            )
            steps.append(
                f"From {final_week.isoformat()}: second touch of {exam.subject} — "
                f"weak chapters + one timed mock."
            )
        for exam in others:
            steps.append(
                f"By {mid.isoformat()}: first revision of {exam.subject} "
                f"(it has a proper gap during exams, so one early touch is enough)."
            )
    else:
        for exam in lock_subjects:
            steps.append(
                f"Now: {exam.subject} is a lock-in subject with only {total} day(s) left. "
                f"Revise weak chapters first, then one timed mock."
            )
        for exam in others:
            steps.append(
                f"Now: quick touch of {exam.subject} weak chapters; "
                f"its exam gap will carry the main revision."
            )
    steps.append(
        "Practical exams / project work (CBSE: 1 Jan–13 Feb for regular schools) "
        "eat revision time — keep those days light and do not count them as full study days."
    )
    return steps
