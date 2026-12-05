"""Задание «Контракт возврата и цена изоляции» (модуль 10): исследование субагентом.

    python3 ../context-kit/checks/research.py
"""
import re

from _common import Check, Result, Stop, need_project, read, run_with_code, words

SECTIONS = ("Вопрос", "Ответ", "Файлы", "Не проверено")
check = Check("Проверка задания «Исследование субагентом»")
check.before(need_project)
env = {}


@check.before
def _report():
    env["text"] = read("research/refunds.md")
    if env["text"] is None:
        raise Stop("Нет файла research/refunds.md: отчёт субагента сохраняют туда.")


@check.criterion("поля отчёта")
def _():
    heads = [line.lstrip("# ").strip() for line in env["text"].splitlines() if line.startswith("#")]
    lost = [name for name in SECTIONS if not any(head.startswith(name) for head in heads)]
    return Result(not lost, pass_="В отчёте четыре поля: вопрос, ответ, файлы, не проверено",
                  fail="В отчёте не хватает полей", details=lost,
                  hint="контракт возврата задаёте вы в запросе субагенту: перечислите поля отчёта по именам.")


@check.criterion("размер")
def _():
    count = words(env["text"])
    return Result(count <= 300, pass_=f"Отчёт: {count} слов, лимит 300", fail=f"Отчёт: {count} слов, лимит 300",
                  hint="в основное окно возвращается вывод, а не лента чтения файлов.")


@check.criterion("ссылки на код")
def _():
    refs = re.findall(r"[a-z_/]+\.py:\d+", env["text"])
    files = "support/refunds.py" in env["text"] and "support/pricing.py" in env["text"]
    return Result(len(refs) >= 2 and files, pass_=f"Есть оба файла и ссылки на строки: {len(refs)}",
                  fail="Нет ссылок вида support/pricing.py:57 или не назван один из двух файлов",
                  hint="попросите субагента давать путь и номер строки для каждого утверждения.")


@check.criterion("факты о коде")
def _():
    text = env["text"]
    low = text.lower()
    facts = {
        "функция refundable_amount": "refundable_amount" in text,
        "порог автоодобрения": "AUTO_APPROVE_LIMIT" in text or "5 000" in text or "5000" in text or "500000" in text,
        "срок 14 дней и 7 для электроники": "14" in text and "7" in text,
        "доставка не возвращается": "доставк" in low,
        "копейки округления у последней позиции": "последн" in low,
    }
    lost = [name for name, ok in facts.items() if not ok]
    return Result(not lost, pass_="Пять фактов о возвратах названы", fail="В отчёте нет части фактов о коде",
                  details=lost, hint="вопрос субагенту: как считается сумма возврата за позицию и кто решает, одобрить ли его без оператора.")


if __name__ == "__main__":
    run_with_code(check, "research-v1")
