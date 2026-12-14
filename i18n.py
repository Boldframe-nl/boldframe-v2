#!/usr/bin/env python3
"""Vertaallaag NL -> EN voor de Boldframe-site.

build.py genereert de Nederlandse pagina's. Voor elke pagina maakt deze module
daarvan een Engelse versie onder /en/, door elk tekstsegment op te zoeken in
i18n/en.json (sleutel = Nederlandse tekst, waarde = Engelse tekst, inclusief
dezelfde inline-HTML). Ontbreekt een vertaling, dan meldt de build dat en
schrijft hij het segment weg in i18n/todo.json.

Nieuwe Nederlandse content = build draaien = lijst met ontbrekende vertalingen
= vertalen in i18n/en.json = opnieuw bouwen.
"""
import json
import os
import re
from bs4 import BeautifulSoup, NavigableString, Tag, Comment, Doctype

ROOT = os.path.dirname(os.path.abspath(__file__))
EN_JSON = os.path.join(ROOT, "i18n", "en.json")
SLUGS_JSON = os.path.join(ROOT, "i18n", "slugs.json")
TODO_JSON = os.path.join(ROOT, "i18n", "todo.json")
SITE_URL = "https://boldframe.nl"

BLOCK = {"div", "p", "ul", "ol", "li", "table", "tr", "td", "th", "thead", "tbody", "h1", "h2", "h3", "h4", "h5", "h6",
         "section", "header", "footer", "details", "summary", "figure", "figcaption", "form", "button", "label",
         "select", "option", "input", "nav", "article", "aside", "dl", "dt", "dd", "svg", "iframe", "textarea",
         "blockquote", "pre", "img", "text", "title", "main", "caption", "g"}
SKIP = {"script", "style", "noscript", "path", "polygon", "circle", "line", "rect", "defs", "pattern", "lineargradient"}
ATTRS = ("alt", "title", "aria-label", "placeholder", "data-label", "data-zero", "data-hi", "data-mid", "data-low", "data-done", "data-hint", "data-lvl")
LETTER = re.compile(r"[A-Za-zÀ-ÿ]")

MONTHS_NL = ["januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus", "september", "oktober", "november", "december"]
MONTHS_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
DATE_RE = re.compile(r"^(\d{1,2}) (" + "|".join(MONTHS_NL) + r") (\d{4})$")


def load(path, default):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return default


EN = load(EN_JSON, {})
SLUGS = load(SLUGS_JSON, {})  # {"/diensten/": "/en/services/", "/insights/<nl-slug>/": "/en/insights/<en-slug>/"}
MISSING = {}


def norm(s):
    return re.sub(r"\s+", " ", s.replace("\xad", "")).strip()


def en_path(path):
    """Nederlands pad (met eindslash) -> Engels pad. Onbekend -> None."""
    if path == "/":
        return "/en/"
    return SLUGS.get(path)


NUM_RE = re.compile(r"[+\u2212-]?\d+,\d+%|\u20ac\d{1,3}(?:\.\d{3})+")


def num_en(k):
    """Kale getallen: decimale komma wordt punt, duizendtal-punt wordt komma."""
    if not NUM_RE.fullmatch(k):
        return None
    if k.startswith("\u20ac"):
        return k.replace(".", ",")
    return k.replace(",", ".")


def tr(key):
    """Vertaal een sleutel. Geeft None terug als er niets te vertalen valt of de vertaling ontbreekt."""
    k = norm(key)
    if not LETTER.search(re.sub(r"<[^>]+>", "", k)):
        return num_en(k) or k
    m = DATE_RE.match(k)
    if m:
        return f"{m.group(1)} {MONTHS_EN[MONTHS_NL.index(m.group(2))]} {m.group(3)}"
    if k in EN:
        v = EN[k]
        return k if v is None else v
    MISSING[k] = True
    return None


def inner(e):
    return "".join(str(c) for c in e.children)


def has_block_desc(e):
    for d in e.descendants:
        if isinstance(d, Tag) and d.name in BLOCK:
            return True
    return False


def has_text(e):
    return bool(LETTER.search(e.get_text()))


def set_inner(e, html):
    e.clear()
    frag = BeautifulSoup(html, "html.parser")
    for c in list(frag.contents):
        e.append(c)


def walk(e, soup, page_path):
    if not isinstance(e, Tag) or e.name in SKIP or e.has_attr("data-i18n-skip"):
        return
    # attributen
    for a in ATTRS:
        v = e.get(a)
        if v and isinstance(v, str) and LETTER.search(v):
            t = tr(v)
            if t is not None:
                e[a] = t
    if e.name == "meta" and e.get("content") and (e.get("name") in ("description", "twitter:title", "twitter:description") or str(e.get("property", "")).startswith("og:")) and e.get("property") not in ("og:url", "og:image", "og:type", "og:locale", "og:site_name"):
        t = tr(e["content"])
        if t is not None:
            e["content"] = t
    if e.name in BLOCK or e.name == "head":
        pass
    if e.name != "[document]" and not has_block_desc(e):
        if has_text(e):
            t = tr(inner(e))
            if t is not None:
                set_inner(e, t)
        elif not e.find(True) and num_en(e.get_text().strip()):
            e.string = num_en(e.get_text().strip())
        return
    for c in list(e.children):
        if isinstance(c, (Comment, Doctype)):
            continue
        if isinstance(c, NavigableString):
            if LETTER.search(str(c)):
                t = tr(str(c))
                if t is not None:
                    c.replace_with(NavigableString(BeautifulSoup(t, "html.parser").get_text()) if "<" not in t else BeautifulSoup(t, "html.parser"))
        else:
            walk(c, soup, page_path)


SKIP_JSON_KEYS = {"@context", "@type", "telephone", "email", "streetAddress", "addressLocality",
                  "addressCountry", "datePublished", "dateModified", "@id", "position"}


def en_url_str(u):
    if not u.startswith(SITE_URL):
        return u
    p = u[len(SITE_URL):] or "/"
    q = en_path(p)
    return SITE_URL + q if q else u


def tr_json(o, key=None):
    if key == "inLanguage":
        return "en"
    if isinstance(o, str) and o.startswith("http"):
        return en_url_str(o)
    if isinstance(o, dict):
        return {k: (v if k in SKIP_JSON_KEYS else tr_json(v, k)) for k, v in o.items()}
    if isinstance(o, list):
        return [tr_json(x, key) for x in o]
    if isinstance(o, str) and " " in o and LETTER.search(o) and not o.startswith("http"):
        t = tr(o)
        return o if t is None else BeautifulSoup(t, "html.parser").get_text()
    return o


def rewrite_href(h):
    if not h or not h.startswith("/") or h.startswith("//"):
        return h
    m = re.match(r"^([^#?]*)([#?].*)?$", h)
    path, rest = m.group(1), m.group(2) or ""
    if path in ("/assets/", ) or path.startswith("/assets/") or path.endswith((".xlsx", ".pdf", ".png", ".jpg", ".ico", ".txt", ".xml")):
        return h
    if path == "" or path.startswith("/en/"):
        return h
    t = en_path(path)
    if t is None:
        MISSING["__path__ " + path] = True
        return h
    return t + rest


def to_english(html, nl_path):
    """Maak van een gegenereerde NL-pagina de EN-pagina."""
    soup = BeautifulSoup(html, "html.parser")
    en_url = SITE_URL + en_path(nl_path)
    nl_url = SITE_URL + nl_path
    # json-ld
    for s in soup.find_all("script", type="application/ld+json"):
        data = json.loads(s.string)
        data = tr_json(data)
        s.string = json.dumps(data, ensure_ascii=False)
    sw = soup.find("a", attrs={"data-lang-switch": True})
    if sw:
        sw["href"] = nl_path
        sw["hreflang"] = "nl"
        sw["lang"] = "nl"
        sw["aria-label"] = "Nederlandse versie"
        sw.string = "NL"
        sw.parent["data-i18n-skip"] = "1"
    walk(soup, soup, nl_path)
    for e in soup.find_all(attrs={"data-i18n-skip": True}):
        del e["data-i18n-skip"]
    # links
    for a in soup.find_all(["a", "link"]):
        if a.has_attr("data-lang-switch"):
            continue
        if a.get("href") and a.get("rel") != ["alternate"] and a.get("rel") != ["canonical"]:
            a["href"] = rewrite_href(a["href"])
    for f in soup.find_all("form"):
        if f.get("action"):
            f["action"] = rewrite_href(f["action"])
    for td in soup.select(".tbl td"):
        t = td.get_text()
        if re.fullmatch(r"\d+,\d+%?", t):
            td.string = t.replace(",", ".")
    html_tag = soup.find("html")
    html_tag["lang"] = "en"
    can = soup.find("link", rel="canonical")
    if can:
        can["href"] = en_url
    for p in soup.find_all("meta", property="og:url"):
        p["content"] = en_url
    for p in soup.find_all("meta", property="og:locale"):
        p["content"] = "en_US"
    for i in soup.find_all("input", attrs={"name": "locale"}):
        i["value"] = "en"
    nav = soup.find("nav")
    if nav:
        nav["aria-label"] = "Main menu"
    return str(soup)


def save_missing():
    os.makedirs(os.path.dirname(TODO_JSON), exist_ok=True)
    keys = [k for k in MISSING if not k.startswith("__path__")]
    paths = [k for k in MISSING if k.startswith("__path__")]
    with open(TODO_JSON, "w", encoding="utf-8") as f:
        json.dump(keys, f, ensure_ascii=False, indent=0)
    return keys, paths


def translate_xlsx(src, dst):
    """Maak een Engelse kopie van een Excel-sjabloon: alle tekstcellen (geen formules) gaan via en.json."""
    import openpyxl
    wb = openpyxl.load_workbook(src)
    for ws in wb:
        for row in ws.iter_rows():
            for c in row:
                v = c.value
                if isinstance(v, str) and not v.startswith("="):
                    if "boldframe.nl/onderzoek/" in v:
                        c.value = v.replace("boldframe.nl/onderzoek/", "boldframe.nl/en/research/")
                        continue
                    t = tr(v)
                    if t is not None:
                        c.value = BeautifulSoup(t, "html.parser").get_text()
        for tbl in ws.tables.values():
            for i, col in enumerate(tbl.tableColumns):
                cell = ws.cell(row=1, column=tbl.ref and openpyxl.utils.cell.range_boundaries(tbl.ref)[0] + i)
                col.name = str(cell.value)
        for ch in ws._charts:
            try:
                for p in ch.title.tx.rich.p:
                    for r in (p.r or []):
                        t = tr(r.t)
                        if t is not None:
                            r.t = t
            except AttributeError:
                pass
    new_title = tr(wb.worksheets[0].title)
    if new_title:
        wb.worksheets[0].title = new_title
    wb.save(dst)
