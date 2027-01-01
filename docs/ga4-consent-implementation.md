# Consent-Gated GA4 on CreteCycling

Google Analytics 4 is configured as basic opt-in only. The site does not load
Google's tag or send analytics requests before a visitor explicitly accepts.
No choice and rejection both keep analytics off. Accept and reject are presented
as peer choices. The selection is stored in this browser; the persistent
privacy-settings control reopens the dialog so the visitor can change or revoke
it. This describes the implementation and is not a legal-compliance guarantee.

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
