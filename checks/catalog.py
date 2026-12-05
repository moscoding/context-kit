"""Задание «Агентный поиск и каталог» (модуль 5): каталог docs/INDEX.md.

    python3 ../context-kit/checks/catalog.py
"""
import pathlib
import re

from _common import Check, Result, Stop, need_project, read, run_with_code, words

TOPICS = {
    "sla": ("срок", "sla"), "working-hours": ("рабоч",), "refunds": ("возврат",), "pricing": ("скид", "сумм"),
    "promo-codes": ("промокод",), "shipping": ("доставк",), "escalation": ("эскалац",), "shops": ("магазин",),
    "ticket-statuses": ("статус",), "tone-of-voice": ("тон", "ответ"), "data-fixtures": ("данны",),
    "release": ("выпуск", "релиз"), "logging": ("журнал", "лог"), "privacy": ("персональн", "приватн"),
    "tools": ("тул",), "glossary": ("словар", "термин"),
}
check = Check("Проверка задания «Каталог документации»")
check.before(need_project)
env = {}


@check.before
def _load():
    text = read("docs/INDEX.md")
    if text is None:
        raise Stop("Нет файла docs/INDEX.md.")
    env["text"] = text
    env["lines"] = {}
    for line in text.splitlines():
        for name in re.findall(r"([a-z0-9-]+)\.md", line):
            env["lines"].setdefault(name, line)


@check.criterion("покрытие")
def _():
    docs = sorted(p.stem for p in pathlib.Path("docs").glob("*.md") if p.name != "INDEX.md")
    missing = [name for name in docs if name not in env["lines"]]
    ghosts = [name for name in env["lines"] if name not in docs and name != "INDEX"]
    return Result(not missing and not ghosts, pass_=f"В каталоге все {len(docs)} документов и нет лишних",
                  fail="Каталог не совпадает с папкой docs/",
                  details=[f"нет строки: {n}.md" for n in missing] + [f"нет такого файла: {n}.md" for n in ghosts],
                  hint="одна строка на документ: ссылка и описание.")


def description(line):
    line = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", line)
    return re.sub(r"[a-z0-9/-]+\.md", "", line).strip(" -*|:`—")


@check.criterion("описания")
def _():
    bad = []
    for name, line in env["lines"].items():
        count = words(description(line))
        if not 5 <= count <= 30:
            bad.append(f"{name}.md: {count} слов")
    return Result(not bad, pass_="Каждое описание от 5 до 30 слов", fail="Есть слишком короткие или длинные описания",
                  details=bad, hint="описание отвечает на вопрос «когда открывать этот файл», в одну строку.")


@check.criterion("темы")
def _():
    bad = [f"{name}.md" for name, stems in TOPICS.items()
           if name in env["lines"] and not any(stem in description(env["lines"][name]).lower() for stem in stems)]
    return Result(not bad, pass_="По описанию видно, о чём каждый документ",
                  fail="По описанию не понять главную тему документа", details=bad,
                  hint="назовите предмет документа его словом: возврат, промокод, эскалация.")


@check.criterion("размер")
def _():
    count = words(env["text"])
    return Result(count <= 450, pass_=f"Каталог: {count} слов, лимит 450", fail=f"Каталог: {count} слов, лимит 450",
                  hint="каталог читается целиком на старте задачи, пересказывать документы в нём не нужно.")


@check.criterion("ссылка из правил")
def _():
    return Result("docs/INDEX.md" in (read("AGENTS.md") or ""), pass_="AGENTS.md ведёт к каталогу",
                  fail="В AGENTS.md нет пути docs/INDEX.md", hint="одной строки хватит: за документами идти в docs/INDEX.md.")


if __name__ == "__main__":
    run_with_code(check, "catalog-v1")
