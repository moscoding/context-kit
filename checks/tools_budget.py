"""Задание «Результаты тулов» (модуль 6): уложить описания и выдачу тулов в бюджет.

    python3 ../context-kit/checks/tools_budget.py
"""
import importlib
import json
import re
import sys

from _common import PROJECT, Check, Result, Stop, need_project, read, run_with_code, tokens, unittest_passes, words

NAMES = {"search_tickets": ["query"], "get_ticket": ["id"], "get_order": ["id"], "list_shops": [], "read_log": [],
         "get_policy": ["name"], "add_note": ["ticket_id", "text"], "set_status": ["ticket_id", "status"],
         "send_reply": ["ticket_id", "text"], "refund_order": ["order_id", "sku"]}
BUDGET = 1100
check = Check("Проверка задания «Тулы в бюджете»")
check.before(need_project)
env = {}


@check.before
def _load():
    try:
        env["tools"] = json.loads(read("agent/tools.json"))
    except (TypeError, ValueError) as error:
        raise Stop(f"agent/tools.json не читается как JSON: {error}")
    sys.path.insert(0, str(PROJECT))
    try:
        env["run"] = importlib.import_module("agent.tools").run
    except Exception as error:  # noqa: BLE001
        raise Stop(f"agent/tools.py не импортируется: {error.__class__.__name__}: {error}")


@check.criterion("набор")
def _():
    got = {tool.get("name"): sorted(tool.get("parameters", {}).get("required", [])) for tool in env["tools"]}
    want = {name: sorted(params) for name, params in NAMES.items()}
    return Result(got == want, pass_="Все десять тулов и их обязательные параметры на месте",
                  fail="Набор тулов или обязательные параметры изменились",
                  hint="сокращаем описания, а не интерфейс: имена и параметры остаются прежними.")


@check.criterion("цена описаний")
def _():
    count = tokens(json.dumps(env["tools"], ensure_ascii=False))
    return Result(count <= BUDGET, pass_=f"Описания тулов: около {count} токенов, бюджет {BUDGET}",
                  fail=f"Описания тулов: около {count} токенов, бюджет {BUDGET}",
                  hint="уберите повторы, примеры вызова и общие призывы; у параметра хватит формата значения.")


@check.criterion("длина описаний")
def _():
    long = [tool["name"] for tool in env["tools"] if words(tool.get("description", "")) > 40]
    empty = [tool["name"] for tool in env["tools"] if words(tool.get("description", "")) < 4]
    return Result(not long and not empty, pass_="Каждое описание от 4 до 40 слов",
                  fail="Есть описания длиннее 40 слов или пустые", details=long + empty,
                  hint="одна-две фразы: что тул делает и что возвращает.")


@check.criterion("необратимое")
def _():
    refund = next((tool for tool in env["tools"] if tool.get("name") == "refund_order"), {})
    return Result("необратим" in refund.get("description", "").lower(),
                  pass_="В описании refund_order осталось предупреждение о необратимости",
                  fail="Из описания refund_order пропало предупреждение о необратимости",
                  hint="это не шум: без него модель не узнает, что возврат нельзя отменить.")


@check.criterion("тесты")
def _():
    ok, tail = unittest_passes("tests.test_tools")
    return Result(ok, pass_="Тесты тулов проходят", fail="Тесты тулов падают", details=[] if ok else tail,
                  hint="запустите python3 -m unittest tests.test_tools и посмотрите, что сломалось.")


@check.criterion("поиск")
def _():
    out = env["run"]("search_tickets", {"query": "возврат"})
    return Result(out.startswith("найдено: 27") and len(out) <= 2000 and "T-00" in out,
                  pass_=f"Поиск по «возврат»: {len(out)} знаков, число найденных и номера тикетов видны",
                  fail=f"Поиск по «возврат»: {len(out)} знаков при лимите 2000, или пропали число найденных и номера",
                  hint="верните число найденных и короткую строку на тикет; полный тикет модель возьмёт через get_ticket.")


@check.criterion("журнал")
def _():
    out = env["run"]("read_log")
    lines = (read("data/app.log") or "").splitlines()
    marker = re.search(r"(вырезан|пропущен|скрыт)\w*\D{0,20}\d+|\d+\D{0,20}(вырезан|пропущен|скрыт)", out.lower())
    ok = (len(out) <= 3000 and "ERROR refunds: order O-0017" in out and lines[0] in out and lines[-1] in out
          and bool(marker))
    return Result(ok, pass_=f"Журнал: {len(out)} знаков, начало, конец, строка ERROR и пометка о вырезанном",
                  fail="Журнал обрезан неверно",
                  details=[f"длина {len(out)} при лимите 3000", f"строка ERROR: {'есть' if 'ERROR refunds' in out else 'нет'}",
                           f"первая и последняя строки: {'есть' if lines[0] in out and lines[-1] in out else 'нет'}",
                           f"пометка «вырезано N строк»: {'есть' if marker else 'нет'}"],
                  hint="оставьте начало и конец, строки ERROR и WARN и напишите, сколько строк вырезано и где лежит файл.")


@check.criterion("ошибки и точечное чтение")
def _():
    ok = "не найден" in env["run"]("get_order", {"id": "O-9999"}) and "T-0042" in env["run"]("get_ticket", {"id": "T-0042"})
    return Result(ok, pass_="Ошибка «не найден» и чтение одного тикета работают",
                  fail="Сломалось сообщение об ошибке или чтение одного тикета",
                  hint="текст ошибки нужен модели, чтобы поправить вызов; его не сокращают.")


if __name__ == "__main__":
    run_with_code(check, "tools-v1")
