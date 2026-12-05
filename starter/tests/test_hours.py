import unittest
from datetime import datetime, timezone

from support.hours import add_working_minutes, is_working, working_minutes_between

UTC = timezone.utc


class HoursTest(unittest.TestCase):
    def test_working_hours_follow_shop_time(self):
        # 03:00 UTC: во Владивостоке (UTC+10) час дня, в Москве (UTC+3) шесть утра
        moment = datetime(2026, 11, 25, 3, 0, tzinfo=UTC)
        self.assertTrue(is_working(moment, 10))
        self.assertFalse(is_working(moment, 3))

    def test_weekend_is_not_working(self):
        saturday = datetime(2026, 11, 28, 9, 0, tzinfo=UTC)
        self.assertFalse(is_working(saturday, 3))

    def test_minutes_skip_the_night(self):
        # 17:30 по Москве + 60 рабочих минут = 09:30 следующего дня
        start = datetime(2026, 11, 25, 14, 30, tzinfo=UTC)
        self.assertEqual(add_working_minutes(start, 60, 3), datetime(2026, 11, 26, 6, 30, tzinfo=UTC))

    def test_minutes_between(self):
        start = datetime(2026, 11, 25, 14, 30, tzinfo=UTC)
        end = datetime(2026, 11, 26, 6, 30, tzinfo=UTC)
        self.assertEqual(working_minutes_between(start, end, 3), 60)
