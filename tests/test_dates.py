import unittest
from datetime import date

from examgap.dates import days_until, free_day_dates, free_days, parse_date


class TestParseDate(unittest.TestCase):
    def test_iso(self):
        self.assertEqual(parse_date("2027-02-17"), date(2027, 2, 17))

    def test_indian_formats(self):
        self.assertEqual(parse_date("17/02/2027"), date(2027, 2, 17))
        self.assertEqual(parse_date("17-02-2027"), date(2027, 2, 17))
        self.assertEqual(parse_date("17 Feb 2027"), date(2027, 2, 17))

    def test_bad_date_raises(self):
        with self.assertRaises(ValueError):
            parse_date("next Monday")


class TestFreeDays(unittest.TestCase):
    def test_classic_gap(self):
        # Maths 17 Feb -> Science 22 Feb = 18,19,20,21 = 4 free days.
        self.assertEqual(free_days(date(2027, 2, 17), date(2027, 2, 22)), 4)

    def test_next_day_is_zero(self):
        self.assertEqual(free_days(date(2027, 2, 16), date(2027, 2, 17)), 0)

    def test_same_day_is_zero(self):
        self.assertEqual(free_days(date(2027, 2, 16), date(2027, 2, 16)), 0)

    def test_free_day_dates(self):
        self.assertEqual(
            free_day_dates(date(2027, 2, 17), date(2027, 2, 22)),
            [date(2027, 2, 18), date(2027, 2, 19), date(2027, 2, 20), date(2027, 2, 21)],
        )

    def test_long_gap(self):
        # 9 Mar -> 31 Mar = 21 free days (the PCM Maths->CS case).
        self.assertEqual(free_days(date(2027, 3, 9), date(2027, 3, 31)), 21)

    def test_days_until_past_is_zero(self):
        self.assertEqual(days_until(date(2027, 1, 1), date(2027, 2, 1)), 0)


if __name__ == "__main__":
    unittest.main()
