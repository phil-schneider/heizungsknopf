"""Test der Planvorlagen in der Weboberfläche (ab 1.12.0). Vorbereitung und Aufruf wie test_sicherung.py:
  python3 mock_geraet.py ../heizung_ui.js 8765     und dann     python3 test_vorlagen.py [ausgabeordner]
"""
import json, os, sys, urllib.parse, urllib.request
from playwright.sync_api import sync_playwright

B = "http://127.0.0.1:8765"
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "test_ausgabe")
os.makedirs(OUT, exist_ok=True)
WT = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]


def req(path, method="GET"):
    with urllib.request.urlopen(urllib.request.Request(B + path, method=method)) as f:
        return f.read().decode()


def st():
    return json.loads(req("/_state"))


def plan():
    s = st()
    return [s["text/Plan " + w] for w in WT]


def setze(tag, txt):
    req("/text/Plan%20" + tag + "/set?value=" + urllib.parse.quote(txt), "POST")


fehler = []
def pruefe(bed, text):
    print(("OK   " if bed else "FEHL ") + text)
    if not bed:
        fehler.append(text)


req("/_reset", "POST")
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get("CHROME") or None, args=["--no-sandbox"])
    pg = br.new_context(viewport={"width": 360, "height": 800}, device_scale_factor=2, accept_downloads=True).new_page()
    js, dialoge, antwort = [], [], [True, None]
    pg.on("pageerror", lambda e: js.append(str(e)))
    def dlg(d):
        dialoge.append(d.message)
        if not antwort[0]: d.dismiss()
        elif d.type == "prompt": d.accept(antwort[1])
        else: d.accept()
    pg.on("dialog", dlg)
    pg.wait_for_timeout(2500)
    pg.goto(B + "/"); pg.wait_for_timeout(1200)
    zeile = lambda: pg.inner_text(".vlz")
    def knopf(a, v=None):
        pg.click("[data-a=%s]%s" % (a, "[data-v='%s']" % v if v else "")); pg.wait_for_timeout(500)
    def speichern(name):
        knopf("vs"); pg.fill("#hz-vn", name); knopf("vsn")

    pruefe(zeile() == "Vorlage: keine", "am Anfang keine Vorlage")
    knopf("vl"); pruefe("Noch keine Vorlage" in pg.inner_text("#hz-dlg"), "Laden ohne Vorlagen erklärt, was zu tun ist"); knopf("zu")
    speichern("  "); pruefe(st()["text/Vorlage 1"] == "" and pg.locator("#hz-dlg.an").count() == 1, "ohne Namen wird nicht gespeichert"); knopf("zu")
    normal = plan()
    speichern("Normal")
    pruefe(zeile() == "Vorlage: Normal" and st()["number/Vorlage aktiv"] == 1 and plan() == normal, "Speichern: Normal ist aktiv, Plan unverändert")
    setze("Mo", "08:30=4.5 17:00=M 23:59=1"); setze("Di", ""); pg.wait_for_timeout(500)
    pruefe(zeile() == "Vorlage: Normal (geändert)", "Änderung am Plan wird angezeigt")
    ferien = plan()
    speichern("Ferien | <b>ü</b>")
    pruefe(st()["text/Vorlage 2"].startswith("Ferien <b>ü</b>|"), "zweiter Platz, „|“ aus dem Namen entfernt")
    pruefe(pg.locator(".vlz b").inner_text() == "Ferien <b>ü</b>", "Name wird nicht als HTML ausgeführt")
    antwort[1] = "Ferien"
    knopf("vl"); knopf("vlu", 2)
    pruefe(st()["text/Vorlage 2"].startswith("Ferien|") and "Ferien\n" in pg.inner_text("#hz-dlg"), "Umbenennen, Dialog zeigt den neuen Namen")
    antwort[1] = "normal"; knopf("vlu", 2); pruefe(st()["text/Vorlage 2"].startswith("Ferien|"), "doppelter Name abgelehnt")
    pg.screenshot(path=OUT + "/vorlagen_laden.png")
    knopf("vll", 1)
    pruefe(plan() == normal and zeile() == "Vorlage: Normal", "Laden: Normal ist genau wieder da")
    pruefe("Achtung" not in dialoge[-1], "keine Warnung, wenn der Plan gespeichert ist")
    pg.locator(".vlz").scroll_into_view_if_needed(); pg.screenshot(path=OUT + "/vorlagen_karte.png")
    knopf("vl"); knopf("vll", 2)
    pruefe(plan() == ferien, "Laden: Ferien genau wie gespeichert (halbe Stufe, Manuell, leerer Tag)")
    setze("So", "10:00=3"); pg.wait_for_timeout(500)
    antwort[0] = False; knopf("vl"); knopf("vll", 1)
    pruefe("Achtung" in dialoge[-1] and "Ferien" in dialoge[-1] and plan()[6] == "10:00=3", "Warnung bei ungespeichertem Plan, Abbrechen ändert nichts")
    knopf("zu"); antwort[0] = True
    knopf("vs"); pg.screenshot(path=OUT + "/vorlagen_speichern.png"); knopf("vso", 2)
    pruefe(zeile() == "Vorlage: Ferien", "Überschreiben")
    for n in ("Drei", "Vier", "äöüÄÖÜßäöüÄÖÜßäöüÄÖÜ"): speichern(n)
    pruefe(len(st()["text/Vorlage 5"].split("|")[0]) == 20 and len(st()["text/Vorlage 5"].encode()) <= 180, "langer Name auf 20 Zeichen gekürzt")
    knopf("vs"); pruefe(pg.locator("#hz-vn").count() == 0 and "belegt" in pg.inner_text("#hz-dlg"), "alle 5 Plätze belegt: nur überschreiben"); knopf("zu")
    knopf("vl"); vor = plan(); knopf("vlx", 3)
    pruefe(st()["text/Vorlage 3"] == "" and plan() == vor and "4 von 5" in pg.inner_text("#hz-dlg"), "Löschen gibt den Platz frei, Plan bleibt"); knopf("zu")
    speichern("ferien"); pruefe("gibt es schon" in dialoge[-1] and st()["text/Vorlage 3"] == "", "gleicher Name fragt nach Überschreiben")
    # Sicherung: Vorlagen überstehen einen Datenverlust
    pg.click("[data-a=einst]"); pg.wait_for_timeout(300)
    with pg.expect_download() as dl: pg.click("[data-a=sich_export]")
    dl.value.save_as(OUT + "/vorlagen.json"); alt = st()
    req("/_reset", "POST"); pg.wait_for_timeout(3500)
    pg.set_input_files("input[type=file][accept*=json]", OUT + "/vorlagen.json"); pg.wait_for_timeout(2000)
    pruefe(all(st()["text/Vorlage %d" % i] == alt["text/Vorlage %d" % i] for i in range(1, 6)), "Sicherung stellt alle Vorlagen wieder her")
    pg.click("[data-a=zurueck]"); pg.wait_for_timeout(300)
    pruefe("geändert" not in zeile() and zeile() != "Vorlage: keine", "aktive Vorlage wird danach am Plan erkannt: " + zeile())
    pruefe(pg.evaluate("document.documentElement.scrollWidth") <= 360, "kein seitliches Scrollen bei 360 px")
    pruefe(not js, "keine JS-Fehler " + str(js))
    br.close()
print("\nFEHLER:", fehler if fehler else "keine")
sys.exit(1 if fehler else 0)
