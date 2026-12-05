"""Built-in exam-date presets.

IMPORTANT: these dates are a starting point, not the truth. News reports of
the CBSE 2027 datesheet disagree by a day on some subjects, and CBSE can
revise the sheet. Always check your dates against the official PDF at
cbse.gov.in and edit them with --file if yours differ. The planner prints
this warning every time a preset is used.
"""

from __future__ import annotations

# CBSE Class 10, main subjects, 2027 (datesheet released 6 Nov 2026).
# Maths 17 Feb, Science 22 Feb, English 26 Feb, Hindi 3 Mar, Social Science 8 Mar.
CBSE10_2027 = [
    {"subject": "Mathematics", "date": "2027-02-17"},
    {"subject": "Science", "date": "2027-02-22"},
    {"subject": "English", "date": "2027-02-26"},
    {"subject": "Hindi", "date": "2027-03-03"},
    {"subject": "Social Science", "date": "2027-03-08"},
]

# CBSE Class 12 Science (PCM + English + CS), 2027.
CBSE12_SCIENCE_2027 = [
    {"subject": "Physics", "date": "2027-02-16"},
    {"subject": "Chemistry", "date": "2027-02-27"},
    {"subject": "English", "date": "2027-03-05"},
    {"subject": "Mathematics", "date": "2027-03-09"},
    {"subject": "Computer Science", "date": "2027-03-31"},
]

# CBSE Class 12 Science with Biology instead of CS (PCB + English).
CBSE12_BIOLOGY_2027 = [
    {"subject": "Physics", "date": "2027-02-16"},
    {"subject": "Chemistry", "date": "2027-02-27"},
    {"subject": "English", "date": "2027-03-05"},
    {"subject": "Biology", "date": "2027-03-25"},
]

# CBSE Class 12 Commerce (Accountancy, Business Studies, Economics, English, Maths).
CBSE12_COMMERCE_2027 = [
    {"subject": "Accountancy", "date": "2027-02-23"},
    {"subject": "English", "date": "2027-03-05"},
    {"subject": "Mathematics", "date": "2027-03-09"},
    {"subject": "Economics", "date": "2027-03-16"},
    {"subject": "Business Studies", "date": "2027-04-01"},
]

PRESETS: dict[str, list[dict]] = {
    "cbse10": CBSE10_2027,
    "cbse12-science": CBSE12_SCIENCE_2027,
    "cbse12-biology": CBSE12_BIOLOGY_2027,
    "cbse12-commerce": CBSE12_COMMERCE_2027,
}

PRESET_DESCRIPTIONS: dict[str, str] = {
    "cbse10": "CBSE Class 10 main subjects (Maths, Science, English, Hindi, Social Science)",
    "cbse12-science": "CBSE Class 12 Science with Computer Science (Physics, Chemistry, English, Maths, CS)",
    "cbse12-biology": "CBSE Class 12 Science with Biology (Physics, Chemistry, English, Biology)",
    "cbse12-commerce": "CBSE Class 12 Commerce (Accountancy, English, Maths, Economics, Business Studies)",
}
