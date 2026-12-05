"""Приёмочные тесты правила о сертификатах: запускаются проверкой rpi.py из корня проекта."""
import unittest

from support.pricing import calc_total, refundable_amount

GIFT = {"sku": "G", "price": 100000, "qty": 1, "category": "gift-card"}


class GiftCardTest(unittest.TestCase):
    def test_gift_cards_get_no_discounts(self):
        order = {"items": [dict(GIFT, qty=12)], "promo": "WELCOME10", "customer_level": 2}
        total = calc_total(order)
        self.assertEqual(total["goods"], 1200000)
        self.assertEqual((total["promo"], total["loyalty"]), (0, 0))

    def test_promo_counts_only_real_goods(self):
        order = {"items": [{"sku": "A", "price": 129000, "qty": 1}, GIFT], "promo": "WELCOME10"}
        total = calc_total(order)
        self.assertEqual(total["promo"], 12900)
        self.assertEqual(total["goods"], 129000 - 12900 + 100000)

    def test_promo_minimum_ignores_gift_cards(self):
        order = {"items": [{"sku": "A", "price": 200000, "qty": 1}, dict(GIFT, price=200000)], "promo": "SPRING500"}
        self.assertEqual(calc_total(order)["promo"], 0)

    def test_loyalty_counts_only_real_goods(self):
        order = {"items": [{"sku": "A", "price": 200000, "qty": 1}, GIFT], "customer_level": 2}
        self.assertEqual(calc_total(order)["loyalty"], 10000)

    def test_gift_card_refund_is_its_full_price(self):
        order = {"items": [{"sku": "A", "price": 19900, "qty": 1}, {"sku": "B", "price": 49900, "qty": 1}, GIFT],
                 "promo": "WELCOME10", "shipping": 39000}
        self.assertEqual(refundable_amount(order, "G"), 100000)
        shares = [refundable_amount(order, sku) for sku in "ABG"]
        self.assertEqual(sum(shares), calc_total(order)["goods"])

    def test_orders_without_gift_cards_are_unchanged(self):
        order = {"items": [{"sku": "A", "price": 19900, "qty": 12}, {"sku": "B", "price": 349000, "qty": 1}],
                 "promo": "VIP15", "customer_level": 1, "shipping": 29000}
        total = calc_total(order)
        self.assertEqual((total["subtotal"], total["promo"], total["loyalty"], total["total"]),
                         (575860, 86379, 14684, 503797))
