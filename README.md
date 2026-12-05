# exam-gap-planner

**Your board-exam datesheet, turned into a day-by-day revision plan.**

You get the datesheet PDF. Maths is on Day 2. Science has a 4-day gap.
English has 3. One subject has almost no gap at all. A generic "study 8
hours daily" timetable does not fit this — a 2-day gap and a 5-day gap
cannot be used in the same way.

This small tool takes *your* subjects and *your* exam dates and tells you:

- **Lock-in subjects** — subjects with 0–1 free days before them that you
  must finish *before* the exams start (Maths on Day 2 is the classic trap).
- **Spaced touches** — what to revise in the weeks before the first paper,
  so nothing is left to exam week.
- **Day-by-day gap plans** — what to do on each free day between papers,
  scaled to the gap: light days for short gaps, timed mocks and error
  correction for longer ones, a rest day for very long gaps.
- A **calendar file (.ics)** you can import into your phone.

It works fully offline. No account, no internet, no app to install beyond
Python. Your dates stay on your own computer.

## The problem, in real life

CBSE released the 2027 datesheet on 6 November 2026, with the first paper
on **16 February 2027**. Class 10 students face Maths on 17 February —
Day 2 — which means Maths must be finished before the exams even begin.
Science follows on 22 February (4 free days), English on 26 February
(3 free days), Hindi on 3 March, Social Science on 8 March. Class 12
Science opens with Physics on Day 1 itself.

Advice articles give everyone the same plan. This tool builds the plan
from your actual subjects, your actual gaps, and — if you tell it — your
weak chapters.

## Quick start

You need Python 3.10 or newer. Nothing else to install.

```bash
# See the built-in presets
python -m examgap presets

# Plan for CBSE Class 10 (main subjects)
python -m examgap plan --preset cbse10

# Save it as a printable page + a phone calendar
python -m examgap plan --preset cbse10 --format md --out plan.md --ics plan.ics
```

### Your own subjects (any board, any subjects)

Make a small file like `my-exams.csv`:

```csv
subject,date
Mathematics,2027-02-17
Science,2027-02-22
English,2027-02-26
```

Then run:

```bash
python -m examgap plan --file my-exams.csv
```

Dates can be written as `2027-02-17`, `17/02/2027`, or `17 Feb 2027`.

### Add your weak chapters (optional, recommended)

Use JSON to tell the tool which chapters worry you. Weak chapters are
scheduled first, and no chapter is ever dropped:

```json
{
  "exams": [
    {
      "subject": "Science",
      "date": "2027-02-22",
      "chapters": [
        {"name": "Light — Reflection and Refraction", "weak": true, "weight": 2},
        {"name": "Electricity", "weight": 2},
        {"name": "Life Processes", "weight": 1}
      ]
    }
  ]
}
```

See `examples/my-exams.json` for a full worked example.

## Example output

Real output of `python -m examgap plan --preset cbse10 --start 2026-12-05`:

```text
Exam-gap revision plan (from 2026-12-05)
First paper: Mathematics on 2027-02-17 (74 days away)

Lock-in subjects — finish these BEFORE the exams start:
  - Mathematics (2027-02-17)

Before the exams (spaced touches):
  - By 2027-01-11: finish first full revision of Mathematics (lock-in — no time during exams).
  - From 2027-02-10: second touch of Mathematics — weak chapters + one timed mock.
  - By 2027-01-11: first revision of Science (it has a proper gap during exams, so one early touch is enough).
  - By 2027-01-11: first revision of English (it has a proper gap during exams, so one early touch is enough).
  - By 2027-01-11: first revision of Hindi (it has a proper gap during exams, so one early touch is enough).
  - By 2027-01-11: first revision of Social Science (it has a proper gap during exams, so one early touch is enough).
  - Practical exams / project work (CBSE: 1 Jan–13 Feb for regular schools) eat revision time — keep those days light and do not count them as full study days.

Day by day during the exams:

Mathematics — 2027-02-17 (74 run-up day(s) before it)
  Finish Mathematics in the run-up (see spaced touches above). Keep the last 2 days before 2027-02-17 for a timed mock, error correction, and light revision.
  2027-02-17: EXAM — Mathematics. Light morning review only.

Science — 2027-02-22 (4 free day(s) before it)
  2027-02-18: Science revision.
  2027-02-19: Science revision.
  2027-02-20: Full timed mock for Science in exam conditions, then mark it honestly.
  2027-02-21: Error correction + formula/important-points sheets for Science. Light evening, sleep early.
  2027-02-22: EXAM — Science. Light morning review only.

English — 2027-02-26 (3 free day(s) before it)
  2027-02-23: English weak chapters (weak chapters first).
  2027-02-24: English weak chapters (weak chapters first).
  2027-02-25: Timed mock / previous-year paper for English, then fix mistakes. Light evening, sleep early.
  2027-02-26: EXAM — English. Light morning review only.

Hindi — 2027-03-03 (4 free day(s) before it)
  2027-02-27: Hindi revision.
  2027-02-28: Hindi revision.
  2027-03-01: Full timed mock for Hindi in exam conditions, then mark it honestly.
  2027-03-02: Error correction + formula/important-points sheets for Hindi. Light evening, sleep early.
  2027-03-03: EXAM — Hindi. Light morning review only.

Social Science — 2027-03-08 (4 free day(s) before it)
  2027-03-04: Social Science revision.
  2027-03-05: Social Science revision.
  2027-03-06: Full timed mock for Social Science in exam conditions, then mark it honestly.
  2027-03-07: Error correction + formula/important-points sheets for Social Science. Light evening, sleep early.
  2027-03-08: EXAM — Social Science. Light morning review only.

Golden rules: sleep beats one extra chapter. Last 24 hours = light revision only.
```

## How the plan works

- **Free days** are the full days strictly between two papers. Maths
  17 Feb → Science 22 Feb = 4 free days (18, 19, 20, 21), not 5.
- **0 free days:** no revision during exams. Lock-in only.
- **1 free day:** light revision only. No new chapters. Sleep early.
- **2–3 free days:** weak chapters first, then one timed mock.
- **4–6 free days:** chapter revision, full timed mock, error correction.
- **7+ free days:** full cycle with two mocks and a half rest day in the
  middle — long gaps burn students out without a break.
- **Before the exams:** lock-in subjects get two spaced touches (finish
  early + final-week mock); other subjects get one early touch.

## Presets

| Preset | Subjects |
|---|---|
| `cbse10` | CBSE Class 10: Maths, Science, English, Hindi, Social Science |
| `cbse12-science` | CBSE Class 12 Science + CS: Physics, Chemistry, English, Maths, CS |
| `cbse12-biology` | CBSE Class 12 PCB: Physics, Chemistry, English, Biology |
| `cbse12-commerce` | CBSE Class 12 Commerce: Accountancy, English, Maths, Economics, Business Studies |

**Important:** preset dates are a starting point only. News reports of the
CBSE 2027 sheet differ by a day on some subjects, and boards revise
datesheets. Always check your dates against the official PDF at
cbse.gov.in and fix any difference with `--file`.

## Honest limitations

- Presets cover main subjects only. Optional subjects (Painting, IT,
  regional languages, etc.) need `--file` with your own dates.
- The tool does not read the datesheet PDF for you — you type dates once,
  or start from a preset and correct it.
- It does not know your school's pre-boards, practical dates, or JEE/NEET
  schedule. Add those days as rest days yourself.
- A plan cannot make you study. Sleep beats one extra chapter, always.

## Tests

```bash
python -m unittest discover -s tests
```

28 tests cover date parsing, gap maths (including the off-by-one traps),
lock-in detection, chapter scheduling (no chapter is ever lost to a mock
day), and the CLI.

## Licence

MIT — see `LICENSE`. Copyright (c) 2026 Shouvik Maji.
