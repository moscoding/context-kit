import unittest
from datetime import datetime, timezone

from support.sla import first_response_deadline, is_breached

UTC = timezone.utc
STANDARD = {"plan": "standard", "utc_offset": 3}
PREMIUM = {"plan": "premium", "utc_offset": 7}


class SlaTest(unittest.TestCase):
    def test_standard_plan_gets_four_working_hours(self):
        ticket = {"created_at": datetime(2026, 11, 25, 7, 0, tzinfo=UTC)}   # 10:00 в Москве
        self.assertEqual(first_response_deadline(ticket, STANDARD), datetime(2026, 11, 25, 11, 0, tzinfo=UTC))

    def test_premium_plan_gets_one_hour(self):
        ticket = {"created_at": datetime(2026, 11, 25, 3, 0, tzinfo=UTC)}   # 10:00 в Новосибирске
        self.assertEqual(first_response_deadline(ticket, PREMIUM), datetime(2026, 11, 25, 4, 0, tzinfo=UTC))

    def test_night_ticket_starts_in_the_morning(self):
        ticket = {"created_at": datetime(2026, 11, 24, 20, 0, tzinfo=UTC)}  # 23:00 в Москве
        self.assertEqual(first_response_deadline(ticket, STANDARD), datetime(2026, 11, 25, 10, 0, tzinfo=UTC))

    def test_breach(self):
        ticket = {"created_at": datetime(2026, 11, 25, 7, 0, tzinfo=UTC)}
        self.assertFalse(is_breached(ticket, STANDARD, datetime(2026, 11, 25, 10, 59, tzinfo=UTC)))
        self.assertTrue(is_breached(ticket, STANDARD, datetime(2026, 11, 25, 11, 1, tzinfo=UTC)))
