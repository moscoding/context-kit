"""Задание «Что видит модель» (модуль 1): сколько места проект занимает в окне до первого сообщения.

Запуск из корня своей копии проекта:

    python3 ../context-kit/checks/window.py

Скрипт ничего не проверяет, а считает. Токенизатора у него нет: оценка идёт по правилу «один токен на три
знака». У вашего агента число будет другим: сравните порядок, а не последнюю цифру.
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "kitlib"))
from check import Stop, need_project, read, tokens  # noqa: E402


def skills():
    found = []
    for root in (".claude/skills", ".agents/skills"):
        for file in sorted(pathlib.Path(root).glob("*/SKILL.md")):
            head = file.read_text(encoding="utf-8").split("---")
            found.append((str(file), head[1] if len(head) > 2 else ""))
    return found


def row(name, count):
    print(f"  {name:<46}{count:>7}")


def main():
    try:
        need_project()
    except Stop as stop:
        print("\n".join(stop.lines))
        sys.exit(2)
    rules = tokens(read("AGENTS.md"))
    skill_rows = [(name, tokens(head)) for name, head in skills()]
    print("Что кодинг-агент берёт из проекта в каждый вызов (оценка, токены)")
    row("AGENTS.md", rules)
    for name, count in skill_rows:
        row(name + " (имя и описание)", count)
    coding = rules + sum(count for _, count in skill_rows)
    row("Итого", coding)
    print()
    print("Что несёт в каждом вызове агент поддержки, который живёт в этом проекте")
    tools = tokens(json.dumps(json.loads(read("agent/tools.json")), ensure_ascii=False))
    memory = tokens(read("agent/memory/MEMORY.md") or "")
    row("описания тулов agent/tools.json", tools)
    row("индекс памяти agent/memory/MEMORY.md", memory)
    row("Итого", tools + memory)
    print()
    print("Теперь спросите своего агента в этой папке, чем занято его окно, и сравните строку AGENTS.md.")


if __name__ == "__main__":
    main()
