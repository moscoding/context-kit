import unittest
from datetime import date

from support.refunds import can_refund, decision


def order(category, price, delivered):
    return {"items": [{"sku": "A", "price": price, "qty": 1, "category": category}], "delivered_on": delivered}


class RefundsTest(unittest.TestCase):
    def test_default_window_is_fourteen_days(self):
        o = order("default", 49900, date(2026, 11, 1))
        self.assertTrue(can_refund(o, "A", date(2026, 11, 15)))
        self.assertFalse(can_refund(o, "A", date(2026, 11, 16)))

    def test_electronics_window_is_seven_days(self):
        o = order("electronics", 49900, date(2026, 11, 1))
        self.assertFalse(can_refund(o, "A", date(2026, 11, 9)))

    def test_digital_goods_are_not_refunded(self):
        self.assertEqual(decision(order("digital", 19900, date(2026, 11, 1)), "A", date(2026, 11, 1)), "reject")

    def test_big_refund_goes_to_operator(self):
        self.assertEqual(decision(order("default", 899000, date(2026, 11, 1)), "A", date(2026, 11, 2)), "manual")
        self.assertEqual(decision(order("default", 349000, date(2026, 11, 1)), "A", date(2026, 11, 2)), "auto")
