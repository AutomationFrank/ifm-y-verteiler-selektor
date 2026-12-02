"""
ifm Produktdaten-Tool für den Y-Verteiler-Selektor  (v5)
=======================================================
Holt für alle Artikel aus artikel.txt die Daten direkt von der ifm-Produktseite:
  * Technische Details: Stecker/Buchse, Gewinde, Codierung, Kontakte, Strom
  * Bild "Anschlussbelegung": größtes Bild = Verdrahtungsschema -> bilder\\ARTIKEL.png
und schreibt daten.js  -> wird vom Selektor (ifm_Y-Verteiler_Selektor.html) automatisch geladen.

Einmalig installieren:
    pip install playwright
    python -m playwright install chromium

Aufrufe:
    python ifm_datenblatt_tool.py                  neue Artikel holen (bereits erledigte werden übersprungen)
    python ifm_datenblatt_tool.py --kategorien     zuerst ifm-Kategorieseiten nach NEUEN Artikeln durchsuchen
                                                   und in artikel.txt ergänzen, dann holen
    python ifm_datenblatt_tool.py --alle-neu       alle Artikel neu holen (z. B. 1x pro Jahr, Datenänderungen)
    python ifm_datenblatt_tool.py --nur ART1,ART2  nur diese Artikel (neu) holen
    python ifm_datenblatt_tool.py --test 3         nur die ersten 3 Artikel
    python ifm_datenblatt_tool.py --sichtbar       Browser sichtbar
    python ifm_datenblatt_tool.py --nur-js         nichts holen, nur daten.js aus cache.json neu schreiben

Dateien:
    artikel.txt      Artikelliste (eine Nummer pro Zeile, # = Kommentar)
    cache.json       alle geholten Daten (Arbeitsstand, nicht löschen)
    daten.js         Daten für den Selektor (wird jedes Mal neu geschrieben)
    bilder\\          Verdrahtungsschemata + Steckeransichten
    text\\            Seitentext je Artikel (Fehlersuche)
    lauf_log.txt     Ergebnis des letzten Laufs
"""
import json, re, sys, time, datetime
from pathlib import Path

BASE = Path(__file__).parent
LIST_FILE = BASE / "artikel.txt"
CACHE_FILE = BASE / "cache.json"
JS_FILE = BASE / "daten.js"
LOG_FILE = BASE / "lauf_log.txt"
IMG_DIR = BASE / "bilder"
TXT_DIR = BASE / "text"
PROFILE_DIR = BASE / "browserprofil"
PAGE_TIMEOUT = 60000

CATEGORY_URLS = [
    "https://www.ifm.com/de/de/category/280_030_020",          # Y-Verteiler
    "https://www.ifm.com/de/de/category/280_010_020_030",      # Y-Verbindungskabel
]


# ======================================================================= Browser-Hilfen
def accept_cookies(page):
    for name in ("Alle akzeptieren", "Alle Cookies akzeptieren", "Akzeptieren", "Zustimmen", "Accept all"):
        try:
            page.get_by_role("button", name=name).first.click(timeout=1200)
            page.wait_for_timeout(500)
            return
        except Exception:
            pass


def open_sections(page):
    for txt in ("Technische Details", "Technische Daten", "Alles ausklappen", "Anschlussbelegung"):
        try:
            page.get_by_text(txt, exact=True).first.click(timeout=2000)
            page.wait_for_timeout(800)
        except Exception:
            pass


JS_FIND_IMAGES = """
() => {
  const heads = [...document.querySelectorAll('body *')].filter(e =>
      e.children.length <= 2 && /^\\s*Anschlussbelegung\\s*$/i.test(e.textContent || ''));
  const out = [];
  for (const h of heads) {
    let node = h;
    for (let lvl = 0; lvl < 6 && node; lvl++, node = node.parentElement) {
      const imgs = [...node.querySelectorAll('img')].filter(i => (i.naturalWidth || i.width) > 40);
      if (imgs.length) {
        imgs.forEach(i => { i.setAttribute('data-pinout', '1');
          out.push({src: i.currentSrc || i.src, area: (i.naturalWidth||i.width)*(i.naturalHeight||i.height)}); });
        return out;
      }
      const svgs = [...node.querySelectorAll('svg')].filter(s => s.getBoundingClientRect().width > 60);
      if (svgs.length) { svgs.forEach(s => { s.setAttribute('data-pinout', '1'); const r = s.getBoundingClientRect();
          out.push({src: 'svg', area: r.width*r.height}); }); return out; }
    }
  }
  return out;
}
"""


def grab_images(page, art):
    """Größtes Bild = Verdrahtungsschema -> bilder/ART.png ; kleine -> bilder/ART_stecker_n.png"""
    IMG_DIR.mkdir(exist_ok=True)
    try:
        info = page.evaluate(JS_FIND_IMAGES) or []
    except Exception:
        info = []
    els = page.locator("[data-pinout='1']")
    n = els.count()
    if not n:
        return []
    areas = [(info[k]["area"] if k < len(info) else 0) for k in range(n)]
    wiring = max(range(n), key=lambda k: areas[k])
    files, small = [], 0
    for k in range(n):
        if k == wiring:
            fn = IMG_DIR / f"{art}.png"
        else:
            small += 1
            fn = IMG_DIR / f"{art}_stecker_{small}.png"
        src = info[k]["src"] if k < len(info) else ""
        saved = False
        if src.startswith("http"):
            try:
                r = page.request.get(src, timeout=30000)
                if r.ok and len(r.body()) > 100:
                    if "svg" in r.headers.get("content-type", ""):
                        fn = fn.with_suffix(".svg")
                    fn.write_bytes(r.body())
                    saved = True
            except Exception:
                pass
        if not saved:
            try:
                els.nth(k).scroll_into_view_if_needed(timeout=3000)
                els.nth(k).screenshot(path=str(fn), timeout=10000)
                saved = True
            except Exception:
                pass
        if saved:
            if k == wiring:
                files.insert(0, f"bilder/{fn.name}")
            else:
                files.append(f"bilder/{fn.name}")
    return files


def fetch_product(page, art):
    page.goto(f"https://www.ifm.com/de/de/product/{art}", wait_until="domcontentloaded", timeout=PAGE_TIMEOUT)
    try:
        page.wait_for_selector(f"text={art}", timeout=20000)
    except Exception:
        pass
    accept_cookies(page)
    open_sections(page)
    page.wait_for_timeout(1500)
    text = page.inner_text("body")
    TXT_DIR.mkdir(exist_ok=True)
    (TXT_DIR / f"{art}.txt").write_text(text, encoding="utf-8")
    return text, grab_images(page, art)


# ======================================================================= Neue Artikel finden
def collect_category_articles(page):
    """Durchsucht die ifm-Kategorieseiten (alle Seiten) nach Artikelnummern."""
    found = []
    for url in CATEGORY_URLS:
        page.goto(url, wait_until="domcontentloaded", timeout=PAGE_TIMEOUT)
        page.wait_for_timeout(4000)
        accept_cookies(page)
        for seite in range(1, 30):
            page.wait_for_timeout(2500)
            hrefs = page.eval_on_selector_all("a[href*='/product/']", "els => els.map(e => e.href)")
            neu = 0
            for h in hrefs:
                m = re.search(r"/product/([A-Z0-9]{5,7})\b", h)
                if m and m.group(1) not in found:
                    found.append(m.group(1)); neu += 1
            print(f"  {url.rsplit('/', 1)[-1]} Seite {seite}: {neu} neue Nummern")
            # zur nächsten Seite blättern
            weiter = False
            for sel in ("[aria-label*='Nächste']", "[aria-label*='nächste']", "[aria-label*='Next']",
                        "button:has-text('Weitere')", "button:has-text('Mehr laden')"):
                try:
                    el = page.locator(sel).first
                    if el.is_visible(timeout=800) and el.is_enabled():
                        el.click(timeout=2000); weiter = True; break
                except Exception:
                    pass
            if not weiter or neu == 0 and seite > 1:
                break
    return found


def update_article_list(page):
    lines = LIST_FILE.read_text(encoding="utf-8-sig").splitlines() if LIST_FILE.exists() else []
    known = {l.strip().upper() for l in lines if l.strip() and not l.strip().startswith("#")}
    found = collect_category_articles(page)
    new = [a for a in found if a not in known]
    if new:
        stamp = datetime.date.today().isoformat()
        with LIST_FILE.open("a", encoding="utf-8") as f:
            f.write(f"\n# neu gefunden am {stamp}\n" + "\n".join(new) + "\n")
    print(f"Kategorien: {len(found)} Artikel gefunden, davon {len(new)} neu: {', '.join(new) or '-'}")
    gone = sorted(known - set(found)) if found else []
    if gone:
        print(f"Hinweis: {len(gone)} Artikel aus artikel.txt stehen nicht (mehr) in den Kategorien: {', '.join(gone[:20])}"
              f"{' ...' if len(gone) > 20 else ''}")
    return new


# ======================================================================= Auswertung
def norm(t):
    return re.sub(r"\s+", " ", t)


SEC_RE = re.compile(
    r"Elektrischer Anschluss\s*-\s*(Stecker|Buchse)\s+([ABC](?:\s*/\s*[ABC])*)\s*(.*?)"
    r"(?=Elektrischer Anschluss\s*-|Zeichnung|Anschlussbelegung|Bemerkungen|Downloads|$)")


def parse_port(block):
    m = re.search(r"\d+\s*x\s*(M12|M8|7/8\")", block)
    typ = m.group(1) if m else ('7/8"' if "7/8" in block else ("M12" if "M12" in block else ("M8" if "M8" in block else "")))
    cod = re.search(r"Codierung:?\s*([A-Z])\b", block)
    kon = re.search(r"Kontakte:?\s*(\d+)", block)
    return {"type": typ, "coding": cod.group(1) if cod else "", "pins": int(kon.group(1)) if kon else None}


def parse(art, text):
    t = norm(text)
    prod = {"id": art, "cat": "", "desc": "", "current": "", "ports": {"C": None, "A": None, "B": None},
            "note": "", "img": []}
    m = re.search(r"\b((?:Y|T|H)-(?:Verteiler|Verbindungskabel))\b", t)
    if m:
        prod["cat"] = m.group(1)
    tk = re.search(rf"{art}\s+([A-Z0-9][A-Z0-9,\-]{{12,}})", t)
    if tk:
        prod["desc"] = tk.group(1)
    cur = re.search(r"Strombelastbarkeit gesamt\s*\[A\]\s*([\d,]+)", t) or \
          re.search(r"Strombelastbarkeit[^\[]{0,40}\[A\]\s*([\d,]+)", t)
    if cur:
        prod["current"] = cur.group(1)
    kab = re.search(r"Kabel:\s*([\d,]+\s*m),\s*([A-Z]+)", t)
    if kab:
        prod["desc"] += f", {kab.group(1)} {kab.group(2)}"
    for g, ports, block in SEC_RE.findall(t):
        p = parse_port(block)
        for k in re.findall(r"[ABC]", ports):
            if prod["ports"][k] is None:
                prod["ports"][k] = {**p, "gender": g}
    missing = [k for k in "CAB" if not prod["ports"][k] or not prod["ports"][k]["pins"]]
    if all(prod["ports"][k] is None for k in "CAB"):
        prod["stub"] = True
        prod["note"] = f"Steckerdaten nicht erkannt – siehe text\\{art}.txt"
    elif missing:
        prod["note"] = f"Anschluss {', '.join(missing)} unvollständig – Datenblatt prüfen"
    return prod


# ======================================================================= Ausgabe
def write_js(cache, arts):
    order = {a: i for i, a in enumerate(arts)}
    data = sorted(cache.values(), key=lambda p: order.get(p["id"], 9999))
    stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    JS_FILE.write_text(
        f"// erzeugt von ifm_datenblatt_tool.py am {stamp} – NICHT von Hand bearbeiten\n"
        f"window.IFM_STAND = {json.dumps(stamp)};\n"
        f"window.IFM_DATA = {json.dumps(data, ensure_ascii=False, indent=0)};\n", encoding="utf-8")
    voll = sum(1 for p in data if all(p["ports"].get(k) for k in "CAB"))
    bild = sum(1 for p in data if p.get("img"))
    print(f"\ndaten.js geschrieben: {len(data)} Artikel, {voll} mit vollständigen Steckerdaten, {bild} mit Schema")


# ======================================================================= Ablauf
def read_articles():
    return [l.strip().upper() for l in LIST_FILE.read_text(encoding="utf-8-sig").splitlines()
            if l.strip() and not l.strip().startswith("#")]


def main():
    cache = json.loads(CACHE_FILE.read_text(encoding="utf-8")) if CACHE_FILE.exists() else {}
    if "--nur-js" in sys.argv:
        write_js(cache, read_articles())
        return
    from playwright.sync_api import sync_playwright
    log = []
    with sync_playwright() as pw:
        ctx = pw.chromium.launch_persistent_context(
            str(PROFILE_DIR), headless="--sichtbar" not in sys.argv, locale="de-DE",
            viewport={"width": 1400, "height": 1000})
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.route(re.compile(r".*(google-analytics|googletagmanager|doubleclick|hotjar|facebook|linkedin|\.mp4).*"),
                   lambda r: r.abort())
        if "--kategorien" in sys.argv:
            update_article_list(page)
        arts = read_articles()
        todo = arts
        if "--nur" in sys.argv:
            todo = [a.strip().upper() for a in sys.argv[sys.argv.index("--nur") + 1].split(",")]
        if "--test" in sys.argv:
            todo = todo[:int(sys.argv[sys.argv.index("--test") + 1])]
        force = "--alle-neu" in sys.argv or "--nur" in sys.argv
        for i, art in enumerate(todo, 1):
            if not force and art in cache and not cache[art].get("stub"):
                continue
            msg = ""
            for versuch in (1, 2):
                try:
                    text, imgs = fetch_product(page, art)
                    p = parse(art, text)
                    p["img"] = imgs
                    p["geholt"] = datetime.date.today().isoformat()
                    cache[art] = p
                    ok = "".join(k for k in "CAB" if p["ports"][k])
                    msg = f"OK – Anschlüsse {ok or 'keine'}, Strom {p['current'] or '?'} A, Schema: {imgs[0] if imgs else 'FEHLT'}"
                    break
                except Exception as e:
                    msg = f"Fehler (Versuch {versuch}): {str(e).splitlines()[0]}"
                    time.sleep(3)
            print(f"[{i}/{len(todo)}] {art}: {msg}")
            log.append(f"{art}\t{msg}")
            CACHE_FILE.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")
        ctx.close()
    if not log:
        print("Keine neuen Artikel zu holen.")
    LOG_FILE.write_text("\n".join(log), encoding="utf-8")
    write_js(cache, arts)


if __name__ == "__main__":
    main()
