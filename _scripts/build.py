#!/usr/bin/env python3
"""Writes the website in every language from _content/<locale>.md.

Run it after every change: python3 _scripts/build.py
It stops when a language differs from en-US in structure or links.
"""
import html
import json
import re
import sys
from pathlib import Path

import document
import landing

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://vahidgr.github.io/planlisto/"
REFERENCE = "en-US"
# Set this when 1.0 is on sale: the page then offers the app instead of announcing it.
# "https://apps.apple.com/app/id6853476477"
APP_STORE_URL = None
PAGES = ["index", "support", "privacy"]
# App Store locale -> language code for browsers and search engines.
LOCALES = {
    "en-US": "en", "en-GB": "en-GB", "ar-SA": "ar", "de-DE": "de", "es-ES": "es",
    "fr-FR": "fr", "it": "it", "ko": "ko", "nl-NL": "nl", "no": "no",
    "pt-BR": "pt-BR", "pt-PT": "pt-PT", "sv": "sv", "zh-Hans": "zh-Hans",
}
RIGHT_TO_LEFT = {"ar-SA"}

# Used only on the addresses without a language.
FORWARD = """<script>
(function () {
  var locales = %s, page = "%s";
  function find(tag) {
    var exact = locales.filter(function (l) { return l.toLowerCase() === tag; })[0];
    if (exact) return exact;
    var language = tag.split("-")[0];
    if (language === "en") return "en-US";
    if (language === "pt") return tag === "pt" ? "pt-BR" : "pt-PT";
    if (language === "nb" || language === "nn") return "no";
    return locales.filter(function (l) { return l.split("-")[0] === language; })[0];
  }
  var wanted = navigator.languages || [navigator.language || "en"];
  for (var i = 0; i < wanted.length; i++) {
    var locale = find(wanted[i].toLowerCase());
    if (locale) { location.replace("/planlisto/" + locale + "/" + page + location.hash); return; }
  }
})();
</script>
"""


def parse(locale):
    """Returns the labels and, for every page, its title and blocks."""
    labels, pages, page = {}, {}, None
    for line in (ROOT / "_content" / f"{locale}.md").read_text("utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("=== "):
            name, title = line[4:].split(" | ", 1)
            page = pages[name] = {"title": title, "blocks": []}
        elif page is None:
            key, value = line.split(": ", 1)
            labels[key] = value
        else:
            kind, text = "p", line
            if line.startswith("@"):
                kind, text = line.split(" ", 1)
            for mark, name in (("## ", "h2"), ("# ", "h1"), ("- ", "li"), ("~ ", "soft")):
                if line.startswith(mark):
                    kind, text = name, line[len(mark):]
                    break
            anchor = re.search(r" \{#([a-z]+)\}$", text)
            if anchor:
                text = text[:anchor.start()]
            page["blocks"].append((kind, anchor and anchor.group(1), text))
    return labels, pages


def shape(pages):
    """Everything that must be the same in every language."""
    return {name: [(kind, anchor, re.findall(r"\]\(([^)]+)\)", text), text.count("**"))
                   for kind, anchor, text in page["blocks"]] for name, page in pages.items()}


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)


def body(blocks):
    lines, in_list = [], False
    for kind, anchor, text in blocks:
        if (kind == "li") != in_list:
            lines.append("</ul>" if in_list else "<ul>")
            in_list = not in_list
        tag = "p" if kind == "soft" else kind
        attributes = ' class="soft"' if kind == "soft" else f' id="{anchor}"' if anchor else ""
        lines.append(f"<{tag}{attributes}>{inline(text)}</{tag}>")
    if in_list:
        lines.append("</ul>")
    return "\n".join(lines)


def address(locale, page):
    return SITE + (f"{locale}/" if locale else "") + ("" if page == "index" else page)


def render(locale, page, content, forward=False):
    labels, pages = content[locale]
    path = "" if page == "index" else page
    up = "" if forward else "../"
    alternates = "\n".join(
        f'<link rel="alternate" hreflang="{code}" href="{address(other, page)}">' for other, code in LOCALES.items())
    languages = "\n".join(
        f'<a href="{up}{other}/{path}" lang="{code}"'
        + (' dir="rtl"' if other in RIGHT_TO_LEFT else "")
        + (' aria-current="page"' if other == locale and not forward else "")
        + f'>{content[other][0]["name"]}</a>' for other, code in LOCALES.items())
    direction = ' dir="rtl"' if locale in RIGHT_TO_LEFT else ""
    script = FORWARD % (json.dumps(list(LOCALES)), path) if forward else ""
    blocks = pages[page]["blocks"]
    if page == "index":
        texts = {kind[1:]: text for kind, _, text in blocks}
        script += landing.head(texts, address(locale, page), SITE)
        main = landing.body(texts, inline, f"{locale}/" if forward else "", APP_STORE_URL)
    else:
        main = getattr(document, page)(blocks, inline, body)
    current = {page: ' aria-current="page"'}
    return f"""<!doctype html>
<html lang="{LOCALES[locale]}"{direction}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(pages[page]["title"], quote=False)}</title>
<link rel="canonical" href="{address(locale, page)}">
{alternates}
<link rel="alternate" hreflang="x-default" href="{address(None, page)}">
<link rel="icon" href="{up}icon.svg" type="image/svg+xml">
<meta name="theme-color" content="#000000">
<link rel="stylesheet" href="{up}base.css">
<link rel="stylesheet" href="{up}{"landing" if page == "index" else "style"}.css">
<script src="{up}scroll.js"></script>
{script}</head>
<body>
<nav><a class="home" href="./">{landing.ICON}Planlisto</a><a href="support"{current.get("support", "")}>{labels["support"]}</a><a href="privacy"{current.get("privacy", "")}>{labels["privacy"]}</a></nav>
{main}
<footer aria-label="{labels["languages"]}">
{languages}
</footer>
</body>
</html>
"""


def main():
    content = {locale: parse(locale) for locale in LOCALES}
    expected = shape(content[REFERENCE][1])
    problems = []
    for locale, (labels, pages) in content.items():
        if set(labels) != {"name", "support", "privacy", "languages"}:
            problems.append(f"{locale}: labels {sorted(labels)}")
        actual = shape(pages)
        for page in PAGES:
            ours, theirs = actual.get(page, []), expected[page]
            if len(ours) != len(theirs):
                problems.append(f"{locale}/{page}: {len(ours)} blocks instead of {len(theirs)}")
            for index, (one, other) in enumerate(zip(ours, theirs)):
                if one != other:
                    problems.append(f"{locale}/{page} block {index + 1}: {one} instead of {other}")
    if problems:
        sys.exit("\n".join(problems))
    for page in PAGES:
        (ROOT / f"{page}.html").write_text(render(REFERENCE, page, content, forward=True), "utf-8")
        for locale in LOCALES:
            (ROOT / locale).mkdir(exist_ok=True)
            (ROOT / locale / f"{page}.html").write_text(render(locale, page, content), "utf-8")
    print(f"Wrote {len(PAGES) * (len(LOCALES) + 1)} pages in {len(LOCALES)} languages.")


if __name__ == "__main__":
    main()
