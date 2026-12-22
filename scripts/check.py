#!/usr/bin/env python3
"""Проверка сайта перед публикацией: python3 -I scripts/check.py

Ошибки (код выхода 1): битая ссылка, картинка или #якорь; повтор id; картинка без alt;
нет title, description, lang или viewport; не один h1; одинаковые title или description;
страница, на которую никто не ссылается; расхождение с sitemap.xml; неполный перевод ru/en/he.
Страницы-перенаправления (meta refresh) и файл подтверждения Google проверяются только на ссылки.
"""
import os
import re
import sys
from collections import Counter, defaultdict
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ("ru", "en", "he")
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.refs = Counter(), []
        self.title, self.in_title = "", False
        self.description = self.lang = None
        self.viewport = self.redirect = False
        self.h1 = self.no_alt = 0
        self.groups = defaultdict(list)  # родительский элемент -> языки span'ов внутри него
        self.stack, self.count = [0], 0
        self.i18n = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.count += 1
        if a.get("id"):
            self.ids[a["id"]] += 1
        self.refs += [a[k] for k in ("href", "src") if a.get(k)]
        if tag == "img" and "alt" not in a:
            self.no_alt += 1
        self.h1 += tag == "h1"
        if tag == "title":
            self.in_title = True
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "meta":
            name = (a.get("name") or "").lower()
            if name == "description":
                self.description = a.get("content")
            self.viewport |= name == "viewport"
            self.redirect |= (a.get("http-equiv") or "").lower() == "refresh"
        line = self.getpos()[0]
        for lang in LANGS:
            if "l-" + lang in (a.get("class") or "").split():
                self.groups[self.stack[-1]].append((lang, line))
        for prefix in ("data-", "data-alt-"):
            have = [lang for lang in LANGS if a.get(prefix + lang)]
            if have and len(have) < 3:
                self.i18n.append((line, f"<{tag}> {prefix}*: есть только {', '.join(have)}"))
        if tag not in VOID:
            self.stack.append(self.count)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if tag not in VOID and len(self.stack) > 1:
            self.stack.pop()

    def handle_data(self, data):
        if self.in_title:
            self.title += data

    def untranslated(self):
        for spans in self.groups.values():
            n = Counter(lang for lang, _ in spans)
            if len({n[lang] for lang in LANGS}) > 1:
                yield spans[0][1], "span'ы: " + ", ".join(f"{lang} {n[lang]}" for lang in LANGS)
        yield from self.i18n


def target_of(page, path):
    base = ROOT + "/" if path.startswith("/") else os.path.dirname(page)
    t = os.path.normpath(os.path.join(base, path.lstrip("/") if path.startswith("/") else path))
    if os.path.isdir(t):
        t = os.path.join(t, "index.html")
    elif not os.path.exists(t) and os.path.exists(t + ".html"):
        t += ".html"
    return t


pages = {}
for folder, dirs, files in os.walk(ROOT):
    dirs[:] = [d for d in dirs if not d.startswith(".") and d != "node_modules"]
    for name in files:
        if name.endswith(".html"):
            path = os.path.join(folder, name)
            page = Page()
            with open(path, encoding="utf-8") as fh:
                page.feed(fh.read())
            pages[path] = page

errors, linked = [], set()
rel = lambda p: os.path.relpath(p, ROOT)
for path, page in pages.items():
    for ref in page.refs:
        url = urlsplit(ref)
        if url.scheme or url.netloc or ref.startswith("/_vercel/"):
            continue
        t = target_of(path, unquote(url.path)) if url.path else path
        if not os.path.exists(t):
            errors.append(f"{rel(path)}: битая ссылка {ref}")
            continue
        if t != path:
            linked.add(t)
        if url.fragment and t in pages and unquote(url.fragment) not in pages[t].ids:
            errors.append(f"{rel(path)}: нет якоря {ref}")

full = {p: g for p, g in pages.items() if not g.redirect and not re.match(r"google[0-9a-f]+\.html$", rel(p))}
for path, page in full.items():
    r = rel(path)
    errors += [f"{r}: id «{i}» повторяется" for i, n in page.ids.items() if n > 1]
    errors += [f"{r}, строка {line}: перевод неполный, {what}" for line, what in page.untranslated()]
    if page.no_alt:
        errors.append(f"{r}: картинок без alt: {page.no_alt}")
    if page.h1 != 1:
        errors.append(f"{r}: заголовков h1: {page.h1}")
    for ok, what in ((page.title.strip(), "title"), (page.description, "description"), (page.lang, "lang"), (page.viewport, "viewport")):
        if not ok:
            errors.append(f"{r}: нет {what}")
    if path not in linked and r != "index.html":
        errors.append(f"{r}: на страницу никто не ссылается")

for what, get in (("title", lambda g: g.title.strip()), ("description", lambda g: g.description)):
    same = defaultdict(list)
    for path, page in full.items():
        if get(page):
            same[get(page)].append(rel(path))
    errors += [f"одинаковый {what}: {', '.join(v)}" for v in same.values() if len(v) > 1]

with open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8") as fh:
    listed = {target_of(ROOT, unquote(urlsplit(u).path) or "/") for u in re.findall(r"<loc>\s*(.*?)\s*</loc>", fh.read())}
errors += [f"sitemap.xml: нет такой страницы {rel(p)}" for p in sorted(listed) if p not in pages]
errors += [f"sitemap.xml: не внесена {rel(p)}" for p in sorted(full) if p not in listed]

for e in errors:
    print("✗", e)
print(f"Страниц: {len(pages)}. " + (f"Ошибок: {len(errors)}." if errors else "Ошибок нет."))
sys.exit(bool(errors))
