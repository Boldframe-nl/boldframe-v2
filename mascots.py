"""Poppetjes in de stijl van de Boldframe-cartoons: kleine SVG-scènes met CSS-animatie.
Elke scène is een functie die HTML teruggeeft; CSS staat in assets/css/style.css (blok 'Scènes'), trigger in assets/js/site.js."""

BG = "#f6f4f0"
TINT = "#dcd7f5"


def _arm(side, rot, deco="", cls=""):
    dx, sx = (-22, 46) if side == "l" else (22, 74)
    return (f'<g transform="translate({sx} 82)"><g class="p-arm {cls}" style="--r:{rot}deg">'
            f'<path d="M0 0L{dx} 24"/>{deco}</g></g>')


def person(x, y, s=1.0, hippo=False, glasses=True, mouth="smile", al=(0, "", ""), ar=(0, "", ""),
           pupil=(0, 0), legs="", brows=False, sweat=False, cls=""):
    """Een poppetje (120 x 196 eenheden) op positie x,y met schaal s.
    al/ar = (rotatie in graden, decoratie aan de hand, extra css-klasse)."""
    mouths = {"smile": '<path d="M52 49q8 7 16 0"/>', "worry": '<path d="M52 55q8 -7 16 0"/>',
              "shout": '<ellipse cx="60" cy="52" rx="6" ry="5" fill="var(--blue)"/>', "grin": '<path d="M50 48q10 14 20 0z" fill="var(--blue)"/>', "flat": '<path d="M53 52h14"/>'}
    px, py = pupil
    if hippo:
        eyes = f'<g transform="translate({px} {py})"><circle cx="51" cy="38" r="2.6" fill="var(--blue)" stroke="none"/><circle cx="69" cy="38" r="2.6" fill="var(--blue)" stroke="none"/></g>'
    elif glasses:
        eyes = (f'<circle cx="51" cy="38" r="8"/><circle cx="69" cy="38" r="8"/><path d="M59 38h2"/>'
                f'<g class="p-pupils" transform="translate({px} {py})"><circle cx="51" cy="38" r="2.4" fill="var(--blue)" stroke="none"/><circle cx="69" cy="38" r="2.4" fill="var(--blue)" stroke="none"/></g>')
    else:
        eyes = f'<g transform="translate({px} {py})"><circle cx="51" cy="38" r="2.6" fill="var(--blue)" stroke="none"/><circle cx="69" cy="38" r="2.6" fill="var(--blue)" stroke="none"/></g>'
    brow = '<path d="M41 22l14 6M79 22l-14 6" stroke-width="3"/>' if brows else ""
    drops = ('<path class="p-sweat s1" d="M86 22q-5 9 0 11q5 -2 0 -11z" fill="#8479e6" stroke="none"/>'
             '<path class="p-sweat s2" d="M34 30q-5 9 0 11q5 -2 0 -11z" fill="#8479e6" stroke="none"/>'
             '<path class="p-sweat s3" d="M90 46q-4 8 0 10q4 -2 0 -10z" fill="#8479e6" stroke="none"/>') if sweat else ""
    shirt = '<text x="60" y="108" text-anchor="middle" class="p-shirt">HiPPO</text>' if hippo else ""
    body_fill = "var(--blue)" if hippo else TINT
    leg_html = ('<g transform="translate(52 142)"><g class="p-leg p-ll"><path d="M0 0V46l-8 2"/></g></g>'
                '<g transform="translate(68 142)"><g class="p-leg p-lr"><path d="M0 0V46l8 2"/></g></g>') if legs != "none" else ""
    return (f'<g class="person {cls}" transform="translate({x} {y}) scale({s})">{leg_html}'
            f'<rect x="42" y="68" width="36" height="76" rx="16" fill="{body_fill}"/>{shirt}'
            f'{_arm("l", al[0], al[1], al[2])}{_arm("r", ar[0], ar[1], ar[2])}'
            f'<circle cx="60" cy="38" r="24" fill="{BG}"/>{eyes}{brow}{mouths[mouth]}{drops}</g>')


def _bubble(text, left, top, w=None, tail="l"):
    st = f"left:{left}%;top:{top}%" + (f";max-width:{w}px" if w else "")
    return f'<p class="mc-bubble sc-bub tail-{tail}" style="{st}">{text}</p>'


def _scene(name, vb, svg, bubbles="", maxw=440, align="right"):
    w, h = vb
    return (f'<div class="mascot sc-row sc-{align}" aria-hidden="true"><div class="sc sc-{name}" style="--w:{maxw}px">'
            f'<svg class="sc-svg" viewBox="0 0 {w} {h}" focusable="false">{svg}</svg>{bubbles}</div></div>')


# 1. Homepage, onder de logo's: iemand kijkt omhoog naar de groeistaven en steekt een duim op.
def thumbs():
    bars = "".join(f'<rect class="sc-bar" style="--i:{i}" x="{x}" y="{216-h}" width="26" height="{h}" rx="3" fill="{TINT}"/>'
                   for i, (x, h) in enumerate([(236, 50), (270, 86), (304, 126)]))
    spark = "".join(f'<path class="sc-spark" style="--i:{i}" d="M{x} {y-7}v14M{x-7} {y}h14"/>' for i, (x, y) in enumerate([(200, 60), (222, 118), (176, 96)]))
    thumb = f'<circle cx="22" cy="24" r="6.5" fill="{BG}"/><path d="M22 19.5l9 -4" />'
    p = person(40, 20, 1, ar=(-100, thumb, "thumb"), pupil=(2, -4), mouth="smile", cls="sc-hop")
    return _scene("thumbs", (360, 230), f'<path d="M14 216H346" class="sc-ground"/>{bars}<g class="sc-pop">{p}</g>{spark}',
                  _bubble("Puik werk!", 44, 3), maxw=270, align="left")


# 2. Cases-overzicht: iemand die zweet onder een stapel cases.
def sweaty():
    boxes = "".join(f'<g class="sc-box" style="--i:{i}"><rect x="{34-i*0}" y="{60+i*27}" width="52" height="27" rx="3" fill="{TINT}"/><path d="M34 {68+i*27}h52" stroke-width="2"/></g>'
                    for i in range(3))
    pile = f'<g class="sc-pile">{boxes}</g>'
    # boxes boven elkaar, voor het lichaam; armen eromheen
    p = person(130, 60, 1, mouth="grin", sweat=True, al=(14, "", ""), ar=(-14, "", ""), cls="sc-wobble")
    # stapel in de voorgrond, in persoonscoördinaten
    stack = f'<g transform="translate(130 60)">{pile}</g>'
    return _scene("sweaty", (360, 300), f'<path d="M20 258H340" class="sc-ground"/>{p}{stack}',
                  _bubble("Sjeetje, wat een werk! Maar geef maar meer…", 30, 2, 190, tail="l"), maxw=250, align="left")


# 3. Werkwijze, "Zo leren we jouw klanten kennen"
def hallo():
    cart = (f'<g class="sc-cart"><path d="M0 0h20l6 26h34l6 -20" fill="none"/><circle cx="32" cy="38" r="4"/><circle cx="56" cy="38" r="4"/></g>')
    r = person(20, 90, 0.9, ar=(-125, "", "wave"), mouth="smile")
    k = person(290, 100, 0.85, glasses=False, ar=(-120, "", "wave2"), al=(0, "", ""), pupil=(-2, 0), mouth="smile")
    return _scene("hallo", (460, 290), f'<path d="M10 268H450" class="sc-ground"/><g class="sc-pop">{r}</g><g class="sc-pop late">{k}</g><g transform="translate(250 210)">{cart}</g>',
                  _bubble("Hallo klant, wij zijn Boldframe!", 2, 1, 230) + _bubble("Eh… hoi?", 66, 22, 120, tail="r"), maxw=330, align="left")


# 4. Werkwijze, prioriteren: het schip met ideeën zonder impact zinkt, de ideeën met veel impact gaan in de reddingsboot.
def ship():
    notes = "".join(f'<rect x="{x}" y="{y}" width="26" height="26" rx="3" fill="{TINT}" transform="rotate({r} {x+13} {y+13})"/><path d="M{x+6} {y+9}h14M{x+6} {y+16}h9" stroke-width="2" transform="rotate({r} {x+13} {y+13})"/>'
                    for x, y, r in [(92, 132, -6), (130, 128, 5), (256, 130, -4)])
    ship_g = (f'<g class="sc-sink"><path d="M60 170H360L336 226H88Z" fill="{TINT}"/>{notes}'
              f'<rect x="196" y="104" width="34" height="66" rx="4" fill="{BG}"/><path d="M196 122h34M196 140h34" stroke-width="3"/>'
              f'<path d="M213 104V86M205 86h16" /><circle cx="130" cy="196" r="7" fill="{BG}"/><circle cx="170" cy="196" r="7" fill="{BG}"/><circle cx="210" cy="196" r="7" fill="{BG}"/>'
              f'<text x="280" y="204" class="sc-txt" text-anchor="middle">weinig impact</text></g>')
    boat_notes = "".join(f'<rect x="{x}" y="{y}" width="24" height="24" rx="3" fill="var(--blue)"/>' for x, y in [(420, 214), (446, 214), (472, 214)])
    boat = (f'<g class="sc-boat">{person(436, 166, 0.38, ar=(-125, "", ""), mouth="smile", legs="none")}<path d="M404 240H512L500 266H416Z" fill="{TINT}"/>{boat_notes}'
            f'<text x="458" y="288" class="sc-txt" text-anchor="middle">hoge impact</text></g>')
    water = ('<path class="sc-wave w1" d="M-40 232q20 -14 40 0t40 0t40 0t40 0t40 0t40 0t40 0t40 0t40 0t40 0t40 0t40 0t40 0t40 0t40 0t40 0" />'
             '<path class="sc-wave w2" d="M-40 252q20 -14 40 0t40 0t40 0t40 0t40 0t40 0t40 0t40 0t40 0t40 0t40 0t40 0t40 0t40 0t40 0t40 0" />')
    return _scene("ship", (540, 300), f'<g class="sc-clip"><clipPath id="shipclip"><rect x="0" y="0" width="540" height="300"/></clipPath><g clip-path="url(#shipclip)">{ship_g}{water}{boat}</g></g>',
                  _bubble("Hoge impact eerst!", 34, 3, 190, tail="r"), maxw=380, align="left")


# 5. Diensten, boven de veelgestelde vragen: onderzoeker met vergrootglas en zwevende vraagtekens.
def faq():
    glass = f'<circle cx="34" cy="22" r="19" fill="{BG}" fill-opacity=".85"/><path d="M20 36l-14 16" stroke-width="6"/>'
    qs = "".join(f'<text class="sc-q" style="--i:{i}" x="{x}" y="{y}">?</text>' for i, (x, y) in enumerate([(230, 70), (262, 112), (206, 126), (290, 66)]))
    p = person(60, 24, 1, ar=(-60, glass, "peer"), mouth="smile", pupil=(2, 0))
    return _scene("faq", (360, 240), f'<path d="M14 220H346" class="sc-ground"/><g class="sc-pop">{p}</g>{qs}',
                  _bubble("Vraag maar raak!", 56, 62, 170, tail="l"), maxw=250, align="left")


# 6. Insights: een lamp gaat aan boven het hoofd.
def idea():
    rays = "".join(f'<path class="sc-ray" style="--i:{i}" d="M0 -26v-9" transform="rotate({a})"/>' for i, a in enumerate(range(-80, 81, 40)))
    bulb = (f'<g transform="translate(150 28)" class="sc-bulb"><g class="sc-rays">{rays}</g><circle r="16" fill="#fff6c9"/>'
            f'<path d="M-6 20h12M-4 25h8" stroke-width="3"/></g>')
    p = person(90, 44, 1, ar=(-120, "", ""), mouth="smile", pupil=(0, -4))
    return _scene("idea", (300, 250), f'<path d="M20 236H280" class="sc-ground"/>{p}{bulb}',
                  _bubble("Nieuwe insight!", 62, 22, 150, tail="l"), maxw=220, align="left")


# 7. Over ons: één man jongleert met al het werk.
def juggle():
    balls = "".join(f'<circle class="sc-ball" r="9" cx="{x}" cy="{y}" fill="{TINT if i%2 else "var(--blue)"}"/>' for i, (x, y) in enumerate([(0, -34), (34, 0), (0, 34), (-34, 0)]))
    p = person(100, 70, 1, ar=(-125, "", ""), al=(125, "", ""), mouth="smile", pupil=(0, -3))
    return _scene("juggle", (360, 280), f'<path d="M20 266H340" class="sc-ground"/>{p}<g transform="translate(160 44)"><g class="sc-orbit">{balls}</g></g>',
                  _bubble("Onderzoek, tests, analyse, documenteren en rapportage; ik doe het allemaal tegelijk", 66, 6, 200, tail="l"), maxw=270, align="left")


# 8. Contact (op elke pagina): een bakkie koffie, rechtop in de hand en naast het hoofd.
def coffee():
    # hand van de rechterarm (rotatie -70): schouder (74,82) + (30,-12) = (104,70) in persoonscoördinaten
    s = 0.8
    px, py = 30, 22
    hx, hy = px + 104 * s, py + 70 * s
    cup = (f'<g transform="translate({hx:.1f} {hy:.1f})"><path d="M-13 -26h26v20q0 8 -8 8h-10q-8 0 -8 -8z" fill="{BG}"/>'
           f'<path d="M13 -22q10 0 10 8t-10 8"/><path class="sc-steam" style="--i:0" d="M-7 -33q-4 -5 0 -9"/><path class="sc-steam" style="--i:1" d="M0 -33q-4 -5 0 -9"/><path class="sc-steam" style="--i:2" d="M7 -33q-4 -5 0 -9"/>'
           f'<circle cx="0" cy="3" r="5" fill="{BG}"/></g>')
    p = person(px, py, s, ar=(-70, "", ""), mouth="smile")
    return _scene("coffee", (230, 190), f'<path d="M10 172H220" class="sc-ground"/><g class="sc-pop">{p}{cup}</g>',
                  _bubble("Zin in een bakkie?", 74, 12, 130, tail="l"), maxw=190, align="left")
