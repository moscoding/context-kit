"""Тулы агента поддержки. Каждый тул возвращает текст: он целиком уходит в окно модели.

Вызов: run("имя_тула", {"аргумент": значение}).
"""
import json
import pathlib

DATA = pathlib.Path(__file__).resolve().parents[1] / "data"
NOTES = []   # сюда тулы записи складывают то, что сделали бы в настоящей системе


def _load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def search_tickets(query):
    found = [t for t in _load("tickets.json")
             if query.lower() in (t["subject"] + " " + t["body"]).lower()]
    return f"найдено: {len(found)}\n" + json.dumps(found, ensure_ascii=False, indent=2)


def get_ticket(id):
    for ticket in _load("tickets.json"):
        if ticket["id"] == id:
            return json.dumps(ticket, ensure_ascii=False, indent=2)
    return f"тикет {id} не найден"


def get_order(id):
    for order in _load("orders.json"):
        if order["id"] == id:
            return json.dumps(order, ensure_ascii=False, indent=2)
    return f"заказ {id} не найден"


def list_shops():
    return json.dumps(_load("shops.json"), ensure_ascii=False, indent=2)


def read_log():
    return (DATA / "app.log").read_text(encoding="utf-8")


def get_policy(name):
    path = DATA.parent / "docs" / f"{name}.md"
    if not path.exists():
        return f"документ {name} не найден"
    return path.read_text(encoding="utf-8")


def add_note(ticket_id, text):
    NOTES.append(("note", ticket_id, text))
    return f"заметка добавлена к {ticket_id}"


def set_status(ticket_id, status):
    NOTES.append(("status", ticket_id, status))
    return f"статус {ticket_id}: {status}"


def send_reply(ticket_id, text):
    NOTES.append(("reply", ticket_id, text))
    return f"ответ по {ticket_id} отправлен"


def refund_order(order_id, sku):
    NOTES.append(("refund", order_id, sku))
    return f"возврат по {order_id}, позиция {sku}: заявка создана"


TOOLS = {fn.__name__: fn for fn in (
    search_tickets, get_ticket, get_order, list_shops, read_log, get_policy,
    add_note, set_status, send_reply, refund_order)}


def run(name, args=None):
    if name not in TOOLS:
        return f"тул {name} не найден"
    try:
        return TOOLS[name](**(args or {}))
    except TypeError as error:
        return f"ошибка вызова {name}: {error}"
