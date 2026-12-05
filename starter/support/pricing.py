"""Расчёт суммы заказа. Модуль старый: его писали трое в разные годы."""

# коды акций. формат: код -> (тип, значение, мин. сумма в копейках)
PROMO = {
    "WELCOME10": ("pct", 10, 0),
    "SPRING500": ("abs", 50000, 300000),
    "VIP15": ("pct", 15, 500000),
}
BULK_QTY = 10        # с какого количества одной позиции идёт скидка за объём
BULK_PCT = 5
LOYALTY = {0: 0, 1: 3, 2: 5}   # уровень покупателя -> процент


def calc_total(order):
    """Вернуть словарь с суммами заказа в копейках.

    TODO(2023): разбить на части. Не трогать порядок скидок - от него зависят
    отчёты бухгалтерии.
    """
    lines = []
    sub = 0
    for it in order["items"]:
        p = it["price"] * it["qty"]
        d = 0
        # скидка за объём - по каждой позиции отдельно
        if it["qty"] >= BULK_QTY:
            d = p * BULK_PCT // 100
        lines.append({"sku": it["sku"], "gross": p, "bulk": d, "net": p - d})
        sub += p - d
    promo = 0
    code = order.get("promo")
    if code:
        if code in PROMO:
            kind, val, min_sum = PROMO[code]
            if sub >= min_sum:
                if kind == "pct":
                    promo = sub * val // 100
                else:
                    promo = val
                    if promo > sub:
                        promo = sub
    after_promo = sub - promo
    # лояльность считается ПОСЛЕ промокода (так решили в 2022, см. docs/pricing.md)
    lvl = order.get("customer_level", 0)
    loy = after_promo * LOYALTY.get(lvl, 0) // 100
    goods = after_promo - loy
    ship = order.get("shipping", 0)
    return {
        "lines": lines,
        "subtotal": sub,
        "promo": promo,
        "loyalty": loy,
        "goods": goods,
        "shipping": ship,
        "total": goods + ship,
    }


def refundable_amount(order, sku):
    """Сколько денег вернуть за позицию: её доля в оплаченной сумме товаров.

    Доставка не возвращается. Копейки от округления достаются последней
    позиции заказа, чтобы сумма возвратов по всем позициям сошлась с goods.
    """
    t = calc_total(order)
    if t["subtotal"] == 0:
        return 0
    paid = 0
    result = None
    for i, line in enumerate(t["lines"]):
        if i == len(t["lines"]) - 1:
            share = t["goods"] - paid
        else:
            share = t["goods"] * line["net"] // t["subtotal"]
        paid += share
        if line["sku"] == sku:
            result = share
    if result is None:
        raise KeyError(sku)
    return result
