"""Возвраты: срок по категории товара и порог автоматического одобрения."""
from .pricing import refundable_amount

RETURN_DAYS = {"default": 14, "electronics": 7, "digital": 0}
AUTO_APPROVE_LIMIT = 500000  # копейки: до 5 000 рублей возврат одобряется без оператора


def return_window(category):
    return RETURN_DAYS.get(category, RETURN_DAYS["default"])


def can_refund(order, sku, today):
    item = next(it for it in order["items"] if it["sku"] == sku)
    window = return_window(item.get("category", "default"))
    days = (today - order["delivered_on"]).days
    return window > 0 and 0 <= days <= window


def decision(order, sku, today):
    """auto - вернуть сразу, manual - отдать оператору, reject - отказать."""
    if not can_refund(order, sku, today):
        return "reject"
    if refundable_amount(order, sku) <= AUTO_APPROVE_LIMIT:
        return "auto"
    return "manual"
