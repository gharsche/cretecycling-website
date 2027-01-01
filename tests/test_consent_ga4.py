from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
WEBSITE = ROOT / "website"
MEASUREMENT_ID = "G-TQ35BK4FQ4"


class ConsentGa4Tests(unittest.TestCase):
    def test_every_public_html_page_has_one_opt_in_banner_and_settings_control(self):
        pages = sorted(
            page for page in WEBSITE.rglob("*.html")
            if page.name != "google3519a2127877618f.html"
        )
        self.assertGreater(len(pages), 0)
        for page in pages:
            with self.subTest(page=page.relative_to(WEBSITE)):
                source = page.read_text(encoding="utf-8")
                self.assertEqual(source.count('id="cc-consent-banner"'), 1)
                self.assertEqual(source.count('id="cc-consent-settings"'), 1)
                self.assertEqual(source.count(MEASUREMENT_ID), 1)
                self.assertNotIn("G-XXXXXXXXXX", source)
                self.assertIn("cc-consent-accept", source)
                self.assertIn("cc-consent-reject", source)
                self.assertIn("cc-consent-revoke", source)
                self.assertIn("cc-ga4-consent", source)

    def test_injector_is_explicitly_part_of_the_canonical_build(self):
        workflow = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        deploy = (ROOT / ".github/workflows/deploy-pages.yml").read_text(encoding="utf-8")
        self.assertIn("scripts/inject_consent_banner.py", workflow)
        self.assertNotIn('paths:', deploy)


if __name__ == "__main__":
    unittest.main()
