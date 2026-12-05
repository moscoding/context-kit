import unittest

from support.pricing import calc_total, refundable_amount


def order(items, **extra):
    return {"items": items, **extra}


class PricingTest(unittest.TestCase):
    def test_plain_order(self):
        total = calc_total(order([{"sku": "A", "price": 49900, "qty": 2}], shipping=29000))
        self.assertEqual(total["goods"], 99800)
        self.assertEqual(total["total"], 128800)

    def test_bulk_discount_per_line(self):
        total = calc_total(order([{"sku": "A", "price": 19900, "qty": 12}, {"sku": "B", "price": 49900, "qty": 1}]))
        self.assertEqual(total["subtotal"], 19900 * 12 * 95 // 100 + 49900)

    def test_percent_promo_then_loyalty(self):
        total = calc_total(order([{"sku": "A", "price": 129000, "qty": 1}], promo="WELCOME10", customer_level=2))
        self.assertEqual(total["promo"], 12900)
        self.assertEqual(total["loyalty"], (129000 - 12900) * 5 // 100)

    def test_fixed_promo_needs_minimum(self):
        small = calc_total(order([{"sku": "A", "price": 129000, "qty": 1}], promo="SPRING500"))
        big = calc_total(order([{"sku": "A", "price": 349000, "qty": 1}], promo="SPRING500"))
        self.assertEqual(small["promo"], 0)
        self.assertEqual(big["promo"], 50000)

    def test_refund_shares_sum_to_goods(self):
        o = order([{"sku": "A", "price": 19900, "qty": 1}, {"sku": "B", "price": 49900, "qty": 1},
                   {"sku": "C", "price": 129000, "qty": 1}], promo="WELCOME10", shipping=39000)
        shares = [refundable_amount(o, sku) for sku in "ABC"]
        self.assertEqual(sum(shares), calc_total(o)["goods"])
