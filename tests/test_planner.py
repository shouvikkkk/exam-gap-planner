import unittest
from datetime import date

from examgap.planner import build_plan, exam_from_dict


def plan_for(raw, start=date(2026, 12, 5)):
    return build_plan([exam_from_dict(r) for r in raw], start)


class TestLockIns(unittest.TestCase):
    def test_first_subject_is_always_lock_in(self):
        plan = plan_for(
            [
                {"subject": "Maths", "date": "2027-02-17"},
                {"subject": "Science", "date": "2027-02-22"},
            ]
        )
        self.assertIn("Maths", [e.subject for e in plan.lock_ins])

    def test_zero_and_one_day_gaps_are_lock_ins(self):
        plan = plan_for(
            [
                {"subject": "Physics", "date": "2027-02-16"},
                {"subject": "NextDay", "date": "2027-02-17"},  # 0 free days
                {"subject": "OneGap", "date": "2027-02-19"},  # 1 free day
                {"subject": "Roomy", "date": "2027-02-27"},  # 7 free days
            ]
        )
        names = [e.subject for e in plan.lock_ins]
        self.assertIn("NextDay", names)
        self.assertIn("OneGap", names)
        self.assertNotIn("Roomy", names)

    def test_two_day_gap_is_not_lock_in(self):
        plan = plan_for(
            [
                {"subject": "A", "date": "2027-02-16"},
                {"subject": "B", "date": "2027-02-19"},  # 2 free days
            ]
        )
        self.assertNotIn("B", [e.subject for e in plan.lock_ins])


class TestSortingAndDedupe(unittest.TestCase):
    def test_unsorted_input_is_sorted(self):
        plan = plan_for(
            [
                {"subject": "Science", "date": "2027-02-22"},
                {"subject": "Maths", "date": "2027-02-17"},
            ]
        )
        self.assertEqual([e.subject for e in plan.exams], ["Maths", "Science"])

    def test_same_subject_two_dates_rejected(self):
        with self.assertRaises(ValueError):
            plan_for(
                [
                    {"subject": "Maths", "date": "2027-02-17"},
                    {"subject": "Maths", "date": "2027-02-18"},
                ]
            )

    def test_exact_duplicate_kept_once(self):
        plan = plan_for(
            [
                {"subject": "Maths", "date": "2027-02-17"},
                {"subject": "Maths", "date": "2027-02-17"},
            ]
        )
        self.assertEqual(len(plan.exams), 1)

    def test_empty_rejected(self):
        with self.assertRaises(ValueError):
            build_plan([], date(2026, 12, 5))


class TestGapSteps(unittest.TestCase):
    def test_one_day_gap_is_light_only(self):
        plan = plan_for(
            [
                {"subject": "A", "date": "2027-02-16"},
                {"subject": "B", "date": "2027-02-18"},
            ]
        )
        steps = plan.gaps[1].steps
        self.assertEqual(len(steps), 1)
        self.assertIn("Light day only", steps[0])
        self.assertIn("No new chapters", steps[0])

    def test_four_day_gap_ends_with_mock_then_correction(self):
        plan = plan_for(
            [
                {"subject": "Maths", "date": "2027-02-17"},
                {"subject": "Science", "date": "2027-02-22"},
            ]
        )
        steps = plan.gaps[1].steps
        self.assertEqual(len(steps), 4)
        self.assertIn("mock", steps[-2].lower())
        self.assertIn("Error correction", steps[-1])

    def test_long_gap_has_rest_day(self):
        plan = plan_for(
            [
                {"subject": "Maths", "date": "2027-03-09"},
                {"subject": "CS", "date": "2027-03-31"},
            ]
        )
        steps = plan.gaps[1].steps
        self.assertEqual(len(steps), 21)
        self.assertTrue(any("rest" in s.lower() for s in steps))

    def test_no_chapter_is_lost_to_mock_days(self):
        # Regression: chapters assigned to mock days used to vanish.
        plan = plan_for(
            [
                {"subject": "A", "date": "2027-02-16"},
                {
                    "subject": "Science",
                    "date": "2027-02-22",
                    "chapters": [
                        {"name": "Light", "weak": True},
                        {"name": "Electricity"},
                        {"name": "Life Processes"},
                        {"name": "Chemical Reactions"},
                    ],
                },
            ]
        )
        joined = " ".join(plan.gaps[1].steps)
        for name in ["Light", "Electricity", "Life Processes", "Chemical Reactions"]:
            self.assertIn(name, joined)

    def test_weak_chapters_come_first(self):
        plan = plan_for(
            [
                {"subject": "A", "date": "2027-02-16"},
                {
                    "subject": "Science",
                    "date": "2027-02-22",
                    "chapters": [
                        {"name": "Easy Chapter", "weight": 1},
                        {"name": "Hard Chapter", "weight": 1, "weak": True},
                    ],
                },
            ]
        )
        first_step = plan.gaps[1].steps[0]
        self.assertIn("Hard Chapter", first_step)


class TestRunUp(unittest.TestCase):
    def test_lock_ins_get_two_touches_with_long_run_up(self):
        plan = plan_for(
            [
                {"subject": "Physics", "date": "2027-02-16"},
                {"subject": "Chemistry", "date": "2027-02-27"},
            ],
            start=date(2026, 12, 5),
        )
        physics_steps = [s for s in plan.run_up if "Physics" in s]
        self.assertEqual(len(physics_steps), 2)

    def test_exams_started_message(self):
        plan = plan_for(
            [{"subject": "Physics", "date": "2027-02-16"}],
            start=date(2027, 2, 16),
        )
        self.assertIn("Exams have started", plan.run_up[0])


if __name__ == "__main__":
    unittest.main()
