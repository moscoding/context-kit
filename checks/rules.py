"""Задание «Что писать в правила» (модуль 3): сократить раздутый AGENTS.md.

    python3 ../context-kit/checks/rules.py
"""
from _common import Check, Result, gotchas, need_project, read, run_with_code, words

LIMIT = 300
OBVIOUS = ("чистый код", "осмысленные имена", "не делайте ошибок", "будьте внимательны",
           "язык программирования", "система контроля версий", "старший разработчик", "думайте шаг за шагом")

check = Check("Проверка задания «Правила проекта»")
check.before(need_project)


@check.criterion("размер")
def _():
    count = words(read("AGENTS.md"))
    return Result(count <= LIMIT, pass_=f"AGENTS.md: {count} слов, лимит {LIMIT}",
                  fail=f"AGENTS.md: {count} слов, лимит {LIMIT}",
                  hint="уберите то, что агент и так делает или видит в коде: описание папок, общие слова о качестве.")


gotchas(check)


@check.criterion("команда тестов")
def _():
    return Result("python3 -m unittest" in read("AGENTS.md"), pass_="Команда запуска тестов на месте",
                  fail="Пропала команда запуска тестов",
                  hint="точная команда нужна агенту в каждой задаче: python3 -m unittest.")


@check.criterion("очевидное")
def _():
    text = read("AGENTS.md").lower()
    left = [phrase for phrase in OBVIOUS if phrase in text]
    return Result(not left, pass_="Очевидных правил не осталось", fail="Остались очевидные правила",
                  details=[f"«{phrase}»" for phrase in left],
                  hint="сильная модель делает это без напоминания; строка только занимает окно.")


@check.criterion("противоречия")
def _():
    lines = [line.lower() for line in read("AGENTS.md").splitlines()]
    comments = [line for line in lines if "комментари" in line]
    both_langs = any("русск" in line for line in comments) and any("англ" in line for line in comments)
    width = [line for line in lines if "строк" in line and ("100" in line or "79" in line)]
    both_widths = any("100" in line for line in width) and any("79" in line for line in width)
    return Result(not both_langs and not both_widths, pass_="Противоречий между правилами нет",
                  fail="В файле остались правила, которые спорят между собой",
                  details=(["язык комментариев: и русский, и английский"] if both_langs else [])
                  + (["длина строки: и 100, и 79"] if both_widths else []),
                  hint="оставьте одно правило из пары; какое именно, решаете вы, а не агент.")


@check.criterion("крик")
def _():
    text = read("AGENTS.md")
    return Result("!!!" not in text and text.count("ВАЖНО") <= 1, pass_="Заглавных «ВАЖНО» и повторов нет",
                  fail="Остались «ВАЖНО!!!» и повторы", hint="правило пишут один раз и обычным шрифтом.")


@check.criterion("опись папок")
def _():
    listed = [line for line in read("AGENTS.md").splitlines() if line.strip().startswith("- support/")]
    return Result(len(listed) <= 1, pass_="Описи папок нет", fail="Осталась опись папок и файлов",
                  hint="структуру агент видит сам за один вызов ls.")


if __name__ == "__main__":
    run_with_code(check, "rules-v1")
