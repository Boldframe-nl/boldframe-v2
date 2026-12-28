// Boldframe site — kleine interactieve onderdelen, geen framework nodig.
// Taal: de EN-pagina's hebben <html lang="en">. T(nl, en) kiest de juiste tekst; LOC bepaalt getalnotatie.
const EN = document.documentElement.lang === "en";
const LOC = EN ? "en-GB" : "nl-NL";
const T = (nl, en) => (EN ? en : nl);

// 0a) Scroll-reveal: alles met [data-reveal] faded/schuift in zodra het in beeld komt.
// Dit is de standaard voor nieuwe pagina's/onderdelen — voeg data-reveal toe
// (en optioneel style="--d:0..n" voor een staggered volgorde binnen een groep).
const reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const revealEls = document.querySelectorAll("[data-reveal]");
if (revealEls.length) {
  if (reduceMotion || !("IntersectionObserver" in window)) {
    revealEls.forEach((el) => el.classList.add("is-visible"));
  } else {
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            animateCount(entry.target);
            io.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.15, rootMargin: "0px 0px -40px 0px" }
    );
    // Tellers starten op 0 (HTML bevat de eindwaarde voor no-JS en zoekmachines).
    document.querySelectorAll("[data-count]").forEach((el) => {
      el.textContent = (el.getAttribute("data-prefix") || "") + "0" + (el.getAttribute("data-suffix") || "");
    });
    revealEls.forEach((el) => io.observe(el));
  }
}

// 0b) Count-up voor statistieken: <b data-count="20" data-suffix="+">0+</b>
function animateCount(container) {
  const el = container.matches && container.matches("[data-count]") ? container : container.querySelector("[data-count]");
  if (!el || el.dataset.counted) return;
  el.dataset.counted = "1";
  const target = parseFloat(el.getAttribute("data-count"));
  const suffix = el.getAttribute("data-suffix") || "";
  const prefix = el.getAttribute("data-prefix") || "";
  if (!isFinite(target)) return;
  const fmt = (n) => prefix + Math.round(n).toLocaleString(LOC) + suffix;
  if (reduceMotion) {
    el.textContent = fmt(target);
    return;
  }
  const dur = 900;
  const start = performance.now();
  function step(now) {
    const p = Math.min(1, (now - start) / dur);
    const eased = 1 - Math.pow(1 - p, 3);
    el.textContent = fmt(target * eased);
    if (p < 1) requestAnimationFrame(step);
  }
  requestAnimationFrame(step);
}

// 0c) Lichte schaduw onder de nav zodra er gescrold is.
const siteNav = document.querySelector("nav");
if (siteNav) {
  const onScroll = () => siteNav.classList.toggle("nav-scrolled", window.scrollY > 8);
  onScroll();
  window.addEventListener("scroll", onScroll, { passive: true });
}

// 2) Kopieer-knoppen voor de insight-tools.
document.addEventListener("click", (e) => {
  const cp = e.target.closest("[data-copy]");
  if (!cp) return;
  const el = document.querySelector(cp.getAttribute("data-copy"));
  const text = el ? ("value" in el ? el.value : el.textContent) : "";
  const orig = cp.textContent;
  const done = () => {
    cp.textContent = T("Gekopieerd ✓", "Copied ✓");
    setTimeout(() => (cp.textContent = orig), 1500);
  };
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(text).then(done).catch(done);
  } else {
    done();
  }
});

// 3) Tool: AI-kanaalgroep regex-generator (insights/ai-verkeer-meten-in-ga4)
const GA4_BASE = [
  "chatgpt\\.com", "openai\\.com", "gemini\\.google\\.com", "bard\\.google\\.com",
  "copilot\\.microsoft\\.com", "perplexity", "claude\\.ai",
];
function ga4Regex(extra) {
  const ex = (extra || "")
    .split(",")
    .map((x) => x.trim())
    .filter(Boolean)
    .map((x) => x.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
  return [...GA4_BASE, ...ex].map((x) => `.*${x}.*`).join("|");
}
const ga4Extra = document.getElementById("ga4-extra");
if (ga4Extra) {
  ga4Extra.addEventListener("input", () => {
    document.getElementById("ga4-out").textContent = ga4Regex(ga4Extra.value);
  });
}

// 4) Tool: Gouden Prompt generator (insights/ai-scan-landingspagina)
function goldenPrompt(url) {
  const u = url && url.trim() ? url.trim() : T("{jouw pagina}", "{your page}");
  if (EN) return `Act now as a Senior Conversion Optimisation (CRO) and SEO Expert. Analyse the following page: ${u}.

Give a critical assessment on the following 5 points:

1. The 3-second test: Is it immediately clear what they do, for whom, and what the next step is?
2. Conversion killers: Do you see distractions, unclear buttons or missing 'social proof' (reviews/logos)?
3. SEO & Content: Is the H1 logical? Does the page miss important topics a visitor would expect?
4. User Experience (UX): How do you rate readability and mobile usability based on the text structure?
5. The 'Golden Advice': What is the #1 change that would directly bring more enquiries/sales?

Present this in a short overview that I can send straight to my client as advice.`;
  return `Handel nu als een Senior Conversie Optimalisatie (CRO) en SEO Expert. Analyseer de volgende pagina: ${u}.

Geef een kritische beoordeling op de volgende 5 punten:

1. De 3-seconden test: Is direct duidelijk wat ze doen, voor wie, en wat de volgende stap is?
2. Conversie-killers: Zie je afleidingen, onduidelijke knoppen of ontbrekende 'social proof' (reviews/logo's)?
3. SEO & Inhoud: Is de H1 logisch? Mist de pagina belangrijke onderwerpen die een bezoeker zou verwachten?
4. User Experience (UX): Hoe schat je de leesbaarheid en mobiele bruikbaarheid in op basis van de tekststructuur.
5. Het 'Gouden Advies': Wat is de #1 aanpassing die direct voor meer aanvragen/verkopen zou zorgen?

Presenteer dit in een kort overzicht dat ik direct als advies naar mijn klant kan sturen.`;
}
const promptUrl = document.getElementById("prompt-url");
if (promptUrl) {
  promptUrl.addEventListener("input", () => {
    document.getElementById("prompt-out").value = goldenPrompt(promptUrl.value);
  });
}

// 5) Tool: indicatieve schatting meertalig omzetpotentieel (insights/meertalige-ecommerce)
function reachEstimate(rev) {
  const r = parseFloat(rev);
  if (!r || r <= 0) return T("Vul je huidige omzet per maand in voor een indicatie.", "Enter your current monthly revenue for an indication.");
  const lo = Math.round((r * 0.15) / 50) * 50;
  const hi = Math.round((r * 0.3) / 50) * 50;
  if (EN) return `Indicative extra revenue potential with successful international expansion: €${lo.toLocaleString(LOC)} – €${hi.toLocaleString(LOC)} per month. Based on industry averages (75% prefer to buy in their own language), not a guarantee.`;
  return `Indicatief extra omzetpotentieel bij succesvolle internationale uitbreiding: €${lo.toLocaleString(LOC)} – €${hi.toLocaleString(LOC)} per maand. Gebaseerd op sectorgemiddelden (75% koopt liever in eigen taal), geen garantie.`;
}
const revInput = document.getElementById("rev-input");
if (revInput) {
  revInput.addEventListener("input", () => {
    document.getElementById("rev-out").textContent = reachEstimate(revInput.value);
  });
}

// 6) Analytics met toestemming: alleen als <body data-ga="G-..."> is gezet. Zonder keuze wordt er niets geladen.
(function () {
  const gaId = document.body.getAttribute("data-ga");
  if (!gaId) return;
  const KEY = "bf-consent";
  const read = () => { try { return localStorage.getItem(KEY); } catch (e) { return null; } };
  const write = (v) => { try { localStorage.setItem(KEY, v); } catch (e) {} };
  function loadGA() {
    if (window.__gaLoaded) return;
    window.__gaLoaded = true;
    const s = document.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(gaId);
    document.head.appendChild(s);
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    gtag("js", new Date());
    gtag("config", gaId, { anonymize_ip: true });
  }
  function banner() {
    if (document.querySelector(".cookie")) return;
    const b = document.createElement("div");
    b.className = "cookie";
    b.setAttribute("role", "dialog");
    b.setAttribute("aria-label", "Cookies");
    const ck = EN ? ['We use analytics cookies to improve the site, only with your consent.', "Privacy statement", "Decline", "Accept"] : ["We gebruiken analytische cookies om de site te verbeteren, alleen met jouw toestemming.", "Privacyverklaring", "Weigeren", "Accepteren"];
    b.innerHTML = "<p>" + ck[0] + ' <a href="' + (EN ? "/en/privacy/" : "/privacy/") + '">' + ck[1] + '</a></p><div class="cookie-btns"><button type="button" class="no">' + ck[2] + '</button><button type="button" class="yes">' + ck[3] + "</button></div>";
    b.querySelector(".yes").addEventListener("click", () => { write("yes"); loadGA(); b.remove(); });
    b.querySelector(".no").addEventListener("click", () => { write("no"); b.remove(); });
    document.body.appendChild(b);
  }
  const c = read();
  if (c === "yes") loadGA();
  else if (c !== "no") banner();
  document.addEventListener("click", (e) => {
    if (e.target.closest("[data-cookie-reset]")) { e.preventDefault(); write(""); banner(); }
  });
})();

// 7) Hamburgermenu op mobiel.
(function () {
  const btn = document.querySelector(".nav-toggle");
  const menu = document.getElementById("nav-menu");
  if (!btn || !menu) return;
  const set = (open) => {
    menu.classList.toggle("open", open);
    btn.setAttribute("aria-expanded", open ? "true" : "false");
    btn.setAttribute("aria-label", open ? T("Menu sluiten", "Close menu") : T("Menu openen", "Open menu"));
  };
  btn.addEventListener("click", () => set(!menu.classList.contains("open")));
  menu.addEventListener("click", (e) => { if (e.target.closest("a")) set(false); });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") set(false); });
})();

// 8) Tool: testduur (insights/hoeveel-verkeer-om-te-testen)
function testDuration(visitors, ratePct, mdePct, z, variants) {
  const p = ratePct / 100;
  const delta = p * (mdePct / 100);
  if (!(visitors > 0) || !(p > 0 && p < 1) || !(delta > 0)) return null;
  const zb = 0.8416; // 80% power
  const nPer = (2 * Math.pow(z + zb, 2) * p * (1 - p)) / (delta * delta);
  const total = nPer * variants;
  const perDay = visitors / 30;
  const days = Math.ceil(total / perDay);
  return { nPer: Math.ceil(nPer), total: Math.ceil(total), days, conv: Math.round(visitors * p) };
}
(function () {
  const out = document.getElementById("dur-out");
  if (!out) return;
  const ids = ["dur-visitors", "dur-rate", "dur-mde", "dur-sig", "dur-var"];
  const el = (i) => document.getElementById(i);
  const fmt = (n) => n.toLocaleString(LOC);
  function update() {
    const sigPct = { "1.645": 90, "1.96": 95, "2.576": 99 }[el("dur-sig").value];
    const r = testDuration(parseFloat(el("dur-visitors").value), parseFloat(el("dur-rate").value), parseFloat(el("dur-mde").value), parseFloat(el("dur-sig").value), parseInt(el("dur-var").value, 10));
    if (!r) { out.textContent = T("Vul alle velden in voor een indicatie.", "Fill in all fields for an indication."); return; }
    const weeks = (r.days / 7).toFixed(1).replace(".", EN ? "." : ",");
    let verdict;
    if (r.days <= 28) verdict = T("Past in een test van ongeveer vier weken of korter.", "Fits a test of about four weeks or less.");
    else if (r.days <= 56) verdict = T("Past in een gewone test van vier tot acht weken. Een breder effect of een meetwaarde die vaker voorkomt (zoals add-to-carts) maakt de test sneller.", "Fits a regular test of four to eight weeks. A broader effect or a metric that occurs more often (such as add-to-carts) makes the test faster.");
    else verdict = T("Te lang voor een gewone test. Kies een bredere test, een groter minimaal effect of een meetwaarde die vaker voorkomt, zoals add-to-carts.", "Too long for a regular test. Choose a broader test, a larger minimum effect or a metric that occurs more often, such as add-to-carts.");
    const low = r.conv < 500 ? T(" Je meetwaarde komt per maand minder dan 500 keer voor: weinig voor een snel testprogramma.", " Your metric occurs fewer than 500 times per month: little for a fast testing programme.") : "";
    const risk = 1 / (1 - sigPct / 100);
    out.innerHTML = EN ? "You measure about " + fmt(r.conv) + " times per month. You need " + fmt(r.nPer) + " visitors per version (" + fmt(r.total) + " in total): about <strong>" + fmt(r.days) + " days (" + weeks + " weeks)</strong>. " + verdict + low + "<br><small>At " + sigPct + "% certainty you roll out a change without a real effect about once in every " + fmt(Math.round(risk)) + " times.</small>" : "Je meet ongeveer " + fmt(r.conv) + " keer per maand. Je hebt " + fmt(r.nPer) + " bezoekers per versie nodig (" + fmt(r.total) + " in totaal): ongeveer <strong>" + fmt(r.days) + " dagen (" + weeks + " weken)</strong>. " + verdict + low + "<br><small>Bij " + sigPct + "% zekerheid voer je gemiddeld eens in de " + fmt(Math.round(risk)) + " keer een wijziging door zonder wezenlijk effect.</small>";
  }
  ids.forEach((i) => el(i).addEventListener("input", update));
  update();
})();

// 9) Lichte parallax op de hero-illustratie (uit bij reduced motion).
(function () {
  const hero = document.querySelector(".hero");
  if (!hero || reduceMotion) return;
  let ticking = false;
  const upd = () => { hero.style.setProperty("--py", Math.min(window.scrollY, 900)); ticking = false; };
  window.addEventListener("scroll", () => { if (!ticking) { ticking = true; requestAnimationFrame(upd); } }, { passive: true });
})();

// 10) Lichteffect op knoppen: spotlight volgt de muis.
document.addEventListener("pointermove", (e) => {
  const b = e.target.closest && e.target.closest(".btn");
  if (!b) return;
  const r = b.getBoundingClientRect();
  b.style.setProperty("--mx", e.clientX - r.left + "px");
  b.style.setProperty("--my", e.clientY - r.top + "px");
});

// 11) Tools: audit-checklist, conversiewaarde en break-even (insights).
(function () {
  const nl = (n, d) => n.toLocaleString(LOC, { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 });
  const eur = (n) => "€" + nl(Math.round(n));
  const val = (id) => parseFloat(document.getElementById(id).value);

  const audit = document.getElementById("audit-tool");
  if (audit) {
    const out = document.getElementById("audit-out");
    const boxes = Array.from(audit.querySelectorAll("input[type=checkbox]"));
    const update = () => {
      const lv = {};
      boxes.forEach((b) => { const k = b.dataset.lvl; lv[k] = lv[k] || [0, 0]; lv[k][1]++; if (b.checked) lv[k][0]++; });
      const total = boxes.filter((b) => b.checked).length;
      const weak = Object.keys(lv).filter((k) => lv[k][0] < lv[k][1]).sort((a, b) => lv[a][0] - lv[b][0]);
      let msg = T("Score: ", "Score: ") + "<strong>" + total + T(" van ", " of ") + boxes.length + "</strong>. ";
      if (audit.dataset.mode === "fit") {
        let t = "Score: <strong>" + total + T(" van ", " of ") + boxes.length + "</strong>. ";
        const d = audit.dataset;
        if (total === 0) t += d.zero || T("Vink aan wat voor jouw webshop geldt.", "Tick what applies to your store.");
        else if (total >= (+d.himin || 4)) t += d.hi || T("Dit past waarschijnlijk goed bij een sticky add-to-cart. Test hem op een deel van je verkeer in plaats van overal tegelijk.", "This probably suits a sticky add-to-cart well. Test it on part of your traffic instead of everywhere at once.");
        else if (total >= (+d.midmin || 2)) t += d.mid || T("Twijfelgeval. Test eerst, en let vooral op wat bezoekers al weten van je product.", "Borderline. Test first, and pay particular attention to what visitors already know about your product.");
        else t += d.low || T("Waarschijnlijk niet de eerste test die je moet doen. Begin met een wijziging waar meer bezoekers last van hebben.", "Probably not the first test you should run. Start with a change that affects more visitors.");
        out.innerHTML = t;
        return;
      }
      if (total === 0) msg += T("Vink aan waar je webshop aan voldoet.", "Tick what your store meets.");
      else if (!weak.length) msg += audit.dataset.done || T("Alles aangevinkt. Controleer het bij je bezoekers met heatmaps en sessieopnames, want eigen blindheid is groot.", "Everything ticked. Check it with your visitors using heatmaps and session recordings, because our own blind spots are big.");
      else msg += T("Hier is de meeste winst te halen: ", "The most to gain is here: ") + "<strong>" + weak.slice(0, 3).join(", ") + "</strong>. " + (audit.dataset.hint || T("Begin bij het eerste niveau.", "Start with the first layer."));
      out.innerHTML = msg;
    };
    boxes.forEach((b) => b.addEventListener("change", update));
    update();
  }

  const up = document.getElementById("uplift-tool");
  if (up) {
    const out = document.getElementById("up-out");
    const update = () => {
      const v = val("up-visitors"), r = val("up-rate") / 100, a = val("up-aov"), g = val("up-gain") / 100;
      if (!(v > 0 && r > 0 && a > 0 && g >= 0)) { out.textContent = T("Vul alle velden in voor een indicatie.", "Fill in all fields for an indication."); return; }
      const now = v * r * a, after = now * (1 + g), rpvNow = r * a, rpvAfter = rpvNow * (1 + g);
      out.innerHTML = EN ? "Your revenue is now about <strong>" + eur(now) + "</strong> per month, or \u20ac" + nl(rpvNow, 2) + " per visitor. With " + nl(g * 100) + "% more conversion that becomes <strong>" + eur(after) + "</strong> per month: <strong>" + eur(after - now) + " extra per month</strong>, " + eur((after - now) * 12) + " per year, at the same advertising costs.<br><small>Revenue per visitor: \u20ac" + nl(rpvNow, 2) + " \u2192 \u20ac" + nl(rpvAfter, 2) + ". Indicative: assumes an unchanged order value.</small>" : "Je omzet is nu ongeveer <strong>" + eur(now) + "</strong> per maand, ofwel \u20ac" + nl(rpvNow, 2) + " per bezoeker. Met " + nl(g * 100) + "% meer conversie wordt dat <strong>" + eur(after) + "</strong> per maand: <strong>" + eur(after - now) + " extra per maand</strong>, " + eur((after - now) * 12) + " per jaar, bij dezelfde advertentiekosten.<br><small>Omzet per bezoeker: \u20ac" + nl(rpvNow, 2) + " \u2192 \u20ac" + nl(rpvAfter, 2) + ". Indicatief: gaat uit van een gelijkblijvende orderwaarde.</small>";
    };
    ["up-visitors", "up-rate", "up-aov", "up-gain"].forEach((i) => document.getElementById(i).addEventListener("input", update));
    update();
  }

  const be = document.getElementById("be-tool");
  if (be) {
    const out = document.getElementById("be-out");
    const update = () => {
      const rev = val("be-rev"), m = val("be-margin") / 100, c = val("be-cost");
      if (!(rev > 0 && m > 0 && c >= 0)) { out.textContent = T("Vul alle velden in voor een indicatie.", "Fill in all fields for an indication."); return; }
      const need = c / m, pct = (need / rev) * 100;
      let verdict;
      if (pct <= 10) verdict = T("Een haalbare stijging: dit traject kan zich snel terugverdienen.", "An achievable increase: this programme can pay for itself quickly.");
      else if (pct <= 20) verdict = T("Haalbaar, maar je hebt wel merkbare winst nodig. Controleer eerst waar de grootste afhakers zitten.", "Achievable, but you do need noticeable gains. First check where the biggest drop-offs are.");
      else verdict = T("Een grote stijging ten opzichte van je omzet. Overweeg een lichter traject, met een nulmeting en gerichte verbeteringen in plaats van een volledig testprogramma.", "A big increase relative to your revenue. Consider a lighter programme, with a baseline and targeted improvements instead of a full testing programme.");
      out.innerHTML = EN ? "You need about <strong>" + eur(need) + " extra revenue per month</strong> to break even, which is <strong>" + nl(pct, 1) + "%</strong> of your current revenue. " + verdict + "<br><small>Calculated as extra revenue times gross margin. Indicative.</small>" : "Je hebt ongeveer <strong>" + eur(need) + " extra omzet per maand</strong> nodig om break-even te draaien, dat is <strong>" + nl(pct, 1) + "%</strong> van je huidige omzet. " + verdict + "<br><small>Gerekend als extra omzet maal brutomarge. Indicatief.</small>";
    };
    ["be-rev", "be-margin", "be-cost"].forEach((i) => document.getElementById(i).addEventListener("input", update));
    update();
  }
})();

// 13) Tools: segment-check (toeval in een segment) en orderwaarde (insights).
(function () {
  const nl = (n, d) => n.toLocaleString(LOC, { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 });
  const val = (id) => parseFloat(document.getElementById(id).value);
  const pct = (x, d) => (x > 0 ? "+" : "") + nl(x * 100, d === undefined ? 0 : d) + "%";
  // Standaardnormale verdeling (Abramowitz & Stegun 7.1.26)
  const phi = (z) => {
    const t = 1 / (1 + 0.3275911 * Math.abs(z) / Math.SQRT2);
    const y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-z * z / 2);
    return z >= 0 ? 0.5 * (1 + y) : 0.5 * (1 - y);
  };

  const seg = document.getElementById("seg-tool");
  if (seg) {
    const out = document.getElementById("seg-out");
    const update = () => {
      const va = val("seg-va"), ca = val("seg-ca"), vb = val("seg-vb"), cb = val("seg-cb"), k = val("seg-k");
      if (!(va > ca && ca > 0 && vb > cb && cb > 0 && k >= 1)) { out.textContent = T("Vul alle velden in (conversies kleiner dan bezoekers) voor een indicatie.", "Fill in all fields (conversions lower than visitors) for an indication."); return; }
      const ra = ca / va, rb = cb / vb, ratio = rb / ra, ln = Math.log(ratio);
      const se = Math.sqrt(1 / ca - 1 / va + 1 / cb - 1 / vb);
      const lo = Math.exp(ln - 1.96 * se) - 1, hi = Math.exp(ln + 1.96 * se) - 1;
      const better = phi(ln / se);
      const any = 1 - Math.pow(0.95, Math.round(k));
      let verdict;
      if (lo > 0) verdict = T("Het gemeten voordeel is groter dan toeval alleen verklaart. Dit segment is te geloven.", "The measured advantage is larger than chance alone explains. You can believe this segment.");
      else if (hi < 0) verdict = T("Het gemeten nadeel is groter dan toeval alleen verklaart. Dit segment is te geloven.", "The measured disadvantage is larger than chance alone explains. You can believe this segment.");
      else verdict = T("Niet te onderscheiden van toeval. Zeg niet ‘het werkt’ of ‘het werkt niet’, maar ‘te beperkt voor een conclusie’.", "Not distinguishable from chance. Do not say ‘it works’ or ‘it does not work’, but ‘too limited for a conclusion’.");
      const segNote = k > 1 ? T("<br><small>Je kijkt naar " + nl(k) + " segmenten: de kans dat er minstens één toevallig significant lijkt is " + nl(any * 100) + "%.</small>", "<br><small>You are looking at " + nl(k) + " segments: the chance that at least one looks significant by coincidence is " + nl(any * 100) + "%.</small>") : "";
      out.innerHTML = T(
        "Conversie controle " + nl(ra * 100, 2) + "%, variant " + nl(rb * 100, 2) + "%: een verschil van <strong>" + pct(ratio - 1, 1) + "</strong>. Door toeval kan het echte verschil tussen <strong>" + pct(lo) + " en " + pct(hi) + "</strong> liggen (95%-interval). Kans dat de variant beter is: " + nl(better * 100) + "%. " + verdict + segNote,
        "Conversion control " + nl(ra * 100, 2) + "%, variant " + nl(rb * 100, 2) + "%: a difference of <strong>" + pct(ratio - 1, 1) + "</strong>. Because of chance the real difference can lie between <strong>" + pct(lo) + " and " + pct(hi) + "</strong> (95% interval). Chance the variant is better: " + nl(better * 100) + "%. " + verdict + segNote);
    };
    ["seg-va", "seg-ca", "seg-vb", "seg-cb", "seg-k"].forEach((i) => document.getElementById(i).addEventListener("input", update));
    update();
  }

  const aov = document.getElementById("aov-tool");
  if (aov) {
    const out = document.getElementById("aov-out");
    const eur = (n) => "€" + nl(Math.round(n));
    const update = () => {
      const o = val("aov-orders"), a = val("aov-aov"), g = val("aov-gain") / 100, m = val("aov-margin") / 100;
      if (!(o > 0 && a > 0 && g >= 0 && m > 0)) { out.textContent = T("Vul alle velden in voor een indicatie.", "Fill in all fields for an indication."); return; }
      const now = o * a, extra = now * g;
      out.innerHTML = T(
        "Je omzet is nu ongeveer <strong>" + eur(now) + "</strong> per maand. Bij " + nl(g * 100) + "% hogere orderwaarde en hetzelfde aantal bestellingen is dat <strong>" + eur(extra) + " extra omzet per maand</strong>, ongeveer <strong>" + eur(extra * m) + " extra brutomarge</strong>, " + eur(extra * m * 12) + " per jaar.<br><small>Indicatief. Gaat uit van een gelijk aantal bestellingen. Zichtbaar prijsvoordeel gaat vaak samen met korting: reken daarom met de marge na korting.</small>",
        "Your revenue is now about <strong>" + eur(now) + "</strong> per month. With a " + nl(g * 100) + "% higher order value and the same number of orders that is <strong>" + eur(extra) + " extra revenue per month</strong>, roughly <strong>" + eur(extra * m) + " extra gross margin</strong>, " + eur(extra * m * 12) + " per year.<br><small>Indicative. Assumes the same number of orders. Visible price benefits often come with discounts: so use the margin after discount.</small>");
    };
    ["aov-orders", "aov-aov", "aov-gain", "aov-margin"].forEach((i) => document.getElementById(i).addEventListener("input", update));
    update();
  }
})();

// 14) Tools: survey samenstellen en testduur plannen (insights).
(function () {
  const sv = document.getElementById("sv-tool");
  if (sv) {
    const out = document.getElementById("sv-out");
    const boxes = Array.from(sv.querySelectorAll("input[type=checkbox]"));
    const update = () => {
      out.value = boxes.filter((b) => b.checked).map((b, i) => (i + 1) + ". " + b.parentElement.textContent.replace(/\s+/g, " ").trim()).join("\n");
    };
    boxes.forEach((b) => b.addEventListener("change", update));
    update();
  }

  const tp = document.getElementById("tp-tool");
  if (tp) {
    const out = document.getElementById("tp-out");
    const el = (i) => document.getElementById(i);
    const nl = (n, d) => n.toLocaleString(LOC, { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 });
    const iso = (d) => d.toISOString().slice(0, 10);
    if (!el("tp-start").value) el("tp-start").value = iso(new Date());
    const update = () => {
      const ev = parseFloat(el("tp-events").value), vr = parseInt(el("tp-var").value, 10), c = parseFloat(el("tp-sig").value), exp = parseFloat(el("tp-exp").value) / 100;
      if (!(ev > 0 && exp > 0)) { out.textContent = T("Vul alle velden in voor een indicatie.", "Fill in all fields for an indication."); return; }
      const rows = [];
      let pick = null;
      for (let w = 2; w <= 8; w++) {
        const n = (ev * (w / 4)) / vr;
        const mde = Math.sqrt(c / n);
        if (w % 2 === 0) rows.push(T("Na " + w + " weken", "After " + w + " weeks") + ": " + T("zo’n " + nl(Math.round(n)) + " gebeurtenissen per versie, kleinste meetbare effect ongeveer ", "about " + nl(Math.round(n)) + " events per version, smallest measurable effect about ") + nl(mde * 100, mde < 0.1 ? 1 : 0) + "%");
        if (pick === null && mde <= exp) pick = w;
      }
      let verdict;
      if (pick) {
        const start = new Date(el("tp-start").value + "T12:00:00");
        const end = new Date(start.getTime() + pick * 7 * 86400000);
        const f = (d) => d.toLocaleDateString(LOC, { weekday: "long", day: "numeric", month: "long" });
        verdict = T("Plan <strong>" + pick + " volle weken</strong>" + (isNaN(start) ? "" : ": van " + f(start) + " tot en met " + f(new Date(end.getTime() - 86400000))) + ". Schrijf dit op voordat de test start en hou je eraan.", "Plan <strong>" + pick + " full weeks</strong>" + (isNaN(start) ? "" : ": from " + f(start) + " up to and including " + f(new Date(end.getTime() - 86400000))) + ". Write this down before the test starts and stick to it.");
        if (pick <= 2) verdict += T(" Twee volle weken is onze ondergrens: dan heb je twee volledige weekcycli.", " Two full weeks is our lower limit: that gives you two complete weekly cycles.");
      } else {
        verdict = T("Met dit volume meet je binnen acht weken dit effect niet. Test deze wijziging niet apart: bundel meerdere wijzigingen tot één grotere test, kies een meetwaarde die vaker voorkomt, of voer door op basis van onderzoek.", "With this volume you cannot measure this effect within eight weeks. Do not test this change on its own: bundle several changes into one bigger test, choose a metric that occurs more often, or implement it based on research.");
      }
      out.innerHTML = rows.join("<br>") + "<br><br>" + verdict + "<br><small>" + T("Vuistregel: kleinste meetbare effect op conversie. Voor omzet per bezoeker ligt het ruwweg 1,3 tot 1,5 keer hoger.", "Rule of thumb: smallest measurable effect on conversion. For revenue per visitor it is roughly 1.3 to 1.5 times higher.") + "</small>";
    };
    ["tp-events", "tp-var", "tp-sig", "tp-exp", "tp-start"].forEach((i) => el(i).addEventListener("input", update));
    update();
  }
})();

// 12) Meetpunten voor micro-conversies (alleen als GA4 is geladen, dus na toestemming).
(function () {
  const ev = (name, params) => { if (typeof window.gtag === "function") window.gtag("event", name, params || {}); };
  const su = document.querySelector("form[data-signup]");
  if (su) {
    // Verstuur via een verborgen iframe: werkt zonder CORS en toont geen JSON-pagina.
    let sent = false;
    const frame = document.getElementById("su-frame");
    su.addEventListener("submit", () => {
      sent = true;
      const btn = su.querySelector("button[type=submit]");
      if (btn) { btn.disabled = true; btn.textContent = T("Bezig\u2026", "Sending\u2026"); }
    });
    if (frame) frame.addEventListener("load", () => {
      if (!sent) return;
      ev("nieuwsbrief_inschrijving");
      const box = document.createElement("div");
      box.className = "tool-out"; box.setAttribute("aria-live", "polite");
      box.innerHTML = T("<strong>Bijna klaar.</strong> We hebben je een e-mail gestuurd. Klik op de bevestigingslink in die mail om je inschrijving af te ronden. Zie je niets, kijk dan in je spam.", "<strong>Almost done.</strong> We have sent you an email. Click the confirmation link in that email to complete your subscription. Can’t see it? Check your spam.");
      su.replaceWith(box);
    });
  }
  const tool = document.querySelector(".tool[id$='-tool']");
  if (tool) { let sent = false; tool.addEventListener("input", () => { if (!sent) { sent = true; ev("tool_gebruikt", { tool: tool.id }); } }); tool.addEventListener("change", () => { if (!sent) { sent = true; ev("tool_gebruikt", { tool: tool.id }); } }); }
  document.addEventListener("click", (e) => {
    const a = e.target.closest && e.target.closest("a");
    if (!a) return;
    const h = a.getAttribute("href") || "";
    if (h.indexOf("#afspraak") !== -1) ev("scan_klik");
    else if (h.indexOf("calendly.com") !== -1) ev("calendly_klik");
    else if (h.indexOf("mailto:") === 0) ev("mail_klik");
    else if (h.indexOf("tel:") === 0) ev("tel_klik");
  });
  // Een afspraak die echt is ingepland in de ingesloten Calendly-agenda.
  window.addEventListener("message", (e) => {
    if (e.origin !== "https://calendly.com") return;
    if (e.data && e.data.event === "calendly.event_scheduled") ev("calendly_geboekt");
  });

  const cv = document.getElementById("cvr-tool");
  if (cv) {
    const out = document.getElementById("cvr-out");
    const nl = (n, d) => n.toLocaleString(LOC, { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 });
    const val = (id) => parseFloat(document.getElementById(id).value);
    const eur = (n) => "€" + nl(Math.round(n));
    const update = () => {
      const ds = val("cvr-ds"), dor = val("cvr-do"), ms = val("cvr-ms"), mo = val("cvr-mo"), a = val("cvr-aov");
      if (!(ds > 0 && ms > 0 && dor >= 0 && mo >= 0)) { out.textContent = T("Vul sessies en bestellingen in voor een indicatie.", "Fill in sessions and orders for an indication."); return; }
      const rd = dor / ds, rm = mo / ms, rt = (dor + mo) / (ds + ms), share = ms / (ds + ms);
      let msg = T(
        "Desktop: <strong>" + nl(rd * 100, 2) + "%</strong>. Mobiel: <strong>" + nl(rm * 100, 2) + "%</strong>. Totaal: <strong>" + nl(rt * 100, 2) + "%</strong>.<br>Mobiel is " + nl(share * 100) + "% van je sessies.",
        "Desktop: <strong>" + nl(rd * 100, 2) + "%</strong>. Mobile: <strong>" + nl(rm * 100, 2) + "%</strong>. Total: <strong>" + nl(rt * 100, 2) + "%</strong>.<br>Mobile is " + nl(share * 100) + "% of your sessions.");
      if (rd > rm && rd > 0) msg += T(" Mobiel converteert " + nl((1 - rm / rd) * 100) + "% lager dan desktop.", " Mobile converts " + nl((1 - rm / rd) * 100) + "% lower than desktop.");
      const extra = ms * 0.001;
      if (a > 0) msg += T(
        "<br>Een extra 0,1 procentpunt op mobiel is ongeveer <strong>" + nl(extra, 1) + " bestellingen</strong> extra, ongeveer <strong>" + eur(extra * a) + " extra omzet</strong> in deze periode.<br>Omzet per bezoeker totaal: <strong>€" + nl(rt * a, 2) + "</strong>.",
        "<br>An extra 0.1 percentage point on mobile is about <strong>" + nl(extra, 1) + " orders</strong> extra, roughly <strong>" + eur(extra * a) + " extra revenue</strong> in this period.<br>Revenue per visitor overall: <strong>€" + nl(rt * a, 2) + "</strong>.");
      out.innerHTML = msg + "<br><small>" + T("Indicatief. Gaat uit van een gelijke orderwaarde op beide apparaten.", "Indicative. Assumes the same order value on both devices.") + "</small>";
    };
    ["cvr-ds", "cvr-do", "cvr-ms", "cvr-mo", "cvr-aov"].forEach((i) => document.getElementById(i).addEventListener("input", update));
    update();
  }
  const pt = document.getElementById("prijs-tool");
  if (pt) {
    const out = document.getElementById("prijs-out");
    const sel = document.getElementById("prijs-pak");
    const nl = (n, d) => n.toLocaleString(LOC, { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 });
    const val = (id) => parseFloat(document.getElementById(id).value);
    const eur = (n) => "€" + nl(Math.round(n));
    const names = {};
    Array.prototype.forEach.call(sel.options, (o) => { names[o.value] = o.text.split(" (")[0]; });
    const opts = Array.prototype.map.call(sel.options, (o) => o.value);
    let manual = false;
    const update = () => {
      const o = val("prijs-ord"), a = val("prijs-aov"), m = val("prijs-marge");
      if (!(o > 0 && a > 0 && m > 0 && m <= 100)) { out.textContent = T("Vul bestellingen, bestelwaarde en marge in voor een indicatie.", "Fill in orders, order value and margin for an indication."); return; }
      if (o < 500) {
        out.innerHTML = T("Onder 500 bestellingen per maand meet een A/B-test alleen heel grote effecten. Daarom is er de CRO Kickstart: vier maanden onderzoek en verbeteringen voor €850 per maand, zonder A/B-tests.",
          "Below 500 orders per month an A/B test only measures very large effects. That is why there is the CRO Kickstart: four months of research and improvements for €850 per month, without A/B tests.");
        return;
      }
      const sug = o >= 5000 ? opts[2] : o >= 2000 ? opts[1] : opts[0];
      if (!manual) sel.value = sug;
      const fee = parseFloat(sel.value);
      const margin = o * a * m / 100;
      const need = fee / margin * 100;
      const extraOrders = fee / (a * m / 100);
      const w = Math.max(1, Math.ceil(need / 3));
      const wTxt = T(w + (w === 1 ? " winnaar" : " winnaars"), w + (w === 1 ? " winner" : " winners"));
      const stack = T(" Een winnaar werkt elke maand door, dus de effecten stapelen zich op.", " A winner keeps paying off every month, so the effects stack up.");
      let verdict;
      if (need <= 3) verdict = T("Dat is goed haalbaar: één winnaar van ongeveer +3% is al genoeg." + stack, "That is very achievable: a single winner of about +3% is enough." + stack);
      else if (need <= 7) verdict = T("Dat is goed haalbaar: ongeveer <strong>" + wTxt + "</strong> van +3% brengen je er." + stack, "That is very achievable: about <strong>" + wTxt + "</strong> of +3% get you there." + stack);
      else if (need <= 10) verdict = T("Dat is haalbaar, maar vraagt <strong>" + wTxt + "</strong> van +3% of een paar sterkere winnaars." + stack, "That is achievable, but takes <strong>" + wTxt + "</strong> of +3% or a few stronger winners." + stack);
      else verdict = T("Dat is krap: <strong>" + wTxt + "</strong> van +3%. We bespreken graag eerlijk of een lager niveau of eerst meer groei beter past.", "That is tight: <strong>" + wTxt + "</strong> of +3%. We are happy to discuss honestly whether a lower level or growing first is a better fit.");
      let msg = T(
        "Je brutomarge is ongeveer <strong>" + eur(margin) + "</strong> per maand. Het niveau <strong>" + names[sel.value] + "</strong> kost <strong>" + eur(fee) + "</strong> per maand. Om dat terug te verdienen heb je ongeveer <strong>" + nl(need, 1) + "% extra marge</strong> nodig, ongeveer <strong>" + nl(extraOrders) + " extra bestellingen</strong> per maand.<br>" + verdict,
        "Your gross margin is about <strong>" + eur(margin) + "</strong> per month. The <strong>" + names[sel.value] + "</strong> level costs <strong>" + eur(fee) + "</strong> per month. To earn that back you need about <strong>" + nl(need, 1) + "% extra margin</strong>, roughly <strong>" + nl(extraOrders) + " extra orders</strong> per month.<br>" + verdict);
      if (sel.value !== sug) msg += T("<br>Let op: bij dit aantal bestellingen past <strong>" + names[sug] + "</strong> het best.", "<br>Note: at this number of orders <strong>" + names[sug] + "</strong> fits best.");
      out.innerHTML = msg + "<br><small>" + T("Indicatief, met +3% per winnaar als aanname. Lang niet elke test wint. Buiten de 5%-garantie beloven we geen stijging. Rekent met dezelfde marge op extra omzet.", "Indicative, assuming +3% per winner. Far from every test wins. Outside the 5% guarantee we do not promise an increase. Assumes the same margin on extra revenue.") + "</small>";
    };
    sel.addEventListener("change", () => { manual = true; update(); });
    ["prijs-ord", "prijs-aov", "prijs-marge"].forEach((i) => document.getElementById(i).addEventListener("input", update));
    update();
  }
})();

// 14) Tool: afhaakpercentage winkelwagen (insight checkout-optimaliseren).
(function () {
  const ab = document.getElementById("ab-tool");
  if (!ab) return;
  const nl = (n, d) => n.toLocaleString(LOC, { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 });
  const val = (id) => parseFloat(document.getElementById(id).value);
  const eur = (n) => "\u20ac" + nl(Math.round(n));
  const out = document.getElementById("ab-out");
  const update = () => {
    const c = val("ab-carts"), o = val("ab-orders"), a = val("ab-aov"), m = val("ab-marge") / 100, imp = val("ab-impr") / 100;
    if (!(c > 0 && o >= 0 && a > 0 && m > 0 && imp >= 0)) { out.textContent = T("Vul alle velden in voor een indicatie.", "Fill in all fields for an indication."); return; }
    if (o > c) { out.textContent = T("Je hebt meer bestellingen dan winkelwagens ingevuld. Controleer of je cijfers uit dezelfde periode komen en dezelfde definitie gebruiken.", "You entered more orders than carts. Check that your figures come from the same period and use the same definition."); return; }
    const aband = (1 - o / c) * 100;
    const extraOrders = o * imp, extraMargin = extraOrders * a * m;
    let cmp;
    if (aband < 60) cmp = T("Dat ligt onder het gemiddelde van ongeveer 70% dat het Baymard Institute noemt.", "That is below the average of about 70% reported by the Baymard Institute.");
    else if (aband <= 80) cmp = T("Dat ligt rond het gemiddelde van ongeveer 70% dat het Baymard Institute noemt.", "That is around the average of about 70% reported by the Baymard Institute.");
    else cmp = T("Dat ligt boven het gemiddelde van ongeveer 70% dat het Baymard Institute noemt. Controleer eerst of je winkelwagens correct worden geteld.", "That is above the average of about 70% reported by the Baymard Institute. First check that your carts are counted correctly.");
    out.innerHTML = T(
      "Van je winkelwagens haakt ongeveer <strong>" + nl(aband, 1) + "%</strong> af. " + cmp + " Worden er <strong>" + nl(imp * 100, 1) + "% meer</strong> winkelwagens een bestelling (relatief), dan zijn dat ongeveer <strong>" + nl(extraOrders, 1) + " extra bestellingen</strong> en <strong>" + eur(extraMargin) + " extra brutomarge</strong> per maand.<br><small>Indicatief. Een deel van de afhakers is alleen aan het rondkijken en komt nooit terug. Dit is geen belofte van een stijging.</small>",
      "About <strong>" + nl(aband, 1) + "%</strong> of your carts are abandoned. " + cmp + " If <strong>" + nl(imp * 100, 1) + "% more</strong> carts become an order (relative), that is roughly <strong>" + nl(extraOrders, 1) + " extra orders</strong> and <strong>" + eur(extraMargin) + " extra gross margin</strong> per month.<br><small>Indicative. Some abandoners are just browsing and will never come back. This is not a promise of an increase.</small>");
  };
  ["ab-carts", "ab-orders", "ab-aov", "ab-marge", "ab-impr"].forEach((i) => document.getElementById(i).addEventListener("input", update));
  update();
})();

/* 15) Tool: welk effect kun je meten met jouw volume (insight Testen met weinig verkeer) */
(() => {
  const mq = document.getElementById("mq-tool");
  if (!mq) return;
  const out = document.getElementById("mq-out");
  const el = (i) => document.getElementById(i);
  const nl = (n, d) => n.toLocaleString(LOC, { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 });
  const pct = (x) => nl(x * 100, x < 0.1 ? 1 : 0) + "%";
  const update = () => {
    const o = parseFloat(el("mq-orders").value);
    if (!(o > 0)) { out.textContent = T("Vul het aantal bestellingen per maand in.", "Fill in the number of orders per month."); return; }
    let verdict;
    if (o < 500) verdict = T("Met minder dan 500 bestellingen per maand kun je met een A/B-test waarschijnlijk geen effect betrouwbaar meten. Begin met onderzoek naar je klanten, voer de best onderbouwde verbeteringen door en houd een logboek bij.", "With fewer than 500 orders per month you probably cannot measure an effect reliably with an A/B test. Start with customer research, implement the best-supported improvements and keep a log.");
    else if (o < 1000) verdict = T("Rond de 500 bestellingen is testen een grensgeval: je kunt alleen grote wijzigingen meten, en een test duurt ongeveer 4 tot 8 weken. Test alleen ideeën met veel impact die goed onderbouwd zijn met onderzoek, ongeveer een paar per kwartaal. Kleine verbeteringen met steun uit je onderzoek voer je gewoon door.", "Around 500 orders, testing is borderline: you can only measure big changes, and a test takes about 4 to 8 weeks. Only test high-impact ideas that are well supported by research, roughly a few per quarter. Small improvements backed by your research you simply implement.");
    else verdict = T("Vanaf zo’n 1.000 bestellingen per maand kun je het aantal tests wat opvoeren. Blijf wel kiezen voor wijzigingen met veel impact en onderbouwing uit onderzoek.", "From about 1,000 orders per month you can increase the number of tests somewhat. Keep choosing changes with high impact and support from research.");
    out.innerHTML = verdict;
  };
  el("mq-orders").addEventListener("input", update);
  update();
})();

/* 16) Tool: prioriteringsscore */
(() => {
  const pr = document.getElementById("pr-tool");
  if (!pr) return;
  const out = document.getElementById("pr-out");
  const el = (i) => document.getElementById(i);
  const nl = (n) => n.toLocaleString(LOC, { minimumFractionDigits: 1, maximumFractionDigits: 1 });
  const esc = (s) => s.replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));
  if (EN) {
    const ex = ["Show shipping costs earlier", "Reviews on the product page", "Explain the product specifications"];
    ex.forEach((v, i) => { el("pr-n" + i).value = v; });
    for (let i = 0; i < 6; i++) { el("pr-n" + i).placeholder = "Idea or problem"; el("pr-n" + i).setAttribute("aria-label", "Idea or problem"); el("pr-i" + i).setAttribute("aria-label", "Impact"); el("pr-z" + i).setAttribute("aria-label", "Confidence"); el("pr-e" + i).setAttribute("aria-label", "Effort"); }
  }
  const update = () => {
    const items = [];
    for (let i = 0; i < 6; i++) {
      const name = el("pr-n" + i).value.trim(), a = parseFloat(el("pr-i" + i).value), z = parseFloat(el("pr-z" + i).value), e = parseFloat(el("pr-e" + i).value);
      if (name && a >= 1 && a <= 5 && z >= 1 && z <= 5 && e >= 1 && e <= 5) items.push({ name, a, z, e, s: (a * z) / e });
    }
    if (!items.length) { out.textContent = T("Vul een idee in met scores van 1 tot 5.", "Fill in an idea with scores from 1 to 5."); return; }
    items.sort((x, y) => y.s - x.s);
    let html = "<ol>" + items.map((x) => "<li><strong>" + esc(x.name) + "</strong>: " + nl(x.s) + "</li>").join("") + "</ol>";
    if (items[0].z <= 2) html += T("Let op: je hoogste score heeft een zekerheid van " + items[0].z + ". Doe eerst onderzoek, anders blijft het een gok.", "Note: your top score has a confidence of " + items[0].z + ". Do research first, otherwise it remains a guess.");
    else html += T("Begin bij nummer 1, en schrijf de wijziging op in je logboek.", "Start with number 1, and write the change down in your log.");
    out.innerHTML = html;
  };
  pr.querySelectorAll("input").forEach((i) => i.addEventListener("input", update));
  update();
})();

/* 17) Insights: filter op thema (URL-hash, werkt zonder JS als alles zichtbaar) */
(() => {
  const nav = document.getElementById("insight-filters"), list = document.getElementById("insight-list");
  if (!nav || !list) return;
  const chips = [...nav.querySelectorAll(".chip")], items = [...list.children];
  const apply = (f) => {
    if (!chips.some((c) => c.dataset.f === f)) f = "all";
    chips.forEach((c) => { const on = c.dataset.f === f; c.classList.toggle("is-on", on); c.setAttribute("aria-pressed", on); });
    items.forEach((li) => { li.hidden = !(f === "all" || li.dataset.thema.split(" ").includes(f)); });
  };
  chips.forEach((c) => c.addEventListener("click", () => { apply(c.dataset.f); history.replaceState(null, "", c.dataset.f === "all" ? location.pathname : "#" + c.dataset.f); }));
  apply(location.hash.slice(1) || "all");
})();

// Poppetjes: peek komt omhoog zodra ze in beeld zijn, walk loopt mee met scrollen.
(function () {
  const peeks = document.querySelectorAll(".mc-peek, .sc");
  if (peeks.length && "IntersectionObserver" in window) {
    const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add("is-in"); io.unobserve(e.target); } }), { threshold: 0.45 });
    peeks.forEach((p) => io.observe(p));
  } else peeks.forEach((p) => p.classList.add("is-in"));
  const walkers = document.querySelectorAll(".mc-walker");
  if (!walkers.length || reduceMotion) return;
  let last = window.scrollY, timer;
  const place = () => {
    const dy = window.scrollY - last; last = window.scrollY;
    walkers.forEach((w) => {
      const track = w.parentElement, r = track.getBoundingClientRect(), vh = window.innerHeight;
      if (r.bottom < 0 || r.top > vh) return;
      const p = Math.min(1, Math.max(0, (vh - r.top) / (vh + r.height)));
      w.style.transform = "translateX(" + Math.round(p * (track.clientWidth - w.clientWidth)) + "px)";
      if (Math.abs(dy) > 0) { w.classList.add("walking"); w.classList.toggle("back", dy < 0); }
    });
    clearTimeout(timer); timer = setTimeout(() => walkers.forEach((w) => w.classList.remove("walking")), 160);
  };
  window.addEventListener("scroll", place, { passive: true });
  window.addEventListener("resize", place);
  place();
})();
