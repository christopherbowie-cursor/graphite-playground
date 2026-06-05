import unittest
from datetime import datetime, timedelta
from utils import truncate, parse_relative_date, validate_filters, format_duration


class TestTruncate(unittest.TestCase):
    def test_label_repro_marker(self):
        self.assertTrue(truncate("label-repro-tests-only", 50).startswith("label-repro"))

    def test_short_string(self):
        self.assertEqual(truncate("hello", 10), "hello")

    def test_exact_length(self):
        self.assertEqual(truncate("hello", 5), "hello")

    def test_long_string(self):
        result = truncate("hello world this is long", 10)
        self.assertEqual(result, "hello w...")
        self.assertEqual(len(result), 10)


class TestParseRelativeDate(unittest.TestCase):
    def test_today(self):
        result = parse_relative_date("today")
        self.assertEqual(result.date(), datetime.now().date())

    def test_yesterday(self):
        result = parse_relative_date("yesterday")
        expected = (datetime.now() - timedelta(days=1)).date()
        self.assertEqual(result.date(), expected)

    def test_days_ago(self):
        result = parse_relative_date("3 days ago")
        expected = (datetime.now() - timedelta(days=3)).date()
        self.assertEqual(result.date(), expected)

    def test_absolute_date(self):
        result = parse_relative_date("2025-01-15")
        self.assertEqual(result.year, 2025)
        self.assertEqual(result.month, 1)
        self.assertEqual(result.day, 15)

    def test_invalid_date(self):
        with self.assertRaises(ValueError):
            parse_relative_date("not a date")


class TestValidateFilters(unittest.TestCase):
    def test_valid_filters(self):
        errors = validate_filters({"state": "todo", "priority": "high"})
        self.assertEqual(errors, [])

    def test_invalid_priority(self):
        errors = validate_filters({"priority": "super_high"})
        self.assertEqual(len(errors), 1)

    def test_invalid_state(self):
        errors = validate_filters({"state": "deleted"})
        self.assertEqual(len(errors), 1)

    def test_empty_filters(self):
        errors = validate_filters({})
        self.assertEqual(errors, [])


class TestFormatDuration(unittest.TestCase):
    def test_minutes(self):
        start = datetime.now() - timedelta(minutes=30)
        result = format_duration(start)
        self.assertIn("m", result)

    def test_hours(self):
        start = datetime.now() - timedelta(hours=3, minutes=15)
        result = format_duration(start)
        self.assertIn("h", result)

    def test_days(self):
        start = datetime.now() - timedelta(days=5, hours=2)
        result = format_duration(start)
        self.assertIn("d", result)


if __name__ == "__main__":
    unittest.main()
