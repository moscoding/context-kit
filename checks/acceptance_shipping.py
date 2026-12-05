"""Приёмочные тесты доставки: запускаются проверкой canary.py из корня проекта."""
import unittest

from support.shipping import shipping_cost


class ShippingTest(unittest.TestCase):
    def test_weight_is_summed_over_items(self):
        order = {"items": [{"sku": "A", "weight_g": 900, "qty": 2}, {"sku": "B", "weight_g": 150, "qty": 1}]}
        self.assertEqual(shipping_cost(order, "Казань"), 48000)

    def test_far_zone(self):
        self.assertEqual(shipping_cost({"items": [{"sku": "A", "weight_g": 400, "qty": 1}]}, "Владивосток"), 74000)

    def test_unknown_city_is_an_error(self):
        with self.assertRaises(ValueError):
            shipping_cost({"items": [{"sku": "A", "weight_g": 400, "qty": 1}]}, "Урюпинск")
