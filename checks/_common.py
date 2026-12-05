"""Общие пункты проверок: три подводных камня проекта должны остаться в AGENTS.md."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "kitlib"))
from check import Check, Result, Stop, need_project, read, run_with_code, tokens, unittest_passes, words, PROJECT  # noqa: E402,F401


def gotchas(check):
    @check.criterion("деньги")
    def _():
        text = (read("AGENTS.md") or "").lower()
        return Result("копейк" in text and ("int" in text or "цел" in text),
                      pass_="Правило о деньгах на месте: копейки, целые числа",
                      fail="Пропало правило о деньгах",
                      hint="суммы в копейках целыми числами: этого по коду не угадать, агент возьмёт float.")

    @check.criterion("время")
    def _():
        text = (read("AGENTS.md") or "").lower()
        return Result("рабоч" in text and "пояс" in text,
                      pass_="Правило о времени на месте: рабочие минуты по поясу магазина",
                      fail="Пропало правило о времени",
                      hint="срок считается в рабочих минутах по часовому поясу магазина, а не по часам сервера.")

    @check.criterion("данные")
    def _():
        text = read("AGENTS.md") or ""
        return Result("gen_data" in text,
                      pass_="Правило о данных на месте: data/ создаёт генератор",
                      fail="Пропало правило о данных",
                      hint="файлы в data/ руками не правят, их создаёт scripts/gen_data.py.")
