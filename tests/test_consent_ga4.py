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
                self.assertIn("ad_storage: 'denied'", source)
                self.assertIn("ad_user_data: 'denied'", source)
                self.assertIn("ad_personalization: 'denied'", source)
                self.assertNotIn("analytics_storage: 'granted'", source)

    def test_injector_is_explicitly_part_of_the_canonical_build(self):
        workflow = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        deploy = (ROOT / ".github/workflows/deploy-pages.yml").read_text(encoding="utf-8")
        self.assertIn("scripts/inject_consent_banner.py", workflow)
        self.assertNotIn('paths:', deploy)

    def test_shared_template_sets_consent_defaults_before_any_config(self):
        template = (ROOT / "src/automation/consent-banner.html").read_text(encoding="utf-8")
        self.assertLess(
            template.index("window.gtag('consent', 'default', Object.assign({}, deniedConsent, {wait_for_update: 500}))"),
            template.index("window.gtag('config', MEASUREMENT_ID"),
        )
        self.assertIn("window.gtag('consent', 'update'", template)
        self.assertIn("wait_for_update: 500", template)


if __name__ == "__main__":
    unittest.main()
