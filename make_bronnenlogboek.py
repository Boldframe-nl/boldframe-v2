#!/usr/bin/env python3
"""Maakt het Excel-bronnenlogboek bij de methodepagina 'Google Scholar' (NL en EN). Opnieuw draaien overschrijft de bestanden."""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation

BLUE = "1800AD"; F = "Arial"
S = {
 "nl": dict(
  file="assets/downloads/boldframe-bronnenlogboek.xlsx", s1="Bronnen", s2="Uitleg",
  title="Bronnenlogboek: wetenschappelijk onderzoek voor je webshop",
  intro="Vul alleen de gele cellen in. Eén rij per studie. De eerste rij is een voorbeeld: overschrijf of verwijder hem.",
  hdr=["Studie (auteurs, jaar, tijdschrift)", "Gelezen", "Wat zegt de studie?", "Hoe sterk is het bewijs?", "Geldt dit voor jouw klanten?", "Waarom wel of niet?", "Hypothese of ontwerpkeuze", "Gemeten met"],
  gelezen=["Alleen abstract", "Methode gelezen", "Volledig artikel"],
  sterk=["Sterk: gerandomiseerd veldexperiment", "Middel: lab- of online-experiment", "Zwak: enquête of kleine steekproef", "Onbekend"],
  geldt=["Ja", "Misschien", "Nee"],
  ex=["Gallino & Moreno (2018), Manufacturing & Service Operations Management", "Alleen abstract",
      "Veldexperimenten bij een grote online retailer: een virtuele paskamer met pasvorminformatie verhoogde conversie en orderwaarde en verlaagde retouren.",
      "Sterk: gerandomiseerd veldexperiment", "Misschien", "Het ging om een virtuele paskamer bij een grote retailer, niet om een maattabel in een kleine shop.",
      "Als we maathulp bij de maatkeuze op de productpagina tonen, kiezen bezoekers vaker een maat en ruilen ze minder.", "Maat-ruilingen, add-to-cart-ratio"],
  uitleg=[("Zo gebruik je dit logboek", None),
   ("Gelezen", "Wees eerlijk over wat je las. Een abstract geeft de conclusie, niet de methode. Je ziet daarin niet hoeveel mensen meededen of hoe de test was opgezet."),
   ("Hoe sterk", "Sterk = gerandomiseerd experiment in een echte webshop of met echte klanten. Middel = experiment in een lab of online met proefpersonen. Zwak = enquête, kleine steekproef of één onderzoek zonder herhaling. Dit is een vuistregel van Boldframe, geen wetenschappelijke maat."),
   ("Geldt dit voor jouw klanten", "Veel onderzoek komt uit de Verenigde Staten, vaak met studenten of grote retailers. Een Europese koper van een kleine webshop kan anders reageren. Schrijf op waarom het wel of niet past."),
   ("Zoeken met een AI-chatbot", "Een chatbot kan zoektermen en titels voorstellen. Zoek elke studie zelf op in Google Scholar voordat je hem noteert: chatbots verzinnen bronnen."),
   ("Let op", "Een studie is een hypothese-bron, geen bewijs voor jouw webshop. Vul daarom altijd de kolom Gemeten met in en controleer na afloop of het werkte."),
   ("Bron", "Meer uitleg: boldframe.nl/onderzoek/google-scholar/")]),
 "en": dict(
  file="assets/downloads/boldframe-source-log.xlsx", s1="Sources", s2="Explanation",
  title="Source log: scientific research for your online store",
  intro="Fill in the yellow cells only. One row per study. The first row is an example: overwrite or delete it.",
  hdr=["Study (authors, year, journal)", "Read", "What does the study say?", "How strong is the evidence?", "Does this apply to your customers?", "Why or why not?", "Hypothesis or design choice", "Measured with"],
  gelezen=["Abstract only", "Read the method", "Read the full article"],
  sterk=["Strong: randomised field experiment", "Medium: lab or online experiment", "Weak: survey or small sample", "Unknown"],
  geldt=["Yes", "Maybe", "No"],
  ex=["Gallino & Moreno (2018), Manufacturing & Service Operations Management", "Abstract only",
      "Field experiments at a large online retailer: a virtual fitting room with fit information increased conversion and order value and lowered returns.",
      "Strong: randomised field experiment", "Maybe", "It was a virtual fitting room at a large retailer, not a size chart in a small store.",
      "If we show size help at the size choice on the product page, visitors choose a size more often and exchange less.", "Size exchanges, add-to-cart ratio"],
  uitleg=[("How to use this log", None),
   ("Read", "Be honest about what you read. An abstract gives the conclusion, not the method. It does not show how many people took part or how the test was set up."),
   ("How strong", "Strong = randomised experiment in a real store or with real customers. Medium = experiment in a lab or online with participants. Weak = survey, small sample or a single study without replication. This is a Boldframe rule of thumb, not a scientific measure."),
   ("Does this apply", "A lot of research comes from the United States, often with students or large retailers. A European shopper at a small store may react differently. Write down why it does or does not fit."),
   ("Searching with an AI chatbot", "A chatbot can suggest search terms and titles. Look up every study yourself in Google Scholar before you note it: chatbots invent sources."),
   ("Note", "A study is a source of hypotheses, not proof for your store. So always fill in the Measured with column and check afterwards whether it worked."),
   ("Source", "More explanation: boldframe.nl/en/research/google-scholar/")]),
}
def build(lang):
    d = S[lang]
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = d["s1"]
    thin = Side(style="thin", color="C9C7D9"); box = Border(left=thin, right=thin, top=thin, bottom=thin)
    hfill = PatternFill("solid", fgColor=BLUE); yfill = PatternFill("solid", fgColor="FFFF99")
    ws["A1"] = d["title"]; ws["A1"].font = Font(name=F, size=16, bold=True, color=BLUE)
    ws["A2"] = d["intro"]; ws["A2"].font = Font(name=F, size=10, italic=True)
    for i, h in enumerate(d["hdr"], 1):
        c = ws.cell(row=4, column=i, value=h); c.font = Font(name=F, bold=True, color="FFFFFF"); c.fill = hfill; c.border = box
        c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[4].height = 34
    dvs = {}
    for col, key in ((2, "gelezen"), (4, "sterk"), (5, "geldt")):
        dv = DataValidation(type="list", formula1='"' + ",".join(d[key]) + '"', allow_blank=True); ws.add_data_validation(dv); dvs[col] = dv
    for r in range(5, 35):
        for col in range(1, 9):
            c = ws.cell(row=r, column=col); c.fill = yfill; c.font = Font(name=F, color="0000FF"); c.border = box
            c.alignment = Alignment(wrap_text=True, vertical="top")
            if col in dvs: dvs[col].add(c)
    for i, v in enumerate(d["ex"], 1): ws.cell(row=5, column=i, value=v)
    for col, w in zip("ABCDEFGH", (34, 18, 44, 26, 18, 38, 44, 24)): ws.column_dimensions[col].width = w
    ws.freeze_panes = "A5"
    w2 = wb.create_sheet(d["s2"])
    for i, (a, b) in enumerate(d["uitleg"], 1):
        ca = w2.cell(row=i * 2 - 1, column=1, value=a)
        ca.font = Font(name=F, size=16 if b is None else 11, bold=True, color=BLUE)
        if b:
            cb = w2.cell(row=i * 2 - 1, column=2, value=b); cb.font = Font(name=F); cb.alignment = Alignment(wrap_text=True, vertical="top")
            ca.alignment = Alignment(vertical="top"); w2.row_dimensions[i * 2 - 1].height = 62
    w2.column_dimensions["A"].width = 26; w2.column_dimensions["B"].width = 95
    wb.save(d["file"])
for l in ("nl", "en"): build(l)
