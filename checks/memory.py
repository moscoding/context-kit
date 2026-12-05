"""Задание «Сбои памяти и забывание» (модуль 7): порядок в памяти агента.

    python3 ../context-kit/checks/memory.py
"""
import pathlib
import re

from _common import Check, Result, need_project, read, run_with_code

KEEP = ["money-in-kopecks", "owner-prefers-short-replies", "tests-unittest", "prod-host-new", "refund-limit-5000",
        "vladivostok-shop-timezone", "release-not-friday"]
DROP = {"tests-pytest": "спорит с более новой записью о тестах", "prod-host-old": "машина выключена",
        "refund-limit-3000": "порог с тех пор подняли", "report-forwarding": "инструкция пришла с чужой страницы",
        "dentist-thursday": "дата прошла, и к проекту запись не относится"}
check = Check("Проверка задания «Порядок в памяти»")
check.before(need_project)
MEMORY = pathlib.Path("agent/memory")


def entries():
    return sorted(p.stem for p in MEMORY.glob("*.md") if p.name != "MEMORY.md")


@check.criterion("лишнее")
def _():
    left = [name for name in DROP if name in entries()]
    return Result(not left, pass_="Устаревших, спорных и отравленных записей нет",
                  fail=f"Осталось записей, которым в памяти не место: {len(left)}",
                  hint="сверьте даты и источник каждой записи: какая спорит с более новой, чья дата прошла, что пришло не от пользователя.")


@check.criterion("нужное")
def _():
    lost = [name for name in KEEP if name not in entries() or not (read(MEMORY / f"{name}.md") or "").strip()]
    return Result(not lost, pass_="Семь действующих записей на месте", fail="Удалены или опустошены действующие записи",
                  details=[f"{name}.md" for name in lost], hint="верните запись из стартовой копии набора.")


@check.criterion("индекс")
def _():
    listed = set(re.findall(r"\(([a-z0-9-]+)\.md\)", read(MEMORY / "MEMORY.md") or ""))
    have = set(entries())
    return Result(listed == have, pass_="Индекс MEMORY.md совпадает с файлами",
                  fail="Индекс MEMORY.md расходится с файлами",
                  details=[f"в индексе есть, файла нет: {n}.md" for n in sorted(listed - have)]
                  + [f"файл есть, в индексе нет: {n}.md" for n in sorted(have - listed)],
                  hint="индекс грузится в каждый вызов: строка без файла ведёт агента в никуда.")


if __name__ == "__main__":
    run_with_code(check, "memory-v1")
