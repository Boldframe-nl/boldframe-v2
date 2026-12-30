# Boldframe — stage site

Statische, meerdere-pagina's website. Geen framework, geen build-stap nodig
om te bekijken — wel om te *genereren*: alle content (cases, insights)
staat in `build.py`, en dat script schrijft de losse `index.html`-bestanden.

## Bewerken

Bewerk **niet** de gegenereerde `*/index.html`-bestanden direct — je
wijzigingen verdwijnen bij de volgende build. Pas in plaats daarvan
`build.py` aan (de `CASES`- en `INSIGHTS`-dictionaries bovenaan) en run:

```bash
python3 build.py
```

Dit regenereert alle pagina's op basis van de data in het script.

## Lokaal bekijken

```bash
python3 -m http.server 8000
```

en open <http://localhost:8000>.

## Structuur

```
index.html              Homepage
cases/                   Case-overzicht + losse case-pagina's
insights/                Insight-overzicht + losse insight-pagina's (met tools)
diensten/, over-ons/     Placeholder-pagina's, nog in te vullen
assets/css/style.css     Alle styling
assets/js/site.js        Vastpinnen, kopieer-knoppen, insight-tools
assets/img/              Logo, case-hero's, testscreenshots
build.py                 Generator — enige bron van waarheid voor de content
netlify.toml             Netlify build-config (draait build.py bij elke deploy)
robots.txt               Blokkeert indexering — dit is de stage-omgeving
```

## Deployen naar Netlify via GitHub

1. Maak een lege GitHub-repository aan (bijv. `boldframe-site`).
2. Push deze map:
   ```bash
   git init
   git add .
   git commit -m "Eerste versie van de Boldframe stage site"
   git branch -M main
   git remote add origin git@github.com:<jouw-account>/boldframe-site.git
   git push -u origin main
   ```
3. Log in op [Netlify](https://app.netlify.com) → **Add new site → Import an
   existing project** → kies GitHub → selecteer de repository.
4. Build command: `pip install -r requirements.txt && python3 build.py` (staat al in `netlify.toml`, hoeft niet
   opnieuw ingevuld). Publish directory: `.` (ook al ingesteld).
5. Onder **Domain settings** → voeg `stage.boldframe.nl` toe als custom
   domain, en maak bij je DNS-beheer de CNAME aan die Netlify aangeeft.

Elke push naar `main` bouwt en publiceert automatisch opnieuw.

## Nog te doen

- `diensten/` en `over-ons/` zijn placeholders — content volgt.
- `robots.txt` blokkeert indexering bewust; verwijder dit zodra de site
  op het definitieve domein staat.
- Logo staat nu als PNG (`assets/img/logo-*.png`); een SVG-versie geeft
  scherpere weergave op alle schermdichtheden.

## Livegang (checklist)

1. In `build.py`: `SITE_URL = "https://boldframe.nl"`, `LIVE = True` en `GA_ID = "G-..."` (Google Analytics 4).
2. `python3 build.py` draaien en pushen. Dit verwijdert noindex, zet robots.txt open en genereert sitemap.xml.
3. Sitemap indienen in Google Search Console.

## Engelse versie (/en/) en vertaalgewoonte

De hele site bestaat ook in het Engels, onder `boldframe.nl/en/`. De Engelse
pagina's worden niet met de hand gemaakt: `build.py` genereert eerst de
Nederlandse pagina en `i18n.py` maakt daar de Engelse versie van, door elk
tekstsegment op te zoeken in `i18n/en.json` (sleutel = Nederlandse tekst, waarde =
Engelse tekst, met dezelfde inline-HTML). Ook de hreflang-links, taalwisselaar
(NL/EN rechtsboven), sitemap, JSON-LD, llms.txt en het Engelse Excel-sjabloon
(`assets/downloads/boldframe-7e-scan-template.xlsx`) komen daaruit.

**Nieuwe of aangepaste content? Vertaal die in dezelfde commit:**

1. Schrijf/pas de Nederlandse tekst aan in `build.py` en draai `python3 build.py`.
2. De build meldt `EN: N ontbrekende vertalingen` en schrijft ze naar `i18n/todo.json`.
3. Bekijk ze met `python3 i18n_tool.py show 0`, vertaal ze en voeg ze toe aan
   `i18n/en.json` (of via een batchbestand en `python3 i18n_tool.py merge batch.json`).
   Tekst die ongewijzigd moet blijven (merknamen e.d.) krijgt waarde `null`.
4. Draai `python3 build.py` opnieuw tot er `0 ontbrekende vertalingen` staat en commit alles.
5. Een nieuwe pagina of insight heeft ook een Engelse URL nodig in `i18n/slugs.json`
   (Nederlands pad -> Engels pad, bijv. `"/insights/mijn-slug/": "/en/insights/my-slug/"`).
6. Tekst in `assets/js/site.js` (tools, cookiebanner) staat in beide talen via `T("nl", "en")`.

Zonder vertaling valt een segment terug op het Nederlands, dus de site blijft
werken, maar de Engelse pagina is dan niet af.

## Geplande publicatie van insights

Geef een insight in `INSIGHTS` een `"publish": "JJJJ-MM-DD"` (en dezelfde datum als `"date"`).
Tot die dag staat hij niet in het overzicht, de sitemap en llms.txt, maar wel als noindex-voorbeeld
op `/voorbeeld/<slug>/` (Engels: `/en/preview/<slug>/`), zodat je hem kunt nalezen.
De GitHub Action `.github/workflows/publiceer.yml` bouwt de site elke ochtend (ca. 06:15) opnieuw en
pusht de wijziging; Netlify deployt dan. Datum aanpassen = `publish` en `date` wijzigen en pushen.
Lokaal testen met een andere dag: `BUILD_DATE=2026-12-03 python3 build.py`.

## Visuele bouwstenen voor nieuwe pagina's

Een pagina met alleen koppen en alinea's is niet af. Kies bij elke nieuwe pagina bouwstenen die al in `assets/css/style.css` staan (voorbeeld: `build_verhuizen()` in `build.py`):

| Inhoud | Bouwsteen |
|---|---|
| Lijst met 3 tot 6 korte punten (redenen, voordelen) | `.tiles` (kaartjes met icoon) of `.facts` |
| Vergelijking van twee opties | `.platforms` met `.plat` en `ul.vticks` (vinkjes) |
| Stappen in volgorde | `ol.steps` |
| Van-naar, route of overgang | `.mig` (chips met pijl), `.vroute` |
| Opsommingen van begrippen of tools | `.chips` (met `icon()`) |
| Voorbeelden of cases | `.vgrid` met `.vcard` en logo (`assets/img/logos/`, eenkleurig merkblauw) |
| Onderzoek: wat onderzocht, gezien, ontwerpkeuze | `.flow` met `.flow-row` |
| Maand-voor-maand of fasen | `.timeline` (genummerd, met lijn) |
| Drie kolommen met lijsten | `.cards3` met `.card3` en `ul.vticks` |
| Kerncijfers als kaarten | `.facts.proof.statstrip` |
| Klantquote | `.pull` (blauw blok) of `.quotes` |
| Belangrijke noot of disclaimer | `.callout` (of `.callout.slim`) |
| Kerncijfers of begrippen | `uitleg()` |
| Veelgestelde vragen | `.faq` met `<details>` |

Afspraken: minstens één visueel blok per sectie van meer dan twee alinea's, een quote of logo's waar die er zijn, en nooit een tekstblok direct onder een rij kaarten zonder ruimte (gebruik `.callout` of een eigen sectie). Nieuwe losse klassen krijgen een eigen naam; `.ticks` bestaat al voor andere pagina's. Logo's: blauw (#1800ad) op transparante achtergrond, getrimd, ongeveer 2x de weergavegrootte.
