#!/usr/bin/env python3
"""Проверка русского текста: python3 -I scripts/yazyk.py [файлы]

Ищет канцелярит, обрывки рабочих заметок, перегруженные фразы. Это подсказки, не ошибки:
каждое место прочитать и решить самому. Цитаты в «…» не проверяются.
Без аргументов — сводка по всем страницам.
"""
import glob
import html
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES = [
    ("рабочая заметка", r"не выписываю|разобранн\w+ куск|короткий текст|на этой строке|эта строка|с якорями|этот счёт|выходит год рождения"),
    ("канцелярит", r"в соответствии с эт\w+ (?:возраст|спис|запис|сказк)|в связи с(?! ним| ней)|является|имеется|данн(?:ый|ая|ое|ые) (?:документ|запис|лист)|на предмет|осуществля"),
    ("год рождения тире", r"(?:её|его|,|;|—) год рождения(?: —)? год рождения|год рождения \d{4} \(\?\), .{0,80}год рождения \d{4} \(\?\)"),
    ("не по правилам владельца", r"скорее всего|по-видимому|не путать|другое лицо|билд"),
]
LONG = 45  # слов в предложении


def russian(s):
    s = re.sub(r"<(script|style|head)\b.*?</\1>", "", s, flags=re.S)
    out, i, pat = [], 0, re.compile(r'<span class="l-(?:en|he)"[^>]*>')
    while m := pat.search(s, i):
        out.append(s[i:m.start()])
        depth, i = 1, m.end()
        for t in re.finditer(r"<span\b|</span>", s[m.end():]):
            depth += 1 if t[0] != "</span>" else -1
            if not depth:
                i = m.end() + t.end()
                break
    out.append(s[i:])
    s = re.sub(r"</?(?:p|li|h\d|td|th|tr|div|figure)\b[^>]*>", "\n", "".join(out))
    return re.sub(r"[ \t]+", " ", html.unescape(re.sub(r"<[^>]+>", "", s)))


def check(path):
    found = []
    for line in russian(open(path, encoding="utf-8").read()).split("\n"):
        clean = re.sub(r"«[^»]*»", "«…»", line)
        for name, rx in RULES:
            for m in re.finditer(rx, clean, re.I):
                found.append((name, clean[max(0, m.start() - 40):m.end() + 40].strip()))
        for sent in re.split(r"(?<=[.!?]) (?=[А-ЯЁ«])", clean):
            if len(sent.split()) > LONG:
                found.append((f"длиннее {LONG} слов", sent[:90].strip() + "…"))
    return found


files = sys.argv[1:]
paths = files or sorted(glob.glob(ROOT + "/**/*.html", recursive=True))
total = 0
for p in paths:
    hits = check(p)
    total += len(hits)
    if files:
        for name, text in hits:
            print(f"{os.path.relpath(p, ROOT)}: {name}: {text}")
    elif hits:
        print(f"{len(hits):4} {os.path.relpath(p, ROOT)}")
print(f"Мест для правки: {total}")
