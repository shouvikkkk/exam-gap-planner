"""Command-line interface.

Examples:
    python -m examgap plan --preset cbse10
    python -m examgap plan --file my-exams.json --format md --ics plan.ics
    python -m examgap presets
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import date
from pathlib import Path

from . import __version__
from .dates import parse_date
from .planner import build_plan, exam_from_dict
from .presets import PRESET_DESCRIPTIONS, PRESETS
from .render import render_ics, render_json, render_markdown, render_text

PRESET_WARNING = (
    "Note: preset dates are a starting point only. Check them against the "
    "official datesheet at cbse.gov.in and fix any difference with --file."
)


def _load_file(path: str) -> list[dict]:
    """Load exams from a .json or .csv file."""
    p = Path(path)
    if not p.exists():
        raise SystemExit(f"File not found: {path}")
    if p.suffix.lower() == ".csv":
        rows: list[dict] = []
        with p.open(newline="", encoding="utf-8-sig") as fh:
            reader = csv.DictReader(fh)
            if reader.fieldnames is None:
                raise SystemExit("CSV file is empty. Expected header: subject,date")
            fields = {f.strip().lower(): f for f in reader.fieldnames if f}
            if "subject" not in fields or "date" not in fields:
                raise SystemExit(
                    "CSV needs columns named subject and date, e.g.\n"
                    "subject,date\nMathematics,2027-02-17"
                )
            for row in reader:
                subject = (row[fields["subject"]] or "").strip()
                when = (row[fields["date"]] or "").strip()
                if not subject and not when:
                    continue
                rows.append({"subject": subject, "date": when})
        return rows
    data = json.loads(p.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        exams = data.get("exams")
        if not isinstance(exams, list):
            raise SystemExit('JSON must be a list of exams or {"exams": [...]}.')
        return exams
    if isinstance(data, list):
        return data
    raise SystemExit("JSON must be a list of exams or {\"exams\": [...]}.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="exam-gap-planner",
        description="Turn your board-exam datesheet into a day-by-day revision plan.",
    )
    parser.add_argument("--version", action="version", version=f"exam-gap-planner {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    plan_p = sub.add_parser("plan", help="Build a revision plan")
    src = plan_p.add_mutually_exclusive_group(required=True)
    src.add_argument("--preset", choices=sorted(PRESETS), help="Built-in datesheet preset")
    src.add_argument("--file", help="Your exams as .json or .csv (subject,date)")
    plan_p.add_argument("--start", help="Planning start date YYYY-MM-DD (default: today)")
    plan_p.add_argument("--format", choices=["text", "md", "json"], default="text")
    plan_p.add_argument("--ics", help="Also write an .ics calendar file to this path")
    plan_p.add_argument("--out", help="Write the plan to this file instead of printing")

    sub.add_parser("presets", help="List built-in presets")

    args = parser.parse_args(argv)

    if args.command == "presets":
        for name in sorted(PRESETS):
            print(f"{name}: {PRESET_DESCRIPTIONS[name]}")
        print()
        print(PRESET_WARNING)
        return 0

    if args.preset:
        raw = PRESETS[args.preset]
        print(PRESET_WARNING, file=sys.stderr)
    else:
        try:
            raw = _load_file(args.file)
        except SystemExit as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 2

    try:
        exams = [exam_from_dict(item) for item in raw]
        start = parse_date(args.start) if args.start else date.today()
        plan = build_plan(exams, start)
    except (ValueError, KeyError, TypeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.format == "md":
        output = render_markdown(plan)
    elif args.format == "json":
        output = render_json(plan)
    else:
        output = render_text(plan)

    if args.out:
        Path(args.out).write_text(output, encoding="utf-8")
        print(f"Wrote plan to {args.out}", file=sys.stderr)
    else:
        print(output, end="")

    if args.ics:
        Path(args.ics).write_text(render_ics(plan), encoding="utf-8")
        print(f"Wrote calendar to {args.ics}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
