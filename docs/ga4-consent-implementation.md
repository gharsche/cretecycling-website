# Consent-Gated GA4 on CreteCycling

Google Analytics 4 uses **basic Consent Mode**. Before consent, the Google tag is
not loaded and no analytics request is sent. On acceptance, the site loads GA4
and updates consent to grant `analytics_storage`; rejection or withdrawal keeps
analytics denied. The default consent state also denies `ad_storage`,
`ad_user_data`, and `ad_personalization`. No cookieless pings are sent before
consent, and GA4 cannot report visits from people who decline. This describes
the implementation; it is not a legal-compliance guarantee.

## Source and build

- `src/automation/consent-banner.html` is the canonical complete HTML/CSS/JS
  fragment; it is inserted before the closing body tag.
- `scripts/inject_consent_banner.py` deterministically replaces any old managed
  fragment and injects one current copy into every public HTML file under
  `website/`, excluding Google's ownership-verification HTML.
- CI and the Pages deployment rebuild localized routes and legal pages before
  injection, so generated output has the same behavior as source pages.
- Privacy text is maintained in `docs/{,en/,el/}datenschutz.md` and rendered by
  `scripts/build_legal.py`.

Measurement ID: `G-TQ35BK4FQ4` (property `537296275`, stream `14862458429`).

## Local verification

Run from the repository root:

```sh
python3 scripts/build_localized_home.py
python3 scripts/build_legal.py
python3 scripts/inject_consent_banner.py
python3 -m unittest discover -s tests -q
```

The injector is idempotent. Runtime consent behavior should be checked in a
fresh isolated browser profile: confirm no Google requests with no choice or
rejection, and requests only after acceptance. Never change a visitor's saved
choice without their action.
