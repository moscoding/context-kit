"""Задание «Компактинг по своей воле и сброс сессии» (модуль 9): записка и свежая сессия.

    python3 ../context-kit/checks/handoff.py
"""
import pathlib
import re

from _common import Check, Result, Stop, need_project, read, run_with_code, unittest_passes, words

CHECKS = pathlib.Path(__file__).resolve().parent
SECTIONS = ("Цель", "Сделано", "Осталось", "Файлы", "Провер")
check = Check("Проверка задания «Записка и свежая сессия»")
check.before(need_project)


@check.before
def _note():
    if read("HANDOFF.md") is None:
        raise Stop("Нет файла HANDOFF.md в корне проекта: записку пишет первая сессия.")


@check.criterion("разделы записки")
def _():
    heads = [line.lstrip("# ").strip() for line in read("HANDOFF.md").splitlines() if line.startswith("#")]
    lost = [name for name in SECTIONS if not any(head.startswith(name) for head in heads)]
    return Result(not lost, pass_="В записке есть цель, сделанное, оставшееся, файлы и проверка",
                  fail="В записке не хватает разделов", details=lost,
                  hint="свежая сессия знает только то, что написано: цель, что сделано, что осталось, какие файлы, как проверить.")


@check.criterion("записка по делу")
def _():
    text = read("HANDOFF.md")
    count = words(text)
    paths = "support/sla.py" in text and bool(re.search(r"unittest", text))
    return Result(count <= 400 and paths, pass_=f"Записка: {count} слов, с путём к коду и командой проверки",
                  fail=f"Записка: {count} слов (лимит 400)" + ("" if paths else "; нет пути support/sla.py или команды тестов"),
                  hint="пути и команды пишут точно; пересказ разговора в записке не нужен.")


@check.criterion("срок решения")
def _():
    ok, tail = unittest_passes("acceptance_sla", extra_path=CHECKS)
    return Result(ok, pass_="Срок решения считается верно: семь сценариев из семи",
                  fail="Сценарии срока решения не проходят", details=[] if ok else tail,
                  hint="сверьтесь с брифом ../context-kit/tasks/resolution-sla.md: рабочие минуты пауз, а не календарные.")


@check.criterion("тесты проекта")
def _():
    ok, tail = unittest_passes()
    has_own = "resolution_deadline" in (read("tests/test_sla.py") or "")
    return Result(ok and has_own, pass_="Тесты проекта проходят, на новую функцию есть свои тесты",
                  fail="Тесты проекта падают" if not ok else "В tests/test_sla.py нет тестов на resolution_deadline",
                  details=[] if ok else tail, hint="бриф просит тесты на новую функцию в tests/test_sla.py.")


if __name__ == "__main__":
    run_with_code(check, "handoff-v1")
