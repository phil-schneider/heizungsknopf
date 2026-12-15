"""Test der Weboberfläche (ab 1.4.1, angepasst an 1.6.0): Einstellungen sichern/laden und Sicherung vor dem
Firmware-Update.

Braucht Python mit Playwright und Chromium (pip install playwright; playwright install chromium).
  1. Simuliertes Gerät starten:  python3 mock_geraet.py ../heizung_ui.js 8765
  2. Test starten:               python3 test_sicherung.py [ausgabeordner]
Am Ende steht „FEHLER: keine“, Screenshots und Sicherungsdateien liegen im Ausgabeordner.
Optional: Umgebungsvariable CHROME=/pfad/zu/chrome, falls Playwrights Chromium fehlt.
"""
import json, os, sys, urllib.parse, urllib.request
from playwright.sync_api import sync_playwright

B = "http://127.0.0.1:8765"
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "test_ausgabe")
os.makedirs(OUT, exist_ok=True)
ANZAHL = 40          # Werte in der Sicherung (1.4.1: 37, ab 1.5.0 dazu Display aus im Urlaub, Display um Wechsel,
                     # ab 1.6.0 Tasten tauschen)


def req(path, method="GET", data=None):
    r = urllib.request.Request(B + path, method=method, data=data)
    with urllib.request.urlopen(r) as f:
        return f.read().decode()


def st():
    return json.loads(req("/_state"))


def log():
    return json.loads(req("/_log"))


fehler = []
def pruefe(bed, text):
    print(("OK   " if bed else "FEHL ") + text)
    if not bed:
        fehler.append(text)


with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get("CHROME") or None, args=["--no-sandbox"])
    ctx = br.new_context(accept_downloads=True, viewport={"width": 420, "height": 900}, device_scale_factor=2)
    pg = ctx.new_page()
    js_fehler = []
    pg.on("pageerror", lambda e: js_fehler.append(str(e)))
    dialoge = []
    def dlg(d):
        dialoge.append(d.message)
        d.accept()
    pg.on("dialog", dlg)

    pg.goto(B + "/")
    pg.wait_for_timeout(1500)

    # Eigene Einstellungen wie im Betrieb (über REST, wie die Oberfläche es tut)
    req("/text/Plan%20Mo/set?value=" + urllib.parse.quote("05:45=4.5 08:00=2 18:00=5 23:00=1"), "POST")
    req("/text/Plan%20Sa/set?value=" + urllib.parse.quote("07:30=6"), "POST")
    req("/number/Strom%20Fahren/set?value=1250", "POST")
    req("/number/Schritte%20je%20Stufe/set?value=205", "POST")
    req("/time/Display%20an%20von/set?value=06:30:00", "POST")
    req("/switch/SpreadCycle/turn_off", "POST")
    req("/switch/Display%20gedimmt%20an/turn_on", "POST")
    req("/number/Display%20um%20Wechsel/set?value=15", "POST")          # ab 1.5.0
    req("/switch/Display%20aus%20im%20Urlaub/turn_off", "POST")         # ab 1.5.0
    req("/switch/Tasten%20tauschen/turn_off", "POST")                   # ab 1.6.0
    pg.wait_for_timeout(800)
    eigen = st()

    # 1) Export
    pg.click("text=Einstellungen")
    pg.wait_for_timeout(300)
    with pg.expect_download() as dl:
        pg.click("button[data-a=sich_export]")
    pfad = OUT + "/" + dl.value.suggested_filename
    dl.value.save_as(pfad)
    b = json.load(open(pfad))
    pruefe(dl.value.suggested_filename.startswith("heizung-einstellungen-"), "Dateiname " + dl.value.suggested_filename)
    pruefe(b["typ"] == "heizung-einstellungen" and len(b["werte"]) == ANZAHL, "Export enthält %d Werte" % len(b["werte"]))
    pruefe(b["werte"]["text/Plan Mo"] == "05:45=4.5 08:00=2 18:00=5 23:00=1", "Plan Mo im Export")
    pruefe(b["werte"]["number/Strom Fahren"] == 1250 and b["werte"]["switch/SpreadCycle"] is False
           and b["werte"]["time/Display an von"] == "06:30", "Zahl/Schalter/Uhrzeit im Export")
    pruefe(b["werte"].get("number/Display um Wechsel") == 15 and b["werte"].get("switch/Display aus im Urlaub") is False,
           "Neue Display-Werte (1.5.0) im Export")
    pruefe(b["werte"].get("switch/Tasten tauschen") is False, "Tasten tauschen (1.6.0) im Export")
    pruefe("number/Stufe" not in b["werte"] and "switch/Testmodus" not in b["werte"], "Stufe/Testmodus nicht im Export")
    pruefe(b["firmware"].startswith("1.6.0"), "Firmware im Export")
    pg.wait_for_timeout(300)
    pg.screenshot(path=OUT + "/einst_sicherung.png", full_page=True)
    anz = pg.locator("input[data-n='Display um Wechsel']")
    pruefe(anz.count() == 1 and anz.input_value() == "15", "Feld „Gedimmt an um Planwechsel“ in Einstellungen → Anzeige")
    pruefe(pg.locator("button[data-v='Display aus im Urlaub']").count() == 1, "Schalter „Im Urlaub aus“ in Einstellungen → Anzeige")
    pruefe(pg.locator("button[data-v='Tasten tauschen']").count() == 1, "Schalter „Tasten tauschen“ in Einstellungen → Bedienteil")

    # 2) Datenverlust simulieren, dann aus Datei laden
    req("/_reset", "POST")
    pg.wait_for_timeout(3500)
    pruefe(st()["text/Plan Mo"] != eigen["text/Plan Mo"], "Reset hat Plan Mo zurückgesetzt")
    n_log = len(log())
    pg.set_input_files('input[type=file][accept*=json]', pfad)
    pg.wait_for_timeout(2500)
    s = st()
    unterschied = [k for k in b["werte"] if str(s[k]) != str(eigen[k])]
    pruefe(not unterschied, "Import stellt alles wieder her " + str(unterschied))
    neu = log()[n_log:]
    pruefe(len(neu) == 10, "Import sendet nur geänderte Werte (%d Anfragen)" % len(neu))
    pruefe(any("ändern sich" in d for d in dialoge), "Rückfrage vor dem Laden")
    pruefe(not any(x.get("id") == "button/Referenzfahrt" for x in neu), "keine Referenzfahrt ohne Richtungswechsel")

    # 3) nochmal laden: nichts zu tun
    n_log = len(log())
    pg.set_input_files('input[type=file][accept*=json]', pfad)
    pg.wait_for_timeout(800)
    pruefe(len(log()) == n_log, "Zweites Laden sendet nichts")

    # 4) Firmware-Update: automatische Sicherung, Neustart mit Datenverlust, Angebot zum Wiederherstellen
    open(OUT + "/heizung.ota.bin", "wb").write(b"\xe9" + b"\0" * 2000)
    pg.click("a[data-a=zurueck]")
    pg.wait_for_timeout(300)
    pg.click("text=Einstellungen")
    with pg.expect_download() as dl2:
        pg.set_input_files('input[type=file][accept=".bin"]', OUT + "/heizung.ota.bin")
    b2 = json.loads(open(dl2.value.path()).read())
    pruefe(b2.get("vorUpdate"), "Sicherung vor dem Update als Datei (mit Kennung)")
    pg.click("a[data-a=zurueck]")
    pg.wait_for_timeout(9000)
    pruefe(st()["text/Plan Mo"] != eigen["text/Plan Mo"], "Nach Update: Gerät hat Werte verloren (simuliert)")
    karte = pg.locator(".hinw")
    pruefe(karte.count() == 1, "Karte „Einstellungen nach dem Update“ erscheint")
    if karte.count():
        print("     Text:", karte.inner_text().replace("\n", " | ")[:220])
        pg.screenshot(path=OUT + "/nach_update_karte.png")
        pg.click("button[data-a=sich_zurueck]")
        pg.wait_for_timeout(2500)
        s = st()
        unterschied = [k for k in b["werte"] if str(s[k]) != str(eigen[k])]
        pruefe(not unterschied, "Wiederherstellen nach Update " + str(unterschied))
        pruefe(pg.locator(".hinw").count() == 0, "Karte verschwindet")
    ls = pg.evaluate("JSON.parse(localStorage.getItem('hz-sicherung'))")
    pruefe(ls and "vorUpdate" not in ls, "Kennung im Browser gelöscht")

    # 5) Update ohne Datenverlust: keine Karte
    pg.reload(); pg.wait_for_timeout(1500)
    pg.evaluate("""() => { const b = JSON.parse(localStorage.getItem('hz-sicherung')); b.vorUpdate = Date.now(); localStorage.setItem('hz-sicherung', JSON.stringify(b)); }""")
    pg.reload(); pg.wait_for_timeout(5000)
    pruefe(pg.locator(".hinw").count() == 0, "Keine Karte, wenn nichts fehlt")
    ls = pg.evaluate("JSON.parse(localStorage.getItem('hz-sicherung'))")
    pruefe(ls and "vorUpdate" not in ls, "Kennung gelöscht, wenn nichts fehlt")

    # 6) Richtung umkehren in der Sicherung -> Referenzfahrt; unbekannte Werte werden ignoriert
    b3 = dict(b); b3["werte"] = dict(b["werte"]); b3["werte"]["switch/Richtung umkehren"] = True
    b3["werte"]["number/Gibt es nicht"] = 5
    b3["werte"]["number/Strom Fahren"] = "Quatsch"
    open(OUT + "/mit_richtung.json", "w").write(json.dumps(b3))
    n_log = len(log())
    pg.click("text=Einstellungen")
    pg.set_input_files('input[type=file][accept*=json]', OUT + "/mit_richtung.json")
    pg.wait_for_timeout(1500)
    neu = log()[n_log:]
    pruefe([x["id"] for x in neu] == ["switch/Richtung umkehren", "button/Referenzfahrt"], "Richtung zuletzt, dann Referenzfahrt: " + str([x["id"] for x in neu]))
    pruefe(any("Referenzfahrt" in d for d in dialoge), "Rückfrage nennt die Referenzfahrt")

    # 7) falsche Datei
    open(OUT + "/falsch.json", "w").write('{"a":1}')
    pg.set_input_files('input[type=file][accept*=json]', OUT + "/falsch.json")
    pg.wait_for_timeout(500)
    pruefe("keine Sicherung" in dialoge[-1], "Falsche Datei wird abgelehnt")

    pg.click("a[data-a=zurueck]")
    pg.wait_for_timeout(300)
    pg.screenshot(path=OUT + "/start.png")
    pruefe(not js_fehler, "keine JS-Fehler " + str(js_fehler))
    br.close()

print("\nFEHLER:", fehler if fehler else "keine")
sys.exit(1 if fehler else 0)
