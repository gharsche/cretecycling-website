# DNS-/Hosting-Status CreteCycling: IONOS und Cloudflare Pages

**Domain:** `cretecycling.eu`
**Stand der Live-Prüfung:** 24.12.2026 (Mailtest ergänzt)
**Pages-Projekt:** `cretecycling-preview`
**Status:** Die Website ist produktiv über Cloudflare Pages erreichbar. Die Nameserver-Delegation zu Cloudflare ist abgeschlossen; Zone, Apex und `www` sind aktiv. Dieses Dokument ersetzt die überholten offenen Cutover-Anweisungen und widersprüchlichen Zwischenstände vom November 2026.

## Kurzüberblick

- **Registrar / E-Mail:** IONOS bleibt Registrar und Mailanbieter (laut Projektstand). Die IONOS-Kontoverwaltung wurde nicht geprüft; ein Ende-zu-Ende-Mailtest an `info@cretecycling.eu` und zurück wurde am 24.12.2026 erfolgreich durchgeführt (Details unten).
- **Autoritatives DNS:** Cloudflare. Zwei unabhängige öffentliche DoH-Resolver lieferten `brodie.ns.cloudflare.com` und `zainab.ns.cloudflare.com`; Cloudflare API meldete die Zone `cretecycling.eu` als **active**.
- **Webhosting:** Cloudflare Pages, Projekt `cretecycling-preview`, verbunden mit GitHub `gharsche/cretecycling-website`, Produktionsbranch `main`, Ausgabeordner `website`.
- **Produktions-Deploy:** erfolgreich, Deployment `f4465cad-16a8-4158-9e0b-c91b9b6fefcb`, Commit `e1e7d6291f4daf4060927b59856a825835e3875b`; Build- und Deploy-Phasen waren erfolgreich. Git-Remote `main` entsprach diesem Commit.
- **Kanonischer Host:** `https://cretecycling.eu`. `www.cretecycling.eu` leitet per HTTP 301 auf den Apex weiter; Pfad und Query-String bleiben erhalten. HTTP leitet auf HTTPS um.
- **E-Mail-DNS und Funktionstest:** Die aktuell gelisteten IONOS-MX-, SPF-, DKIM-, DMARC-, Autodiscover- und Domain-Connect-Records sind in Cloudflare vorhanden. Mail-/Service-CNAMEs sowie MX/TXT sind DNS-only; es wurden keine Mail-DNS-Einträge geändert. Ein Test an `info@cretecycling.eu` wurde von IONOS SMTP mit `refused={}` angenommen; die Antwort von `info@cretecycling.eu` ging im IONOS-Postfach ein und war anhand von Absender, Betreff und `In-Reply-To` der Testnachricht zugeordnet. Damit sind Versand und Rückempfang getestet, nicht jedoch Zustellbarkeit bei weiteren Mailanbietern.

## Verifizierter Zustand am 24.12.2026

### Delegation und DNS

- Google Public DNS und Cloudflare DoH lieferten für `cretecycling.eu` dieselben beiden Cloudflare-Nameserver. Beide Resolver lieferten Apex-A-/AAAA-Antworten über Cloudflare.
- Cloudflare Zone API: Zone `active`, nicht pausiert; Cloudflare meldet DNSSEC `disabled`. Der Parent-DS-Record wurde bei dieser Prüfung nicht separat abgefragt.
- Die Cloudflare-Zone enthielt zehn Einträge:
  - Apex und `www`: CNAME auf `cretecycling-preview.pages.dev`, **proxied**.
  - MX: `mx01.ionos.de` und `mx00.ionos.de`, Priorität 10.
  - Apex-SPF: `v=spf1 include:_spf-eu.ionos.com ~all`.
  - DKIM: `s1-ionos._domainkey` → `s1.dkim.ionos.com`, `s2-ionos._domainkey` → `s2.dkim.ionos.com`.
  - `_dmarc` → `dmarc.ionos.de`; `autodiscover` → `adsredir.ionos.info`; `_domainconnect` → `_domainconnect.ionos.com`.
  - Die Mail-/Service-CNAMEs, MX und TXT sind **DNS-only**.
- Das ist der aktuelle Cloudflare-Zonenbestand, aber kein unabhängiger vollständiger Export der IONOS-Verwaltungsoberfläche. Öffentliche DNS-Antworten allein belegen keine Vollständigkeit des Quellzonenbestands.

### Pages-Projekt und Veröffentlichungen

- Projekt `cretecycling-preview`: Quelle GitHub `gharsche/cretecycling-website`; Branch `main`; Build-Befehl leer; Root-Verzeichnis leer; Ausgabeordner `website`.
- Custom Domains `cretecycling.eu` und `www.cretecycling.eu`: Cloudflare Pages Status **active**, Verifikation und HTTP-Validierung **active**.
- Aktuelle Produktion: Deployment `f4465cad-16a8-4158-9e0b-c91b9b6fefcb` / Kurz-ID `f4465cad`, Commit `e1e7d6291f4daf4060927b59856a825835e3875b`, Stage `deploy: success`, URL `https://f4465cad.cretecycling-preview.pages.dev`.
- Der GitHub-Pages-Spiegel `https://gharsche.github.io/cretecycling-website/` ist zusätzlich weiterhin öffentlich erreichbar. Er ist nicht die konfigurierte Quelle der Cloudflare-Pages-Custom-Domain und wurde nicht deaktiviert.

### HTTP, Weiterleitungen, Sitemap und TLS

- `https://cretecycling.eu/` → HTTP **200**; ausgeliefert von Cloudflare.
- `http://cretecycling.eu/` → **301** nach `https://cretecycling.eu/`.
- `http://www.cretecycling.eu/test/path?x=1` und `https://www.cretecycling.eu/test/path?x=1` → **301** nach `https://cretecycling.eu/test/path?x=1`.
- Cloudflare-Redirect-Regel im aktiven `http_request_dynamic_redirect`-Ruleset: Bedingung `http.host eq "www.cretecycling.eu"`, Status 301, Ziel `https://cretecycling.eu` plus angeforderter Pfad, Query-String erhalten.
- Cloudflare-Einstellung `Always Use HTTPS`: **on**. SSL-Modus: **Full** (nicht `Full (strict)`); DNSSEC: **disabled**. Diese Werte wurden ausgelesen, nicht geändert.
- `https://cretecycling.eu/sitemap.xml` und `/robots.txt`: jeweils HTTP **200**. Sitemap: sechs kanonische Apex-URLs; `robots.txt` verweist auf `https://cretecycling.eu/sitemap.xml`.
- E-Mail-Ende-zu-Ende-Test am 24.12.2026: Testmail an `info@cretecycling.eu` über den konfigurierten IONOS-SMTP-Versand; SMTP-Ergebnis `SENT OK`, `refused={}`. Die Antwort des Nutzers von `info@cretecycling.eu` wurde read-only im IONOS-INBOX-Postfach gefunden; Betreff `AW: CreteCycling E-Mail-Funktionstest`, `In-Reply-To` vorhanden. Versand und Rückempfang bestätigt.
- TLS für Apex und `www`: TLS 1.3, Zertifikate von Google Trust Services, bei der Prüfung gültig; beide Zertifikate hatten Ablaufdatum **11.02.2027**. Erneute Prüfung vor Ablauf einplanen.
- `pages.dev` und GitHub-Pages-Spiegel lieferten bei der Prüfung ebenfalls HTTP 200. Die separaten Kopien bleiben bis zu einer ausdrücklichen Aufräumentscheidung bestehen.

## Noch offen / nicht durch diese Prüfung bestätigt

- **E-Mail-Test:** Ende-zu-Ende-Versand und Rückempfang einer Antwort von `info@cretecycling.eu` wurden am 24.12.2026 nachgewiesen (siehe oben). Nicht getestet wurden die Zustellbarkeit bei allen Empfängerprovidern und alle möglichen Absender.
- **IONOS-Kontostatus:** IONOS-Oberfläche, Vertrags-/Registraransicht, dort gespeicherte Nameserver und ein vollständiger IONOS-Zonenexport wurden bei der aktuellen Prüfung nicht ausgelesen. Die öffentliche Delegation und die aktive Cloudflare-Zone sind jedoch eindeutig.
- **GitHub-Pages-Spiegel:** bleibt öffentlich erreichbar. Entscheiden, ob er als zusätzlicher Rückfall bestehen bleiben oder später separat abgeschaltet werden soll; keine Änderung ohne gesonderte Freigabe.
- **Search Console:** Sitemap-Einreichung/Indexierungsstatus wurde nicht geprüft.
- **Seitensignale:** Der Hosting-Review vom 23.12.2026 nannte fehlende Canonical-Tags auf deutschen HTML-Seiten, einen relativen/falschen Canonical auf der englischen Seite sowie eine Social-Preview-Bild-URL mit `gharsche.github.io`. Diese Punkte sind nicht Bestandteil der DNS-Migration und hier nicht erneut am aktuellen HTML geprüft.
- **TLS-Absicherung:** `Full (strict)` wurde nicht aktiviert. Der Cloudflare-Edge-Zertifikatstest allein belegt nicht unabhängig die TLS-/Zertifikatsvalidierung eines Origins; den Modus nicht ohne passende Prüfung ändern.

## Historische Zwischenstände — nicht mehr als aktueller Status verwenden

Die folgenden Angaben aus den Abschnitten vom 11.–13.11.2026 beschreiben damalige Störungen und Setup-Schritte: Cloudflare **Pending/Invalid nameservers**, gemischte Resolverantworten, Apex nicht als Pages-Domain eingerichtet, zeitweiliger Apex-Ausfall, fehlende Apex-A/AAAA und das Warten auf IONOS. Sie sind durch den oben dokumentierten Stand vom 24.12.2026 überholt. Die alten Anweisungen, Nameserver erst noch umzustellen, auf IONOS-Rückmeldung zu warten oder Apex/`www` erst hinzuzufügen, sind **keine aktuellen To-dos**. Frühere IONOS-Website-/WordPress-Zuordnungs- und Wiederherstellungsempfehlungen waren Teil der damaligen Fehlerbehebung und sind für den aktuellen Cloudflare-Pages-Livebetrieb nicht erneut auszuführen.

## Quellen und Belege

- Live-Read-only-Abfragen vom 24.12.2026: Google Public DNS und Cloudflare DoH; Cloudflare API für Zone, DNS-Einträge, DNSSEC, SSL-/HTTPS-Einstellungen, Pages-Projekt, Custom Domains, Produktions-Deploy und Redirect-Regel; HTTP/TLS-Prüfungen der Apex-, `www`-, `pages.dev`- und GitHub-Pages-Endpunkte.
- Lokaler Git-Stand `/opt/data/cretecycling`: `main`/HEAD `e1e7d6291f4daf4060927b59856a825835e3875b`; Remote `origin/main` entsprach diesem Commit.
- Begleitender Hosting-Review: [`hosting-dns-review-2026-12-23.md`](hosting-dns-review-2026-12-23.md). Dessen Angaben sind auf den 23.12.2026 datiert und werden durch die jeweils neueren Live-Belege oben ergänzt.
- [Cloudflare Pages: Custom domains](https://developers.cloudflare.com/pages/configuration/custom-domains/)
- [Cloudflare DNS: Nameserverwechsel](https://developers.cloudflare.com/dns/zone-setups/full-setup/setup/)
- [IONOS: Eigene Nameserver für eine Domain verwenden](https://www.ionos.com/help/domains/using-your-own-name-servers/using-your-own-name-servers-for-a-domain/)
- [IONOS: DNS-Einstellungen verwalten](https://www.ionos.com/help/domains/general-information-about-dns-settings/managing-dns-settings-in-control-center/)

**Änderungshinweis:** Diese Statusaktualisierung ist eine lokale Dokumentationsänderung. Sie ändert keine DNS-, Cloudflare-, IONOS- oder Website-Einstellungen und wird nicht automatisch veröffentlicht.