#!/usr/bin/env python3
"""Build crawlable localized homepage routes from the shared DE/EN/EL master."""

from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEBSITE = ROOT / "website"
BASE = "https://cretecycling.eu"
ALTERNATES = (
    f'<link rel="alternate" hreflang="de" href="{BASE}/">\n'
    f'<link rel="alternate" hreflang="en" href="{BASE}/en/">\n'
    f'<link rel="alternate" hreflang="el" href="{BASE}/el/">\n'
    f'<link rel="alternate" hreflang="x-default" href="{BASE}/">'
)

LOCALIZED = {
    "en": {
        "route": "/en/",
        "title": "Bike rental & tours in Sissi, Crete | CreteCycling",
        "description": "Bike rental, guided cycling tours and workshops by the sea in Sissi, Crete. E-bikes from €35/day, small groups, local guides.",
        "og_title": "Bike rental & tours in Sissi, Crete | CreteCycling",
        "og_description": "E-bike rental from €35/day, guided tours and workshops in Sissi. Small groups with local guides.",
        "locale": "en_GB",
        "image_alt": "CreteCycling — bike rental and tours in Sissi, Crete",
    },
    "el": {
        "route": "/el/",
        "title": "Ενοικίαση ποδηλάτων στη Σίσι, Κρήτη | CreteCycling",
        "description": "Ενοικίαση ποδηλάτων, οργανωμένες περιηγήσεις και εργαστήρια δίπλα στη θάλασσα στη Σίσι της Κρήτης. E-bike από 35 €/ημέρα, μικρές ομάδες, τοπικοί οδηγοί.",
        "og_title": "Ενοικίαση ποδηλάτων στη Σίσι, Κρήτη | CreteCycling",
        "og_description": "E-bike από 35 €/ημέρα, οργανωμένες περιηγήσεις και εργαστήρια στη Σίσι. Μικρές ομάδες με τοπικούς οδηγούς.",
        "locale": "el_GR",
        "image_alt": "CreteCycling — ενοικίαση ποδηλάτων και περιηγήσεις στη Σίσι, Κρήτη",
    },
}


def replace_once(text: str, pattern: str, replacement: str, label: str) -> str:
    result, count = re.subn(pattern, lambda _match: replacement, text, count=1, flags=re.I | re.S)
    if count != 1:
        raise ValueError(f"expected exactly one {label}; found {count}")
    return result


def build_page(master: str, lang: str, data: dict[str, str]) -> str:
    value = lambda key: html.escape(data[key], quote=True)
    page = master
    replacements = (
        (r'<html lang="[^"]+">', f'<html lang="{lang}">', "html language"),
        (r'<title>.*?</title>', f'<title>{value("title")}</title>', "title"),
        (r'<meta name="description" content="[^"]*">',
         f'<meta name="description" content="{value("description")}">', "description"),
        (r'<meta property="og:title" content="[^"]*">',
         f'<meta property="og:title" content="{value("og_title")}">', "Open Graph title"),
        (r'<meta property="og:description" content="[^"]*">',
         f'<meta property="og:description" content="{value("og_description")}">', "Open Graph description"),
        (r'<meta property="og:url" content="[^"]*">',
         f'<meta property="og:url" content="{BASE}{data["route"]}">', "Open Graph URL"),
        (r'<meta property="og:image:alt" content="[^"]*">',
         f'<meta property="og:image:alt" content="{value("image_alt")}">', "Open Graph image alt"),
        (r'<meta name="twitter:title" content="[^"]*">',
         f'<meta name="twitter:title" content="{value("og_title")}">', "Twitter title"),
        (r'<meta name="twitter:description" content="[^"]*">',
         f'<meta name="twitter:description" content="{value("og_description")}">', "Twitter description"),
        (r'<meta name="twitter:image:alt" content="[^"]*">',
         f'<meta name="twitter:image:alt" content="{value("image_alt")}">', "Twitter image alt"),
        (r'<link rel="canonical" href="[^"]*">',
         f'<link rel="canonical" href="{BASE}{data["route"]}">', "canonical"),
    )
    for pattern, replacement, label in replacements:
        page = replace_once(page, pattern, replacement, label)

    page = replace_once(
        page,
        r'<meta property="og:locale:alternate" content="[^"]*">\s*'
        r'<meta property="og:locale:alternate" content="[^"]*">',
        "\n".join(
            f'<meta property="og:locale:alternate" content="{locale}">'
            for locale in ("de_DE", "en_GB", "el_GR") if locale != data["locale"]
        ),
        "alternate Open Graph locales",
    )
    page = replace_once(
        page,
        r'<meta property="og:locale" content="[^"]*">',
        f'<meta property="og:locale" content="{data["locale"]}">',
        "Open Graph locale",
    )
    page = replace_once(
        page,
        r'<link rel="alternate" hreflang="de" href="[^"]*">\s*'
        r'<link rel="alternate" hreflang="en" href="[^"]*">\s*'
        r'<link rel="alternate" hreflang="el" href="[^"]*">\s*'
        r'<link rel="alternate" hreflang="x-default" href="[^"]*">',
        ALTERNATES,
        "language alternate set",
    )

    # Shared links/assets need root-relative URLs on nested static routes.
    page = page.replace('href="assets/', 'href="/assets/')
    page = page.replace('src="assets/', 'src="/assets/')
    page = page.replace('href="blog/"', 'href="/blog/"')
    page = page.replace('href="impressum-datenschutz.html', 'href="/impressum-datenschutz.html')
    page = page.replace('href="agb-storno.html', 'href="/agb-storno.html')
    localized_body = (ROOT / "scripts" / "localized-body" / f"{lang}.html").read_text(encoding="utf-8")
    return replace_once(page, r"<body>.*?</body>", "<body>\n" + localized_body + "\n</body>", "body")


def main() -> None:
    master = (WEBSITE / "index.html").read_text(encoding="utf-8")
    for lang, data in LOCALIZED.items():
        destination = WEBSITE / lang / "index.html"
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(build_page(master, lang, data), encoding="utf-8")
        print(f"built {destination.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
