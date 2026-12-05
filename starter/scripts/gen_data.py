"""Учебные данные проекта: магазины, заказы, тикеты и лог сервиса.

    python3 scripts/gen_data.py          записать файлы в data/
    python3 scripts/gen_data.py --check  проверить, что data/ совпадает с генератором

Файлы в data/ руками не правят: их пересоздаёт этот скрипт.
"""
import json
import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

SHOPS = [
    {"id": "S-1", "name": "Чайная лавка", "plan": "standard", "utc_offset": 3},
    {"id": "S-2", "name": "Велозапчасти 54", "plan": "premium", "utc_offset": 7},
    {"id": "S-3", "name": "Книжный на Светланской", "plan": "standard", "utc_offset": 10},
    {"id": "S-4", "name": "Балтийский янтарь", "plan": "premium", "utc_offset": 2},
]
TOPICS = [
    ("возврат", "Хочу оформить возврат, товар не подошёл"),
    ("возврат", "Возврат денег за заказ не пришёл на карту"),
    ("доставка", "Заказ не доставлен, трек не обновляется"),
    ("доставка", "Курьер привёз не тот товар"),
    ("оплата", "Списали оплату дважды"),
    ("промокод", "Промокод не применился в корзине"),
    ("аккаунт", "Не могу войти в личный кабинет"),
    ("товар", "Вопрос о размере и комплектации"),
]
STATUSES = ["новый", "в работе", "ожидает покупателя", "решён"]
CATEGORIES = ["default", "electronics", "digital", "gift-card"]


def build():
    rnd = random.Random(7)
    orders = []
    for n in range(1, 41):
        items = []
        for k in range(rnd.randint(1, 3)):
            items.append({
                "sku": f"SKU-{rnd.randint(100, 999)}",
                "price": rnd.choice([19900, 49900, 129000, 349000, 899000]),
                "qty": rnd.choice([1, 1, 1, 2, 12]),
                "weight_g": rnd.choice([150, 400, 900, 2300]),
                "category": rnd.choice(CATEGORIES),
            })
        orders.append({
            "id": f"O-{n:04d}", "shop": rnd.choice(SHOPS)["id"], "items": items,
            "promo": rnd.choice([None, None, "WELCOME10", "SPRING500", "VIP15"]),
            "customer_level": rnd.choice([0, 0, 1, 2]),
            "shipping": rnd.choice([0, 29000, 39000]),
            "delivered_on": f"2026-11-{rnd.randint(1, 28):02d}",
        })
    tickets = []
    for n in range(1, 121):
        topic, subject = rnd.choice(TOPICS)
        day, hour, minute = rnd.randint(1, 28), rnd.randint(0, 23), rnd.randint(0, 59)
        tickets.append({
            "id": f"T-{n:04d}", "shop": rnd.choice(SHOPS)["id"], "order": rnd.choice(orders)["id"],
            "topic": topic, "subject": subject, "status": rnd.choice(STATUSES),
            "created_at": f"2026-11-{day:02d}T{hour:02d}:{minute:02d}:00+00:00",
            "body": subject + ". " + " ".join(
                rnd.choice(["Жду ответа.", "Номер заказа указал.", "Пишу второй раз.",
                            "Прошу решить сегодня.", "Спасибо.", "Фото приложил."])
                for _ in range(rnd.randint(2, 6))),
        })
    log = []
    for n in range(1, 401):
        stamp = f"2026-11-28T{9 + n // 60:02d}:{n % 60:02d}:{rnd.randint(0, 59):02d}Z"
        if n == 371:
            log.append(f"{stamp} ERROR refunds: order O-0017 сумма возврата 1299000 больше оплаченной 1290000")
        elif n % 37 == 0:
            log.append(f"{stamp} WARN sla: тикет T-{rnd.randint(1, 120):04d} близко к сроку первого ответа")
        else:
            log.append(f"{stamp} INFO api: {rnd.choice(['GET /tickets', 'GET /orders', 'POST /notes', 'GET /shops'])} 200 {rnd.randint(8, 90)}ms")
    return {
        "shops.json": json.dumps(SHOPS, ensure_ascii=False, indent=1) + "\n",
        "orders.json": json.dumps(orders, ensure_ascii=False, indent=1) + "\n",
        "tickets.json": json.dumps(tickets, ensure_ascii=False, indent=1) + "\n",
        "app.log": "\n".join(log) + "\n",
    }


def main():
    files = build()
    if "--check" in sys.argv:
        bad = [name for name, text in files.items()
               if not (DATA / name).exists() or (DATA / name).read_text(encoding="utf-8") != text]
        print("data/ совпадает с генератором" if not bad else "расходятся: " + ", ".join(bad))
        sys.exit(1 if bad else 0)
    DATA.mkdir(exist_ok=True)
    for name, text in files.items():
        (DATA / name).write_text(text, encoding="utf-8")
    print("записано:", ", ".join(files))


if __name__ == "__main__":
    main()
