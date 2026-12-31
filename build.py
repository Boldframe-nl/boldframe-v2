#!/usr/bin/env python3
"""Static site generator for the Boldframe stage site.
Run: python3 build.py
Regenerates every HTML page from the data below into this same folder.
Only this script + assets/ are the source of truth — edit here, not the
generated *.html files directly, or your edits will be overwritten.
"""
import json
import re
import os
import shutil
import i18n
import mascots
from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE_URL = "https://boldframe.nl"
LIVE = True  # bij livegang op True: haalt noindex weg en laat zoekmachines toe (robots.txt + meta)
import hashlib
ASSET_V = hashlib.md5(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets/js/site.js"), "rb").read() + open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets/css/style.css"), "rb").read()).hexdigest()[:8]
BREVO_FORM_URL = "https://62636020.sibforms.com/serve/MUIFAND5kebCcCFMwPGUrRuOQoeHZxOMYMuFCvA9w7VzZllygMRxI6q03nfeMr-PIefqmZT708VfeHTtNy_ydbZNtcUi5UsarY-N5V_lewwzSAuK75y3Y_y9bbxAfBIyxyT3v3bw580PJRRI4EWcOc7EVHYI294rDA5_7L90pHDmTWDzun9V51wypGF2Ot9kvvWSYLn5agppaMTaBw=="  # Brevo-formulier-URL (https://xxxx.sibforms.com/serve/...). Leeg = geen nieuwsbriefblok en geen privacytekst daarover.
GA_ID = "G-8N1ZFCB0FW"  # Google Analytics 4 meet-ID (G-XXXXXXXXXX). Leeg = geen analytics en geen cookiebanner.

PIN_SVG = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M14 3l7 7-3 1-3.5 3.5.5 4.5-1.5 1.5-4-4-5 5-1-1 5-5-4-4L6.5 10.5 11 11l3.5-3.5z"/></svg>'

import math
import random


def hero_art(seed, ridges=11, top=300, bottom=545, amp=(60, 110), sun=(1090, 300, 150), stars=36, band=False):
    """Genereert de hero-illustratie: lagen berglijnen (als groeicurves), een gestreepte zon en sterren.
    Alles is vectorlijnwerk in off-white op merkblauw en wordt met CSS geanimeerd."""
    rnd = random.Random(seed)
    W, H = 1600, 640
    layers = []
    for i in range(ridges):
        t = i / max(1, ridges - 1)
        base = top + (bottom - top) * (t ** 0.85)
        a = amp[0] + (amp[1] - amp[0]) * t
        comps = [(rnd.uniform(0.5, 1.2), rnd.uniform(0, 6.28), 0.55), (rnd.uniform(1.6, 3.2), rnd.uniform(0, 6.28), 0.3), (rnd.uniform(4.0, 7.0), rnd.uniform(0, 6.28), 0.15)]
        pts = []
        x = -40
        while x <= W + 40:
            f = sum(w * math.sin(x / W * 6.283 * fr + ph) for fr, ph, w in comps)
            f = 0.5 + 0.5 * f
            f = f * f * (3 - 2 * f)  # steilere flanken, plateaus
            pts.append((x, base - a * f))
            x += 16
        line = "M" + " L".join(f"{x},{y:.1f}" for x, y in pts)
        fill = line + f" L{W + 40},{H + 20} L-40,{H + 20} Z"
        op = 0.22 + 0.73 * t
        k = round(0.2 * (1 - t), 3)
        dl = round(-rnd.uniform(0, 9), 2)
        ab = round(-(2 + 5 * t), 1)
        dur = round(7 + 4 * (1 - t), 1)
        ds = round(0.12 * i, 2)
        layers.append(
            f'<g class="rg" style="--k:{k}"><g class="rb" style="--a:{ab}px;--dl:{dl}s;--dur:{dur}s">'
            f'<path class="rf" style="--ds:{ds}s" d="{fill}"/>'
            f'<path class="rh" style="--ds:{ds}s;--ho:{0.10 + 0.22 * t:.2f}" fill="url(#hatch-{seed})" d="{fill}"/>'
            f'<path class="rs" style="--ds:{ds}s;stroke-opacity:{op:.2f}" pathLength="1" d="{line}"/></g></g>'
        )
    sx, sy, sr = sun or (0, 0, 0)
    stripes = "".join(f'<line x1="{sx - sr}" x2="{sx + sr}" y1="{y}" y2="{y}"/>' for y in range(int(sy - sr) - 10, int(sy + sr) + 20, 9))
    sun_svg = (
        f'<clipPath id="sun-{seed}"><circle cx="{sx}" cy="{sy}" r="{sr}"/></clipPath>'
        f'<g class="sun"><circle cx="{sx}" cy="{sy}" r="{sr}" class="sun-glow"/><g clip-path="url(#sun-{seed})"><g class="stripes">{stripes}</g></g></g>'
    ) if sun else ""
    star_svg = "".join(
        f'<circle class="st" style="animation-delay:{-rnd.uniform(0, 6):.1f}s" cx="{rnd.randint(10, W - 10)}" cy="{rnd.randint(10, max(40, top - 40))}" r="{rnd.choice([0.8, 1.1, 1.5])}"/>'
        for _ in range(stars)
    )
    defs = f'<defs><pattern id="hatch-{seed}" width="5" height="5" patternUnits="userSpaceOnUse"><line x1="0.5" y1="0" x2="0.5" y2="5" stroke="#f6f4f0" stroke-width="1"/></pattern></defs>'
    return (f'<svg class="hero-art" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice" aria-hidden="true" focusable="false">{defs}'
            f'<g class="stars">{star_svg}</g>{sun_svg}{"".join(layers)}</svg>')


HERO_ART_BIG = hero_art(7, ridges=13, top=380, bottom=585, amp=(90, 190), sun=(1060, 395, 175), stars=44)
HERO_BG = hero_art(11, ridges=8, top=450, bottom=590, amp=(50, 110), sun=(1180, 470, 95), stars=22)
HERO_BAND = hero_art(5, ridges=6, top=430, bottom=600, amp=(40, 80), sun=None, stars=0)


# ---- Prijzen: één bron voor de bedragen op /prijzen/, diensten, home en insights ----
PRIJS = {"kickstart": 850, "start": 1250, "groei": 3250, "partner": 6500}
# insights waar onderaan een rustige verwijzing naar /prijzen/ staat
PRIJS_CTA = {"testen-met-weinig-verkeer", "hoeveel-verkeer-om-te-testen", "meer-conversie-webshop", "conversieratio-berekenen", "goede-conversieratio-webshop", "loont-conversie-optimalisatie"}


def eur_nl(n):
    return "€" + f"{int(n):,}".replace(",", ".")


NAV_ITEMS = [
    ("Cases", "/cases/"),
    ("Diensten", "/diensten/"),
    ("Verhuizen", "/diensten/webshop-verhuizen/"),
    ("Prijzen", "/prijzen/"),
    ("Werkwijze", "/werkwijze/"),
    ("Over ons", "/over-ons/"),
    ("Insights", "/insights/"),
]

# Kleine lijnicoon-set (stroke, currentColor) — standaard iconenbibliotheek voor de
# hele site. Nieuw icoon nodig? Voeg een key toe en gebruik icon("key") in build.py.
ICONS = {
    "search": '<circle cx="11" cy="11" r="7"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>',
    "bulb": '<path d="M9 18h6M10 21h4M12 3a6 6 0 00-3.6 10.8c.6.45 1.1 1.2 1.2 2.2h4.8c.1-1 .6-1.75 1.2-2.2A6 6 0 0012 3z"/>',
    "flask": '<path d="M9 2h6M10 2v6l-5.5 9.5A2 2 0 006.2 21h11.6a2 2 0 001.7-3.5L14 8V2"/>',
    "check": '<circle cx="12" cy="12" r="9"/><path d="M8 12l3 3 5-6"/>',
    "cross": '<circle cx="12" cy="12" r="9"/><line x1="15" y1="9" x2="9" y2="15"/><line x1="9" y1="9" x2="15" y2="15"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 3"/>',
    "phone": '<path d="M22 16.9v3a2 2 0 01-2.2 2 19.8 19.8 0 01-8.6-3.1 19.5 19.5 0 01-6-6A19.8 19.8 0 012.1 4.2 2 2 0 014 2h3a2 2 0 012 1.7c.1.9.3 1.8.6 2.7a2 2 0 01-.4 2.1L8 9.9a16 16 0 006 6l1.4-1.2a2 2 0 012.1-.4c.9.3 1.8.5 2.7.6A2 2 0 0122 16.9z"/>',
    "mail": '<rect x="2" y="4" width="20" height="16" rx="2"/><polyline points="2 7 12 14 22 7"/>',
    "calendar": '<rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/>',
    "arrow-right": '<line x1="5" y1="12" x2="19" y2="12"/><path d="M12 5l7 7-7 7"/>',
    "shield": '<path d="M12 3l8 3.5v5c0 5-3.4 8.7-8 9.5-4.6-.8-8-4.5-8-9.5v-5z"/><path d="M9 12l2 2 4-4"/>',
    "target": '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="4"/><circle cx="12" cy="12" r=".6" fill="currentColor"/>',
    "paw": '<circle cx="7" cy="8" r="1.6"/><circle cx="12" cy="6" r="1.6"/><circle cx="17" cy="8" r="1.6"/><circle cx="19.2" cy="13" r="1.8"/><ellipse cx="12" cy="16" rx="5.2" ry="4.2"/>',
    "hanger": '<path d="M12 3a2 2 0 10-2 2c0 .7.4 1.3 1 1.7V8L3.3 15c-1 .7-.5 2.2.7 2.2h16c1.2 0 1.7-1.5.7-2.2L13 8V6.7c.6-.4 1-1 1-1.7"/>',
    "palette": '<path d="M12 3a9 9 0 100 18c1 0 1.8-.8 1.8-1.8 0-.5-.2-.9-.5-1.2-.3-.3-.5-.7-.5-1.2 0-1 .8-1.8 1.8-1.8H17a4 4 0 004-4c0-4.4-4-8-9-8z"/><circle cx="7.5" cy="10.5" r="1" fill="currentColor"/><circle cx="7.5" cy="14.5" r="1" fill="currentColor"/><circle cx="12" cy="7.5" r="1" fill="currentColor"/><circle cx="16" cy="9.5" r="1" fill="currentColor"/>',
    "home": '<path d="M3 11l9-8 9 8"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/>',
    "bike": '<circle cx="6" cy="16" r="3.5"/><circle cx="18" cy="16" r="3.5"/><path d="M6 16l4-7h5l3 7M10 9L8.5 6H7M13 12.5h-4"/>',
    "leaf": '<path d="M5 19c0-8 5-14 15-14 0 10-6 15-14 15"/><path d="M5 19c3-5 6-8 10-10"/>',
    "gem": '<path d="M6 4h12l3 5-9 11L3 9z"/><path d="M3 9h18M9 4l3 5 3-5M12 9v11"/>',
    "tool": '<path d="M14.5 6.5a4 4 0 00-5 5L3.5 17.5a1.8 1.8 0 002.5 2.5l6-6a4 4 0 005-5l-2.5 2.5-2-.5-.5-2z"/>',
    "baby": '<circle cx="12" cy="12" r="8.5"/><circle cx="9" cy="11" r=".9" fill="currentColor"/><circle cx="15" cy="11" r=".9" fill="currentColor"/><path d="M9.5 15c1.4 1.2 3.6 1.2 5 0M12 3.5c0 1.5 1 2 2 2"/>',
    "bolt": '<path d="M13 3L5 13.5h6L10 21l8-10.5h-6z"/>',
    "cart": '<circle cx="9" cy="20" r="1.4"/><circle cx="17" cy="20" r="1.4"/><path d="M3 4h2.5l2.2 11h10.3L20 8H6.5"/>',
    "link": '<path d="M10 13a5 5 0 007 0l3-3a5 5 0 00-7-7l-1 1"/><path d="M14 11a5 5 0 00-7 0l-3 3a5 5 0 007 7l1-1"/>',
    "heart": '<path d="M12 21s-7-4.35-9.5-8.5C1 9 2.5 5 6 5c2 0 3.5 1.2 4 2.3C10.5 6.2 12 5 14 5c3.5 0 5 4 3.5 7.5C19 16.65 12 21 12 21z"/>',
}


def uitleg(label, items, note=None, reveal=False):
    """Blauw uitlegblok: korte cijfers of begrippen die een lange pagina openbreken."""
    cells = "".join(f'<div><b class="u-big">{big}</b><p>{txt}</p></div>' for big, txt in items)
    n = f'<p class="u-note">{note}</p>' if note else ""
    rv = " data-reveal" if reveal else ""
    return f'<div class="uitleg"{rv}><p class="u-label">{label}</p><div class="u-grid">{cells}</div>{n}</div>'


def icon(key, cls="icon"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[key]}</svg>'


# Branches waar Boldframe voor webshops werkt — gebruikt op de homepage en Diensten.
# Uitbreiden: voeg een (naam, icoon-key, beschrijving) tuple toe.
BRANCHES = [
    ("Fashion & accessoires", "hanger", "Maattabellen, size-guides en productfoto's die retouren voorkomen."),
    ("Huisdieren", "paw", "Vertrouwen opbouwen rond kwaliteit en veiligheid van het product."),
    ("Hobby's & vrije tijd", "palette", "Een groot assortiment overzichtelijk maken voor een snellere keuze."),
    ("Care & gezondheid", "heart", "Twijfel wegnemen precies op het moment vóór de aankoop."),
    ("Wonen & interieur", "home", "Grote aankopen: maat, kleur en bezorging zo helder maken dat bezoekers durven bestellen."),
    ("Sport & outdoor", "bike", "Specificaties en maatadvies simpel uitleggen, zodat de juiste keuze snel gemaakt is."),
    ("Eten, drinken & supplementen", "leaf", "Herhaalaankopen en abonnementen stimuleren en vertrouwen opbouwen rond ingrediënten."),
    ("Sieraden & cadeaus", "gem", "Een emotionele aankoop ondersteunen met vertrouwen, presentatie en een soepele checkout."),
    ("Doe-het-zelf & techniek", "tool", "Technische producten begrijpelijk maken en bezoekers helpen de juiste variant te kiezen."),
    ("Baby & kind", "baby", "Ouders snel overtuigen met duidelijke maten, veiligheid en bezorgbeloftes."),
    ("Elektronica & gadgets", "bolt", "Vergelijkingen en specificaties zo tonen dat bezoekers zonder twijfel afrekenen."),
    ("En jouw branche?", "cart", "Geen beperking op branche: per aanvraag kijken we of er genoeg verkeer en potentieel is om samen resultaat te halen."),
]


def build_branches_section(id_attr=' id="branches"'):
    cards = "".join(
        f'<div class="branch" data-reveal style="--d:{i}">{icon(k)}<h3>{name}</h3><p>{desc}</p></div>'
        for i, (name, k, desc) in enumerate(BRANCHES)
    )
    return f'''<section{id_attr}><h2 data-reveal>Voor welke webshops?</h2><p class="lead" data-reveal>Boldframe werkt uitsluitend voor webwinkels, in elke branche. De aanpak is overal dezelfde: data, onderzoek en testen. Staat jouw branche er niet bij? Dan bekijken we per aanvraag of het een goede match is.</p>
<div class="branches">{cards}</div></section>'''

# Case-model
# ----------
# Een case is een dict. Zonder "blocks" krijgt hij de eenvoudige indeling (intro,
# optionele facts, testtijdlijn). Met "blocks" wordt het een uitgebreide
# verhaal-case (zie Ecodor): hero met headline + kerncijfers, daarna de blokken in
# de volgorde waarin ze hier staan. Beschikbare blokken (type):
#   text    h2, paras[]
#   bars    h2, lead, rows[(label, waarde, weergave, "act"|"est")], note
#   cards   h2, lead, items[(titel, icoon, tekst)]
#   phases  h2, lead, items[(titel, icoon, tekst, uitkomst)]
#   table   h2, lead, head[], rows[[...]]
#   tests   h2, lead            (de testtijdlijn met vastpinnen)
#   cta     h2, lead, other=(url, label)
# Test-velden: id, status (w/v/l), title, hyp, metrics[(waarde, label, sub)], learn, img, alt,
#   optioneel: date, duration, observation, principle, note, next.
CASES = {
    "ecodor": {
        "name": "Ecodor",
        "sub": "Ruim 7× zoveel omzet in twee jaar",
        "eyebrow": "Case · Huisdieren · WooCommerce",
        "headline": "Ruim 7× zoveel omzet in twee jaar.",
        "intro": "Ecodor verkoopt enzymatische geurverwijderaars voor huisdieren. In juli 2024 bouwden we de webshop opnieuw, van OpenCart naar WooCommerce, en sindsdien optimaliseren we hem doorlopend met onderzoek en A/B-tests. De omzet van de eigen webshop groeide, uitgedrukt op jaarbasis, van 1× (2024) via 1,9× in 2025 naar 7,7× in 2026 (stand 13 december).",
        "hero": "/assets/img/cases/ecodor-hero.jpg",
        "facts": [],
        "stats": [
            {"text": "7,7×", "label": "omzet in 2026 t/m 13 december, ten opzichte van 2024 op jaarbasis"},
            {"text": "≈ 8×", "label": "prognose voor heel 2026, ten opzichte van 2024 op jaarbasis"},
            {"text": "79–82%", "label": "van de omzet komt via mobiel"},
            {"count": 25, "suffix": "", "label": "tests gedraaid sinds april 2026, waarvan er één nog loopt"},
        ],
        "blocks": [
            {"type": "text", "h2": "Het uitgangspunt", "paras": [
                "Ecodor maakt een enzymatische urinegeurverwijderaar, bijvoorbeeld voor kattenpis. Dat betekent dat het product de geurdeeltjes afbreekt in plaats van de geur met parfum te maskeren. Klanten zijn er enthousiast over, en het product ligt bij dierenzaken als Pet’s Place, Ranzijn en Boerenbond en wordt verkocht via Bol.com en deels Amazon.",
                "Via het eigen kanaal ging het moeizaam. De oude OpenCart-webshop voldeed niet meer aan de normen voor gebruiksgemak en koppelingen met andere software, en werkte slecht op mobiel, terwijl 79 tot 82% van de omzet juist via mobiel binnenkomt. Daarbij was er weinig inzicht in data en weinig marketing.",
            ]},
            {"type": "bars", "h2": "Omzetgroei van de webshop",
             "lead": "Door de nieuwe site te bouwen en consequent nieuwe ontwikkelingen te testen werd marketing rendabeler, en kon die worden opgeschaald. Die combinatie zit achter de groei, en op dit moment zien we hem nog niet vertragen.",
             "rows": [
                 ("2024 (jun–dec)", 0.54, "0,5×", "act"),
                 ("2024 op jaarbasis", 1, "1×", "est"),
                 ("2025 (heel jaar)", 1.86, "1,9×", "act"),
                 ("2026 t/m 13 december", 7.65, "7,7×", "act"),
                 ("2026 prognose", 8.14, "≈ 8,1×", "est"),
             ],
             "note": "Volle balk: gerealiseerde omzet. Gearceerde balk: omrekening of prognose. Omzet van de eigen webshop (dus zonder Bol.com en Amazon), uitgedrukt als veelvoud van 2024 op jaarbasis (= 1×). 2024 op jaarbasis is een omrekening van de omzet van juni tot en met december. De prognose voor 2026 is gebaseerd op de omzet tot en met 5 oktober 2026 en eerdere schattingen, aangevuld met het verwachte najaar: Black Friday, extra verkoop doordat katten en andere huisdieren in het najaar en de winter vaker binnen worden gehouden, en doorzetting van de groei."},
            {"type": "cards", "h2": "Vier uitdagingen", "lead": "Dit moest de webshop oplossen om bezoekers zeker te laten kopen.",
             "items": [
                 ("Laten zien dat het écht werkt", "shield", "Er zijn aanbieders die de geur alleen maskeren, waarna die terugkomt. De site moest vroeg in de klantreis duidelijk maken dat dit product de geur wél verwijdert."),
                 ("Geen schade aan de ondergrond", "check", "Een grote angst in de branche is dat een reiniger nieuwe vlekken maakt of de vloer beschadigt. We moesten tonen dat het een natuurlijk product is, en expliciet voor welke ondergronden het geschikt is."),
                 ("Snel bestellen op mobiel", "target", "Het merendeel van de omzet komt via mobiel. De shop moest daar zo soepel werken dat bestellen snel en zonder gedoe gaat."),
                 ("Beginnen met weinig data", "search", "Bij de start was er weinig inzicht in data. Eerst moest alle analytics goed worden ingericht, zodat zowel wij als Ecodor konden zien hoe de shop presteerde en wat er te verbeteren viel."),
             ]},
            {"type": "phases", "h2": "Onze aanpak", "lead": "Van fundament tot doorlopend testprogramma.",
             "items": [
                 ("Fundament", "target", "Een nieuwe WooCommerce-webshop (juli 2024), met mobiel als uitgangspunt: migratie van producten en vertalingen, dealerrollen met eigen prijzen, Mollie-betalingen, een Zoho CRM-koppeling en een lancering in 19 talen. Tegelijk zetten we alle analytics op die er nog niet waren.", "Uitkomst: een nieuw fundament om op door te ontwikkelen, en data om beslissingen op te baseren."),
                 ("Onderzoek", "search", "We keken niet alleen naar Google Analytics. We onderzochten ook de concurrentie, deden beoordelingsonderzoek naar wat klanten waarderen, en bekeken met heatmaps en sessieopnames hoe bezoekers door de shop klikken. Op de juiste momenten vragen we bezoekers of ze informatie missen, en na de checkout hoe de ervaring was.", "Uitkomst: onderbouwde knelpunten en kansen."),
                 ("Prioriteren", "bulb", "Uit het onderzoek volgden twee lijsten: een optimalisatiebacklog met ‘just do it’-aanpassingen, waarvan een test waarschijnlijk geen significant verschil zou tonen, en een testbacklog voor wijzigingen met hoog risico en grote impact. De volgorde bepaalden we samen met Ecodor, op basis van hoeveel een test raakt, de geschatte omzet en het gemak van implementatie.", "Uitkomst: een geprioriteerde backlog, afgestemd op de strategie van Ecodor."),
                 ("Testen", "flask", "We starten altijd meerdere tests met hoge impact tegelijk. In de beginjaren was er niet genoeg verkeer om kleine aanpassingen te testen; die voerden we deels direct door op basis van het onderzoek. Wat riskant en impactvol was, testten we altijd eerst.", "Uitkomst: een doorlopend programma, met de testtijdlijn hieronder."),
             ]},
            {"type": "quote", "h2": "Wat Ecodor zegt", "quote": ("Wij zijn ontzettend tevreden over de samenwerking met Boldframe […]. Vanaf het eerste contact verliep alles soepel en professioneel. […] Hij denkt mee, schakelt snel en weet technische wensen perfect te vertalen naar een gebruiksvriendelijke website.", "Robin Kanters", "Ecodor")},
            {"type": "table", "h2": "Van bevinding naar test", "lead": "Elke test begon met een observatie uit het onderzoek.",
             "head": ["Bevinding", "Test"],
             "rows": [
                 ["40% van de bezoekers haakte op de productpagina af voordat er iets in de winkelwagen ging, en onderweg was niet duidelijk onder welke voorwaarden er werd gekocht.", "Micro-garanties onder de winkelwagenknop"],
                 ["In heatmaps werden tekstlinks in blogs vaak gebruikt, maar bezoekers die op een blogbericht landen brachten verhoudingsgewijs weinig omzet op.", "Opvallendere tekstlinks"],
                 ["Interne zoekopdrachten, Google Ads en Search Console lieten zien dat ‘enzymatische reiniger’ een sleutelterm is, en AI-chatbots noemen dit type product vaak als oplossing voor kattengeur. Ook bleek er een breed scala aan toepassingen.", "Toepassingsgebied bij de productomschrijving"],
             ]},
            {"type": "tests", "h2": "Wat we testten", "lead": "Een selectie van de 25 tests die we draaiden, met hypothese, uitkomst en learning. Nieuwste bovenaan, winnaars in het blauw."},
            {"type": "cards", "h2": "Hoe we testen, en wat dat betekent", "lead": "Cijfers zijn pas bruikbaar als je weet hoe ze tot stand kwamen.",
             "items": [
                 ("Indicatief, niet absoluut", "flask", "Onze uitslagen komen vaak uit op een chance to beat van ongeveer 90 tot 95%. Dat is sterk genoeg om op te sturen, maar geen wetenschappelijk bewijs. Bij Ecodor kiezen we daar bewust voor: een hoge testsnelheid en snel winsten boeken weegt zwaarder dan 100% zekerheid."),
                 ("Niet elke test wint", "cross", "Van de 25 tests, waarvan er één nog loopt, won het merendeel niet: ze waren negatief, onbeslist of hadden te weinig data om iets te bewijzen. Dat klinkt als een matige reclame voor onszelf, maar het is precies waarom we testen: een verliezer gaat niet live, dus de shop wordt niet slechter. Een negatieve uitslag stuurt bovendien de volgende hypothese."),
                 ("Dit is een selectie", "search", "Hier staan vooral de tests met aanzienlijke winst, aangevuld met recente verliezers en onbeslist gebleven tests. Het zijn niet alle tests die we hebben gedraaid."),
             ]},
            {"type": "text", "h2": "Wat het heeft opgeleverd", "paras": [
                "In een kleine twee jaar staat er een sterke webshop met veel learnings. Ecodor heeft in Nederland online een sterke marktpositie opgebouwd, bedient inkomend verkeer goed en overtuigt bezoekers dat dit het product is dat hen helpt.",
                "De rode draad in alle tests: gebruiksgemak, en het vertrouwen en de zelfverzekerdheid van de koper vergroten, zodat bestellen sneller en met meer zekerheid gaat. We zijn nooit gestopt met optimaliseren, en ook van tests die geen winnaar waren hebben we geleerd welke richting we op moesten.",
            ]},
            {"type": "cta", "h2": "Benieuwd wat dit voor jouw webshop kan betekenen?", "lead": "Plan een gesprek van 30 minuten, dan laten we zien waar jouw conversie-lekken zitten.", "other": ("/cases/schuurman/", "Bekijk ook de case van Schuurman: +49,9% omzet per bezoeker met de nieuwe homepage →")},
        ],
        "tests": [
            {
                "id": "e11", "started": "2026-11-09", "status": "n", "duration": "29 dagen",
                "title": "Vier scanbare bullets in plaats van de introtekst op de productpagina",
                "observation": "Op 8 van de 11 productpagina’s van de UF2000-lijn staat boven de knop een algemene, moeilijk scanbare tekst die niet ingaat op de twijfels die klanten zelf noemen. In onze koopmotieven-survey (150+ reacties) kiest zo’n 34% voor Ecodor op bewijs dat het werkt, en kopers twijfelen of het ‘niet zomaar praat is’ na eerdere middelen die faalden. Klanten willen ook weten of het op hun materiaal werkt en of hun huisdier niet terugkeert naar dezelfde plek.",
                "principle": "Processing fluency: wat makkelijk te scannen is, voelt geloofwaardiger. Daarnaast de kloof tussen ‘ecologisch’ en ‘krachtig’: kopers gaan ervan uit dat een ecologisch product minder sterk is.",
                "hyp": "Als we de introtekst vervangen door vier scanbare bullets die de grootste twijfels beantwoorden (werkt het echt, werkt het op mijn materiaal, komt mijn huisdier terug, is het veilig), stijgt de omzet per bezoeker, omdat bezoekers direct boven de knop in één oogopslag het bewijs zien.",
                "metrics": [("-7,5%", "Omzet per bezoeker", "90%-interval -26% tot +17%"), ("+4,3%", "Add-to-cart", "73% kans"), ("-5,5%", "Conversieratio", "31% kans"), ("Gelijk", "Gemiddelde orderwaarde", "€36,31 tegen €36,38")],
                "note": "De test liep 29 dagen met 1.240 bezoekers en 245 orders, alleen op mobiel geanalyseerd. De besluitregel was: duidelijk hogere omzet per bezoeker, of inconclusief en niet negatief, betekent doorvoeren. Dat is niet gehaald, dus de huidige teksten blijven staan.",
                "learn": "Een tekstwijziging op één productlijn is bij Ecodor te klein om te meten: bij ongeveer 250 orders per maand zie je pas een effect van zo’n 20%. Meer mensen in de winkelwagen betekent ook hier niet meer omzet. Daarom testen we bij Ecodor voortaan alleen nog grote, sitebrede ingrepen, zoals aanbod, verzendkosten en garantie. Kleine tekst- en UX-verbeteringen voeren we op basis van onderzoek direct door, of we laten ze.",
                "pinned": False,
            },
            {
                "id": "e10", "started": "2026-11-09", "status": "n", "duration": "18 dagen",
                "title": "Duidelijkere, uniforme titels op de categoriepagina",
                "observation": "De titels van de UF2000-producten hadden geen vast patroon: de inhoud stond soms vooraan, soms achteraan en soms helemaal niet. Een derde van de interne zoekopdrachten gaat over varianten als ‘navul’ en ‘concentraat’, dus klanten zoeken op vorm en inhoud. 58% van de bezoekers van deze categoriepagina bereikt geen productpagina.",
                "principle": "De wet van Hick: hoe makkelijker opties te onderscheiden zijn, hoe sneller iemand kiest.",
                "hyp": "Als we de titels van de UF2000-producten inkorten tot een vast patroon (productnaam, vorm en inhoud), klikken meer bezoekers door naar een productpagina zonder dat de omzet per bezoeker daalt, omdat klanten de 13 varianten sneller kunnen onderscheiden.",
                "metrics": [("-0,5%", "Doorklik naar de productpagina", ""), ("Gelijk", "Conversieratio", "11,52% tegen 11,46%"), ("+0,3%", "Omzet per bezoeker", "niet te onderscheiden van toeval")],
                "note": "De test liep 18 dagen met 1.462 bezoekers. In de orderdata is het verschil +0,3% omzet per bezoeker en niet te onderscheiden van toeval. Vooraf hadden we afgesproken: geen hogere doorklik betekent geen doorvoer.",
                "learn": "Op de categoriepagina kiest de bezoeker waarschijnlijk niet op de titel, maar op beeld, positie en prijs. Het is de derde categoriepagina-test zonder winst, dus daar zit voorlopig geen hefboom. De nieuwe titels zijn niet slechter en kunnen om redenen van consistentie en SEO alsnog live, maar niet als conversiemaatregel.",
                "pinned": False,
            },
            {
                "id": "e9", "started": "2026-10-26", "status": "v", "duration": "14 dagen",
                "title": "Categoriepagina opschonen: filter en sortering weghalen",
                "observation": "In de heatmap krijgt de filterknop 0,04% van alle klikken en de sorteerdropdown 1,39%. Vrijwel alle interactie gaat direct naar de producten. Samen nemen filter en sortering op mobiel ongeveer een kwart van het eerste scherm in. Een eerdere test liet al zien dat alles wat de producten naar beneden duwt, conversie kost.",
                "principle": "De wet van Hick en cognitieve belasting: elk element dat niets toevoegt, vertraagt de route naar het product.",
                "hyp": "Als we de filterknop, de sorteerdropdown en de resultaatteller van de categoriepagina’s weghalen, plaatsen meer bezoekers een bestelling, omdat de producten hoger in beeld komen en er minder keuzes tussen de bezoeker en het product staan.",
                "metrics": [("-27%", "Omzet per bezoeker", "gecorrigeerd voor uitschieters"), ("-15,15%", "Conversieratio", ""), ("-12%", "Add-to-cart", ""), ("-26,2%", "Conversie desktop", "mobiel: -12,2%")],
                "note": "Gepland was 4 weken, maar we stopten na twee weken vanwege het duidelijk negatieve resultaat. Het 90%-interval voor de omzet per bezoeker loopt van -43% tot -5%. Omdat de test vroeg stopte, is het effect waarschijnlijk overschat: de richting is betrouwbaar, de exacte grootte niet.",
                "learn": "Een webshop moet eruitzien als een webshop. In 90 dagen sorteerden slechts zo’n 63 bezoekers, dus het verlies komt niet van het gebruik maar van de afwezigheid: filter en sortering laten bezoekers voelen dat ze op een volwaardige collectiepagina zijn. Een laag klikaandeel is geen bewijs dat een element overbodig is. De controleversie blijft staan.",
                "img": "/assets/img/tests/e9.jpg", "alt": "Ecodor categoriepagina op mobiel voor en na: filterknop en sortering weggehaald, omzet per bezoeker -27%",
                "pinned": False,
            },
            {
                "id": "e8", "started": "2026-10-23", "status": "n", "duration": "",
                "title": "Klantreviews onder de trust-box op productpagina’s",
                "observation": "Uit onze koopmotieven-survey (95 kopers) bleek dat zelfs kopers nog twijfelen aan de werking van het product en de oprechtheid van de site.",
                "principle": "Social proof: ervaringen van andere klanten nemen twijfel weg op het moment dat de bezoeker beslist.",
                "hyp": "Als we onder de trust-box op de productpagina’s van de urineproducten een compacte slider met zes echte klantreviews plaatsen, stijgt het percentage bezoekers dat bestelt, omdat twijfel aan de werking de grootste rem is.",
                "metrics": [("-3 tot -9%", "Omzet per bezoeker", "")],
                "note": "We stopten de test voortijdig. Een eventueel klein effect betrouwbaar aantonen had nog zo’n twee maanden geduurd, en Black Friday zou de uitkomst vertekenen. De omzet per bezoeker kwam uit op -3 tot -9%.",
                "learn": "Extra social proof onder de trust-box voegt niets toe en neigt negatief. De beoordeling van 4,9 die al in de trust-box staat, is waarschijnlijk genoeg. Extra elementen blijven bij Ecodor een risico, dus de pagina blijft zoals hij was en de testruimte gaat naar tests met meer potentieel.",
                "pinned": False,
            },
            {
                "id": "e7", "started": "2026-10-09", "status": "v", "duration": "14 dagen",
                "title": "Sticky add-to-cart-balk op de productpagina",
                "observation": "Meer dan 70% van de mobiele bezoekers scrolt langs de ‘In winkelwagen’-knop om informatie, toepassingen en reviews te lezen. Wie daarna overtuigd is, moet terug naar boven. Ook klikken veel bezoekers op de beoordelingenlink onder de afbeeldingen, waarna het beeld langs de knop naar beneden schuift.",
                "principle": "Het Fogg Behavior Model: gedrag is motivatie plus capaciteit plus trigger. Een vaste knop verlaagt de moeite op het moment dat de motivatie piekt.",
                "hyp": "Als de ‘In winkelwagen’-knop op mobiel altijd onderaan in beeld blijft, voegen meer bezoekers het product toe, omdat ze direct kunnen bestellen zodra ze overtuigd zijn, zonder terug te scrollen.",
                "metrics": [("-15,4%", "Conversie", "94% kans dat de controle beter is"), ("-10,9%", "Omzet per bezoeker", ""), ("+9%", "Orderwaarde", "niet significant"), ("-4,9%", "Add-to-cart op mobiel", "")],
                "note": "De test liep 14 dagen met 1.622 bezoekers en 286 conversies. Het verlies zit vooral na de klik op toevoegen: 48% van de winkelwagens werd een order in de controle, tegen 42% in de variant. Een balk op de productpagina zou dat deel van de funnel niet moeten raken, en een klant meldde tijdens de test dat de knop eerst niet werkte. We hebben daarom op meerdere apparaten en in meerdere browsers gezocht naar een technische fout, en vonden die niet.",
                "learn": "Dezelfde test won bij Schuurman, maar verloor hier. Mogelijk voelt een balk die steeds om een aankoop vraagt pusherig bij een webshop waar bezoekers de productinformatie uitgebreid lezen. We hebben hem niet doorgevoerd en toetsen die verklaring met een vervolgtest. Lees ook ons verhaal over <a href='/insights/sticky-add-to-cart-test/'>de sticky add-to-cart-test bij twee webshops</a>.",
                "img": "/assets/img/tests/e7.jpg", "alt": "Ecodor productpagina op mobiel voor en na: sticky add-to-cart-balk onderaan, omzet per bezoeker -10,89%",
                "pinned": False,
            },
            {
                "id": "e6", "started": "2026-09-24", "status": "w", "duration": "",
                "title": "Degradatie van het verkooppunt",
                "hyp": "Door de “Vind een verkooppunt”-knop te degraderen tot een onopvallend grijs linkje blijven klanten in de verkoopfunnel en hoeft de add-to-cart-knop de aandacht van de bezoeker niet te delen. Daardoor kopen meer mensen online.",
                "metrics": [("+11,05%", "Conversie", ""), ("+5,11%", "Omzet per bezoeker", ""), ("-4,56%", "Orderwaarde", ""), ("+27,7%", "Add-to-cart ratio (Clarity)", "")],
                "note": "De klikken op het verkooppunt daalden met 67%, waardoor bezoekers vaker bij de gewenste actie bleven. De test is gemeten op basis van 333 conversies. Op mobiel is de kans dat de variant beter presteert dan het origineel 84,1%. Dat is onder de gebruikelijke 90 tot 95%, maar het gedrag in Clarity wijst dezelfde kant op.",
                "learn": "Een onopvallender verkooppunt houdt bezoekers in de verkoopfunnel. De orderwaarde zakte iets, maar het hogere aantal bestellingen compenseert dat ruim, en de omzet per bezoeker steeg.",
                "img": "/assets/img/tests/e6.jpg", "alt": "Ecodor productpagina voor en na: Vind een verkooppunt-knop als grijs linkje",
                "pinned": False,
            },
            {
                "id": "e5", "started": "2026-09-04", "status": "w", "duration": "",
                "title": "Toepassingsgebied bij de productomschrijving",
                "observation": "Interne zoekopdrachten, Google Ads en Search Console lieten zien dat ‘enzymatische reiniger’ een sleutelterm is, en AI-chatbots adviseren dit type product vaak als oplossing voor kattengeur. Ook kregen we inzicht in de uiteenlopende toepassingen van de producten.",
                "principle": "Zekerheid bij het bestellen: wie ziet dat het product op zijn ondergrond werkt, bestelt zekerder.",
                "hyp": "Als we alle toepassingen expliciet noemen op de productpagina’s en andere plekken, kan de klant zekerder bestellen.",
                "metrics": [("+9,98%", "Omzet per bezoeker, totaal", ""), ("+22,9%", "Omzet per bezoeker, mobiel", "793 tegen 800 gebruikers"), ("-7,1%", "Omzet per bezoeker, desktop", "162 tegen 156 gebruikers")],
                "note": "Op mobiel is de kans dat de variant de controleversie verslaat 91,7%. Op desktop bleef de conversieratio vrijwel gelijk (+0,6%), maar daalde de gemiddelde orderwaarde met 7,7%, op basis van 63 conversies in dat segment.",
                "learn": "Op mobiel, waar het merendeel van de bezoekers zit, werkt het expliciet benoemen van de toepassingen duidelijk. Op desktop daalde de orderwaarde; met 63 conversies in dat segment is dat nog geen harde conclusie. Daarom hebben we de aanpassing alleen op mobiel doorgevoerd.",
                "img": "/assets/img/tests/e5.jpg", "alt": "Ecodor productpagina voor en na: blok met toepassingsgebied bij de productomschrijving",
                "pinned": False,
            },
            {
                "id": "e2", "date": "2026-06-26", "status": "v", "duration": "",
                "title": "Groene tekstlinks in blogs",
                "hyp": "Met merkgroene links in plaats van blauwe vallen ze meer op, dus navigeren bezoekers sneller naar productpagina's.",
                "metrics": [("-12,55%", "Omzet per bezoeker", ""), ("-8,02%", "Orderwaarde", "")],
                "learn": "Groen wijkt af van de webconventie dat links blauw zijn, en was op mobiel bij fel licht slecht leesbaar.",
                "img": "/assets/img/tests/e2.jpg", "alt": "Ecodor blogtekst voor en na: groene tekstlinks",
                "pinned": False,
            },
            {
                "id": "e3", "date": "2026-06-02", "status": "w", "duration": "",
                "title": "Micro-garanties onder de winkelwagenknop",
                "observation": "Vanaf de productpagina zagen we 40% drop-off naar het toevoegen van producten aan de winkelwagen. Ook was tijdens het aankoopproces niet duidelijk onder welke voorwaarden er werd gekocht.",
                "principle": "Bezoekers moeten zelfverzekerd een aankoop kunnen doen.",
                "hyp": "Door de USP’s direct onder de winkelwagenknop te plaatsen, verhogen we het vertrouwen op het beslismoment, wat leidt tot een hogere conversie.",
                "metrics": [("+2,63%", "Omzet per bezoeker", ""), ("+7,39%", "Orderwaarde", "")],
                "note": "Op basis van 109 conversies uit 839 sessies.",
                "learn": "Op mobiel was de winst veel groter, maar die data is helaas verloren gegaan. We hebben de aanpassing doorgevoerd en kunnen met redelijk vertrouwen zeggen dat het een verbetering is.",
                "img": "/assets/img/tests/e3.jpg", "alt": "Ecodor productpagina voor en na: vertrouwensblok onder de knop",
                "pinned": False,
            },
            {
                "id": "e4", "started": "2026-05-25", "status": "w", "duration": "",
                "title": "Dikgedrukte groene tekstlinks in blogs",
                "observation": "In heatmaps werden tekstlinks in blogberichten regelmatig gebruikt, maar bezoekers die op een blogbericht landen brachten verhoudingsgewijs weinig omzet op.",
                "principle": "Links moeten meer opvallen, zodat tekst makkelijk te scannen is naar een vervolgactie.",
                "hyp": "Door de links een zwaarder gewicht te geven maken we de tekst beter scanbaar en de vervolgactie duidelijker, zodat bezoekers meer pagina’s bekijken en sneller naar een productpagina gaan.",
                "metrics": [("+12,08%", "Omzet per bezoeker", ""), ("-1,61%", "Orderwaarde", "")],
                "learn": "Bezoekers herkennen de groene links nu niet alleen als gemarkeerde tekst, maar ook als doorklikbare links. Doordat ze dikgedrukt zijn vallen ze extra op, ook op mobiel. Mogelijk speelt mee dat dikgedrukte tekst de gedachte oproept dat het belangrijk is.",
                "next": "Had deze test niet gewerkt, dan was de volgende stap een volledig conventionele linkkleur (#0645AD) geweest: lelijker, maar ‘ugly converts better’. Dat hadden we eerst met Ecodor overlegd.",
                "img": "/assets/img/tests/e4.jpg", "alt": "Ecodor blogtekst voor en na: dikgedrukte groene tekstlinks",
                "pinned": False,
            },
        ],
    },
    "bidet": {
        "name": "Bidet.nl",
        "sub": "11× zoveel omzet in vier jaar",
        "eyebrow": "Case · Douche-wc's · WooCommerce",
        "headline": "11× zoveel omzet in vier jaar.",
        "intro": "Bidet.nl verkoopt en installeert douche-wc's, en verkoopt online veel douche-wc-producten, op wens inclusief installatie. Boldframe bouwde de hele webshop en verbetert hem sinds 2022 doorlopend op basis van onderzoek naar reviews, chatberichten en data. De omzet groeide van 1× in 2022 naar 7,7× in 2025, en staat in 2026 op 11,0× (stand 13 december).",
        "hero": "/assets/img/cases/bidet-hero.jpg",
        "facts": [],
        "stats": [
            {"text": "11,0×", "label": "omzet in 2026 t/m 13 december, ten opzichte van heel 2022"},
            {"text": "4,0×", "label": "omzet in 2024 ten opzichte van 2022 (gerealiseerd)"},
            {"text": "7,7×", "label": "omzet in 2025 ten opzichte van 2022 (gerealiseerd)"},
        ],
        "blocks": [
            {"type": "text", "h2": "Het uitgangspunt", "paras": [
                "Bidet.nl is verkoper en installateur van douche-wc's, met een eigen showroom in Nieuwerkerk aan den IJssel en een eigen installatieteam. De webshop moest meer doen dan producten tonen: een douche-wc is een aankoop waar klanten over twijfelen, omdat het om water, stroom en installatie gaat.",
                "Boldframe bouwde de volledige webshop en blijft hem sinds 2022 verbeteren. Dit is een andere case dan die van Ecodor: er zijn geen A/B-tests uitgevoerd, omdat het verkeer daarvoor te beperkt was. In plaats daarvan baseerden we elke aanpassing op onderzoek, data en best practices. Het bewijs is dan ook niet een testuitslag, maar de verandering van de shop en de omzet over de jaren heen.",
            ]},
            {"type": "bars", "h2": "Omzetgroei van de webshop",
             "lead": "Elk jaar meer omzet dan het jaar ervoor, en 2026 ligt al ruim boven het volledige jaar 2025.",
             "rows": [
                 ("2022", 1, "1×", "act"),
                 ("2023", 3.02, "3,0×", "act"),
                 ("2024", 3.95, "4,0×", "act"),
                 ("2025", 7.74, "7,7×", "act"),
                 ("2026 t/m 13 december", 11.0, "11,0×", "act"),
             ],
             "note": "Volle balk: gerealiseerde omzet. Het gaat om de totale verkopen volgens de webshopstatistieken over een kalenderjaar, uitgedrukt als veelvoud van de omzet in 2022 (= 1×)."},
            {"type": "cards", "h2": "Waar de groei vandaan komt", "lead": "De omzet is niet alleen het resultaat van optimalisatie. Dit zijn de factoren die samen meespelen.",
             "items": [
                 ("Een groeiende markt", "target", "Douche-wc's zijn in korte tijd een veel bekender product geworden. Die interesse in de markt zorgt voor meer zoekers en dus meer bezoekers."),
                 ("Een uitgebreider assortiment", "check", "Bidet.nl heeft de afgelopen jaren nieuwe modellen toegevoegd, waardoor er meer klanten met een passende keuze te bedienen zijn."),
                 ("Een sterkere webshop", "bulb", "Elke aanpassing hieronder komt voort uit onderzoek naar wat klanten twijfelen en zoeken. Zo zetten we het extra verkeer vaker om in bestellingen."),
                 ("Geen A/B-tests, wel onderzoek", "search", "Het verkeer was te laag om te testen. We kozen daarom bewust voor aanpassingen op basis van onderzoek, data en best practices, en volgden de omzet over de jaren heen."),
             ]},
            {"type": "cards", "h2": "Wat het onderzoek liet zien", "lead": "Bij de start, en gedurende het project, onderzochten we reviews, chatberichten en data.",
             "items": [
                 ("Vragen over installatie", "phone", "Klanten stelden veel vragen over installatie en productadvies. Stroom, water en technische specificaties kwamen steeds terug en zorgden voor twijfel."),
                 ("Onzekerheid over techniek", "shield", "Het was niet altijd duidelijk wat nodig is om een douche-wc aan te sluiten, zoals de afstand tot het stopcontact of de wateraansluiting. Veel klanten willen de installatie liever uit handen geven en zeker weten dat het goed gebeurt."),
                 ("Lastig kiezen en vergelijken", "search", "Klanten vonden het moeilijk om een model te kiezen en de functies van de modellen met elkaar te vergelijken."),
                 ("Behoefte aan persoonlijk advies", "target", "Klanten willen een adviseur die vertelt welk model past bij hun wensen, hoe de installatie eruit komt te zien en hoe het in zijn werk gaat. Een bezoek aan de showroom neemt die twijfel weg."),
             ]},
            {"type": "table", "h2": "Van inzicht naar aanpassing", "lead": "Elke grote wijziging begon met een bevinding uit het onderzoek.",
             "head": ["Bevinding", "Aanpassing"],
             "rows": [
                 ["Klanten twijfelen over installatie, stroom en water, en willen de installatie liever uit handen geven.", "Installatie-opties met prijs direct bij het product, een duidelijke levertijd en installatietijd, en een trustbox met showroom, installatieteam en garantie onder de knop."],
                 ["Klanten vinden het moeilijk om een model te kiezen en te vergelijken.", "Filters op merk, afstandsbediening, föhn, type, verwarmde zitting, stroomvoorziening en douchekop, een keuzehulp en standaard sorteren op populariteit."],
                 ["Klanten willen persoonlijk advies en de producten kunnen beleven.", "De showroom en het installatieteam prominent op de homepage, en de keuzehulp ook op de homepage aangeboden."],
                 ["De interne zoekfunctie wordt veel gebruikt.", "De zoekbalk op mobiel direct onder de header, en veel tijd besteed aan zoekresultaten die aansluiten bij wat klanten zoeken."],
                 ["Klanten verdwalen in vakjargon van merken en categorieën.", "Een menu dat producten direct toont en is ingedeeld op toepassing en functie."],
                 ["De belangrijkste informatie stond ver onder in de productpagina.", "Infographics bij het product, een grotere afbeelding op desktop, de beoordeling bovenaan op mobiel en de afmetingen van de zitting."],
             ]},
            {"type": "media", "h2": "De productpagina",
             "lead": "De pagina begint nu met wat klanten willen weten: beoordelingen, levertijd, installatie-opties en afmetingen. Onder de knop staat een trustbox met de showroom, het installatieteam en de garantie.",
             "items": [
                 ("/assets/img/cases/bidet-product-2022.jpg", "Bidet.nl productpagina in 2022", "Voor (2022): beschrijving en optie-keuze, weinig installatie-informatie", 1400, 1219),
                 ("/assets/img/cases/bidet-product-2026.jpg", "Bidet.nl productpagina in 2026", "Na (2026): beoordelingen, levertijd, installatie-opties en trustbox", 1400, 1111),
             ]},
            {"type": "media", "h2": "De categoriepagina",
             "lead": "Meer filters, een keuzehulp en sortering op populariteit helpen klanten sneller bij het product dat bij hen past.",
             "items": [
                 ("/assets/img/cases/bidet-categorie-2022.jpg", "Bidet.nl categoriepagina in 2022", "Voor (2022): beperkte filters", 1400, 1389),
                 ("/assets/img/cases/bidet-categorie-2026.jpg", "Bidet.nl categoriepagina in 2026", "Na (2026): meer filters, keuzehulp en sortering op populariteit", 1400, 1167),
             ]},
            {"type": "media", "h2": "De homepage",
             "lead": "De homepage laat nu zien dat Bidet.nl meer is dan een dozenschuiver: met een eigen installatieteam, een showroom en een keuzehulp.",
             "items": [
                 ("/assets/img/cases/bidet-home-2022.jpg", "Bidet.nl homepage in 2022", "Voor (2022): vooral producten en aanbiedingen", 1400, 1282),
                 ("/assets/img/cases/bidet-home-2026.jpg", "Bidet.nl homepage in 2026", "Na (2026): installatieteam, showroom en keuzehulp", 1400, 1158),
             ]},
            {"type": "media", "h2": "Het menu",
             "lead": "Het menu toont nu producten in plaats van alleen merken en categorieën. Klanten zien direct welk model bij hen past, zonder vakjargon.",
             "items": [
                 ("/assets/img/cases/bidet-menu-2022.jpg", "Bidet.nl menu in 2022", "Voor (2022): lijsten met merken en categorieën", 1400, 874),
                 ("/assets/img/cases/bidet-menu-2026.jpg", "Bidet.nl menu in 2026", "Na (2026): producten met afbeeldingen, op toepassing ingedeeld", 1400, 844),
             ]},
            {"type": "cartoon", "html": "<figure class='fig cartoon'><img src='/assets/img/cartoons/zoekbalk-medewerker.webp' alt='Cartoon in twee plaatjes: bij een slechte zoekbalk geeft jakcet nul resultaten en weet de weekendhulp het ook niet, bij een goede zoekbalk komt er een suggestie voor rain jacket en helpt de vaste medewerker meteen' width='1260' height='882' loading='lazy'><figcaption>Je zoekbalk is een medewerker. Bij Bidet.nl staat hij op mobiel direct onder de header, omdat bleek dat klanten hem veel gebruiken.</figcaption></figure>"},
            {"type": "media", "h2": "Op mobiel", "cls": "phones",
             "lead": "De zoekbalk staat direct onder de header, omdat uit de data bleek dat die veel gebruikt wordt. Op de productpagina staat de klantbeoordeling bovenaan, en de bestaande content is naar beneden verschoven, met infographics om snel doorheen te klikken.",
             "items": [
                 ("/assets/img/cases/bidet-mobiel-2022.jpg", "Bidet.nl op mobiel in 2022", "Voor (2022): geen zoekbalk in beeld", 702, 1400),
                 ("/assets/img/cases/bidet-mobiel-2026.jpg", "Bidet.nl op mobiel in 2026", "Na (2026): zoekbalk direct onder de header, beoordeling bovenaan", 657, 1400),
             ]},
            {"type": "text", "h2": "Wat het heeft opgeleverd", "paras": [
                "De omzet groeide van 1× in 2022 naar 7,7× in 2025. In 2026 staat de webshop op 11,0× (stand 13 december).",
                "Een deel van die groei is gedreven door de markt en het uitgebreidere assortiment. Wat de shop zelf doet is dat bezoekers sneller antwoord vinden op hun vragen over installatie, techniek en keuze, en daardoor vaker bestellen.",
            ]},
            {"type": "cta", "h2": "Benieuwd wat dit voor jouw webshop kan betekenen?", "lead": "Plan een gesprek van 30 minuten, dan laten we zien waar jouw conversie-lekken zitten.", "other": ("/cases/ecodor/", "Bekijk ook de case van Ecodor: 7,7× zoveel omzet als in 2024 op jaarbasis (stand 13 december) →")},
        ],
    },
    "petite-zara": {
        "name": "Petite Zara",
        "sub": "Ruim 50% meer conversie, zonder extra advertentiebudget",
        "eyebrow": "Case · Kinderkleding · Shopify",
        "headline": "Ruim 50% meer conversie, en we zijn nog niet klaar.",
        "intro": "Petite Zara is een online luxe boetiek voor kinderkleding, met een eigen winkel in Best. Boldframe optimaliseert de Shopify-webshop op basis van een heuristische analyse, klantdata en reviews. De conversie steeg in korte tijd met ruim 50%, en op 12 oktober ging het nieuwe thema live.",
        "hero": "/assets/img/cases/petite-zara-hero.jpg",
        "facts": [],
        "stats": [
            {"text": "+52,6%", "label": "conversie: de 30 dagen vóór de themawissel ten opzichte van de 30 dagen vóór de eerste aanpassingen"},
            {"text": "1,5×", "label": "zoveel bestellingen uit hetzelfde verkeer"},
            {"text": "95%", "label": "van het verkeer komt via mobiel"},
        ],
        "blocks": [
            {"type": "text", "h2": "Het uitgangspunt", "paras": [
                "Petite Zara verkoopt kinderkleding van bekende merken, via Facebook en Instagram en met een eigen winkel in Best. Er kwam voldoende verkeer op de webshop (vrijwel allemaal via mobiel), maar slechts een klein deel kocht iets. De gemiddelde orderwaarde was juist hoog.",
                "Het doel was daarom niet meer verkeer kopen, maar meer halen uit de bezoekers die er al waren. Net als bij Bidet.nl hebben we geen A/B-tests uitgevoerd, omdat er te weinig data was om betrouwbare uitslagen te krijgen. We baseerden elke aanpassing op best practices, klantdata en reviews.",
            ]},
            {"type": "cards", "h2": "Wat het onderzoek liet zien", "lead": "We combineerden een heuristische analyse op zeven niveaus van het conversiemodel van André Morys met gedragsdata uit Google Analytics en Microsoft Clarity.",
             "items": [
                 ("Lager dan de concurrentie", "search", "Op basis van 48 vragen scoorde de shop onder de drie vergeleken concurrenten op vertrouwen, oriëntatie, stimulans en veiligheid. Veiligheid, zoals verzend- en retourinformatie, scoorde het laagst."),
                 ("Lastig de juiste maat vinden", "target", "Bezoekers moesten door ruim 500 producten scrollen en steeds raden of een maat beschikbaar was. Ze klikten veel op filters, terwijl die weinig relevant waren en maten door elkaar liepen."),
                 ("Twijfel op de productpagina", "shield", "Onder de bestelknop ontbraken verzendkosten, levertijd, retourbeleid en reviews. Veel bezoekers gingen vanuit de winkelmand nog terug naar het product, vooral bij twijfel over maat en retour."),
                 ("Weinig herkenning en autoriteit", "bulb", "Mensen herkenden de advertenties niet op de homepage. Het feit dat Petite Zara een echte winkel in Best heeft en officieel merken verkoopt, kwam nauwelijks naar voren."),
             ]},
            {"type": "table", "h2": "Van bevinding naar aanpassing", "lead": "Elke aanpassing begon met een bevinding uit de data of de heuristische analyse.",
             "head": ["Bevinding", "Aanpassing"],
             "rows": [
                 ["Bezoekers weten niet of een maat beschikbaar is en haken af na een klik.", "Maten in het keuzemenu met leeftijd en lengte, met de voorraad erbij, en beschikbare maten op de collectiepagina."],
                 ["De filters zijn te veel, lijken op elkaar en zijn deels Engelstalig.", "Relevante filters op prijs, maat en categorie, vertaald naar het Nederlands, en een filterknop die de chat niet meer overlapt."],
                 ["Het menu geeft weinig oriëntatie en merken staan alfabetisch.", "Het menu is gesorteerd op omzet en merken staan op populariteit. Bovenaan staat een top 5 van de merken die het best verkopen."],
                 ["Op de productpagina ontbreken breadcrumbs en vertrouwen.", "Broodkruimels, een bestelknop die opvalt en ruimte voor verzend-, retour- en beoordelingsinformatie dicht bij de knop."],
                 ["Bezoekers herkennen de advertentie niet op de homepage.", "Een homepage met de actuele collectie en een duidelijke knop naar meisjes en jongens."],
                 ["De winkel in Best geeft autoriteit, maar was nauwelijks zichtbaar.", "De fysieke winkel en erkende merken worden getoond, met uitgebreidere informatie in de footer."],
             ]},
            {"type": "media", "h2": "De homepage",
             "lead": "Bezoekers die via een advertentie binnenkomen zien nu direct de nieuwe collectie, met een duidelijke knop om verder te gaan.",
             "cls": "phones",
             "items": [
                 ("/assets/img/cases/petite-zara-home-voor.jpg", "Petite Zara homepage voor de aanpassingen", "Voor: weinig herkenning van de advertentie", 394, 832),
                 ("/assets/img/cases/petite-zara-home-na.jpg", "Petite Zara homepage in het nieuwe thema", "Na (nieuw thema): actuele collectie met duidelijke knop", 405, 832),
             ]},
            {"type": "media", "h2": "De collectiepagina",
             "lead": "Populaire categorieën bovenaan, duidelijke filters en sorteren, en een overzicht dat sneller laat zien wat er te kiezen valt.",
             "cls": "phones",
             "items": [
                 ("/assets/img/cases/petite-zara-collectie-voor.jpg", "Petite Zara collectiepagina voor de aanpassingen", "Voor: lange lijst zonder richting", 405, 832),
                 ("/assets/img/cases/petite-zara-collectie-na.jpg", "Petite Zara collectiepagina in het nieuwe thema", "Na (nieuw thema): categorieën, filteren en sorteren", 405, 832),
             ]},
            {"type": "media", "h2": "De productpagina",
             "lead": "Breadcrumbs geven oriëntatie, en de bestelknop staat direct in beeld.",
             "cls": "phones",
             "items": [
                 ("/assets/img/cases/petite-zara-product-voor.jpg", "Petite Zara productpagina voor de aanpassingen", "Voor: geen breadcrumbs, bestelknop onderaan", 405, 812),
                 ("/assets/img/cases/petite-zara-product-na.jpg", "Petite Zara productpagina in het nieuwe thema", "Na (nieuw thema): breadcrumbs en bestelknop in beeld", 406, 812),
             ]},
            {"type": "media", "h2": "De maatkeuze",
             "lead": "Klanten weten nu de leeftijd én de lengte bij elke maat, zodat ze minder hoeven te gokken.",
             "items": [
                 ("/assets/img/cases/petite-zara-maat-voor.jpg", "Petite Zara maatkeuze voor de aanpassingen", "Voor: alleen maatcodes zoals 4Y", 1176, 718),
                 ("/assets/img/cases/petite-zara-maat-na.jpg", "Petite Zara maatkeuze na de aanpassingen", "Na: leeftijd met lengte, zoals 4 jaar (104)", 1184, 715),
             ]},
            {"type": "media", "h2": "Het menu",
             "lead": "Het menu begint met meisjes en baby meisjes, daarna op basis van de meeste omzet.",
             "cls": "phones",
             "items": [
                 ("/assets/img/cases/petite-zara-menu-voor.jpg", "Petite Zara menu voor de aanpassingen", "Voor: ongeordend menu", 367, 724),
                 ("/assets/img/cases/petite-zara-menu-na.jpg", "Petite Zara menu in het nieuwe thema", "Na (nieuw thema): geordend op omzet", 354, 724),
             ]},
            {"type": "media", "h2": "De merken",
             "lead": "Bovenaan staat een top 5 van de merken die het best verkopen, en daaronder de rest.",
             "cls": "phones",
             "items": [
                 ("/assets/img/cases/petite-zara-merken-voor.jpg", "Petite Zara merkenlijst voor de aanpassingen", "Voor: alfabetische lijst", 433, 595),
                 ("/assets/img/cases/petite-zara-merken-na.jpg", "Petite Zara merkenlijst na de aanpassingen", "Na: top 5 van populaire merken", 438, 600),
             ]},
            {"type": "text", "h2": "Wat het heeft opgeleverd", "paras": [
                "De conversie in de 30 dagen voor de themawissel lag 52,6% hoger dan in de 30 dagen voor de eerste aanpassingen: ruim 1,5 keer zoveel bestellingen uit hetzelfde verkeer. Omdat we niet A/B-testen, kunnen we niet met zekerheid zeggen hoeveel hiervan door de aanpassingen komt en hoeveel door seizoen of campagnes.",
                "Het werk is nog niet af. Op 12 oktober ging het nieuwe Stiletto-thema live, waarin veel van bovenstaande aanpassingen zitten, en we verwachten dat de conversie verder stijgt. We blijven de data volgen en passen de shop verder aan.",
            ]},
            {"type": "cta", "h2": "Benieuwd wat dit voor jouw webshop kan betekenen?", "lead": "Plan een gesprek van 30 minuten, dan laten we zien waar jouw conversie-lekken zitten.", "other": ("/cases/bidet/", "Bekijk ook de case van Bidet.nl: 11× zoveel omzet als in 2022 (stand 13 december) →")},
        ],
    },
    "schuurman": {
        "name": "Schuurman Dier & Hengelsport",
        "sub": "Vijf tests, drie winnaars: +49,9% omzet per bezoeker met de nieuwe homepage",
        "headline": "Testen waar de omzet echt vandaan komt.",
        "eyebrow": "Testtraject",
        "intro": "Schuurman Dier & Hengelsport heeft een enorm assortiment, en het grootste deel van de omzet komt uit dierenvoeding. Samen bouwen we een testprogramma op dat daarop is afgestemd. Er zijn nu zes tests afgerond, met drie winnaars.",
        "hero": "/assets/img/cases/schuurman-hero.jpg",
        "stats": [
            {"count": 6, "label": "afgeronde tests, waarvan drie winnaars"},
            {"text": "+49,9%", "label": "omzet per bezoeker met de nieuwe homepage (+10,5% met de sticky add-to-cart-balk)"},
            {"count": 50, "suffix": "%", "label": "van de productpagina-bezoekers scrolt langs de add-to-cart-knop"},
            {"count": 70, "suffix": "%", "label": "van de productpagina-bezoekers voegt uiteindelijk niets toe aan de winkelwagen"},
        ],
        "blocks": [
            {"type": "text", "h2": "Het uitgangspunt", "paras": [
                "Bij de start van het traject zagen we dat een groot deel van de omzet van Schuurman uit dierenvoeding komt. De website presenteerde zich echter vooral als hengelsportwinkel. Daarbij is het assortiment zo groot dat bezoekers snel moeten kunnen vinden wat ze zoeken.",
                "Daarom begonnen we met een fundament: een webshop die laat zien wat er daadwerkelijk wordt verkocht, en waarin klanten sneller en makkelijker bij het juiste product komen. Daarop bouwen we het testprogramma.",
            ]},
            {"type": "media", "h2": "Fundament: een nieuw menu",
             "lead": "De menustructuur is opnieuw opgezet, zodat de dierenwinkel en de hengelsport allebei hun eigen plek hebben, met meer diepgang.",
             "items": [
                 ("/assets/img/cases/schuurman-menu-voor.jpg", "Schuurman desktopmenu vóór de wijziging: alleen hengelsportcategorieën zichtbaar", "Voor: een menu dat vooral hengelsport laat zien", 1600, 923),
                 ("/assets/img/cases/schuurman-menu-na.jpg", "Schuurman desktopmenu na de wijziging: dierenwinkel met drie niveaus", "Na: dierenwinkel en hengelsport gescheiden, met drie niveaus", 1600, 830),
                 ("/assets/img/cases/schuurman-menu-mobiel.jpg", "Schuurman mobiel menu na de wijziging met tabs Hengelsport en Dier", "Na, op mobiel: kies direct tussen Hengelsport en Dier", 800, 855),
             ]},
            {"type": "cards", "h2": "Wat het nieuwe menu oplost", "lead": "Vijf punten waarop het menu verbetert.",
             "items": [
                 ("Diepgang", "arrow-right", "Bezoekers klikken direct door naar de categorie die voor hen relevant is, met drie niveaus in het menu."),
                 ("Duidelijke scheiding", "check", "Er is nu een heldere scheiding tussen hengelsport en dierenwinkel."),
                 ("Totaaloverzicht", "target", "Klanten zien veel beter wat Schuurman allemaal te bieden heeft."),
                 ("Focus op dieren", "paw", "De meeste omzet komt uit dierenwinkelproducten, dus die krijgen nu voorrang."),
                 ("Ruimte voor de zoekfunctie", "search", "Zoeken werd op mobiel veel gebruikt, maar op desktop bleef het achter omdat het een klein icoontje was. Het is nu een groot veld. Zoekverkeer converteert doorgaans 2 tot 3 keer zo goed, mits de zoekfunctie goed werkt."),
             ]},
            {"type": "tests", "h2": "Testtijdlijn", "lead": "Elke test met hypothese en uitkomst, ook als er geen significant verschil uit komt. Nieuwste bovenaan, winnaars in het blauw."},
            {"type": "text", "h2": "Waar Schuurman nu staat", "paras": [
                "Schuurman staat nog aan het begin van een testtraject, maar de eerste winnaars zijn er. De nieuwe homepage met de dierenwinkel centraal liet de omzet per bezoeker met bijna 50% stijgen, de sticky add-to-cart-balk verhoogde op mobiel de conversie met 41%, en prijsvoordeel op de productkaart verhoogde de gemiddelde orderwaarde met ruim 17%. Tegelijk hielp meer vertrouwen op de productpagina niet: wie het voer al kent, wil vooral snel bestellen. We tonen nog geen omzetcijfers of groei van de webshop als geheel: die kunnen we pas eerlijk benoemen na meer afgeronde winnende tests.",
            ]},
            {"type": "cta", "h2": "Benieuwd wat een testtraject voor jouw webshop kan betekenen?", "lead": "Plan een gesprek van 30 minuten, dan laten we zien waar jouw conversie-lekken zitten.", "other": ("/cases/ecodor/", "Bekijk ook de case van Ecodor: 7,7× zoveel omzet als in 2024 op jaarbasis (stand 13 december) →")},
        ],
        "tests": [
            {
                "id": "s7", "started": "2026-11-11", "status": "n", "duration": "34 dagen",
                "title": "Cart-drawer: Afrekenen als enige duidelijke actie, met levertijd",
                "observation": "Na elke add-to-cart opent de cart drawer met twee even grote knoppen. De bovenste en meest opvallende was \u2018Bekijk winkelwagen\u2019, en \u2018Afrekenen\u2019 stond er pas onder. Wie wilde bestellen, kreeg dus eerst een omweg aangeboden. Er stond ook geen levertijd bij de knop, terwijl snelle levering in onze koopmotieven-survey het tweede motief was (24% van 378 antwoorden). Ongeveer 70% van het verkeer is mobiel, en eerdere tests lieten zien dat minder frictie op mobiel veel oplevert.",
                "principle": "Hick\u2019s law: hoe minder gelijkwaardige keuzes, hoe sneller de beslissing. Daarnaast visuele hi\u00ebrarchie en het wegnemen van onzekerheid: de levertijd beantwoordt de laatste vraag (\u2018wanneer heb ik het?\u2019) op het moment van afrekenen.",
                "hyp": "Als we in de cart drawer \u2018Afrekenen\u2019 de enige duidelijke actie maken en de levertijd erbij tonen, halen we de laatste frictie v\u00f3\u00f3r de checkout weg. Dat leidt tot meer bezoekers die de checkout bereiken en tot meer orders.",
                "metrics": [("+21,9%", "Klik op Afrekenen in de drawer", "significant"), ("-73,8%", "Klik op Bekijk winkelwagen", "zoals verwacht"), ("+0,3%", "Orders", "52% kans op winst"), ("-3,5%", "Omzet per bezoeker", "niet significant")],
                "note": "De test liep 34 dagen met ongeveer 3.700 bezoekers per variant, op mobiel en desktop. Primaire metric: checkout bereikt (+2,7%, 71% kans op winst). De gemiddelde orderwaarde daalde met 2,2%, ook niet significant. Het aantal klikken op cross-sells op de winkelwagenpagina daalde met 69%. Dat doel hebben we pas later in de test toegevoegd en meten we vanaf 27 november.",
                "learn": "De winkelwagenpagina is geen omweg maar een verkoopmoment. Haal je die weg, dan gaan meer mensen direct naar afrekenen, maar ze zien minder cross-sells en de orderwaarde daalt licht. Netto levert het niets op. Dat is onze verklaring, die we niet apart hebben getoetst. Een deel van de klanten wil ook bewust een volledig overzicht zien voor het afrekenen: 7,5% klikte in de controle door naar de winkelwagen.",
                "next": "We voeren de variant niet door zoals hij is. In een vervolgtest houden we Afrekenen als hoofdactie en de levertijd, en tonen we cross-sells en de balk voor gratis verzending sterker in de drawer zelf. Ondertussen kijken we in opnames waarom bezoekers nog naar de winkelwagen gaan.",
                "img": "/assets/img/tests/s7.jpg",
                "alt": "Schuurman cart drawer op mobiel voor en na: Afrekenen als enige duidelijke knop, met levertijd eronder",
                "pinned": False,
            },
            {
                "id": "s6", "started": "2026-10-27", "status": "w", "duration": "31 dagen",
                "title": "Prijsvoordeel zichtbaar op de productkaart",
                "observation": "In onze koopmotieven-survey (140 bruikbare antwoorden) noemt 51% prijs als reden om bij Schuurman te bestellen, en 64% als aanbiedingen en gratis verzending meetellen. Toch stond er op de categorie- en zoekpagina’s alleen een generiek label ‘Aanbieding’, zonder percentage of bespaard bedrag, en gratis verzending was nergens op de productkaart te zien. Drie kopers noemden de verzendkosten als barrière.",
                "principle": "Prijsframing en anchoring: een doorgestreepte prijs dient als anker en een percentage maakt het voordeel concreet. Daarnaast verliesaversie: wie niet bestelt, mist de korting.",
                "hyp": "Als we het prijsvoordeel al op de productkaart laten zien, met percentages, het bespaarde bedrag en een label ‘Gratis verzending’, sluiten we aan op het belangrijkste koopmotief en verwachten we meer doorkliks naar productpagina’s en meer orders.",
                "metrics": [("+17,5%", "Gemiddelde orderwaarde", "significant"), ("+22,5%", "Orderwaarde op mobiel", "99,6% kans"), ("+12,5%", "Omzet per bezoeker", "trend, niet significant"), ("-2,4%", "Doorklik naar de productpagina", "primaire metric")],
                "note": "De test liep 31 dagen met ongeveer 1.100 bezoekers per variant. De primaire metric, de doorklik naar de productpagina, won niet. Wel voegden bezoekers vaker iets toe aan de winkelwagen (+4,7%) en nam het aantal orders toe (+4,6%, niet significant). Het besluit rust daarom op orderwaarde en omzet per bezoeker. Vooral duurdere producten waren afgeprijsd, en november had veel aanbiedingen, dus buiten zo’n periode kan het effect kleiner zijn.",
                "learn": "Prijsvoordeel zichtbaar maken stuurt naar een hogere orderwaarde, niet naar meer klikken: bezoekers kiezen gerichter en vaker een duurder product. We hebben de wijziging voor alle bezoekers aangezet. Omdat de test een bundel was, weten we nog niet welk onderdeel het effect geeft. Dat isoleren we met een vervolgtest: alleen het label ‘Gratis verzending’ tegenover alleen de kortingspercentages.",
                "img": "/assets/img/tests/s6.jpg", "alt": "Schuurman productkaarten voor en na: kortingspercentage, bespaard bedrag en label Gratis verzending",
                "pinned": False,
            },
            {
                "id": "s5", "started": "2026-10-14", "status": "n", "duration": "28 dagen",
                "title": "Compacte trust-sectie onder de add-to-cart",
                "observation": "70% van de productpagina-bezoekers voegt geen product toe aan de winkelwagen. Een deel twijfelt waarschijnlijk niet aan het product, maar aan de winkel: is deze shop betrouwbaar, en waarom hier bestellen en niet bij een grotere speler? Op de productpagina stond geen social proof, wel een lange lijst met acht losse USP's in dezelfde vorm, waardoor de belangrijkste punten niet opvielen. Ondertussen blijven er sterke trustsignalen onbenut: 235+ beoordelingen met gemiddeld 4,85/5, en een fysieke winkel met een vaste specialist.",
                "principle": "Vertrouwen en sociale bewijskracht: wie ziet dat anderen tevreden zijn en dat er een echt persoon achter de winkel staat, twijfelt minder.",
                "hyp": "Als we de losse checklist onder de add-to-cart vervangen door één compacte trust-sectie met de reviewscore (4,85/5 uit 235+ beoordelingen), een slider met klantreviews en Maarten als persoonlijke specialist, nemen we twijfel over de betrouwbaarheid van de winkel weg op het moment dat de bezoeker beslist. Dat leidt tot een hogere add-to-cart rate en een hogere algehele conversieratio.",
                "metrics": [("-0,6%", "Add-to-cart (primair)", ""), ("-3,3%", "Conversieratio", "28% kans op winst"), ("+2,75%", "Interactie op de pagina", "wel significant"), ("ca. -5%", "Omzet per bezoeker", "niet significant")],
                "note": "De test liep 28 dagen met 2.617 bezoekers in de controle en 2.673 in de variant. Primaire metric: add-to-cart rate op de productpagina. Secundair: conversieratio, klikken op WhatsApp naar Maarten en klikken naar de beoordelingenpagina. De omzet per bezoeker, berekend uit conversie en orderwaarde, komt uit op ongeveer -5%.",
                "learn": "Meer vertrouwen is niet meer verkopen: wie het voer al kent, wil vooral snel bestellen. Bezoekers deden wel meer op de pagina, maar bestelden niet vaker, en extra klikopties leiden mogelijk af van bestellen. Daarom hebben we de grote variant niet doorgevoerd.",
                "img": "/assets/img/tests/s5.jpg", "alt": "Schuurman productpagina op mobiel voor en na: compacte trust-sectie met reviews en persoonlijk advies",
                "next": "Als directe aanpassing, zonder nieuwe test, staat nu een vereenvoudigde versie live: de reviewscore als gewone tekst en een opgeschoonde lijst van vijf punten. De klikbare elementen die we verdachten van afleiden, zijn weggelaten. We volgen de add-to-cart rate over vier weken voor en na de wijziging.",
                "pinned": False,
            },
            {
                "id": "s3", "started": "2026-09-29", "status": "w", "duration": "15 dagen",
                "title": "Sticky add-to-cart op de productpagina",
                "observation": "Ongeveer 50% van de productpagina-bezoekers scrolt langs de add-to-cart-knop, waardoor de knop uit beeld verdwijnt. Dat kan betekenen dat klanten zich verder verdiepen in de productinformatie. Daarnaast voegt 70% van de bezoekers uiteindelijk geen product toe aan de winkelwagen.",
                "hyp": "Als we een ‘In winkelwagen’-balk fixeren zodra de originele knop uit beeld verdwijnt, nemen we de frictie weg op het moment dat de bezoeker overtuigd is. Dat leidt tot een hogere add-to-cart rate en een hogere algehele conversie.",
                "metrics": [("+29,52%", "Conversie (alle apparaten)", ""), ("+10,46%", "Omzet per bezoeker", ""), ("+41,03%", "Conversie mobiel", ""), ("+21%", "Omzet per bezoeker mobiel", "")],
                "note": "De test liep 15 dagen met 2.817 gebruikers en 287 conversies. Mobiel is 74% van het verkeer, en daar is de kans dat de variant beter is dan het origineel 99,60%. Op desktop (24% van het verkeer) daalden de conversie (-8,85%) en de omzet per bezoeker (-22,5%), maar dat is gebaseerd op slechts 67 conversies en dus niet te onderscheiden van toeval. De directe add-to-cart actie steeg op desktop wel met 12,32% (op basis van 168 acties). De gemiddelde orderwaarde daalde, maar het hogere aantal bestellingen compenseert dat ruim.",
                "learn": "De sticky balk werkt duidelijk op mobiel, waar het merendeel van de bezoekers zit. Op desktop is de data te beperkt voor een conclusie. We hebben de balk op de hele website doorgevoerd en nemen daarmee een berekend risico voor desktop, dat we blijven volgen.",
                "img": "/assets/img/tests/s3.jpg", "alt": "Schuurman productpagina op mobiel voor en na: sticky add-to-cart-balk onderaan",
                "pinned": False,
            },
            {
                "id": "s4", "started": "2026-09-21", "status": "w", "duration": "23 dagen",
                "title": "Homepage met de dierenwinkel centraal",
                "observation": "Het grootste deel van de omzet komt uit dierenvoeding, maar de homepage presenteerde zich vooral als hengelsportwinkel. De aandacht van bezoekers ging dus niet naar waar Schuurman het meest verkoopt.",
                "hyp": "Als we de homepage opsplitsen in een duidelijke ingang voor de dierenwinkel en een voor de hengelsport, met de dierenartikelen centraal, vinden meer bezoekers sneller wat ze zoeken en neemt de omzet per bezoeker toe.",
                "metrics": [("+49,87%", "Omzet per bezoeker", "94,7% kans op winst"), ("+28,81%", "Conversieratio", ""), ("+16,43%", "Gemiddelde orderwaarde", ""), ("+188%", "Omzet per bezoeker op desktop", "99% kans")],
                "note": "De test liep 23 dagen met 1.073 bezoekers en 116 conversies, dus de aantallen zijn klein. Op desktop (23% van het verkeer) is het resultaat statistisch overtuigend: de conversie meer dan verdubbelde. Op mobiel (74% van het verkeer) was de trend positief (+18% omzet per bezoeker), maar met 83 conversies is het volume te laag voor een harde conclusie; daar bleef de kans op winst op 70% steken.",
                "learn": "Meer aandacht voor de dierenartikelen zorgt voor meer omzet, en bezoekers op desktop reageren sterk op visuele sturing. We kunnen met enige zekerheid zeggen dat deze weergave beter aansluit bij wat bezoekers willen zien. We hebben de nieuwe homepage doorgevoerd.",
                "pinned": False,
            },
            {
                "id": "s2", "started": "2026-09-11", "status": "n", "duration": "18 dagen",
                "title": "Productpagina opschonen: kleinere broodkruimels en geen filterknop",
                "hyp": "Als we de overbodige filterknop weghalen en de grote broodkruimelbalk op mobiel verkleinen, stijgt het add-to-cart-percentage, omdat de kerninformatie (titel, prijs en bestelknop) dan direct zichtbaar is zonder te scrollen.",
                "metrics": [("+3,9%", "Conversieratio", "8,13% tegen 7,82%"), ("-3,0%", "Omzet per bezoeker", ""), ("+2,3%", "Orderwaarde op mobiel", ""), ("64%", "Kans dat de variant beter is", "onder de 90% is het toeval")],
                "note": "De test liep 18 dagen met 3.814 bezoekers en 304 conversies. De conversieratio steeg licht, maar de omzet per bezoeker daalde, en de kans op winst bleef op ongeveer 64%.",
                "learn": "Kleine visuele ruis wegnemen verandert het gedrag van bezoekers niet merkbaar. Cosmetische aanpassingen zijn geen A/B-test waard. We stopten de test en gebruikten het verkeer voor een grotere test: de nieuwe homepage met de dierenwinkel centraal.",
                "pinned": False,
            },
            {
                "id": "s2", "date": "2026-09-11", "status": "n", "duration": "18 dagen",
                "title": "Productpagina opschonen: filterknop en broodkruimelbalk (mobiel)",
                "hyp": "Als we de overbodige filterknop verwijderen en de massieve broodkruimelbalk op mobiel minimaliseren, stijgt het add-to-cart-percentage. Dat komt doordat we de cognitieve overbelasting verlagen en de kerninformatie (titel, prijs en bestelknop) direct in het eerste zichtbare scherm plaatsen.",
                "metrics": [("+3,91%", "Conversie (alle apparaten)", ""), ("-3,01%", "Omzet per bezoeker", ""), ("+1,86%", "Conversie mobiel", ""), ("+2,33%", "Orderwaarde mobiel", "")],
                "note": "De test liep van 11 t/m 29 september met 3.814 gebruikers en 304 conversies. De kans dat de variant beter presteert dan het origineel is 63,62%. Dat is ruim onder de gebruikelijke 90 tot 95%, dus de uitkomst is niet te onderscheiden van toeval.",
                "learn": "Het opschonen van de productpagina geeft geen betrouwbaar verschil: de conversie steeg licht, maar de omzet per bezoeker daalde licht.",
                "img": "/assets/img/tests/s2.jpg", "alt": "Schuurman productpagina op mobiel voor en na het opschonen",
                "pinned": False,
            },
        ],
    },
}
CASES_COMING_SOON = []

# Logo-muur: alle logo's zijn vooraf eenkleurig (merkblauw) en op gelijke visuele grootte gebracht.
# Nieuw logo toevoegen: afbeelding in assets/img/logos/ en een regel hieronder (naam, bestand, breedte, hoogte, optionele link).
CLIENT_LOGOS = [
    ("Schuurman Dier & Hengelsport", "schuurman.png", 120, 28, "/cases/schuurman/"),
    ("Ecodor", "ecodor.png", 68, 50, "/cases/ecodor/"),
    ("Hulpmiddelenspecialist.nl", "hulpmiddelenspecialist.png", 91, 37, None),
    ("Bidet.nl", "bidet.png", 111, 30, "/cases/bidet/"),
    ("Drempelhulp", "drempelhulp.png", 150, 22, None),
    ("Home Care Innovation", "home-care-innovation.png", 98, 35, None),
    ("Pro-Darts.be", "pro-darts.png", 129, 26, None),
    ("Camping Jagtveld", "jagtveld.png", 98, 35, None),
    ("Petite Zara", "petite-zara.png", 81, 42, "/cases/petite-zara/"),
    ("Vestiti del Capo", "capo.png", 54, 54, None),
]


def row_logo(slug):
    for name, f, w, h, href in CLIENT_LOGOS:
        if href == f"/cases/{slug}/":
            return f'<img class="rowlogo" src="/assets/img/logos/{f}" alt="" width="{round(w*.62)}" height="{round(h*.62)}">'
    return ""


def build_logo_wall(h2="Webshops waarvoor we werken"):
    cells = []
    for i, (name, f, w, h, href) in enumerate(CLIENT_LOGOS):
        img = f'<img src="/assets/img/logos/{f}" alt="{name}" width="{w}" height="{h}" loading="lazy">'
        inner = f'<a href="{href}" aria-label="{name}: bekijk de case">{img}</a>' if href else img
        cells.append(f'<li data-reveal style="--d:{i}">{inner}</li>')
    return f'<section><h2 data-reveal>{h2}</h2><p class="lead" data-reveal>Webshops in onder meer huisdieren, hobby\u2019s en care. Bij een deel daarvan lees je hier de volledige case.</p><ul class="logos">{"".join(cells)}</ul></section>'


GOOGLE_REVIEWS_URL = "https://share.google/dzaxrX2aVZA24SoVb"
TESTIMONIALS = [
    ("Wij zijn ontzettend tevreden over de samenwerking met Boldframe […]. Vanaf het eerste contact verliep alles soepel en professioneel. […] Hij denkt mee, schakelt snel en weet technische wensen perfect te vertalen naar een gebruiksvriendelijke website.", "Robin Kanters", "Ecodor"),
    ("Van idee tot een werkende webshop voor onze camping: alles liep soepel. Er is goed meegedacht. Fijn contact en snel schakelen. Zeer tevreden met het eindresultaat.", "Mark Leerdam", "Camping Jagtveld"),
]


def build_offer(id_attr=' id="scan"'):
    return f'''<section{id_attr}><h2 data-reveal>Plan je gratis quickscan</h2><p class="lead" data-reveal>Een eerste blik op je webshop, klaar in ongeveer 4 tot 5 werkdagen. Geen verbeterlijst die omzet garandeert, en je zit nergens aan vast.</p>
<div class="offer">
<div data-reveal style="--d:0"><span class="tag">Onderdeel 1</span><h3>Klantflow- en funnelcheck</h3><p>Ik controleer of alle relevante informatie op het juiste moment getoond wordt en of de nodige vertrouwenssignalen naar voren komen. In Figma breng ik de hele funnel in kaart en plak ik notities op de plekken waar de site beter kan, volgens een vast format voor een heuristische analyse.</p></div>
<div data-reveal style="--d:1"><span class="tag">Onderdeel 2</span><h3>Gesprek van een half uur</h3><p>We bespreken de bevindingen en de thema’s die verder onderzoek verdienen. Daarna kun je zelf aan de slag, of we bepalen samen hoe ik kan helpen.</p></div>
</div></section>'''


def build_testimonials():
    cards = "".join(
        f'<figure data-reveal style="--d:{i}"><blockquote>{q}</blockquote><figcaption><b>{n}</b>, {r}</figcaption></figure>'
        for i, (q, n, r) in enumerate(TESTIMONIALS)
    )
    return f'<section><h2 data-reveal>Wat klanten zeggen</h2><div class="quotes">{cards}</div><p data-reveal><a href="{GOOGLE_REVIEWS_URL}" target="_blank" rel="noopener">Lees alle reviews op Google →</a></p></section>'


STATUS_LABEL = {"w": "Winnaar", "v": "Verliezer", "l": "Loopt nog", "n": "Inconclusief"}

FUNNEL_DEMO = [
    ("1", "Homepage", "hero", "De hero wordt goed gezien, maar de blokjes met voordelen daaronder krijgen nauwelijks scroll.", "Waardepropositie"),
    ("2", "Menu", "menu", "Veel kliks op ‘Sale’, bijna geen op de categorie waar de meeste omzet vandaan komt.", "Prijsbewust"),
    ("3", "Collectiepagina", "list", "Filters worden amper gebruikt, bezoekers scrollen lang door een lijst zonder te kiezen.", "Effectiviteit"),
    ("4", "Productpagina", "pdp", "Beoordelingen staan onder de vouw. Veel kliks op de foto’s, weinig op de beschrijving.", "Vertrouwen"),
    ("5", "Winkelwagen", "cart", "Bezoekers klikken op de verzendinformatie. Die staat er niet op de pagina zelf.", "Vertrouwen"),
    ("6", "Checkout", "form", "Veel rage clicks bij het kortingscodeveld. Bezoekers gaan zoeken naar een code.", "Prijsbewust"),
    ("7", "Bedankpagina", "thanks", "Bezoekers scrollen niet door. Geen vervolgstap zichtbaar zonder scrollen.", "Effectiviteit"),
]
def funnel_demo_html():
    cols = ""
    for n, t, k, note, theme in FUNNEL_DEMO:
        cols += f'<div class="fb-col"><div class="fb-h"><span>{n}</span>{t}</div><div class="fb-page fb-{k}" aria-hidden="true"><i></i><i></i><i></i><b></b></div><div class="fb-note"><span class="fb-theme">{theme}</span>{note}</div></div>'
    return f'<figure class="fb"><div class="fb-scroll"><div class="fb-grid">{cols}</div></div><figcaption>Fictief voorbeeld ter illustratie: de zeven pagina’s naast elkaar, met bovenaan de paginatitel en eronder notities met een thema.</figcaption></figure>'

HEAT_QUESTIONS = [
    ("Moment", ["Gebruik ik heatmaps aan het begin van een onderzoeksperiode, in plaats van er constant naar te kijken?"]),
    ("Klantreis", ["Zet ik de pagina’s van homepage tot bedankpagina naast elkaar in één overzicht?"]),
    ("Notities", ["Leg ik per pagina vast waar bezoekers volgens mij tegenaan lopen?"]),
    ("Thema’s", ["Bundel ik die notities in thema’s die over meerdere pagina’s lopen?"]),
    ("Meerdere bronnen", ["Onderbouw ik hypotheses ook met interviews, reviews, klantenservicevragen of analytics?"]),
]
CONV_QUESTIONS = [
    ("Klanten", ["Weet ik uit de eigen woorden van klanten waarom ze bij mij kopen?", "Weet ik waar kopers bijna over twijfelden?", "Weet ik welke vragen klanten steeds stellen, per mail, chat of telefoon?"]),
    ("Gedrag", ["Bekijk ik mijn conversieratio per apparaat en verkeersbron?", "Heb ik met heatmaps of sessieopnames gekeken wat bezoekers wel en niet zien?"]),
    ("Ervaring", ["Heb ik minstens vijf mensen op mijn site laten observeren zonder te helpen?"]),
    ("Beslissen", ["Leg ik bij elke wijziging vast waarom ik hem doorvoer en hoe ik het effect beoordeel?"]),
]
INSIGHTS = {
    "koopmotieven-survey-webshop": {
        "title": "Waarom kocht je hier, en waar twijfelde je over?",
        "date": "2026-11-30",
        "publish": "2026-11-30",
        "dek": "Twee vragen aan kopers leveren ons meer op dan de meeste dashboards: waarom ze hier kochten en waar ze bijna over twijfelden. Zo zetten we de survey op, en zo gebruiken we de antwoorden.",
        "body": [
            "<figure class=\"fig\"><img src=\"/assets/img/insights/koopmotieven-survey.jpg\" alt=\"De vraag ‘Waarom kocht je hier?’ op een blauwe achtergrond met bergen\" width=\"1200\" height=\"630\" loading=\"lazy\"></figure>",
            "## Eerst de vraag, dan de data",
            "Een dashboard laat zien wat bezoekers doen. Waarom ze dat doen, zie je er niet in. Daarom beginnen we bij elke webshop niet bij de cijfers, maar bij wat er al leeft: wat denkt de klant, en wat willen wij weten. Een korte survey direct na de aankoop, gemaakt in Tally, is daar onze eerste stap voor.",
            "## De twee vragen die elke keer terugkomen",
            "<ul><li><strong>Waarom kocht je bij ons?</strong></li><li><strong>Wat deed je bijna twijfelen?</strong></li></ul>",
            "We gebruiken bij elke webshop dezelfde basisopzet, zodat de resultaten tussen shops vergelijkbaar zijn. Alles wat daar bovenop komt, hangt af van wat we willen weten.",
            "## Wat het bij twee webshops opleverde",
            "<ul><li><strong>Ecodor</strong> (95 kopers): zelfs kopers twijfelen nog aan de werking van het product en aan de oprechtheid van de site.</li><li><strong>Een webshop voor dierenvoeding</strong> (378 bruikbare antwoorden, 16 oktober tot en met 11 november 2026): 52% noemt prijs als reden om te bestellen, en met aanbiedingen en gratis verzending erbij ruim twee op de drie kopers. Daarna volgen snelle of goede levering (24%) en eerder besteld (23%).</li></ul>",
            "Bij de dierenvoedingswebshop stond op de categoriepagina’s alleen een generiek label ‘Aanbieding’. Dat werd de basis voor <a href='/insights/prijsvoordeel-productkaart-orderwaarde/'>een test met het prijsvoordeel op de productkaart</a>. Zonder de survey hadden we niet geweten dat prijs voor zoveel kopers de reden is.",
            "Alle resultaten van de eerste ronde staan in een korte carrousel: <a href='/assets/downloads/survey-resultaten-koopmotieven.pdf'>download de resultaten als PDF</a>.",
            "## Wanneer is een vraag uitgeput?",
            "Bij de dierenvoedingswebshop gaven de laatste 238 antwoorden hetzelfde beeld als de eerste 140. Dan leert de vraag je niets nieuws meer en vervang je hem in de volgende ronde door een vraag over iets wat je nog niet weet.",
            "Op de vraag wat kopers bijna deed twijfelen kwamen ruim 60 antwoorden met een echte barrière. Bij benadering: prijzen vergelijken of elders goedkoper (ongeveer 10), assortiment en voorraad (ongeveer 10), vertrouwen bij nieuwe klanten (ongeveer 8), verzendkosten (ongeveer 6) en levertijd en bezorging (ongeveer 4).",
            uitleg("Waar twijfelden kopers over?", [("±10", "prijzen vergelijken of elders goedkoper"), ("±10", "assortiment en voorraad"), ("±8", "vertrouwen bij nieuwe klanten")], "Ruim 60 antwoorden met een echte barrière, bij benadering. Verzendkosten (±6) en levertijd (±4) volgen."),
            "## Welke vragen kun je erbij zetten?",
            "Stel de vragenlijst bij zodra de antwoorden zich gaan herhalen en de eerste inzichten binnen zijn. Voorbeelden voor een volgende ronde: hoe kwam je bij ons terecht, zocht je nog iets dat je niet kon vinden, bestel je weleens bij een concurrent. Voor bezoekers die afhaken kun je een korte exit-poll gebruiken.",
            "Eén vraag zetten we er altijd bij, direct na de aankoop: ‘Hoe makkelijk was het om je bestelling te plaatsen?’ op een schaal van 1 tot 7. Dat is de Customer Effort Score. Hij meet precies waar wij aan werken: de wrijving in de funnel. Een lage of dalende score is een signaal om de sessie-opnames en de funnel te bekijken.",
            "## Wat je met de antwoorden doet",
            "<ol><li>Zet elke observatie op een los kaartje, met de bron erbij.</li><li>Leg kaartjes die over hetzelfde onderliggende probleem of dezelfde drijfveer gaan bij elkaar.</li><li>Geef het thema een naam, als klantbehoefte, drijfveer of blokkade.</li><li>Weeg het thema: hoe vaker en uit hoe meer verschillende bronnen het terugkomt, hoe sterker het is. Een thema uit drie bronnen weegt zwaarder dan tien kaartjes uit één bron.</li></ol>",
            "Open antwoorden zijn ook input voor de 5 Whys: vijf keer achter elkaar ‘waarom?’ vragen, tot je bij de echte drijfveer uitkomt.",
            "## Wat een survey niet is",
            "<ul><li>Alleen kopers antwoorden. Wie afhaakte, hoor je niet. Daar is de exit-poll voor.</li><li>Klanten zijn niet rationeel. Wat ze zeggen, leggen we daarom altijd naast wat ze doen. Een twijfel uit de survey wordt pas een sterk thema als we hem ook in het gedrag terugzien.</li><li>Een survey levert hypotheses op, geen bewijs. Bewijs komt uit een A/B-test.</li><li>Je hebt genoeg bestellingen nodig om voldoende reacties te krijgen.</li></ul>",
            "## Stel je eigen survey samen",
        ],
        "steps": [],
        "tool": "surveygen",
        "faq": [
            ("Wanneer stuur je een koopmotieven-survey?", "Direct na de aankoop, bijvoorbeeld op de bedankpagina. Dan is de beslissing nog vers."),
            ("Hoeveel vragen zet je in de survey?", "Begin met twee: waarom kocht je bij ons, en wat deed je bijna twijfelen. Voeg vragen toe zodra de antwoorden zich gaan herhalen."),
            ("Wat is de Customer Effort Score?", "Een vraag direct na de aankoop: ‘Hoe makkelijk was het om je bestelling te plaatsen?’ op een schaal van 1 tot 7. Een lage of dalende score is een signaal om te zoeken naar wrijving in de funnel."),
        ],
    },
    "testduur-vooraf-bepalen": {
        "title": "Bepaal de duur van je A/B-test vooraf, en houd je eraan",
        "date": "2026-12-16",
        "publish": "2026-12-16",
        "dek": "Na 15 dagen stond onze test op +9,4% met 95% kans. Na 28 dagen was het -0,6%. Daarom leggen we de looptijd vooraf vast, in volle weken, en wijken we er niet van af. Zo reken je hem uit.",
        "body": [
            "## Wat er gebeurde",
            "Bij een webshop voor dierenvoeding testten we een compacte trust-sectie onder de add-to-cart-knop. Na 15 dagen stond de add-to-cart rate op +9,4%, met 95% kans dat de variant beter was. Na 28 dagen stond hij op -0,6%. Waren we na 15 dagen gestopt, dan hadden we een winnaar uitgerold die geen winnaar was.",
            "Bij een titeltest voor Ecodor zagen we het andersom: de doorklik stond na 9 dagen op -11% en na 18 dagen rond nul.",
            uitleg("Zo schommelt een test", [("+9,4%", "Add-to-cart rate na 15 dagen, met 95% kans dat de variant beter was."), ("−0,6%", "Dezelfde test na 28 dagen."), ("−11%", "Doorklik bij de Ecodor-titeltest na 9 dagen. Na 18 dagen rond nul.")], "Een vroege uitslag is geen eindstand."),
            "## Waarom een test heen en weer schommelt",
            "In de eerste dagen zijn er weinig gebeurtenissen, dus het percentage schommelt flink door een paar bestellingen meer of minder. Dat een test vroeg 95% kans laat zien, betekent niet dat hij die kans houdt. Wie elke dag kijkt en stopt zodra het groen is, heeft een veel grotere kans op een schijnwinnaar dan de 5% of 10% die hij dacht te accepteren. Een vroeg gestopte test toont bovendien vaker een effect dat te groot is.",
            "<figure class='fig cartoon'><img src='/assets/img/cartoons/wait-for-it.webp' alt='Cartoon in drie plaatjes: op dag 2 stijgt de testgrafiek en wil de HiPPO live, op dag 7 schommelt de lijn, op dag 14 ligt hij plat en zegt de onderzoeker: told you' width='1260' height='640' loading='lazy'><figcaption>Dag 2: hij wint, live zetten! Dag 14: de lijn ligt plat. Daarom kijken we niet voortijdig mee.</figcaption></figure>",
            "## De regel: bepaal de looptijd vooraf, in volle weken",
            "<ol><li>Reken vooraf uit welk effect je met jouw verkeer kunt meten.</li><li>Kies een looptijd in volle weken, zodat elke weekdag even vaak meetelt. Op maandag koopt een klant anders dan op zondag.</li><li>Hoe lang dat is, hangt volledig af van je verkeer en conversies. In de regel houden wij minimaal twee volle weken aan: dan heb je twee volledige weekcycli, want consumenten shoppen in het weekend anders dan doordeweeks. Heb je te weinig bestellingen om in twee weken het effect te meten dat je verwacht, dan duurt de test langer. Beoordeel nooit eerder.</li><li>Schrijf de einddatum op voordat de test start, samen met de besluitregel, bijvoorbeeld: ‘inconclusief betekent doorvoeren, duidelijk negatief betekent terugzetten’.</li><li>Hou je eraan. Stop niet eerder omdat het groen is, en verleng niet omdat het ‘bijna’ significant is.</li></ol>",
            "Eén uitzondering spreken we vooraf af: een bloeder-regel. Daalt de omzet per bezoeker hard, bijvoorbeeld -15% of slechter op meer dan 100 bestellingen, dan stoppen we eerder om de schade te beperken.",
            "## De rekensom",
            "Het kleinste effect dat je kunt meten, is bij een vuistregel ongeveer de wortel van 9 gedeeld door N. Daarbij gaan we uit van 90% kans (eenzijdig) en 80% power, en is N het aantal gebeurtenissen per variant, zoals bestellingen of add-to-carts. Bij 95% zekerheid (tweezijdig) wordt het de wortel van 16 gedeeld door N.",
            "Voorbeeld voor een webshop met ongeveer 1.000 bestellingen per 28 dagen en 90% kans:",
            "<ul><li><strong>4 weken:</strong> zo’n 500 bestellingen per variant, kleinste meetbare effect op conversie ongeveer 13%.</li><li><strong>6 weken:</strong> zo’n 750 bestellingen per variant, ongeveer 11%.</li><li><strong>8 weken:</strong> zo’n 1.000 bestellingen per variant, ongeveer 9,5%.</li></ul>",
            uitleg("Kleinste meetbare effect op conversie", [("±13%", "na 4 weken, met zo’n 500 bestellingen per variant."), ("±11%", "na 6 weken, met zo’n 750 bestellingen per variant."), ("±9,5%", "na 8 weken, met zo’n 1.000 bestellingen per variant.")], "Voor een webshop met ongeveer 1.000 bestellingen per 28 dagen, bij 90% kans."),
            "Voor omzet per bezoeker ligt het kleinste meetbare effect ruwweg 1,3 tot 1,5 keer hoger dan voor conversie. Ligt het kleinste meetbare effect boven wat de wijziging realistisch kan opleveren, dan test je haar niet apart. Dan voer je haar door op basis van onderzoek, of bundel je meerdere kleine wijzigingen tot één grotere test.",
            "Wil je het uitrekenen op bezoekers en conversieratio, gebruik dan ook <a href='/insights/hoeveel-verkeer-om-te-testen/'>Hoeveel verkeer heb je nodig om te testen?</a>",
            "## Plan je testduur",
        ],
        "steps": [],
        "tool": "plantest",
        "faq": [
            ("Hoe lang moet een A/B-test duren?", "Dat bepaal je vooraf, in volle weken, op basis van het effect dat je met jouw aantal bestellingen of add-to-carts kunt meten. Dat hangt volledig af van je verkeer. In de regel houden wij minimaal twee volle weken aan, zodat je twee volledige weekcycli hebt (in het weekend shoppen consumenten anders dan doordeweeks). Heb je minder bestellingen, dan duurt het langer."),
            ("Mag je een A/B-test eerder stoppen als hij al significant is?", "Nee. Een vroege winnaar is vaak geen winnaar, en een vroeg gestopte test overschat het effect. De uitzondering is een vooraf afgesproken bloeder-regel, bijvoorbeeld bij -15% omzet per bezoeker op meer dan 100 bestellingen."),
            ("Waarom in volle weken?", "Omdat het gedrag per weekdag verschilt. Met volle weken telt elke dag even vaak mee in beide varianten."),
        ],
    },
    "segmenten-ab-test-te-weinig-data": {
        "title": "Mobiel wint, desktop weten we niet: segmenten in een A/B-test",
        "date": "2026-12-03",
        "publish": "2026-12-03",
        "dek": "Bij twee tests won mobiel duidelijk, terwijl desktop een ander beeld gaf op slechts zo’n 60 conversies. Toeval kan dan tientallen procenten verschil veroorzaken. Reken hieronder zelf uit of een segment te geloven is.",
        "body": [
            "## Het gemiddelde verbergt het verhaal",
            "Bij elke analyse kijken we niet alleen naar het totaal, maar ook naar apparaat, nieuwe en terugkerende bezoekers en marketingkanaal. Een gemiddelde over alle bezoekers verbergt bijna altijd het echte verhaal. Bij de meeste webshops zit het merendeel van het verkeer op mobiel, dus dat segment bepaalt grotendeels het totaal.",
            "Bij twee recente tests zagen we hetzelfde patroon: mobiel liet een duidelijk effect zien, desktop gaf een ander beeld.",
            "<ul><li><strong>Sticky add-to-cart bij Schuurman:</strong> 15 dagen, 2.817 gebruikers en 287 conversies. Mobiel is 74% van het verkeer en daar is de kans dat de variant beter is 99,60%. Op desktop daalden de conversie (-8,85%) en de omzet per bezoeker (-22,5%).</li><li><strong>Toepassingsgebied bij Ecodor:</strong> op mobiel +22,9% omzet per bezoeker (91,7% kans dat de variant beter is), op desktop -7,1%.</li></ul>",
            "## Waarom die desktopcijfers niets zeggen",
            "Het desktopsegment bij Schuurman bevatte 67 conversies, dat bij Ecodor 63. Verdeeld over twee versies zijn dat zo’n dertig conversies per versie. Met zo weinig bestellingen schuift het percentage al flink door een paar bestellingen meer of minder.",
            uitleg("Waarom die desktopcijfers niets zeggen", [("±30", "conversies per versie in het desktopsegment (67 en 63 conversies in totaal)."), ("−37% tot +58%", "is het 95%-interval bij ongeveer 33 conversies per versie. Daar past alles in.")]),
            "Een rekenvoorbeeld: bij ongeveer 33 conversies en 340 bezoekers per versie ligt het 95%-interval, rond een gemeten verschil van nul, tussen ongeveer -37% en +58%. In dat bereik past ‘de variant werkt niet’, ‘het maakt niets uit’ en ‘de variant werkt ook op desktop’. De cijfers zeggen dus niets over desktop, in beide richtingen.",
            "## Zoveel segmenten, zoveel kansen op toeval",
            "Kijk je naar één segment met 95% zekerheid, dan is de kans op een toevallige winnaar 5%. Kijk je naar vijf segmenten, zoals apparaat, nieuw of terugkerend, kanaal, land en productcategorie, dan is de kans dat er minstens één toevallig significant lijkt al zo’n 23%. Daarom bepalen we vooraf welke segmenten we bekijken, en is een uitslag in een klein segment voor ons een hypothese voor een vervolgtest, geen resultaat.",
            uitleg("Zoveel segmenten, zoveel kansen op toeval", [("5%", "kans op een toevallige winnaar bij één segment."), ("23%", "kans dat minstens één van vijf segmenten toevallig significant lijkt.")], "Daarom bepalen we vooraf welke segmenten we bekijken."),
            "## Wat wij ermee doen",
            "<ul><li>We besluiten op de uitslag van het totaal en van het grootste segment. Bij Schuurman en Ecodor is dat mobiel.</li><li>Is een klein segment onzeker, dan zeggen we dat: ‘te beperkt voor een conclusie’. Niet ‘het werkt niet’ en niet ‘het werkt wel’.</li><li>Bij Ecodor hebben we de aanpassing alleen op mobiel doorgevoerd. Bij Schuurman staat de sticky balk op de hele site aan, en nemen we daarmee een berekend risico voor desktop dat we blijven volgen.</li><li>Willen we echt weten of een wijziging op desktop werkt, dan moet dat segment zelf genoeg conversies halen. Dat betekent een langere test of een test speciaal voor desktop.</li></ul>",
            "Het kan best zijn dat desktopbezoekers anders reageren. Dat is een serieuze mogelijkheid, alleen is het met deze aantallen niet te zeggen. Dat ‘we weten het niet’ het eerlijke antwoord is, vinden we waardevoller dan een percentage dat er mooi uitziet.",
            "Hoeveel conversies een segment nodig heeft, hangt af van het effect dat je wilt aantonen. Daar rekenen we mee in <a href='/insights/hoeveel-verkeer-om-te-testen/'>Hoeveel verkeer heb je nodig om te testen?</a>",
            "## Is dit segment te geloven?",
        ],
        "steps": [],
        "tool": "segcheck",
        "faq": [
            ("Wat is een segment in een A/B-test?", "Een deel van de bezoekers in de test, bijvoorbeeld alleen mobiel, alleen nieuwe bezoekers of alleen verkeer uit Google Ads."),
            ("Mag je een A/B-test per apparaat beoordelen?", "Ja, maar alleen als elk segment genoeg conversies heeft. Bij zo’n dertig conversies per versie kan het echte verschil tientallen procenten afwijken van wat je meet. Beslis dan op het totaal en het grootste segment."),
            ("Waarom is een test vaak op mobiel wel significant en op desktop niet?", "Omdat bij de meeste webshops het merendeel van het verkeer op mobiel zit en dat segment sneller genoeg conversies haalt. Dat zegt niets over of desktop anders reageert: je weet het alleen niet."),
        ],
    },
    "meer-vertrouwen-is-niet-meer-verkopen": {
        "title": "Meer vertrouwen is niet meer verkopen",
        "date": "2026-12-17",
        "publish": "2026-12-17",
        "dek": "Bij twee webshops voegden we extra social proof toe aan de productpagina, en twee keer leverde dat geen winst op. Dit is wat we zagen, wat we niet weten, en een check of jouw shop dit nodig heeft.",
        "body": [
            "Overal lees je dat je meer vertrouwen moet wekken: voeg reviews toe, laat je beoordeling zien, zet er een gezicht bij. Het klinkt logisch. Wij testten het bij twee webshops.",
            "## Twee shops, dezelfde uitkomst",
            "<ul><li><strong>Ecodor:</strong> uit onze koopmotieven-survey (95 kopers) bleek dat zelfs kopers nog twijfelen aan de werking van het product. Onder de trust-box, waar al een beoordeling van 4,9 stond, plaatsten we een slider met zes echte klantreviews. De omzet per bezoeker kwam op -3 tot -9%. We stopten de test voortijdig.</li><li><strong>Een webshop voor dierenvoeding:</strong> 70% van de productpaginabezoekers voegt niets toe aan de winkelwagen, en er stonden trustsignalen ongebruikt: 235+ beoordelingen met gemiddeld 4,85 en een fysieke winkel met een vaste specialist. We vervingen een lijst met acht USP’s door één compacte trust-sectie. De test liep 28 dagen met 2.617 en 2.673 bezoekers. De add-to-cart rate daalde met 0,6% en de conversie met 3,3% (28% kans op winst). Bezoekers deden wel meer op de pagina (+2,75%), maar bestelden niet vaker.</li></ul>",
            "## Wat we hieruit niet kunnen concluderen",
            "Beide tests waren inconclusief. Twee tests bij twee shops is een patroon om op te letten, geen wet.",
            "## Wat we denken dat er speelt",
            "Een hypothese, geen bewijs: bij een shop die al vertrouwen uitstraalt, bijvoorbeeld door een hoge beoordeling die al zichtbaar is, voegt extra bewijs niets toe en kan het afleiden. Bij deze webshop kennen veel bezoekers het voer al en willen ze vooral snel bestellen. Meer klikopties geven dan alleen meer redenen om niet te bestellen.",
            "Er is ook een mogelijk tegenvoorbeeld. Bij Ecodor leek een korte geruststelling direct onder de winkelwagenknop wel te helpen (+2,63% omzet per bezoeker, op 109 conversies). Dat zijn te weinig conversies om er zeker van te zijn, dus het is een aanwijzing en geen bewijs. Onze lezing is dat een concrete geruststelling op het beslismoment iets anders is dan meer algemeen bewijs elders op de pagina, maar dat is een lezing, geen bewezen verklaring.",
            "## Wat we nu doen",
            "<ul><li>Bij de dierenvoedingswebshop staat een vereenvoudigde versie live: de reviewscore als gewone tekst en een opgeschoonde lijst van vijf punten, zonder de klikbare elementen. We volgen de add-to-cart rate vier weken voor en na de wijziging.</li><li>Bij Ecodor blijft de pagina zoals hij was.</li><li>‘Meer vertrouwen’ is voor ons niet langer een standaardtest. We kijken eerst of er in het onderzoek een concrete twijfel zit en of die al op de pagina is beantwoord.</li></ul>",
            "## Heeft jouw shop extra vertrouwen nodig?",
        ],
        "steps": [],
        "tool": "trustcheck",
        "faq": [
            ("Helpen klantreviews op een productpagina altijd?", "Nee. Bij Ecodor en bij een webshop voor dierenvoeding leverde extra social proof geen winst op. Het hangt ervan af of er al vertrouwen is en of twijfel aan de betrouwbaarheid echt je belangrijkste rem is."),
            ("Waarom beïnvloeden trustsignalen de conversie soms niet?", "Als bezoekers de winkel of het product al kennen, of er al een sterk signaal zichtbaar is, voegt extra bewijs weinig toe en kan het afleiden van bestellen. Dat is een hypothese uit twee tests, geen vaste regel."),
        ],
    },
    "conversie-optimalisatiebureau-kiezen": {
        "title": "Conversie-optimalisatiebureau kiezen: 7 vragen die je moet stellen",
        "seo_title": "Conversie-optimalisatiebureau kiezen: 7 vragen + checklist",
        "seo_desc": "Zeven vragen die je een CRO-bureau of freelancer stelt voordat je kiest, met rode vlaggen en een checklist met score. Van een CRO-freelancer die zelf onder dezelfde vragen valt.",
        "date": "2026-12-28",
        "publish": "2026-12-28",
        "dek": "Je weet wat je wilt: meer omzet. Hoe je een partij kiest die je webshop echt verbetert, is lastiger. Zeven vragen, een paar rode vlaggen en een checklist met score. Dezelfde vragen gelden voor mij.",
        "body": [
            "Voor shopeigenaren is vaak één ding helemaal duidelijk, glashelder zelfs: ze willen meer bestellingen, meer omzet en hogere marges, en het marketingbudget moet zoveel mogelijk opleveren. Hoe ze daar komen is een tweede, en dat is veel lastiger.",
            "Veel shopeigenaren en e-commercemanagers hebben ervaring met marketingbureaus die gespecialiseerd zijn in het sturen van verkeer naar een website. Veel minder bedrijven hebben ervaring met bedrijven, freelancers of bureaus die echt hun website onder de loep nemen en gespecialiseerd zijn in het verbeteren van de shopervaring binnen de webwinkel. Vandaar deze pagina.",
            "Zelf ben ik een CRO-freelancer, en ik deel graag een paar tips waarmee je een partij kiest die je helpt bij CRO-werkzaamheden en het optimaliseren van de onsite-ervaring. Ik ben daarmee zelf ook een CRO-partij, dus dezelfde vragen gelden voor mij.",
            "## 1. Past je verkeer bij een testprogramma?",
            "Om CRO-werkzaamheden goed uit te voeren, zoals data-analyse, A/B-tests en klantonderzoek, heb je voldoende volume nodig om echt impact te maken en het gedrag van je bezoekers goed in kaart te brengen. Vraag daarom aan een bureau hoe het zijn werk wil doen met jouw verkeer en jouw aantallen. Zeker als je rond de ondergrens zit, die ik op ongeveer 500 bestellingen en 10.000 websitebezoekers per maand zet.",
            "Zit je daaronder, dan heb je een andere strategie nodig dan wanneer je vele duizenden bestellingen per maand hebt. De manier waarop je onderzoek doet en wijzigingen doorvoert, verandert dan. In de regel: bij hogere volumes test je veel meer, ook kleinere wijzigingen. Bij lagere volumes test je minder, voer je grotere wijzigingen door en implementeer je kleinere wijzigingen direct, zolang het onderzoek ze ondersteunt.",
            "Voor shops onder de 500 bestellingen per maand heb ik de CRO Kickstart: onderzoek en directe verbeteringen, zonder A/B-tests, in een vast traject van vier maanden. Meer daarover staat op de <a href='/prijzen/'>prijzenpagina</a>.",
            "## 2. Hoe werkt het bureau, en welk onderzoek doet het?",
            "De manier van werken van een CRO-bureau is erg belangrijk, dus vraag er altijd naar. Welk onderzoek gaat het bureau precies uitvoeren, en wat verwacht het daarbij te leren? Onderzoek ligt ten grondslag aan al het CRO-werk.",
            "Belooft een bureau verbetering door een lijstje met best practices af te werken, dan is dat een duidelijk negatief signaal. Waarom een checklist afvinken je webshop niet beter maakt, lees je in ons artikel over <a href='/insights/geen-best-practices-webshop/'>best practices</a>.",
            "## 3. Wie doet welk werk?",
            "Spreek vooraf af welk werk het bureau precies voor je uitvoert. Het kan zijn dat een bureau alleen het onderzoek doet en de tests draait, en dat iemand binnen jouw bedrijf daarna de winnaars op de site moet doorvoeren. Zorg er dan voor dat daar iemand voor beschikbaar is. Ik doe het onderzoek, de tests en ook de implementatie van winnaars zelf.",
            "## 4. Hoe transparant zijn de resultaten?",
            "Geef aan dat je resultaten zo transparant mogelijk wilt inzien, met het verhaal dat de data vertelt. Wat is er geleerd van de test, en wat is de meest logische vervolgactie na dit resultaat? Wanneer is een winnaar echt een bewezen winnaar? En wat is de gemiddelde winrate van het experimentprogramma?",
            "## 5. Hoeveel tests winnen er echt?",
            "Bij de meeste experimentprogramma\u2019s is ongeveer 1 op de 10 experimenten een bewezen winnaar. Dat blijkt uit cijfers die grote partijen als Booking.com, Airbnb, Microsoft en Google hebben gedeeld. Externe CRO-bureaus adverteren meestal met 1 op 5 of 1 op 3 experimenten die een winnaar zijn. Dat verschilt per volwassenheid van een experimenttraject, de samenwerking met de klant en meer. Ook voor mij zal het variëren.",
            "Ga daarom niet blind af op het gepresenteerde getal, maar onthoud dat de meeste tests \u2018falen\u2019 of geen significant resultaat opleveren. Wel is het belangrijk dat jij als klant, en zeker ook het bureau, daarvan leert. Zorg dus dat ook verliezende tests open en transparant met je worden gedeeld, met een learning erbij.",
            "## 6. Van wie zijn het onderzoek en de inzichten?",
            "Controleer altijd dat jij als klant ook na het stoppen van de samenwerking eigenaar blijft van het onderzoek en de inzichten die zijn opgedaan. Vraag aan het begin van de samenwerking of en hoe het bureau dit bij het stoppen overdraagt. Je hebt het bureau veel geld betaald voor dit onderzoek, dus je moet de resultaten te allen tijde kunnen blijven gebruiken. Bij mij zijn alle inzichten, testresultaten en onderzoeksresultaten altijd van de klant.",
            "## 7. Wat kost het, en hoe lang zit je vast?",
            "Dan het kostenplaatje. Let in ieder geval op dat je geen langdurig contract aangaat, bijvoorbeeld voor een jaar. Een CRO-bureau zou zich in een periode van zo\u2019n zes maanden wel moeten kunnen bewijzen. Als dat niet in directe omzetgroei is, dan wel in onderzoek en een concreet plan om doelen te behalen.",
            "Bij mij zijn Start en Groei maandelijks opzegbaar. De CRO Kickstart en het Partner-traject lopen vier maanden en hebben een vaste einddatum. Alle prijzen staan open op de <a href='/prijzen/'>prijzenpagina</a>.",
            "## Rode vlaggen",
            "<ul><li>Testvoorbeelden die als winnaar worden aangeduid maar niet statistisch significant zijn. Dat zijn tests met te weinig data om iets over te beslissen, en dus alleen ruis.</li><li>Geen duidelijk plan voor het uitvoeren van onderzoek.</li><li>Geen duidelijk plan voor het documenteren van inzichten, of voor hoe ze aan jou worden overgedragen.</li><li>Bedrijven die simpelweg wat best practices implementeren of nepschaarste op je site creëren.</li></ul>",
            "Vraag ook na wie het onderzoek voor je doet en wie je contactpersoon is. Je wilt voorkomen dat je veel geld betaalt voor onderzoek, terwijl er achter de schermen iemand aan de knoppen draait die jij nooit spreekt.",
            "## Is dit bureau geschikt?",
            "Vink hieronder aan wat het bureau dat je overweegt al duidelijk heeft gemaakt. Twijfel je, laat het dan leeg: een onduidelijk antwoord is ook een antwoord.",
        ],
        "steps": [],
        "tool": "bureaucheck",
        "faq": [
            ("Waar let je op bij het kiezen van een conversie-optimalisatiebureau?", "Op zeven dingen: past het bij je aantal bestellingen, hoe werkt het (en welk onderzoek doet het), wie doet welk werk, hoe transparant zijn de resultaten, hoe eerlijk is het over de winrate, van wie blijven de inzichten als je stopt, en wat kost het en hoe lang zit je vast."),
            ("Hoeveel bestellingen heb je nodig voor A/B-testen?", "Ik zet de ondergrens op ongeveer 500 bestellingen en 10.000 websitebezoekers per maand. Daaronder werk je met onderzoek en directe verbeteringen in plaats van A/B-tests."),
            ("Hoeveel A/B-tests worden een winnaar?", "Bij de meeste experimentprogramma\u2019s is ongeveer 1 op de 10 experimenten een bewezen winnaar, volgens cijfers van grote partijen als Booking.com, Airbnb, Microsoft en Google. Bureaus noemen vaak 1 op 5 of 1 op 3. Een bureau dat alleen winnaars laat zien, laat je niet het hele plaatje zien."),
            ("Wat zijn rode vlaggen bij een CRO-bureau?", "Winnaars die niet statistisch significant zijn, geen duidelijk plan voor onderzoek, geen plan voor het vastleggen en overdragen van inzichten, het afwerken van een lijstje best practices, en nepschaarste op je site."),
            ("Hoe lang duurt het voordat een CRO-bureau zich bewezen heeft?", "In ongeveer zes maanden zou een bureau zich moeten kunnen bewijzen. Niet altijd in directe omzetgroei, maar wel in onderzoek en een concreet plan om doelen te halen."),
        ],
    },
    "prijsvoordeel-productkaart-orderwaarde": {
        "title": "Prijsvoordeel zichtbaar maken verhoogde de orderwaarde, niet de klikken",
        "date": "2027-01-14",
        "publish": "2027-01-14",
        "dek": "Onze primaire metric won niet, en toch zetten we de wijziging voor alle bezoekers aan. Zo hebben we dat afgewogen, en dit is wat een hogere orderwaarde je opbrengt.",
        "body": [
            "## Wat we zagen",
            "In onze koopmotieven-survey bij een webshop voor dierenvoeding noemde 51% prijs als reden om te bestellen, en 64% als aanbiedingen en gratis verzending meetellen (de eerste 140 bruikbare antwoorden, bij de start van de test). In de hele ronde van 378 antwoorden is dat 52% en ruim twee op de drie. Toch stond er op de categorie- en zoekpagina’s alleen een generiek label ‘Aanbieding’, zonder percentage of bespaard bedrag, en was gratis verzending nergens op de productkaart te zien. Drie kopers noemden de verzendkosten als barrière.",
            "## Wat we testten",
            "We lieten het prijsvoordeel al op de productkaart zien, met percentages, het bespaarde bedrag en een label ‘Gratis verzending’. De verwachting: meer doorkliks naar de productpagina en daardoor meer orders. De test liep 31 dagen met ongeveer 1.100 bezoekers per variant.",
            "## Wat er gebeurde",
            "De primaire metric, de doorklik naar de productpagina, won niet (-2,4%). Wel zagen we dit:",
            "<ul><li>Gemiddelde orderwaarde +17,5% (significant), op mobiel +22,5% (99,6% kans).</li><li>Omzet per bezoeker +12,5%, een trend en niet significant.</li><li>Meer toevoegingen aan de winkelwagen (+4,7%) en meer orders (+4,6%, niet significant).</li></ul>",
            "## Waarom we toch besloten door te voeren",
            "Een testuitslag is één bewijsstuk, geen besluit. Onze hoofdmetric is omzet per bezoeker, niet het aantal doorkliks. Een primaire metric die niet wint terwijl de hoofdmetric de goede kant op beweegt, is een reden om beter te kijken, niet om automatisch te stoppen. Bezoekers klikten niet vaker door, maar kozen gerichter en vaker een duurder product.",
            "Dat botst met een regel die we zelf hanteren: leg vooraf je primaire metric vast, en is die negatief, dan is de test niet geslaagd (zie <a href='/insights/confirmation-bias-ab-testen/'>confirmation bias bij A/B-testen</a>). Achteraf een andere metric kiezen is precies het risico waartegen die regel beschermt. Daarom zeggen we hier open dat de primaire metric verloor, en beschouwen we de uitkomst als een onderbouwd besluit en niet als bewezen.",
            "## Wat we niet zeker weten",
            "<ul><li>De test was een bundel, dus we weten niet welk onderdeel het effect geeft. Een vervolgtest zet alleen het label ‘Gratis verzending’ tegenover alleen de kortingspercentages.</li><li>Vooral duurdere producten waren afgeprijsd, en november had veel aanbiedingen. Buiten zo’n periode kan het effect kleiner zijn.</li></ul>",
            "## Wat is een hogere orderwaarde je waard?",
        ],
        "steps": [],
        "tool": "aov",
        "faq": [
            ("Wat doe je als de primaire metric van een A/B-test niet wint?", "Kijk naar de hoofdmetric in je doelboom en naar de rest van de funnel. Beweegt die de goede kant op, dan is de test een reden om beter te kijken en niet om te stoppen. Leg vast waarom je besluit, en controleer of het resultaat niet door toeval of de periode komt."),
            ("Zorgt prijsvoordeel op de productkaart voor meer bestellingen?", "Bij een webshop voor dierenvoeding steeg vooral de gemiddelde orderwaarde (+17,5%), terwijl het aantal doorkliks daalde (-2,4%). Het aantal orders nam met 4,6% toe, maar dat was niet significant."),
        ],
    },
    "hoeveel-verkeer-om-te-testen": {
        "title": "Hoeveel verkeer heb je nodig om te testen?",
        "seo_title": "Hoeveel verkeer heb je nodig voor een A/B-test? Met rekentool",
        "seo_desc": "Hoeveel verkeer heb je nodig om te testen? Als vuistregel zo’n 500 conversies per maand. Reken uit hoe lang een A/B-test bij jouw webshop duurt.",
        "date": "2026-10-05",
        "dek": "Als vuistregel heb je minimaal zo\u2019n 500 meetbare conversies per maand nodig om snel te kunnen testen. Heb je minder, dan zijn er slimme alternatieven. Reken het hieronder uit voor jouw shop.",
        "body": [
            "## De vuistregel: 500 conversies per maand",
            "Wij gaan uit van minimaal zo\u2019n 500 conversies per maand die je kunt meten. Dan kun je redelijk snelle testtrajecten starten, waarbij een test ongeveer vier tot acht weken duurt om iets aan te tonen. Let wel: hoe kleiner het effect dat je wilt aantonen, hoe meer verkeer of tijd je nodig hebt. Met 500 conversies per maand toon je in vier tot acht weken vooral grotere effecten aan.",
            uitleg("In cijfers", [("500", "meetbare conversies per maand is onze ondergrens om te testen."), ("4 tot 8 weken", "duurt een test dan, genoeg om grotere effecten aan te tonen."), ("Kleiner effect", "vraagt meer verkeer of een langere test.")]),
            "## Hoe zeker wil je zijn?",
            "Je kiest zelf hoe hoog de significantie moet zijn. Wil je een probability van 99%, dan kost je dat heel veel tijd en data. Voor een webshop is een probability van 90 tot 95% vaak voldoende: dan kun je ervan uitgaan dat de test een winnaar is.",
            "Het risico is bekend. Ga je voor 95%, dan voer je statistisch gezien eens in de 20 keer alsnog een wijziging door die geen wezenlijk effect had op je resultaten. Dat is een aannemelijk risico dat je als ondernemer moet kunnen en durven nemen. Het is vele malen beter dan je website op gevoel optimaliseren.",
            uitleg("Wat 95% zekerheid betekent", [("90 tot 95%", "is voor een webshop meestal genoeg om een winnaar door te voeren."), ("1 op 20", "keer voer je dan toch een wijziging door die geen wezenlijk effect had.")], "Dat risico is een stuk kleiner dan je website op gevoel optimaliseren."),
            "## Te weinig verkeer? Kies een andere meetwaarde",
            "Heb je te weinig verkeer om te testen op bestellingen, dan kun je een test ook starten op basis van het aantal add-to-carts. Introduceer je een nieuwe, relevantere landingspagina voor de advertenties die je draait, dan kan de bounce rate een goede meetwaarde zijn. Daalt je bounce rate, dan is dat een sterke aanwijzing dat de landingspagina beter presteert.",
            "## Hoeveel tests kun je draaien?",
            "De hoeveelheid verkeer en conversies bepaalt ook hoeveel tests je ongeveer kunt draaien. Heb je weinig bezoekers en conversies, draai dan altijd brede tests die zoveel mogelijk impact maken op de bezoekers die je hebt: websitebrede tests, productpaginatests of optimalisaties in de winkelmand en checkout. Die raken alle bezoekers en dus alle conversies en bestellingen.",
            "Heb je heel veel bezoekers en data, dan kun je tests segmenteren. Je optimaliseert bijvoorbeeld \u00e9\u00e9n productlijstpagina (PLP) en draait in een fashionwinkel alleen een test voor klanten die op zoek zijn naar een broek. Door die segmentering overlappen tests niet met elkaar.",
            "## Pas op voor tests die elkaar beïnvloeden",
            "Draai je meerdere websitebrede tests tegelijk, dan kunnen die elkaar beïnvloeden. Presteert \u00e9\u00e9n test gigantisch goed en de andere twee matig of slecht, dan kan die grote winnaar de resultaten van de andere twee alsnog beïnvloeden. De uitkomsten kloppen dan niet helemaal.",
            "Wil je zelf testen? Mijn voorkeurstool is <a href='https://mida.so?ref=roy-4cbee2' rel='sponsored noopener' target='_blank'>Mida</a>, met een gratis plan voor kleinere shops. Dit is een affiliatelink: als je je via deze link aanmeldt, ontvang ik een vergoeding.",
            "## Reken het uit voor jouw shop",
        ],
        "steps": [],
        "tool": "duration",
        "faq": [
            ("Hoeveel verkeer heb je nodig om een A/B-test te draaien?", "Als vuistregel minimaal zo\u2019n 500 meetbare conversies per maand. Dan kan een test in vier tot acht weken vooral grotere effecten aantonen."),
            ("Welke zekerheid is genoeg voor een A/B-test?", "Voor een webshop is een probability van 90 tot 95% vaak voldoende. Bij 95% voer je statistisch gezien eens in de 20 keer een wijziging door die geen wezenlijk effect had."),
            ("Wat doe je als je te weinig verkeer hebt om te testen?", "Kies een meetwaarde die vaker voorkomt, zoals add-to-carts, of voer verbeteringen door op basis van onderzoek en best practices en volg de omzet."),
        ],
    },
    "ai-verkeer-meten-in-ga4": {
        "title": "AI-verkeer meten in GA4",
        "date": "2026-08-01",
        "dek": "AI-verkeer naar websites steeg in 2025 met 527%, en converteert volgens onderzoek tot 3x sneller dan andere kanalen. Voor de meeste sites is het nog maar 1-2% van het totaal, maar je kunt je nu al voorbereiden.",
        "body": [
            "Wist je dat AI-verkeer voor websites in 2025 met 527% is gestegen (Searchengineland.com) en dat verkeer via LLM's tot 3x sneller converteert volgens een studie van Microsoft Clarity? Voor de meeste websites gaat het nog maar om 1 tot 2% van het totale verkeer, maar je kunt je maar beter voorbereiden.",
            "In Google Analytics 4 (GA4) kun je binnen enkele stappen een eigen kanaalgroep aanmaken die AI-chatbots zoals ChatGPT, Gemini, Copilot, Perplexity en Claude herkent, zodat je ziet hoeveel bezoekers via AI binnenkomen en welke pagina's populair zijn bij de LLM's.",
        ],
        "steps": [
            "Log in bij je GA4-account en selecteer je property.",
            "Klik op Admin, en open Channel Groups.",
            "Maak een nieuwe Channel Group, bijvoorbeeld 'AI Tools' of 'LLM's'.",
            "Klik op 'Add new channel' en geef die een naam.",
            "Klik op '+Add condition group' → Source → Matches Regex, en plak de regex hieronder.",
            "Sla de kanaalgroep op en sleep hem via 'Reorder' boven 'Referral'.",
        ],
        "tool": "ga4",
        "faq": [
            ("Hoe meet je verkeer van ChatGPT in GA4?", "Maak in GA4 een eigen kanaalgroep met een regex die AI-chatbots zoals ChatGPT, Gemini, Copilot, Perplexity en Claude herkent, en zet die boven Referral."),
            ("Waarom is het handig om AI-verkeer apart te meten?", "Zo zie je hoeveel bezoekers via AI binnenkomen en welke pagina\u2019s populair zijn bij de LLM\u2019s."),
        ],
    },
    "geen-best-practices-webshop": {
        "title": "Best practice bestaat niet: waarom een checklist afvinken je webshop niet beter maakt",
        "date": "2026-11-02",
        "dek": "Een lijstje best practices afvinken voelt als vooruitgang. Maar wat bij de ene webshop werkt, kan bij de andere omzet kosten. Waarom je beter van goede praktijk kunt spreken, en wat je dan wél doet.",
        "body": [
            "‘Dit is een best practice’ is een van de meest gebruikte zinnen in conversie-optimalisatie. Een sticky bestelknop, social proof bij de productfoto, een gratis-verzending-balk. Vink de lijst af, en je kunt zeggen dat je er alles aan hebt gedaan. Dat klinkt geruststellend, maar zo werkt het niet.",
            "## Eén wijziging, twee uitkomsten",
            "Het duidelijkste voorbeeld uit ons eigen werk is de <a href='/insights/sticky-add-to-cart-test/'>sticky add-to-cart-balk</a>. Bij <a href='/cases/schuurman/'>Schuurman</a> was het een duidelijke winnaar: de omzet per bezoeker steeg met ruim 10%. Bij Ecodor daalde dezelfde omzet per bezoeker met bijna 11%, terwijl de twee shops op elkaar lijken: het zijn allebei relatief goedkope artikelen met een hoge koopintentie. Dezelfde wijziging, op dezelfde manier getest, en tegengestelde uitkomsten.",
            "Hadden we de balk bij Ecodor uit gewoonte als best practice doorgevoerd, dan hadden we er omzet mee verloren, en waarschijnlijk niet eens geweten waardoor.",
            "## Waarom een best practice niets zegt over jouw shop",
            "Een best practice is een gemiddelde van wat bij andere webshops werkte, bij andere bezoekers, met andere producten en een andere situatie. Het zegt niets over de bezoekers van jouw shop. En juist dat verschilt enorm.",
            "<figure class='fig cartoon'><img src='/assets/img/cartoons/hippo-gridview.webp' alt='Cartoon in vier plaatjes: onderzoekers presenteren een list view op basis van data, de HiPPO vraagt een chatbot, die zegt dat in veel gevallen een grid view beter is, en het onderzoek gaat de prullenbak in' width='1200' height='1130' loading='lazy'><figcaption>‘In veel gevallen’ is niet hetzelfde als ‘in jouw geval’. De HiPPO is de highest paid person’s opinion.</figcaption></figure>",
            "Dat bleek ook in een aflevering van de podcast From A to B van Shiva Manjunath, getiteld <a href='https://chartable.com/podcasts/from-a-to-b-1689246474/episodes/161726720-youre-doing-personalization-wrong-ft-david-mannheim' rel='noopener' target='_blank'>You’re doing personalization wrong</a>, met David Mannheim. Mijn lezing van dat gesprek, in mijn eigen woorden: als je een gepersonaliseerde ervaring wilt bieden, kun je niet afgaan op één algemene best practice. Je moet weten wie je bezoekers zijn en waarom ze op dat moment op je site zijn.",
            "Dat laatste is lastiger dan het lijkt. Bezoekers komen met heel verschillende bedoelingen:",
            "<ul><li>Ze kijken rond voor later, zonder nu te willen kopen.</li><li>Ze willen zo snel mogelijk bestellen.</li><li>Ze vergelijken en kopen het uiteindelijk ergens anders.</li><li>Ze zoeken alleen aanbiedingen.</li><li>Ze wachten tot hun salaris binnen is.</li></ul>",
            "Een sticky bestelknop helpt bij de tweede groep en kan de eerste groep storen. Wat de balans is, hangt af van hoeveel bezoekers in welke groep zitten. Dat is een eigenschap van jouw webshop, niet van de wijziging.",
            "## Goede praktijk, geen best practice",
            "Dat betekent niet dat kennis van andere webshops nutteloos is. Onderzoeken en ervaringen van anderen zijn een goede bron voor hypotheses. Het zijn goede praktijken: ideeën met een redelijke kans van slagen, die je nog moet toetsen. Het verschil zit in wat je ermee doet. Een best practice voer je door. Een goede praktijk behandel je als hypothese.",
            "## Wat je dan wél doet",
            "<strong>1. Onderzoek je eigen klanten.</strong> Wie zijn ze, wat willen ze, en wat houdt ze tegen? Dat vraagt om meerdere methoden: gedrag meten, klanten vragen naar hun motieven en zelf als klant meekijken. Meer daarover lees je op onze pagina over de <a href='/werkwijze/'>werkwijze</a>.",
            "<strong>2. Maak er een hypothese van.</strong> Schrijf op wat je verwacht dat er verandert, en waarom dat bij jouw bezoekers zou werken.",
            "<strong>3. Test het.</strong> Laat een deel van het verkeer de oude pagina zien en een deel de nieuwe, en kijk welke het beter doet. Met te weinig verkeer is een test niet betrouwbaar; lees dan hoe je dat <a href='/insights/hoeveel-verkeer-om-te-testen/'>kunt aanpakken</a>.",
            "Begin daarbij altijd vanuit dezelfde zin: ik weet niet of dit werkt, laten we het testen. Dat klinkt als twijfel, maar het is het enige eerlijke uitgangspunt. Waarom dat zo moeilijk is, lees je in het volgende artikel over <a href='/insights/confirmation-bias-ab-testen/'>confirmation bias bij A/B-testen</a>.",
        ],
        "steps": [],
        "tool": None,
        "faq": [
            ("Bestaan er geen best practices in conversie-optimalisatie?", "Niet in de zin dat iets voor elke webshop werkt. Wat bij de ene shop werkt, kan bij een andere omzet kosten, zoals onze sticky add-to-cart-test bij Schuurman en Ecodor liet zien: bij Schuurman steeg de omzet per bezoeker met ruim 10%, bij Ecodor daalde hij met bijna 11%. Je kunt beter spreken van goede praktijken: ideeën met een redelijke kans van slagen die je zelf toetst."),
            ("Wat is het verschil tussen een best practice en een goede praktijk?", "Een best practice voer je zonder meer door. Een goede praktijk is een hypothese die je eerst test bij je eigen bezoekers."),
            ("Moet ik dan alles testen?", "Waar je genoeg verkeer voor hebt wel. Heb je te weinig bezoekers voor een betrouwbare test, dan kun je goede praktijken met onderzoek en analyse toepassen, maar blijft de uitkomst een inschatting."),
            ("Waar begin ik met onderzoek naar mijn klanten?", "Met wat je al hebt: analytics, reviews en klantvragen. Vul dat aan met een korte vragenlijst over koopmotieven en gesprekken met klanten."),
        ],
    },
    "heatmaps-webshop-funnel-breakdown": {
        "title": "Heatmaps voor webshops: zo gebruik je ze in een funnel breakdown",
        "seo_title": "Heatmaps voor webshops: zo gebruik je ze in een funnel breakdown",
        "seo_desc": "Heatmaps laten zien wat bezoekers doen, niet waarom. Zo gebruik je ze in een funnel breakdown van je webshop, met gratis tools als Microsoft Clarity en een checklist.",
        "date": "2026-11-28",
        "dek": "Heatmaps laten zien wat bezoekers doen, niet waarom. Zo zetten we ze in voor webshops: naast elkaar als klantreis, met thema’s en als onderbouwing voor hypotheses.",
        "body": [
            "Een heatmap laat zien waar bezoekers klikken, hoe ver ze scrollen en wat ze wel en niet zien. Handig, maar je kunt er uren naar staren zonder dat het iets oplevert. Dit artikel gaat over hoe wij heatmaps voor webshops inzetten, en waarom we ze bewust niet continu gebruiken.",
            "## Wanneer gebruiken wij heatmaps?",
            "Bij de eerste onboarding van een klant en daarna aan het begin van elke onderzoeksprint. Een onderzoeksprint duurt bij ons twee tot drie maanden. Aan het eind van zo’n periode bekijken we wat de tests en het onderzoek ons hebben geleerd, en we starten de volgende periode met een nieuwe analyse. Bij grote wijzigingen op de site doen we de analyse ook opnieuw, zodat we zien hoe de site daarna wordt ervaren en wat die wijzigingen hebben bijgedragen.",
            "Dat is deels bewust. Wie constant naar heatmaps kijkt, verdrinkt in de data, en zo sterk is de tool ook weer niet. Je ziet wat er gebeurt, maar niet waarom. Dat laatste moet je zelf bedenken en daarna toetsen.",
            "## Alleen voor webshops",
            "Wij gebruiken heatmaps uitsluitend voor webshops. Dat heeft een reden: een webshop heeft een vaste klantreis die je helemaal kunt volgen, van homepage tot bedankpagina. Daardoor kun je de heatmaps in een funnel breakdown naast elkaar zetten, en dat is waar ze het meest opleveren.",
            "## De funnel breakdown",
            "We lopen de klantreis stap voor stap door: homepage, menu, collectiepagina, productpagina, winkelwagen, checkout en bedankpagina. Van elke pagina zetten we de scrolldiepte en de clickmap naast elkaar, met de paginatitel erboven.",
            funnel_demo_html(),
            "In de praktijk maken wij dit in Figma. Daar plakken we de screenshots van de pagina’s met de heatmap erop, en zetten we er aan de zijkanten notities bij van wat we zien. Ook de persona’s en de doelgroep komen erbij. Zo staat alle informatie voor een complete funnel breakdown in één overzicht, en kunnen we de klantreis beoordelen vanuit de schoenen van de gedefinieerde persona’s en consumenten.",
            "<figure class='fig'><img src='/assets/img/insights/funnel-breakdown-figma.jpg' alt='Funnel breakdown in Figma van een webshop: homepage, categoriepagina en productpagina met heatmap en notities ernaast' width='1080' height='971' loading='lazy' style='max-height:none'><figcaption>Een echte funnel breakdown in Figma (fragment): per pagina de heatmap, met de notities ernaast.</figcaption></figure>",
            "Dat geeft drie dingen. Je krijgt een overzicht van hoe een bezoeker de hele klantreis doorloopt. Je kunt de uitval per pagina controleren aan de hand van het aantal sessies. En je kunt notities plaatsen op de plekken waar bezoekers volgens jou tegen iets aanlopen, zoals motivatie, informatievoorziening of bruikbaarheid.",
            "<figure class='fig cartoon'><img src='/assets/img/cartoons/schatkaart.webp' alt='Cartoon van een schatkaart naar de producten: onderweg een e-mailkorting van 5%, een cookiebanner, een rad van fortuin en een chatbot, en pas daarna het kruisje: de productpagina' width='1260' height='882' loading='lazy'><figcaption>Wat staat er tussen je bezoeker en je productpagina? Loop de klantreis een keer zelf door.</figcaption></figure>",
            "## Van losse inzichten naar thema’s",
            "Door de notities naast elkaar te leggen, zie je dat dezelfde problemen op meerdere pagina’s terugkomen. Dat zijn thema’s, bijvoorbeeld waardepropositie, vertrouwen, prijsbewustzijn, effectiviteit van het artikel of autoriteit. Een thema is sterker dan een losse observatie, omdat het door meerdere pagina’s wordt ondersteund.",
            "Leg je dit niet vast, dan loop je het risico dat je uren naar heatmaps kijkt, losse inzichten verzamelt en die niet goed documenteert. Je weet dan achteraf niet meer welke observatie bij welk thema hoort.",
            "## Heatmaps zijn een startpunt, geen bewijs",
            "Een heatmap bewijst niets. Hij laat zien dat er iets gebeurt, en ondersteunt vooral wat je al vermoedt: je kunt zien of iets wat je denkt ook werkelijk gebeurt. Of het ertoe doet, weet je pas als je het toetst. Wij gebruiken vooral Microsoft Clarity. Die kan van heatmaps en sessieopnames ook samenvattingen maken, een snel startpunt waar je met AI vragen over kunt stellen. Controleer die altijd zelf. Daarom bouwen wij hypotheses nooit alleen op heatmaps. Thema’s onderbouwen we met zoveel mogelijk bronnen: interviews met klanten, reviews, chatberichten en klantenservicevragen, analytics en de uitkomsten van eerdere tests. Meer over onze aanpak lees je op de pagina over onze <a href='/werkwijze/'>werkwijze</a>. Een andere manier om een onderzoeksperiode te starten is onze <a href='/onderzoek/7e-scan/'>7E-scan</a>, een heuristische analyse met concurrentievergelijking.",
            "## Een voorbeeld: links in blogteksten bij Ecodor",
            "Bij <a href='/cases/ecodor/'>Ecodor</a> zagen we in de heatmaps dat tekstlinks in blogberichten regelmatig werden aangeklikt, terwijl ze in de teksten nauwelijks opvielen. Dat was de aanleiding, geen bewijs. Het leidde tot een concrete hypothese: als links opvallender zijn, komen meer bezoekers bij de informatie die ze zoeken. Of dat klopte, moest de A/B-test uitwijzen.",
            "We testten dat door alle links op de hele website een opvallende, dikgedrukte groene kleur te geven. De variant won: meer bezoekers kwamen bij de informatie die ze wilden zien, en er werd meer besteld. De heatmap gaf dus geen antwoord, maar wees wel de plek aan waar we moesten zoeken. De test toetste de hypothese.",
            "## Heatmaps tijdens en na een A/B-test",
            "Heatmaps en sessieopnames zijn ook nuttig tijdens een test. Bij de eindevaluatie kijk je hoe de variant echt is ervaren, en bepaal je mede waarom hij won, verloor of geen effect had. Alleen afgaan op het dashboard van je testtool, en een groene uitslag simpelweg doorvoeren, is te weinig. Je wilt zo goed mogelijk begrijpen waarom iets gebeurt en een winnaar op alle manieren proberen te ontkrachten. Daarover lees je meer in ons artikel over <a href='/insights/confirmation-bias-ab-testen/'>confirmation bias bij A/B-testen</a>.",
            "## Een klik is geen omzet",
            "Dit is een veelgemaakte vergissing. Dat een bezoeker op je grote knop klikt en sneller op de productpagina komt, betekent niet dat hij sneller gaat bestellen. Misschien mist hij onderweg juist informatie. Een keuzehulp met 1% kliks kan veel meer waard zijn dan een menu-item met 5%. Je kunt de omzet achter een klik meten. Hoe dat werkt, behandelen we in een apart artikel.",
            "## Check: doe je het goed?",
            "Vink aan wat bij jouw webshop al gebeurt.",
        ],
        "steps": [],
        "tool": "heatcheck",
        "faq": [
            ("Wat is een heatmap?", "Een visuele weergave van waar bezoekers op een pagina klikken en hoe ver ze scrollen. Zo zie je wat bezoekers wel en niet zien."),
            ("Welke tool gebruikt Boldframe voor heatmaps?", "Vooral Microsoft Clarity. Hotjar kan ook. Clarity maakt bovendien samenvattingen van heatmaps en sessieopnames, en je kunt er met AI vragen over stellen."),
            ("Wat is een funnel breakdown?", "De klantreis van je webshop, pagina voor pagina naast elkaar gezet: homepage, menu, collectiepagina, productpagina, winkelwagen, checkout en bedankpagina. Met scrolldiepte, clickmaps en notities per pagina."),
            ("Hoe vaak moet je heatmaps bekijken?", "Wij doen het bij de onboarding, aan het begin van elke onderzoeksprint van twee tot drie maanden en bij grote wijzigingen op de site. Constant kijken levert vooral losse, moeilijk te gebruiken inzichten op."),
            ("Kun je hypotheses opstellen op basis van heatmaps alleen?", "Dat raden we af. Combineer heatmaps met klantinterviews, reviews, chatberichten, klantenservicevragen en analytics, en bundel de inzichten in thema’s."),
            ("Is een klik hetzelfde als omzet?", "Nee. Meer kliks op een knop betekent niet automatisch meer bestellingen. Meet daarom de omzet achter een klik, niet alleen het aantal kliks."),
        ],
    },
    "cro-is-meer-dan-conversieratio": {
        "title": "CRO is meer dan conversieratio: waar conversie-optimalisatie echt om draait",
        "seo_title": "Wat is CRO? Betekenis en waarom het meer is dan conversieratio",
        "seo_desc": "Wat is CRO (conversion rate optimization)? Wat de afkorting betekent en waarom wij sturen op omzet, boodschap en een roadmap, niet alleen op conversieratio.",
        "date": "2026-11-22",
        "dek": "De afkorting CRO doet het vak tekort. Wij richten ons nooit alleen op conversieratio, maar op omzet, de boodschap richting klanten en een roadmap met doelen en metrics.",
        "body": [
            "CRO staat voor conversion rate optimization: het verhogen van het percentage bezoekers dat koopt. Als afkorting klinkt dat smal. Zo smal dat je er bijna een verkeerde indruk van krijgt. Wij gebruiken de term zelf ook, maar het vak is breder, en wij richten ons nooit alleen op de conversieratio.",
            "## Een hogere conversieratio is niet altijd meer omzet",
            "Omzet is het product van meerdere dingen: het aantal bezoekers, het percentage dat koopt, de gemiddelde orderwaarde en hoe vaak klanten terugkomen. Een wijziging kan de ene omhoog brengen en de andere omlaag.",
            "Een voorbeeld uit onze eigen tests: bij <a href='/cases/schuurman/'>Schuurman</a> steeg de conversie met 29,5% door een <a href='/insights/sticky-add-to-cart-test/'>sticky add-to-cart-balk</a>, terwijl de gemiddelde orderwaarde daalde. Uiteindelijk steeg de omzet per bezoeker met 10,5%. Wie alleen naar de conversieratio had gekeken, had het effect overschat. Daarom beoordelen we een test op omzet per bezoeker, niet op conversie alleen.",
            uitleg("Omzet per bezoeker = conversieratio × gemiddelde orderwaarde", [("+29,5%", "Conversie. Meer bezoekers kochten."), ("Lager", "Gemiddelde orderwaarde. De bestellingen werden gemiddeld kleiner."), ("+10,5%", "Omzet per bezoeker. Per saldo meer omzet, en dat is de maat waarop we een test beoordelen.")], "Zo ging het bij de sticky add-to-cart-test bij Schuurman."),
            "Het kan ook andersom gaan. Een flinke korting trekt extra bestellingen aan en laat de conversieratio stijgen, terwijl de marge verdwijnt. De conversieratio zegt dan dat het goed gaat, en de bankrekening vertelt iets anders.",
            "## Wat er meer bij hoort",
            "Een webshop die meer omzet draait, doet dat meestal doordat meerdere dingen kloppen. Dit zijn onderdelen van ons werk die buiten de conversieratio vallen:",
            "<strong>De juiste boodschap richting klanten.</strong> Onderzoek naar wat bezoekers beweegt en wat hen tegenhoudt, laat zien welke woorden, argumenten en bewijzen op de site thuishoren. Die inzichten zijn ook bruikbaar buiten de site, bijvoorbeeld in advertenties en e-mail.",
            "<strong>Klantvragen op de site afvangen.</strong> Vragen die bezoekers steeds stellen, zoals over levering, retour of maten, kun je beantwoorden voordat iemand ze hoeft te stellen. Dat helpt de bezoeker en verlaagt de werkdruk bij de klantenservice.",
            "<strong>Meedenken met marketing.</strong> Advertenties, e-mail en de site vertellen samen één verhaal. Als de belofte in een advertentie niet terugkomt op de landingspagina, haken bezoekers af, hoe goed de pagina zelf ook is.",
            "<strong>De koers van de site bepalen.</strong> Waar moet de webshop over een jaar staan? Dat leggen we vast en vertalen we naar een roadmap met doelstellingen.",
            "## Een doelboom met metrics",
            "Zo\u2019n roadmap bouwen we op een doelboom. Bovenaan staat het hoofddoel, bijvoorbeeld meer omzet. Daaronder splits je dat op in de dingen die het bepalen: verkeer, conversie, orderwaarde, terugkerende klanten. Bij elk onderdeel hoort een metric, zodat je weet waar je aan draait.",
            "Daarnaast leggen we vangnetmetrics vast: dingen die niet mogen verslechteren terwijl de omzet stijgt, zoals het retourpercentage, de marge, de klanttevredenheid en het aantal contacten met de klantenservice. Zo weet je niet alleen of de omzet stijgt, maar ook of de rest van de webshop gezond blijft.",
            "## Wat dit betekent voor een traject",
            "Bij Boldframe begint het dus met onderzoek en met het vastleggen van wat succes is, niet met een lijst verbeterpunten. Daarna testen we waar het verkeer dat toelaat, zodat we weten wat echt werkt. Hoe dat in de praktijk gaat, lees je op onze pagina over de <a href='/werkwijze/'>werkwijze</a>. En waarom een lijst best practices daar geen vervanging voor is, lees je in <a href='/insights/geen-best-practices-webshop/'>Best practice bestaat niet</a>.",
            "## Heb jij een doelboom?",
            "Vink aan wat bij jouw webshop al gebeurt.",
        ],
        "steps": [],
        "tool": "goalcheck",
        "faq": [
            ("Wat betekent CRO?", "CRO staat voor conversion rate optimization, in het Nederlands conversie-optimalisatie: het systematisch verbeteren van je webshop zodat meer bezoekers klant worden. Bij Boldframe kijken we daarbij naar omzet, niet alleen naar de conversieratio."),
            ("Waarom is conversieratio niet genoeg?", "Omdat omzet ook afhangt van orderwaarde, marge en terugkerende klanten. Een hogere conversieratio kan gepaard gaan met een lagere orderwaarde of marge, waardoor je er niets aan overhoudt."),
            ("Wat is een doelboom?", "Een schema waarin je een hoofddoel, zoals omzet, opsplitst in de onderdelen die het bepalen en per onderdeel een metric kiest. Zo zie je waar je moet ingrijpen."),
            ("Wat zijn vangnetmetrics?", "Metrics die niet mogen verslechteren terwijl je optimaliseert, zoals retourpercentage, marge en het aantal contacten met de klantenservice."),
        ],
    },
    "confirmation-bias-ab-testen": {
        "title": "Confirmation bias bij A/B-testen: probeer je eigen idee te ontkrachten",
        "seo_title": "Confirmation bias bij A/B-testen: zo ontkracht je je eigen idee",
        "seo_desc": "Een A/B-test viel tegen en de eerste reactie was zoeken naar een fout. Zo herken je confirmation bias bij A/B-testen en ontkracht je je eigen idee, met een checklist.",
        "date": "2026-11-02",
        "dek": "We willen graag dat onze ideeën werken, en lezen data het liefst zo dat ze dat bevestigen. Een eerlijk verhaal over de Ecodor-test, en hoe je jezelf tegen je eigen vooroordeel beschermt.",
        "body": [
            "Een A/B-test geeft een uitkomst, maar jij geeft er betekenis aan. En daar gaat het vaak mis. We willen dat onze ideeën werken, en lezen de data het liefst zo dat dit blijkt. Dat heet confirmation bias: het zoeken naar, lezen en onthouden van informatie die bevestigt wat je al dacht.",
            "## Wat er bij ons gebeurde",
            "Bij <a href='/cases/schuurman/'>Schuurman</a> was een sticky add-to-cart-balk een duidelijke winnaar. Dus toen we dezelfde test bij Ecodor draaiden, verwachtte ik eigenlijk hetzelfde. Het resultaat was het tegenovergestelde: de omzet per bezoeker daalde met bijna 11%.",
            "Mijn eerste reactie, niet woord voor woord: dit kan toch eigenlijk niet waar zijn? Zeker niet met zo’n groot effect. Net in die periode had een bezoeker gemeld dat de bestelknop niet direct werkte. Dus ging ik de oorzaak daar zoeken. Waarom? Omdat ik mijn eigen aanname wilde bevestigen. De sticky add-to-cart moet wel werken voor deze shop, dacht ik.",
            "Ik heb het uitgebreid onderzocht, op meerdere apparaten en in meerdere browsers. Ik vond geen fout. Dus moest ik accepteren dat de test, in die vorm, geen succes was, en dat een volledige invoering geld zou hebben gekost.",
            "Controleren op technische fouten is zinvol, want een fout kan een uitkomst echt vertekenen. Maar let op wat er gebeurde: ik ging pas zo grondig zoeken omdat de uitkomst me niet beviel. Bij een winnaar gebeurt het omgekeerde: je gaat er direct van uit dat je een goed idee had en dat de test dat bevestigt, dus je vraagt veel minder snel of de winst wel klopt. Bij een verliezer ga je juist actief op zoek naar redenen, en kijk je veel kritischer naar de test, je onderzoek en jezelf. Wie alleen kritisch kijkt als een resultaat tegenvalt, schuift de uitkomst al richting het gewenste resultaat.",
            "## Wat wetenschappers adviseren",
            "In de wetenschap geldt het omgekeerde als norm. Wetenschapsfilosoof Karl Popper betoogde dat een theorie pas serieus te nemen is als je hem kunt weerleggen, en dat je dus steeds moet proberen hem onderuit te halen. Vertaald naar testen: doe je uiterste best om je eigen hypothese te ontkrachten, in plaats van data te zoeken die je gelijk bewijst.",
            "Dat voelt tegennatuurlijk, en dat is het ook. Maar het is de reden dat een test zin heeft. Een test die je alleen ‘wint’ omdat je de uitkomst naar je hand zet, levert niets op.",
            "<figure class='fig cartoon'><img src='/assets/img/cartoons/variant-b.webp' alt='Cartoon van een onderzoeker met bril die een bloem neerlegt bij de grafsteen van variant B met de tekst: it taught us a lot, I promise' width='1200' height='700' loading='lazy'><figcaption>Een verliezende test kan veel leren, mits je er iets mee doet. Een test zonder uitkomst leert niets.</figcaption></figure>",
            "## Hoe je jezelf beschermt",
            "<strong>Leg vooraf je primaire metric vast, en blijf erbij.</strong> Beslis voor de start waar de test op wordt beoordeeld, bijvoorbeeld omzet per bezoeker. Is die metric negatief, dan is de test niet geslaagd.",
            "<strong>Zoek achteraf niet naar een secundaire meting die het toch goed maakt.</strong> Je kunt wel extra data bekijken om te begrijpen waarom een test wel of niet werkte en hoe de volgende beter aansluit op het probleem. Maar gebruik dat nooit om een negatieve primaire metric alsnog goed te keuren.",
            "<strong>Schrijf op wat je zou overtuigen dat je ongelijk hebt.</strong> Doe dat vooraf. Zo kun je achteraf niet meer schuiven.",
            "<strong>Leg de testduur vooraf vast.</strong> Stop niet zodra de uitkomst je bevalt, en rek niet op omdat je het resultaat niet vertrouwt. Wij moesten bij Ecodor wel iets langer doorlopen om zeker te zijn van dit verrassende resultaat, en hebben dat eerlijk benoemd.",
            "<strong>Begin met: ik weet niet of dit werkt.</strong> Dat is ook de kern van het artikel over <a href='/insights/geen-best-practices-webshop/'>waarom best practices niet bestaan</a>.",
            "## Hoe sta jij ervoor?",
            "Vink aan wat bij jou al gebeurt. Het is geen examen, maar een snelle spiegel.",
        ],
        "steps": [],
        "tool": "hypocheck",
        "faq": [
            ("Wat is confirmation bias bij A/B-testen?", "De neiging om testresultaten zo te lezen dat ze je eigen verwachting bevestigen: je zoekt naar data die je gelijk geeft en wantrouwt data die dat niet doet."),
            ("Wat is een primaire metric?", "De ene meting waarop je vooraf bepaalt of een test succesvol is, bijvoorbeeld omzet per bezoeker. Je legt die vast voordat de test start."),
            ("Mag ik secundaire metrics bekijken?", "Ja, om te begrijpen waarom een test werkte of niet en om de volgende test beter te maken. Niet om een test goed te keuren waarvan de primaire metric negatief was."),
            ("Hoe voorkom ik confirmation bias bij mijn testresultaten?", "Schrijf vooraf op wat je zou overtuigen dat je ongelijk hebt, leg de primaire metric en de testduur vast en controleer fouten bij winst net zo zorgvuldig als bij verlies."),
        ],
    },
    "sticky-add-to-cart-test": {
        "title": "Sticky add-to-cart: dezelfde test, twee webshops, tegengestelde uitkomst",
        "date": "2026-10-29",
        "dek": "Een sticky add-to-cart-balk lijkt een zekere winnaar. Bij Schuurman steeg de omzet per bezoeker met ruim 10%, bij Ecodor daalde hij met bijna 11%. Wat we zagen, wat we niet weten, en een check voor jouw shop.",
        "body": [
            "Een sticky add-to-cart-balk is een knop die op mobiel onderaan in beeld blijft terwijl bezoekers door de productpagina scrollen. Het idee is logisch: wie overtuigd is, hoeft niet terug naar boven. Het wordt vaak genoemd als vaste best practice. Wij testten hem bij twee webshops, en de uitkomsten waren tegengesteld.",
            "Het gaat om webshops in een vergelijkbare hoek: relatief goedkope artikelen met een hoge koopintentie, producten die klanten echt nodig hebben, veel terugkerende klanten en een hoge conversie. Als het daar al zo verschilt, kun je er niet zomaar van uitgaan dat het bij jouw shop werkt.",
            "## Wat we testten",
            "De hypothese: als de ‘in winkelwagen’-knop op mobiel altijd onderaan in beeld blijft, voegen meer bezoekers het product toe, omdat ze direct kunnen bestellen zodra ze overtuigd zijn, zonder terug te scrollen. We lieten de helft van het verkeer de huidige pagina zien en de andere helft de pagina met de sticky balk, en keken naar omzet per bezoeker.",
            "## Schuurman: een duidelijke winnaar",
            "Bij <a href='/cases/schuurman/'>Schuurman</a> steeg de conversie met 29,5% en de omzet per bezoeker met 10,5%. Op mobiel, waar ongeveer driekwart van het verkeer vandaan komt, steeg de conversie zelfs met 41%. We weten met 99% zekerheid dat de variant beter is dan de oorspronkelijke versie. De gemiddelde orderwaarde daalde, maar het extra aantal bestellingen woog daar ruim tegenop.",
            "Op desktop zagen we een daling, maar die is gebaseerd op heel weinig bestellingen en dus niet significant. We voerden de balk daarom overal door en nemen daarmee een berekend risico voor desktop.",
            "## Ecodor: een verliezer",
            "Bij <a href='/cases/ecodor/'>Ecodor</a> was de uitkomst andersom. De omzet per bezoeker daalde met bijna 11% en de conversie met ruim 15%, met ongeveer 94% kans dat de oorspronkelijke pagina beter was. Dat is geen keihard bewijs (het interval loopt van ruim −29% tot een klein plusje), maar met een kans van ongeveer 6% dat de variant wint, zagen we geen reden om door te gaan. De test liep 20 dagen, langer dan gepland: we wilden meer data verzamelen om zeker te zijn van dit verrassende resultaat. Ongeveer 84% van het verkeer kwam via mobiel.",
            "Het opvallende zit in de funnel. Het aantal bezoekers dat iets in de winkelwagen deed daalde maar met een paar procent, maar een kleiner deel van die winkelwagens werd een bestelling. Het verlies zat dus vooral na de klik.",
            uitleg("Dezelfde test, twee uitkomsten", [("+10,5%", "Schuurman. Omzet per bezoeker, met 99% zekerheid dat de variant beter is."), ("−10,9%", "Ecodor. Omzet per bezoeker, met ongeveer 94% kans dat de oorspronkelijke pagina beter was.")], "Beide uitkomsten zijn indicatief. Een best practice is geen winnaar."),
            "## Was het een technische fout?",
            "Dat was onze eerste vraag. Een klant meldde midden in de test dat de winkelwagenknop eerst niet werkte, en kort voor de start was de vertrouwensbox in de balk aangepast. We hebben het daarom uitgebreid onderzocht, ook in meerdere browsers, en vonden geen fout. Helemaal uitsluiten kunnen we het niet.",
            "Daar zit ook een les in. Omdat we dit als test deden, zag maar de helft van het verkeer de mogelijke fout. Hadden we de balk klakkeloos en zonder test overal doorgevoerd, dan had een eventueel technisch probleem alle bezoekers geraakt. Het gevaarlijke is dat je dan misschien nooit weet dat je een fout hebt gepubliceerd: je ziet alleen dat de omzet van de hele shop daalt, zonder te weten waardoor. Door te testen waren we er vroeg bij en konden we de wijziging op tijd afbreken.",
            "## Waarom werkt het bij de een en niet bij de ander?",
            "Eerlijk: dat weten we niet zeker. We hebben een hypothese. Bij Schuurman kennen bezoekers het product vaak al en willen ze snel bestellen, dus een knop die altijd bereikbaar is helpt. Bij Ecodor zijn bezoekers minder snel overtuigd en lezen ze eerst de uitgebreide productinformatie. Een balk die voortdurend om een aankoop vraagt, kan dan als pushy voelen en in de weg zitten.",
            "Dat is een verklaring die bij de uitkomst past, geen bewezen oorzaak. De funnel (het verlies zit na de klik) past er maar gedeeltelijk bij. Daarom willen we het toetsen met een vervolgtest.",
            "## Wat we hierna proberen",
            "Is de balk te vroeg zichtbaar voor bezoekers die nog aan het lezen zijn? Twee dingen die we kunnen testen: de balk pas laten verschijnen als de bezoeker voorbij de productinformatie is gescrold, en een rustigere balk zonder extra elementen. Weten we de uitkomst, dan schrijven we dat hier op.",
            "## Wat je hieruit kunt halen",
            "<strong>Een best practice is geen winnaar.</strong> Zelfs bij twee shops die op elkaar lijken, kan dezelfde wijziging verschillend uitpakken. Test hem daarom op een deel van je verkeer in plaats van overal tegelijk.",
            "<strong>Verwacht minder dan de test laat zien.</strong> Beide uitkomsten zijn indicatief. We zeggen niet dat de omzet bij Schuurman met 10% omhoog is gegaan, alleen dat hij is gestegen. Bij meer verkeer verwachten we dat het werkelijke effect dichter bij 1 tot 3% ligt. Dat is onze inschatting, geen meting.",
            "<strong>Wat we met uitkomsten doen.</strong> Een winnaar voeren we door, een verliezer niet. Is de uitkomst onduidelijk, dan stemmen we met de klant af wat we ermee doen. Een grote technische oplossing laten we vaak varen, omdat we een webshop niet onnodig groot en complex willen maken. Een kleine wijziging voeren we meestal door als de klant akkoord is. Hoeveel verkeer je nodig hebt om zo te testen lees je in <a href='/insights/hoeveel-verkeer-om-te-testen/'>dit artikel</a>.",
            "## Past een sticky add-to-cart bij jouw shop?",
            "Vink hieronder aan wat voor jouw webshop geldt. Het is geen voorspelling, maar een indicatie of het de moeite waard is om te testen.",
        ],
        "steps": [],
        "tool": "stickycheck",
        "faq": [
            ("Wat is een sticky add-to-cart-knop?", "Een bestelknop die op de productpagina in beeld blijft terwijl de bezoeker scrolt, meestal onderaan het scherm op mobiel. Zo hoeft hij niet terug naar boven om een product toe te voegen."),
            ("Werkt een sticky add-to-cart altijd?", "Nee. Bij onze test bij Schuurman steeg de omzet per bezoeker met ruim 10%, terwijl hij bij Ecodor met bijna 11% daalde. Of het werkt, hangt onder meer af van hoe goed bezoekers het product al kennen."),
            ("Waarom kan een sticky add-to-cart de conversie verlagen?", "Dat weten we niet zeker. Een verklaring is dat bezoekers die nog informatie lezen de balk als pushy ervaren, of dat een technisch probleem meespeelt. Daarom is testen belangrijk."),
            ("Moet ik een sticky add-to-cart testen voordat ik hem invoer?", "Dat raden we aan. Door hem op een deel van het verkeer te testen, beperk je het risico dat een wijziging je omzet of een technische fout je hele shop raakt."),
            ("Hoeveel verkeer heb je nodig om dit te testen?", "Als vuistregel ongeveer 500 meetbare conversies per maand. Hoe je dit berekent en wat je doet bij weinig verkeer, lees je in ons artikel over hoeveel verkeer je nodig hebt om te testen."),
        ],
    },
    "black-friday-checklist-webshop": {
        "title": "Black Friday: 8 dingen om nu aan je webshop te controleren",
        "date": "2026-10-26",
        "dek": "Dit gaat niet over advertenties of e-mailcampagnes, maar over je webshop zelf: kunnen bezoekers de deals vinden, geloven ze de korting en kan je shop het verkeer aan? Acht controles, met een score-tool.",
        "body": [
            "Black Friday is dit jaar op vrijdag 27 november, Cyber Monday volgt op maandag 30 november. Over de marketing eromheen is al genoeg geschreven. Dit artikel gaat over iets anders: de <strong>onsite-optimalisatie</strong>. Is je webshop klaar voor al het verkeer dat je met je campagnes gaat creëren, kunnen bezoekers zich goed oriënteren en vinden ze de deal waarvoor ze kwamen? En worden ze er daarna ook van overtuigd om af te rekenen, in plaats van alleen wat rond te kijken?",
            "Hieronder staan acht dingen die we belangrijk vinden. Ze zijn gebaseerd op onze ervaring en op onderzoek naar koopgedrag. Waar het een vuistregel is en geen bewezen feit, zeggen we dat erbij: test het liever dan dat je ons op ons woord gelooft.",
            "## 1. Geef de deals een eigen plek",
            "Zet alle producten met een Black Friday-deal in één aparte categorie, bijvoorbeeld ‘Black Friday’ of ‘Sale’. Daar komen de koopjesjagers terecht, en vanaf dat overzicht kunnen ze filteren op je gewone productcategorieën. Haal de producten daarbij niet uit hun vaste categorie: een jurk met korting moet ook gewoon bij de jurken staan.",
            "Zorg dat de aparte categorie goed vindbaar is. Een link in het menu is het minimum. Zet je écht in op Black Friday, voeg dan ook een hero banner op de homepage toe.",
            "## 2. Laat bezoekers filteren op deals binnen een categorie",
            "Een bezoeker die in de categorie jurken zit, wil soms alleen de aanbiedingen zien. Geef hem (of in dit geval haar) daarvoor een filter, bijvoorbeeld een vinkje ‘Black Friday-deals’ in de filterkolom. Zo hoeft hij niet terug naar de dealpagina en gaat hij niet zonder aankoop weg.",
            "Het kan zijn dat je daarmee gewone shoppers omzet in koopjesjagers. Maar als ze sneller afrekenen en je aftersales goed is, heb je er mogelijk een nieuwe vaste klant bij. Dat telt mee voor de levensduurwaarde van die klant.",
            "## 3. Laat zien hoeveel iemand bespaart, niet alleen dat er korting is",
            "Een label ‘Aanbieding’ boven een product zegt weinig. Laat de besparing zien in een getal, op de overzichtspagina met producten (PLP) en op de productpagina. Toon de oude prijs doorgestreept en een beetje vervaagd, en de nieuwe prijs in rood en iets groter.",
            "Kies per product wat je laat zien: percentage of bedrag. Bij een goedkoop product voelt een percentage meer. Bij een product van €10 klinkt ‘30% korting’ als meer dan ‘€3 korting’, terwijl €3 voor veel mensen niet veel geld is. Bij een duur product werkt het omgekeerd: ‘€150 korting’ klinkt groter dan ‘15%’. In de prijspsychologie wordt hiervoor vaak een grens rond €100 gebruikt. Dat is een vuistregel, geen wet. Test welke weergave bij jouw assortiment het beste werkt.",
            "Herhaal het op de productpagina: zet naast de prijzen een regel als ‘Bespaar €60,00’, zodat bezoekers de besparing niet zelf hoeven uit te rekenen. Houd het ontwerp daarbij subtiel. Gooi je shop niet om in zwart en rood als dat niet bij je merk past: je vaste klanten kennen je website zoals hij is, en die herkenning is een kracht. Een duidelijke prijsweergave en een goede dealcategorie zijn genoeg om de deal te laten opvallen.",
            "<figure class='fig'><img src='/assets/img/insights/bf-pdp-besparing.jpg' alt='Productpagina van een jurk met de oude prijs 95 euro doorgestreept, de nieuwe prijs 35 euro in rood en ernaast de tekst Bespaar 60 euro' width='833' height='578' loading='lazy'><figcaption>Voorbeeld uit een klantshop: op de productpagina staat de besparing naast de prijs.</figcaption></figure>",
            "Let op de oude prijs: die moet kloppen. Volgens de Europese regels (Omnibus-richtlijn) is de ‘van’-prijs bij een korting de laagste prijs van de afgelopen 30 dagen. Controleer dit bij de ACM voordat je ze doorstreept; zomaar een hogere ‘adviesprijs’ noemen kan je een boete opleveren.",
            "## 4. Blijf de besparing laten zien tot en met de checkout",
            "De korting hoort niet te verdwijnen zodra iemand een product in de winkelwagen legt. Laat de besparing terugkomen in de cart drawer en op de winkelwagenpagina, en eventueel nog een keer in de checkout. Zo houdt de klant tijdens het hele bestelproces het gevoel dat hij een goede deal pakt.",
            "## 5. Maak de urgentie echt",
            "Mensen willen een goede deal niet missen, maar ze stellen een aankoop ook graag uit of kijken nog even bij een concurrent. Daarom helpt het als de urgentie op de pagina zelf staat. Drie dingen werken goed:",
            "<strong>Een extra label op de overzichtspagina.</strong> Naast het kortingslabel (bijvoorbeeld ‘-28%’) kun je een tweede label plaatsen, zoals ‘Exclusief Black Friday’. Zo snappen bezoekers dat het een tijdelijke deal is.",
            "<figure class='fig'><img src='/assets/img/insights/bf-plp-kortingslabel.jpg' alt='Productkaart van een dartbord met een rood kortingslabel van 28 procent, een doorgestreepte oude prijs van 49,95 euro en een nieuwe prijs van 35,95 euro' width='410' height='517' loading='lazy'><figcaption>Voorbeeld uit een klantshop: kortingslabel en doorgestreepte prijs op de overzichtspagina. Een tweede label als ‘Exclusief Black Friday’ kan hier de urgentie versterken.</figcaption></figure>",
            "<strong>Een harde einddatum.</strong> Veel consumenten denken dat Black Friday de hele maand november duurt. Meld daarom expliciet wanneer de deal stopt, bijvoorbeeld ‘Alleen t/m vrijdag 27 november’. En houd je daaraan: loop je de actie door tot Cyber Monday of Boxing Day, dan is je einddatum de volgende keer niets meer waard. Is het de bedoeling dat een deal doorloopt, zeg dat dan ook eerlijk.",
            "<strong>De voorraad.</strong> Heb je van een product nog maar een paar stuks, dan kun je dat tonen (‘nog 4 op voorraad’) of melden dat de voorraad beperkt is. Bezoekers snappen dan dat ze snel moeten handelen, en stellen het niet uit.",
            "Gebruik alleen urgentie die klopt. Een valse teller, een voorraad die niet bestaat of een einddatum die telkens opschuift is oneerlijk, en volgens de consumentenregels ook misleidend. Dat kost je het vertrouwen dat je met die deal juist wilt winnen.",
            "## 6. Wees eerlijk over de levertijd",
            "Rond Black Friday zijn pakketdiensten overbelast en kan jouw eigen magazijn het ook drukker hebben. Meld daarom eerlijk wat de klant kan verwachten. Heb je normaal een werkdag nodig, schrijf dan bijvoorbeeld ‘één tot twee werkdagen door de drukte rond Black Friday’. Dat voorkomt klachten achteraf en een negatieve associatie met je merk.",
            "Zet de verwachte levertijd er vóór het afrekenen bij. Baymard Institute meldt dat <a href='https://baymard.com/lists/cart-abandonment-rate' rel='noopener'>bijna 70% van de winkelwagens wordt verlaten</a>, en dat onverwachte extra kosten de meest genoemde reden zijn. Een late levering die pas bij de bevestiging blijkt, werkt op dezelfde manier tegen je.",
            "## 7. Zorg dat je shop snel blijft onder druk",
            "Stuur je veel verkeer naar je shop, zorg dan dat hij niet trager wordt dan nodig en dat de servercapaciteit het aankan, ook op de piekmomenten. Niets is vervelender dan campagnes die goed lopen terwijl bezoekers op een trage shop terechtkomen. Dat kost conversie, en nieuwe klanten onthouden ook dat je site traag was. Ze komen dan minder snel terug.",
            "Gebruik je Shopify of een vergelijkbaar platform, dan regelt het platform de servercapaciteit en hoef je je daar minder zorgen over te maken. Draai je een WooCommerce-shop of een andere site op een server die je zelf beheert, dan moet je dit vooraf controleren. Houd daarbij de grenzen van Google aan: de belangrijkste inhoud binnen 2,5 seconde zichtbaar, een tik beantwoord binnen 200 milliseconden en weinig verspringende elementen (layoutverschuiving van 0,1 of minder).",
            "## 8. Loop de hele reis zelf door, op je telefoon",
            "Bestel zelf, op mobiel, met een kortingscode en met de betaalmethoden die je klanten gebruiken. Begin bij de e-mail of advertentie waarmee ze binnenkomen en eindig bij de bevestigingsmail. Controleer onderweg of de besparing klopt, of de kortingscode werkt en of je bevestiging niet in de spam belandt. Eén rondje levert vaak al de problemen op die op de dag zelf het meeste kosten.",
            "## Wijzig niet meer in de week zelf",
            "Doe de aanpassingen hierboven bij voorkeur ruim voor 27 november. Een nieuw filter of een andere prijsweergave die je op donderdag live zet, kun je niet meer rustig controleren. Heb je genoeg verkeer, dan kun je een wijziging vooraf testen. Hoeveel verkeer je daarvoor nodig hebt lees je in <a href='/insights/hoeveel-verkeer-om-te-testen/'>dit artikel</a>.",
            "## Controleer het zelf",
            "Vink hieronder aan waar je webshop al aan voldoet. De volgorde van de lijst is de volgorde waarin we ze zouden aanpakken.",
        ],
        "steps": [],
        "tool": "bfcheck",
        "faq": [
            ("Wanneer is Black Friday 2026?", "Black Friday valt in 2026 op vrijdag 27 november. Cyber Monday is maandag 30 november."),
            ("Hoe laat je een Black Friday-korting op een webshop het beste zien?", "Toon de oude prijs doorgestreept en de nieuwe prijs in rood en iets groter, en vervang het label ‘aanbieding’ door de besparing in een getal. Bij goedkope producten werkt een percentage meestal beter, bij dure producten een bedrag in euro\u2019s. Test wat bij jouw assortiment past."),
            ("Moet ik een aparte Black Friday-categorie maken?", "Ja, dat raden we aan. Zet de deals in een eigen categorie zodat koopjesjagers ze direct vinden, en laat de producten ook in hun gewone categorie staan. Voeg een filter ‘Black Friday-deals’ toe in je bestaande categorie\u00ebn."),
            ("Hoe zorg ik dat mijn webshop Black Friday aankan?", "Controleer vooraf of je hosting het verwachte verkeer aankan, comprimeer zware afbeeldingen, verwijder scripts en apps die je niet nodig hebt en test je checkout op een telefoon. Bij Shopify regelt het platform de capaciteit, bij WooCommerce of een eigen server moet je dit zelf controleren."),
            ("Hoe maak je urgentie bij een Black Friday-deal?", "Plaats naast het kortingslabel een label als ‘Exclusief Black Friday’, meld een harde einddatum en toon de resterende voorraad als die laag is. Gebruik alleen urgentie die klopt: valse tellers of opschuivende einddata zijn misleidend."),
            ("Moet ik mijn webshop in zwart en rood omzetten voor Black Friday?", "Nee, niet als dat niet bij je merk past. Houd het ontwerp subtiel en bouw voort op de herkenning bij je vaste klanten. Een duidelijke prijsweergave en een goede dealcategorie doen meer dan een andere kleurstelling."),
        ],
    },
    "conversie-optimalisatie-audit": {
        "title": "Wat zit er in een conversie-optimalisatie audit?",
        "seo_title": "Conversie-optimalisatie audit: wat zit erin? Voorbeeld + checklist",
        "seo_desc": "Wat zit er in een CRO-audit? Nulmeting, klantonderzoek en een geprioriteerde lijst, met een voorbeeld en een checklist om je webshop zelf te scoren.",
        "date": "2026-10-23",
        "updated": "2026-12-11",
        "dek": "Wat zit er in een CRO-audit (conversie-optimalisatie audit)? Een nulmeting, onderzoek naar je klanten en een geprioriteerde lijst, met een voorbeeld, wat we van je nodig hebben en voor wie het wel en niet past.",
        "body": [
            "## Wat is een conversie-optimalisatie audit?",
            "Een conversie-optimalisatie audit (CRO-audit) onderzoekt waar bezoekers van je webshop afhaken en waarom, en vertaalt dat naar een geprioriteerde lijst met verbeteringen. Het is het fundament onder elk optimalisatietraject: zonder audit pas je je webshop aan op gevoel.",
            "## Wij doen geen losse audits",
            "Op deze pagina leggen we uit wat er in een audit zit. Eerlijk is eerlijk: een losse audit waarbij we een lijst opleveren die je daarna zelf moet uitvoeren, bieden we niet aan. Bij ons is de audit onderdeel van een samenwerking: we doen het onderzoek, voeren de audit uit en voeren de verbeteringen direct door op je website. Het instapmodel is de <a href='/prijzen/'>CRO Kickstart</a>, vanaf " + eur_nl(PRIJS["kickstart"]) + " per maand. Dat past vooral bij webshops met 500 bestellingen of minder per maand.",
            "## Stap 1: de nulmeting",
            "Voordat er iets verandert, meten we waar je nu staat: conversieratio, gemiddelde orderwaarde en omzet per bezoeker, uitgesplitst per apparaat en verkeersbron. Bij Petite Zara bleek zo dat vrijwel al het verkeer via mobiel binnenkwam, en dat de conversie ruim onder de ongeveer 2% lag die je als vuistregel bij een webshop mag verwachten. Daarmee wist iedereen waar de winst zat, en kon later worden aangetoond wat de aanpassingen deden: bij Petite Zara steeg de conversie met ruim 50%.",
            "## Wat we van je nodig hebben",
            "Toegang tot de data die je al hebt: Google Analytics, je webshopplatform (bijvoorbeeld WooCommerce of Shopify) en, als je die hebt, heatmaps, chatberichten, e-mails, reviews en eerdere surveys. Is die data al verzameld en klopt die, dan kunnen we veel sneller aan de slag dan wanneer we eerst metingen moeten starten, moeten wachten tot er data binnenkomt en pas daarna kunnen analyseren. Ontbreekt er iets, dan zetten we de meting meteen op.",
            "In de tussentijd beginnen we al met onderzoek naar je branche, je klanten, klantvragen, reviews en externe bronnen. Daarmee brengen we de motivaties, twijfels en overwegingen van je klanten in kaart en bepalen we hoe die terugkomen op je webshop. Verder vragen we je om een vast aanspreekpunt en om mee te kijken naar de bevindingen, zodat je de inzichten ook buiten de webshop kunt gebruiken, bijvoorbeeld in je marketing.",
            "## Stap 2: gedragsdata en funnelanalyse",
            "Met Google Analytics zien we wat er gebeurt: hoeveel bezoekers per stap doorklikken en waar ze wegvallen. Met Microsoft Clarity (heatmaps en sessieopnames) zien we waarom: waar bezoekers klikken, scrollen en frustratie tonen. Zo vonden we bij Petite Zara bijvoorbeeld dat bezoekers veel met de filters werkten, maar steeds door honderden producten moesten scrollen zonder te weten of hun maat beschikbaar was.",
            "## Stap 3: heuristische analyse op zeven niveaus",
            "Een heuristische analyse beoordeelt je webshop systematisch aan de hand van vaste vragen. Wij gebruiken het piramidemodel van André Morys met zeven niveaus: relevantie, vertrouwen, oriëntatie, stimulans, veiligheid, gemak en bevestiging, aangevuld met e-commerce best practices van het Baymard Institute. Twee experts scoren de webshop onafhankelijk van elkaar, en we vergelijken met concurrenten. Zo haal je persoonlijke voorkeuren uit de beoordeling en zie je op welk niveau jouw shop achterblijft.",
            "## Stap 4: klantonderzoek",
            "Data laat zien wat er gebeurt, maar niet wat de klant denkt. Daarom analyseren we ook reviews, chatberichten, e-mails en telefoongesprekken, en zetten we waar het kan on-site surveys in op momenten van twijfel of frustratie.",
            "## Stap 5: prioriteren",
            "Uit de audit volgen twee lijsten: aanpassingen die je gewoon kunt doorvoeren omdat de uitkomst voor de hand ligt, en hypotheses die je eerst met een A/B-test toetst omdat het risico of de impact groot is. De volgorde bepalen we op verwachte impact, zekerheid en de inspanning om het te bouwen.",
            "## Voorbeeld van een geprioriteerde lijst",
            "Hieronder een fictief voorbeeld voor een webshop in huisdierproducten. Het is geïnspireerd op het soort bevindingen dat we in de praktijk tegenkomen, maar het zijn geen cijfers of resultaten van een klant. De score is impact \u00d7 zekerheid \u00f7 inspanning, elk van 1 tot 5. Zelf scoren kan met de <a href='/insights/testen-met-weinig-verkeer/'>prioriteringstool</a>.",
            "<div class='tbl prio'><table><caption>Fictief voorbeeld: geprioriteerde lijst na de audit</caption><thead><tr><th scope='col'>Bevinding</th><th scope='col'>Impact</th><th scope='col'>Zekerheid</th><th scope='col'>Inspanning</th><th scope='col'>Score</th><th scope='col'>Aanpak</th></tr></thead><tbody>"
            "<tr><th scope='row'>Retourvoorwaarden pas zichtbaar in de laatste stap (klantvragen per mail)</th><td class='n'>3</td><td class='n'>4</td><td class='n'>1</td><td class='n'>12,0</td><td>Doorvoeren</td></tr>"
            "<tr><th scope='row'>Verzendkosten en levertijd pas in de winkelwagen te zien (sessieopnames, reviews)</th><td class='n'>4</td><td class='n'>4</td><td class='n'>2</td><td class='n'>8,0</td><td>Doorvoeren</td></tr>"
            "<tr><th scope='row'>Geen reviews op de productkaarten in het overzicht (heatmaps, klantvragen)</th><td class='n'>3</td><td class='n'>4</td><td class='n'>2</td><td class='n'>6,0</td><td>Doorvoeren</td></tr>"
            "<tr><th scope='row'>Onduidelijk welke verpakking of hoeveelheid bij welk huisdier past (chat, mail)</th><td class='n'>5</td><td class='n'>3</td><td class='n'>3</td><td class='n'>5,0</td><td>Testen, of doorvoeren en meten</td></tr>"
            "<tr><th scope='row'>Mobiele filters nemen het halve scherm in (funnelanalyse mobiel)</th><td class='n'>4</td><td class='n'>3</td><td class='n'>3</td><td class='n'>4,0</td><td>Testen, of doorvoeren en meten</td></tr>"
            "<tr><th scope='row'>Geen abonnement voor producten die iedereen opnieuw koopt (bestelgeschiedenis)</th><td class='n'>5</td><td class='n'>3</td><td class='n'>4</td><td class='n'>3,8</td><td>Testen, of doorvoeren en meten</td></tr>"
            "</tbody></table><p class='src'>Fictief voorbeeld, geen klantdata. Tussen haakjes staat waar de bevinding vandaan komt.</p></div>",
            "Je leest de lijst van boven naar beneden. Bovenaan staat wat weinig werk is en waarvan het onderzoek duidelijk is: dat voeren we gewoon door. Onderaan staan de ideeën met meer risico of meer impact. Heeft je webshop genoeg bestellingen, dan toetsen we die met een A/B-test. Zit je onder de ongeveer 500 bestellingen per maand, dan voeren we ze door op basis van het onderzoek en meten we vooraf en achteraf. Zonder A/B-test bewijzen we dan geen effect, en we beloven ook geen stijging van je omzet.",
            "## Wat levert een audit op?",
            "Geen dik rapport dat je zelf moet uitvoeren, maar een nulmeting, bevindingen die onderbouwd zijn met data en klantonderzoek, en een geprioriteerd plan dat we samen met jou doorvoeren. Alle inzichten en resultaten blijven van jou, en we dragen ze netjes over als de samenwerking stopt. Heb je te weinig verkeer om te testen, dan blijft dit evengoed waardevol: dan voeren we de verbeteringen door op basis van onderzoek en best practices, zoals bij Bidet.nl (omzet 11 keer zo hoog als in 2022, mede door een groeiende markt en een breder assortiment) en Petite Zara (ruim 50% meer conversie, zonder extra advertentiebudget). Hoeveel verkeer je nodig hebt om te testen lees je in <a href='/insights/hoeveel-verkeer-om-te-testen/'>dit artikel</a>. De bijbehorende cases staan bij <a href='/cases/petite-zara/'>Petite Zara</a> en <a href='/cases/bidet/'>Bidet.nl</a>.",
            "## Audit, scan of UX-audit?",
            "De gratis quickscan geeft je een eerste indruk van wat er speelt. De <a href='/onderzoek/7e-scan/'>7E-scan</a> is een heuristische analyse met concurrentievergelijking, waarvoor je gratis een sjabloon kunt downloaden om zelf te scoren. Een UX-audit beoordeelt gebruiksgemak. Een CRO-audit gebruikt dat ook, maar voegt een nulmeting, data, klantonderzoek en prioritering toe.",
        ],
        "steps": [],
        "tool": "checklist",
        "faq": [
            ("Wat is een conversie-optimalisatie audit?", "Een onderzoek naar waar bezoekers van je webshop afhaken en waarom, met een geprioriteerde lijst met verbeteringen als uitkomst. Het combineert een nulmeting, gedragsdata, een heuristische analyse en klantonderzoek."),
            ("Wat kost een CRO-audit?", "Wij doen geen losse audits. De audit zit in de samenwerking: de CRO Kickstart kost vanaf " + eur_nl(PRIJS["kickstart"]) + " per maand en Start vanaf " + eur_nl(PRIJS["start"]) + " per maand. Je kunt beginnen met een gratis quickscan."),
            ("Kan ik alleen een audit laten doen?", "Nee. Een lijst die je daarna zelf moet uitvoeren, leveren we niet. Wij doen het onderzoek, de audit en het doorvoeren van de verbeteringen op je website, als onderdeel van een samenwerking."),
            ("Wat heb ik nodig voor een audit?", "Toegang tot de data die je al hebt, zoals Google Analytics, je webshopplatform, heatmaps, chatberichten, e-mails en reviews. Is die data verzameld en klopt die, dan kunnen we sneller starten. Ontbreekt er iets, dan zetten we de meting op."),
            ("Heb ik een audit nodig als ik te weinig verkeer heb om te A/B-testen?", "Ja, juist dan. Zonder testmogelijkheid is een goede onderbouwing nog belangrijker. We baseren de aanpassingen dan op data, klantonderzoek en best practices, en volgen daarna de omzet."),
            ("Wat is het verschil tussen een CRO-audit en een UX-audit?", "Een UX-audit beoordeelt gebruiksgemak. Een CRO-audit gebruikt dat ook, maar voegt een nulmeting, funnel- en gedragsdata en prioritering op omzet-impact toe, zodat duidelijk is wat je als eerste aanpakt."),
        ],
    },
    "meer-conversie-webshop": {
        "title": "Meer conversie op je webshop: waar begin je?",
        "date": "2026-12-02",
        "dek": "Wie meer conversie wil, krijgt lijstjes met trucs. Wij beginnen met onderzoek. Zo begin je, wat je daarvan kunt verwachten en waarom meer toevoegen vaak niet helpt.",
        "body": [
            "Wie meer conversie op zijn webshop wil, krijgt vooral lijstjes: 25 trucs, 10 best practices, 7 psychologische triggers. Ik werk zelf al ruim 11 jaar in e-commerce, eerst als webshopbouwer en nu met onderzoek en A/B-testen, voor allerlei branches en soorten webshops. Iets wat ik in al die jaren heb geleerd: je kunt zo’n lijstje niet zomaar aan je site toevoegen.",
            "## Meer conversie op je webshop: begin niet met tips",
            "De site verandert dan al gauw in een kermis van toeters en bellen die allemaal de aandacht van je klanten vragen. Naar onze mening kun je niet beginnen met psychologische trucjes van de plank te halen en die simpelweg op de site te plakken. Sterker nog: shopeigenaren onderschatten vaak dat dit juist negatief kan uitpakken (lees: schadelijk, lees: omzetverlies).",
            "Wij geloven dat je moet beginnen met gedegen onderzoek en pas dan gaat optimaliseren. Niet op gevoel, en niet omdat de concurrent iets doet of omdat je het ooit ergens zag bij een van de grote jongens. Zo werkt het niet. Wat voor een andere site werkt (als het al goed getest is), betekent niet dat het ook voor jouw site werkt.",
            "## Begin met begrijpen wie je klanten zijn",
            "Waar je beter kunt beginnen, is bij het door en door begrijpen wie je klanten zijn, waarom ze je producten kopen, welke motivaties ze hebben en wat ze op dit moment juist tegenhoudt. Die inzichten toets je vervolgens aan hoe je webwinkel nu in elkaar zit. Speel je goed in op die motivaties? Benoem je de voordelen van je producten niet alleen in een specificatielijstje, maar ook in teksten die precies passen bij wat jouw klant wil lezen?",
            "Dat is makkelijker gezegd dan gedaan. Om er echt achter te komen kun je:",
            "<ul><li>met je klanten praten;</li><li>enquêtes uitzetten en feedbackformulieren op de juiste plekken op de site zetten, zonder de gebruikservaring te verstoren;</li><li>user testing doen: geef vrienden, familie of medewerkers een opdracht op je site en observeer ze, zonder te helpen. Vijf personen is al genoeg: volgens <a href='https://www.nngroup.com/articles/why-you-only-need-to-test-with-5-users/'>Jakob Nielsen</a> vind je daarmee ongeveer 85% van de usabilityproblemen, mits je daarna aanpast en opnieuw test;</li><li>klantbeoordelingen analyseren, om te weten wat klanten echt waarderen en wat ze juist dwarszit;</li><li>kijken welke vragen steeds terugkomen in je mail, chat of telefoon.</li></ul>",
            "In dit onderzoek herken je thema’s. Op basis daarvan optimaliseer je concreet: op wat jouw klanten nodig hebben, en op wat de site-ervaring en informatievoorziening kan verbeteren.",
            "## Segmenteer je conversieratio",
            "Op onze site staat een handige <a href='/insights/conversieratio-berekenen/'>rekentool om je conversieratio te bepalen</a>. Vergeet niet om hem zoveel mogelijk te segmenteren, zodat je ziet welke apparaten en marketingkanalen onderpresteren of het juist heel goed doen. Zo houd je per kanaal en apparaat de vinger aan de pols en ontdek je de pijnpunten.",
            "De ene bezoeker is de andere niet. Een desktopbezoeker die via een Google-advertentie binnenkomt (waarschijnlijk een koper met een concrete zoekopdracht) gedraagt zich anders, en converteert waarschijnlijk sneller, dan een bezoeker die op mobiel via een Meta-advertentie binnenkomt (iemand die aan het browsen is, zonder directe koopintentie).",
            "## Vraag kopers waarom ze kochten",
            "Het koopmotieven-formulier direct na de checkout is een van mijn favoriete manieren om te weten wat er speelt onder je klanten. Zet bijvoorbeeld een Tally-formulier op je bedanktpagina, met twee of drie zo objectief mogelijke vragen en zonder sturing in de beschikbare antwoorden.",
            "Hier ging ik zelf ooit de fout in. Bij een open vraag over wat kopers deed twijfelen gaf ik voorbeeldantwoorden mee: de prijs, de verzendkosten. Wat denk je dat de grote twijfels bleken? Prijs en verzendkosten. Met mijn voorbeelden had ik de antwoorden gestuurd. Wees je formulier daarom zo neutraal mogelijk. Dan krijg je de eerlijkste antwoorden. Hoe we de survey opzetten, lees je in <a href='/insights/koopmotieven-survey-webshop/'>Waarom kocht je hier, en waar twijfelde je over?</a>",
            "## Heatmaps en sessieopnames",
            "Heatmaps en sessieopnames zijn prima om te achterhalen waar je klanten op klikken, of ze je add-to-cart-knop above the fold zien, en of ze de belangrijke context van je producten zien, zoals de productoverzichten op de categoriepagina. Zo krijg je een beter idee van hoe klanten de site ervaren en welke elementen ze interessant vinden. Stel dat 50% van de bezoekers van je collectiepagina je bestseller niet ziet. Als mensen het niet zien, kunnen ze het ook niet kopen. Meer daarover in <a href='/insights/heatmaps-webshop-funnel-breakdown/'>heatmaps en funnel breakdown</a>.",
            "## Wat is een A/B-test?",
            "Als ik het in dit artikel over testen heb, bedoel ik een A/B-test. Dat is een eerlijke vergelijking tussen twee versies van je site. De helft van je bezoekers ziet de huidige pagina, de andere helft een aangepaste versie. Beide groepen zien hun versie in dezelfde periode, zodat drukte, acties of het seizoen het resultaat niet kunnen vertekenen.",
            "Na een paar weken kijk je welke versie meer bestellingen of meer omzet per bezoeker opleverde. Dat is een sterke aanwijzing welke versie beter werkt, maar geen zekerheid. Het is dus iets anders dan iets aanpassen en kijken of je cijfers daarna stijgen. Dan weet je niet of de wijziging het verschil maakte, of iets anders, zoals een actie of een drukke week. Hoeveel bezoekers en bestellingen je ervoor nodig hebt, lees je in <a href='/insights/hoeveel-verkeer-om-te-testen/'>Hoeveel verkeer heb je nodig om te testen?</a>",
            "## Een voorbeeld uit de praktijk: Ecodor",
            "Aan de webshop van <a href='/cases/ecodor/'>Ecodor</a> werken we al heel lang. Sinds de nieuwe webshop in juli 2024 staat de omzet in 2026 (tot en met 13 december) op 7,7 keer het niveau van 2024 op jaarbasis, al komt die groei niet alleen door optimalisatie. Door het onderzoek blijven we manieren vinden om meer omzet uit de bezoekers te halen die de site al heeft. Een voorbeeld: in heatmaps zagen we dat tekstlinks in blogberichten regelmatig werden gebruikt, terwijl bezoekers die op een blog landden verhoudingsgewijs weinig omzet opleverden. Dat leidde tot twee tests.",
            "<ul><li>Dikgedrukte groene links: omzet per bezoeker +12,1%.</li><li>Alleen groene links, in plaats van de gebruikelijke blauwe: omzet per bezoeker -12,6%.</li></ul>",
            "Dezelfde gedachte, twee tests, tegengestelde uitkomsten. Zonder te meten hadden we niet geweten welke van de twee werkte.",
            "## Kun je meten of een wijziging werkt?",
            "Eerlijk: onder de ongeveer 500 conversies per maand kun je niet meten of iets werkt. Dan doe je onderzoek en voer je door. Met gedegen onderzoek is een wijziging een gedegen keuze, maar zeker geen zekerheid dat hij ook iets bijdraagt. Houd het risico klein: voer één wijziging tegelijk door, vergelijk je cijfers van voor en na, en draai terug als iets verslechtert.",
            "Wees je ervan bewust dat een wijziging, zeker als het losse trucjes zijn, ook een negatieve impact kan hebben of helemaal geen effect, en dus overbodig is. Zonder onderzoek betaal je dan ontwikkelkosten voor niets. Ook bedrijven die uitvoerig testen zien dat de meeste ideeën niet werken. Volgens Ronny Kohavi, een van de bekendste experts op dit gebied, slaagde bij Bing slechts 15% van de uitgerolde experimenten, en rapporteren Google Ads, Netflix en Booking.com gemiddeld ongeveer 10% (<a href='https://amplitude.com/blog/webinar-recap-ronny-kohavi'>bron</a>). De meeste ideeën doen niets of pakken negatief uit. Dat zie je alleen als je meet.",
            "<figure class='fig cartoon'><img src='/assets/img/cartoons/winrate.webp' alt='Cartoon in twee plaatjes: de onderzoeker meldt een winrate van 35% en de HiPPO zegt fine, waarna de HiPPO voorstelt om voortaan alleen winnende tests te draaien. Onderschrift: a healthy win rate is somewhere below 100%' width='1260' height='735' loading='lazy'><figcaption>Wie alleen nog tests draait die winnen, test niets meer wat hij nog niet weet.</figcaption></figure>",
            "Bij Ecodor ligt het aandeel winnaars hoger. Dat komt ook doordat wij daar een lagere zekerheidsdrempel hanteren, van ongeveer 90 tot 95%, en bewust kiezen voor snelheid. Meer daarover lees je in de <a href='/cases/ecodor/'>case van Ecodor</a>. Op die manier zeggen we niet dat het zeker werkt, alleen dat het waarschijnlijk werkt.",
            "Wil je zelf A/B-testen? Mijn voorkeurstool is <a href='https://mida.so?ref=roy-4cbee2' rel='sponsored noopener' target='_blank'>Mida</a>. Het heeft een gratis plan (volgens hun prijspagina tot 100.000 getrackte gebruikers per maand) waarmee je meerdere tests tegelijk kunt draaien. De resultaten leg ik vast in Notion. Dit is een affiliatelink: als je je via deze link aanmeldt, ontvang ik een vergoeding.",
            "## Waarom meer toevoegen vaak niet helpt",
            "Je kunt met best practices niet zomaar zeggen: zo levert het 5% meer omzet op. Zeker niet als je het niet hebt getest. Je weet niet of het voor jouw shop werkt. Pas daarom op met dingen toevoegen om het toevoegen: meer beoordelingen, meer aftelbalken, meer garanties, meer cross-sell-artikelen op meer plekken, meer urgentie. Dat vraagt allemaal aandacht van je klant en kan een tegenovergesteld effect hebben. In e-commerce geldt vaak: less is more.",
            "## Doe dit deze week",
            "<ol><li>Zet een koopmotieven-formulier met twee neutrale vragen op je bedanktpagina.</li><li>Bekijk je conversieratio per apparaat en verkeersbron.</li><li>Laat vijf mensen een opdracht op je site uitvoeren en kijk toe zonder te helpen.</li></ol>",
            "## Check wat je al weet",
        ],
        "steps": [],
        "tool": "convcheck",
        "faq": [
            ("Hoe verhoog je de conversie van je webshop?", "Begin met onderzoek: wie je klanten zijn, waarom ze kopen en wat ze tegenhoudt. Optimaliseer daarna op die inzichten, en niet op losse trucjes of omdat een concurrent het doet."),
            ("Werken best practices voor webshops?", "Soms, maar je weet niet vooraf of ze voor jouw shop werken. Wat bij de ene site werkt, kan bij een andere omzet kosten. Test het, of baseer het op onderzoek naar je eigen klanten."),
            ("Hoeveel conversies heb je nodig om een wijziging te testen?", "Ongeveer 500 per maand. Heb je minder, dan kun je niet meten of iets werkt. Dan doe je onderzoek, voer je door en volg je je cijfers voor en na de wijziging."),
            ("Hoeveel mensen heb je nodig voor een gebruikerstest?", "Vijf is een goed begin: volgens Jakob Nielsen vind je daarmee ongeveer 85% van de usabilityproblemen. Pas daarna aan en test opnieuw met een nieuwe groep."),
        ],
    },
    "conversieratio-berekenen": {
        "title": "Conversieratio berekenen: formule, voorbeeld en wat je ermee doet",
        "date": "2026-12-02",
        "updated": "2026-12-28",
        "dek": "De conversieratio van je webshop is het aantal bestellingen gedeeld door het aantal bezoekers. Zo bereken je hem, per apparaat en per verkeersbron, en wat je ermee kunt.",
        "body": [
            "## Wat is conversieratio?",
            "De conversieratio is het percentage bezoekers van je webshop dat iets koopt. De formule: aantal bestellingen gedeeld door aantal bezoeken (sessies), maal 100. Bij 10.000 sessies en 200 bestellingen is de conversieratio 2%. Wil je het direct voor jouw shop uitrekenen? <a href='#cvr-tool'>Ga naar de rekenhulp</a>.",
            uitleg("Zo reken je het uit", [("2%", "Bij 10.000 sessies en 200 bestellingen: bestellingen ÷ sessies × 100.")]),
            "## Sessies of gebruikers?",
            "Je kunt delen door het aantal sessies (bezoeken) of door het aantal gebruikers (personen). Per gebruiker valt de uitkomst iets hoger uit, omdat dezelfde klant meerdere keren kan terugkomen voordat hij koopt. Kies één definitie en houd je eraan. Vergelijk jezelf alleen met cijfers die op dezelfde manier zijn berekend, ook als je naar een benchmark kijkt.",
            "## Conversieratio berekenen in GA4",
            "In GA4 ga je uit van actieve gebruikers en van het aantal personen dat de sleutelgebeurtenis ‘purchase’ heeft uitgevoerd. De conversieratio is dan het aantal gebruikers dat heeft gekocht, gedeeld door het aantal actieve gebruikers, maal 100. Dat is een andere definitie dan de sessieformule hierboven, dus kies er één en houd je eraan.",
            "Een los percentage zegt weinig. Want waar moet je bij een laag percentage precies beginnen met optimaliseren? Maak daarom in GA4 bij Verkennen (Explorations) een funnelverkenning van de hele reis:",
            "<ol><li>Eerste bezoek (first_visit)</li><li>Categorie- of collectiepagina</li><li>Productpagina (view_item)</li><li>Toevoegen aan winkelwagen (add_to_cart)</li><li>Afrekenen starten (begin_checkout)</li><li>Aankoop (purchase)</li></ol>",
            "Zo zie je per stap hoeveel bezoekers je onderweg verliest en waar ze vooral afhaken. Dat zegt vaak veel meer dan een los conversiepercentage.",
            "Je kunt het resultaat controleren met je eigen cijfers: deel het aantal bestellingen in Shopify of WooCommerce door de sessies uit GA4 over dezelfde periode. De uitkomsten komen niet precies overeen, onder meer omdat bezoekers die geen cookies accepteren niet in GA4 verschijnen.",
            "## Reken ook per apparaat uit",
            "Het totaalcijfer verbergt verschillen. Mobiel verkeer converteert doorgaans lager dan desktop, terwijl mobiel vaak het grootste deel van de bezoekers is. Een totaal van 2% kan dan bestaan uit 3% op desktop en iets meer dan 1,3% op mobiel. Dat tweede getal is waar vaak de meeste winst zit, omdat zoeken, een maat kiezen en afrekenen op een klein scherm lastiger is.",
            uitleg("Eén totaal, twee werelden", [("3%", "op desktop."), ("1,3%", "op mobiel, het grootste deel van de bezoekers."), ("2%", "totaal. Dat verbergt waar het misgaat.")]),
            "## Reken ook per verkeersbron uit",
            "Wie je shop al kent en je naam intikt, koopt eerder dan iemand die voor het eerst via een advertentie of social media binnenkomt. Een lage conversieratio van een bron hoeft dus niet te betekenen dat er iets misgaat. Het betekent wel dat je het niet in één gemiddelde moet gooien.",
            "## Van conversieratio naar omzet per bezoeker",
            "Conversieratio zegt hoeveel bezoekers kopen, niet wat ze uitgeven. Vermenigvuldig je de conversieratio met de gemiddelde orderwaarde, dan krijg je de omzet per bezoeker. Dat is de betere meetwaarde om aanpassingen mee te beoordelen. Een hogere conversieratio met een lagere orderwaarde kan per saldo minder opleveren. Lees er meer over in <a href='/insights/cro-is-meer-dan-conversieratio/'>CRO is meer dan conversieratio</a>.",
            "## Wat is een goede conversieratio?",
            "Als vuistregel ligt die voor een webshop rond de 2%, maar dat verschilt per branche, productprijs en apparaat. Lees hoe je dat plaatst in <a href='/insights/goede-conversieratio-webshop/'>Wat is een goede conversieratio voor een webshop?</a>",
            "## Hoe verbeter je de conversieratio?",
            "Ten grondslag aan alles zit het onderzoek. Je wilt dus een complete funnelanalyse doen in GA4, zodat je kwantitatief weet waar mensen vooral afhaken. Daarna ontdek je welke twijfels en motivaties klanten hebben, door een funnel breakdown te doen met heatmaps en sessieopnames. Zo ontdek je thema’s waar je zou kunnen verbeteren en kun je je vinger echt op de zere plek leggen. Daar heb je meer aan dan blind staren op een conversiepercentage. Je wilt dit percentage verhogen, daar gaat het om, ongeacht hoe hoog of hoe laag het nu is, ook ten opzichte van de rest van de branche.",
            "Kopieer dus geen wijzigingen van een andere shop. Hoe je met onderzoek begint, lees je in <a href='/insights/meer-conversie-webshop/'>Meer conversie op je webshop: waar begin je?</a> Een korte <a href='/insights/koopmotieven-survey-webshop/'>koopmotieven-survey</a> laat zien waarom kopers kozen en waar ze over twijfelden, en een <a href='/insights/heatmaps-webshop-funnel-breakdown/'>funnel breakdown met heatmaps</a> laat zien waar het misgaat. Wil je een wijziging bewijzen met een A/B-test, dan heb je ongeveer 500 conversies per maand nodig. Kijk in <a href='/insights/hoeveel-verkeer-om-te-testen/'>Hoeveel verkeer heb je nodig om te testen?</a> wat dat voor jouw shop betekent.",
            "## Bereken de conversieratio van jouw webshop",
        ],
        "steps": [],
        "tool": "cvr",
        "faq": [
            ("Hoe bereken je de conversieratio van een webshop?", "Deel het aantal bestellingen door het aantal sessies in dezelfde periode en vermenigvuldig met 100. Bij 10.000 sessies en 200 bestellingen is de conversieratio 2%."),
            ("Wat is conversieratio?", "Het percentage bezoekers van je webshop dat een bestelling plaatst. Het is een van de belangrijkste cijfers om te volgen, maar zegt niets over wat bezoekers uitgeven."),
            ("Wat is het verschil tussen sessies en gebruikers bij de conversieratio?", "Een sessie is één bezoek, een gebruiker is een persoon die meerdere bezoeken kan hebben. Per gebruiker is de conversieratio iets hoger. Kies één definitie en blijf daarbij."),
            ("Hoe bereken je de conversieratio in GA4?", "Ga uit van actieve gebruikers en van het aantal personen dat de sleutelgebeurtenis ‘purchase’ heeft uitgevoerd. Deel het aantal kopers door het aantal actieve gebruikers. Maak daarnaast bij Verkennen een funnelverkenning van eerste bezoek, categoriepagina, productpagina, toevoegen aan winkelwagen, afrekenen starten en aankoop. Zo zie je ook waar bezoekers afhaken."),
            ("Waarom bereken je de conversieratio per apparaat?", "Omdat het totaal verschillen verbergt. Mobiel converteert doorgaans lager dan desktop, terwijl het vaak het grootste deel van het verkeer is. Per apparaat zie je waar de meeste winst zit."),
        ],
    },
    "goede-conversieratio-webshop": {
        "title": "Wat is een goede conversieratio voor een webshop?",
        "date": "2026-10-23",
        "updated": "2026-12-28",
        "dek": "Er is geen vast getal waarmee je jezelf kunt vergelijken, ook niet binnen je eigen branche. Zo lees je benchmarks, en waarom luisteren naar je klanten en sturen op omzet per bezoeker meer oplevert dan het najagen van een gemiddelde.",
        "body": [
            "Gemiddeld koopt wereldwijd zo\u2019n 1,4% van de bezoekers (Statista, zoals Shopify het aanhaalt). IRP Commerce meet voor Britse en Ierse shops 1,83% (oktober 2026). Zo\u2019n gemiddelde zegt weinig over jouw shop, en hieronder lees je waarom.",
            "Ben je op zoek naar één vast getal om jezelf mee te vergelijken? Dat gaat eigenlijk niet, ook niet als je jezelf vergelijkt met de benchmark binnen dezelfde branche. Een Mercedes-dealer verkoopt ook minder auto\u2019s dan de Skoda-dealer, ook al verkopen ze allebei een auto. Een goede conversieratio is er wel één die je hebt vastgesteld en waar je naartoe werkt om die te verbeteren, zonder dat je omzet hiervoor in het geding komt. Want let wel: als jij jouw producten in de uitverkoop zet, dan gaat je conversieratio weliswaar omhoog, maar onderaan de streep zou je zomaar minder geld over kunnen houden.",
            "## Wat is conversieratio?",
            "De conversieratio is het aantal bestellingen op jouw shop gedeeld door het aantal bezoeken (sessies) op jouw site, uitgedrukt in een percentage. Conversieratio, conversiepercentage en conversierate zijn dezelfde meting. Volgens cijfers die zijn gepubliceerd door Statista ligt dit gemiddeld rond de 1,4% van de wereldwijde bezoeken die uiteindelijk een bestelling plaatsen (eerste kwartaal van 2026, zoals Shopify dit aanhaalt). Hoe je het uitrekent, ook per apparaat, lees je in <a href='/insights/conversieratio-berekenen/'>Conversieratio berekenen</a>.",
            uitleg("In cijfers", [("1,4%", "van de wereldwijde bezoeken eindigt in een bestelling (Statista, eerste kwartaal 2026, zoals Shopify het aanhaalt)."), ("Geen norm", "Zo’n gemiddelde zegt niet of jouw shop goed of slecht presteert. Een zak hondenvoer verkoopt anders dan een cruise.")]),
            "## Gemiddelde conversieratio per branche: wat zeggen benchmarks?",
            "Het is belangrijk om altijd te onthouden dat, ook al zijn er industriestandaarden en benchmarks voor een conversieratio, dit nog niets zegt over of jouw webshop een goede of een slechte webshop is. Veel van de conversieratio van jouw shop is afhankelijk van externe factoren: hoe vaak jouw producten gemiddeld worden gekocht, hoeveel terugkerende klanten je hebt, hoe lang iemand nodig heeft om te besluiten om iets te kopen, of is jouw product iets waar je normaal gesproken direct binnen één sessie over kunt besluiten? Komt jouw verkeer direct via een Google-zoekopdracht (hoge intentie, want ze zijn actief aan het zoeken naar wat jij verkoopt) of via bijvoorbeeld social media (lage intentie, want ze zijn simpelweg wat aan het browsen online)?",
            "Hoe ver de gemiddelden per branche uit elkaar liggen, zie je hieronder.",
            "<div class='tbl'><table><caption>Gemiddelde conversieratio per branche, wereldwijd (juni)</caption><tbody><tr><th scope='row'>Voeding en drinken</th><td>4,58%</td></tr><tr><th scope='row'>Beauty en persoonlijke verzorging</th><td>5,32%</td></tr><tr><th scope='row'>Huisdierverzorging en dierenartsdiensten</th><td>5,7%</td></tr><tr><th scope='row'>Mode, accessoires en kleding</th><td>2,77%</td></tr><tr><th scope='row'>Wonen en meubels</th><td>1,29%</td></tr><tr><th scope='row'>Consumentenproducten</th><td>1,76%</td></tr><tr><th scope='row'>Luxe en juwelen</th><td>0,63%</td></tr></tbody></table><p class='src'>Bron: <a href='https://www.shopify.com/blog/ecommerce-conversion-rate' target='_blank' rel='noopener'>Shopify</a>, op basis van Dynamic Yield. Het jaartal van de juni-cijfers staat niet op de pagina en het zijn wereldwijde gemiddelden, geen Nederlandse cijfers.</p></div>",
            "Die cijfers zijn wereldwijd en komen uit één bron. Een tweede bron geeft een heel ander beeld: <a href='https://www.irpcommerce.com/en/gb/ecommercemarketdata.aspx' target='_blank' rel='noopener'>IRP Commerce</a> meet de conversieratio (transacties gedeeld door sessies) op basis van de handelsdata van webshops in het Verenigd Koninkrijk en Ierland. In oktober 2026 kwam het gemiddelde daar uit op 1,83%, tegen 1,63% een jaar eerder. Per branche liep het uiteen van 5,78% (hobby en creatief) en 2,43% (gezondheid en welzijn) tot 1,18% (speelgoed en verzamelobjecten). Let op: dit zijn Britse en Ierse webshops die bij IRP zijn aangesloten, dus geen representatieve meting van de Nederlandse markt. Dat twee bronnen zo ver uit elkaar liggen, laat zien waarom één vast getal weinig zegt.",
            "## Waarom het gemiddelde per apparaat verschilt",
            "Het gemiddelde verschilt vooral omdat mensen die op mobiel op jouw website terechtkomen meer in een browsestadium zitten dan in een echt koopstadium. Via mobiel kan het prima zo zijn dat ze via social mediakanalen op jouw website terechtgekomen zijn en dus even snel een kijkje komen nemen om vervolgens weer verder te scrollen op Facebook, Instagram of TikTok. Doorgaans is het verkeer op mobiel minder uit op het doen van een aankoop dan het verkeer dat via desktop binnenkomt. Hoe je dit per apparaat uitrekent, lees je in <a href='/insights/conversieratio-berekenen/'>Conversieratio berekenen</a>.",
            "## Kassaconversieratio: waar haken kopers af?",
            "<strong>Kassaconversieratio = (aantal voltooide bestellingen \u00f7 aantal gestarte checkouts) \u00d7 100</strong>",
            "Wat veel webshopeigenaren wel eens kan verbazen is hoeveel mensen iets in de winkelmand stoppen, vervolgens doorklikken naar afrekenen en op dat moment toch nog afhaken. Het best gepubliceerde cijfer is denk ik dat van het <a href='https://baymard.com/blog/cart-abandonment-rate' rel='noopener'>Baymard Institute</a>, dat 50 studies hiernaar heeft onderzocht en daarvan het gemiddelde heeft genomen. Daaruit blijkt dat ongeveer 7 van de 10 winkelmandjes worden verlaten en dus niet worden afgerekend. Dit zijn mensen die toch een soort koopintentie hadden. Zij hebben jouw pagina\u2019s bezocht, een product uitgekozen, toegevoegd en onderweg naar de kassa met het product in de handen toch weer teruggelegd en zijn zonder af te rekenen naar buiten gelopen. Hier zijn veel verschillende redenen voor, die ook door Baymard zijn gepubliceerd: ik was gewoon aan het browsen (42%), onverwachte bijkomende kosten (40%), trage levertijd (20%) enzovoort.",
            "De add-to-cart telt echter nog niet mee. Onderdeel van de kassaconversieratio is het daadwerkelijk bezoeken van de checkoutpagina, de plek waar klanten alleen nog maar wat gegevens in hoeven te voeren en dus kunnen betalen. Hoeveel mensen op de checkoutpagina nog afhaken verschilt per bron en per shop. Meetgegevens van Shopify-shops (onder andere Littledata) laten een mediaan zien waarbij ongeveer de helft van de gestarte checkouts niet wordt afgerond. De beste shops verliezen er ongeveer een derde. Ook dit heeft weer zo zijn redenen. Wellicht klikte iemand alleen maar even door om te kijken of er geen bijkomende kosten zouden zijn. Misschien moet er voor jouw site eerst een account aangemaakt worden en voegt dit frictie toe. Misschien worden velden zoals de straat en woonplaats niet automatisch ingevuld op basis van het huisnummer en de postcode en moeten er dus veel velden ingevuld worden, of bevindt er zich op jouw checkoutpagina een groot invulveld voor een couponcode. Jouw (bijna-)klant kan dan besluiten om even op internet te surfen naar een code en vervolgens niet meer terug te komen. Het kan van alles zijn. Misschien wordt hun favoriete betaalmethode niet aangeboden.",
            "Het is normaal dat websitebezoekers hier afhaken, maar je wilt dit zo veel mogelijk minimaliseren. Dit zijn juist de mensen die wel geïnteresseerd zijn in jouw artikel, maar door een frictiepunt of andere factoren ervoor kiezen toch niet te kopen.",
            "Bronnen: <a href='https://baymard.com/blog/cart-abandonment-rate' rel='noopener'>Baymard Institute</a>, <a href='https://www.nudgify.com/increase-conversion-rate-shopify/' rel='noopener'>Littledata-cijfers via Nudgify</a> en <a href='https://topgrowthmarketing.com/dtc-ecommerce-benchmarks/checkout-abandonment-rate/' rel='noopener'>Top Growth Marketing</a>.",
            "## Een cruise en een zak hondenvoer",
            "Stel je bijvoorbeeld voor dat je vakanties of cruises verkoopt. Hoe vaak boek jij direct een cruise nadat je die voor het eerst online gezien hebt? Het antwoord is waarschijnlijk nooit. Je moet er even over nadenken, geld sparen voor de reis, overleggen met je werkgever over je vakantiedagen, de reis bespreken met je partner, enzovoort.",
            "Voor een zak hondenvoer is dit scenario heel anders. Waarschijnlijk heb je een bepaald hondenvoermerk dat je altijd koopt, misschien wel een vaste onlinewinkel waarvan je weet dat de levering snel is. Het is een artikel dat je nodig hebt en het liefst zo snel mogelijk, de prijs is laag, en je ging pas op zoek naar een nieuwe zak op het moment dat het je opviel dat de zak die je al in huis hebt bijna op was. Het scenario is heel anders: het is eerder een taakje om even snel af te vinken dan iets waar je nog een nachtje over moet slapen.",
            "## Twee voorbeelden uit de praktijk",
            "Hetzelfde zie ik bij twee shops waar ik aan werk of heb gewerkt. Bidet.nl verkoopt duurdere producten, waarbij ook nog een installatiecomponent een rol speelt en misschien nog een onzekerheidsfactor: is dit wel iets waar iemand in wil investeren? Iemand die aan het oriënteren is voor een douche-wc bij hem thuis kent mogelijk het concept, maar heeft nog niet eerder een douche-wc uitgeprobeerd. Ook weten zij niet zeker welk model het beste bij hun wensen past, want vanaf de buitenkant lijken het bijna allemaal dezelfde wc\u2019s. En welke is nou de beste voor het geld dat ik wil uitgeven? En hoe zit het met de installatie? Kan dit wel bij mij thuis geplaatst worden? Moet ik mijn hele muur openbreken? Ik zit eigenlijk niet te wachten op een hele verbouwing\u2026 Vindt mijn partner het ook goed dat ik zoveel geld uitgeef aan een wc, terwijl ik ook een normale wc kan kopen bij de Hornbach voor een paar honderd euro in plaats van een paar duizend euro voor een douche-wc? Allemaal heel redelijke vragen waardoor iemand er even over moet nadenken en zelden in de eerste oriëntatiesessie zal kopen. Hier gaan vaak meerdere bezoeken en contactmomenten met Bidet.nl overheen.",
            "Maar neem bijvoorbeeld een webshop voor dierenvoeding die veel hondenvoer en kattenvoer verkoopt. Dat is heel anders, en de conversieratio ligt daar een stuk hoger.",
            "Kortom: de gemiddelde orderwaarde van jouw producten en ook externe factoren spelen een grote rol bij jouw uiteindelijke conversieratio.",
            "<figure class='fig cartoon'><img src='/assets/img/cartoons/keeping-up-joneses.webp' alt='Cartoon: een buurman met zonnebril en sigaar staat voor zijn huis en auto met de tekst -40% off everything en zegt: I have a 3.2% conversion rate, how about you? De onderzoeker met bril, met een bordje 2.2% in de tuin, antwoordt: Nice, what is your margin?' width='1200' height='760' loading='lazy'><figcaption>Keeping up with the Joneses: een hogere conversieratio zegt niets over je marge. Stuur ook op omzet per bezoeker, orderwaarde en winst per bezoeker.</figcaption></figure>",
            "## Kijk naar omzet per bezoeker",
            "Conversieratio vertelt maar de helft van het verhaal. Omzet per bezoeker combineert conversie met orderwaarde: conversieratio maal gemiddelde orderwaarde. Bij een van onze tests steeg de conversie aanzienlijk terwijl de gemiddelde orderwaarde daalde. Pas omzet per bezoeker liet zien dat de aanpassing per saldo winst opleverde.",
            "## Zo verbeter je je conversieratio",
            "Je verbetert je conversieratio door het voor jouw klanten zo makkelijk mogelijk te maken om een besluit te kunnen nemen om het te kopen. Om dit te doen is het van groot belang dat je goed luistert naar jouw klanten. Dit kan door met ze te spreken, door de vragen die je binnenkrijgt in de chatsupport te analyseren, de e-mails die je binnenkrijgt, vragen die je ontvangt via de telefoon, reviews, wellicht online via externe bronnen zoals Reddit, YouTube en social media-kanalen. Dit zijn allemaal manieren om erachter te komen wat de motivatie is voor jouw klanten om jouw producten te kopen, te bepalen wat voor informatie ze nodig hebben om een besluit te kunnen maken en geruststellingen aan te bieden die de grootste twijfels van de klant voorkomen.",
            "Laten we zeggen dat je potten verf verkoopt (als dat maar goed gaat met de pakketdienst). Dan zullen jouw klanten mogelijk via de mail of chatsupport vragen om een sample, zodat ze een betere indruk krijgen van de kleur in hun kamer. Wordt dit nog niet aangeboden op de site, denk daar dan eens over na, of bied een staaltje aan dat je goedkoop kunt versturen. Misschien uiten de klanten twijfels over de dekking van de verf en vinden zij het lastig te bepalen hoeveel verf ze moeten kopen. Zorg dan dat dit in de website met een handig tooltje of simpel rekensommetje goed naar voren komt op de plek waar klanten hierover moeten beslissen, waarschijnlijk op de productpagina. Misschien zijn ze bang dat ze te veel kopen en dat ze dus achteraf met een ongeopende pot verf blijven zitten. Wellicht kun je er dan over nadenken om op de site te vermelden dat ongebruikte artikelen op eigen retourkosten ook buiten de retourtermijn geretourneerd mogen worden. Het kan echt van alles zijn, dit zijn slechts wat voorbeelden. De basis is luisteren naar je klanten en bepalen wat er in hen omgaat bij het plaatsen van een bestelling op jouw shop, en vervolgens hierop anticiperen door jouw site aan te passen.",
            "Een goede test die je meteen kunt uitvoeren: plaats jezelf in de schoenen van jouw typische klant en gedraag je als een leek die jouw shop en jouw producten helemaal niet kent. Probeer nu eens, met je meest kritische blik, het product te kopen dat past bij jouw typische klant. Kun je dit product makkelijk vinden? Kun je de informatie die je nodig hebt voor het maken van een besluit makkelijk vinden tijdens de klantreis? Ben je zelf overtuigd van de betrouwbaarheid van je shop en de kwaliteit van je eigen producten? Kun je het product makkelijk en grotendeels zorgeloos online bestellen?",
            "## Er bestaat geen goede conversieratio",
            "Het is wel belangrijk om dit getal te kennen en te proberen om het te monitoren en te verbeteren, door onderzoek te doen naar jouw klanten, het soort verkeer dat je binnenhaalt, en de afwegingen, twijfels en motivaties van jouw klanten te leren kennen, en met die inzichten jouw website te verbeteren.",
            "Zo werken wij ook. Bij Petite Zara steeg de conversie in korte tijd met ruim 50%. Bij Bidet.nl verbeteren we de shop sinds 2022 doorlopend op basis van onderzoek naar reviews, chatberichten en data, en de omzet staat in 2026 al op 11\u00d7 het niveau van 2022. Lees hoe dat ging in de cases van <a href='/cases/petite-zara/'>Petite Zara</a> en <a href='/cases/bidet/'>Bidet.nl</a>. Meer over de eerste stap lees je in <a href='/insights/meer-conversie-webshop/'>Meer conversie op je webshop: waar begin je?</a> en <a href='/insights/conversie-optimalisatie-audit/'>Wat zit er in een conversie-optimalisatie audit?</a>.",
        ],
        "steps": [],
        "tool": "uplift",
        "faq": [
            ("Wat is een goede conversieratio voor een webshop?", "Er is geen vast getal. Wereldwijd ligt het gemiddelde rond de 1,4%, en per branche loopt het uiteen van ongeveer 0,6% tot 5,7%. Een goede conversieratio is er één die je zelf hebt vastgesteld en waar je naartoe werkt, zonder dat je omzet daarvoor in het geding komt."),
            ("Wat is de kassaconversieratio?", "De kassaconversieratio is het aantal voltooide bestellingen gedeeld door het aantal gestarte checkouts, maal 100. Het laat zien hoeveel mensen die al naar de kassa zijn gegaan ook daadwerkelijk afrekenen. Volgens het Baymard Institute wordt gemiddeld ongeveer 7 van de 10 winkelmandjes verlaten."),
            ("Wat is een gemiddeld conversiepercentage voor een webshop in Nederland?", "Een Nederlands gemiddelde gebruiken wij niet, omdat het sterk per branche en per apparaat verschilt. Wereldwijd ligt het gemiddelde rond de 1,4% (Statista, zoals Shopify het aanhaalt). Zo’n gemiddelde zegt niet of jouw shop goed presteert: stuur liever op omzet per bezoeker en op verbetering ten opzichte van je eigen cijfers."),
            ("Wat is het verschil tussen conversieratio en conversiepercentage?", "Dat is geen verschil. Het zijn namen voor dezelfde meting: het percentage bezoekers dat een bestelling plaatst. Ook conversierate wordt gebruikt."),
            ("Hoe bereken je de conversieratio van een webshop?", "Deel het aantal bestellingen door het aantal bezoeken (sessies) in dezelfde periode en vermenigvuldig met 100. Bij 10.000 bezoeken en 200 bestellingen is de conversieratio 2%."),
            ("Waarom heeft de ene webshop een hogere conversieratio dan de andere?", "Dat hangt af van externe factoren: hoe vaak jouw producten worden gekocht, hoeveel terugkerende klanten je hebt, hoe lang iemand over een besluit doet en of je verkeer uit zoekopdrachten of uit social media komt."),
            ("Wat is omzet per bezoeker?", "De omzet gedeeld door het aantal bezoekers. Het combineert conversieratio en gemiddelde orderwaarde, en is daarom de betere meetwaarde om een aanpassing op te beoordelen."),
            ("Hoe verbeter je je conversieratio?", "Door het jouw klanten zo makkelijk mogelijk te maken om te besluiten te kopen. Luister daarvoor naar je klanten: gesprekken, chatvragen, e-mails, reviews en externe bronnen zoals Reddit en YouTube laten zien wat hen tegenhoudt."),
        ],
    },
    "testen-met-weinig-verkeer": {
        "title": "Te weinig verkeer om te testen? Dit doen we dan wel",
        "date": "2026-12-14",
        "publish": "2026-12-14",
        "dek": "Onder de 500 bestellingen per maand heeft testen weinig zin, maar niets doen ook niet. Zo ga je te werk met onderzoek, prioriteren, grote wijzigingen en een logboek, en wat een voor- en nameting wel en niet zegt.",
        "body": [
            "## Een lastige positie onder de 500 bestellingen per maand",
            "Kleinere webshops die zich ongeveer onder de grens van 500 bestellingen per maand bevinden, zitten helaas in een lastige positie. Je zou ook in dit geval graag willen testen, maar met minder dan 500 bestellingen heb je simpelweg niet het volume om aan het einde van een testperiode echt te kunnen bewijzen dat iets een winnaar was. Een test die maar een klein omzetverschil zou maken, duurt maanden of zelfs een groot gedeelte van een jaar om echt gedegen bewijs te leveren dat iets wel of niet werkt.",
            "Voor testen gebruiken we graag de Bayesiaanse methode. Die geeft in wezen aan hoe groot de kans is dat de variant beter is dan de controleversie.",
            "Zo was ik laatst met het team van <a href='/cases/bidet/'>Bidet.nl</a> in gesprek, waarin een grote wijziging die we hadden bedacht werd gepresenteerd: een wijziging in de PLP die wat risico met zich mee zou brengen, omdat we de PLP-overzichten zouden wijzigen van een grid view naar een list view. De site doet het goed en heeft, voor de AOV die deze shop draait, een relatief hoog conversiepercentage, maar helaas simpelweg niet het volume om te testen en in zo’n test echt te bewijzen dat een variant beter is dan de controleversie.",
            "Alle resultaten die uit zo’n test zouden komen, zouden niet representatief zijn voor de werkelijkheid. Eén of twee grote orders in de controleversie kunnen deze tot grote winnaar maken, en vice versa. Het zou de hypothese niet écht kunnen bewijzen.",
            "Met welk volume kun je welk soort wijziging meten? Gebruik de tool hieronder om te zien of jouw shop klaar is voor een testtraject of niet.",
            "<div class=\"tool\" id=\"mq-tool\"><h4>Tool: wat past bij jouw aantal bestellingen?</h4><p class=\"tdesc\">Vul het aantal bestellingen per maand in (op de pagina’s of in het deel van de shop dat je test) en lees ons eerlijke advies. Het is een indicatie, geen exacte berekening.</p>\n<label for=\"mq-orders\">Bestellingen per maand</label><input type=\"number\" id=\"mq-orders\" min=\"1\" value=\"200\">\n<div class=\"tool-out\" id=\"mq-out\" aria-live=\"polite\"></div></div>",
            "## Wanneer het met een paar honderd bestellingen wel kan",
            "Het is goed om te benadrukken dat hele grote wijzigingen bij een paar honderd bestellingen per maand wel mogelijk zouden kunnen zijn. Dan heb je het over:",
            "<ul><li>Site-brede tests.</li><li>Productlanceringen die inspelen op de wensen van de klant en het gedrag kunnen veranderen.</li><li>Grote winkelwagen- en checkouttests.</li><li>Site-brede PDP-tests, op alle productpagina’s tegelijk.</li></ul>",
            "## Wanneer een A/B-test wél past",
            "Het uitvoeren van A/B-tests is pas echt realistisch vanaf zo’n 500 bestellingen per maand. Vanaf dat niveau kun je grote wijzigingen aan de site meten en achterhalen wat voor effect deze grote, en misschien wel risicovolle wijzigingen met zich meebrengen. Dit betekent dus niet een knopkleurtje wijzigen of een stukje tekst aanpassen. Het zijn grotere layoutwijzigingen waarvan je in je hypothese denkt dat die beter passen bij wat jouw klanten nodig hebben.",
            "Hieraan ten grondslag moet ALTIJD onderzoek liggen. Simpele best-practicetrucjes, kleurwijzigingen van knopjes en kleine layoutverbeteringen met meer of minder witruimte zijn niet goed te meten en hebben een kleinere kans van slagen. Je wilt zoveel mogelijk onderzoek doen naar jouw klanten, zodat je een gerichtere aanpak hebt en beter begrijpt wat voor overwegingen, emotionele fases, twijfels en motivaties jouw klanten hebben. Zo kun je daarop inspelen bij jouw grote test.",
            "## Hoe lang duurt een test en wat meet je?",
            "Vanaf zo’n 500 bestellingen per maand kun je ongeveer betrouwbaar meten wat voor effect wijzigingen hebben op je conversieratio, je omzet en je gemiddelde orderwaarde. Een test duurt dan ongeveer 4, 6 of 8 weken voordat er echt een betrouwbaar resultaat uit komt. De doorlooptijd hangt af van de grootte van de wijziging en het geschatte effect.",
            uitleg("In cijfers", [("500", "bestellingen per maand: vanaf dit volume worden A/B-tests realistisch."), ("4, 6 of 8 weken", "duurt een test dan voor een betrouwbaar resultaat."), ("Onder 500", "onderzoek, grotere wijzigingen en een logboek in plaats van tests.")], "De doorlooptijd hangt af van de grootte van de wijziging en het geschatte effect."),
            "Meestal meet je als hoofdmetric de RPV, ofwel omzet per websitebezoeker. De conversieratio en de gemiddelde orderwaarde (AOV) zijn hierbij vooral ondersteunende metrics. Voor sites met relatief weinig verkeer is het goed om ook de juiste ondersteunende metrics te monitoren, zodat je een beter idee hebt wat er precies op je site gebeurt tijdens een test. Het doel is immers om van zo’n test zoveel mogelijk te leren van het gedrag van de websitebezoekers, niet alleen een winnaar te zoeken.",
            "Het slechtste wat je kan overkomen is een inconclusieve test. Dat betekent dat een test geen duidelijk positief, maar ook geen duidelijk negatief resultaat heeft op je gekozen hoofdmetric (waarschijnlijk omzet per websitebezoeker). Dit is vaak het resultaat van een te kleine en simpele test met weinig impact op het gedrag van websitebezoekers.",
            "Test je op een collectiepagina (PLP)? Dan kun je als ondersteunende metric bijvoorbeeld meten hoeveel mensen vanaf dit productoverzicht doorklikken naar een productdetailpagina (PDP). Ook de add-to-cart en het aantal keren dat je checkoutpagina is bereikt zijn goede ondersteunende metrics. Het kan van alles zijn. Probeer van tevoren de doorlooptijd van een test te bepalen en houd je daaraan. Bepaal ook welke meetwaarden je mogelijk gaat beïnvloeden en meet die vanaf het begin van de test, zodat je een completer beeld krijgt van het gedrag van je websitebezoekers in de controle- en in de variantversie. Zo kun je bij het analyseren van de test betere learnings opdoen na het afsluiten.",
            "## Wat doe je dan?",
            "<strong>1. Begin altijd met onderzoek naar je klanten.</strong> In dit geval komt het onderzoek naar de klanten van een shop ALTIJD als eerst. Je kunt een shop NOOIT echt goed optimaliseren als je eigenlijk niets weet over de klanten en bezoekers die een webshop heeft.",
            "<ul><li>Gebruik een <a href='/insights/koopmotieven-survey-webshop/'>koopmotieven-survey</a> direct na de checkout om enkele vragen te stellen aan klanten.</li><li>Analyseer de reviews die je hebt, om te ontdekken wat jouw klanten in het bijzonder waarderen of juist tegenstaat.</li><li>Analyseer chatvragen, om te kijken welke vragen jouw klanten vooral stellen wanneer ze je shop bezoeken.</li><li>Gebruik user-testing: geef mensen in je omgeving een opdracht die ze op je website moeten uitvoeren, bijvoorbeeld: je bent ouder van een dochter van 4 en bent op zoek naar een leuke outfit om mee te nemen op zomervakantie naar Griekenland. Observeer en film hoe ze de site gebruiken en laat ze eventueel hardop uitspreken wat ze op dat moment denken. Vijf personen zijn al voldoende.</li></ul>",
            "<small>Bron voor vijf deelnemers: <a href='https://www.nngroup.com/articles/how-many-test-users/' rel='noopener nofollow'>Nielsen Norman Group</a>. Dit geldt voor kwalitatief onderzoek, waarin je problemen opspoort. Het is geen statistisch bewijs.</small>",
            "<strong>2. Bepaal welke thema’s er spelen, en rangschik ze.</strong> Bepaal na dit eerste onderzoek welke thema’s er vooral spelen in de webshop. Staan de hoge verzendkosten potentiële klanten tegen? Zijn je producten wat aan de dure kant? Is er een gebrek aan vertrouwen in de shop? Mis je informatie over de producten of diensten, waardoor klanten tijdens het bezoek aan de website niet goed kunnen bepalen of het de oplossing voor hen is? Het kan van alles zijn. Rangschik het. We hebben hiervoor onderaan deze pagina een kleine mini-tool gemaakt die je helpt om te prioriteren. Je kunt hem ook downloaden als Excel- of Google Sheets-bestand.",
            "<strong>3. Kies grotere wijzigingen en monitor ze.</strong> Voor kleinere shops heeft het weinig zin om kleine gebruiksvriendelijkheidsverbeteringen door te voeren, zeker als die maar weinig ondersteuning hebben vanuit het onderzoek naar je klanten. Je bent daarom op zoek naar grotere wijzigingen waarop je wellicht een klein experiment kunt draaien en waarvan je in ieder geval kunt monitoren of ze indicatief een positieve impact hebben of niet, bijvoorbeeld met een chance to beat van 80%. Dit betekent in wezen dat je na zo’n test ongeveer 1 op de 5 keer mogelijk een neutrale of een negatieve wijziging implementeert.",
            "Behandel alleen de thema’s die uit het onderzoek naar voren zijn gekomen. Die komen van je klanten, dus je weet dat dit mogelijke pijnpunten zijn voor jouw klanten. Daarnaast kun je onmogelijk weten of het net iets verkleinen van een witruimte op een site, een net iets andere hero-foto of een ander kleurknopje beter heeft gewerkt of niet. In een A/B-test heb je al behoorlijke volumes nodig om dit echt goed te meten. In een voor- en na-analyse wil je daarom grote wijzigingen doorvoeren, zodat je een mogelijke impact kunt ontdekken.",
            "<strong>4. Houd een logboek bij.</strong> Houd je resultaten bij en voeg waar mogelijk annotaties toe, of houd een logboek bij van de wijzigingen die zijn doorgevoerd op de site. Vallen de resultaten na bijvoorbeeld 13 september plotseling tegen en kun je niet meer herleiden wat er mogelijk is gewijzigd aan de site, dan kun je jezelf wel voor je kop slaan. Hetzelfde geldt voor een positief resultaat. Zie je in je tijdlijn een steeds stijgende lijn, dan wil je graag weten wanneer je welke wijzigingen hebt gemaakt, omdat dit positieve resultaat mogelijk direct te herleiden is naar een wijziging die je hebt uitgevoerd. Dan weet je dat je op de goede weg bent en kun je soortgelijke wijzigingen uitvoeren rondom dat thema, omdat je weet dat dit aanslaat bij jouw klanten. In het Excel-bestand hieronder zit hiervoor een tabblad Logboek.",
            "## Een A/B-test is geen garantie",
            "Heb je minder dan 500 bestellingen per maand? Geen zorgen: dan kun je nog steeds leren en verbeteringen doorvoeren op je site. Een A/B-test is slechts een onderzoeksmethode die kan helpen een hypothese te bewijzen. Niets meer en niets minder. Ook een winnende A/B-test is overigens geen garantie voor succes.",
            "De markt, je producten, je eigen aanbod en services, de seizoenen, je marketingkanalen en bronnen van je websiteverkeer, je merkimago enzovoort zijn allemaal externe factoren die invloed kunnen hebben op je testresultaat. Veranderen die factoren ná een test nog eens, dan kan dat weer invloed hebben op je resultaten, en misschien is de winnaar van vorig jaar helemaal geen winnaar meer. A/B-tests zijn dus niet zo waterdicht als sommige bedrijven je willen doen geloven: het is een onderzoeksmethode die helpt begrijpen wat invloed heeft op je websiteverkeer.",
            "Dat je geen A/B-tests kunt uitvoeren omdat je minder verkeer hebt, betekent niet dat je niets meer kunt leren en geen verbeteringen kunt doorvoeren. Het betekent slechts dat het onderzoek naar je websitebezoekers de allerbelangrijkste factor wordt voor het bedenken en uitvoeren van verbeteringen. Er zijn tal van manieren om zo goed mogelijk te begrijpen wat je klanten van je vinden, wat ze nodig hebben, wat hun motivaties zijn, hoe en waarom ze op je website terecht zijn gekomen, en misschien zelfs of ze je eerst vergelijken met de concurrentie voordat ze bij jou kopen en wat dan de doorslag gaf. Lees meer over de methoden op de pagina <a href='/onderzoek/'>Hoe wij onderzoek doen</a>.",
            "## Voorbeeld: Bidet.nl zonder A/B-tests",
            "Eén van de klanten waar ik voor werk is Bidet.nl. Hier voeren wij geen tests uit, omdat er simpelweg te weinig conversies zijn en het daardoor heel moeilijk is om te meten wat voor impact wijzigingen hebben op hun omzet. Wel doen we onderzoeksgedreven werk, waarbij we al jaren goed proberen te luisteren naar de markt. De medewerkers in de showroom onthouden de veelgestelde vragen, de twijfels en de motivaties, en we kijken naar reviews, koopmotieven en nog veel meer. We monitoren ook de e-mails, de telefoontjes, de showroombezoeken en de vragen bij de chatsupport. Zo krijgen we een compleet beeld.",
            "Op deze manier hebben we over de jaren goed in kaart kunnen brengen wie de websitebezoekers eigenlijk zijn, en kunnen we op basis daarvan goed inschatten welke wijzigingen en verbeteringen echt van invloed zijn op een positieve ervaring op de website. Het resultaat: sinds de start van de samenwerking in 2022 is de omzet gegroeid tot ongeveer 11 keer zoveel (tot en met 13 december 2026). Let op: ook een groeiende markt en een breder assortiment spelen daarbij mee, dus dit is geen bewijs voor één wijziging. Het laat wel zien dat structureel luisteren naar klanten ook zonder A/B-tests werkt. Bekijk de <a href='/cases/bidet/'>case Bidet.nl</a>.",
            "## Een voor- en nameting is geen test",
            "Een voor- en nameting van een wijziging is niet hetzelfde als een test. Dit is belangrijk. Webshops zijn onderhevig aan wisselende seizoenen, marketingcampagnes die verschillende samenstellingen van verkeer naar de site sturen, kortingscampagnes, mailingcampagnes enzovoort. Een voor- en nameting is niets meer dan een indicatie dat je wijziging (die je, als het goed is, hebt genoteerd in een logboek of als annotatie) een mogelijk positief, geen of een negatief resultaat heeft opgeleverd.",
            "## Richting 500 bestellingen: begin met A/B-testen",
            "Richting 500 bestellingen per maand moedigen wij elke shop aan om te beginnen met het uitvoeren van A/B-tests. Om effecten te meten beperk je je bij dit soort aantallen bij voorkeur niet alleen tot daadwerkelijke conversies en omzetcijfers, maar kun je je ook richten op zogeheten microconversies, zoals het aantal add-to-carts, het aantal mensen dat de checkout bereikt en het aantal mensen dat cross-sellproducten toevoegt aan de winkelmand. Het kan van alles zijn. Hoeveel verkeer je precies nodig hebt, lees je in <a href='/insights/hoeveel-verkeer-om-te-testen/'>Hoeveel verkeer heb je nodig om te testen?</a>",
            "Het doel van het meten van microconversies, naast het aantal bestellingen, is om de klantreis, het gedrag van de klanten en de impact van je test zo goed mogelijk in kaart te brengen. Meet je alleen de omzet en het aantal bestellingen? Dan blijft het bijvoorbeeld gokken waarom de AOV zo gedaald is terwijl de conversies zijn gestegen. Zijn er minder cross-sellproducten besteld? Zijn er goedkopere producten verkocht? Daarnaast hebben microconversies vaak een veel hoger volume dan een daadwerkelijke conversie. Voor een add-to-cartmeting is dat, naar onze ervaring, vaak zo’n twee keer zoveel als bij een daadwerkelijke conversie.",
            "## Een eerlijk advies per volume",
            "Bij shops rond de 500 bestellingen testen we alleen de ideeën met veel impact, of waarvan wij denken dat ze een risico kunnen zijn voor de omzet. Vanwege de langere doorlooptijd kun je bij dit soort volumes realistisch maar een paar tests per kwartaal draaien. Het is dus belangrijk dat die het waard zijn en genoeg ondersteuning krijgen van verschillende onderzoeksbronnen voordat je eraan begint, zodat je een meetbaar effect creëert en de kans van slagen vergroot. Kleine wijzigingen waarvan je denkt dat je het effect niet kunt meten, maar waarvan je uit één of meerdere bronnen weet dat ze een positieve bijdrage kunnen hebben, voer je het beste gewoon door.",
            "Ook bij 500 bestellingen is het een grensgeval: alleen grote wijzigingen kunnen gemeten worden. Bij 1.000 bestellingen kun je het aantal tests wat opvoeren. Onder de 500 bestellingen kun je waarschijnlijk geen effect meten, maar kun je wel onderzoek doen naar je klanten en op basis daarvan je website verbeteren.",
            uitleg("Een eerlijk advies per volume", [("Onder 500", "Waarschijnlijk geen effect meetbaar. Wel onderzoek naar je klanten en daarmee je website verbeteren."), ("Rond 500", "Een grensgeval: alleen grote wijzigingen zijn meetbaar, een paar tests per kwartaal."), ("1.000", "bestellingen: het aantal tests kan wat omhoog.")]),
        ],
        "steps": [],
        "tool": "prioriteren",
        "faq": [
            ("Kan ik A/B-testen met minder dan 500 bestellingen per maand?", "Alleen met zeer grote wijzigingen, zoals site-brede tests, productlanceringen of grote winkelwagen- en checkouttests. Een test op een klein omzetverschil duurt maanden of zelfs een groot deel van een jaar. Gebruik de tool om te zien wat bij jouw aantal bestellingen past."),
            ("Is een voor- en nameting betrouwbaar?", "Het is een indicatie, geen bewijs. Seizoenen, marketingcampagnes, kortingen en mailings beïnvloeden je cijfers ook. Houd daarom een logboek bij van elke wijziging en voer vooral grote wijzigingen door, zodat een effect zichtbaar kan worden."),
            ("Wat is een chance to beat?", "Bij een Bayesiaanse analyse de kans dat de variant beter is dan de controleversie. Bij een chance to beat van 80% implementeer je ongeveer 1 op de 5 keer een neutrale of negatieve wijziging."),
            ("Waar begin ik als ik te weinig verkeer heb om te testen?", "Met onderzoek naar je klanten: een koopmotieven-survey, reviews, chatvragen en een korte user-test met vijf mensen. Rangschik daarna de thema’s die daaruit komen en pak de grootste, best onderbouwde aan."),
            ("Wat zijn microconversies en waarom meet je ze?", "Microconversies zijn stappen vóór de bestelling, zoals een add-to-cart, het bereiken van de checkout of het toevoegen van een cross-sellproduct. Ze komen vaker voor dan bestellingen (add-to-carts naar onze ervaring vaak ongeveer twee keer zo vaak), en ze laten zien waarom je omzet of AOV verandert."),
        ],
    },
    "checkout-optimaliseren-winkelwagen-afhakers": {
        "title": "Checkout optimaliseren: waarom haken bezoekers af in de winkelwagen?",
        "date": "2026-12-07",
        "dek": "Ongeveer 70% van de winkelwagens wordt verlaten, maar een groot deel daarvan is onvermijdelijk. Zo ontdek je wat jouw bezoekers tegenhoudt bij de kassa, en wat je ermee kunt testen.",
        "body": [
            "## Waarom haken bezoekers bij de kassa af?",
            "Het is een grote frustratie voor webshopeigenaren, met een hoop vraagtekens. Iemand komt op je webshop terecht, bekijkt meerdere producten, kiest er één uit, voegt het toe aan de winkelmand, staat op het punt af te rekenen en poef. Ze verlaten de website zonder te betalen. Waarom? Wat is er gebeurd? Is er dan toch een groot frictiepunt? Waren de verzendkosten onduidelijk? Het kan van alles zijn, het kan ook niks zijn: misschien waren de mensen nooit van plan om op dat moment echt te kopen.",
            "Wel is het een feit dat winkelwagen- en afrekenpagina\u2019s goede, hoogimpactvolle pagina\u2019s zijn om mee te beginnen met optimaliseren. Iedere websitebezoeker die daadwerkelijk iets wil kopen, moet tenslotte langs deze digitale kassa.",
            "## Hoeveel mensen haken af?",
            "Gemiddeld wordt ongeveer 70% van de online winkelwagens verlaten. Het <a href='https://baymard.com/blog/cart-abandonment-rate' rel='noopener nofollow'>Baymard Institute</a> komt op 70,22%, als gemiddelde van 50 studies, met een bereik van 55% tot 84%.",
            "Een groot deel daarvan is onvermijdelijk. Volgens hetzelfde onderzoek heeft 42% van de Amerikaanse online shoppers weleens een winkelwagen verlaten omdat ze alleen aan het rondkijken waren of nog niet klaar waren om te kopen. Dat is heel normaal: mensen moeten er even over nadenken, komen later in een nieuwe sessie terug en gaan dan pas over tot een aankoop. Vraag het jezelf eens: koop jij bij een webshop vaak in één keer, of gaan er meerdere bezoeken overheen voor je overstag gaat?",
            uitleg("In cijfers (Baymard)", [("70%", "van de online winkelwagens wordt verlaten, gemiddeld over 50 studies (bereik 55% tot 84%)."), ("42%", "van de Amerikaanse shoppers verliet weleens een winkelwagen omdat ze alleen rondkeken."), ("35%", "meer conversie is volgens Baymard gemiddeld mogelijk met een beter afrekenproces. Een gemiddelde voor grote sites, geen belofte.")]),
            "<figure class='fig cartoon'><img src='/assets/img/cartoons/afhaak-mand.webp' alt='Tweedelige cartoon: op maandag laat een klant haar winkelmand staan en roept de eigenaar dat ze weglopen, op woensdag komt ze terug en zegt dat ze er een nachtje over moest slapen' width='1200' height='760' loading='lazy'><figcaption>Veel bezoekers die afhaken, komen later in een nieuwe sessie gewoon terug.</figcaption></figure>",
            "## Waarom haken mensen af?",
            "Dit zijn de redenen die Amerikaanse shoppers noemen in het onderzoek van Baymard (meerdere antwoorden mogelijk, dus de percentages tellen op tot meer dan 100%):",
            "<ul><li>Extra kosten te hoog (verzending, belasting, toeslagen): 40%*</li><li>Levering te langzaam: 20%*</li><li>Geen vertrouwen om kaartgegevens achter te laten: 19%</li><li>Moest een account aanmaken: 18%</li><li>Te lang of ingewikkeld afrekenen: 17%</li><li>Fouten of een site die vastliep: 17%</li><li>Retourbeleid onvoldoende: 13%</li><li>Totaalbedrag niet vooraf te zien of te berekenen: 12%</li><li>Betaling geweigerd: 10%</li><li>Te weinig betaalmethoden: 9%</li></ul>",
            "<small>*Overgenomen uit <a href='https://www.envy-creative.com/articles/reduce-cart-abandonment-checkout' rel='noopener nofollow'>Envy Creative</a>, die Baymard citeert. Dit is een Amerikaans onderzoek, de verdeling in Nederland kan afwijken.</small>",
            "Anders dan bij rondkijken zijn veel van deze redenen op te lossen, vaak alleen met ontwerpwijzigingen. Baymard schat dat een gemiddelde grote webshop de conversie met ruim 35% kan verhogen met een beter afrekenproces. Dat is een gemiddelde voor grote sites en geen belofte voor jouw shop.",
            "## Wat kun je zelf controleren?",
            "<ul><li><strong>Totaalprijs en verzendkosten.</strong> Zijn die vroeg zichtbaar, vóór de laatste stap?</li><li><strong>Account.</strong> Kan iemand bestellen zonder een account aan te maken?</li><li><strong>Aantal velden.</strong> Baymard telt gemiddeld 23,48 formulierelementen in een Amerikaanse checkout, terwijl 12 tot 14 genoeg kan zijn.</li><li><strong>Vertrouwen en betaalmethoden.</strong> Zie je als bezoeker waarom je deze webshop kunt vertrouwen, en staat jouw betaalmethode erbij?</li><li><strong>Fouten.</strong> Werkt het formulier op mobiel zonder foutmeldingen?</li></ul>",
            "Weet je niet welke van deze op jouw shop speelt? Vraag het aan kopers: <a href='/insights/koopmotieven-survey-webshop/'>met twee vragen na de aankoop</a> hoor je waar ze over twijfelden. Kijk ook waar bezoekers stoppen in <a href='/insights/heatmaps-webshop-funnel-breakdown/'>een funnel breakdown met heatmaps</a>.",
            "## Wat we zagen in onze eigen tests",
            "Bij een webshop voor huisdierproducten testten we een geïsoleerde checkout, zonder afleidende elementen zoals het menu. In de test steeg de omzet per bezoeker met 13,9%. Dat is één shop en één test. Wat bij de ene webshop werkt, kan bij de andere schaden. Zie <a href='/insights/sticky-add-to-cart-test/'>dezelfde test bij twee webshops met een tegengestelde uitkomst</a>. Daarom testen we het eerst, en bekijk je <a href='/cases/ecodor/'>de uitslagen in de case</a>.",
            "## Reken je afhaakpercentage uit",
            "Gebruik de rekenhulp hieronder om te zien hoeveel van je winkelwagens in een bestelling eindigen, en wat een betere verhouding je kan opleveren.",
        ],
        "steps": [],
        "tool": "afhaak",
        "faq": [
            ("Wat is een normaal afhaakpercentage voor winkelwagens?", "Het Baymard Institute komt op gemiddeld ongeveer 70% (70,22%, gemiddelde van 50 studies, bereik 55% tot 84%). Definities verschillen per studie, dus vergelijk je eigen cijfer vooral met je eigen cijfers over tijd."),
            ("Hoe bereken je het afhaakpercentage van je winkelwagen?", "Deel het aantal bestellingen door het aantal winkelwagens (bijvoorbeeld sessies met een product in de winkelwagen) en trek dat percentage van 100% af. Heb je 1.000 winkelwagens en 300 bestellingen, dan haakt 70% af."),
            ("Waarom haken mensen af bij de checkout?", "De redenen die het vaakst worden genoemd zijn te hoge extra kosten, een te trage levering, geen vertrouwen in de webshop, een verplicht account en een te lange of ingewikkelde checkout. Ook veel bezoekers zijn alleen aan het rondkijken."),
            ("Moet ik elke afhaker terugwinnen?", "Nee. Volgens Baymard heeft 42% van de Amerikaanse online shoppers weleens een winkelwagen verlaten omdat ze alleen aan het rondkijken waren. Veel mensen komen later terug in een nieuwe sessie. Richt je op de afhakers met een oplosbare reden."),
            ("Waar begin ik met het optimaliseren van mijn checkout?", "Begin met onderzoek: kijk in je data waar bezoekers stoppen en vraag kopers waar ze over twijfelden. Test daarna wijzigingen met veel impact, zodat je weet of ze werken."),
        ],
    },
    "wat-kost-conversie-optimalisatie": {
        "title": "Wat kost conversie-optimalisatie voor een webshop?",
        "seo_title": "Wat kost conversie-optimalisatie? Vanaf €850 per maand",
        "seo_desc": "Wat kost een conversie-optimalisatiebureau? Gespecialiseerde bureaus starten in onze ervaring rond €1.500 per maand. Bij Boldframe vanaf €850, met open prijzen.",
        "date": "2026-12-07",
        "dek": "De kosten van conversie-optimalisatie hangen vooral af van je aantal bestellingen. In onze ervaring start een gespecialiseerd bureau vanaf zo\u2019n \u20ac1.500 per maand. Bij Boldframe begint het vanaf \u20ac850 per maand (CRO Kickstart, zonder A/B-tests). Een testprogramma start vanaf \u20ac1.250 per maand.",
        "body": [
            "## Wat kost conversie-optimalisatie?",
            "De kosten voor conversie-optimalisatie lopen behoorlijk uiteen en hangen af van een aantal factoren, namelijk hoeveel bestellingen je binnenkrijgt, het aantal bezoekers en meer. Laat je het doen door een goed gespecialiseerd bureau, dan start het in onze ervaring meestal vanaf zo\u2019n \u20ac1.500 tot \u20ac2.000 per maand. Andere partijen noemen hogere bedragen: <a href='https://searchlab.nl/kosten/wat-kost-conversie-optimalisatie' rel='noopener nofollow'>Searchlab</a> rekent voor CRO-bureaus op \u20ac2.500 tot \u20ac10.000+ per maand.",
            "Hiervoor wordt onderzoek uitgevoerd, worden hypotheses opgebouwd en wordt er ondersteund bij het maken van concrete doelen voor een website. Uiteraard worden er ook A/B-tests geprioriteerd, uitgevoerd, geanalyseerd, gedocumenteerd en opgeslagen als learning voor opvolgende tests.",
            "## Wat bepaalt de prijs?",
            "De prijs hangt af van het aantal tests dat uitgevoerd mag worden. Voor grotere shops, met laten we zeggen 1.000+ bestellingen per maand, kunnen er meerdere tests parallel lopen om te onderzoeken welke wijzigingen het gedrag van bezoekers be\u00efnvloeden. Ook kunnen er kleinere tests gedaan worden, omdat je de impact beter kunt meten.",
            "Heb je een kleinere shop (ongeveer 500 bestellingen per maand), dan moet je grote, risicovollere tests uitvoeren met veel impact. Anders kun je de impact onvoldoende statistisch significant meten, of kun je met minder zekerheid bepalen of iets echt de resultaten van een test positief beïnvloedt. <a href='/insights/hoeveel-verkeer-om-te-testen/'>Lees hoeveel verkeer je nodig hebt om te testen</a>.",
            "## Retainer of uurtarief?",
            "De meeste CRO-bureaus werken op basis van een retainer. Hierbij spreek je maandelijks een vast aantal onderzoeksuren, een aantal tests en dergelijke af. Het voordeel is dat je elke maand weet wat het testprogramma kost.",
            "Een ander model komt vaak voor bij freelancers, waarbij een CRO-specialist een uurtarief rekent voor advies, onderzoek en dergelijke. Het nadeel is dat de maandelijkse kosten onverwacht hoog kunnen uitvallen als er geen maximaal aantal uren is afgesproken. Ook weet je maandelijks mogelijk niet precies wat het heeft opgeleverd of gaat opleveren. De kosten en de oplevering zijn mogelijk minder strak afgesproken.",
            "## Wat is het alternatief als je niet test?",
            "Dit is een behoorlijke investering. Maar wat is nou eigenlijk het alternatief?",
            "<strong>1. Niet testen.</strong> Wanneer je niet test, weet je nooit precies wat voor impact een wijziging op je website heeft. Je leert niets over wat jouw klanten belangrijk vinden en op welke manier je het gedrag van je bezoekers kunt be\u00efnvloeden. Je maakt ontwikkelingskosten, maar hebt geen idee wat dit oplevert, of het misschien zelfs geld kost. Bij een van onze klanten kostte het opschonen van een categoriepagina (filter en sortering weghalen) in de test 27% omzet per bezoeker. Doordat het getest werd, ging het niet live.",
            "Een ander scenario is dat je niet meer durft te innoveren en bang bent voor grote wijzigingen. Je site loopt prima, dus je wilt er niet te veel aan sleutelen uit angst dat je ergens in de klantreis iets aantast waardoor je bestellingen dalen. Een redelijke gedachte, maar voorkomelijk door te testen wat je precies doet en wat voor impact het maakt.",
            "<strong>2. Een inhouse experimentprogramma.</strong> Op zich een prima gedachte, zeker voor grotere e-commerceteams die de capaciteit hebben om hier tijd in te investeren. Belangrijk is dat het geen bijtaakje wordt van de e-commercemanager. Die heeft waarschijnlijk al meer dan genoeg operationele taken, en het goed uitvoeren van CRO kost naar alle waarschijnlijkheid te veel tijd.",
            "Het resultaat is dat hij zich onvoldoende kan verdiepen in wat er getest moet worden, waardoor er te weinig onderzoek gedaan wordt en iets ontstaat wat we spaghetti-testen noemen. Je gooit wat spaghetti (tests) tegen de muur en kijkt wat er blijft hangen (winnaars). Dat levert een duur programma op dat zijn volle potentieel niet haalt, omdat de hypotheses en testideeën onvoldoende door onderzoek worden ondersteund. CRO is een specialisme, geen skill die je er zomaar even bij doet, naar mijn mening in ieder geval.",
            "<strong>3. Verkeer blijven kopen.</strong> Als je niet test, blijf je steeds duurder wordend verkeer kopen via Meta, Google Ads of andere kanalen. Op een gegeven moment loop je met je shop achter bij de concurrentie en kun je de bedragen voor advertentieverkeer niet meer opbrengen.",
            "## Wat betaal je bij Boldframe?",
            "Bij Boldframe betaal je een vast bedrag per maand, afhankelijk van je aantal bestellingen. Start (\u20ac1.250 per maand) is voor shops met 500 tot 2.000 bestellingen per maand, Groei (\u20ac3.250 per maand) voor shops vanaf 2.000 bestellingen en Partner (\u20ac6.500 per maand) vanaf ongeveer 5.000 bestellingen. Alle bedragen zijn exclusief btw. Start en Groei zijn maandelijks opzegbaar. Heb je minder dan 500 bestellingen per maand, dan is er de CRO Kickstart: vier maanden onderzoek en verbeteringen voor €850 per maand, zonder A/B-tests. <a href='/prijzen/'>Bekijk wat er per niveau bij zit</a>.",
            uitleg("Wat je betaalt bij Boldframe", [(eur_nl(PRIJS["start"]), "per maand voor Start, bij 500 tot 2.000 bestellingen per maand."), (eur_nl(PRIJS["groei"]), "per maand voor Groei, vanaf 2.000 bestellingen."), (eur_nl(PRIJS["partner"]), "per maand voor Partner, vanaf ongeveer 5.000 bestellingen.")], f"Alle bedragen zijn exclusief btw. Onder 500 bestellingen: CRO Kickstart, vier maanden voor {eur_nl(PRIJS['kickstart'])} per maand, zonder A/B-tests."),
            "## Verdient het zich terug?",
            "Op onze <a href='/prijzen/'>prijzenpagina</a> staat een rekentool waarmee je uitrekent of het programma loont voor jouw webshop. De tool houdt rekening met onze eigen prijzen en geeft een indicatie van het niveau dat bij je webshop past.",
        ],
        "steps": [],
        "tool": "",
        "faq": [
            ("Wat kost conversie-optimalisatie per maand?", "In onze ervaring start een gespecialiseerd bureau vanaf zo\u2019n \u20ac1.500 tot \u20ac2.000 per maand. Bij Boldframe begint een testprogramma vanaf \u20ac1.250 per maand voor shops met 500 tot 2.000 bestellingen per maand."),
            ("Wat kost een CRO-audit?", "Dat hangt af van de omvang van je webshop en de hoeveelheid data die er al is. Je kunt starten met een gratis quickscan; daarna bepalen we samen welke diepgang past."),
            ("Is conversie-optimalisatie maandelijks opzegbaar?", "Bij Boldframe zijn Start en Groei maandelijks opzegbaar. Het Partner-traject duurt vier maanden."),
            ("Hoeveel bestellingen heb ik nodig?", "Voor een betrouwbaar testprogramma raden we minimaal 500 bestellingen per maand aan. Heb je er minder, dan werken we met de CRO Kickstart: onderzoek en verbeteringen zonder tests, en we helpen je groeien naar het punt waarop testen zin heeft."),
            ("Wat kost een freelance CRO-specialist?", "<a href='https://searchlab.nl/kosten/wat-kost-conversie-optimalisatie' rel='noopener nofollow'>Searchlab</a> noemt \u20ac1.000 tot \u20ac4.000 per maand. Bij een uurtarief zonder maximum kunnen de kosten onverwacht hoog uitvallen, dus spreek vooraf een maximaal aantal uren af."),
        ],
    },
    "loont-conversie-optimalisatie": {
        "title": "Loont conversie-optimalisatie? Reken je break-even uit",
        "date": "2026-10-23",
        "dek": "Conversie-optimalisatie kost maandelijks geld en verdient zich terug als de extra omzet na aftrek van je marge hoger is dan de kosten. Reken uit hoeveel stijging je daarvoor nodig hebt.",
        "body": [
            "## De rekensom",
            "Conversie-optimalisatie loont als de extra brutomarge die de aanpassingen opleveren hoger is dan wat het traject kost. Gaat het om een traject van \u20ac1.000 per maand en heeft je webshop een brutomarge van 30%, dan moet de optimalisatie je ongeveer \u20ac3.300 extra omzet per maand opleveren om break-even te draaien.",
            "## Wanneer loont het niet?",
            "Bij een kleine omzet is de benodigde stijging relatief groot. Moet je omzet bijvoorbeeld met meer dan 20% groeien om de kosten terug te verdienen, dan is een volledig testtraject meestal te zwaar. Dan is het slimmer om te starten met een nulmeting en gerichte verbeteringen op basis van best practices, zoals we deden bij Petite Zara (ruim 50% meer conversie, zonder extra advertentiebudget) en Bidet.nl (omzet 11 keer zo hoog als in 2022, mede door een groeiende markt en een breder assortiment).",
            "## Wanneer loont het wel?",
            "Als je al verkeer hebt maar de omzet daar achterblijft, bijvoorbeeld door afhakers op de productpagina of in de checkout. Dan levert elke procent extra conversie direct extra omzet op, zonder dat je meer hoeft uit te geven aan advertenties.",
            "## Hoe lang duurt het voordat het terugverdiend is?",
            "Dat hangt af van je verkeer. Met ongeveer 500 meetbare conversies per maand kun je testen, met een looptijd van ongeveer vier tot acht weken per test. Heb je minder, dan werk je met onderzoek en best practices en meet je het effect over langere periodes. <a href='/insights/hoeveel-verkeer-om-te-testen/'>Lees hoeveel verkeer je nodig hebt om te testen</a>.",
        ],
        "steps": [],
        "tool": "breakeven",
        "faq": [
            ("Loont conversie-optimalisatie voor een kleine webshop?", "Dat hangt af van je omzet en marge. Met de rekentool zie je hoeveel extra omzet je nodig hebt om de kosten terug te verdienen. Is die stijging erg groot, dan past een lichter traject met nulmeting en best practices beter dan een volledig testprogramma."),
            ("Hoeveel extra omzet heb ik nodig om break-even te draaien?", "Deel de maandelijkse kosten door je brutomarge. Bij \u20ac1.000 per maand en 30% marge is dat ongeveer \u20ac3.300 extra omzet per maand."),
            ("Hoe snel zie ik resultaat van conversie-optimalisatie?", "Bij ongeveer 500 meetbare conversies per maand toont een A/B-test in vier tot acht weken een effect. Bij minder verkeer meet je het effect van aanpassingen over langere perioden."),
        ],
    },
    "ai-scan-landingspagina": {
        "title": "Pas op: een AI-scan van je landingspagina is niet genoeg",
        "date": "2026-04-15",
        "dek": "Een AI-scan van je pagina levert binnen twee minuten nieuwe inzichten op, maar het Baymard Institute meet 50-75% nauwkeurigheid voor AI UX-evaluaties. Zonder menselijke blik erop kan klakkeloos doorvoeren schadelijk zijn.",
        "body": [
            "Een AI-scan van een landingspagina is nuttig: binnen twee minuten krijg je een nieuwe blik op een pagina die vaak organisch gegroeid is en nooit meer heroverwogen werd. Maar het Baymard Institute meet voor AI UX-evaluaties een nauwkeurigheid van 50 tot 75%. Klakkeloos doorvoeren van AI-adviezen kan daarom schadelijk zijn.",
            "Bij Boldframe combineren we daarom altijd een AI-scan met een 'human in the loop': de AI signaleert patronen en technische hiaten, de specialist filtert de ruis, weegt de adviezen af tegen de merkstrategie, en pas na een A/B-test voeren we een wijziging definitief door.",
        ],
        "steps": [],
        "tool": "prompt",
        "faq": [
            ("Is een AI-scan van mijn landingspagina genoeg?", "Nee. Het Baymard Institute meet 50 tot 75% nauwkeurigheid voor AI UX-evaluaties. Een AI-scan geeft snel nieuwe inzichten, maar een specialist moet de adviezen filteren en afwegen."),
            ("Waarvoor is een AI-scan wel handig?", "Om binnen twee minuten patronen en technische hiaten te signaleren op een pagina die organisch is gegroeid en lang niet is heroverwogen."),
        ],
    },
    "meertalige-ecommerce": {
        "title": "Meertalige e-commerce: kansen voor Nederlandse webshops",
        "date": "2026-06-10",
        "dek": "75% van de consumenten koopt liever in de eigen taal, en 96% van de bedrijven met geautomatiseerde vertaaltechnologie ziet een positieve ROI. Voor webshops is internationale groei kosteneffectiever dan ooit.",
        "body": [
            "Google Translate is als eerste stap voor een meertalige website inmiddels achterhaald. Moderne vertaaltools maken het mogelijk om content direct professioneel, geautomatiseerd, consistent en schaalbaar te vertalen voor meerdere markten, zonder dat elke wijziging opnieuw een kostbare vertaalronde vraagt.",
            "Voor Ecodor, producent van geurverdrijvers tegen bijvoorbeeld kattenpis, realiseerde Boldframe onmiskenbare internationale groei: de website is via WPML vertaald in 19 talen op basis van DeepL, video's zijn meertalig ondertiteld, en dankzij een groeiend dealernetwerk in Europa kan Ecodor internationaal groeien zonder overal fysieke distributiepunten te hebben.",
            "Begin klein: richt je eerst op de landen met de grootste potentie, combineer geautomatiseerde vertaling met menselijke review voor nuance, en zorg dat marketing, content en logistiek aansluiten bij de lokale markt.",
        ],
        "steps": [],
        "tool": "reach",
        "faq": [
            ("Is Google Translate genoeg voor een meertalige webshop?", "Nee. Moderne vertaaltools maken professionele, consistente en schaalbare vertalingen mogelijk, aangevuld met menselijke review voor nuance."),
            ("Hoe begin je met een meertalige webshop?", "Begin klein: richt je eerst op de landen met de grootste potentie, combineer geautomatiseerde vertaling met menselijke review en zorg dat marketing, content en logistiek aansluiten."),
        ],
    },
}
AUDIT_QUESTIONS = [
    ("Relevantie", ["Zie je binnen drie seconden op elke landingspagina wat je verkoopt en voor wie?", "Sluit de landingspagina aan op de advertentie of zoekopdracht waarmee bezoekers binnenkomen?"]),
    ("Vertrouwen", ["Staan er beoordelingen of andere social proof op de homepage en de productpagina\u2019s?", "Is zichtbaar wie er achter de winkel zit, zoals een adres, winkel, team of contactmogelijkheid?"]),
    ("Oriëntatie", ["Vinden bezoekers via menu, zoeken en filters binnen enkele klikken het juiste product?", "Zie je op overzichtspagina\u2019s al de belangrijkste informatie, zoals beschikbare maten of varianten?"]),
    ("Stimulans", ["Is er een duidelijke reden om nu te kopen, zoals een aanbod, schaarste of een snelle levertijd?", "Spreekt de productomschrijving de klant aan met voordelen, en niet alleen met specificaties?"]),
    ("Veiligheid", ["Staan verzendkosten, levertijd en retourbeleid direct bij de bestelknop?", "Zie je vóór het afrekenen welke betaalmethoden mogelijk zijn?"]),
    ("Gemak", ["Kun je op mobiel zonder gedoe afrekenen, zonder verplicht account?", "Is de bestelknop op productpagina\u2019s altijd duidelijk zichtbaar?"]),
    ("Bevestiging", ["Krijgt de klant direct na het bestellen een duidelijke bevestiging met levertijd en vervolgstappen?", "Weet de klant na de bestelling waar hij terechtkan met vragen?"]),
]
BF_QUESTIONS = [
    ("1. Eigen dealcategorie", ["Staan alle Black Friday-deals in een aparte categorie die je via het menu (en eventueel een hero banner) vindt, en ook in hun gewone categorie?"]),
    ("2. Filter op deals", ["Kunnen bezoekers binnen een categorie filteren op Black Friday-deals?"]),
    ("3. Besparing zichtbaar", ["Toont elke deal de oude prijs doorgestreept, de nieuwe prijs opvallend en de besparing als getal, zonder dat je hele shop is omgegooid?"]),
    ("4. Besparing tot de checkout", ["Zie je de besparing nog terug in de cart drawer, de winkelwagen en de checkout?"]),
    ("5. Echte urgentie", ["Staat er op de deals een label als ‘Exclusief Black Friday’, een harde einddatum en, waar dat klopt, de resterende voorraad?"]),
    ("6. Eerlijke levertijd", ["Staat de verwachte levertijd, inclusief de drukte rond Black Friday, vóór het afrekenen duidelijk vermeld?"]),
    ("7. Snelheid onder druk", ["Weet je zeker dat je shop en hosting het verwachte verkeer aankunnen, ook op de piekmomenten?"]),
    ("8. Reis getest op mobiel", ["Heb je zelf op je telefoon besteld met kortingscode en betaalmethode, inclusief de bevestigingsmail?"]),
]
STICKY_QUESTIONS = [
    ("Veel mobiel verkeer", ["Komt het merendeel (ongeveer 60% of meer) van je bezoekers via mobiel?"]),
    ("Knop verdwijnt uit beeld", ["Verdwijnt je bestelknop op mobiel uit beeld zodra bezoekers scrollen?"]),
    ("Producten bekend", ["Kennen veel van je bezoekers het product al, bijvoorbeeld omdat het vaste klanten zijn?"]),
    ("Weinig uitleg nodig", ["Is er weinig uitleg nodig voordat iemand het product koopt?"]),
    ("Testen mogelijk", ["Heb je genoeg bestellingen per maand (ongeveer 500) om dit op een deel van het verkeer te testen?"]),
]
HYPO_QUESTIONS = [
    ("Onderzoek", ["Heb ik met echte klanten gesproken of ze iets gevraagd over waarom ze wel of niet kopen?"]),
    ("Hypothese", ["Kan ik in één zin opschrijven wat ik verwacht dat er verandert, en waarom?"]),
    ("Primaire metric", ["Heb ik vooraf één primaire metric vastgelegd?"]),
    ("Ontkrachting", ["Heb ik vooraf opgeschreven wat mij zou overtuigen dat ik ongelijk heb?"]),
    ("Testduur", ["Heb ik vooraf vastgelegd hoe lang de test loopt en wanneer ik stop?"]),
]
BUREAU_QUESTIONS = [
    ("Volume", ["Heeft het bureau eerlijk uitgelegd wat het met jouw aantal bestellingen en bezoekers kan, en wat niet?"]),
    ("Onderzoek", ["Weet je welk onderzoek het bureau gaat doen en wat het daarvan wil leren?"]),
    ("Wie doet wat", ["Weet je wie het onderzoek, de tests en het doorvoeren van winnaars doet, en wie je vaste contactpersoon is?"]),
    ("Transparantie", ["Krijg je resultaten met het verhaal erachter, ook van tests die niet wonnen?"]),
    ("Winrate", ["Is het bureau eerlijk over hoeveel tests winnen, en noemt het een winnaar pas na genoeg data?"]),
    ("Eigendom", ["Staat vast dat de inzichten en testresultaten van jou blijven als je stopt?"]),
    ("Kosten", ["Zijn prijs en opzegtermijn vooraf duidelijk, zonder langdurig contract?"]),
]
GOAL_QUESTIONS = [
    ("Hoofddoel", ["Is het hoofddoel van je webshop uitgedrukt in omzet (of marge), en niet alleen in conversieratio?"]),
    ("Doelboom", ["Heb ik mijn hoofddoel opgesplitst in verkeer, conversie, orderwaarde en terugkerende klanten, elk met een metric?"]),
    ("Vangnetmetrics", ["Houd ik bij of retourpercentage, marge en klantenservicecontacten gelijk blijven terwijl ik optimaliseer?"]),
    ("Klantvragen", ["Weet ik welke vragen klanten het vaakst stellen, en staan de antwoorden op de site?"]),
    ("Marketing", ["Komt de belofte in mijn advertenties en e-mails terug op de pagina waar bezoekers landen?"]),
]
INSIGHT_ORDER = ["checkout-optimaliseren-winkelwagen-afhakers", "wat-kost-conversie-optimalisatie", "testen-met-weinig-verkeer", "meer-conversie-webshop", "conversieratio-berekenen", "koopmotieven-survey-webshop", "testduur-vooraf-bepalen", "meer-vertrouwen-is-niet-meer-verkopen", "conversie-optimalisatiebureau-kiezen", "prijsvoordeel-productkaart-orderwaarde", "heatmaps-webshop-funnel-breakdown", "cro-is-meer-dan-conversieratio", "confirmation-bias-ab-testen", "geen-best-practices-webshop", "sticky-add-to-cart-test", "black-friday-checklist-webshop", "conversie-optimalisatie-audit", "goede-conversieratio-webshop", "loont-conversie-optimalisatie", "hoeveel-verkeer-om-te-testen", "ai-verkeer-meten-in-ga4", "ai-scan-landingspagina", "meertalige-ecommerce"]

# Geplande publicatie: een insight met "publish": "JJJJ-MM-DD" verschijnt pas vanaf die dag (Nederlandse tijd).
# Tot die dag staat hij alleen als noindex-voorbeeld op /voorbeeld/<slug>/ (en /en/preview/...).
# Een dagelijkse GitHub Action (.github/workflows/publiceer.yml) bouwt de site opnieuw en pusht de wijziging.
from datetime import date, datetime
try:
    from zoneinfo import ZoneInfo
    TODAY = datetime.now(ZoneInfo("Europe/Amsterdam")).date()
except Exception:
    TODAY = date.today()
if os.environ.get("BUILD_DATE"):
    TODAY = date.fromisoformat(os.environ["BUILD_DATE"])


def is_live(slug):
    return date.fromisoformat(INSIGHTS[slug].get("publish", "1970-01-01")) <= TODAY


# Geparkeerd (niet in INSIGHT_ORDER, dus niet gebouwd): segmenten-ab-test-te-weinig-data
LIVE_ORDER = [sl for sl in INSIGHT_ORDER if is_live(sl)]
SCHEDULED = [sl for sl in INSIGHT_ORDER if not is_live(sl)]

TRUST_QUESTIONS = [
    ("Geen beoordelingen", ["Is er op je productpagina nog geen beoordelingsscore of klantervaring te zien?"]),
    ("Onbekende winkel", ["Komt het merendeel van je bezoekers voor het eerst op je site, en kennen ze je winkel niet?"]),
    ("Twijfel genoemd", ["Noemen kopers in je survey of bij de klantenservice twijfel aan de betrouwbaarheid of de werking van het product?"]),
    ("Duur of risicovol", ["Is je product duur, of moeilijk te beoordelen vóór aankoop?"]),
    ("Gegevens ontbreken", ["Ontbreken zichtbare gegevens zoals retourbeleid, bedrijfsgegevens of een manier om contact op te nemen?"]),
]

DIENSTEN_STEPS = [
    ("Onderzoek", "search", "We brengen de customer journey van je webshop in kaart, sporen knelpunten op met heatmaps, sessieopnames en je eigen data, en leren je klanten kennen met reviews, klantvragen en interviews — geen aannames."),
    ("Hypothese", "bulb", "Per knelpunt formuleren we een onderbouwde hypothese: welke aanpassing, waarom die het gedrag zou moeten veranderen, en wat we verwachten dat het oplevert."),
    ("A/B-test", "flask", "We testen de aanpassing tegen de huidige versie, met tools als Nelio A/B Testing, tot het resultaat statistisch betrouwbaar is."),
    ("Implementatie", "check", "Een bewezen winnaar voeren we definitief door. Een verliezer laten we vallen, ongeacht hoe logisch hij vooraf klonk — zoals je in onze testtijdlijnen kunt teruglezen."),
]
DIENSTEN_CHALLENGES = [
    ("Verkeer genoeg, omzet te weinig", "target", "Je steekt maandelijks budget in Google Ads, Meta of SEO. Er komen bezoekers binnen, maar onderaan de streep blijft er te weinig omzet over."),
    ("Afhakers vlak voor het afrekenen", "cross", "Bezoekers vullen hun winkelmand, en verlaten je site alsnog in de checkout. Vaak door twijfel die met een paar gerichte aanpassingen weg te nemen is."),
    ("Landingspagina's die de belofte van je advertentie niet waarmaken", "search", "Een advertentie trekt de juiste bezoeker, maar de pagina erachter beantwoordt niet de vraag waarmee hij kwam."),
    ("Beslissingen op onderbuikgevoel", "clock", "Wijzigingen worden doorgevoerd omdat ze logisch klinken, niet omdat ze getest zijn — met als risico dat je omzet juist inlevert."),
]
DIENSTEN_FAQ = [
    ("Moet ik mijn webbouwer ontslaan?", "Zeker niet. We kunnen de volledige development van je webshop op ons nemen, maar werken minstens zo graag samen met je huidige webbouwer om een bewezen winnaar structureel door te voeren."),
    ("Vertraagt dit mijn site?", "Nee. Een test draait via lichte A/B-testtools naast je bestaande webshop; pas een bewezen winnaar verwerken we structureel in de code."),
    ("Moet ik direct duizenden euro's investeren in aanpassingen?", "Nee. We beginnen met de tests die het meeste opleveren tegen de minste ontwikkeltijd, en breiden pas uit zodra die hun waarde hebben bewezen."),
    ("Ik heb al andere marketingpartijen, werk jij hen niet tegen?", "Nee. Jouw advertentie- of SEO-partij zorgt voor het verkeer; wij zorgen dat een groter deel daarvan ook daadwerkelijk klant wordt."),
    ("Heb ik wel tijd om al die analyses door te nemen?", "Nauwelijks. Wij doen de analyse en het testen; jij krijgt korte, concrete updates — zoals de testtijdlijn die je bij elke case terugziet."),
]

OVER_ONS_STATS = [
    (25, "+", "Webshops geholpen met onderzoek, nieuwbouw en conversie-optimalisatie"),
    (3, "", "Nieuwe shops per maand, bewust, voor diepgang in plaats van volume"),
]

# Uitgebreide versie van de 4 stappen, voor de aparte Werkwijze-pagina.
WERKWIJZE_STEPS = [
    ("Onderzoek", "search", "We starten met twee soorten onderzoek naast elkaar. Het technische deel: heatmaps en sessieopnames laten zien wáár bezoekers vastlopen, GA4 laat zien wáár ze afhaken in de funnel, en een handmatige UX-review legt frictie bloot die data niet altijd laat zien. Die review baseren we op best practices van het Baymard Institute en vergelijken we met je concurrenten. Het klantdeel: we leren de mensen kennen die bij je kopen, met reviews, vragen aan je klantenservice, interviews met je team en door zelf klant te worden. Welke methoden we inzetten hangt af van je shop en je verkeer.", "Output: een lijst pijnpunten, onderbouwd met data én met wat klanten zelf zeggen."),
    ("Hypothese & prioriteit", "bulb", "Alle pijnpunten uit het onderzoek groeperen we tot thema’s. Een thema dat uit meerdere bronnen terugkomt is betrouwbaarder dan één losse observatie, en het wijst op een dieper liggende zwakte of sterkte van je webshop. Daaruit volgen ook de grotere hypotheses, bijvoorbeeld over je aanbod of het vertrouwen van klanten, naast de kleinere aanpassingen. Elke hypothese beschrijft welke aanpassing, welk mechanisme verklaart waarom die het gedrag zou veranderen, en wat verwachten we dat het oplevert. Hypotheses worden gewogen op verwachte impact, de zekerheid dat de aanpassing werkt, en de inspanning om 'm te bouwen — zodat we eerst testen wat het meeste oplevert tegen de minste moeite. We mengen kleine (iteratieve), middelgrote (innovatieve) en grote (disruptieve) tests, zodat je niet blijft hangen in kleine optimalisaties en toch ook grote veranderingen durft te proberen.", "Output: een geprioriteerde testbacklog, met de volgende test al vastgelegd voordat de huidige is afgerond."),
    ("A/B-test", "flask", "De aanpassing wordt tegen de huidige versie getest bij een representatief deel van je bezoekers, met tools als Nelio A/B Testing. We laten een test doorlopen tot het resultaat statistisch betrouwbaar is — niet tot het toevallig de goede kant op wijst.", "Output: een winnaar, verliezer, of 'geen significant verschil' — alle drie zijn een geldige uitkomst."),
    ("Implementatie & learning", "check", "Een bewezen winnaar voeren we structureel door, zelf of samen met je huidige webbouwer. Een verliezer laten we vallen, ongeacht hoe logisch hij vooraf klonk. Wat we leerden voeden we terug in de volgende hypothese — zo wordt elke test waardevol, ook de tests die niet 'wonnen'.", "Output: een doorgevoerde verandering en een testtijdlijn die groeit, zoals je die terugziet bij elke case."),
]
WERKWIJZE_KLANT = [
    ("Zelf klant worden", "cart", "We bestellen zelf bij je webshop, en waar het past ook bij concurrenten. Zo ontdek je bestelongemakken die in je data niet zichtbaar zijn, en zie je hoe je aanbod en prijzen zich verhouden."),
    ("Je team interviewen", "heart", "In een uitgebreid gesprek met de mensen die dagelijks met klanten werken horen we welke vragen, twijfels en klachten steeds terugkomen."),
    ("Reviews analyseren", "search", "Wat waarderen klanten echt aan je producten en je service, en wat motiveert hen om te kopen? Dat gebruiken we in teksten, aanbod en tests."),
    ("Chat- en servicevragen", "bolt", "Vragen die klanten steeds stellen zijn hiaten in de informatie op je site. We zetten ze op een rij en kijken wat de pagina had moeten beantwoorden."),
    ("Koopmotieven-vragenlijsten", "target", "Korte vragenlijsten op je site of onder bestaande klanten geven ons de woorden en redenen van je klanten zelf."),
    ("Scenario\u2019s en de vijf keer waarom", "shield", "We schrijven scenario\u2019s over hoe een klant bij je terechtkomt, en vragen met de vijf keer waarom door tot we de echte, vaak psychologische drijfveer vinden."),
    ("Wetenschappelijk onderzoek", "flask", "In Google Scholar zoeken we wat er in onderzoek bekend is over gedrag en keuzes in webshops, en vertalen we dat naar testideeën."),
    ("Thema\u2019s in een learningdocument", "bulb", "Alles komt samen in één document. We zoeken thema\u2019s in de pijnpunten en koppelen die aan hypotheses, en leggen na elke test vast wat we leerden."),
]
WERKWIJZE_PRIORITY = [
    ("Impact", "target", "Hoeveel omzet-effect verwachten we als de hypothese klopt? Een test op je productpagina's weegt zwaarder dan een test op een pagina die bijna niemand bezoekt."),
    ("Zekerheid", "shield", "Hoe onderbouwd is de hypothese? Data uit heatmaps, sessieopnames of eerdere tests geeft meer zekerheid dan een losse aanname."),
    ("Inspanning", "clock", "Hoeveel ontwikkeltijd kost de test? Een kleine aanpassing die veel oplevert gaat voor op een grote herbouw met een onzekere uitkomst."),
]


def fmt_date(d):
    months = ["januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus", "september", "oktober", "november", "december"]
    y, m, day = d.split("-")
    return f"{int(day)} {months[int(m)-1]} {y}"


def page(title, description, path, body, extra_head="", noindex=False, landing=False):
    """path: root-relative canonical path, e.g. '/', '/cases/ecodor/'"""
    canonical = SITE_URL.rstrip("/") + path
    nav_links = []
    for label, href in NAV_ITEMS:
        current = ' aria-current="page"' if path.startswith(href) and href != "/" and not (href == "/diensten/" and path.startswith("/diensten/webshop-verhuizen/")) else ""
        nav_links.append(f'<li><a href="{href}"{current}>{label}</a></li>')
    nav_html = "".join(nav_links)
    cta_label = "Contact"
    en_p = i18n.en_path(path)
    lang_li = f'<li class="lang"><a href="{en_p}" hreflang="en" lang="en" aria-label="English version" data-lang-switch>EN</a></li>' if en_p else ""
    hreflang = (f'<link rel="alternate" hreflang="nl" href="{SITE_URL.rstrip("/")}{path}">\n<link rel="alternate" hreflang="en" href="{SITE_URL.rstrip("/")}{en_p}">\n'
                f'<link rel="alternate" hreflang="x-default" href="{SITE_URL.rstrip("/")}{path}">\n') if en_p else ""
    robots_meta = "" if LIVE else '<meta name="robots" content="noindex,nofollow">\n'
    if noindex:
        robots_meta = '<meta name="robots" content="noindex,follow">\n'
    ga_attr = f' data-ga="{GA_ID}"' if GA_ID else ""
    cookie_link = '<a href="#" data-cookie-reset>Cookie-instellingen</a>' if GA_ID else ""
    jsonld = ""
    if path == "/":
        jsonld = '<script type="application/ld+json">' + json.dumps({
            "@context": "https://schema.org", "@type": "ProfessionalService", "name": "Boldframe",
            "url": SITE_URL.rstrip("/") + "/", "logo": SITE_URL.rstrip("/") + "/assets/img/logo-blue.png",
            "image": SITE_URL.rstrip("/") + "/assets/img/og.png",
            "description": "Conversie-optimalisatie met A/B-tests voor webshops.",
            "email": "roy@boldframe.nl", "telephone": "+31637617728",
            "address": {"@type": "PostalAddress", "streetAddress": "Zwarte Zee 98", "addressLocality": "Maassluis", "addressCountry": "NL"},
            "sameAs": ["https://www.linkedin.com/company/boldframenl/", "https://www.instagram.com/boldframe_nl", "https://www.facebook.com/people/Boldframe/61568444076737/"],
        }, ensure_ascii=False) + '</script>\n'
    TAIL_HTML = f"""<div class="art-band" aria-hidden="true">{HERO_BAND}</div>
<section id="afspraak" class="wrap"><h2>Contact</h2>
<p class="lead">Bel of mail gerust direct, of kies hieronder zelf een moment.</p>
<div class="contact-direct"><a href="mailto:roy@boldframe.nl">{icon("mail")}roy@boldframe.nl</a><a href="tel:+31637617728">{icon("phone")}06-37617728</a></div>
{mascots.coffee()}
<h3 class="cal-h">Of plan een gesprek van 30 minuten</h3>
<iframe src="https://calendly.com/roy-tc8/30min?embed_domain=boldframe.nl&amp;embed_type=Inline" frameborder="0" title="Selecteer een datum en tijd - Calendly"></iframe>
<p>Zie je de agenda niet? <a href="https://calendly.com/roy-tc8/30min" target="_blank" rel="noopener">Open hem in een nieuw tabblad</a>.</p></section>
{build_offer()}"""
    return f"""<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="utf-8">
{robots_meta}<meta name="theme-color" content="#1800ad">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title} · Boldframe</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{canonical}">
{hreflang}<meta property="og:type" content="website">
<meta property="og:locale" content="nl_NL">
<meta property="og:site_name" content="Boldframe">
<meta property="og:title" content="{title} · Boldframe">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE_URL.rstrip("/")}/assets/img/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/img/favicon-32.png">
<link rel="icon" type="image/png" sizes="512x512" href="/assets/img/favicon-512.png">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,100..900&display=swap">
<link rel="stylesheet" href="/assets/css/style.css?v={ASSET_V}">
{jsonld}{extra_head}</head>
<body{ga_attr}>
<nav aria-label="Hoofdmenu">
<a class="logo" href="/"><img src="/assets/img/logo-blue.png" alt="Boldframe"></a>
<button class="nav-toggle" type="button" aria-expanded="false" aria-controls="nav-menu" aria-label="Menu openen"><span></span><span></span><span></span></button>
<ul id="nav-menu">{nav_html}<li><a href="#afspraak"><strong>{cta_label}</strong></a></li>{lang_li}</ul>
</nav>
{body}
{"" if landing else TAIL_HTML}
<footer id="contact"><div class="wrap">
<img class="flogo" src="/assets/img/logo-white.png" alt="Boldframe">
<div class="fgrid">
<div><h3>Contact</h3><a href="mailto:roy@boldframe.nl">{icon("mail")}roy@boldframe.nl</a><br><a href="tel:+31637617728">{icon("phone")}06-37617728</a></div>
<div><h3>Kantoor</h3>Zwarte Zee 98<br>Maassluis</div>
<div><h3>Volg ons</h3><a href="https://www.linkedin.com/company/boldframenl/" target="_blank" rel="noopener">LinkedIn</a><br><a href="https://www.instagram.com/boldframe_nl" target="_blank" rel="noopener">Instagram</a><br><a href="https://www.facebook.com/people/Boldframe/61568444076737/" target="_blank" rel="noopener">Facebook</a></div>
<div><h3>Bedrijfsgegevens</h3>BTW NL002393881B08<br>KvK 71173579</div>
</div>
<div class="fine"><span>© 2026 Boldframe. Alle rechten voorbehouden.</span><a href="/privacy/">Privacyverklaring</a>{cookie_link}</div>
</div></footer>
<script src="/assets/js/site.js?v={ASSET_V}"></script>
</body>
</html>
"""


def metrics_html(m):
    if not m:
        return ""
    cells = "".join(f'<div><b>{v}</b>{label}<small>{sub}</small></div>' for v, label, sub in m)
    return f'<div class="metrics">{cells}</div>'


def test_card(t, i=0, order=0):
    dur = f'<span>{t["duration"]}</span>' if t.get("duration") else ""
    date = f'<span>Gestart {fmt_date(t["date"])}</span>' if t.get("date") else ""
    if t.get("started"):
        date = f'<span>Gestart {fmt_date(t["started"])}</span>'
    cls = "item win" if t["status"] == "w" else "item"
    head = f'<div class="meta"><span class="tag {t["status"]}">{STATUS_LABEL[t["status"]]}</span>{date}{dur}</div>'
    if t.get("observation"):
        why = f'<div class="why"><p><span class="lbl">Observatie</span>{t["observation"]}</p>'
        if t.get("principle"):
            why += f'<p><span class="lbl">Psychologisch principe</span>{t["principle"]}</p>'
        why += "</div>"
        hyp = f'<p class="hyp"><span class="lbl">Hypothese</span>{t["hyp"]}</p>'
        learn = f'<p><span class="lbl">Learning</span>{t["learn"]}</p>'
    else:
        why = ""
        hyp = f'<p class="hyp">Hypothese: {t["hyp"]}</p>'
        learn = f'<p>{t["learn"]}</p>'
    note = f'<p class="t-note">{t["note"]}</p>' if t.get("note") else ""
    nxt = f'<p><span class="lbl">Vervolgstap</span>{t["next"]}</p>' if t.get("next") else ""
    img = f'<img src="{t["img"]}" alt="{t["alt"]}" loading="lazy" width="1000" height="1000">' if t.get("img") else ""
    return f'<li class="{cls}" data-order="{order}" data-reveal style="--d:{i}">{head}<h3>{t["title"]}</h3>{why}{hyp}{metrics_html(t["metrics"])}{note}{learn}{nxt}{img}</li>'


def format_nl(n):
    return f"{int(n):,}".replace(",", ".")


def kpis_html(stats):
    cells = []
    for i, s in enumerate(stats):
        if s.get("count") is not None:
            attrs = f'data-count="{s["count"]}"'
            if s.get("prefix"):
                attrs += f' data-prefix="{s["prefix"]}"'
            if s.get("suffix"):
                attrs += f' data-suffix="{s["suffix"]}"'
            shown = s.get("prefix", "") + format_nl(s["count"]) + s.get("suffix", "")
            val = f'<b {attrs}>{shown}</b>'
        else:
            val = f'<b>{s["text"]}</b>'
        cells.append(f'<div data-reveal style="--d:{i}">{val}<span>{s["label"]}</span></div>')
    return '<section><div class="kpis">' + "".join(cells) + "</div></section>"


def phases_html(items):
    return "".join(
        f'''<li class="step-detail" data-reveal style="--d:{i}">
<div class="step-detail-head"><span class="num">{i+1}</span>{icon(k)}<h3>{t}</h3></div>
<p>{body}</p><p class="step-out"><strong>{out}</strong></p></li>'''
        for i, (t, k, body, out) in enumerate(items)
    )


def cards_html(items):
    return "".join(
        f'<div data-reveal style="--d:{i}">{icon(k)}<h3>{t}</h3><p>{d}</p></div>'
        for i, (t, k, d) in enumerate(items)
    )


def bars_html(rows):
    top = max(r[1] for r in rows)
    out = []
    for i, (label, val, shown, kind) in enumerate(rows):
        w = round(val / top * 100, 1)
        cls = "bar-row est" if kind == "est" else "bar-row"
        out.append(f'<li class="{cls}" data-reveal style="--d:{i};--w:{w}%"><span class="bar-label">{label}</span><span class="bar-track"><span class="bar-fill"></span></span><b class="bar-val">{shown}</b></li>')
    return "".join(out)


def table_html(head, rows):
    th = "".join(f"<th>{h}</th>" for h in head)
    trs = []
    for i, r in enumerate(rows):
        tds = "".join(f'<td data-label="{head[j]}">{cell}</td>' for j, cell in enumerate(r))
        trs.append(f'<tr data-reveal style="--d:{i}">{tds}</tr>')
    return f'<table class="cmp"><thead><tr>{th}</tr></thead><tbody>{"".join(trs)}</tbody></table>'


def tests_section(c, h2, lead):
    items = "".join(test_card(t, n, n) for n, t in enumerate(c["tests"]))
    return f'<section><h2 data-reveal>{h2}</h2><p class="lead" data-reveal>{lead}</p><div class="tl-rest"><ul class="tl">{items}</ul></div></section>'


def render_block(b, c):
    t = b["type"]
    if t == "text":
        paras = "".join(f'<p class="lead" data-reveal style="max-width:66ch">{p}</p>' for p in b["paras"])
        return f'<section><h2 data-reveal>{b["h2"]}</h2>{paras}</section>'
    if t == "bars":
        return f'<section><h2 data-reveal>{b["h2"]}</h2><p class="lead" data-reveal>{b["lead"]}</p><ul class="bars">{bars_html(b["rows"])}</ul><p class="bar-note" data-reveal>{b["note"]}</p></section>'
    if t == "cards":
        return f'<section><h2 data-reveal>{b["h2"]}</h2><p class="lead" data-reveal>{b["lead"]}</p><div class="facts">{cards_html(b["items"])}</div></section>'
    if t == "phases":
        return f'<section><h2 data-reveal>{b["h2"]}</h2><p class="lead" data-reveal>{b["lead"]}</p><ul class="steps-detail">{phases_html(b["items"])}</ul></section>'
    if t == "table":
        return f'<section><h2 data-reveal>{b["h2"]}</h2><p class="lead" data-reveal>{b["lead"]}</p>{table_html(b["head"], b["rows"])}</section>'
    if t == "cartoon":
        return f'<section class="cs-cartoon" data-reveal>{b["html"]}</section>'
    if t == "media":
        figs = "".join(
            f'<figure data-reveal style="--d:{i}"><img src="{src}" alt="{alt}" width="{w}" height="{h}" loading="lazy"><figcaption>{cap}</figcaption></figure>'
            for i, (src, alt, cap, w, h) in enumerate(b["items"])
        )
        return f'<section><h2 data-reveal>{b["h2"]}</h2><p class="lead" data-reveal>{b["lead"]}</p><div class="media {b.get("cls", "")}">{figs}</div></section>'
    if t == "quote":
        q, n, r = b["quote"]
        return f'<section><h2 data-reveal>{b["h2"]}</h2><div class="quotes single"><figure data-reveal><blockquote>{q}</blockquote><figcaption><b>{n}</b>, {r}</figcaption></figure></div></section>'
    if t == "tests":
        return tests_section(c, b["h2"], b["lead"])
    if t == "cta":
        other = ""
        if b.get("other"):
            other = f' <a class="cta-other" href="{b["other"][0]}">{b["other"][1]}</a>'
        return f'<section><div class="cta-band" data-reveal><h2>{b["h2"]}</h2><p class="lead">{b["lead"]}</p><a class="btn" href="#afspraak">Plan je gratis quickscan</a>{other}</div></section>'
    raise ValueError("onbekend blok: " + t)


def client_strip(slug, c):
    for name, f, w, h, href in CLIENT_LOGOS:
        if href == f"/cases/{slug}/":
            return f'<section class="client" data-reveal><img src="/assets/img/logos/{f}" alt="{name}" width="{round(w*1.3)}" height="{round(h*1.3)}"><p>Klant van Boldframe &middot; {c["eyebrow"].replace("Case · ", "")}</p></section>'
    return ""


def build_case(slug, c):
    if c.get("blocks"):
        eyebrow = f'<span class="meta">{c["eyebrow"]}</span>' if c.get("eyebrow") else ""
        headline = c.get("headline") or c["name"]
        kpis = kpis_html(c["stats"]) if c.get("stats") else ""
        blocks = "\n".join(render_block(b, c) for b in c["blocks"])
        body = f'''<a class="back" href="/cases/">← Alle cases</a>
<header class="hero" style="padding-top:32px">{HERO_BG}{eyebrow}<h1 class="case">{headline}</h1><p>{c['intro']}</p><img class="chero" src="{c['hero']}" alt="{c['name']} homepage" loading="lazy"></header>
{client_strip(slug, c)}
{kpis}
{blocks}'''
        return page(c["name"], c["sub"], f"/cases/{slug}/", body)
    # eenvoudige indeling (nog geen uitgewerkte verhaal-case)
    c = dict(c)
    c["tests"] = sorted(c["tests"], key=lambda t: t["date"], reverse=True)
    facts = ""
    if c["facts"]:
        fact_cells = "".join(f'<div data-reveal style="--d:{i}"><h3>{k}</h3><p>{v}</p></div>' for i, (k, v) in enumerate(c["facts"]))
        facts = f'<section><div class="facts">{fact_cells}</div></section>'
    body = f'''<a class="back" href="/cases/">← Alle cases</a>
<header class="hero" style="padding-top:32px">{HERO_BG}<h1 class="case">{c['name']}</h1><p>{c['intro']}</p><img class="chero" src="{c['hero']}" alt="{c['name']} homepage" loading="lazy"></header>
{facts}
{tests_section(c, "Testtijdlijn", "Elke test met hypothese, uitkomst en learning. Nieuwste bovenaan, winnaars in het blauw.")}'''
    return page(c["name"], c["sub"], f"/cases/{slug}/", body)


def build_cases_index():
    rows = "".join(
        f'<li data-reveal style="--d:{i}"><a class="row" href="/cases/{slug}/"><h3>{c["name"]}</h3><span>{c["sub"]}</span></a></li>'
        for i, (slug, c) in enumerate(CASES.items())
    ) + "".join(
        f'<li data-reveal style="--d:{i+len(CASES)}"><div class="row"><h3>{n}</h3><span>Case volgt</span></div></li>'
        for i, n in enumerate(CASES_COMING_SOON)
    )
    body = f'''<header class="hero">{HERO_BG}<h1>Cases.</h1><p>Open een case om te zien wat we testten, waarom, en wat het opleverde.</p></header>
<section><ul class="list">{rows}</ul></section>
{mascots.thumbs()}
{build_logo_wall()}'''
    return page("Cases", "Cases van Boldframe: wat we testten, waarom, en wat het opleverde.", "/cases/", body)


def build_signup():
    if not BREVO_FORM_URL:
        return ""
    return f'''<section class="art signup-wrap"><div class="tool signup" id="signup"><h4>Nieuwsbrief</h4><p class="tdesc"><strong>Eén test, één les.</strong> Eén keer per maand een korte mail over een test bij een webshop en wat we ervan leerden. Geen verkooptraject, uitschrijven kan altijd.</p>
<form method="post" action="{BREVO_FORM_URL}" target="su-frame" data-signup><label for="su-email">E-mailadres</label><input type="email" id="su-email" name="EMAIL" required autocomplete="email" placeholder="jij@jouwwebshop.nl">
<input type="text" name="email_address_check" value="" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px;opacity:0;height:0;width:0"><input type="hidden" name="locale" value="nl"><input type="hidden" name="html_type" value="simple">
<label class="chk-row"><input type="checkbox" id="su-ok" required> <span>Ik wil de nieuwsbrief van Boldframe ontvangen. Je e-mailadres gebruiken we alleen daarvoor, zie de <a href="/privacy/">privacyverklaring</a>.</span></label>
<button type="submit" class="btn small">Schrijf me in</button></form><iframe name="su-frame" id="su-frame" title="Inschrijfbevestiging" hidden></iframe></div></section>'''



def _as_p(t):
    return t if t.startswith(("<p", "<ul", "<div", "<figure", "<h")) else f"<p>{t}</p>"


def enhance_body(slug, body):
    """Voegt visuele blokken toe aan insights zonder de tekst te veranderen (volgorde van de indexen blijft gelijk)."""
    b = list(body)
    def callout(idxs):
        return '<div class="callout">' + "".join(_as_p(b[i]) for i in idxs) + "</div>"
    def ticks(idxs):
        return '<ul class="vticks">' + "".join(f"<li>{b[i]}</li>" for i in idxs) + "</ul>"
    def swap(idxs, html):
        b[idxs[0]] = html
        for i in idxs[1:]:
            b[i] = None
    if slug == "conversie-optimalisatie-audit" and len(b) > 16:
        steps = ["De nulmeting", "Gedragsdata en funnelanalyse", "Heuristische analyse op zeven niveaus", "Klantonderzoek", "Prioriteren"]
        tl = '<div class="timeline">' + "".join(f"<div><h3>{t}</h3></div>" for t in steps) + "</div>"
        swap([3], callout([3]))
        b[1] = b[1] + "\x00" + tl
    elif slug == "wat-kost-conversie-optimalisatie" and len(b) > 15:
        swap([11, 12], callout([11, 12])); swap([13, 14], callout([13, 14])); swap([15], callout([15]))
    elif slug == "confirmation-bias-ab-testen" and len(b) > 15:
        swap([11, 12, 13, 14, 15], ticks([11, 12, 13, 14, 15]))
    elif slug == "cro-is-meer-dan-conversieratio" and len(b) > 11:
        swap([8, 9, 10, 11], ticks([8, 9, 10, 11]))
    out = []
    for p in b:
        if p is None:
            continue
        out.extend(p.split("\x00") if "\x00" in p else [p])
    return out

def build_insight(slug, x, preview=False):
    steps_html = ""
    if x["steps"]:
        steps_html = "<ol>" + "".join(f"<li>{s}</li>" for s in x["steps"]) + "</ol>"
    tool = x["tool"]
    if tool == "ga4":
        base_regex = ".*chatgpt\\.com.*|.*openai\\.com.*|.*gemini\\.google\\.com.*|.*bard\\.google\\.com.*|.*copilot\\.microsoft\\.com.*|.*perplexity.*|.*claude\\.ai.*"
        tool_html = f'''<div class="tool"><h4>Tool: bouw je AI-kanaalgroep</h4><p class="tdesc">Vul optioneel extra AI-tools toe (komma-gescheiden) en kopieer de kant-en-klare regex voor stap 6 hierboven.</p><label for="ga4-extra">Extra AI-bots (optioneel)</label><input type="text" id="ga4-extra" placeholder="bijv. you.com, deepseek.com"><pre id="ga4-out">{base_regex}</pre><button type="button" class="btn small" data-copy="#ga4-out">Kopieer regex</button></div>'''
    elif tool == "prompt":
        default_prompt = "Handel nu als een Senior Conversie Optimalisatie (CRO) en SEO Expert. Analyseer de volgende pagina: {jouw pagina}.\n\nGeef een kritische beoordeling op de volgende 5 punten:\n\n1. De 3-seconden test: Is direct duidelijk wat ze doen, voor wie, en wat de volgende stap is?\n2. Conversie-killers: Zie je afleidingen, onduidelijke knoppen of ontbrekende 'social proof' (reviews/logo's)?\n3. SEO & Inhoud: Is de H1 logisch? Mist de pagina belangrijke onderwerpen die een bezoeker zou verwachten?\n4. User Experience (UX): Hoe schat je de leesbaarheid en mobiele bruikbaarheid in op basis van de tekststructuur.\n5. Het 'Gouden Advies': Wat is de #1 aanpassing die direct voor meer aanvragen/verkopen zou zorgen?\n\nPresenteer dit in een kort overzicht dat ik direct als advies naar mijn klant kan sturen."
        tool_html = f'''<div class="tool"><h4>Tool: genereer jouw Gouden Prompt</h4><p class="tdesc">Vul de URL van je pagina in en kopieer de volledige prompt naar Gemini, ChatGPT of Claude.</p><label for="prompt-url">URL van je pagina</label><input type="url" id="prompt-url" placeholder="https://jouwsite.nl/landingspagina"><textarea id="prompt-out" rows="9" readonly>{default_prompt}</textarea><button type="button" class="btn small" data-copy="#prompt-out">Kopieer prompt</button></div>'''
    elif tool == "duration":
        tool_html = '''<div class="tool"><h4>Tool: hoe lang moet jouw test duren?</h4><p class="tdesc">Indicatieve rekenhulp voor een A/B-test (tweezijdig, 80% power). Neem als meetwaarde bestellingen, add-to-carts of een bounce rate.</p>
<label for="dur-visitors">Bezoekers per maand (op de pagina\u2019s die je test)</label><input type="number" id="dur-visitors" min="0" value="30000">
<label for="dur-rate">Huidige waarde van je meetwaarde (%)</label><input type="number" id="dur-rate" min="0.1" max="99" step="0.1" value="2.5">
<label for="dur-mde">Minimaal effect dat je wilt aantonen (relatief, %)</label><input type="number" id="dur-mde" min="1" max="200" value="20">
<label for="dur-sig">Gewenste zekerheid</label><select id="dur-sig"><option value="1.645">90%</option><option value="1.96" selected>95%</option><option value="2.576">99%</option></select>
<label for="dur-var">Aantal versies (inclusief origineel)</label><select id="dur-var"><option value="2" selected>2</option><option value="3">3</option><option value="4">4</option></select>
<div class="tool-out" id="dur-out" aria-live="polite"></div></div>'''
    elif tool == "reach":
        tool_html = '''<div class="tool"><h4>Tool: schat je potentieel met meertaligheid</h4><p class="tdesc">Ruwe, indicatieve schatting op basis van sectorgemiddelden. Geen belofte, wel een startpunt voor het gesprek.</p><label for="rev-input">Huidige omzet per maand (€)</label><input type="number" id="rev-input" min="0" placeholder="10000"><div class="tool-out" id="rev-out">Vul je huidige omzet per maand in voor een indicatie.</div></div>'''
    elif tool == "checklist":
        qs = AUDIT_QUESTIONS
        items = "".join(f'<fieldset class="chk"><legend>{lvl}</legend>' + "".join(f'<label class="chk-row"><input type="checkbox" data-lvl="{lvl}"> {q}</label>' for q in qq) + '</fieldset>' for lvl, qq in qs)
        tool_html = f'''<div class="tool" id="audit-tool"><h4>Tool: score je webshop op zeven niveaus</h4><p class="tdesc">Vink aan waar je webshop nu aan voldoet. Wees kritisch: twijfel je, laat het dan leeg.</p>{items}<div class="tool-out" id="audit-out" aria-live="polite"></div></div>'''
    elif tool == "bfcheck":
        items = "".join(f'<fieldset class="chk"><legend>{lvl}</legend>' + "".join(f'<label class="chk-row"><input type="checkbox" data-lvl="{lvl}"> {q}</label>' for q in qq) + '</fieldset>' for lvl, qq in BF_QUESTIONS)
        tool_html = f'''<div class="tool" id="audit-tool" data-done="Alles aangevinkt. Loop de reis nog een keer door op een andere telefoon, want eigen blindheid is groot." data-hint="Begin bij de eerste hieronder."><h4>Tool: is jouw webshop klaar voor Black Friday?</h4><p class="tdesc">Vink aan waar je webshop nu aan voldoet. Wees kritisch: twijfel je, laat het dan leeg.</p>{items}<div class="tool-out" id="audit-out" aria-live="polite"></div></div>'''
    elif tool == "stickycheck":
        items = "".join(f'<fieldset class="chk"><legend>{lvl}</legend>' + "".join(f'<label class="chk-row"><input type="checkbox" data-lvl="{lvl}"> {q}</label>' for q in qq) + '</fieldset>' for lvl, qq in STICKY_QUESTIONS)
        tool_html = f'''<div class="tool" id="audit-tool" data-mode="fit"><h4>Check: past een sticky add-to-cart bij jouw shop?</h4><p class="tdesc">Vink aan wat voor jouw webshop geldt.</p>{items}<div class="tool-out" id="audit-out" aria-live="polite"></div></div>'''
    elif tool == "hypocheck":
        items = "".join(f'<fieldset class="chk"><legend>{lvl}</legend>' + "".join(f'<label class="chk-row"><input type="checkbox" data-lvl="{lvl}"> {q}</label>' for q in qq) + '</fieldset>' for lvl, qq in HYPO_QUESTIONS)
        tool_html = f'''<div class="tool" id="audit-tool" data-mode="fit" data-zero="Vink aan wat bij jou al gebeurt." data-hi="Je beschermt jezelf al goed tegen je eigen vooroordeel. Blijf vooral eerlijk kijken naar uitkomsten die tegenvallen." data-mid="Een goed begin. Leg de ontbrekende punten vast voordat je de volgende test start." data-low="Begin met één ding: leg voor de volgende test je primaire metric vast en schrijf op wat je zou overtuigen dat je ongelijk hebt."><h4>Check: hoe goed bescherm je jezelf tegen confirmation bias?</h4><p class="tdesc">Vink aan wat bij jou al gebeurt.</p>{items}<div class="tool-out" id="audit-out" aria-live="polite"></div></div>'''
    elif tool == "convcheck":
        items = "".join(f'<fieldset class="chk"><legend>{lvl}</legend>' + "".join(f'<label class="chk-row"><input type="checkbox" data-lvl="{lvl}"> {q}</label>' for q in qq) + '</fieldset>' for lvl, qq in CONV_QUESTIONS)
        tool_html = f'''<div class="tool" id="audit-tool" data-mode="fit" data-zero="Vink aan wat je al weet of doet." data-hi="Je hebt een goede basis. Zet je inzichten om in een lijst met wijzigingen, en leg per wijziging vast waarom je hem doorvoert." data-mid="Een goed begin. Vul de ontbrekende stukken aan voordat je iets aan de site verandert." data-low="Begin met één stap: stel twee neutrale vragen aan kopers direct na de bestelling."><h4>Check: wat weet je al over je bezoekers?</h4><p class="tdesc">Vink aan wat je al weet of doet.</p>{items}<div class="tool-out" id="audit-out" aria-live="polite"></div></div>'''
    elif tool == "heatcheck":
        items = "".join(f'<fieldset class="chk"><legend>{lvl}</legend>' + "".join(f'<label class="chk-row"><input type="checkbox" data-lvl="{lvl}"> {q}</label>' for q in qq) + '</fieldset>' for lvl, qq in HEAT_QUESTIONS)
        tool_html = f'''<div class="tool" id="audit-tool" data-mode="fit" data-zero="Vink aan wat bij jou al gebeurt." data-hi="Je gebruikt heatmaps zoals bedoeld: als onderdeel van een breder onderzoek. Vergeet niet om ook bij een test te kijken hoe de variant is ervaren." data-mid="Een goed begin. Zet de ontbrekende stappen in je volgende onderzoeksperiode." data-low="Begin met één funnel breakdown: zet de pagina’s naast elkaar en schrijf per pagina op waar bezoekers tegenaan lijken te lopen."><h4>Check: gebruik je heatmaps slim?</h4><p class="tdesc">Vink aan wat bij jou al gebeurt.</p>{items}<div class="tool-out" id="audit-out" aria-live="polite"></div></div>'''
    elif tool == "bureaucheck":
        items = "".join(f'<fieldset class="chk"><legend>{lvl}</legend>' + "".join(f'<label class="chk-row"><input type="checkbox" data-lvl="{lvl}"> {q}</label>' for q in qq) + '</fieldset>' for lvl, qq in BUREAU_QUESTIONS)
        tool_html = f'''<div class="tool" id="audit-tool" data-mode="fit" data-himin="6" data-midmin="4" data-zero="Vink aan wat het bureau dat je overweegt al duidelijk heeft gemaakt." data-hi="Je hebt de belangrijkste vragen beantwoord gekregen. Leg de afspraken schriftelijk vast voordat je tekent." data-mid="Een goed begin. Stel de ontbrekende vragen voordat je tekent. Komt er geen helder antwoord, dan zegt ook dat iets." data-low="Nog te veel onbekend. Stel eerst de vragen die je niet kon aanvinken, voordat je iets tekent."><h4>Check: is dit bureau geschikt?</h4><p class="tdesc">Vink aan wat het bureau al duidelijk heeft gemaakt.</p>{items}<div class="tool-out" id="audit-out" aria-live="polite"></div></div>'''
    elif tool == "goalcheck":
        items = "".join(f'<fieldset class="chk"><legend>{lvl}</legend>' + "".join(f'<label class="chk-row"><input type="checkbox" data-lvl="{lvl}"> {q}</label>' for q in qq) + '</fieldset>' for lvl, qq in GOAL_QUESTIONS)
        tool_html = f'''<div class="tool" id="audit-tool" data-mode="fit" data-zero="Vink aan wat bij jouw webshop al gebeurt." data-hi="Je stuurt al op meer dan conversieratio. Leg de doelboom vast, zodat je er ook over een jaar nog op kunt terugvallen." data-mid="Een goed begin. Begin met de ontbrekende punten, vooral je doelboom en je vangnetmetrics." data-low="Begin met één stap: schrijf je hoofddoel op in omzet en splits dat op in verkeer, conversie en orderwaarde."><h4>Check: stuur je op meer dan conversieratio?</h4><p class="tdesc">Vink aan wat bij jouw webshop al gebeurt.</p>{items}<div class="tool-out" id="audit-out" aria-live="polite"></div></div>'''
    elif tool == "cvr":
        tool_html = '''<div class="tool" id="cvr-tool"><h4>Tool: bereken je conversieratio per apparaat</h4><p class="tdesc">Vul sessies en bestellingen in over dezelfde periode. De beginwaarden zijn een voorbeeld, geen klantdata.</p>
<label for="cvr-ds">Sessies op desktop</label><input type="number" id="cvr-ds" min="0" value="4000">
<label for="cvr-do">Bestellingen op desktop</label><input type="number" id="cvr-do" min="0" value="120">
<label for="cvr-ms">Sessies op mobiel</label><input type="number" id="cvr-ms" min="0" value="6000">
<label for="cvr-mo">Bestellingen op mobiel</label><input type="number" id="cvr-mo" min="0" value="80">
<label for="cvr-aov">Gemiddelde orderwaarde (\u20ac)</label><input type="number" id="cvr-aov" min="0" value="80">
<div class="tool-out" id="cvr-out" aria-live="polite"></div></div>'''
    elif tool == "uplift":
        tool_html = '''<div class="tool" id="uplift-tool"><h4>Tool: wat is extra conversie waard?</h4><p class="tdesc">Indicatieve rekenhulp. Vul je eigen cijfers in.</p>
<label for="up-visitors">Bezoekers per maand</label><input type="number" id="up-visitors" min="0" value="20000">
<label for="up-rate">Conversieratio (%)</label><input type="number" id="up-rate" min="0.01" max="100" step="0.01" value="1.5">
<label for="up-aov">Gemiddelde orderwaarde (\u20ac)</label><input type="number" id="up-aov" min="0" value="80">
<label for="up-gain">Verwachte verbetering van de conversie (relatief, %)</label><input type="number" id="up-gain" min="0" max="500" value="20">
<div class="tool-out" id="up-out" aria-live="polite"></div></div>'''
    elif tool == "breakeven":
        tool_html = '''<div class="tool" id="be-tool"><h4>Tool: wat heb je nodig om break-even te draaien?</h4><p class="tdesc">Indicatieve rekenhulp. Gebruik de brutomarge na inkoop- en verzendkosten.</p>
<label for="be-rev">Huidige omzet per maand (\u20ac)</label><input type="number" id="be-rev" min="0" value="30000">
<label for="be-margin">Brutomarge (%)</label><input type="number" id="be-margin" min="1" max="100" value="35">
<label for="be-cost">Kosten van het traject per maand (\u20ac)</label><input type="number" id="be-cost" min="0" value="1000">
<div class="tool-out" id="be-out" aria-live="polite"></div></div>'''
    elif tool == "afhaak":
        tool_html = '''<div class="tool" id="ab-tool"><h4>Tool: hoeveel winkelwagens worden een bestelling?</h4><p class="tdesc">Indicatieve rekenhulp. Gebruik cijfers van dezelfde periode, bijvoorbeeld de afgelopen 30 dagen.</p>
<label for="ab-carts">Sessies met een product in de winkelwagen</label><input type="number" id="ab-carts" min="0" value="1000">
<label for="ab-orders">Bestellingen</label><input type="number" id="ab-orders" min="0" value="300">
<label for="ab-aov">Gemiddelde bestelwaarde (\u20ac)</label><input type="number" id="ab-aov" min="0" value="80">
<label for="ab-marge">Brutomarge (%)</label><input type="number" id="ab-marge" min="1" max="100" value="40">
<label for="ab-impr">Stel dat er relatief meer winkelwagens een bestelling worden (%)</label><input type="number" id="ab-impr" min="0" max="100" value="5">
<div class="tool-out" id="ab-out" aria-live="polite"></div></div>'''
    elif tool == "prioriteren":
        rows = [("Verzendkosten eerder tonen", 4, 4, 2), ("Reviews op de productpagina", 3, 3, 2), ("Uitleg bij de productspecificaties", 4, 3, 3), ("", "", "", ""), ("", "", "", ""), ("", "", "", "")]
        rows_html = "".join(f'<div class="pr-row"><input type="text" id="pr-n{i}" value="{n}" placeholder="Idee of probleem" aria-label="Idee of probleem"><input type="number" id="pr-i{i}" min="1" max="5" value="{a}" aria-label="Impact"><input type="number" id="pr-z{i}" min="1" max="5" value="{b}" aria-label="Zekerheid"><input type="number" id="pr-e{i}" min="1" max="5" value="{c}" aria-label="Inspanning"></div>' for i, (n, a, b, c) in enumerate(rows))
        tool_html = f'''<div class="tool" id="pr-tool"><h4>Tool: welk probleem pak je als eerste aan?</h4><p class="tdesc">Geef elk idee een score van 1 tot 5 voor impact, zekerheid (hoeveel onderzoek ondersteunt het?) en inspanning (1 = weinig werk). De score is impact \u00d7 zekerheid \u00f7 inspanning. De voorbeelden zijn bedoeld om te overschrijven.</p><div class="pr-row pr-head"><span>Idee</span><span>Impact</span><span>Zekerheid</span><span>Inspanning</span></div>{rows_html}<div class="tool-out" id="pr-out" aria-live="polite"></div><p><a class="btn" download href="/assets/downloads/boldframe-prioriteringsscore.xlsx">Download als Excel (werkt ook in Google Sheets)</a></p><p class="tdesc">Het bestand bevat twintig rijen met automatische score en rang, en een tabblad Logboek voor je wijzigingen. In Google Sheets: upload het bestand naar Google Drive en open het daar.</p></div>'''
    elif tool == "surveygen":
        always = ["Waarom kocht je bij ons?", "Wat deed je bijna twijfelen?"]
        extra = ["Hoe kwam je bij ons terecht?", "Zocht je nog iets dat je niet kon vinden?", "Bestel je weleens bij een andere webshop voor dit soort producten?", "Hoe makkelijk was het om je bestelling te plaatsen? (1 = heel moeilijk, 7 = heel makkelijk)", "Hoe waarschijnlijk is het dat je ons aanbeveelt? (0 tot 10)", "Mogen we je bellen voor een kort gesprek? Laat dan je e-mailadres of telefoonnummer achter."]
        a_html = "".join(f'<label class="chk-row"><input type="checkbox" checked disabled> {q}</label>' for q in always)
        e_html = "".join(f'<label class="chk-row"><input type="checkbox"> {q}</label>' for q in extra)
        tool_html = f'''<div class="tool" id="sv-tool"><h4>Tool: stel je koopmotieven-survey samen</h4><p class="tdesc">De eerste twee vragen horen er altijd in. Vink aan wat je verder wilt weten en kopieer de vragenlijst naar Tally.</p><fieldset class="chk"><legend>Altijd</legend>{a_html}</fieldset><fieldset class="chk"><legend>Daarnaast</legend>{e_html}</fieldset><label for="sv-out">Jouw vragenlijst</label><textarea id="sv-out" rows="8" readonly></textarea><button type="button" class="btn small" data-copy="#sv-out">Kopieer vragenlijst</button></div>'''
    elif tool == "plantest":
        tool_html = '''<div class="tool" id="tp-tool"><h4>Tool: hoe lang laat je je test lopen?</h4><p class="tdesc">Indicatieve rekenhulp met de vuistregel hierboven. Vul je eigen cijfers in; de beginwaarden zijn een voorbeeld.</p>
<label for="tp-events">Gebeurtenissen per maand op de pagina\u2019s die je test (bestellingen of add-to-carts)</label><input type="number" id="tp-events" min="1" value="1000">
<label for="tp-var">Aantal versies (inclusief origineel)</label><select id="tp-var"><option value="2" selected>2</option><option value="3">3</option><option value="4">4</option></select>
<label for="tp-sig">Zekerheid</label><select id="tp-sig"><option value="9" selected>90% (eenzijdig)</option><option value="16">95% (tweezijdig)</option></select>
<label for="tp-exp">Effect dat de wijziging realistisch kan opleveren (relatief, %)</label><input type="number" id="tp-exp" min="1" max="200" value="12">
<label for="tp-start">Startdatum van de test</label><input type="date" id="tp-start">
<div class="tool-out" id="tp-out" aria-live="polite"></div></div>'''
    elif tool == "trustcheck":
        items = "".join(f'<fieldset class="chk"><legend>{lvl}</legend>' + "".join(f'<label class="chk-row"><input type="checkbox" data-lvl="{lvl}"> {q}</label>' for q in qq) + '</fieldset>' for lvl, qq in TRUST_QUESTIONS)
        tool_html = f'''<div class="tool" id="audit-tool" data-mode="fit" data-zero="Vink aan wat voor jouw webshop geldt." data-hi="Vertrouwen is bij jou waarschijnlijk echt een knelpunt. Test een concrete oplossing, het liefst op het beslismoment." data-mid="Twijfelgeval. Zoek eerst bevestiging in je onderzoek: noemen bezoekers die twijfel zelf, en staat het antwoord al op de pagina?" data-low="Vertrouwen is waarschijnlijk niet je eerste knelpunt. Begin met een wijziging waar meer bezoekers last van hebben."><h4>Check: heeft jouw shop extra vertrouwen nodig?</h4><p class="tdesc">Vink aan wat voor jouw webshop geldt.</p>{items}<div class="tool-out" id="audit-out" aria-live="polite"></div></div>'''
    elif tool == "segcheck":
        tool_html = '''<div class="tool" id="seg-tool"><h4>Tool: is dit segment te geloven?</h4><p class="tdesc">Vul de cijfers van één segment in, bijvoorbeeld alleen desktop. De voorbeeldcijfers zijn afgerond en geen klantdata.</p>
<label for="seg-va">Bezoekers in de controle</label><input type="number" id="seg-va" min="1" value="340">
<label for="seg-ca">Conversies in de controle</label><input type="number" id="seg-ca" min="1" value="35">
<label for="seg-vb">Bezoekers in de variant</label><input type="number" id="seg-vb" min="1" value="338">
<label for="seg-cb">Conversies in de variant</label><input type="number" id="seg-cb" min="1" value="32">
<label for="seg-k">Aantal segmenten dat je bekijkt</label><input type="number" id="seg-k" min="1" max="20" value="5">
<div class="tool-out" id="seg-out" aria-live="polite"></div></div>'''
    elif tool == "aov":
        tool_html = '''<div class="tool" id="aov-tool"><h4>Tool: wat is een hogere orderwaarde waard?</h4><p class="tdesc">Indicatieve rekenhulp. Vul je eigen cijfers in.</p>
<label for="aov-orders">Bestellingen per maand</label><input type="number" id="aov-orders" min="0" value="400">
<label for="aov-aov">Gemiddelde orderwaarde (\u20ac)</label><input type="number" id="aov-aov" min="0" value="80">
<label for="aov-gain">Stijging van de orderwaarde (%)</label><input type="number" id="aov-gain" min="0" max="500" value="10">
<label for="aov-margin">Brutomarge na korting (%)</label><input type="number" id="aov-margin" min="1" max="100" value="35">
<div class="tool-out" id="aov-out" aria-live="polite"></div></div>'''
    else:
        tool_html = ""
    faq_html = ""
    schema = ""
    base = SITE_URL.rstrip("/")
    url = f"{base}/insights/{slug}/"
    if x.get("faq"):
        faq_html = '<section class="art"><h2>Veelgestelde vragen</h2><div class="faq">' + "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in x["faq"]) + "</div></section>"
    plain = lambda t: re.sub(r"<[^>]+>", "", t)
    graph = [
        {"@type": "Article", "headline": x["title"], "description": plain(x["dek"]), "datePublished": x["date"], "dateModified": x.get("updated", x["date"]),
         "inLanguage": "nl-NL", "mainEntityOfPage": url,
         "author": {"@type": "Person", "name": "Roy van Hees", "url": f"{base}/over-ons/", "jobTitle": "Oprichter Boldframe"},
         "publisher": {"@type": "Organization", "name": "Boldframe", "url": f"{base}/", "logo": {"@type": "ImageObject", "url": f"{base}/assets/img/logo-blue.png"}}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Boldframe", "item": f"{base}/"},
            {"@type": "ListItem", "position": 2, "name": "Insights", "item": f"{base}/insights/"},
            {"@type": "ListItem", "position": 3, "name": x["title"], "item": url}]},
    ]
    if x.get("faq"):
        graph.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in x["faq"]]})
    schema = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False) + "</script>\n"
    prijs_cta = (f'<p>Wil je dit structureel laten onderzoeken en testen? <a href="/prijzen/">Bekijk de prijzen</a>: de CRO Kickstart start vanaf {eur_nl(PRIJS["kickstart"])} per maand, en Start vanaf {eur_nl(PRIJS["start"])} per maand, maandelijks opzegbaar.</p>'
                 if slug in PRIJS_CTA else "")
    banner = f'<p style="background:var(--blue);color:var(--onblue);padding:12px 16px;border-radius:8px">Voorbeeld: deze insight verschijnt op {fmt_date(x["publish"])}. Deze pagina is niet vindbaar via zoekmachines of het overzicht.</p>' if preview else ""
    body = f'''<a class="back" href="/insights/">← Alle insights</a>
<header class="hero" style="padding-top:32px;padding-bottom:24px">{HERO_BG}<span class="meta">{fmt_date(x['date'])} · Door Roy van Hees</span><h1 class="case">{x['title']}</h1><p>{x['dek']}</p></header>
<section class="art">{banner}{"".join((f"<h2>{p[3:]}</h2>" if p.startswith("## ") else (p if p.startswith(("<ul", "<figure", "<div")) else f"<p>{p}</p>")) for p in enhance_body(slug, x['body']))}{steps_html}{tool_html}{prijs_cta}</section>
{faq_html}<section class="art"><div class="byline"><img src="/assets/img/roy.jpg" alt="Roy van Hees" width="72" height="72" loading="lazy"><p><strong>Geschreven door <a href="/over-ons/">Roy van Hees</a></strong>, oprichter van Boldframe. Hij werkt al elf jaar in de e-commerce en doet tegenwoordig vooral onderzoek en A/B-tests voor webshops.</p></div></section>{build_signup()}'''
    desc = x["dek"] if len(x["dek"]) <= 160 else x["dek"][:157].rsplit(" ", 1)[0] + "…"
    desc = x.get("seo_desc", desc)
    return page(x.get("seo_title", x["title"]), desc, f"/voorbeeld/{slug}/" if preview else f"/insights/{slug}/", body, schema, noindex=preview)


THEMAS = [("beginnen", "Beginnen en kiezen"), ("onderzoek", "Klantonderzoek"), ("spelregels", "Spelregels voor testen"), ("cijfers", "Cijfers en meten"), ("praktijk", "Testresultaten en praktijk")]
THEMA_LABEL = dict(THEMAS)
# slug -> (hoofdthema, extra thema's). Elke nieuwe insight krijgt hier een hoofdthema.
INSIGHT_THEMA = {
    "checkout-optimaliseren-winkelwagen-afhakers": ("cijfers", ["onderzoek"]),
    "wat-kost-conversie-optimalisatie": ("beginnen", []),
    "testen-met-weinig-verkeer": ("spelregels", ["onderzoek"]),
    "meer-conversie-webshop": ("beginnen", []),
    "conversieratio-berekenen": ("cijfers", []),
    "koopmotieven-survey-webshop": ("onderzoek", []),
    "testduur-vooraf-bepalen": ("spelregels", []),
    "prijsvoordeel-productkaart-orderwaarde": ("praktijk", []),
    "heatmaps-webshop-funnel-breakdown": ("onderzoek", ["cijfers"]),
    "cro-is-meer-dan-conversieratio": ("beginnen", []),
    "confirmation-bias-ab-testen": ("spelregels", []),
    "geen-best-practices-webshop": ("spelregels", ["praktijk"]),
    "sticky-add-to-cart-test": ("praktijk", []),
    "black-friday-checklist-webshop": ("praktijk", []),
    "conversie-optimalisatie-audit": ("beginnen", ["onderzoek"]),
    "goede-conversieratio-webshop": ("cijfers", []),
    "loont-conversie-optimalisatie": ("beginnen", []),
    "hoeveel-verkeer-om-te-testen": ("spelregels", []),
    "ai-verkeer-meten-in-ga4": ("cijfers", []),
    "ai-scan-landingspagina": ("onderzoek", []),
    "meertalige-ecommerce": ("praktijk", []),
}
BEGIN_HIER = ["wat-kost-conversie-optimalisatie", "meer-conversie-webshop", "testen-met-weinig-verkeer"]


def tool_label(tool):
    tool = tool or ""
    if tool == "prioriteren":
        return "Rekentool en download"
    if tool in ("surveygen", "prompt"):
        return "Generator"
    if tool == "checklist" or tool.endswith("check"):
        return "Checklist"
    return "Rekentool"


def build_insights_index():
    def row(i, slug):
        x = INSIGHTS[slug]
        main, extra = INSIGHT_THEMA.get(slug, ("praktijk", []))
        keys = " ".join([main] + extra)
        badges = "".join(f'<em class="badge{" badge-main" if k == main else ""}">{THEMA_LABEL[k]}</em>' for k in [main] + extra)
        badges += f'<em class="badge badge-tool">{tool_label(x.get("tool", ""))}</em>'
        return f'<li data-reveal style="--d:{i}" data-thema="{keys}"><a class="row" href="/insights/{slug}/"><div class="rt"><h3>{x["title"]}</h3><div class="badges">{badges}</div></div><span>{fmt_date(x["date"])}</span></a></li>'
    by_date = sorted(LIVE_ORDER, key=lambda sl: INSIGHTS[sl]["date"], reverse=True)  # nieuwste bovenaan
    rows = "".join(row(i, slug) for i, slug in enumerate(by_date))
    used = {k for slug in LIVE_ORDER for k in [INSIGHT_THEMA.get(slug, ("praktijk", []))[0]] + INSIGHT_THEMA.get(slug, ("praktijk", []))[1]}
    chips = '<button type="button" class="chip is-on" data-f="all">Alles</button>' + "".join(f'<button type="button" class="chip" data-f="{k}">{v}</button>' for k, v in THEMAS if k in used)
    start = " · ".join(f'<a href="/insights/{s}/">{INSIGHTS[s]["title"]}</a>' for s in BEGIN_HIER if s in LIVE_ORDER)
    start_html = f'<p class="startline"><strong>Begin hier:</strong> {start}</p>' if start else ""
    body = f'''<header class="hero">{HERO_BG}<h1 style="font-size:clamp(36px,7vw,64px)">Insights.</h1><p>Wat we zien gebeuren in de markt, met steeds een tool erbij die je direct kunt gebruiken.</p></header>
<section class="art">{start_html}<div class="filters" id="insight-filters" role="group" aria-label="Filter op thema">{chips}</div><ul class="insight-list" id="insight-list">{rows}</ul></section>{mascots.idea()}{build_signup()}'''
    return page("Insights", "Wat Boldframe ziet gebeuren in de markt, met een tool om direct mee aan de slag te gaan.", "/insights/", body)


def mascot(kind, bubble=None, hippo=False, side="right"):
    """Bewegend poppetje in de stijl van de cartoons. kind: peek (kijkt over een rand), walk (loopt mee met scrollen), wave (zwaait)."""
    body_fill = "var(--blue)" if hippo else "#dcd7f5"
    face = ('<circle cx="51" cy="38" r="2.6" class="mc-pupil" fill="currentColor" stroke="none"/><circle cx="69" cy="38" r="2.6" class="mc-pupil" fill="currentColor" stroke="none"/>' if hippo else
            '<circle cx="51" cy="38" r="8"/><circle cx="69" cy="38" r="8"/><path d="M59 38h2"/><circle cx="51" cy="38" r="2.4" class="mc-pupil" fill="currentColor" stroke="none"/><circle cx="69" cy="38" r="2.4" class="mc-pupil" fill="currentColor" stroke="none"/>')
    shirt = '<text x="60" y="100" text-anchor="middle" class="mc-shirt">HiPPO</text>' if hippo else ""
    magnifier = '<g class="mc-glass"><circle cx="104" cy="104" r="13" fill="#f6f4f0"/><path d="M95 113l-9 9"/></g>' if kind == "walk" and not hippo else ""
    arms = ('<g class="mc-arm mc-al"><path d="M46 82L24 106"/></g><g class="mc-arm mc-ar"><path d="M74 82L96 106"/></g>')
    legs = '<g class="mc-leg mc-ll"><path d="M52 142V188l-8 2"/></g><g class="mc-leg mc-lr"><path d="M68 142V188l8 2"/></g>'
    vb = "0 0 120 122" if kind == "peek" else "0 0 120 196"
    svg = (f'<svg class="mc-svg" viewBox="{vb}" aria-hidden="true" focusable="false">{legs if kind != "peek" else ""}'
           f'<rect x="42" y="68" width="36" height="76" rx="16" fill="{body_fill}"/>{shirt}{magnifier if False else ""}{arms}'
           f'<circle cx="60" cy="38" r="24" fill="#f6f4f0"/>{face}<path class="mc-mouth" d="M52 49q8 7 16 0"/>{magnifier}</svg>')
    bub = f'<p class="mc-bubble">{bubble}</p>' if bubble else ""
    cls = f"mascot mc-{kind}" + (" mc-hippo" if hippo else "") + (" mc-left" if side == "left" else "")
    if kind == "peek":
        return f'<div class="{cls}" aria-hidden="true">{bub}<div class="mc-wall"><div class="mc-pop">{svg}</div></div></div>'
    if kind == "walk":
        return f'<div class="{cls}" aria-hidden="true"><div class="mc-track"><div class="mc-walker">{svg}</div></div></div>'
    return f'<div class="{cls}" aria-hidden="true">{bub}<div class="mc-pop">{svg}</div></div>'


def build_home():
    case_rows = "".join(
        f'<li data-reveal style="--d:{i}"><a class="row" href="/cases/{slug}/"><h3>{c["name"]}</h3><span>{c["sub"]}</span></a></li>'
        for i, (slug, c) in enumerate(CASES.items())
    ) + "".join(
        f'<li data-reveal style="--d:{i+len(CASES)}"><div class="row"><h3>{n}</h3><span>Case volgt</span></div></li>'
        for i, n in enumerate(CASES_COMING_SOON)
    )
    # nieuwste bovenaan, zeven zichtbaar; de rest staat op de insights-pagina
    home_insights = sorted(LIVE_ORDER, key=lambda sl: INSIGHTS[sl]["date"], reverse=True)[:7]
    insight_rows = "".join(
        f'<li data-reveal style="--d:{i}"><a class="row" href="/insights/{slug}/"><h3>{INSIGHTS[slug]["title"]}</h3><span>{fmt_date(INSIGHTS[slug]["date"])}</span></a></li>'
        for i, slug in enumerate(home_insights)
    ) + f'<li class="more-li" data-reveal style="--d:7"><a class="row more" href="/insights/"><h3>Meer lezen: alle insights</h3><span>→</span></a></li>'
    body = f'''<header class="hero hero-home">{HERO_ART_BIG}<h1>Van kliks naar klanten.</h1><p>Ik help Shopify- en WooCommerce-webshops aan meer omzet uit het verkeer dat je al hebt.</p><ul class="hero-list"><li>Onderzoek naar jouw klanten</li><li>Verbeteringen die ik zelf doorvoer</li><li>A/B-tests bij genoeg bestellingen</li></ul><a class="btn" href="#afspraak">Plan je gratis quickscan</a><p class="hero-sub"><a href="/werkwijze/">Bekijk onze werkwijze →</a></p></header>
{build_logo_wall()}
{mascots.thumbs()}
<section class="who"><div class="about"><img class="about-photo" src="/assets/img/roy.jpg" alt="Roy van Hees, oprichter van Boldframe" width="190" height="190" data-reveal><div><h2 data-reveal>Wie werkt er aan jouw webshop?</h2>
<p class="lead" data-reveal style="max-width:66ch">Ik, Roy. Ik werk al elf jaar in e-commerce, begon als webshopbouwer en richt me nu volledig op onderzoek en conversie-optimalisatie. Ik neem maximaal drie nieuwe webshops per maand aan en zeg dus vaker nee dan een bureau, zodat er altijd tijd is voor jouw project. Alle inzichten en testresultaten blijven van jou. <a href="/over-ons/">Meer over mij →</a></p></div></div></section>
<section><h2 data-reveal>Cases</h2><p class="lead" data-reveal>Open een case om te zien wat we testten, waarom, en wat het opleverde. <a href="/cases/">Alle cases →</a></p><ul class="list">{case_rows}</ul></section>
{build_testimonials()}
{build_branches_section()}
{mascot('peek','Psst: maandelijks opzegbaar.')}
<section><h2 data-reveal>Prijzen</h2><p class="lead" data-reveal>Een vast bedrag per maand, maandelijks opzegbaar, vanaf {eur_nl(PRIJS["start"])}. <a href="/prijzen/">Bekijk de drie niveaus →</a></p></section>
<section><h2 data-reveal>Insights</h2><p class="lead" data-reveal>Wat we zien gebeuren in de markt, met een tool om direct mee aan de slag te gaan. <a href="/insights/">Alle insights →</a></p><ul class="insight-list">{insight_rows}</ul></section>{build_signup()}'''
    return page("Van kliks naar klanten", "Conversie-optimalisatie voor DTC- en B2C-webshops, vooral Shopify en WooCommerce. Eerst onderzoek naar je klanten, dan verbeteringen en A/B-tests, geen onderbuikgevoel.", "/", body)


def build_stub(title, path):
    body = f'''<header class="hero"><h1 class="case">{title}</h1><p>Deze pagina is nog in opbouw. Neem gerust contact op als je hier specifieke content voor wilt.</p></header>'''
    return page(title, f"{title} — Boldframe", path, body)


def faq_schema(faq):
    plain = lambda t: re.sub(r"<[^>]+>", "", t)
    data = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in faq]}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>\n"


def build_llms():
    base = SITE_URL.rstrip("/")
    lines = ["# Boldframe", "", "> Boldframe doet data-gedreven conversie-optimalisatie (CRO) met A/B-tests voor webshops, gevestigd in Maassluis. Oprichter: Roy van Hees.", "", "## Pagina's",
             f"- [Diensten]({base}/diensten/): het Webshop Groei-Traject en veelgestelde vragen",
             f"- [Webshop verhuizen]({base}/diensten/webshop-verhuizen/): je webshop verhuizen naar Shopify of WooCommerce, op basis van onderzoek",
             f"- [Prijzen]({base}/prijzen/): drie niveaus met een vast maandbedrag, maandelijks opzegbaar",
             f"- [Werkwijze]({base}/werkwijze/): onderzoek, hypothese, A/B-test en implementatie",
             f"- [Cases]({base}/cases/): resultaten van Ecodor, Bidet.nl, Petite Zara en Schuurman, uitgedrukt in multipliers",
             f"- [Onderzoek]({base}/onderzoek/): de onderzoeksmethoden van Boldframe",
             f"- [7E-scan]({base}/onderzoek/7e-scan/): heuristische analyse met concurrentievergelijking, met gratis sjabloon",
             f"- [Google Scholar]({base}/onderzoek/google-scholar/): wetenschappelijk onderzoek gebruiken voor je webshop, met gratis bronnenlogboek",
             f"- [Over ons]({base}/over-ons/)", "", "## Insights"]
    for slug in LIVE_ORDER:
        lines.append(f"- [{INSIGHTS[slug]['title']}]({base}/insights/{slug}/): {re.sub(r'<[^>]+>', '', INSIGHTS[slug]['dek'])}")
    lines += ["", "## Contact", "- E-mail: roy@boldframe.nl", "- Telefoon: +31 6 37617728"]
    # Engelse versie van de site (onder /en/): zelfde inhoud, vertaald via i18n/en.json
    T = lambda x: BeautifulSoup(i18n.tr(x) or x, "html.parser").get_text()
    en = lambda pth: base + i18n.en_path(pth)
    lines += ["", "# Boldframe (English)", "", "> Boldframe does data-driven conversion optimisation (CRO) with A/B tests for online stores, based in Maassluis, the Netherlands. Founder: Roy van Hees. The English version of this site lives under /en/.", "", "## Pages",
              f"- [Services]({en('/diensten/')}): the Online Store Growth Programme and frequently asked questions",
              f"- [Migrate your online store]({en('/diensten/webshop-verhuizen/')}): moving your store to Shopify or WooCommerce, based on research",
              f"- [Pricing]({en('/prijzen/')}): three levels with a fixed monthly fee, cancellable monthly",
              f"- [Process]({en('/werkwijze/')}): research, hypothesis, A/B test and implementation",
              f"- [Cases]({en('/cases/')}): results for Ecodor, Bidet.nl, Petite Zara and Schuurman, expressed as multipliers",
              f"- [Research]({en('/onderzoek/')}): Boldframe’s research methods",
              f"- [7E scan]({en('/onderzoek/7e-scan/')}): heuristic analysis with competitor comparison, with a free template",
              f"- [Google Scholar]({en('/onderzoek/google-scholar/')}): using scientific research for your online store, with a free source log",
              f"- [About us]({en('/over-ons/')})", "", "## Insights"]
    for slug in LIVE_ORDER:
        lines.append(f"- [{T(INSIGHTS[slug]['title'])}]({en('/insights/' + slug + '/')}): {T(re.sub(r'<[^>]+>', '', INSIGHTS[slug]['dek']))}")
    lines += ["", "## Contact", "- Email: roy@boldframe.nl", "- Phone: +31 6 37617728"]
    return "\n".join(lines) + "\n"


def build_diensten():
    steps_html = "".join(
        f'<li data-reveal style="--d:{i}"><span class="num">{i+1}</span><div><h3>{icon(k)}{t}</h3><p>{d}</p></div></li>'
        for i, (t, k, d) in enumerate(DIENSTEN_STEPS)
    )
    challenges_html = "".join(
        f'<div data-reveal style="--d:{i}">{icon(k)}<h3>{t}</h3><p>{d}</p></div>'
        for i, (t, k, d) in enumerate(DIENSTEN_CHALLENGES)
    )
    faq_html = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in DIENSTEN_FAQ)
    body = f'''<header class="hero">{HERO_BG}<h1 class="case">Conversie-optimalisatie, geen giswerk.</h1><p>Je advertenties trekken bezoekers, maar als je landingspagina's en checkout ze niet vasthouden, betaal je voor verkeer dat nooit klant wordt. Wij herstellen die correlatie tussen advertentie en landingspagina met data-gedreven A/B-tests.</p></header>
<section><h2 data-reveal>Het Webshop Groei-Traject</h2><p class="lead" data-reveal>Meer rendement uit de bezoekers die je al hebt. Een hoge klikfrequentie is waardeloos als je checkout de verkoop blokkeert. Daarom onderzoeken we wat bezoekers echt tegenhoudt en meten we het effect van elke aanpassing met A/B-tests.</p>
<div class="facts"><div data-reveal style="--d:0"><h3>Aanpak</h3><p>Onderzoek, A/B-tests en implementatie in één traject.</p></div><div data-reveal style="--d:1"><h3>Start</h3><p>Gratis quickscan in 4 tot 5 werkdagen.</p></div><div data-reveal style="--d:2"><h3>Capaciteit</h3><p>Maximaal 3 nieuwe shops per maand, voor diepgang per klant.</p></div></div>
<p><a class="btn" href="#afspraak">Plan je gratis quickscan</a></p></section>
{build_branches_section(id_attr="")}
<section><h2 data-reveal>Voor wie dit werkt</h2><div class="callout" data-reveal><p class="lead" style="max-width:66ch">Wij werken met een doorlopend testprogramma: geen losse optimalisaties, maar een reeks onderbouwde experimenten die samen een strategie vormen. Dat werkt voor webshops met genoeg verkeer om betrouwbaar te testen, en die bereid zijn te leren van elke uitkomst, ook als een test verliest.</p>
<p class="lead" style="max-width:66ch;margin-top:14px">Conversie-optimalisatie (CRO) is voor ons meer dan het verhogen van een conversieratio. We sturen op omzet, op de juiste boodschap richting klanten en op een roadmap met doelen en metrics. <a href="/insights/cro-is-meer-dan-conversieratio/">Lees waarom CRO meer is dan conversieratio →</a></p></div></section>
<section><h2 data-reveal>Waar we conversie-lekken vinden</h2><p class="lead" data-reveal>Herkenbaar? Dit zijn de signalen waarmee webshopondernemers meestal bij ons aankloppen.</p>
<div class="facts">{challenges_html}</div></section>
{onderzoek_tags_html()}
<section><h2 data-reveal>Onze werkwijze</h2><p class="lead" data-reveal>Van vermoeden naar bewijs, in vier stappen — dezelfde stappen die je terugziet in elke testtijdlijn bij onze <a href="/cases/">cases</a>. <a href="/werkwijze/">Lees de volledige werkwijze →</a></p>
<ul class="steps">{steps_html}</ul></section>
<section><h2 data-reveal>Vastzitten op een verouderd platform?</h2><p class="lead" data-reveal style="max-width:66ch">Draait je webshop op een systeem dat je beperkt, zoals JouwWeb, Lightspeed of OpenCart? Dan verhuizen we je shop naar WooCommerce of Shopify, en beginnen we met onderzoek naar je klanten. <a href="/diensten/webshop-verhuizen/">Lees hoe we een webshop verhuizen →</a></p></section>
<section><h2 data-reveal>Wat kost het?</h2><p class="lead" data-reveal style="max-width:66ch">Een vast bedrag per maand, maandelijks opzegbaar, vanaf {eur_nl(PRIJS["start"])}. Drie niveaus, afhankelijk van het aantal bestellingen van je webshop. <a href="/prijzen/">Bekijk wat je krijgt →</a></p></section>
{mascots.faq()}
<section><h2 data-reveal>Veelgestelde vragen</h2><div class="faq">{faq_html}</div></section>'''
    return page(
        "Diensten",
        "Data-gedreven conversie-optimalisatie voor MKB-webshops: het Webshop Groei-Traject van Boldframe.",
        "/diensten/",
        body,
        faq_schema(DIENSTEN_FAQ),
    )


VERHUIZEN_REASONS = [
    ("Storingen en downtime", "clock", "De shop ligt er weleens uit, en je kunt er zelf niets aan doen."),
    ("Weinig hulp", "phone", "Ontevreden over klantenservice, ondersteuning en de beschikbare informatie en documentatie van het oude platform."),
    ("Beperkte mogelijkheden", "tool", "Maar weinig ruimte voor eigen functionaliteit."),
    ("Slecht meten", "search", "Je kunt niet goed zien wat je advertenties opleveren, of hoe bezoekers zich door de site bewegen."),
    ("Geen koppelingen", "cart", "Geen koppeling met een voorraadsysteem, boekhoudsysteem of verzendsysteem."),
]
VERHUIZEN_STEPS = [
    ("Kennismaking", "calendar", "We plannen een gesprek om te ontdekken waar je nu tegenaan loopt, welke functies je graag zou hebben in de nieuwe shop en wat je van de verhuizing verwacht."),
    ("Advies en offerte", "target", "Daarna volgt een advies of de nieuwe shop op WooCommerce of Shopify wordt gebouwd. Hierbij hoort een offerte met een inschatting van het aantal uren dat de verhuizing kost."),
    ("Onderzoek", "search", "Bij akkoord starten we met uitgebreid onderzoek naar je bedrijf en wat de site moet kunnen. Daarna onderzoeken we je klanten: hoe ze de webshop nu ervaren, wat ze verwachten, wat hun motivaties en twijfels zijn. Dat doen we met data uit GA4, een complete funnel breakdown van de huidige site met heatmaps en sessie-opnames, en een reviewanalyse. We bekijken ook wat marktleiders in je branche aanbieden en wat jij mogelijk mist."),
    ("Bouwplan en ontwerp", "palette", "Het onderzoek leidt tot een bouwplan en een concrete planning. Daarna ontwerpen we alle belangrijke pagina’s en bekijken we de hele klantreis. We bespreken het ontwerp en verantwoorden onze keuzes. Zo eindig je niet met een standaard template, maar met een site die zich richt op jouw klanten en de juiste woorden gebruikt."),
    ("Bouwen", "bolt", "De nieuwe shop bouwen we op de achtergrond, terwijl je huidige site gewoon live blijft staan op het oude platform. Tijdens de bouw houden we je wekelijks via een kort mailtje op de hoogte, en er zijn meerdere overlegmomenten om de site waar nodig bij te sturen."),
    ("Livegang en aftercare", "check", "Zodra de site akkoord is, gaan we live. Je shop is dan een paar minuten tot maximaal enkele uren niet bereikbaar. We kiezen samen een gunstig moment. Daarna volgt een afgesproken ondersteuningsfase. We spreken de verantwoordelijkheden voor het onderhoud af en nemen je medewerkers mee in een korte workshop over het nieuwe platform."),
]
VERHUIZEN_RESEARCH = [
    ("Analytics van de huidige site", "Bezoekers bladeren door lange lijsten en zoeken veel, maar vinden niet snel wat ze zoeken.", "Filters op prijs, formaat en soort, en een zoekfunctie met een formulier als er niets wordt gevonden."),
    ("Google-reviews", "Klanten kopen vanwege de persoonlijke aandacht van de eigenaar. Twijfel over het formaat wordt nu persoonlijk weggenomen, met een filmpje via WhatsApp.", "De eigenaar als gezicht, het formaat altijd zichtbaar, en bij dure stukken een persoonlijke route met een videoafspraak."),
    ("Foutmeldingen in de data", "Bezoekers komen op een foutpagina terecht als een uniek stuk is uitverkocht.", "Uitverkochte producten blijven online, met automatisch gekozen soortgelijke producten."),
    ("Wetenschappelijk onderzoek", "Bij unieke, tastbare stukken draait het om twijfel wegnemen over formaat, materiaal en echtheid, en om de persoon en het verhaal erachter.", "Formaatbeelden bij de dure stukken, de eigenaar met foto en naam, en eerlijk tonen dat een stuk uniek is, zonder nep-haast."),
    ("Voorbeelden uit het buitenland", "Bij internationale winkels in unieke interieurstukken staan foto’s, formaat en een persoonlijke route bij dure stukken overal centraal. Op de huidige site ontbreken ze alle drie.", "Grote foto’s, het formaat altijd zichtbaar en een route om persoonlijk contact op te nemen."),
]
VERHUIZEN_STATS = [("97", "Google-reviews gelezen en ingedeeld"), ("24", "Instagram-posts geanalyseerd"), ("8", "principes uit wetenschappelijk onderzoek"), ("2", "voorbeelden uit het buitenland"), ("5", "klanttypen als eerste aanname")]
VERHUIZEN_SOURCES = [("1", "Webshopdata", "Google Analytics en WooCommerce"), ("2", "Klanten", "Google-reviews en Instagram"), ("3", "Literatuur", "Principes uit onderzoek naar online kopen van unieke stukken"), ("4", "Voorbeelden", "Internationale winkels in unieke interieurstukken")]
VERHUIZEN_TYPES = ["De dromer", "De interieurstyler", "De cadeaukoper", "De vaste klant", "De zakelijke klant"]
VERHUIZEN_FROM = ["Lightspeed eCom", "CCV Shop", "JouwWeb", "Mijnwebwinkel", "Wix", "Squarespace", "OpenCart", "PrestaShop", "Gambio", "Oudere Magento"]
VERHUIZEN_INTEGRATIONS = [("Boekhouding", "check"), ("Voorraadsysteem", "cart"), ("Verzending en pakketdiensten", "bolt"), ("Data-analysetools", "search")]
VERHUIZEN_SHOPIFY = [
    "Webshops waar blogberichten en losse pagina’s een klein deel zijn en het vooral om de producten draait",
    "Goede integraties met social media",
    "Makkelijk te onderhouden door je eigen personeel",
    "Een AI-assistent voor kleine wijzigingen en eenvoudige verkoopanalyses",
    "Mogelijk een volwaardig kassasysteem voor een fysieke winkel",
    "Sterke B2B-functionaliteit, bijvoorbeeld een dealerkorting voor een selectie klanten",
]
VERHUIZEN_WOO = [
    "Webshops met veel custom functies",
    "Veel blogberichten en pagina’s rond de webshop, dus een content-heavy website",
    "Meertalig op meerdere domeinen vanuit één CMS",
    "Volledige vrijheid in hoe de shop werkt en eruitziet",
]
VERHUIZEN_WOO_NOTE = "Goed om te weten: de leercurve is doorgaans iets groter en de technische eisen zijn hoger, omdat de shop op een server staat waarvoor jij verantwoordelijk bent. Wij ondersteunen daarbij en werken samen met hostingpartijen die je site in de lucht houden, de beveiliging monitoren en updates uitvoeren."
VERHUIZEN_EXAMPLES = [
    ("Ecodor", "ecodor.png", "OpenCart", "WooCommerce", "Ecodor koos voor WooCommerce vanwege de meertaligheid: vanuit één CMS is de webshop in 19 talen en op evenveel domeinen beschikbaar.", "/cases/ecodor/"),
    ("De Gaafste Winkel", "de-gaafste-winkel.png", "WooCommerce", "WooCommerce, nieuw thema", "Een frisse, gebruiksvriendelijke uitstraling en een betere mobiele ervaring, op basis van onderzoek naar de klanten van de shop.", None),
    ("Spooq the Label", "spooq.png", "WooCommerce", "Shopify", "Een fashion shop die vanuit één CMS zowel particuliere als zakelijke klanten wil bedienen. Daarom kozen we voor Shopify en de ingebouwde B2B-functionaliteit.", None),
    ("Charming Couture", "charming-couture.png", "JouwWeb", "Shopify", "De site liep tegen de beperkingen van JouwWeb aan. Beter meten wat advertenties opleveren, makkelijk zelf beheren en goed koppelen met social media. Voor het atelier kan later een kassasysteem aan de voorraad worden gekoppeld. Lancering begin 2027.", None),
]


def verhuizen_logo(name, f):
    if os.path.exists(os.path.join(ROOT, "assets/img/logos", f)):
        return f'<img class="vlogo-img" src="/assets/img/logos/{f}" alt="{name}" loading="lazy">'
    return ""


VERHUIZEN_FAQ = [
    ("Verlies ik mijn Google-posities bij een verhuizing?", "We beschermen je posities door in de onderzoeksfase de nodige metingen te starten, exports te maken van je Google-rankings en de content die voor je ranking van belang is over te nemen op de nieuwe site. Waar nodig sturen we oude pagina’s door naar de nieuwe pagina’s."),
    ("Hoe lang is mijn webshop niet bereikbaar?", "De nieuwe shop bouwen we op de achtergrond, terwijl je huidige site live blijft. Bij de livegang is je webshop een paar minuten tot maximaal enkele uren niet bereikbaar. We kiezen samen een gunstig moment, zodat je de volgende dag gewoon gebruik kunt maken van de nieuwe site."),
    ("Wat gebeurt er met mijn oude webshop?", "De oude webshop kan vaak nog op een subdomein worden bewaard als archief. Daar kun je na de livegang nog naar terugkeren om informatie of frontend-layouts opnieuw te bekijken."),
    ("Wat kost een verhuizing?", "Na de kennismaking maken we een offerte. De prijs hangt vooral af van de grootte van de website: het aantal producten, pagina’s, blogberichten en custom functionaliteiten. Hoe omvangrijker, hoe meer tijd de verhuizing kost en hoe hoger de offerte."),
]


def build_verhuizen():
    reasons_html = "".join(f'<div data-reveal style="--d:{i}">{icon(k)}<h3>{t}</h3><p>{d}</p></div>' for i, (t, k, d) in enumerate(VERHUIZEN_REASONS))
    steps_html = "".join(
        f'<li data-reveal style="--d:{i}"><span class="num">{i+1}</span><div><h3>{icon(k)}{t}</h3><p>{d}</p></div></li>'
        for i, (t, k, d) in enumerate(VERHUIZEN_STEPS)
    )
    flow_rows = "".join(
        f'<div class="flow-row" data-reveal style="--d:{i}"><div><span class="flow-label">Wat we onderzochten</span><b>{a}</b></div><div><span class="flow-label">Wat we zagen</span><p>{b}</p></div><div><span class="flow-label">Wat het ontwerp doet</span><p>{c}</p></div></div>'
        for i, (a, b, c) in enumerate(VERHUIZEN_RESEARCH)
    )
    stats_html = "".join(f'<div data-reveal style="--d:{i}"><h3>{n}</h3><p>{t}</p></div>' for i, (n, t) in enumerate(VERHUIZEN_STATS))
    src_html = "".join(f'<div class="src" data-reveal style="--d:{i}"><span class="num">{n}</span><h3>{t}</h3><p>{d}</p></div>' for i, (n, t, d) in enumerate(VERHUIZEN_SOURCES))
    types_html = "".join(f"<li>{t}</li>" for t in VERHUIZEN_TYPES)
    from_chips = "".join(f"<li>{x}</li>" for x in VERHUIZEN_FROM)
    ticks = lambda items: "".join(f"<li>{x}</li>" for x in items)
    int_chips = "".join(f'<li>{icon(k)}{t}</li>' for t, k in VERHUIZEN_INTEGRATIONS)
    ex_html = ""
    for i, (name, f, a, b, txt, href) in enumerate(VERHUIZEN_EXAMPLES):
        lg = verhuizen_logo(name, f)
        more = f' <a href="{href}">Lees de case →</a>' if href else ""
        ex_html += f'<article class="vcard" data-reveal style="--d:{i}">{('<div class="vlogo">' + lg + '</div>') if lg else ""}<h3>{name}</h3><p class="vroute"><span>{a}</span><i aria-hidden="true">→</i><span>{b}</span></p><p>{txt}{more}</p></article>'
    also = "".join(
        f'<img src="/assets/img/logos/{f}" alt="{n}" loading="lazy">' for n, f in (("Drempelhulp", "drempelhulp.png"), ("Hulpmiddelenspecialist.nl", "hulpmiddelenspecialist.png"))
    )
    q, qn, qr = TESTIMONIALS[0]
    faq_html = "".join(f"<details><summary>{q_}</summary><p>{a_}</p></details>" for q_, a_ in VERHUIZEN_FAQ)
    body = f'''<header class="hero">{HERO_BG}<h1 class="case">Webshop verhuizen, op basis van onderzoek.</h1><p>Zit je webshop vast op een verouderd platform en wil je doorgroeien? Wij bouwen je nieuwe shop in WooCommerce of Shopify, en beginnen met onderzoek naar je klanten, zodat je niet het oude systeem kopieert.</p><p><a class="btn" href="#afspraak">Plan een kennismaking</a></p></header>
<section><h2 data-reveal>Voor wie</h2>
<p class="lead" data-reveal style="max-width:66ch">Wij spreken veel webshopeigenaren die een aantal jaar geleden hebben gekozen voor een bepaald e-commercesysteem. Misschien was de webshop toen nog een uitprobeersel, maar inmiddels wordt er meer op de webshop ingezet. Toch komt het verhuizen naar een platform dat beter bij het bedrijf past en meer toestaat, qua nieuwste technieken, koppelingen en gebruiksvriendelijkheid voor klanten, er maar niet van. En waar begin je? Hoe weet je of je webshop na een migratie beter, of in ieder geval net zo goed, gaat presteren als voorheen?</p>
<p class="lead" data-reveal style="max-width:66ch">Daar ondersteunen wij bij. We helpen bedrijven die op dit moment vastzitten in een relatief verouderd systeem en de ambitie hebben om door te groeien. Van verouderde webshops die zijn gebouwd op bijvoorbeeld Lightspeed eCom, CCV Shop, JouwWeb, Mijnwebwinkel, Wix, Squarespace, OpenCart, PrestaShop, Gambio of een oudere Magento-installatie bouwen we op een onderzoeksgedreven manier een nieuwe shop in WooCommerce of Shopify. Afhankelijk van wat jij nodig hebt, kiezen we het platform dat het beste past.</p>
<div class="mig" data-reveal><div class="mig-from"><p class="u-label">Van</p><ul>{from_chips}</ul></div><div class="mig-arrow" aria-hidden="true">→</div><div class="mig-to"><p class="u-label">Naar</p><ul><li>WooCommerce</li><li>Shopify</li></ul></div></div></section>
<section><h2 data-reveal>Waarom shops verhuizen</h2><p class="lead" data-reveal>Dit horen we het vaakst van shopeigenaren die naar een ander platform willen.</p>
<div class="tiles">{reasons_html}</div></section>
<section><h2 data-reveal>Zo verhuizen we je webshop</h2>
<p class="lead" data-reveal style="max-width:66ch">Wij helpen bij het compleet verhuizen van de oude site naar een nieuw platform. De nieuwe website bouwen we op de achtergrond, en op de dag dat hij klaar is zetten we hem live op het domein waar je oude webshop stond. De oude webshop kan vaak nog op een subdomein worden bewaard als archief, waar je na de livegang nog naar terug kunt om bepaalde informatie of frontend-layouts opnieuw te bekijken.</p>
<p class="lead" data-reveal style="max-width:66ch">Een verhuizing is niet niks en er komt veel bij kijken. Niet alleen moet alle product- en collectie- of categorie-informatie over worden genomen en op de juiste manier worden gestructureerd. Het is ook ontzettend belangrijk dat je geen of zo min mogelijk ranking verliest in bijvoorbeeld Google. De werkwijze gaat als volgt.</p>
<ol class="steps">{steps_html}</ol>
<div class="callout" data-reveal><h3>Na de oplevering</h3><p>Na de volledige oplevering kun jij, of indien zo afgesproken wij, gebruikmaken van het nieuwe platform. Daar kunnen gebruikersmetingen worden gestart om te onderzoeken hoe je klanten de nieuwe website ervaren. Op basis daarvan ontdekken we thema’s om te verbeteren. Hiervoor bieden we een apart onderzoekstraject en implementatietraject aan, zodat je webshop ook na de lancering steeds verder verbetert. Een webshop is nooit helemaal af, en je concurrentie staat ook niet stil.</p></div></section>
<section id="onderzoek-voorbeeld"><h2 data-reveal>Zo ziet het onderzoek eruit</h2>
<p class="lead" data-reveal style="max-width:66ch">Voordat we een pagina ontwerpen, onderzoeken we de shop, de klanten en de branche. Hieronder zie je een verkort voorbeeld uit het project voor <strong>De Gaafste Winkel</strong>, een verhuizing van een WooCommerce-thema naar een nieuw WooCommerce-thema dat beter past bij de klanten: wat we onderzochten, wat we zagen en wat dat in het ontwerp verandert. Het is een voorbeeld van onze werkwijze, geen resultaat.</p>
<div class="facts proof statstrip" data-reveal style="grid-template-columns:repeat(auto-fit,minmax(150px,1fr));margin-top:28px">{stats_html}</div>
<div class="srcflow" data-reveal>{src_html}<div class="src-out"><span class="u-label">Het resultaat</span><h3>Een ontwerp dat uit deze bronnen volgt</h3><p>Mobiel eerst, op WooCommerce met het WoodMart-thema.</p></div></div>
<h3 data-reveal style="margin-top:36px">Van onderzoek naar ontwerpkeuze</h3>
<div class="flow">{flow_rows}</div>
<h3 data-reveal style="margin-top:36px">Vijf soorten klanten</h3>
<p class="lead" data-reveal style="max-width:66ch">Uit de reviews en Instagram halen we eerste aannames over soorten klanten. Dat zijn hypotheses die we in gesprekken met de klant toetsen.</p>
<ul class="chips" data-reveal>{types_html}</ul>
<p class="lead" data-reveal style="max-width:66ch;margin-top:32px">Bij weinig data zijn de bevindingen richtingen en geen bewijs. We toetsen ze daarom in gesprekken met de klant. De oude site één op één overzetten doen we niet.</p></section>
<section><h2 data-reveal>Shopify of WooCommerce</h2>
<p class="lead" data-reveal style="max-width:66ch">We bouwen nieuwe webshops op twee platformen. Welk platform het beste past bij jouw bedrijf bepalen we samen in een eerste kennismakingsgesprek.</p>
<div class="platforms">
<div class="plat" data-reveal><h3>Shopify</h3><p class="plat-for">Past vaak bij: producten centraal</p><ul class="vticks">{ticks(VERHUIZEN_SHOPIFY)}</ul></div>
<div class="plat" data-reveal style="--d:1"><h3>WooCommerce</h3><p class="plat-for">Past vaak bij: maatwerk en content</p><ul class="vticks">{ticks(VERHUIZEN_WOO)}</ul><p class="plat-note">{VERHUIZEN_WOO_NOTE}</p></div>
</div>
<div class="callout slim" data-reveal><p>Zijn we samenwerkingspartner van een hostingpartij waar je shop naartoe verhuist, dan ontvangen wij daarvoor een commissie. We vertellen je dat altijd vooraf, en de keuze is aan jou.</p></div></section>
<section><h2 data-reveal>Koppelingen</h2>
<p class="lead" data-reveal style="max-width:66ch">Samen bepalen we in het offertetraject welke koppelingen je in een ideaal scenario zou willen hebben. Dat inventariseren we, en we bepalen samen wie tijdens de bouw verantwoordelijk is voor het aanleggen van die verbindingen. Dit kunnen we faciliteren, maar we moeten er mogelijk intensief over overleggen met jou, je boekhouder of andere stakeholders, omdat deze koppelingsregels heel nauw verbonden zijn met hoe jouw bedrijf werkt.</p>
<ul class="chips" data-reveal>{int_chips}</ul></section>
<section><h2 data-reveal>Voorbeelden</h2><p class="lead" data-reveal>Een korte blik op wat we hebben gedaan en waarom het platform steeds anders was.</p>
<div class="vgrid">{ex_html}</div>
<div class="valso" data-reveal><span>Dezelfde soort verhuizing, van WooCommerce-site naar nieuwe WooCommerce-site, deden we ook voor</span>{also}</div>
<figure class="pull" data-reveal><blockquote>{q}</blockquote><figcaption><b>{qn}</b>, {qr}</figcaption></figure></section>
<section><h2 data-reveal>Wat kost het?</h2>
<p class="lead" data-reveal style="max-width:66ch">Na de kennismaking maken we een offerte. De prijs hangt vooral af van de grootte van de website: hoeveel producten, pagina’s, blogberichten, custom functionaliteiten en andere benodigdheden het gaat om. Hoe omvangrijker, hoe meer tijd de verhuizing kost en hoe hoger de offerte uitvalt.</p>
<p><a class="btn" href="#afspraak">Plan een kennismaking</a></p></section>
<section><h2 data-reveal>Veelgestelde vragen</h2><div class="faq">{faq_html}</div></section>'''
    return page(
        "Webshop verhuizen",
        "Je webshop verhuizen naar Shopify of WooCommerce, op basis van onderzoek naar je klanten. Voor webshops op een verouderd platform die willen doorgroeien.",
        "/diensten/webshop-verhuizen/",
        body,
        faq_schema(VERHUIZEN_FAQ),
    )


BLACKBOX_SVG = """<svg class="bbox-svg" viewBox="0 0 960 360" role="img" aria-label="Verkeer stroomt een blackbox in en bestellingen komen eruit; daarna gaat de doos open en zie je de funnel met afhakers">
<defs><path id="p1" d="M150 60 C 250 60, 270 160, 330 160"/><path id="p2" d="M150 140 C 240 140, 270 170, 330 175"/><path id="p3" d="M150 220 C 240 220, 270 190, 330 185"/><path id="p4" d="M150 300 C 250 300, 270 200, 330 200"/><path id="p5" d="M630 180 L 800 180"/></defs>
<g class="bb-src" font-size="15" font-weight="700" fill="#1800ad"><text x="20" y="65">Google</text><text x="20" y="145">Social</text><text x="20" y="225">Ads</text><text x="20" y="305">E-mail</text></g>
<g fill="none" stroke="#1800ad" stroke-opacity=".25" stroke-width="2"><use href="#p1"/><use href="#p2"/><use href="#p3"/><use href="#p4"/><use href="#p5"/></g>
<g fill="#1800ad">
<circle r="5"><animateMotion dur="3s" repeatCount="indefinite"><mpath href="#p1"/></animateMotion></circle>
<circle r="5"><animateMotion dur="3s" begin="1s" repeatCount="indefinite"><mpath href="#p1"/></animateMotion></circle>
<circle r="5"><animateMotion dur="3s" begin=".4s" repeatCount="indefinite"><mpath href="#p2"/></animateMotion></circle>
<circle r="5"><animateMotion dur="3s" begin="1.6s" repeatCount="indefinite"><mpath href="#p2"/></animateMotion></circle>
<circle r="5"><animateMotion dur="3s" begin=".8s" repeatCount="indefinite"><mpath href="#p3"/></animateMotion></circle>
<circle r="5"><animateMotion dur="3s" begin="2.1s" repeatCount="indefinite"><mpath href="#p3"/></animateMotion></circle>
<circle r="5"><animateMotion dur="3s" begin=".2s" repeatCount="indefinite"><mpath href="#p4"/></animateMotion></circle>
<circle r="5"><animateMotion dur="3s" begin="1.3s" repeatCount="indefinite"><mpath href="#p4"/></animateMotion></circle>
<circle r="6"><animateMotion dur="2.4s" begin=".5s" repeatCount="indefinite"><mpath href="#p5"/></animateMotion></circle>
<circle r="6"><animateMotion dur="2.4s" begin="2.2s" repeatCount="indefinite"><mpath href="#p5"/></animateMotion></circle>
</g>
<text x="810" y="170" font-size="15" font-weight="700" fill="#1800ad">Bestellingen</text><text x="810" y="200" font-size="13" fill="#1800ad">en omzet</text>
<rect x="330" y="60" width="300" height="240" rx="10" fill="#1800ad"/>
<g class="bb-closed"><text x="480" y="200" text-anchor="middle" font-size="110" font-weight="900" fill="#f6f4f0">?</text><text x="480" y="275" text-anchor="middle" font-size="16" font-weight="700" fill="#f6f4f0">Je webshop</text></g>
<g class="bb-open" fill="#f6f4f0" font-size="13" font-weight="700">
<rect x="346" y="74" width="268" height="212" rx="6" fill="#f6f4f0"/>
<g fill="#1800ad"><rect x="360" y="86" width="240" height="26" rx="3"/><rect x="360" y="122" width="200" height="26" rx="3" opacity=".85"/><rect x="360" y="158" width="160" height="26" rx="3" opacity=".7"/><rect x="360" y="194" width="130" height="26" rx="3" opacity=".55"/><rect x="360" y="230" width="110" height="26" rx="3" opacity=".4"/></g>
<text x="368" y="104" fill="#f6f4f0">Homepage</text><text x="368" y="140" fill="#f6f4f0">Categorie</text><text x="368" y="176" fill="#f6f4f0">Product</text><text x="368" y="212" fill="#f6f4f0">Winkelwagen</text><text x="368" y="248" fill="#f6f4f0">Afrekenen</text>
<g><rect x="528" y="158" width="78" height="26" rx="3" fill="#1800ad" fill-opacity=".12"/><text x="536" y="175" font-size="12" fill="#1800ad">twijfel?</text><rect x="498" y="194" width="108" height="26" rx="3" fill="#1800ad" fill-opacity=".12"/><text x="506" y="211" font-size="12" fill="#1800ad">info mist?</text><rect x="478" y="230" width="128" height="26" rx="3" fill="#1800ad" fill-opacity=".12"/><text x="486" y="247" font-size="12" fill="#1800ad">vertrouwen?</text></g>
</g>
</svg>"""

QUICKSCAN_SVG = """<svg class="bbox-svg qs-svg" viewBox="0 0 960 220" role="img" aria-label="De quickscan in vijf stappen: je deelt je shop, ik breng de funnel in kaart in Figma, doe een heuristische analyse, plak notities en thema’s en we bespreken het in een gesprek van 30 minuten">
<g fill="none" stroke="#1800ad" stroke-opacity=".25" stroke-width="3"><path id="qsl" d="M96 90 H864"/></g>
<path d="M288 28 V20 H672 V28" fill="none" stroke="#1800ad" stroke-width="2"/><text x="480" y="14" text-anchor="middle" font-size="17" font-weight="700" fill="#1800ad">4 tot 5 werkdagen</text>
<circle r="7" fill="#1800ad"><animateMotion dur="10s" repeatCount="indefinite" path="M96 90 H864"/></circle>
<g class="qs-n n1"><circle cx="96" cy="90" r="38"/><text x="96" y="100" text-anchor="middle" font-size="28" font-weight="900">1</text></g>
<g class="qs-n n2"><circle cx="288" cy="90" r="38"/><text x="288" y="100" text-anchor="middle" font-size="28" font-weight="900">2</text></g>
<g class="qs-n n3"><circle cx="480" cy="90" r="38"/><text x="480" y="100" text-anchor="middle" font-size="28" font-weight="900">3</text></g>
<g class="qs-n n4"><circle cx="672" cy="90" r="38"/><text x="672" y="100" text-anchor="middle" font-size="28" font-weight="900">4</text></g>
<g class="qs-n n5"><circle cx="864" cy="90" r="38"/><text x="864" y="100" text-anchor="middle" font-size="28" font-weight="900">5</text></g>
<g font-size="19" font-weight="700" fill="#1800ad" text-anchor="middle"><text x="96" y="160">Jij deelt</text><text x="96" y="184">je shop</text><text x="288" y="160">Funnel in</text><text x="288" y="184">kaart (Figma)</text><text x="480" y="160">Heuristische</text><text x="480" y="184">analyse</text><text x="672" y="160">Notities en</text><text x="672" y="184">thema’s</text><text x="864" y="160">Gesprek</text><text x="864" y="184">van 30 min</text></g>
</svg>"""

def build_landing():
    faq_src = {q: a for q, a in DIENSTEN_FAQ}
    faq_src.update({q: a for q, a in PRIJZEN_FAQ})
    faq_vragen = ["Moet ik mijn webbouwer ontslaan?", "Ik heb al andere marketingpartijen, werk jij hen niet tegen?", "Heb ik wel tijd om al die analyses door te nemen?",
                  "Vertraagt dit mijn site?", "Wanneer zie ik de eerste resultaten?", "Wat als een test geen winnaar oplevert?", "Waarom minimaal 500 bestellingen per maand?",
                  "Kan ik maandelijks opzeggen?", "Wat doen jullie niet?"]
    faq_html = "".join(f"<details><summary>{q}</summary><p>{faq_src[q]}</p></details>" for q in faq_vragen)
    garantie = faq_src["Garanderen jullie een stijging?"].replace("#garantie", "/prijzen/#garantie").replace("Bij Groei, en bij Start vanaf 1.000 bestellingen per maand, wel: haalt", "Onze garantie, bij Groei en bij Start vanaf 1.000 bestellingen per maand: haalt", 1)
    steps_html = "".join(
        f'''<li class="step-detail" data-reveal><div class="step-detail-head"><span class="num">{i+1}</span>{icon(k)}<h3>{t}</h3></div><p>{body}</p><p class="step-out"><strong>{out}</strong></p></li>'''
        for i, (t, k, body, out) in enumerate(WERKWIJZE_STEPS))
    klant_html = "".join(f'<div data-reveal style="--d:{i}">{icon(k)}<h3>{t}</h3><p>{d}</p></div>' for i, (t, k, d) in enumerate(WERKWIJZE_KLANT))
    stats_html = "".join(f'<div data-reveal style="--d:{i}"><b data-count="{v}" data-suffix="{sf}">{v}{sf}</b><span>{l}</span></div>' for i, (v, sf, l) in enumerate(OVER_ONS_STATS))

    def fig(src, alt, cap, w, h):
        return f'<figure data-reveal><img src="{src}" alt="{alt}" width="{w}" height="{h}" loading="lazy"><figcaption>{cap}</figcaption></figure>'
    gallery_items = ([
        fig("/assets/img/insights/funnel-breakdown-figma.jpg", "De funnel van Petite Zara in Figma, met heatmaps en notities", "De funnelkaart: homepage, categorie en productpagina in Figma, met heatmaps en notities waar de site beter kan. Zo ziet de quickscan eruit.", 1080, 971),
        fig("/assets/img/proces/pz-nulmeting-03.jpg", "De nulmeting uit een heuristische analyse", "De nulmeting uit een heuristische analyse: waar staat de shop nu?", 1067, 600),
        fig("/assets/img/proces/pz-benchmark-09.jpg", "Benchmark van een webshop tegen concurrenten", "De benchmark: score per onderdeel, naast drie concurrenten.", 1067, 600),
        fig("/assets/img/proces/pz-concepten-12.jpg", "Conceptideeën uit een heuristische analyse", "Per knelpunt een concreet idee, getoond op de echte pagina’s.", 1067, 600),
    ])
    tiers = "".join(prijzen_tier_html(t, i) for i, t in enumerate(PRIJZEN_TIERS))
    u_niveau = uitleg("Het aantal bestellingen bepaalt je niveau", [("Onder 500", "CRO Kickstart: vier maanden onderzoek en verbeteringen, zonder A/B-tests."), ("500 tot 2.000", "Start: gemiddeld één test per maand."), ("Vanaf 2.000", "Groei: 3 tot 4 tests per maand."), ("±5.000", "Partner: 4 tot 6 tests per maand.")], "Bestellingen per maand. Hoe meer bestellingen, hoe kleiner het effect dat we betrouwbaar kunnen meten.", reveal=True)
    u_uren = uitleg("Hoeveel werk ik voor je doe", [("30 tot 40 uur", "in totaal voor de CRO Kickstart, verdeeld over vier maanden."), ("8 tot 10 uur", "per maand voor Start.")], reveal=True)
    u_kort = uitleg("Boldframe in het kort", [("11 jaar", "ervaring in de e-commerce."), ("25+", "webshops geholpen met onderzoek, nieuwbouw en optimalisatie."), ("3", "nieuwe shops per maand, zodat ik er echt in kan duiken.")], reveal=True)
    u_qs = uitleg("De quickscan in het kort", [("Gratis", "en vrijblijvend."), ("4 tot 5 werkdagen", "tot de scan klaar is."), ("30 minuten", "om de bevindingen samen door te nemen.")], reveal=True)
    u_proof = uitleg("Het bewijs: volledige trajecten", [("Ecodor", "ruim 2 jaar samen."), ("Bidet.nl", "ruim 4 jaar samen."), ("Schuurman", "sinds september 2026.")], "Wat hieronder staat komt uit volledige trajecten van maanden of jaren. Het is geen uitkomst van de quickscan: dat is een eerste blik.", reveal=True)
    funnel_fig = fig("/assets/img/insights/funnel-breakdown-figma.jpg", "De funnel van Petite Zara in Figma, met heatmaps en notities", "Zo ziet een funnelkaart eruit: homepage, categorie en productpagina in Figma, met heatmaps en notities waar de site beter kan (voorbeeld: Petite Zara).", 1080, 971)
    gallery3 = "".join(gallery_items[1:])
    bidet_bars = "".join(f'<div class="bar" style="--w:{round(v/11*100)}%;--d:{i}"><span>{l}</span><i></i><b>{t}</b></div>' for i, (l, v, t) in enumerate([("2022", 1, "1×"), ("2024", 4, "4,0×"), ("2025", 7.7, "7,7×"), ("2026", 11, "11,0×")]))
    ecodor_bars = "".join(f'<div class="bar" style="--w:{round(v/8*100)}%;--d:{i}"><span>{l}</span><i></i><b>{t}</b></div>' for i, (l, v, t) in enumerate([("2024", 1, "1×"), ("2026 tot 13 dec.", 7.7, "7,7×"), ("2026 prognose", 8, "≈ 8×")]))
    squares = "".join(f'<i class="{"win" if i < 3 else "no"}"></i>' for i in range(6))
    body = f'''<header class="hero">{HERO_BG}<h1 class="case">Je webshop is een blackbox. Ik maak hem open.</h1><p>Er komt verkeer binnen en er komen bestellingen en omzet uit. Wat daar tussen gebeurt, weet je eigenlijk niet. Ik breng het in kaart en maak er een plan van.</p><p><a class="btn" href="#afspraak">Plan je gratis quickscan</a></p></header>
<section class="who"><div class="about"><img class="about-photo" src="/assets/img/roy.jpg" alt="Roy van Hees, oprichter van Boldframe" width="190" height="190" data-reveal><div><h2 data-reveal>Eén persoon, van onderzoek tot live</h2>
<p class="lead" data-reveal style="max-width:66ch">Ik werk al elf jaar in de e-commerce. Ik begon met het bouwen van webshops, vooral in WooCommerce en Shopify, en richt me inmiddels volledig op onderzoek en conversie-optimalisatie. Dat bouwen komt nog steeds van pas: ik weet wat er technisch kan en wat een aanpassing kost.</p>
<p class="lead" data-reveal style="max-width:66ch">Ik neem maximaal drie nieuwe webshops per maand aan, zodat ik niets laat liggen. <a href="/over-ons/">Meer over mij →</a></p></div></div></section>
<section>{u_kort}</section>
{build_logo_wall("Webshops waarvoor ik werk")}
<section><h2 data-reveal>Verkeer is duur. Wat gebeurt er daarna?</h2><p class="lead" data-reveal style="max-width:66ch">Het verkeer stroomt je site binnen en aan de andere kant komen er wat bestellingen en wat omzet uit. Voor de meeste webshops is wat daar tussen gebeurt een blackbox. Dat is volgens mij het grootste probleem bij de shops waar ik voor werk.</p>
<figure class="bbox" data-reveal>{BLACKBOX_SVG}<figcaption>Links komt verkeer binnen, rechts komen bestellingen uit. In de quickscan open ik de doos en zie je wat er daartussen gebeurt.</figcaption></figure></section>
<section><h2 data-reveal>Wat ik doe</h2><p class="lead" data-reveal style="max-width:66ch">Ik ontleed die blackbox en breng in kaart wat er gebeurt onder het verkeer dat binnenkomt. Daar maak ik een concreet actieplan van, met doelen: één concreet doel, de onderliggende doelen die dat ondersteunen en een plan om ze te halen. Dus geen losse experimenten hier en daar en geen knopkleurtjes. We onderzoeken echt wat er op de site gebeurt en leren er onderweg zoveel mogelijk van.</p>
<p class="lead" data-reveal style="max-width:66ch">Ik neem het hele proces in handen: van onderzoek, naar test, naar inbouwen in de site. Je hoeft er dus geen developer of bureau naast te zetten.</p></section>
<section id="quickscan"><h2 data-reveal>De gratis quickscan: een eerste blik in de blackbox</h2><p class="lead" data-reveal style="max-width:66ch">In de quickscan doe ik een eerste klantflow- en funnelcheck. Ik controleer of alle relevante informatie op het juiste moment getoond wordt, of de nodige vertrouwenssignalen naar voren komen en meer. In Figma breng ik de hele funnel in kaart en plak ik notities op de plekken waar de site volgens mij beter kan. Ik werk met een vast format voor een heuristische analyse, zodat de beoordeling objectief blijft.</p>
<figure class="bbox qs" data-reveal>{QUICKSCAN_SVG}<figcaption>De quickscan in vijf stappen. Het duurt ongeveer 4 tot 5 werkdagen.</figcaption></figure>
<div class="qs-get" data-reveal><div><h3>Je krijgt</h3><ul class="vticks"><li>De hele funnel in kaart in Figma, met notities</li><li>De bevindingen volgens een vast heuristisch format</li><li>De thema’s die verder onderzoek verdienen</li><li>Een gesprek van een half uur om alles door te nemen</li></ul></div><div><h3>Je krijgt niet</h3><ul class="ticks no"><li>Een lijst met verbeterpunten die gegarandeerd meer omzet oplevert</li><li>Een verplichting om daarna met mij verder te gaan</li></ul></div></div>
<figure class="funnelmap" data-reveal>{funnel_fig}</figure>
{u_qs}
<p><a class="btn" href="#afspraak">Plan je gratis quickscan</a></p></section>
<section>{u_proof}</section>
<section id="proces"><h2 data-reveal>Zo ziet het proces eruit</h2><p class="lead" data-reveal style="max-width:66ch">Dezelfde vier stappen bij elke webshop. Elke stap levert iets op voordat de volgende begint.</p><ul class="steps-detail">{steps_html}</ul>
<h3 data-reveal style="margin-top:32px">Zo leer ik jouw klanten kennen</h3><p class="lead" data-reveal style="max-width:66ch">Data laat zien wat bezoekers doen, maar niet waarom. Daarom onderzoek ik ook de mensen achter de cijfers. Alles wat ik leer, deel ik met je, ook voor marketing, inkoop of andere doelen.</p><div class="facts">{klant_html}</div>
<p data-reveal><a href="/werkwijze/">Het hele proces, met een voorbeeldtraject →</a> · <a href="/onderzoek/">Alle onderzoeksmethoden →</a></p></section>
<section><h2 data-reveal>Wat er achter de schermen gebeurt</h2><p class="lead" data-reveal style="max-width:66ch">Een traject is veel meer dan een paar tests. Per klant houd ik één bord bij waarop alles samenkomt. Dit is de opbouw, uit de borden van Schuurman, Bidet.nl en Ecodor.</p>
<div class="stats board-stats"><div data-reveal style="--d:0"><b data-count="3" data-suffix="">3</b><span>borden: één per klant</span></div><div data-reveal style="--d:1"><b data-count="400" data-suffix="+">400+</b><span>notities, bevindingen en learnings</span></div><div data-reveal style="--d:2"><b data-count="10" data-suffix="">10</b><span>persona’s uit klantonderzoek</span></div></div>
<ol class="layers">
<li data-reveal><span class="num">1</span><div><h3>Het fundament</h3><p>Eerst de basis: is de techniek in orde? Ik loop het CMS, de snelheid, de e-mailing, de verzending en de verschillende apparaten na.</p><p class="chips2"><i>CMS</i><i>Snelheid</i><i>E-mailing</i><i>Apparaten</i></p></div></li>
<li data-reveal><span class="num">2</span><div><h3>De funnel, pagina voor pagina</h3><p>Elke stap van homepage tot afrekenen in kaart, met heatmaps, analytics en een heuristische analyse op acht niveaus: van relevantie en vertrouwen tot gemak en klantbehoud.</p><p class="chips2"><i>Homepage</i><i>Categorie</i><i>Product</i><i>Winkelwagen</i><i>Checkout</i></p></div></li>
<li data-reveal><span class="num">3</span><div><h3>Klantonderzoek</h3><p>Reviews en concurrenten uitgeplozen, zoekgedrag bekeken, koopmotieven-vragenlijsten uitgezet. Daaruit komen inzichten en persona’s.</p><p class="chips2"><i>Reviews en inzichten</i><i>Koopmotieven</i><i>Persona’s</i><i>Zoekgedrag</i></p></div></li>
<li data-reveal><span class="num">4</span><div><h3>Thema’s, hypotheses en tests</h3><p>Pijnpunten worden thema’s, thema’s worden hypotheses en hypotheses worden tests. Winnaars gaan live, verliezers laten we vallen en de backlog wordt steeds bijgewerkt.</p><p class="chips2"><i>Thema’s</i><i>Hypotheses</i><i>A/B-tests</i><i>Backlog</i></p></div></li>
<li data-reveal><span class="num">5</span><div><h3>Doorvoeren en vastleggen</h3><p>Elke wijziging komt met datum in het logboek, elke test levert een learning op en open vragen blijven zichtbaar. Zo gaat er niets verloren, ook niet als we stoppen.</p><p class="chips2"><i>Wijzigingslogboek</i><i>Learnings</i><i>Open vragen</i><i>Tijdlijn</i></p></div></li>
</ol>
<div class="gallery boards"><figure data-reveal><img src="/assets/img/proces/bord-schuurman.jpg" alt="Het hele bord van Schuurman, uitgezoomd" width="1200" height="485" loading="lazy"><figcaption>Het bord van Schuurman, helemaal uitgezoomd.</figcaption></figure>
<figure data-reveal><img src="/assets/img/proces/bord-bidet.jpg" alt="Het hele bord van Bidet.nl, uitgezoomd" width="1000" height="717" loading="lazy"><figcaption>Het bord van Bidet.nl, helemaal uitgezoomd, met analytics per jaar en de pagina’s van 2022 naast die van nu.</figcaption></figure></div></section>
<section><p class="lead" data-reveal style="max-width:66ch">Geen losse lijst met tips. Dit zijn echte stukken uit trajecten die ik heb gedaan: de nulmeting, de benchmark en concrete ideeën per knelpunt.</p><div class="gallery g3">{gallery3}</div></section>
<section><h2 data-reveal>Wat het heeft opgeleverd</h2>
<article class="case-row" data-reveal><div class="case-text"><h3>Ecodor · ruim 2 jaar samen</h3><p>We zetten de site op een nieuw WooCommerce-fundament en richtten de volledige data-stack in: Google Analytics, Microsoft Clarity en andere tools. Daarna volgden periodieke funnelbreakdowns en klantenenquêtes. We draaiden 25 tests, met een aantal serieuze successen. Door het onderzoek weten we wat er onder de klanten speelt en hoe we effectief met hen communiceren. Zo konden we de marketing opschalen en worden bezoekers op de site goed ontvangen.</p><p class="note">Een deel van de groei komt uit de nieuwe webshop en rendabelere marketing.</p><p><a href="/cases/ecodor/">De hele case →</a></p></div><div class="case-vis"><p class="vis-title">Omzet ten opzichte van 2024 (jaarbasis)</p><div class="bars">{ecodor_bars}</div><div class="chips"><div><b>25</b><span>tests gedraaid</span></div><div><b>79–82%</b><span>van de omzet via mobiel</span></div></div></div></article>
<article class="case-row" data-reveal><div class="case-text"><h3>Bidet.nl · ruim 4 jaar samen</h3><p>Door onderzoek naar klantvragen, reviews, telefoongesprekken en gesprekken met medewerkers weten we wat er onder de bezoekers speelt, welke afwegingen ze maken en waar twijfels ontstaan. Daardoor nemen we twijfels weg, tonen we de juiste informatie op het juiste moment en winnen we het vertrouwen van klanten bij een grote aanschaf online.</p><p class="note">Een deel van de groei komt van een groeiende markt en een groter assortiment.</p><p><a href="/cases/bidet/">De hele case →</a></p></div><div class="case-vis"><p class="vis-title">Omzet ten opzichte van 2022</p><div class="bars">{bidet_bars}</div><div class="ba"><img src="/assets/img/cases/bidet-home-2022.jpg" alt="Homepage van Bidet.nl in 2022" width="300" height="400" loading="lazy"><img src="/assets/img/cases/bidet-home-2026.jpg" alt="Homepage van Bidet.nl in 2026" width="300" height="400" loading="lazy"><span>Homepage 2022</span><span>Homepage 2026</span></div></div></article>
<article class="case-row" data-reveal><div class="case-text"><h3>Schuurman Dier &amp; Hengelsport · sinds september 2026</h3><p>De eerste analyse liet zien dat de site de meeste omzet haalde uit dierenvoeding, terwijl de structuur, de homepage en het menu daar nauwelijks op stuurden. Daarna deden we diepgaand onderzoek naar de motivaties van bezoekers, vooral met enquêtes. Er kwamen een paar thema’s van groot belang uit, en een aantal sterke tests leverde direct omzet op. Het experimentprogramma loopt nog door.</p><p class="note">Zes afgeronde tests is nog een klein aantal.</p><p><a href="/cases/schuurman/">De hele case →</a></p></div><div class="case-vis"><p class="vis-title">Afgeronde tests</p><div class="squares">{squares}</div><p class="legend"><i class="win"></i> winnaar (3) <i class="no"></i> geen winnaar (3)</p><div class="chips"><div><b>+49,9%</b><span>omzet per bezoeker met de nieuwe homepage</span></div><div><b>70%</b><span>van de productpagina-bezoekers voegt niets toe aan de winkelwagen</span></div></div></div></article>
<p data-reveal><a class="btn" href="/cases/">Bekijk alle cases</a></p></section>
{build_testimonials()}
<section><h2 data-reveal>Wat het kost</h2><p class="lead" data-reveal style="max-width:66ch">Het aantal bestellingen per maand bepaalt welk niveau past, omdat dat bepaalt welk effect we betrouwbaar kunnen meten. Onder 500 bestellingen kies je de CRO Kickstart.</p>{u_niveau}<div class="tiers">{tiers}</div>{u_uren}
<p class="lead" data-reveal style="max-width:66ch;margin-top:1.5rem">{garantie} <a href="/prijzen/">Alle prijzen en wat erbij zit →</a></p></section>
<section><h2 data-reveal>Verdient het zich terug?</h2><p class="lead" data-reveal style="max-width:66ch">Vul je eigen cijfers in en zie hoeveel extra marge een niveau nodig heeft om zichzelf terug te verdienen. Dat is een rekensom, geen belofte. <a href="/prijzen/#rekenhulp">Zo reken je het zelf uit →</a></p>
<div class="tool" id="prijs-tool"><h4>Tool: verdient een programma zich terug?</h4><p class="tdesc">De beginwaarden zijn een voorbeeld, geen klantdata.</p>
<label for="prijs-ord">Bestellingen per maand</label><input type="number" id="prijs-ord" min="0" value="1200">
<label for="prijs-aov">Gemiddelde bestelwaarde (€)</label><input type="number" id="prijs-aov" min="0" value="80">
<label for="prijs-marge">Brutomarge (%)</label><input type="number" id="prijs-marge" min="1" max="100" value="40">
<label for="prijs-pak">Niveau</label><select id="prijs-pak"><option value="{PRIJS["start"]}">Start ({eur_nl(PRIJS["start"])} per maand)</option><option value="{PRIJS["groei"]}" selected>Groei ({eur_nl(PRIJS["groei"])} per maand)</option><option value="{PRIJS["partner"]}">Partner ({eur_nl(PRIJS["partner"])} per maand, vier maanden)</option></select>
<div class="tool-out" id="prijs-out" aria-live="polite"></div></div></section>
<section><h2 data-reveal>Voor wie dit is</h2><p class="lead" data-reveal style="max-width:66ch">Voor webshops vanaf 500 bestellingen per maand. Daaronder is de CRO Kickstart de eerlijke keuze. Ik neem maximaal 3 nieuwe shops per maand aan, zodat ik er echt in kan duiken.</p></section>
<section><h2 data-reveal>Veelgestelde vragen</h2><div class="faq">{faq_html}</div></section>
<section id="afspraak" class="wrap"><h2>Plan je gratis quickscan</h2>
<p class="lead">Kies zelf een moment van 30 minuten voor een kennismaking. Je kunt ook bellen of mailen.</p>
<div class="contact-direct"><a href="mailto:roy@boldframe.nl">{icon("mail")}roy@boldframe.nl</a><a href="tel:+31637617728">{icon("phone")}06-37617728</a></div>
<iframe src="https://calendly.com/roy-tc8/30min?embed_domain=boldframe.nl&amp;embed_type=Inline" frameborder="0" title="Selecteer een datum en tijd - Calendly"></iframe>
<p>Zie je de agenda niet? <a href="https://calendly.com/roy-tc8/30min" target="_blank" rel="noopener">Open hem in een nieuw tabblad</a>.</p></section>'''
    return page(
        "Gratis quickscan voor je webshop",
        "Je webshop is een blackbox. Ik breng in kaart wat er tussen bezoeker en bestelling gebeurt en maak er een plan van. Start met een gratis quickscan.",
        "/gratis-quickscan/", body, noindex=True, landing=True)


PRIJZEN_ALLE = [
    "Voor Start, Groei en Partner: minimaal 500 bestellingen per maand. Daaronder meet je met een A/B-test alleen heel grote effecten. Dan werken we met onderzoek en de CRO Kickstart.",
    "Start en Groei zijn maandelijks opzegbaar.",
    "Een kennismaking waarin we ook kijken of experimenteren bij je past, en hoe je met je eigen klanten omgaat.",
    "Testafspraken vooraf: hoe zeker we willen zijn, hoe lang een test loopt en welk effect we met jouw verkeer kunnen meten.",
    "Een steekproefberekening met je eigen cijfers vóór de start.",
    "We rapporteren pas als de data klopt, na een vertrouwenscheck.",
    "Je testtool en je testgeschiedenis staan op jouw naam. De kosten van de tool zitten in je maandbedrag.",
    "Ook de tests zonder winnaar staan in het rapport, met wat we ervan leren.",
    "Ervaring van klanten meten we mee: een Customer Effort Score en NPS in de survey, naast omzet.",
    "Na de eerste maand heb je een basisonderzoek met de eerste inzichten en doelen, en draait je eerste test. Binnen 1 tot 2 maanden volgt de eerste testuitslag. Niet elke test wint, maar elke uitslag vertelt ons welk thema we verder uitdiepen.",
]

PRIJZEN_TIERS = [
    {"key": "groei", "name": "Groei", "fit": "Voor webshops met 2.000 bestellingen per maand of meer die doorlopend willen testen en leren.",
     "lead": "", "items": [
        "3 tot 4 tests per maand, afhankelijk van verkeer, gericht op de thema’s die in je shop spelen. We zoeken tests met hoge impact die die thema’s direct aanpakken, geen losse trucjes.",
        "We bepalen samen concrete en realistische doelen voor je webshop en stellen een plan op om ze te halen (een doelenboom), elk jaar opnieuw herijkt.",
        "Doorlopend onderzoek naar je klanten. We bouwen en implementeren de winnaars.",
        "We bepalen samen hoeveel risico je wilt nemen, en dus hoeveel kleine, grotere en gedurfde tests we doen.",
        "Bij elke update één inzicht buiten de site, voor marketing, inkoop of klantenservice.",
        "Een CRO-dashboard met wat het programma je oplevert, dat we samen met je opbouwen.",
        "Een workshop experimenteren voor je team in de eerste maand, en een ideeënkanaal waar je team zelf testideeën aandraagt.",
        "Elk jaar een grotere onderzoeksronde: 5 tot 8 klantgesprekken en een usability-test.",
        "Tweewekelijks overleg, reactie binnen één werkdag.",
        "De 5%-garantie: haalt het programma na zes maanden geen +5%, dan werken we gratis door. <a href='#garantie'>Bekijk de voorwaarden</a>.",
    ]},
    {"key": "start", "name": "Start", "fit": "Voor webshops met 500 tot 2.000 bestellingen per maand die met een goed fundament willen beginnen.",
     "lead": "", "items": [
        "Gemiddeld één test per maand, afhankelijk van je verkeer: bij rond 500 bestellingen is dat meestal één grotere test per vier tot acht weken, aangevuld met micro-conversies. Elke test is gebaseerd op onderzoek. Is er te weinig verkeer voor een betrouwbare test, dan kiezen we voor grotere tests en meer onderzoek.",
        "Ons werk voor jou: ongeveer 8 tot 10 uur per maand.",
        "Een goed fundament in de eerste maand: datacheck, analyse van je site, vergelijking met concurrenten en een eerste doelenboom.",
        "Klantonderzoek met een koopmotieven-survey en een funnelbreakdown op basis van heatmaps en opnames.",
        "Kleine verbeteringen die uit het onderzoek volgen voeren we direct door.",
        "Na elke test een bericht met het resultaat en de learning, elk kwartaal een rapport en maandelijks een kort overleg.",
        "Een ideeënkanaal waar je team testideeën aandraagt.",
        "Reactie binnen drie werkdagen.",
        "Vanaf 1.000 bestellingen per maand geldt de 5%-garantie. <a href='#garantie'>Bekijk de voorwaarden</a>.",
        "Doorgroeien naar Groei kan elke maand, zonder opnieuw te beginnen: onderzoek en testgeschiedenis blijven van jou.",
    ]},
    {"key": "kickstart", "name": "CRO Kickstart", "unit": "per maand, vier maanden lang",
     "fit": "Voor webshops met minder dan 500 bestellingen per maand. Daar kun je niet betrouwbaar testen, dus werken we met onderzoek en voeren we direct door.",
     "lead": "", "items": [
        "Een traject van vier maanden, in totaal €3.400 (vier maandelijkse termijnen van €850). Het heeft een vaste einddatum en is geen doorlopend abonnement.",
        "Ons werk voor jou: ongeveer 30 tot 40 uur, verdeeld over de vier maanden.",
        "Onderzoek vooraf: datacheck, analyse van je site, vergelijking met concurrenten, een koopmotieven-survey, je reviews en klantvragen en wat klanten elders over jou en je concurrenten zeggen.",
        "De eerste duidelijke verbeteringen voeren we al in de eerste maand door.",
        "We meten vooraf en achteraf als indicatie. Zonder A/B-test bewijzen we geen effect, en we beloven geen stijging van je omzet.",
        "Daarna voeren we elke maand één gebundeld thema door, dat uit het onderzoek volgt, en dat we samen met je kiezen.",
        "Een logboek met elke wijziging en elke bevinding. Alles is van jou.",
        "Maandelijks een kort overleg, reactie binnen drie werkdagen.",
        "In het kennismakingsgesprek bespreken we wat je na vier maanden verwacht, zodat we dat vooraf op één lijn hebben.",
        "Na vier maanden kun je stoppen, doorgaan met doorvoeren voor een maandbedrag of uurtarief dat we in een voorstel afspreken, of doorgroeien naar Start.",
    ]},
    {"key": "partner", "name": "Partner", "price": "€26.000", "unit": "eenmalig traject van vier maanden, in vier termijnen", "fit": "Voor grotere shops (richtlijn: vanaf ongeveer 5.000 bestellingen per maand) die experimenteren tot de kern van hun groei willen maken.",
     "lead": "Alles uit Groei, en daarnaast:", "items": [
        "4 tot 6 tests per maand, afhankelijk van verkeer.",
        "In 16 weken bouwen we samen je eigen experimenteersysteem op, zodat je team zelf kan testen. Daarna blijven we meekijken als kwaliteitscontrole. Je ziet de stappen hieronder.",
        "Dit is een traject met een begin en een eind: vier maanden, voor een vast bedrag van €26.000, in vier termijnen van €6.500. Daarna kun je door voor €1.500 per maand.",
        "Wekelijks een vast overleg van 45 minuten.",
        "Rechtstreekse lijn: we reageren op werkdagen binnen twee uur.",
        "Elk kwartaal komen we een dag bij je langs: je team, je magazijn, je klantenservice.",
        "Tien klantgesprekken per kwartaal en een usability-test waarbij je team live meekijkt.",
        "Alle inzichten vertalen we naar je marketing, samen met je inhouse marketingteam of in direct overleg met je externe marketingpartner, zodat we samen, mede door de inzichten, tot een beter resultaat komen.",
        "Gesprekken met ervaren CRO-specialisten (onder meer via GrowthMentor en LinkedIn) die meekijken naar jouw case.",
        "Een AI-kennisbank die we samen met je opbouwen. Je team stelt er via een chat vragen aan en krijgt antwoord op basis van alle learnings uit onderzoek en tests, voor productontwikkeling, inkoop en marketing. Ontbreekt er informatie of is een antwoord onbevredigend, dan doen we onderzoek zodat we de juiste datapunten hebben.",
        "Rapportage per rol (eigenaar, marketeer, e-commercemanager, directie), met de uitslag in één zin bovenaan.",
        "Een kwartaalpresentatie van de resultaten aan je hele team.",
        "Een jaarlijkse strategiedag voor het komende jaar.",
        "We bellen je na elke test, ook als er geen winnaar is.",
        "Beschikbaar voor maximaal twee klanten tegelijk.",
    ]},
]

PRIJZEN_FAQ = [
    ("Waarom betaal ik bij Partner hetzelfde als jullie minder zelf doen?", "Het bedrag blijft gelijk omdat onze begeleiding intensief blijft. Het werk verschuift, het resultaat niet: er worden nog steeds 4 tot 6 tests per maand gedraaid, jullie eigenaar voert ze uit en wij sturen bij, controleren elke uitslag en bouwen de kennisbank op. Je betaalt voor een volwaardig programma dat na 16 weken van jullie is."),
    ("Garanderen jullie een stijging?", "Bij Groei, en bij Start vanaf 1.000 bestellingen per maand, wel: haalt het programma na zes maanden geen +5% omzet per bezoeker, dan werken we tot drie maanden gratis door tot dat wel zo is. We meten dat binnen de tests, zodat seizoenen en advertenties de uitkomst niet vertekenen. Bij de CRO Kickstart en onder 1.000 bestellingen beloven we geen stijging: daar kunnen we een effect niet betrouwbaar genoeg meten. <a href='#garantie'>Bekijk de voorwaarden</a>."),
    ("Wat als een test geen winnaar oplevert?", "Dan weten we iets wat we eerst niet wisten en bouwen we daarop door. Een test zonder winnaar is geen mislukking maar nieuw onderzoek. Hij staat gewoon in het rapport, met wat we ervan leren."),
    ("Waarom minimaal 500 bestellingen per maand?", "Met minder verkeer meet je in acht weken alleen nog heel grote effecten, en een test duurt maanden. Daarom werken we onder die grens niet met A/B-tests, maar met onderzoek en wijzigingen die we direct doorvoeren. Dat is de CRO Kickstart."),
    ("Wat is de CRO Kickstart?", "Een traject van vier maanden voor webshops met minder dan 500 bestellingen per maand, voor €850 per maand. We doen onderzoek naar je klanten, voeren de eerste verbeteringen direct door, bundelen daarna elke maand één thema en meten vooraf en achteraf als indicatie. We beloven geen stijging van je omzet: zonder A/B-test kunnen we het effect niet bewijzen."),
    ("Wanneer zie ik de eerste resultaten?", "Na de eerste maand heb je een basisonderzoek met de eerste inzichten en doelen, en draait je eerste test. Binnen 1 tot 2 maanden volgt de eerste testuitslag, afhankelijk van je verkeer en de looptijd per test. Die uitslag geeft meestal al aan welk thema we verder kunnen uitdiepen. Niet elke test wint, maar elke test leert ons iets."),
    ("Kan ik maandelijks opzeggen?", "Start en Groei zijn maandelijks opzegbaar. De CRO Kickstart is een traject van vier maanden en Partner een traject van vier maanden met een vast bedrag. Stopt de samenwerking, dan dragen we al je onderzoek, inzichten en testresultaten netjes aan je over."),
    ("Wat doen jullie niet?", "We optimaliseren niet met nep-urgentie, nep-schaarste of andere trucjes die het conversieratio kunstmatig laten stijgen. Zie het blok Zo testen wij hierboven."),
]


PRIJZEN_TRAJECT_NEED = [
    "Een vaste interne eigenaar van het programma, als primair contactpersoon, die deze werkwijze volledig omarmt.",
    "De bereidheid om te leren dat veel tests niet slagen. Slagen ze wel, dan levert dat direct geld op, en ook van tests die falen leren we.",
    "Ruimte voor meerdere gesprekken en bijsturing. Zo’n omslag in denken landt niet in één sessie.",
]

# (label, titel, punten, aandeel van het werk door Boldframe in %, rolregel)
PRIJZEN_TRAJECT = [
    ("Week 1 tot 4", "Fundament en eerste tests", [
        "Datacheck, testsetup en doelenboom, met de tooling op jouw naam.",
        "Meteen een paar eenvoudige tests, om te zien of de opzet klopt, of de uitslagen betrouwbaar zijn en hoe een uitslag eruitziet.",
        "Een eerste gesprek over omgaan met uitslagen: veel tests slagen niet, en dat is nieuwe kennis.",
    ], 90, "Wij doen het, jullie kijken mee."),
    ("Week 5 tot 8", "Wij testen, jullie leren mee", [
        "Klantonderzoek, thema’s en een geprioriteerde lijst met testideeën.",
        "Jullie eigenaar schuift aan bij het prioriteren, analyseren en vastleggen van elke test.",
        "We bespreken de eerste uitslagen samen, ook de verliezers.",
    ], 70, "Wij bouwen en draaien, jullie denken mee."),
    ("Week 9 tot 12", "Jullie testen, wij coachen", [
        "Jullie eigenaar zet tests op en lanceert ze.",
        "Wij controleren elke uitslag met de vertrouwenscheck voordat je hem gelooft.",
        "Je team leert de AI-kennisbank gebruiken, zodat de learnings uit onderzoek en tests ook buiten het programma bruikbaar zijn.",
        "Een workshop voor je team en een ideeënkanaal, zodat meer mensen ideeën aandragen.",
    ], 35, "Jullie doen het, wij coachen."),
    ("Week 13 tot 16", "Jullie leiden, wij controleren", [
        "Jullie leiden het programma: prioriteren, testen, analyseren en rapporteren.",
        "Wij doen alleen de kwaliteitscontrole.",
        "De overdracht: testdatabase, testregels, templates, rapportages, inzichten en testgeschiedenis. Alles is van jou.",
    ], 10, "Jullie leiden, wij kijken mee."),
    ("Daarna", "Begeleiding als kwaliteitscontrole", [
        "Elk kwartaal een review van je programma: opzet, uitslagen en besluiten.",
        "We controleren uitslagen voordat je ze gelooft en sturen bij waar nodig.",
        "Dit doen we voor €1.500 per maand, maandelijks opzegbaar: elke maand controleren we je uitslagen, we houden de kennisbank actueel en we sparren één keer per maand met je eigenaar. Extra hulp reken je af per uur. Wil je dat wij weer zelf testen, dan stap je terug naar Groei.",
    ], 5, "Jullie draaien het, wij borgen de kwaliteit."),
]


def prijzen_traject_html():
    need = "".join(f"<li>{x}</li>" for x in PRIJZEN_TRAJECT_NEED)
    items = ""
    for i, (wk, t, punten, wij, rol) in enumerate(PRIJZEN_TRAJECT):
        lis = "".join(f"<li>{x}</li>" for x in punten)
        items += (f'<li class="tj" data-n="{i + 1}" data-reveal style="--d:{i}"><span class="tj-wk">{wk}</span><h3>{t}</h3><ul class="vticks">{lis}</ul>'
                  f'<div class="tj-bar" role="img" aria-label="Boldframe doet ongeveer {wij} procent van het werk, jouw team ongeveer {100 - wij} procent"><span class="w" style="width:{wij}%"></span></div>'
                  f'<p class="tj-role"><strong>{rol}</strong> Wij ongeveer {wij}%, jullie ongeveer {100 - wij}%.</p></li>')
    return (f'''<div class="tw-traj"><h3 class="tw-h" data-reveal>Partner: in 16 weken naar een eigen experimenteersysteem</h3>
<p class="lead" data-reveal style="max-width:66ch">Bij Partner zetten we niet alleen experimenten voor je op. We bouwen samen een systeem waarmee je team zelf experimenten opzet, prioriteert, analyseert en vastlegt. Dat is meer dan tooling: het is een andere manier van werken.</p>
<div class="tj-need" data-reveal><h3>Wat we daarvoor van je vragen</h3><ul class="vticks">{need}</ul></div>
<p data-reveal style="max-width:66ch;color:var(--muted)">De balk onder elke stap toont wie het meeste werk doet: blauw is Boldframe, wit is jouw team. De percentages zijn indicatief.</p>
<details class="more traj-more"><summary><span class="c">Bekijk het traject week voor week</span><span class="o">Traject inklappen</span></summary><ol class="traj">{items}</ol></details></div>''')


TIER_SHOW = {"groei": 3, "start": 3, "kickstart": 4, "partner": 5}


def tier_list_html(t):
    n = TIER_SHOW.get(t["key"], 99)
    first = "".join(f"<li>{x}</li>" for x in t["items"][:n])
    rest = "".join(f"<li>{x}</li>" for x in t["items"][n:])
    out = f'<ul class="vticks">{first}</ul>'
    if rest:
        out += f'<details class="more"><summary><span class="c">Bekijk alle punten</span><span class="o">Minder tonen</span></summary><ul class="vticks">{rest}</ul></details>'
    return out


def prijzen_tier_html(t, i):
    if t["key"] == "partner":
        return prijzen_partner_html(t, i)
    lis = tier_list_html(t)
    lead = f'<p class="tkick">{t["lead"]}</p>' if t["lead"] else ""
    feat = " feat" if t["key"] == "groei" else ""
    price = t.get("price") or eur_nl(PRIJS[t["key"]])
    unit = t.get("unit", "per maand")
    quote = ""
    if t.get("quote"):
        q, n, r = t["quote"]
        quote = f'<figure class="tquote"><blockquote>{q}</blockquote><figcaption><b>{n}</b>, {r}</figcaption></figure>'
    return (f'<div class="tier{feat}" data-reveal style="--d:{i}"><h3>{t["name"]}</h3>'
            f'<p class="tprice">{price} <small>{unit}</small></p><p class="tfit">{t["fit"]}</p>{lead}'
            f'{lis}{quote}<a class="btn" href="#afspraak">Plan een kennismaking</a></div>')


def prijzen_partner_html(t, i):
    lis = tier_list_html(t)
    return (f'<div class="tier wide" data-reveal style="--d:{i}"><div class="tw-main"><h3>{t["name"]}</h3>'
            f'<p class="tprice">{t["price"]} <small>{t["unit"]}</small></p><p class="tfit">{t["fit"]}</p><p class="tkick">{t["lead"]}</p>'
            f'{lis}<a class="btn" href="#afspraak">Plan een kennismaking</a></div>{prijzen_traject_html()}</div>')


def build_prijzen():
    tiers = "".join(prijzen_tier_html(t, i) for i, t in enumerate(PRIJZEN_TIERS))
    alle = "".join(f"<li>{x}</li>" for x in PRIJZEN_ALLE)
    faq_html = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in PRIJZEN_FAQ)
    u_niveau = uitleg("Het aantal bestellingen bepaalt je niveau", [("Onder 500", "CRO Kickstart: vier maanden onderzoek en verbeteringen, zonder A/B-tests."), ("500 tot 2.000", "Start: gemiddeld één test per maand."), ("Vanaf 2.000", "Groei: 3 tot 4 tests per maand."), ("±5.000", "Partner: 4 tot 6 tests per maand.")], "Bestellingen per maand. Hoe meer bestellingen, hoe kleiner het effect dat we betrouwbaar kunnen meten.", reveal=True)
    u_uren = uitleg("Hoeveel werk wij voor je doen", [("30 tot 40 uur", "in totaal voor de CRO Kickstart, verdeeld over vier maanden."), ("8 tot 10 uur", "per maand voor Start.")], reveal=True)
    u_start = uitleg("Je eerste maanden bij Start, Groei en Partner", [("Maand 1", "Basisonderzoek met de eerste inzichten en doelen. Je eerste test draait."), ("1 tot 2 maanden", "tot je de eerste testuitslag krijgt."), ("Elke uitslag", "staat in het rapport, ook zonder winnaar, met wat we ervan leren.")], "Niet elke test wint, maar elke uitslag vertelt ons welk thema we verder uitdiepen.", reveal=True)
    u_vanjou = uitleg("Wie houdt wat", [("Van jou", "Het onderzoek, de inzichten, de testresultaten en je testgeschiedenis."), ("Van Boldframe", "Onze eigen werkwijze en templates.")], reveal=True)
    body = f'''<header class="hero">{HERO_BG}<h1 class="case">Vast bedrag, geen verrassingen.</h1><p>Vier niveaus voor webshops die serieus willen verbeteren, van een eerste onderzoekstraject tot een volledig testprogramma. Je betaalt een vast bedrag. Start en Groei zijn maandelijks opzegbaar. Daarvoor onderzoeken we je klanten, testen we wat daaruit komt en voeren we de winnaars door.</p><a class="btn" href="#afspraak">Plan een kennismaking</a></header>
<section><h2 data-reveal>Zo testen wij</h2>
<div class="callout" data-reveal><p class="lead" style="max-width:66ch">Wij optimaliseren je webshop niet met trucjes. Je krijgt van ons geen aftelbalken die niet kloppen, geen “1000+ keer bekeken” en geen “nog maar 1 op voorraad” als dat niet waar is. Echte voorraadinformatie mag natuurlijk wel.</p>
<p class="lead" style="max-width:66ch;margin-top:14px">Wij geloven dat een prettige ervaring ervoor zorgt dat klanten terugkomen en je aanbevelen. Elke test komt voort uit onderzoek naar jouw klanten, en we sturen niet op een cijfer dat alleen mooi oogt. Een test die misleidt voeren we niet uit, ook niet als je erom vraagt.</p></div></section>
<section><h2 data-reveal>En als je niet test?</h2>
<p class="lead" data-reveal style="max-width:66ch">Niet testen is ook een keuze. Het alternatief ziet er meestal zo uit:</p>
<ul class="ticks wide" data-reveal><li><strong>Je ontwikkelt niet door.</strong> Je shop blijft zoals hij is, terwijl concurrenten blijven verbeteren en klanten steeds meer verwachten.</li>
<li><strong>Je laat wijzigingen bouwen zonder te weten wat ze opleveren.</strong> Je betaalt voor aanpassingen en hebt geen idee of ze helpen. Soms schaden ze zelfs.</li>
<li><strong>Je past zelf widgets toe omdat de concurrent het ook doet, of op onderbuikgevoel.</strong> Een sticky add-to-cart-knop kan bij de ene webshop winnen en bij de andere serieus veel geld kosten. Zonder te testen weet je gewoon niet of het voor jouw shop werkt.</li></ul>
<p class="lead" data-reveal style="max-width:66ch">Wij geloven dat een sterk experimentenprogramma centraal hoort te staan in de innovatie van je shop, en dat het helpt om beter te presteren dan je directe concurrenten.</p>
<p data-reveal style="max-width:66ch;color:var(--muted)">Heb je minder dan 500 bestellingen per maand, dan meet je met een A/B-test alleen nog heel grote effecten. Dan werken we met onderzoek en voeren we direct door, en meten we vooraf en achteraf als indicatie. Dat is de CRO Kickstart.</p></section>
<section><h2 data-reveal>Kies je niveau</h2><p class="lead" data-reveal style="max-width:66ch">Het aantal bestellingen per maand bepaalt welk niveau past, omdat dat bepaalt welk effect we betrouwbaar kunnen meten. Onder 500 bestellingen kies je de CRO Kickstart. Alle bedragen zijn exclusief btw.</p>
{u_niveau}<div class="tiers">{tiers}</div>{u_uren}</section>
<section id="garantie"><h2 data-reveal>De 5%-garantie</h2>
<p class="lead" data-reveal style="max-width:66ch">Wij geloven in ons werk, dus nemen we een deel van het risico. Haalt het programma na zes maanden geen +5%, dan werken we gratis door tot dat wel zo is.</p>
<p data-reveal style="max-width:66ch"><strong>Voor wie:</strong> Groei, en Start vanaf 1.000 bestellingen per maand. Daaronder duurt één test te lang om in zes maanden genoeg te kunnen meten. Voor de CRO Kickstart en Partner geldt de garantie niet.</p>
<div class="cards3">
<div class="card3" data-reveal><h3>Wat we garanderen</h3>
<ul class="vticks">
<li>Na zes maanden leveren de winnaars die je hebt doorgevoerd samen minstens <strong>+5% omzet per bezoeker</strong> op.</li>
<li>We tellen het effect zoals gemeten in de tests zelf, niet je totale omzet. Zo vertekenen seizoenen, acties en advertenties de uitkomst niet, in je voordeel noch in het onze.</li>
<li>Een winnaar is een test met minstens 90% kans dat de variant beter is, op de vooraf afgesproken hoofdmetric.</li>
</ul>
</ul></div>
<div class="card3" data-reveal style="--d:1"><h3>Als we het niet halen</h3>
<ul class="vticks">
<li>We werken gratis door, met dezelfde inzet, tot de +5% is gehaald.</li>
<li>Dat doen we maximaal drie maanden. Halen we het ook dan niet, dan bespreken we eerlijk of doorgaan nog zinvol is, en stoppen we zonder kosten als jij dat wilt.</li>
</ul>
</ul></div>
<div class="card3" data-reveal style="--d:2"><h3>Wat we van jou vragen</h3>
<ul class="vticks">
<li>Je blijft minimaal zes maanden en betaalt op tijd.</li>
<li>Je geeft toegang tot je webshop, analytics en testtool, en je keurt een testvoorstel binnen vijf werkdagen goed of af.</li>
<li>Winnaars worden binnen twee weken doorgevoerd, door ons of door je eigen team.</li>
<li>Je verkeer en assortiment blijven ongeveer gelijk. Halveert je verkeer of verandert de shop ingrijpend, dan herzien we samen de garantie.</li>
</ul></div></div>
<p data-reveal style="max-width:66ch;color:var(--muted)">Waarom 5%? In onze gepubliceerde tests won ongeveer één op de vier (zeven van de zo’n dertig), met een mediaan van +10,5% omzet per bezoeker per winnaar. Bij de testfrequentie van Groei, en Start vanaf 1.000 bestellingen, is +5% in zes maanden haalbaar, maar niet vanzelfsprekend. Daarom staat er een garantie tegenover.</p></section>
<section><h2 data-reveal>Voor Start, Groei en Partner</h2><ul class="ticks wide" data-reveal>{alle}</ul>{u_start}</section>
<section><h2 data-reveal>Van jou, ook als we stoppen</h2>
<p class="lead" data-reveal style="max-width:66ch">Alles wat we voor je ontdekken is en blijft van jou: het onderzoek, de inzichten, de testresultaten en je testgeschiedenis. Stopt de samenwerking, om welke reden dan ook, dan dragen we alles netjes aan je over. Kennis gaat nooit verloren.</p>
<p data-reveal style="max-width:66ch;color:var(--muted)">Onze eigen werkwijze en templates blijven van Boldframe. Anonieme learnings die niet naar jou herleidbaar zijn mogen we delen, tenzij je dat liever niet wilt.</p>{u_vanjou}</section>
<section><h2 data-reveal>Wat onze tests tot nu toe opleverden</h2><p class="lead" data-reveal style="max-width:66ch">De rekenhulp hieronder is een rekensom. Dit zijn de uitslagen die we zelf hebben gepubliceerd, bij een webshop voor huisdierproducten en een webshop voor dierenvoeding.</p>
<div class="facts proof statstrip" data-reveal>
<div><h3>+10,5%</h3><p>Mediaan van de omzet per bezoeker bij onze zeven gepubliceerde winnaars. Het bereik loopt van +2,6% tot +49,9%.</p></div>
<div><h3>3 van de 6</h3><p>Afgeronde tests bij de webshop voor dierenvoeding werden een winnaar. Bij de huisdiershop draaiden we 25 tests, waarvan het merendeel niet won.</p></div>
<div><h3>-10,9% tot -27%</h3><p>Omzet per bezoeker bij drie verliezers: een sticky add-to-cart-balk, een opgeschoonde categoriepagina en groene tekstlinks. Dankzij de test gingen ze niet live.</p></div>
</div>
<p data-reveal style="max-width:66ch;color:var(--muted)">Lees dit voorzichtig. Het zijn uitslagen binnen de test, vaak met een zekerheid van 90 tot 95%, en het effect van een winnaar kan in de praktijk lager uitvallen. Een winnaar bij de ene shop kan bij de andere verliezen. Daarom gaat de rekenhulp uit van slechts +3% per winnaar, en beloven we geen stijging. <a href="/cases/ecodor/">Bekijk alle uitslagen in de Ecodor-case</a>.</p></section>
{mascot('peek','Ik heb er een goed gevoel bij.',hippo=True,side='left')}
<section id="rekenhulp"><h2 data-reveal>Verdient het zich terug?</h2><p class="lead" data-reveal style="max-width:66ch">Vul je eigen cijfers in en zie hoeveel extra marge een niveau nodig heeft om zichzelf terug te verdienen. Dat is een rekensom, geen belofte. Onder de rekenhulp staan de formules, zodat je het ook zelf kunt narekenen.</p>
<div class="tool" id="prijs-tool"><h4>Tool: verdient een programma zich terug?</h4><p class="tdesc">De beginwaarden zijn een voorbeeld, geen klantdata.</p>
<label for="prijs-ord">Bestellingen per maand</label><input type="number" id="prijs-ord" min="0" value="1200">
<label for="prijs-aov">Gemiddelde bestelwaarde (€)</label><input type="number" id="prijs-aov" min="0" value="80">
<label for="prijs-marge">Brutomarge (%)</label><input type="number" id="prijs-marge" min="1" max="100" value="40">
<label for="prijs-pak">Niveau</label><select id="prijs-pak"><option value="{PRIJS["start"]}">Start ({eur_nl(PRIJS["start"])} per maand)</option><option value="{PRIJS["groei"]}" selected>Groei ({eur_nl(PRIJS["groei"])} per maand)</option><option value="{PRIJS["partner"]}">Partner ({eur_nl(PRIJS["partner"])} per maand, vier maanden)</option></select>
<div class="tool-out" id="prijs-out" aria-live="polite"></div></div>
<h3 data-reveal>Zo reken je het zelf uit</h3>
<p class="lead" data-reveal style="max-width:66ch">De rekenhulp gebruikt deze formules. Je hebt alleen drie cijfers nodig: je bestellingen per maand, je gemiddelde bestelwaarde en je brutomarge.</p>
<ol class="ticks wide" data-reveal>
<li><strong>Je brutomarge per maand</strong> = bestellingen per maand × gemiddelde bestelwaarde × brutomarge (%).</li>
<li><strong>Benodigde extra marge (%)</strong> = maandbedrag van het niveau ÷ je brutomarge per maand × 100. Bij gelijke marge is dit ook de omzetstijging die je nodig hebt.</li>
<li><strong>Benodigde extra bestellingen per maand</strong> = maandbedrag ÷ (gemiddelde bestelwaarde × brutomarge).</li>
<li><strong>Aantal winnaars</strong> ≈ benodigde extra marge (%) ÷ 3. We rekenen voorzichtig met +3% per winnaar.</li>
</ol>
<p data-reveal style="max-width:66ch"><strong>Voorbeeld:</strong> 1.000 bestellingen × €60 × 35% = €21.000 brutomarge per maand. Start kost €1.250: €1.250 ÷ €21.000 = 6,0% extra marge, ofwel €1.250 ÷ (€60 × 0,35) = 60 extra bestellingen per maand. Dat zijn ongeveer twee winnaars van +3%.</p>
<p data-reveal style="max-width:66ch;color:var(--muted)">Twee dingen om mee te nemen. Een winnaar die je doorvoert, blijft elke maand doorwerken, terwijl je de test maar één keer betaalt. En reken bij Partner met €6.500 per maand gedurende vier maanden. Wij vinden het verstandig als het maandbedrag rond de 2 à 3% van je omzet ligt. Ligt het veel hoger, dan bespreken we eerlijk of een lager niveau beter past.</p></section>
<section><h2 data-reveal>Veelgestelde vragen</h2><div class="faq">{faq_html}</div></section>
<section><h2 data-reveal>Past dit bij je webshop?</h2><p class="lead" data-reveal style="max-width:66ch">Plan een kennismaking van 30 minuten. We kijken samen naar je verkeer, je doelen en welk niveau past, en of experimenteren bij je past.</p><p><a class="btn" href="#afspraak">Plan een kennismaking</a></p></section>'''
    return page(
        "Prijzen",
        f"Vaste bedragen voor onderzoek en testen voor je webshop: CRO Kickstart {eur_nl(PRIJS['kickstart'])} per maand (vier maanden), Start {eur_nl(PRIJS['start'])}, Groei {eur_nl(PRIJS['groei'])} per maand en Partner eenmalig {eur_nl(PRIJS['partner']*4)} in vier termijnen.",
        "/prijzen/",
        body,
        faq_schema(PRIJZEN_FAQ),
    )


def build_werkwijze():
    steps_html = "".join(
        f'''<li class="step-detail" data-reveal style="--d:{i}">
<div class="step-detail-head"><span class="num">{i+1}</span>{icon(k)}<h3>{t}</h3></div>
<p>{body}</p><p class="step-out"><strong>{out}</strong></p></li>'''
        for i, (t, k, body, out) in enumerate(WERKWIJZE_STEPS)
    )
    priority_html = "".join(
        f'<div data-reveal style="--d:{i}">{icon(k)}<h3>{t}</h3><p>{d}</p></div>'
        for i, (t, k, d) in enumerate(WERKWIJZE_PRIORITY)
    )
    klant_html = "".join(
        f'<div data-reveal style="--d:{i}">{icon(k)}<h3>{t}</h3><p>{d}</p></div>'
        for i, (t, k, d) in enumerate(WERKWIJZE_KLANT)
    )
    u_kick = uitleg("De CRO Kickstart in het kort", [("4 maanden", "met een vaste einddatum, geen doorlopend abonnement."), ("30 tot 40 uur", "werk van ons, verdeeld over de vier maanden."), ("Eén thema", "per maand na het onderzoek, samen gekozen en gebundeld doorgevoerd."), ("3 werkdagen", "is de reactietijd, naast een kort overleg per maand.")], reveal=True)
    u_klant = uitleg("Van onderzoek naar test", [("Pijnpunt", "Waar klanten twijfelen of afhaken."), ("Thema", "Pijnpunten die bij elkaar horen."), ("Hypothese", "Als we dit veranderen, dan gebeurt er dat, omdat ons onderzoek dat laat zien."), ("Learning", "Na elke test vastgelegd in je learningdocument.")], reveal=True)
    u_prio = uitleg("Wat er eerst aan de beurt is", [("Eerst", "Een kleine aanpassing die veel oplevert, en goed onderbouwd is."), ("Later", "Een grote herbouw met een onzekere uitkomst.")], "Zo staat er altijd een duidelijke volgorde, en weet je waarom.", reveal=True)
    body = f'''<header class="hero">{HERO_BG}<h1 class="case">Van vermoeden naar bewijs.</h1><p>Dit is hoe een traject bij Boldframe er in de praktijk uitziet — dezelfde vier fases bij elke webshop, van het eerste onderzoek tot de doorgevoerde winnaar.</p></header>
<section><h2 data-reveal>De vier fases</h2><p class="lead" data-reveal>Elke fase levert een concreet resultaat op voordat de volgende begint.</p>
<ul class="steps-detail">{steps_html}</ul></section>
<section id="voorbeeldtraject"><h2 data-reveal>Een voorbeeldtraject: de CRO Kickstart</h2><p class="lead" data-reveal style="max-width:66ch">Zo ziet een traject van vier maanden eruit voor een webshop met minder dan 500 bestellingen per maand. Daar kun je niet betrouwbaar A/B-testen, dus werken we met onderzoek en voeren we de verbeteringen direct door. Het is een voorbeeld van de opzet: wat er elke maand precies gebeurt, bepaalt het onderzoek.</p>
<p class="lead" data-reveal style="max-width:66ch"><strong>Heb je genoeg bestellingen, vanaf ongeveer 500 per maand, dan testen we wel.</strong> Het onderzoek blijft hetzelfde, maar de hypotheses uit de lijst toetsen we dan met A/B-tests tegen de huidige situatie, zodat je weet wat een aanpassing echt oplevert. Welk traject past, hangt af van je aantal bestellingen. Zie de <a href="/prijzen/">prijzen</a>.</p>
{u_kick}<div class="timeline">
<div data-reveal><h3>Maand 1: onderzoek en nulmeting</h3><p>Toegang tot je data, een nulmeting en onderzoek naar je branche, je klanten, je reviews en klantvragen. Verbeteringen die voor de hand liggen voeren we direct door.</p></div>
<div data-reveal style="--d:1"><h3>Maand 2: lijst en eerste thema</h3><p>Uit het onderzoek volgt een geprioriteerde lijst. Samen kiezen we het eerste thema en voeren we dat gebundeld door.</p></div>
<div data-reveal style="--d:2"><h3>Maand 3: tweede thema</h3><p>Het volgende thema uit de lijst, met een meting vooraf en achteraf als indicatie van wat er verandert.</p></div>
<div data-reveal style="--d:3"><h3>Maand 4: afronden en overdragen</h3><p>Zo was het toen we begonnen, zo is het nu, en dit hebben we geleerd. Je krijgt een plan voor de komende maanden en alle inzichten netjes overgedragen.</p></div>
</div>
<h3 data-reveal style="margin-top:32px">Wat je elke maand ziet</h3>
<ul class="check" data-reveal>
<li>Een bijgewerkte geprioriteerde lijst: wat we hebben gedaan, wat er nu aan de beurt is en waarom.</li>
<li>Een logboek met elke wijziging, elke bevinding en de bronnen waarop die zijn gebaseerd.</li>
<li>Een kort overleg per maand en een reactie binnen drie werkdagen.</li>
<li>De belangrijkste meetwaarde en hoe die zich beweegt.</li>
</ul>
<p class="lead" data-reveal style="max-width:66ch">Een voorbeeld van zo’n lijst zie je in <a href="/insights/conversie-optimalisatie-audit/">Wat zit er in een conversie-optimalisatie audit?</a>.</p>
<h3 data-reveal style="margin-top:32px">Wat je kunt verwachten, eerlijk</h3>
<p class="lead" data-reveal style="max-width:66ch">Niet elk idee werkt, en ook wat niet werkt levert een learning op. Zonder A/B-test bewijzen we geen effect, en we beloven geen stijging van je omzet. Wat je wel krijgt: onderzoek dat laat zien waarom je klanten twijfelen, verbeteringen die daarop aansluiten en inzichten die je ook buiten je webshop kunt gebruiken. Alles is van jou, ook als we stoppen. De kosten en voorwaarden staan op de <a href="/prijzen/">prijzenpagina</a>.</p>
<p><a class="btn" href="#afspraak">Plan een kennismaking</a></p></section>

<section><h2 data-reveal>Zo leren we jouw klanten kennen</h2><p class="lead" data-reveal style="max-width:66ch">Data laat zien wat bezoekers doen, maar niet waarom. Daarom onderzoeken we ook de mensen achter de cijfers. Dit is het begin van elke hypothese. Welke methoden we inzetten hangt af van je shop, je verkeer en wat er al bekend is.</p>
<div class="facts">{klant_html}</div>{u_klant}{mascots.hallo()}</section>
{onderzoek_tags_html()}
<section><h2 data-reveal>Hoe we prioriteren</h2><p class="lead" data-reveal>Met meerdere knelpunten tegelijk is de vraag niet wát we testen, maar in welke volgorde. We wegen elke hypothese op drie punten.</p>
<div class="facts">{priority_html}</div>{u_prio}{mascots.ship()}</section>
<section><h2 data-reveal>Wat je kunt verwachten</h2><p class="lead" data-reveal>Korte lijnen, geen dikke rapporten. Na elke afgeronde test krijg je een update met de uitkomst, de learning, en wat we daarna gaan testen — terug te zien in de testtijdlijn van je eigen <a href="/cases/">case</a>.</p>
<p><a class="btn" href="#afspraak">Plan je gratis quickscan</a></p></section>'''
    return page(
        "Werkwijze",
        "Hoe een CRO-traject bij Boldframe werkt: onderzoek naar data én klanten, hypothese, A/B-test en implementatie, met prioritering op impact, zekerheid en inspanning.",
        "/werkwijze/",
        body,
    )


def build_over_ons():
    stats_html = "".join(
        f'<div data-reveal style="--d:{i}"><b data-count="{v}" data-suffix="{s}">{v}{s}</b><span>{l}</span></div>'
        for i, (v, s, l) in enumerate(OVER_ONS_STATS)
    )
    body = f'''<header class="hero">{HERO_BG}<h1 class="case">Ik werk zelf aan je webshop.</h1><p>Boldframe is Roy van Hees. Je praat dus met degene die ook het werk doet: onderzoek, analyse en het doorvoeren van de verbeteringen.</p></header>
<section><h2 data-reveal>Hoe ik werk</h2><p class="lead" data-reveal style="max-width:66ch">Ik geloof niet in giswerk of onderbuikgevoel. Elke aanpassing is eerst een hypothese die ik onderbouw met onderzoek naar jouw klanten. Heb je genoeg bestellingen, dan toets ik hem met een A/B-test tegen de huidige situatie. Heb je die niet, dan voer ik hem door op basis van het onderzoek en meet ik vooraf en achteraf. Ook de tests die niet werkten laat ik zien in de <a href="/cases/">testtijdlijnen</a>, want ook dat is bewijs.</p>
<div class="stats">{stats_html}</div>{mascots.juggle()}</section>
<section><div class="about"><img class="about-photo" src="/assets/img/roy.jpg" alt="Roy van Hees, oprichter van Boldframe" width="190" height="190" data-reveal><div><h2 data-reveal>Roy van Hees</h2>
<p class="lead" data-reveal style="max-width:66ch">Ik werk al elf jaar in de e-commerce. Ik begon met het bouwen van webshops, vooral in WooCommerce en Shopify, en richt me inmiddels volledig op onderzoek en conversie-optimalisatie. Dat bouwen komt nog steeds van pas: ik weet wat er technisch kan en wat een aanpassing kost.</p>
<p class="lead" data-reveal style="max-width:66ch">Ik ben gek op het uitpluizen van data en van wat klanten zeggen, en op het maken van meetbare impact voor webshops. Ik neem maximaal drie nieuwe webshops per maand aan en laat niets liggen.</p>
<p class="lead" data-reveal style="max-width:66ch">Een uplift beloof ik alleen waar ik hem ook kan meten. Bij Groei, en bij Start vanaf 1.000 bestellingen per maand, geef ik een <a href="/prijzen/#garantie">+5%-garantie</a>. Daaronder kan ik een effect niet betrouwbaar genoeg meten, en dan beloof ik ook niets. Ook lever ik geen losse lijst op die je daarna zelf moet uitvoeren. Ik werk in een samenwerking waarin ik het onderzoek doe, de audit uitvoer en de verbeteringen doorvoer.</p>
<p class="lead" data-reveal style="max-width:66ch">Ik ben 28 en woon met mijn vrouw en twee zoontjes in Maassluis. <a href="mailto:roy@boldframe.nl">roy@boldframe.nl</a></p></div></div></section>
{build_testimonials()}
<section><h2 data-reveal>Hoe het traject eruitziet</h2><p class="lead" data-reveal style="max-width:66ch">Onderzoek, hypothese, test of doorvoeren, learning: dezelfde stappen bij elke shop. Bekijk een <a href="/werkwijze/#voorbeeldtraject">voorbeeldtraject</a> of kijk wat het heeft opgeleverd in de <a href="/cases/">cases</a>.</p>
<p><a class="btn" href="#afspraak">Plan een kennismaking</a></p></section>'''
    return page(
        "Over ons",
        "Boldframe is Roy van Hees: conversie-optimalisatie voor webshops op basis van onderzoek en data, niet onderbuikgevoel. Ik werk zelf aan je webshop.",
        "/over-ons/",
        body,
    )


def build_bedankt():
    picks = ["black-friday-checklist-webshop", "goede-conversieratio-webshop", "hoeveel-verkeer-om-te-testen"]
    rows = "".join(f'<li><a class="row" href="/insights/{sl}/"><h3>{INSIGHTS[sl]["title"]}</h3><span>{fmt_date(INSIGHTS[sl]["date"])}</span></a></li>' for sl in picks)
    body = f'''<header class="hero">{HERO_BG}<h1 class="case">Je inschrijving is bevestigd.</h1><p>Bedankt, je staat op de lijst. Je ontvangt ongeveer één keer per maand een korte mail met één test van een webshop en wat we ervan leerden.</p></header>
<section class="art"><h2>Alvast lezen</h2><p>Drie artikelen waar we vaak op terugkomen:</p><ul class="insight-list">{rows}</ul>
<p>Bekijk ook de <a href="/cases/">cases</a> of lees hoe we <a href="/werkwijze/">werken</a>. Uitschrijven kan altijd via de link onderaan elke mail. Een vraag of reactie? Mail gerust naar <a href="mailto:roy@boldframe.nl">roy@boldframe.nl</a>.</p></section>'''
    return page("Inschrijving bevestigd", "Je inschrijving voor de nieuwsbrief van Boldframe is bevestigd.", "/nieuwsbrief/bedankt/", body, noindex=True)


def build_privacy():
    ga = ""
    if GA_ID:
        ga = "<h2>Statistieken</h2><p>Met jouw toestemming gebruiken we Google Analytics 4 om te meten hoe de website wordt gebruikt, zodat we hem kunnen verbeteren. Daarvoor worden cookies geplaatst en gegevens zoals je pagina\u2019s, apparaat en ongeveer locatie verwerkt door Google. Zonder toestemming laden we Google Analytics niet. Je kunt je keuze altijd wijzigen via \u2018Cookie-instellingen\u2019 onderaan de pagina.</p>"
    nl = ""
    if BREVO_FORM_URL:
        nl = "<h2>Nieuwsbrief (Brevo)</h2><p>Als je je inschrijft voor de nieuwsbrief, verwerken we je e-mailadres en het moment van inschrijven. Daarvoor vragen we je uitdrukkelijk toestemming, en je bevestigt je inschrijving via een e-mail (dubbele opt-in). We versturen de mails via Brevo, een e-maildienst met vestiging in Frankrijk, die je gegevens namens ons verwerkt. We sturen ongeveer één mail per maand. In elke mail staat een uitschrijflink. Na uitschrijving verwijderen we je e-mailadres uit de lijst. Je kunt je toestemming altijd intrekken.</p>"
    body = f'''<header class="hero">{HERO_BG}<h1 class="case">Privacyverklaring</h1><p>Hoe Boldframe omgaat met jouw gegevens. Laatst bijgewerkt: oktober 2026.</p></header>
<section class="art"><h2>Wie zijn wij</h2><p>Boldframe, Zwarte Zee 98, Maassluis. BTW-nummer NL002393881B08. Contact: <a href="mailto:roy@boldframe.nl">roy@boldframe.nl</a> of 06-37617728. Boldframe is verantwoordelijk voor de verwerking van de gegevens die in deze verklaring staan.</p>
<h2>Welke gegevens we verwerken</h2><p>Wij gebruiken op deze website geen contactformulieren. Je kunt ons mailen, bellen of een afspraak inplannen. Dan verwerken we alleen de gegevens die je zelf met ons deelt, zoals je naam, e-mailadres, telefoonnummer en de inhoud van je bericht. We gebruiken die om contact met je op te nemen en om een eventuele samenwerking voor te bereiden.</p>
<h2>Afspraak inplannen (Calendly)</h2><p>Voor het plannen van een gesprek gebruiken we Calendly. Als je een afspraak boekt, verwerkt Calendly je naam, e-mailadres en het gekozen tijdstip, volgens het eigen privacybeleid van Calendly.</p>
<h2>Lettertypen</h2><p>De website laadt het lettertype Archivo via Google Fonts. Daarbij ontvangt Google je IP-adres.</p>
{ga}
{nl}
<h2>Bewaartermijn</h2><p>We bewaren gegevens niet langer dan nodig is voor het doel waarvoor je ze hebt gegeven, of zolang de wet dat vraagt.</p>
<h2>Je rechten</h2><p>Je kunt ons vragen om inzage in, correctie of verwijdering van je gegevens, of bezwaar maken tegen de verwerking. Stuur daarvoor een e-mail naar <a href="mailto:roy@boldframe.nl">roy@boldframe.nl</a>. Heb je een klacht? Dan kun je die indienen bij de Autoriteit Persoonsgegevens.</p></section>'''
    return page("Privacyverklaring", "Privacyverklaring van Boldframe: welke gegevens we verwerken en waarom.", "/privacy/", body)


def build_sitemap():
    base = SITE_URL.rstrip("/")
    paths = ["/", "/cases/", "/diensten/", "/diensten/webshop-verhuizen/", "/prijzen/", "/werkwijze/", "/over-ons/", "/insights/", "/onderzoek/", "/onderzoek/7e-scan/", "/onderzoek/google-scholar/"]
    paths += [f"/cases/{slug}/" for slug in CASES]
    paths += [f"/insights/{slug}/" for slug in LIVE_ORDER]
    urls = []
    for pth in paths:
        en = i18n.en_path(pth)
        alt = (f'<xhtml:link rel="alternate" hreflang="nl" href="{base}{pth}"/><xhtml:link rel="alternate" hreflang="en" href="{base}{en}"/>'
               f'<xhtml:link rel="alternate" hreflang="x-default" href="{base}{pth}"/>') if en else ""
        urls.append(f"<url><loc>{base}{pth}</loc>{alt}</url>")
        if en:
            urls.append(f"<url><loc>{base}{en}</loc>{alt}</url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">'
            + "".join(urls) + "</urlset>\n")


def build_robots():
    if LIVE:
        return f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL.rstrip('/')}/sitemap.xml\n"
    return "User-agent: *\nDisallow: /\n\n# Stage-omgeving. Zet LIVE = True in build.py bij livegang.\n"


E7_QUESTIONS = {
 "Relevantie": [
  [
   "Homepage / Ads",
   "Sluit de hero-headline en visual direct aan bij de primaire zoekintentie / advertentiebelofte?"
  ],
  [
   "Homepage",
   "Is binnen 3 seconden duidelijk wat voor soort webshop dit is en welke productcategorieën er verkocht worden?"
  ],
  [
   "Homepage",
   "Is de doelgroep ('voor wie is dit?') direct herkenbaar in beeldtaal en tone-of-voice?"
  ],
  [
   "Landingpages / PLP",
   "Overeenstemming tussen zoekterm/filter en pagina-titel/H1 (geen misleidende of lege pagina's)?"
  ],
  [
   "PLP / PDP",
   "Worden unieke verkoopeigenschappen (USP's) direct getoond in de header of boven de vouw?"
  ],
  [
   "PDP",
   "Is de prijs-kwaliteitverhouding direct logisch (prijsklasse past bij merkuitstraling en product)?"
  ]
 ],
 "Vertrouwen": [
  [
   "Global Header",
   "Zijn onafhankelijke keurmerken (bijv. Trustpilot) of reviewscores zichtbaar?"
  ],
  [
   "Global Footer",
   "Zijn KvK, BTW-nummer, fysiek adres en klantenservicegegevens eenvoudig vindbaar?"
  ],
  [
   "PDP",
   "Zijn er authentieke klantreviews aanwezig op productniveau inclusief cijfer-breakdown?"
  ],
  [
   "Global",
   "Is het visuele ontwerp professioneel, modern en consistent?"
  ],
  [
   "PDP / Cart",
   "Worden bekende merklogo's van betaal- en verzendpartners getoond?"
  ],
  [
   "PDP",
   "Is social proof aanwezig (bijv. '1.200+ keer verkocht' of 'Populaire keuze')?"
  ]
 ],
 "Oriëntatie": [
  [
   "Global Header",
   "Is de zoekbalk altijd prominent aanwezig, direct herkenbaar en voorzien van duidelijke placeholder-tekst?"
  ],
  [
   "Global Navigation",
   "Is het hoofdmenu ingedeeld in herkenbare categorieën met een heldere visuele hiërarchie?"
  ],
  [
   "PLP",
   "Zijn er category-specifieke filters aanwezig (maat, kleur, prijs, materiaal) op een logische plek?"
  ],
  [
   "PLP",
   "Staat het totaal aantal gevonden producten duidelijk vermeld en past dit dynamisch aan bij filteren?"
  ],
  [
   "PDP",
   "Is de primaire Call-to-Action ('In winkelmand') het meest opvallende element op het scherm?"
  ],
  [
   "Checkout",
   "Is de navigatie in de checkout afgeschermd (enclosed checkout) om afleiding te voorkomen?"
  ]
 ],
 "Stimulans": [
  [
   "PLP",
   "Staat de standaardsortering op 'Meest populair' of 'Best verkocht' in plaats van alfabetisch?"
  ],
  [
   "PLP / PDP",
   "Zijn kortingen, actieprijzen en besparingen helder visueel geaccentueerd?"
  ],
  [
   "PDP",
   "Zijn er minstens 4-6 hoge-resolutie foto's inclusief context-, detail- en sfeerbeelden?"
  ],
  [
   "PDP",
   "Is er sprake van cross-sell / 'Maak je set compleet' aanbevelingen met toegevoegde waarde?"
  ],
  [
   "Cart",
   "Wordt een gratis verzenddrempel visueel aangegeven (bijv. 'Nog €15 voor gratis verzending')?"
  ],
  [
   "PDP",
   "Wordt er een gevoel van schaarste of urgentie gecreëerd op een eerlijke manier?"
  ]
 ],
 "Veiligheid": [
  [
   "PDP",
   "Is de actuele voorraadstatus én concrete levertijd direct vermeld bij de koopknop?"
  ],
  [
   "PDP / Cart",
   "Zijn de exacte verzendkosten en retourvoorwaarden transparant vóór de checkout?"
  ],
  [
   "PDP",
   "Is er een maattabel, fit-guide of keuzehulp aanwezig om miskopen en twijfel te voorkomen?"
  ],
  [
   "Cart / Checkout",
   "Zijn alle kosten (totaal, BTW, toeslagen) 100% transparant zonder verrassingen?"
  ],
  [
   "PDP / Cart",
   "Is er direct een link of knop naar de klantenservice/chat voor acute vragen?"
  ],
  [
   "Checkout",
   "Is de afrondknop voorzien van een duidelijke, wettelijk correcte en actiegerichte tekst?"
  ]
 ],
 "Gemak": [
  [
   "Global Header",
   "Ondersteunt de zoekbalk autocomplete/autosuggesties met productafbeeldingen?"
  ],
  [
   "PLP",
   "Zijn reeds gekozen filters zichtbaar als 'chips' en met één klik te verwijderen?"
  ],
  [
   "PLP",
   "Ververst de pagina soepel bij filteren zonder dat de hele pagina hard moet herladen?"
  ],
  [
   "PDP",
   "Bevat de productbeschrijving makkelijk scanbare bullet points?"
  ],
  [
   "Cart",
   "Is het aantal artikelen in de winkelmand direct aan te passen zonder pagina-reload?"
  ],
  [
   "Checkout",
   "Is gast-checkout direct mogelijk?"
  ],
  [
   "Checkout",
   "Worden adresgegevens automatisch ingevuld op basis van ingevoerde postcode/huisnummer?"
  ],
  [
   "Checkout",
   "Is het aantal invulvelden in de formulieren tot een absoluut minimum beperkt?"
  ]
 ],
 "Bevestiging": [
  [
   "PDP / Cart",
   "Verschijnt er bij toevoegen aan winkelmand een duidelijke, directe visuele bevestiging?"
  ],
  [
   "Checkout",
   "Wordt er inline-validatie gebruikt bij het invullen van een veld?"
  ],
  [
   "Checkout",
   "Krijgt de gebruiker bij een foutieve invoer een heldere, hulpvaardige foutmelding?"
  ]
 ]
}

E7_LAYERS = [
    ("Relevantie", "Ben ik op de juiste plek?", "Herkenning of afwijzing"),
    ("Vertrouwen", "Kan ik dit bedrijf vertrouwen?", "Van twijfel naar zekerheid"),
    ("Oriëntatie", "Waar vind ik wat ik zoek?", "Van verwarring naar overzicht"),
    ("Stimulans", "Waarom zou ik dit nu kopen?", "Verlangen en urgentie"),
    ("Veiligheid", "Is dit een veilige keuze?", "Angst voor een miskoop"),
    ("Gemak", "Gaat het afrekenen soepel?", "Van ergernis naar rust"),
    ("Bevestiging", "Heb ik de juiste keuze gemaakt?", "Opluchting of spijt"),
]
E7_BENCH = [  # afgeronde scores per laag: jouw shop, concurrent A, B, C
    ("Relevantie", [50, 50, 45, 55]), ("Vertrouwen", [30, 80, 30, 45]), ("Oriëntatie", [15, 60, 30, 45]),
    ("Stimulans", [20, 70, 30, 60]), ("Veiligheid", [5, 55, 30, 45]), ("Gemak", [50, 60, 50, 55]), ("Bevestiging", [10, 35, 30, 25]),
]
E7_PYR_FILL = ["#d9d5f7", "#b9b1ee", "#968bdf", "#7060cf", "#4a37bf", "#2f1cb5", "#1800ad"]

def e7_pyramid_svg():
    heights, gap = [100, 44, 44, 44, 44, 44, 44], 3
    total = sum(heights) + gap * 6
    def half(y): return 300 * y / total
    out, y0 = [], 0
    for i, (name, q, em) in enumerate(E7_LAYERS):
        h = heights[i]; y1 = y0 + h; cx = 300
        pts = f"{cx-half(y0):.1f},{y0} {cx+half(y0):.1f},{y0} {cx+half(y1):.1f},{y1} {cx-half(y1):.1f},{y1}"
        col = "#14006e" if i < 3 else "#ffffff"
        ty = y1 - 14 if i == 0 else y0 + h / 2 + 7
        out.append(f'<polygon points="{pts}" fill="{E7_PYR_FILL[i]}"/><text x="{cx}" y="{ty:.1f}" text-anchor="middle" font-size="19" font-weight="800" fill="{col}">{i+1}. {name}</text>')
        y0 = y1 + gap
    return f'<svg viewBox="0 0 600 {total}" role="img" aria-label="De zeven conversielagen als piramide, van relevantie bovenaan tot bevestiging onderaan" style="max-width:600px;width:100%;height:auto;display:block;margin:0 auto">{"".join(out)}</svg>'

def e7_journey_html():
    cards = "".join(f'<li><span class="j-n">{i+1}</span><strong>{n}</strong><em>{q}</em><span class="j-em">{em}</span></li>' for i, (n, q, em) in enumerate(E7_LAYERS))
    return f'<div class="j-scroll"><ol class="j-flow">{cards}</ol></div>'

def e7_bench_html():
    labels = ["Petite Zara", "Concurrent A", "Concurrent B", "Concurrent C"]
    legend = "".join(f'<span class="bm-l bm-c{i}">{l}</span>' for i, l in enumerate(labels))
    rows = ""
    for name, vals in E7_BENCH:
        bars = "".join(f'<div class="bm-bar bm-c{i}" style="width:{max(v,4)}%"><b>{v}</b></div>' for i, v in enumerate(vals))
        rows += f'<div class="bm-row"><div class="bm-name">{name}</div><div class="bm-bars">{bars}</div></div>'
    return f'<figure class="bm"><div class="bm-legend">{legend}</div>{rows}<figcaption>Voorbeeld: score per conversielaag (0 tot 100%) van een kinderkledingwebshop tegenover drie concurrenten. De scores zijn afgerond en de concurrenten zijn anoniem gemaakt.</figcaption></figure>'

def e7_questions_html():
    out = ""
    for name, q, em in E7_LAYERS:
        items = "".join(f"<li>{t}</li>" for pt, t in E7_QUESTIONS[name])
        out += f"<details><summary>{name} ({len(E7_QUESTIONS[name])} vragen)</summary><ul>{items}</ul></details>"
    return f'<div class="faq">{out}</div>'

E7_FAQ = [
    ("Wat is de 7E-scan?", "De 7E-scan is een heuristische analyse met concurrentievergelijking van Boldframe. Je beantwoordt ruim 40 ja/nee-vragen over je webshop en die van je concurrenten en ziet per conversielaag waar je achterloopt."),
    ("Wat is een heuristische analyse?", "Een beoordeling van een website aan de hand van bewezen richtlijnen, in plaats van op basis van gebruikersdata. Het is een snelle manier om kansen te vinden, maar het bewijst niet dat een wijziging werkt."),
    ("Waar is de 7E-scan op gebaseerd?", "Op de UX-richtlijnen van het Baymard Institute voor e-commerce, gelegd op de zeven conversielagen van het model van André Morys van Konversion Kraft. De invulling als binaire scan met concurrentievergelijking is een eigen werkwijze."),
    ("Is de lijst met vragen vast?", "Nee. Je kunt eigen vragen toevoegen en vragen weglaten die niet passen. Wij houden de lijst bewust kort, ruim 40 vragen, en breiden hem af en toe uit, bijvoorbeeld bij bevestiging."),
    ("Welke concurrenten neem je mee?", "Webshops met hetzelfde hoofdproduct en dezelfde diensten. Of je vraagt de eigenaar met wie hij zich vergelijkt, zodat de uitkomst bij hem aansluit."),
    ("Is de scan genoeg om je webshop te verbeteren?", "Nee. Het is een startpunt. Combineer hem met klantonderzoek zoals gesprekken, reviews en klantenservicevragen, en toets je hypotheses met A/B-tests."),
    ("Is het sjabloon gratis?", "Ja, je kunt het sjabloon vrij downloaden als Excel-bestand."),
]

def build_7e():
    base = SITE_URL.rstrip("/")
    url = f"{base}/onderzoek/7e-scan/"
    title = "7E-scan: heuristische analyse met concurrentievergelijking voor webshops"
    dek = "Zie in een paar uur waar je webshop achterloopt op je concurrenten, aan de hand van Baymard-richtlijnen en zeven conversielagen. Met gratis sjabloon."
    plain = lambda t: re.sub(r"<[^>]+>", "", t)
    faq_html = '<section class="art"><h2>Veelgestelde vragen</h2><div class="faq">' + "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in E7_FAQ) + "</div></section>"
    graph = [
        {"@type": "Article", "headline": title, "description": dek, "datePublished": "2026-11-30", "dateModified": "2026-11-30", "inLanguage": "nl-NL", "mainEntityOfPage": url,
         "author": {"@type": "Person", "name": "Roy van Hees", "url": f"{base}/over-ons/", "jobTitle": "Oprichter Boldframe"},
         "publisher": {"@type": "Organization", "name": "Boldframe", "url": f"{base}/", "logo": {"@type": "ImageObject", "url": f"{base}/assets/img/logo-blue.png"}}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Boldframe", "item": f"{base}/"},
            {"@type": "ListItem", "position": 2, "name": "Onderzoek", "item": f"{base}/onderzoek/"},
            {"@type": "ListItem", "position": 3, "name": "7E-scan", "item": url}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in E7_FAQ]},
    ]
    schema = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False) + "</script>\n"
    body = f'''<a class="back" href="/onderzoek/">← Hoe wij onderzoek doen</a>
<header class="hero" style="padding-top:32px;padding-bottom:24px">{HERO_BG}<span class="meta">Onderzoeksmethode · Door Roy van Hees</span><h1 class="case">{title.replace("concurrentievergelijking", "concurrentie&shy;vergelijking")}</h1><p>{dek}</p></header>
<section class="art">
<p><strong>De 7E-scan is onze heuristische analyse met concurrentievergelijking.</strong> Je beantwoordt ruim 40 ja/nee-vragen over je eigen webshop en die van je concurrenten, en ziet per conversielaag waar je achterloopt en waar een eerste hypothese ligt.</p>
<h2>Waarvoor gebruiken we hem?</h2>
<p>Als startpunt van een onderzoeksperiode. Zonder veel onderzoek naar data of klanten kun je hiermee al snel zien waar je webshop steken laat vallen ten opzichte van de concurrentie, en hoe je daar dichterbij kunt komen. Je leert van wat de concurrentie doet en van bekende richtlijnen. Dat kan leiden tot hypotheses die je daarna test.</p>
<p>Ook aan een klant kun je zo laten zien waar de webshop nu staat. En vul je de scan na een paar maanden opnieuw in, dan zie je of je beter scoort dan de vorige keer en dan de concurrentie.</p>
<p>Heeft een webshop minder dan 500 bestellingen per maand, dan is een A/B-test vaak niet betrouwbaar. Dan is dit een goede basis om mee te beginnen.</p>
<h2>Waar komt hij vandaan?</h2>
<p>De 7E-scan combineert twee bronnen. De eerste is het <strong>Baymard Institute</strong>, dat op basis van uitgebreid gebruikersonderzoek UX-richtlijnen voor e-commerce publiceert. De tweede is het model met zeven conversielagen van <strong>André Morys</strong> (Konversion Kraft). Wij vonden het lastig om met zo\u2019n model als één persoon objectief vast te stellen waar een webshop staat. Daarom maakten wij er een ja/nee-lijst van: is iets aanwezig en goed uitgevoerd, ja of nee. Dat is onze eigen invulling.</p>
<h2>De zeven lagen</h2>
<p>Een bezoeker doorloopt in zijn hoofd een aantal vragen, steeds op een ander moment in de klantreis. Elke laag hoort bij zo\u2019n vraag.</p>
{e7_pyramid_svg()}
<h2>De klantreis en de emoties erachter</h2>
<p>Bij elke laag hoort een emotie. Als een laag niet op orde is, voelt de bezoeker iets negatiefs en haakt hij eerder af. Is hij wel op orde, dan voelt hij zich zekerder. Wat je moet laten zien verschilt per soort product: wie iets duurs koopt, wil zichzelf kunnen overtuigen dat het een investering is. Wie een schoonmaakmiddel koopt, wil zeker weten dat het zijn probleem oplost.</p>
{e7_journey_html()}
<h2>Zo scoor je</h2>
<p>Je klikt door je eigen webshop en door die van je concurrenten. Bij elke vraag vul je een <strong>1</strong> in als het aanwezig is en goed is uitgevoerd, en een <strong>0</strong> als het ontbreekt, gebrekkig is of frictie geeft. Twijfel je, vul dan een 0 in. De score per laag is het aantal punten gedeeld door het aantal vragen, maal 100%.</p>
<p>Dit maakt de beoordeling objectiever, maar niet volledig objectief: een vraag als \u2018is de zoekbalk prominent?\u2019 blijft een oordeel. Laat daarom liefst twee mensen onafhankelijk van elkaar scoren en bespreek de verschillen. Let ook op een laag met weinig vragen: bij bevestiging telt één antwoord voor ruim 30 procentpunt.</p>
<div class="tool"><h4>Scoor direct zelf: download het sjabloon</h4><p class="tdesc">Je hoeft de vragen hieronder niet over te typen. Het Excel-bestand bevat alle vragen, een kolom voor jouw webshop en drie concurrenten, en rekent per laag je score uit. Werk je liever in Google Sheets? Upload het bestand daar, het werkt in beide.</p><p><a class="btn" href="/assets/downloads/boldframe-7e-scan-sjabloon.xlsx" download>Download het sjabloon (Excel of Google Sheets)</a></p></div>
<p>De vragen zijn niet in steen gebeiteld. Iedereen kan eigen vragen toevoegen of vragen weglaten. Wij werken de lijst zelf ook regelmatig bij en kunnen tot ongeveer 50 vragen groeien, zeker bij bevestiging. Toch houden we hem bewust kort: met ruim 40 vragen krijg je al een goed gevoel bij waar je staat, en een langere lijst kost onnodig veel tijd om in te vullen.</p>
<p>Dit zijn de vragen uit het sjabloon, zodat je kunt zien wat er gescoord wordt. Je scoort ze in het bestand, niet hier.</p>
{e7_questions_html()}
<h2>Welke concurrenten vergelijk je?</h2>
<p>Webshops die hetzelfde hoofdproduct en dezelfde diensten aanbieden als de webshop die je beoordeelt. Het kan ook slim zijn om aan de klant te vragen welke concurrenten hij het meest relevant vindt en met wie hij zichzelf vergelijkt. Dan sluit de analyse beter aan dan wanneer jij zelf concurrenten uitzoekt.</p>
<h2>Een voorbeeld: Petite Zara</h2>
<p>Voor de kinderkledingwebshop Petite Zara (tegenwoordig Petite Z Boutique) hebben we de scan ingevuld voor de webshop en drie concurrenten. Op basis van 48 vragen (een eerdere versie van de lijst) scoorden twee CRO-experts onafhankelijk. De webshop scoorde onder het marktgemiddelde, vooral op vertrouwen, oriëntatie, stimulans en veiligheid.</p>
{e7_bench_html()}
<p>Dat leverde drie thema\u2019s op. <strong>Oriëntatie:</strong> er waren weinig relevante filters, bijvoorbeeld op maat, leeftijd, kleur en prijs. <strong>Vertrouwen:</strong> er waren weinig reviews, garanties en merken zichtbaar op de belangrijkste productpagina\u2019s. <strong>Stimulans:</strong> de productpagina\u2019s waren generiek, zonder duidelijke waardepropositie en urgentie. Dat zijn aanleidingen voor hypotheses die je daarna test, geen bewezen oplossingen.</p>
<h2>Wat doe je met de uitkomst?</h2>
<p>De lagen waar je het verst achterloopt zijn thema\u2019s waar je als eerste aan kunt werken. Per thema formuleer je een hypothese en je test die. Achteraf vul je de scan opnieuw in om te zien of je opschuift, en je kunt hem samen met je klant bespreken.</p>
<h2>Eerlijk over wat het is</h2>
<p>Dit is <strong>geen afvinklijst die garandeert dat je webshop beter wordt</strong>. Een lijst met best practices bestaat niet voor jouw bezoekers, zoals we uitleggen in ons artikel over <a href="/insights/geen-best-practices-webshop/">waarom best practice niet bestaat</a>. De 7E-scan is een raamwerk om je huidige stand van zaken in kaart te brengen. Een lage score is een aanleiding om iets te onderzoeken, geen bewijs dat iets werkt.</p>
<p>Beperk je traject dus niet tot deze scan. Praat met klanten, lees je reviews en analyseer de vragen die klanten stellen via chat, e-mail en telefoon. Zo weet je waar de twijfels zitten en kun je daar je webshop op verbeteren. Wil je zien hoe wij ook heatmaps gebruiken, lees dan <a href="/insights/heatmaps-webshop-funnel-breakdown/">heatmaps in een funnel breakdown</a>.</p>
<div class="tool"><h4>Download: het 7E-scan sjabloon</h4><p class="tdesc">Een Excel-bestand met de vragen per laag, ruimte voor jouw webshop en drie concurrenten, en een dashboard dat per laag je score uitrekent. Gratis te gebruiken.</p><p><a class="btn" href="/assets/downloads/boldframe-7e-scan-sjabloon.xlsx" download>Download het sjabloon (Excel)</a></p></div>
</section>
{faq_html}<section class="art"><div class="byline"><img src="/assets/img/roy.jpg" alt="Roy van Hees" width="72" height="72" loading="lazy"><p><strong>Geschreven door <a href="/over-ons/">Roy van Hees</a></strong>, oprichter van Boldframe. Hij werkt al elf jaar in de e-commerce en doet tegenwoordig vooral onderzoek en A/B-tests voor webshops.</p></div></section>{build_signup()}'''
    return page(title, dek, "/onderzoek/7e-scan/", body, schema)

GS_STUDIES = [
    ("Gallino &amp; Moreno (2018), <em>Manufacturing &amp; Service Operations Management</em>", "Veldexperimenten bij een grote online retailer: een virtuele paskamer met pasvorminformatie verhoogde conversie en orderwaarde en verlaagde retouren. Het was een virtuele paskamer, geen maattabel.", "Maathulp bij de maatkeuze op de productpagina, in plaats van een pop-up op het overzicht."),
    ("Fuchs, Schreier &amp; van Osselaer (2015), <em>Journal of Marketing</em>", "Klanten waarderen handgemaakte producten hoger en willen er tot ongeveer 17% meer voor betalen. Het effect speelt vooral bij cadeaus voor dierbaren.", "De maker en het atelier zichtbaar maken, en extra nadruk op de producten als cadeau."),
    ("Kirk (2019), <em>Journal of Business Research</em>", "Drie experimenten: mensen waarderen producten voor honden hoger dan voor katten. Het mechanisme is waargenomen controle, die leidt tot psychologisch eigendom.", "De naam van de hond laten graveren of borduren, met direct een voorbeeld, en een naamveld in de winkelwagen."),
    ("Gierl &amp; Huettl, onderzoek naar schaarteboodschappen", "Hoe je schaarte formuleert, bepaalt hoe de boodschap overkomt.", "\u2018Kleine oplage\u2019 in plaats van \u2018bijna uitverkocht\u2019, en alleen als het waar is."),
    ("Okada, onderzoek naar rechtvaardiging van aankopen", "Kopers willen een praktische reden hebben naast het gevoel dat iets mooi is.", "Praktische redenen naast \u2018mooi\u2019 tonen, zoals pasvorm, materiaal en wasbaarheid."),
    ("Rombach &amp; Dean, <em>Pets</em>, vol. 3", "Enquête naar voorkeuren van Amerikaanse kopers van hondenvoer, onder andere over het verwennen van de hond. Dit is onze zwakste bron.", "Alleen een voorzichtige aanwijzing om verwenners aan te spreken met ervaring in plaats van korting."),
]
GS_FAQ = [
    ("Is wetenschappelijk onderzoek bewijs dat een wijziging werkt voor mijn webshop?", "Nee. Een studie is beter onderbouwd dan een blogpost met best practices, maar het blijft een bron voor hypotheses. Het onderzoek is gedaan bij andere kopers, in een andere context en vaak in de Verenigde Staten. Of het bij jouw bezoekers werkt, moet je meten."),
    ("Hoe zoek je in Google Scholar naar onderzoek voor een webshop?", "Begin met de vraag die je hebt, bijvoorbeeld waarom mensen een maat twijfelen of waarom handgemaakt meer waard is. Vertaal die naar Engelse zoektermen. Een AI-chatbot kan daarbij helpen. Zoek elke voorgestelde studie daarna zelf op in Google Scholar, want chatbots verzinnen bronnen."),
    ("Moet je het hele artikel lezen?", "Liefst wel, of in elk geval de methode. Een abstract geeft de conclusie, maar niet hoeveel mensen meededen of hoe de test is opgezet. Noteer daarom altijd wat je gelezen hebt. Bij meerdere studies in ons voorbeeld lazen we alleen het abstract."),
    ("Hoe beoordeel je hoe sterk een studie is?", "Een gerandomiseerd experiment in een echte webshop weegt zwaarder dan een enquête of een kleine steekproef. Kijk ook naar de steekproef, het land en het type product. Het bronnenlogboek hieronder helpt je dat vast te leggen."),
    ("Past dit ook bij een webshop met weinig bestellingen?", "Juist daar. Heb je te weinig bestellingen voor een A/B-test, dan kun je wijzigingen baseren op klantonderzoek en wetenschappelijk onderzoek en daarna de ontwikkeling meten. Je bewijst dan niet dat een wijziging werkt, maar je onderbouwt wel waarom je haar doet."),
    ("Zijn de uitkomsten van jullie voorbeeldshop al bekend?", "Nee. De webshop uit het voorbeeld is nog niet live met de nieuwe opzet. We meten na de livegang en delen dan wat we leerden."),
]

def build_gs():
    base = SITE_URL.rstrip("/")
    url = f"{base}/onderzoek/google-scholar/"
    title = "Google Scholar: wetenschappelijk onderzoek gebruiken voor je webshop"
    dek = "Hoe wij studies zoeken, beoordelen en vertalen naar hypotheses voor een webshop, ook als er te weinig bestellingen zijn voor een A/B-test. Met gratis bronnenlogboek."
    plain = lambda t: re.sub(r"<[^>]+>", "", t)
    faq_html = '<section class="art"><h2>Veelgestelde vragen</h2><div class="faq">' + "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in GS_FAQ) + "</div></section>"
    rows = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in GS_STUDIES)
    table = f'<table class="cmp"><thead><tr><th>Studie</th><th>Wat zegt de studie?</th><th>Wat we ermee deden</th></tr></thead><tbody>{rows}</tbody></table>'
    graph = [
        {"@type": "Article", "headline": title, "description": dek, "datePublished": "2026-12-17", "dateModified": "2026-12-17", "inLanguage": "nl-NL", "mainEntityOfPage": url,
         "author": {"@type": "Person", "name": "Roy van Hees", "url": f"{base}/over-ons/", "jobTitle": "Oprichter Boldframe"},
         "publisher": {"@type": "Organization", "name": "Boldframe", "url": f"{base}/", "logo": {"@type": "ImageObject", "url": f"{base}/assets/img/logo-blue.png"}}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Boldframe", "item": f"{base}/"},
            {"@type": "ListItem", "position": 2, "name": "Onderzoek", "item": f"{base}/onderzoek/"},
            {"@type": "ListItem", "position": 3, "name": "Google Scholar", "item": url}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in GS_FAQ]},
    ]
    schema = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False) + "</script>\n"
    body = f'''<a class="back" href="/onderzoek/">← Hoe wij onderzoek doen</a>
<header class="hero" style="padding-top:32px;padding-bottom:24px">{HERO_BG}<span class="meta">Onderzoeksmethode · Door Roy van Hees</span><h1 class="case">{title}</h1><p>{dek}</p></header>
<section class="art">
<p><strong>Google Scholar is een zoekmachine voor wetenschappelijke studies, en een onderschatte bron voor webshops.</strong> Wij gebruiken studies niet als bewijs, maar als goed onderbouwde bron voor hypotheses die we daarna toetsen of na livegang meten.</p>
<h2>Waarom niet gewoon best practices?</h2>
<p>Lijsten met best practices zeggen vaak wat bij iemand anders werkte, zonder dat je weet waarom of bij wie. Daarom schreven we al dat <a href="/insights/geen-best-practices-webshop/">best practice voor jouw bezoekers niet bestaat</a>. Een wetenschappelijke studie vertelt je meestal wel wie er meededen, wat er gemeten is en waarom het effect volgens de onderzoekers ontstaat. Dat maakt een hypothese sterker. Het maakt haar niet waar.</p>
<h2>Zo gaan wij te werk</h2>
<ol>
<li><strong>Begin met een vraag uit je klantonderzoek.</strong> Niet met een onderwerp dat je interessant vindt, maar met iets wat klanten twijfelen, vragen of zeggen.</li>
<li><strong>Zoek op Engelse termen.</strong> Een AI-chatbot is handig voor zoektermen en titels. <strong>Zoek elke studie daarna zelf op in Google Scholar</strong>: chatbots verzinnen bronnen.</li>
<li><strong>Lees wat nodig is en noteer wat je las.</strong> Een abstract geeft de conclusie, niet de methode. Schrijf op of je het abstract, de methode of het hele artikel las.</li>
<li><strong>Beoordeel de sterkte.</strong> Een gerandomiseerd experiment in een echte webshop weegt zwaarder dan een enquête onder een kleine groep.</li>
<li><strong>Vraag of het voor jouw klanten geldt.</strong> Veel onderzoek komt uit de Verenigde Staten. Een Europese koper bij een kleine webshop is een ander mens, met andere gewoonten en verwachtingen.</li>
<li><strong>Maak er een hypothese van en leg vast hoe je meet.</strong></li>
</ol>
<h2>Een voorbeeld: een webshop voor handgemaakte jasjes voor honden</h2>
<p>Dit is een klant van ons CRO Kickstart: een webshop met te weinig bestellingen voor A/B-tests, waarvan we de site opnieuw opbouwen op basis van onderzoek. De klant blijft anoniem. We combineerden het gesprek met de eigenaar, tientallen gecodeerde klantreviews, shopdata, een concurrentievergelijking en wetenschappelijke studies. Dit is hoe de studies terugkomen in het ontwerp:</p>
{table}
<p>Let op: bij meerdere van deze studies lazen we alleen het abstract of de samenvatting, niet het volledige artikel. De laatste bron is een enquête en dus onze zwakste. Daarom noemen we het aanwijzingen, geen feiten.</p>
<h2>Wat we er concreet mee deden</h2>
<p>Het doel van de nieuwe opzet is meer conversie. Of dat lukt, weten we pas na de livegang. Dit meten we dan:</p>
<ul>
<li>de add-to-cart-ratio en het gebruik van de maathulp;</li>
<li>ruilingen door een verkeerde maat;</li>
<li>orderwaarde en het aandeel bestellingen met twee of meer producten;</li>
<li>het afronden van de checkout en het aantal annuleringen;</li>
<li>herhaalaankopen en reviews met foto.</li>
</ul>
<p>Zonder A/B-test bewijzen we niet dat de studies de oorzaak zijn van een verbetering. We kunnen wel laten zien wat we bouwden, waarom, en wat er daarna gebeurde. Zodra de uitkomsten er zijn, delen we ze hier.</p>
<h2>Wanneer zet je het niet in?</h2>
<ul>
<li>Als je geen vraag uit klantonderzoek hebt. Dan zoek je onderzoek dat je eigen aanname bevestigt.</li>
<li>Als de studie over een heel ander publiek, product of land gaat en je niet kunt uitleggen waarom het toch past.</li>
<li>Als je een studie alleen via een samenvatting of een chatbot kent en haar niet zelf hebt opgezocht.</li>
<li>Als je er een belofte van wilt maken richting een klant. Een studie is geen garantie.</li>
</ul>
<div class="tool"><h4>Download: het bronnenlogboek</h4><p class="tdesc">Een Excel-bestand om per studie vast te leggen wat je las, hoe sterk het bewijs is, of het voor jouw klanten geldt en hoe je het gaat meten. Met een voorbeeldrij. Gratis te gebruiken.</p><p><a class="btn" href="/assets/downloads/boldframe-bronnenlogboek.xlsx" download>Download het bronnenlogboek (Excel of Google Sheets)</a></p></div>
<h2>Eerlijk over wat het is</h2>
<p>Wetenschappelijk onderzoek maakt je hypotheses beter, maar het vervangt geen klantonderzoek en geen test. Combineer het met gesprekken, reviews en klantvragen, en zie de <a href="/onderzoek/7e-scan/">7E-scan</a> voor een snelle eerste analyse. Heb je te weinig bestellingen voor A/B-tests? Dan lees je op onze <a href="/prijzen/">prijzenpagina</a> hoe de CRO Kickstart werkt.</p>
</section>
{faq_html}<section class="art"><div class="byline"><img src="/assets/img/roy.jpg" alt="Roy van Hees" width="72" height="72" loading="lazy"><p><strong>Geschreven door <a href="/over-ons/">Roy van Hees</a></strong>, oprichter van Boldframe. Hij werkt al elf jaar in de e-commerce en doet tegenwoordig vooral onderzoek en A/B-tests voor webshops.</p></div></section>{build_signup()}'''
    return page(title, dek, "/onderzoek/google-scholar/", body, schema)

ONDERZOEK_METHODS = [
    ("7E-scan: heuristische analyse met concurrentievergelijking", "/onderzoek/7e-scan/", "Zie per conversielaag waar je webshop achterloopt op je concurrenten."),
    ("Heatmaps in een funnel breakdown", "/insights/heatmaps-webshop-funnel-breakdown/", "De klantreis naast elkaar, met notities en thema\u2019s."),
    ("Google Scholar: wetenschappelijk onderzoek voor je webshop", "/onderzoek/google-scholar/", "Studies zoeken, beoordelen en vertalen naar hypotheses, met gratis bronnenlogboek."),
]

def onderzoek_tags_html(h2="Hoe wij onderzoek doen"):
    tags = "".join(f'<a class="tag" href="{u}">{t}</a>' for t, u, d in ONDERZOEK_METHODS)
    return f'<section><h2 data-reveal>{h2}</h2><p class="lead" data-reveal style="max-width:66ch">Onderzoek naar je klanten en je webshop is het begin van elke hypothese. Dit zijn de methoden waar we over schrijven. <a href="/onderzoek/">Bekijk alle methoden →</a></p><div class="tags" data-reveal>{tags}</div></section>'

def build_onderzoek():
    base = SITE_URL.rstrip("/")
    rows = "".join(f'<li data-reveal style="--d:{i}"><a class="row" href="{u}"><h3>{t}</h3><span>{d}</span></a></li>' for i, (t, u, d) in enumerate(ONDERZOEK_METHODS))
    graph = [{"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Boldframe", "item": f"{base}/"}, {"@type": "ListItem", "position": 2, "name": "Onderzoek", "item": f"{base}/onderzoek/"}]}]
    schema = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False) + "</script>\n"
    body = f'''<header class="hero">{HERO_BG}<h1 style="font-size:clamp(36px,7vw,64px)">Hoe wij onderzoek doen.</h1><p>Elke test begint met onderzoek naar je klanten en je webshop. Hier lees je welke methoden we gebruiken, wanneer, en wat we ermee doen.</p></header>
<section class="art"><p>Geen enkele methode vertelt het hele verhaal. Daarom combineren we data, klantonderzoek en onderzoek naar je webshop, bundelen we de inzichten in thema\u2019s en toetsen we de hypotheses met A/B-tests. Er komen steeds meer methoden bij.</p><ul class="list meth-list">{rows}</ul></section>
<section class="art"><p>Lees ook hoe een traject er in de praktijk uitziet op onze pagina over de <a href="/werkwijze/">werkwijze</a>.</p></section>{build_signup()}'''
    return page("Hoe wij onderzoek doen", "De onderzoeksmethoden van Boldframe voor webshops: 7E-scan, heatmaps in een funnel breakdown en meer.", "/onderzoek/", body, schema)


def write(path, content):
    _write(path, content)
    if path.startswith("/") and path.endswith("/") and i18n.en_path(path) and content.lstrip().startswith("<!DOCTYPE"):
        _write(i18n.en_path(path), i18n.to_english(content, path))


def _write(path, content):
    full = os.path.join(ROOT, path.lstrip("/"), "index.html") if path.endswith("/") else os.path.join(ROOT, path.lstrip("/"))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", os.path.relpath(full, ROOT))


def main():
    write("/", build_home())
    write("/cases/", build_cases_index())
    for slug, c in CASES.items():
        write(f"/cases/{slug}/", build_case(slug, c))
    write("/insights/", build_insights_index())
    for slug in LIVE_ORDER:
        write(f"/insights/{slug}/", build_insight(slug, INSIGHTS[slug]))
    # voorbeeldpagina's van geplande insights (noindex), zodat je ze kunt nalezen vóór de publicatiedatum
    for d in ("voorbeeld", os.path.join("en", "preview")):
        shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
    for slug in SCHEDULED:
        en_nl = i18n.SLUGS.get(f"/insights/{slug}/")
        if en_nl:
            i18n.SLUGS[f"/voorbeeld/{slug}/"] = "/en/preview/" + en_nl.rstrip("/").rsplit("/", 1)[1] + "/"
        write(f"/voorbeeld/{slug}/", build_insight(slug, INSIGHTS[slug], preview=True))
    write("/diensten/", build_diensten())
    write("/diensten/webshop-verhuizen/", build_verhuizen())
    write("/gratis-quickscan/", build_landing())
    write("/prijzen/", build_prijzen())
    write("/werkwijze/", build_werkwijze())
    write("/onderzoek/", build_onderzoek())
    write("/onderzoek/7e-scan/", build_7e())
    write("/onderzoek/google-scholar/", build_gs())
    write("/over-ons/", build_over_ons())
    write("/privacy/", build_privacy())
    write("/nieuwsbrief/bedankt/", build_bedankt())
    for name, content in (("sitemap.xml", build_sitemap()), ("robots.txt", build_robots()), ("llms.txt", build_llms())):
        with open(os.path.join(ROOT, name), "w", encoding="utf-8") as f:
            f.write(content)
        print("wrote", name)

    en_home_done = True
    i18n.translate_xlsx(os.path.join(ROOT, "assets/downloads/boldframe-7e-scan-sjabloon.xlsx"), os.path.join(ROOT, "assets/downloads/boldframe-7e-scan-template.xlsx"))
    keys, paths = i18n.save_missing()
    print(f"EN: {len(keys)} ontbrekende vertalingen (zie i18n/todo.json)" + (f"; onbekende paden: {paths}" if paths else ""))

    # 404
    body = f'<header class="hero">{HERO_BG}<h1 class="case">Pagina niet gevonden</h1><p>Deze pagina bestaat niet (meer). <a href="/">Terug naar de homepage</a>.</p></header>'
    write("/404.html", page("Pagina niet gevonden", "404 — Boldframe", "/404.html", body))


if __name__ == "__main__":
    main()
