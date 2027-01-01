"""python3 -m unittest discover -s _scripts -p 'test_*.py'"""
import html.parser
import json
import re
import shutil
import subprocess
import unittest
import unittest.mock

import build


class Page(html.parser.HTMLParser):
    VOID = {"meta", "link", "img"}

    def __init__(self, path):
        super().__init__()
        self.sources = []
        self.links, self.ids, self.open, self.attributes = [], set(), [], {}
        self.feed(path.read_text("utf-8"))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.attributes.setdefault(tag, attrs)
        if "href" in attrs:
            self.links.append(attrs["href"])
        if "src" in attrs:
            self.sources.append(attrs["src"])
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag not in self.VOID:
            self.open.append(tag)

    def handle_endtag(self, tag):
        assert self.open.pop() == tag, tag


def file_for(path):
    return path / "index.html" if path.is_dir() else path if path.suffix else path.with_suffix(".html")


class BuildTests(unittest.TestCase):
    def pages(self):
        for folder in ["", *build.LOCALES]:
            for page in build.PAGES:
                yield folder, page, build.ROOT / folder / f"{page}.html"

    def test_every_page_is_well_formed_and_every_link_leads_somewhere(self):
        for folder, page, path in self.pages():
            parsed = Page(path)
            self.assertEqual(parsed.open, [], path)
            for link in parsed.links:
                if link.startswith(build.SITE):
                    target = build.ROOT / link[len(build.SITE):]
                elif re.match(r"https:|mailto:", link):
                    continue
                else:
                    target = path.parent / link.split("#")[0]
                target = file_for(target)
                self.assertTrue(target.exists(), f"{path}: {link}")
                if "#" in link:
                    self.assertIn(link.split("#")[1], Page(target).ids)

    def test_every_page_names_its_language(self):
        for folder, page, path in self.pages():
            attributes = Page(path).attributes["html"]
            self.assertEqual(attributes["lang"], build.LOCALES[folder or "en-US"])
            self.assertEqual(attributes.get("dir"), "rtl" if folder == "ar-SA" else None)

    def test_built_pages_match_the_texts(self):
        content = {locale: build.parse(locale) for locale in build.LOCALES}
        for folder, page, path in self.pages():
            expected = build.render(folder or "en-US", page, content, forward=not folder)
            self.assertEqual(path.read_text("utf-8"), expected, path)

    def test_every_page_loads_only_its_own_files(self):
        for folder, page, path in self.pages():
            sources = Page(path).sources
            self.assertEqual(any("images/" in source for source in sources), page == "index")
            for source in sources:
                self.assertTrue((path.parent / source).is_file(), f"{path}: {source}")
                self.assertEqual("images/" in source, source.endswith(".webp"))
                if "images/" in source:
                    self.assertEqual((path.parent / source).resolve().parent.parent.name, folder or "en-US")

    def test_the_store_button_appears_once_the_app_has_an_address(self):
        content = {locale: build.parse(locale) for locale in build.LOCALES}
        address = "https://apps.apple.com/app/id6853476477"
        for url in (None, address):
            with unittest.mock.patch.object(build, "APP_STORE_URL", url):
                page = build.render("it", "index", content)
            self.assertEqual(page.count(f'href="{address}"'), 2 if url else 0)
            self.assertEqual("Presto su App Store" in page, not url)

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_scenes_follow_the_scroll_position_unless_motion_is_reduced(self):
        for kind, still, top, expected in [
                ("pin", False, 0, 0), ("pin", False, -500, 0.5), ("pin", False, -5000, 1), ("pin", True, -500, None),
                ("leave", False, 0, 0), ("leave", False, -720, 0.5), ("leave", False, -5000, 1),
                ("pass", False, 680, 0), ("pass", False, -5000, 1)]:
            code = """
              var p = null, motion = false, frames = [], ready;
              var scene = {dataset: {scene: "%s"}, getBoundingClientRect: () => ({top: %d, height: 1800}),
                           style: {setProperty: (name, value) => { p = value; }}};
              var question = {tagName: "DETAILS", open: false};
              globalThis.location = {hash: "#subscribe"};
              var words = {textContent: "a b c d e f g h i", style: {setProperty() {}}, appendChild() {}};
              globalThis.innerHeight = 800;
              globalThis.matchMedia = () => ({matches: %s, addEventListener() {}});
              globalThis.requestAnimationFrame = f => frames.push(f);
              globalThis.addEventListener = () => {};
              globalThis.IntersectionObserver = class { observe() {} };
              globalThis.document = {
                documentElement: {lang: "en", classList: {toggle: (_, on) => { motion = on; }, contains: () => motion}},
                addEventListener: (_, f) => { ready = f; }, getElementById: id => id === "subscribe" ? question : null,
                querySelectorAll: s => s === "[data-scene]" ? [scene] : s === ".statement p" ? [words] : [],
                createElement: () => ({style: {setProperty() {}}})};
              %s
              ready(); while (frames.length) frames.shift()(); console.log(JSON.stringify([p && Number(p), question.open]));
            """ % (kind, top, json.dumps(still), (build.ROOT / "scroll.js").read_text("utf-8"))
            result = subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True).stdout
            self.assertEqual(json.loads(result), [expected, True])

    def test_support_and_privacy_keep_every_text(self):
        for locale in build.LOCALES:
            _, pages = build.parse(locale)
            for page in ("support", "privacy"):
                built = (build.ROOT / locale / f"{page}.html").read_text("utf-8")
                place = 0
                for _, _, text in pages[page]["blocks"]:
                    place = built.find(build.inline(text), place) + 1
                    self.assertTrue(place, f"{locale} {page}: {text}")
            headings = sum(kind == "h2" for kind, _, _ in pages["support"]["blocks"])
            self.assertEqual((build.ROOT / locale / "support.html").read_text("utf-8").count("<details"), headings)

    def test_a_missing_paragraph_changes_the_shape(self):
        pages = build.parse("it")[1]
        pages["support"]["blocks"].pop()
        self.assertNotEqual(build.shape(pages), build.shape(build.parse("en-US")[1]))

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_addresses_without_a_language_forward_to_the_visitors_language(self):
        cases = {
            ("es-MX", "en"): "es-ES", ("de-AT",): "de-DE", ("fr-CA",): "fr-FR", ("it-IT",): "it",
            ("nb-NO",): "no", ("nn",): "no", ("pt",): "pt-BR", ("pt-BR",): "pt-BR", ("pt-AO",): "pt-PT",
            ("zh-CN",): "zh-Hans", ("ar",): "ar-SA", ("en-GB",): "en-GB", ("en-AU",): "en-US",
            ("fa-IR", "sv-SE"): "sv", ("fa-IR",): None,
        }
        script = re.search(r"<script>(.*?)</script>", (build.ROOT / "support.html").read_text("utf-8"), re.S)[1]
        for languages, locale in cases.items():
            code = (f"var navigator = {{languages: {json.dumps(languages)}}}, went = '';"
                    "var location = {hash: '#subscribe', replace: function (a) { went = a; }};"
                    f"(function () {{ {script} }})(); console.log(went);")
            code = code.replace("var navigator", "var nav").replace("navigator.", "nav.")
            went = subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True).stdout.strip()
            self.assertEqual(went, f"/planlisto/{locale}/support#subscribe" if locale else "", languages)


if __name__ == "__main__":
    unittest.main()
