"""Задание «Исследование, план, реализация» (модуль 17): правка старого модуля тремя сессиями.

    python3 ../context-kit/checks/rpi.py
"""
import pathlib
import re

from _common import Check, Result, Stop, need_project, read, run_with_code, unittest_passes, words

CHECKS = pathlib.Path(__file__).resolve().parent
check = Check("Проверка задания «Три сессии»")
check.before(need_project)


@check.before
def _files():
    lost = [name for name in ("work/research.md", "work/plan.md") if read(name) is None]
    if lost:
        raise Stop("Нет файлов между сессиями: " + ", ".join(lost))


@check.criterion("исследование")
def _():
    text = read("work/research.md")
    refs = set(re.findall(r"pricing\.py:\d+", text))
    count = words(text)
    return Result(len(refs) >= 3 and count <= 500, pass_=f"Исследование: {count} слов, ссылок на строки pricing.py: {len(refs)}",
                  fail=f"Исследование: {count} слов (лимит 500), ссылок на строки pricing.py: {len(refs)} (нужно три)",
                  hint="исследование описывает, как код работает сейчас, с путями и номерами строк; решений в нём нет.")


@check.criterion("план")
def _():
    text = read("work/plan.md")
    steps = re.findall(r"^\s*\d+\.\s+\S", text, re.M)
    verify = any(line.startswith("#") and "провер" in line.lower() for line in text.splitlines())
    return Result(len(steps) >= 3 and verify and "pricing.py" in text,
                  pass_=f"План: шагов {len(steps)}, есть раздел о проверке",
                  fail="В плане меньше трёх нумерованных шагов, нет раздела о проверке или не назван файл",
                  hint="план называет файлы, шаги по порядку и чем проверяется каждый этап.")


@check.criterion("правило о сертификатах")
def _():
    ok, tail = unittest_passes("acceptance_gift", extra_path=CHECKS)
    return Result(ok, pass_="Сертификаты считаются без скидок: шесть сценариев из шести",
                  fail="Сценарии правила о сертификатах не проходят", details=[] if ok else tail,
                  hint="сверьтесь с брифом ../context-kit/tasks/gift-cards.md, особенно с порогом промокода и возвратом.")


@check.criterion("тесты проекта")
def _():
    ok, tail = unittest_passes()
    has_own = "gift" in (read("tests/test_pricing.py") or "")
    return Result(ok and has_own, pass_="Старые тесты проходят, на новое правило есть свои",
                  fail="Тесты проекта падают" if not ok else "В tests/test_pricing.py нет тестов на сертификаты",
                  details=[] if ok else tail)


if __name__ == "__main__":
    run_with_code(check, "rpi-v1")
