import json
import tempfile
import unittest
from pathlib import Path

from examgap.cli import main


class TestCli(unittest.TestCase):
    def test_preset_plan_runs(self):
        rc = main(["plan", "--preset", "cbse10", "--start", "2026-12-05"])
        self.assertEqual(rc, 0)

    def test_json_output_is_valid(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "plan.json"
            rc = main(
                [
                    "plan",
                    "--preset",
                    "cbse10",
                    "--start",
                    "2026-12-05",
                    "--format",
                    "json",
                    "--out",
                    str(out),
                ]
            )
            self.assertEqual(rc, 0)
            data = json.loads(out.read_text(encoding="utf-8"))
            subjects = [e["subject"] for e in data["exams"]]
            self.assertEqual(subjects[0], "Mathematics")
            science = [e for e in data["exams"] if e["subject"] == "Science"][0]
            self.assertEqual(len(science["free_days"]), 4)

    def test_csv_file_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "exams.csv"
            csv_path.write_text(
                "subject,date\nMaths,2027-02-17\nScience,2027-02-22\n",
                encoding="utf-8",
            )
            out = Path(tmp) / "plan.md"
            rc = main(
                ["plan", "--file", str(csv_path), "--format", "md", "--out", str(out)]
            )
            self.assertEqual(rc, 0)
            self.assertIn("Science", out.read_text(encoding="utf-8"))

    def test_ics_written(self):
        with tempfile.TemporaryDirectory() as tmp:
            ics = Path(tmp) / "plan.ics"
            rc = main(
                ["plan", "--preset", "cbse10", "--start", "2026-12-05", "--ics", str(ics)]
            )
            self.assertEqual(rc, 0)
            text = ics.read_text(encoding="utf-8")
            self.assertIn("BEGIN:VCALENDAR", text)
            self.assertIn("EXAM — Mathematics", text)

    def test_bad_file_returns_2(self):
        rc = main(["plan", "--file", "/nonexistent/exams.json"])
        self.assertEqual(rc, 2)


if __name__ == "__main__":
    unittest.main()
