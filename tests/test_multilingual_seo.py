import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEBSITE = ROOT / "website"
BASE = "https://cretecycling.eu"
LANG_ROUTES = {
    "de": ("/", WEBSITE / "index.html"),
    "en": ("/en/", WEBSITE / "en" / "index.html"),
    "el": ("/el/", WEBSITE / "el" / "index.html"),
}


class HeadParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_head = False
        self.html_lang = None
        self.canonicals = []
        self.alternates = {}
        self.redirects = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "html":
            self.html_lang = attrs.get("lang")
        if tag == "head":
            self.in_head = True
        if self.in_head and tag == "link":
            if attrs.get("rel") == "canonical":
                self.canonicals.append(attrs.get("href"))
            if attrs.get("rel") == "alternate" and attrs.get("hreflang"):
                self.alternates[attrs["hreflang"]] = attrs.get("href")
        if self.in_head and tag == "meta" and attrs.get("http-equiv", "").lower() == "refresh":
            self.redirects.append(attrs.get("content"))

    def handle_endtag(self, tag):
        if tag == "head":
            self.in_head = False


class MultilingualSeoTest(unittest.TestCase):
    def test_each_language_has_a_real_self_canonical_page_and_matching_alternates(self):
        expected = {"de": BASE + "/", "en": BASE + "/en/", "el": BASE + "/el/"}
        expected["x-default"] = BASE + "/"
        expected_locales = {"de": "de_DE", "en": "en_GB", "el": "el_GR"}
        for lang, (route, path) in LANG_ROUTES.items():
            with self.subTest(lang=lang):
                self.assertTrue(path.is_file(), f"missing localized page for {lang}")
                parser = HeadParser()
                parser.feed(path.read_text(encoding="utf-8"))
                self.assertEqual(parser.html_lang, lang)
                self.assertEqual(parser.canonicals, [BASE + route])
                self.assertEqual(parser.alternates, expected)
                self.assertFalse(parser.redirects, "localized landing page must not be a redirect shell")
                content = path.read_text(encoding="utf-8")
                self.assertIn(f'<meta property="og:locale" content="{expected_locales[lang]}">', content)
                self.assertEqual(content.count('rel="canonical"'), 1)
                self.assertIn(f'<meta property="og:url" content="{BASE + route}">', content)
                self.assertNotRegex(content, r'(?i)name="description" content="[^"]*language redirect')
                description = re.search(r'<meta name="description" content="([^"]*)">', content)
                self.assertIsNotNone(description)
                expected_request_text = {"de": "unverbindlicher Anfrage", "en": "non-binding booking request"}.get(lang)
                if expected_request_text:
                    if lang == "de":
                        self.assertIn("unverbindlicher anfrage", description.group(1).casefold())
                    else:
                        self.assertIn(expected_request_text.casefold(), description.group(1).casefold())
                else:
                    self.assertIn("35 €", description.group(1))
                self.assertNotIn("instant booking", description.group(1).casefold())
                self.assertNotIn("sofortbuchung", description.group(1).casefold())
                self.assertNotIn("book online today", description.group(1).casefold())
                self.assertIn("€25" if lang == "en" else "25 €", description.group(1))
                main = content.split('<main id="top">', 1)[1].split("<footer>", 1)[0]
                balanced_copy = {
                    "de": {
                        "title": "Fahrradverleih Kreta &amp; Radtouren in Sissi | CreteCycling",
                        "description": "E-Bike ab 35 €",
                        "headline": "Mit dem Rad Kreta entdecken.",
                        "body": "Mountainbikes ab 25 € pro Tag",
                        "cta": "unverbindlich eine Tour an",
                    },
                    "en": {
                        "title": "Bike rental in Crete &amp; guided tours | CreteCycling",
                        "description": "non-binding booking request",
                        "headline": "See Crete from the saddle.",
                        "body": "Mountain bikes from €25 per day",
                        "cta": "non-binding request",
                    },
                    "el": {
                        "title": "CreteCycling | Ενοικίαση ποδηλάτων στην Κρήτη",
                        "description": "E-bike 35 € / ημέρα",
                        "headline": "Ανακάλυψε την Κρήτη με ποδήλατο.",
                        "body": "mountain bike 25 € την ημέρα",
                        "cta": "αίτημα κράτησης",
                    },
                }[lang]
                self.assertIn(balanced_copy["title"], content)
                if lang == "el":
                    self.assertIn("35 €", description.group(1))
                else:
                    self.assertIn(balanced_copy["description"].casefold(), description.group(1).casefold())
                headline = re.search(r'<h1[^>]*>(.*?)</h1>', main, re.S)
                self.assertIsNotNone(headline)
                self.assertIn(balanced_copy["headline"], re.sub(r"<[^>]+>", "", headline.group(1)))
                self.assertIn(balanced_copy["body"].casefold(), main.casefold())
                if lang == "el":
                    self.assertIn("αίτημα κράτησης".casefold(), main.casefold())
                else:
                    self.assertIn(balanced_copy["cta"].casefold(), main.casefold())
                if lang == "de":
                    continue
                self.assertIn('type="date"', main)
                self.assertIn('name="from"', main)
                self.assertIn('name="to"', main)
                scripts = re.findall(r'<script>(.*?)</script>', content, re.S)
                self.assertTrue(scripts)
                self.assertTrue(any(
                    'div[data-for="rental"] > .f2:nth-of-type(2) label' in script
                    for script in scripts
                ))
                if lang == "en":
                    self.assertIn("Mountain bike", main)
                    self.assertIn("non-binding request", main)
                    self.assertNotIn("Instant booking", main)
                    self.assertNotIn("Rad fahren, wo Kreta", main)
                    self.assertNotIn("Fahrradverleih", main)
                elif lang == "el":
                    self.assertIn("E-bike 35 €", main)
                    self.assertIn("25 € την ημέρα", main)
                    self.assertNotIn("Rad fahren, wo Kreta", main)
                    self.assertNotIn("Fahrradverleih", main)

    def test_sitemaps_list_real_canonical_language_routes(self):
        expected = {BASE + route for route, _ in LANG_ROUTES.values()}
        xml = (WEBSITE / "sitemap.xml").read_text(encoding="utf-8")
        text = (WEBSITE / "sitemap.txt").read_text(encoding="utf-8")
        for url in expected:
            with self.subTest(url=url):
                self.assertIn(f"<loc>{url}</loc>", xml)
                self.assertIn(url, text.splitlines())
        self.assertNotIn(BASE + "/?lang=en", xml + text)
        self.assertNotIn(BASE + "/?lang=el", xml + text)

    def test_localized_landing_urls_are_not_query_string_redirects(self):
        for lang in ("en", "el"):
            path = WEBSITE / lang / "index.html"
            source = path.read_text(encoding="utf-8")
            self.assertNotRegex(source, r"(?i)<meta[^>]+http-equiv=[\"']refresh")
            self.assertNotIn("location.replace(", source)
            self.assertNotIn("?lang=", source)

    def test_nested_localized_pages_use_root_relative_shared_assets(self):
        for lang in ("en", "el"):
            source = (WEBSITE / lang / "index.html").read_text(encoding="utf-8")
            self.assertIn('href="/assets/favicon-64.jpg"', source)
            self.assertIn('src="/assets/logo-cretecycling.jpg"', source)
            self.assertIn('href="/blog/"', source)


if __name__ == "__main__":
    unittest.main()
