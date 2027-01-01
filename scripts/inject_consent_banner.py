#!/usr/bin/env python3
"""Deterministically add the shared opt-in GA4 controls to public HTML output."""

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
WEBSITE = ROOT / "website"
TEMPLATE = ROOT / "src" / "automation" / "consent-banner.html"
START = "<!-- CC_GA4_CONSENT_BEGIN -->"
END = "<!-- CC_GA4_CONSENT_END -->"


def inject(page: str, fragment: str, path: Path) -> str:
    """Replace any previously managed fragment and add exactly one copy."""
    managed = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    page = managed.sub("", page)
    legacy = re.compile(
        r'<div id="cookie-consent-banner".*?'
        r"function loadAnalytics\(\).*?</script>", re.S
    )
    page = legacy.sub("", page)
    if path.name == "google3519a2127877618f.html":
        return page
    if page.count("</body>") != 1:
        raise ValueError(f"expected one closing body tag in {path}")
    return page.replace("</body>", fragment + "\n</body>", 1)


def main() -> None:
    fragment = TEMPLATE.read_text(encoding="utf-8").strip()
    if fragment.count(START) != 1 or fragment.count(END) != 1:
        raise ValueError("consent template must have exactly one pair of markers")
    for path in sorted(WEBSITE.rglob("*.html")):
        original = path.read_text(encoding="utf-8")
        updated = inject(original, fragment, path)
        if updated != original:
            path.write_text(updated, encoding="utf-8")
            print(f"updated {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
