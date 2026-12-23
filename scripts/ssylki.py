#!/usr/bin/env python3
"""Имена и документы без ссылки: python3 -I scripts/ssylki.py [файлы]

Правило владельца: каждый человек и каждый документ — со ссылкой. Исключение — повтор в том же
абзаце (пункте списка, ячейке). Не считаются: заголовки, цитаты в «…», имя человека в его
собственной карточке. Это подсказки: имя без карточки или чужой тёзка ссылки не требует.
Без аргументов — сводка по всем страницам.
"""
import glob
import html
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARDS = ("korets/persony/index.html", "eisurowicz/persony.html")
DOC = re.compile(
    r"ревизск\w+ сказк|сказк\w+ (?:18\d\d|\d+ \w+ 18\d\d)|перепис\w+ (?:населения |\d+ \w+ )?18\d\d|списк\w+ (?:\w+ )?(?:\d+ \w+ )?18\d\d"
    r"|метрическ\w+|автобиограф\w+|личн\w+ дел\w+|анкет\w+|письм\w+ внуку|(?:ДАКО|ДАЧкО|ГАКО|ДААРК|ГААРК|ГАЗО|РГАЭ|ГАРФ|ЦГИАК|LVIA|LCVA|KRA)\b",
    re.I)


def russian(s):
    out, i, pat = [], 0, re.compile(r'<span class="l-(?:en|he)"[^>]*>')
    while m := pat.search(s, i):
        out.append(s[i:m.start()])
        depth, i = 1, m.end()
        for t in re.finditer(r"<span\b|</span>", s[m.end():]):
            depth += 1 if t[0] != "</span>" else -1
            if not depth:
                i = m.end() + t.end()
                break
    return "".join(out) + s[i:]


def stem(word):
    return re.sub(r"[аеёиоуыэюяйь]+$", "", word)


def names():
    found = set()
    for page in CARDS:
        s = russian(open(os.path.join(ROOT, page), encoding="utf-8").read())
        for title in re.findall(r'<h2 id="[^"]+"[^>]*>(.*?)</h2>', s, re.S):
            m = re.match(r"([А-ЯЁ][а-яё]{2,})", re.sub(r"<[^>]+>", "", title).strip())
            if m and (len(stem(m[1])) > 2 or m[1] in ("Хая", "Лея", "Ева")):
                found.add(stem(m[1]))
    return found - {"Эйсурович", "Корецк", "Левинсон", "Климов", "Мягков"}


NAMES = names()
END = r"(?:|а|у|е|ы|и|о|я|ю|ь|й|ем|ом|ой|ей|ою|ею|ём|ья|ьи|ье|ью|ия|ии|ию|ией|ие|ею)"


def check(path):
    s = open(path, encoding="utf-8").read()
    s = russian(s[s.find("<main"):s.find("</main>")])
    s = re.sub(r"<(nav|script|style)\b.*?</\1>", "", s, flags=re.S)
    found, own = [], ""
    for m in re.finditer(r"<(h[1-6]|p|li|td|figcaption)\b[^>]*>(.*?)(?=</\1>|<(?:p|li|td|ul|ol|h[1-6])\b)", s, re.S):
        tag, body = m[1], m[2]
        if tag[0] == "h":
            if tag == "h2" or tag == "h1":
                own = re.sub(r"<[^>]+>", "", body)
            continue
        linked = " ".join(re.findall(r"<a\b.*?</a>", body, re.S))
        linked_text = re.sub(r"<[^>]+>", " ", linked)
        free = re.sub(r"<[^>]+>", "", re.sub(r"<a\b.*?</a>", "§", body, flags=re.S))
        free = re.sub(r"«[^»]*»|“[^”]*”", "«»", html.unescape(free))
        text = " ".join(re.sub(r"<[^>]+>", "", html.unescape(body)).split())
        seen = set()
        for w in re.findall(r"\b(?!Лини)[А-ЯЁ][а-яё]+\b", free):
            for n in NAMES:
                if n not in seen and re.fullmatch(n + END, w):
                    seen.add(n)
                    rx = r"\b" + n + END + r"\b"
                    if not re.search(rx, linked_text) and not re.search(rx, own):
                        found.append((f"имя {w}", text[:110]))
        if DOC.search(free) and not re.search(r'href="(?![^"]*persony)(?!#)', linked):
            found.append((f"документ «{DOC.search(free)[0]}»", text[:110]))
    return found


if __name__ == "__main__":
    files, total = sys.argv[1:], 0
    for p in files or sorted(glob.glob(ROOT + "/**/*.html", recursive=True)):
        hits = check(p)
        total += len(hits)
        if files:
            for what, text in hits:
                print(f"{os.path.relpath(p, ROOT)}: {what}: {text}")
        elif hits:
            print(f"{len(hits):4} {os.path.relpath(p, ROOT)}")
    print(f"Без ссылки: {total}")
