"""Задание «Скилы и постепенное раскрытие» (модуль 3): вынести процедуру выпуска в скил.

    python3 ../context-kit/checks/skill.py
"""
import pathlib
import re

from _common import Check, Result, Stop, gotchas, need_project, read, run_with_code, words

check = Check("Проверка задания «Скил выпуска»")
check.before(need_project)
env = {}


@check.before
def _find():
    files = [f for root in (".claude/skills", ".agents/skills") for f in sorted(pathlib.Path(root).glob("*/SKILL.md"))]
    if not files:
        raise Stop("Скил не найден. Ожидаю файл .claude/skills/<имя>/SKILL.md или .agents/skills/<имя>/SKILL.md.")
    best = max(files, key=lambda f: "gen_data.py --check" in f.read_text(encoding="utf-8"))
    text = best.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    env.update(file=best, front=match.group(1) if match else "", body=match.group(2) if match else text)
    env["fields"] = dict(re.findall(r"^([a-z-]+):\s*(.+)$", env["front"], re.M))


@check.criterion("имя")
def _():
    name = env["fields"].get("name", "").strip("\"' ")
    ok = bool(re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name)) and name == env["file"].parent.name
    return Result(ok, pass_=f"Имя скила: {name}", fail="Нет поля name или оно не совпадает с именем папки",
                  hint="в шапке между строками --- нужно name: строчными буквами через дефис, как папка скила.")


@check.criterion("описание")
def _():
    text = env["fields"].get("description", "").strip("\"' ")
    count = words(text)
    topic = any(stem in text.lower() for stem in ("выпуск", "релиз", "верси"))
    return Result(8 <= count <= 50 and topic, pass_=f"Описание: {count} слов, говорит, когда скил нужен",
                  fail=f"Описание: {count} слов" + ("" if topic else ", не сказано, что скил о выпуске версии"),
                  hint="описание от 8 до 50 слов: что делает скил и когда его брать. Только оно видно модели на старте.")


@check.criterion("тело")
def _():
    body = env["body"]
    need = ["python3 -m unittest", "gen_data.py --check", "git tag", "CHANGELOG"]
    lost = [item for item in need if item not in body] + ([] if "пятниц" in body.lower() else ["правило о пятнице"])
    count = words(body)
    return Result(not lost and count <= 350, pass_=f"Процедура в теле скила целиком, {count} слов",
                  fail="Тело скила неполное или слишком длинное", details=[f"нет: {item}" for item in lost]
                  + ([f"{count} слов, лимит 350"] if count > 350 else []),
                  hint="перенесите шаги выпуска из AGENTS.md без потерь; пояснения к очевидным шагам не нужны.")


@check.criterion("правила")
def _():
    text = read("AGENTS.md")
    count = words(text)
    return Result("git tag" not in text and count <= 220, pass_=f"В AGENTS.md процедуры больше нет, {count} слов",
                  fail="Процедура выпуска осталась в AGENTS.md" if "git tag" in text else f"AGENTS.md: {count} слов, лимит 220",
                  hint="в правилах хватит одной строки: для выпуска есть скил. Шаги теперь грузятся только при выпуске.")


gotchas(check)

if __name__ == "__main__":
    run_with_code(check, "skill-v1")
