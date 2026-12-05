"""Приёмочные тесты срока решения: запускаются проверкой handoff.py из корня проекта."""
import unittest
from datetime import datetime, timezone

from support.sla import first_response_deadline, resolution_deadline

UTC = timezone.utc
STANDARD = {"plan": "standard", "utc_offset": 3}
PREMIUM = {"plan": "premium", "utc_offset": 3}
MONDAY_10 = datetime(2026, 11, 23, 7, 0, tzinfo=UTC)   # понедельник, 10:00 в Москве


def at(day, hour, minute=0):
    return datetime(2026, 11, day, hour, minute, tzinfo=UTC)


class ResolutionTest(unittest.TestCase):
    def test_standard_without_pauses(self):
        self.assertEqual(resolution_deadline({"created_at": MONDAY_10}, STANDARD), at(24, 14))

    def test_premium_without_pauses(self):
        self.assertEqual(resolution_deadline({"created_at": MONDAY_10}, PREMIUM), at(23, 15))

    def test_pause_inside_working_day(self):
        ticket = {"created_at": MONDAY_10, "pauses": [(at(23, 9), at(23, 10))]}
        self.assertEqual(resolution_deadline(ticket, PREMIUM), at(24, 7))

    def test_night_inside_pause_is_not_counted_twice(self):
        ticket = {"created_at": MONDAY_10, "pauses": [(at(23, 14), at(24, 7))]}
        self.assertEqual(resolution_deadline(ticket, PREMIUM), at(24, 8))

    def test_two_pauses_add_up(self):
        ticket = {"created_at": MONDAY_10, "pauses": [(at(23, 8), at(23, 8, 30)), (at(23, 10), at(23, 10, 30))]}
        self.assertEqual(resolution_deadline(ticket, PREMIUM), at(24, 7))

    def test_empty_pauses(self):
        self.assertEqual(resolution_deadline({"created_at": MONDAY_10, "pauses": []}, STANDARD), at(24, 14))

    def test_first_response_is_untouched(self):
        self.assertEqual(first_response_deadline({"created_at": MONDAY_10}, STANDARD), at(23, 11))
