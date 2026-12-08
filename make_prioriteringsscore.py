#!/usr/bin/env python3
"""Maakt het Excel-sjabloon bij de insight 'Testen met weinig verkeer' (NL en EN). Opnieuw draaien overschrijft de bestanden."""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.comments import Comment

BLUE = "1800AD"
S = {
 "nl": dict(
  file="assets/downloads/boldframe-prioriteringsscore.xlsx", s1="Prioritering", s2="Logboek", s3="Uitleg",
  title="Welk probleem pak je als eerste aan?",
  intro="Vul alleen de gele cellen in. Score = impact × zekerheid ÷ inspanning. De rij met de hoogste score staat bovenaan het rangnummer (1).",
  hdr=["#", "Idee of probleem", "Thema", "Bewijs uit onderzoek", "Impact (1-5)", "Zekerheid (1-5)", "Inspanning (1-5)", "Score", "Rang"],
  ex=["1", "Verzendkosten eerder tonen (voorbeeld, overschrijf of verwijder deze rij)", "Verzendkosten", "Genoemd in de koopmotieven-survey en in reviews", 4, 4, 2],
  log_title="Logboek van wijzigingen",
  log_intro="Schrijf elke wijziging op de dag zelf op. Zo kun je later herleiden waarom je cijfers veranderden.",
  log_hdr=["Datum", "Wat is er gewijzigd?", "Pagina of onderdeel", "Waarom (thema uit onderzoek)", "Opmerking (campagnes, acties, seizoen)"],
  log_ex=["Voorbeeld: verzendkosten getoond op de productpagina", "Productpagina", "Verzendkosten werden vaak genoemd", "Geen lopende actie"],
  uitleg=[("Uitleg van de scores", None),
   ("Impact", "1 = raakt weinig bezoekers of een klein punt. 3 = raakt een deel van de bezoekers op een belangrijke pagina. 5 = raakt (bijna) alle bezoekers op een kernpunt, zoals checkout, vertrouwen of kosten."),
   ("Zekerheid", "1 = onderbuik. 2 = best practice of voorbeeld van een concurrent. 3 = één bron uit eigen onderzoek (bijvoorbeeld een survey). 4 = twee bronnen die hetzelfde zeggen. 5 = meerdere bronnen (survey, reviews, opnames, chat) en gedrag in de data."),
   ("Inspanning", "1 = minder dan een uur. 2 = enkele uren. 3 = ongeveer een dag. 4 = enkele dagen. 5 = weken, of meerdere mensen nodig."),
   ("Let op", "Heeft je hoogste score een zekerheid van 1 of 2? Doe dan eerst onderzoek. Een hoge score op een onderbuikgevoel is nog steeds een gok."),
   ("Bron", "Dit is een eenvoudige variant van de bekende ICE-score. De schalen zijn een vuistregel van Boldframe, geen meetinstrument. Meer uitleg: boldframe.nl/insights/testen-met-weinig-verkeer/")]),
 "en": dict(
  file="assets/downloads/boldframe-prioritisation-score.xlsx", s1="Prioritisation", s2="Log", s3="Explanation",
  title="Which problem do you tackle first?",
  intro="Fill in the yellow cells only. Score = impact × confidence ÷ effort. The row with rank 1 has the highest score.",
  hdr=["#", "Idea or problem", "Theme", "Evidence from research", "Impact (1-5)", "Confidence (1-5)", "Effort (1-5)", "Score", "Rank"],
  ex=["1", "Show shipping costs earlier (example, overwrite or delete this row)", "Shipping costs", "Mentioned in the purchase motive survey and in reviews", 4, 4, 2],
  log_title="Change log",
  log_intro="Write down every change on the day you make it. That way you can trace later why your numbers moved.",
  log_hdr=["Date", "What changed?", "Page or element", "Why (theme from research)", "Notes (campaigns, promotions, season)"],
  log_ex=["Example: shipping costs shown on the product page", "Product page", "Shipping costs came up often", "No promotion running"],
  uitleg=[("Explanation of the scores", None),
   ("Impact", "1 = affects few visitors or a minor point. 3 = affects part of the visitors on an important page. 5 = affects (almost) all visitors on a core point, such as checkout, trust or costs."),
   ("Confidence", "1 = gut feeling. 2 = best practice or a competitor's example. 3 = one source from your own research (for example a survey). 4 = two sources saying the same. 5 = multiple sources (survey, reviews, recordings, chat) and behaviour in the data."),
   ("Effort", "1 = less than an hour. 2 = a few hours. 3 = about a day. 4 = a few days. 5 = weeks, or several people needed."),
   ("Note", "Is your highest score based on confidence 1 or 2? Then do research first. A high score on a gut feeling is still a guess."),
   ("Source", "This is a simple variant of the well-known ICE score. The scales are a Boldframe rule of thumb, not a measuring instrument. More explanation: boldframe.nl/en/insights/testing-with-low-traffic/")]),
}
F = "Arial"
def build(lang):
    d = S[lang]
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = d["s1"]
    thin = Side(style="thin", color="C9C7D9"); box = Border(left=thin, right=thin, top=thin, bottom=thin)
    hfill = PatternFill("solid", fgColor=BLUE); yfill = PatternFill("solid", fgColor="FFFF99")
    ws["A1"] = d["title"]; ws["A1"].font = Font(name=F, size=16, bold=True, color=BLUE)
    ws["A2"] = d["intro"]; ws["A2"].font = Font(name=F, size=10, italic=True); ws.merge_cells("A2:I2"); ws["A2"].alignment = Alignment(wrap_text=True, vertical="top"); ws.row_dimensions[2].height = 30
    for i, h in enumerate(d["hdr"], 1):
        c = ws.cell(row=4, column=i, value=h); c.font = Font(name=F, bold=True, color="FFFFFF"); c.fill = hfill; c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center"); c.border = box
    ws.row_dimensions[4].height = 32
    first, last = 5, 24
    dv = DataValidation(type="whole", operator="between", formula1="1", formula2="5", allow_blank=True, showErrorMessage=True,
                        errorTitle="1-5", error="1 - 5" ); ws.add_data_validation(dv)
    for r in range(first, last + 1):
        ws.cell(row=r, column=1, value=r - first + 1).font = Font(name=F, color="777777")
        for col in range(2, 8):
            c = ws.cell(row=r, column=col); c.fill = yfill; c.font = Font(name=F, color="0000FF"); c.border = box
            c.alignment = Alignment(wrap_text=True, vertical="top")
        for col in (5, 6, 7): dv.add(ws.cell(row=r, column=col)); ws.cell(row=r, column=col).alignment = Alignment(horizontal="center", vertical="top")
        s = ws.cell(row=r, column=8, value=f'=IF(AND(ISNUMBER(E{r}),ISNUMBER(F{r}),ISNUMBER(G{r}),G{r}>0),E{r}*F{r}/G{r},"")')
        s.number_format = "0.0"; s.font = Font(name=F, bold=True); s.border = box; s.alignment = Alignment(horizontal="center", vertical="top")
        k = ws.cell(row=r, column=9, value=f'=IF(H{r}="","",RANK(H{r},$H${first}:$H${last})+COUNTIF($H${first}:H{r},H{r})-1)')
        k.font = Font(name=F, bold=True, color=BLUE); k.border = box; k.alignment = Alignment(horizontal="center", vertical="top")
    ex = d["ex"]
    for i, v in enumerate(ex[1:], 2): ws.cell(row=first, column=i, value=v)
    for col, w in zip("ABCDEFGHI", (5, 44, 20, 34, 12, 14, 14, 10, 8)): ws.column_dimensions[col].width = w
    ws.freeze_panes = "A5"
    # logboek
    w2 = wb.create_sheet(d["s2"])
    w2["A1"] = d["log_title"]; w2["A1"].font = Font(name=F, size=16, bold=True, color=BLUE)
    w2["A2"] = d["log_intro"]; w2["A2"].font = Font(name=F, size=10, italic=True)
    for i, h in enumerate(d["log_hdr"], 1):
        c = w2.cell(row=4, column=i, value=h); c.font = Font(name=F, bold=True, color="FFFFFF"); c.fill = hfill; c.border = box; c.alignment = Alignment(wrap_text=True, vertical="center")
    w2.row_dimensions[4].height = 32
    import datetime
    for r in range(5, 55):
        for col in range(1, 6):
            c = w2.cell(row=r, column=col); c.fill = yfill; c.font = Font(name=F, color="0000FF"); c.border = box; c.alignment = Alignment(wrap_text=True, vertical="top")
        w2.cell(row=r, column=1).number_format = "dd-mm-yyyy"
    w2["A5"] = datetime.date(2026, 12, 14)
    for i, v in enumerate(d["log_ex"], 2): w2.cell(row=5, column=i, value=v)
    for col, w in zip("ABCDE", (14, 44, 24, 34, 36)): w2.column_dimensions[col].width = w
    w2.freeze_panes = "A5"
    # uitleg
    w3 = wb.create_sheet(d["s3"])
    for i, (a, b) in enumerate(d["uitleg"], 1):
        ca = w3.cell(row=i * 2 - 1, column=1, value=a)
        ca.font = Font(name=F, size=16 if b is None else 11, bold=True, color=BLUE)
        if b:
            cb = w3.cell(row=i * 2 - 1, column=2, value=b); cb.font = Font(name=F); cb.alignment = Alignment(wrap_text=True, vertical="top")
            ca.alignment = Alignment(vertical="top"); w3.row_dimensions[i * 2 - 1].height = 62
    w3.column_dimensions["A"].width = 16; w3.column_dimensions["B"].width = 95
    wb.save(d["file"])
for l in ("nl", "en"): build(l)
