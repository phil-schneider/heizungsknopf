"""Test der Weboberfläche (ab 1.4.1, angepasst an 1.9.0): Einstellungen sichern/laden, Sicherung vor dem
Firmware-Update, (ab 1.7.0) Karte Verlauf, (ab 1.8.0) Karte Modus, (ab 1.9.0) Funk-Thermometer und
(ab 1.10.0) Wechsel „Manuell“ im Wochenplan.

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
ANZAHL = 47          # Werte in der Sicherung (1.4.1: 37, ab 1.5.0 dazu Display aus im Urlaub, Display um Wechsel,
                     # ab 1.6.0 Tasten tauschen, ab 1.9.0 Funk-Thermometer und Funk MAC, ab 1.12.0 Vorlage 1 … 5)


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
    # ab 1.10.1: Funk-Thermometer ab Werk aus -> kein Hinweis im Untertitel
    pruefe("Funk-Thermometer" not in pg.inner_text(".sub"), "Funk: ab Werk aus, kein Hinweis: " + pg.inner_text(".sub"))
    # ab 1.9.0: ohne MAC sucht das Gerät, der Untertitel nennt die Quelle der Raumtemperatur
    req("/switch/Funk-Thermometer/turn_on", "POST")
    pg.wait_for_timeout(500)
    pruefe("Funk-Thermometer wird gesucht" in pg.inner_text(".sub"), "Funk: Untertitel nennt die Suche: " + pg.inner_text(".sub"))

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
    # ab 1.9.0: MAC über das Eingabefeld in den Einstellungen (klein geschrieben, wie man sie abtippt)
    pg.click("text=Einstellungen")
    pg.wait_for_timeout(300)
    feld = pg.locator("input[data-x='Funk MAC']")
    pruefe(feld.count() == 1 and feld.get_attribute("placeholder") == "automatisch", "Funk: Feld „Gerät (MAC)“ mit Platzhalter")
    pruefe(pg.locator("button[data-v='Funk-Thermometer']").count() == 1 and pg.locator("button[data-v='Funk neu suchen']").count() == 1,
           "Funk: Schalter und „Neu suchen“ in den Einstellungen")
    feld.fill("a4:c1:38:2b:54:0e")
    feld.press("Enter")
    pg.wait_for_timeout(500)
    pruefe(st()["text/Funk MAC"] == "a4:c1:38:2b:54:0e", "Funk: Eingabe wird gesendet (das Gerät schreibt sie dann gross)")
    # ab 1.10.1: Schalter ab Werk aus; eingeschaltet weicht er davon ab und muss in die Sicherung
    req("/switch/Funk-Thermometer/turn_on", "POST")
    pg.click("a[data-a=zurueck]")
    pg.wait_for_timeout(500)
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
    pruefe(b["werte"].get("switch/Zeitplan") is True, "Modus (Schalter Zeitplan) im Export")
    pruefe(b["werte"].get("text/Funk MAC") == "a4:c1:38:2b:54:0e" and b["werte"].get("switch/Funk-Thermometer") is True,
           "Funk-Thermometer und MAC (1.9.0) im Export")
    pruefe("number/Stufe" not in b["werte"] and "switch/Testmodus" not in b["werte"], "Stufe/Testmodus nicht im Export")
    pruefe(b["firmware"].startswith("1.9.0"), "Firmware im Export")
    pruefe(not any("Verlauf" in k for k in b["werte"]), "Verlauf (1.7.0) nicht im Export")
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
    pruefe(len(neu) == 12, "Import sendet nur geänderte Werte (%d Anfragen)" % len(neu))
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

    # ab 1.7.0: Verlauf (Mock: zwei Stunden 20,5 / 21,0 °C, Brenner 30 / 40 min, Stufe 3)
    k = pg.locator("#hz-verlauf")
    pruefe(k.count() == 1, "Karte Verlauf auf der Startseite")
    pruefe("20,8°" in k.inner_text() and "1 h 10" in k.inner_text(), "Verlauf: Ø 20,8° und Brenner 1 h 10 aus den Daten")
    pg.click("#hz-verlauf button[data-a=vt][data-v='3']")
    pg.wait_for_timeout(200)
    pruefe("an" in (pg.get_attribute("#hz-verlauf button[data-v='3']", "class") or ""), "Verlauf: Umschalten auf 3 Tage")
    pg.locator("#hz-verlauf .vsvg").scroll_into_view_if_needed()
    bb = pg.locator("#hz-verlauf .vsvg").bounding_box()
    pg.mouse.click(bb["x"] + bb["width"] - 8, bb["y"] + 50)
    pg.wait_for_timeout(200)
    tip = pg.locator("#hz-verlauf .vtip")
    pruefe(tip.count() == 1 and "Stufe 3" in tip.inner_text(), "Verlauf: Antippen zeigt Werte der Stunde")
    pg.click("#hz-verlauf .vleg")
    pg.wait_for_timeout(200)
    pruefe(pg.locator("#hz-verlauf .vtip").count() == 0, "Verlauf: Antippen daneben schliesst die Werte")
    pruefe(pg.evaluate("localStorage.getItem('hz-verlauf-tage')") == "3", "Verlauf: Zeitraum wird im Browser gemerkt")

    # ab 1.8.0: Karte Modus (Wochenplan / Manuell) über der Stufe; schaltet den Schalter „Zeitplan“
    pg.evaluate("scrollTo(0, 0)")
    karten = pg.locator("#hz > .k .kt").all_inner_texts()
    titel = [t.split("\n")[0] for t in karten]
    pruefe("Modus" in titel and "Stufe" in titel and titel.index("Modus") + 1 == titel.index("Stufe"), "Modus: Karte direkt über der Stufe " + str(titel[:5]))
    pruefe("Betrieb" not in titel, "Modus: alte Karte „Betrieb“ entfernt")
    pruefe("✓ Wochenplan" in pg.inner_text("#hz") and "bis zum nächsten Wechsel" in pg.inner_text("#hz"), "Modus: Wochenplan gewählt, mit Erklärung")
    n_log = len(log())
    pg.click("button[data-a=zp][data-v='0']")
    pg.wait_for_timeout(600)
    neu = log()[n_log:]
    pruefe([(x["id"], x["m"]) for x in neu] == [("switch/Zeitplan", "turn_off")], "Modus: Manuell schaltet „Zeitplan“ aus " + str(neu))
    t = pg.inner_text("#hz")
    pruefe("✓ Manuell" in t and "Der Wochenplan ruht" in t, "Modus: Manuell gewählt, mit Erklärung")
    pruefe(pg.inner_text(".sub").startswith("Manueller Modus"), "Modus: Untertitel „Manueller Modus“")
    pruefe("Manueller Modus" in pg.inner_text(".oled .of"), "Modus: Display-Nachbildung zeigt „Manueller Modus“")
    pruefe("ruht" in pg.inner_text("#hz .k:has(.tag) .kt"), "Modus: Wochenplan-Karte zeigt „ruht“")
    pg.screenshot(path=OUT + "/modus_manuell.png")
    n_log = len(log())
    pg.click("button[data-a=zp][data-v='0']")
    pg.wait_for_timeout(400)
    pruefe(len(log()) == n_log, "Modus: nochmal Manuell antippen sendet nichts")
    pg.click("button[data-a=zp][data-v='1']")
    pg.wait_for_timeout(600)
    neu = log()[n_log:]
    pruefe([(x["id"], x["m"]) for x in neu] == [("switch/Zeitplan", "turn_on")], "Modus: Wochenplan schaltet „Zeitplan“ ein")
    pruefe("✓ Wochenplan" in pg.inner_text("#hz") and pg.inner_text(".sub").startswith("Wochenplan aktiv"), "Modus: zurück auf Wochenplan")
    # ab 1.13.0: Kopfzeile der Display-Nachbildung: Uhrzeit, dann Luftfeuchte
    ok = pg.locator(".oled .ok span").all_inner_texts()
    f = str(round(float(st()["sensor/Luftfeuchte"]))) + " %"
    pruefe(len(ok) == 3 and ":" in ok[1] and ok[2].strip() == f, "Display-Nachbildung: Uhrzeit links, Luftfeuchte rechts: " + str(ok))
    # ab 1.9.0: Funk-Thermometer ohne Signal -> Untertitel und Display-Nachbildung
    req("/switch/Funk-Thermometer/turn_on", "POST")
    req("/_funk_weg", "POST")
    pg.wait_for_timeout(600)
    pruefe("Bedienteil, Funk-Thermometer ohne Signal" in pg.inner_text(".sub"), "Funk: Untertitel bei fehlendem Signal: " + pg.inner_text(".sub"))
    pruefe("Thermometer?" in pg.inner_text(".oled .ok"), "Funk: Display-Nachbildung zeigt „Thermometer?“")
    pg.screenshot(path=OUT + "/funk_weg.png")
    pg.click("text=Einstellungen")
    pg.wait_for_timeout(300)
    pg.locator("text=Funk-Thermometer (ThermoPro TP357S)").scroll_into_view_if_needed()
    pg.wait_for_timeout(200)
    pg.screenshot(path=OUT + "/einst_funk.png")
    pg.click("a[data-a=zurueck]")
    pg.wait_for_timeout(300)

    # ab 1.10.0: Wechsel „Manuell“ im Wochenplan
    req("/text/Plan%20Di/set?value=" + urllib.parse.quote("06:00=5 17:00=M 22:30=1"), "POST")
    pg.wait_for_timeout(400)
    di = pg.locator(".tag[data-v='1']")
    pruefe(di.locator(".leiste .lm").count() == 1 and di.locator(".leiste .lm").inner_text() == "M", "Manuell: Tagesleiste Di zeigt den Abschnitt „M“")
    di.click()
    pg.wait_for_timeout(300)
    zeilen = pg.locator("#hz-dlg .wz")
    pruefe(zeilen.count() == 3 and "Manuell" in zeilen.nth(1).inner_text() and "an" in (zeilen.nth(1).locator(".mt").get_attribute("class") or ""),
           "Manuell: Tagesplan zeigt 17:00 als „Manuell“ mit aktiver Taste M")
    pruefe("verstellt der Plan nichts" in pg.inner_text("#hz-dlg"), "Manuell: Erklärung im Tagesplan")
    zeilen.nth(0).locator(".mt").click()                                  # 06:00 auf Manuell …
    pg.wait_for_timeout(150)
    pruefe("Manuell" in pg.locator("#hz-dlg .wz").nth(0).inner_text(), "Manuell: Taste M schaltet 06:00 auf Manuell")
    pg.locator("#hz-dlg .wz").nth(0).locator("[data-a=wl]").first.click()  # … und mit − zurück auf die Stufe davor (5)
    pg.wait_for_timeout(150)
    pruefe("Stufe 5" in pg.locator("#hz-dlg .wz").nth(0).inner_text(), "Manuell: − holt die Stufe davor zurück (5)")
    pg.screenshot(path=OUT + "/tagesplan_manuell.png")
    n_log = len(log())
    pg.click("#hz-dlg [data-a=ws]")
    pg.wait_for_timeout(400)
    neu = log()[n_log:]
    pruefe([(x["id"], x["v"]) for x in neu] == [("text/Plan Di", "06:00=5 17:00=M 22:30=1")], "Manuell: Speichern sendet „17:00=M“ " + str(neu))
    # Status vom Gerät: Abschnitt Manuell läuft (pm), nächster Wechsel 22:30 auf 1
    req("/_status", "POST", json.dumps({"pm": 1, "nt": "22:30", "ns": 1}).encode())
    pg.wait_for_timeout(500)
    pruefe(pg.inner_text(".sub").startswith("Wochenplan · Manuell bis 22:30"), "Manuell: Untertitel " + pg.inner_text(".sub"))
    fuss = pg.inner_text(".oled .of")
    pruefe("22:30 → 1" in fuss and "manuell" in fuss, "Manuell: Display-Nachbildung „22:30 → 1 … manuell“: " + fuss.replace("\n", " "))
    pruefe("Plan: Manuell bis 22:30" in pg.inner_text("#hz .k:has(.regler) .kt"), "Manuell: Hinweis an der Stufe")
    pg.screenshot(path=OUT + "/start_abschnitt_manuell.png")
    # nächster Wechsel ist „Manuell“
    req("/_status", "POST", json.dumps({"pm": 0, "nt": "17:00", "ns": 0}).encode())
    pg.wait_for_timeout(500)
    pruefe("17:00 → Manuell" in pg.inner_text(".oled .of"), "Manuell: nächster Wechsel „17:00 → Manuell“")
    pruefe("gilt bis 17:00" in pg.inner_text("#hz .k:has(.regler) .kt"), "Manuell: vor dem Abschnitt gilt die Stufe bis 17:00")
    req("/_status", "POST", b"{}")
    # Sicherung: der Plan mit „M“ wird gesichert und wieder geladen
    b = None
    with pg.expect_download() as dl:
        pg.click("text=Einstellungen"); pg.wait_for_timeout(200)
        pg.click("button[data-a=sich_export]")
    b = json.load(open(dl.value.path()))
    pruefe(b["werte"].get("text/Plan Di") == "06:00=5 17:00=M 22:30=1", "Manuell: Plan mit „M“ in der Sicherung")
    pg.click("a[data-a=zurueck]")
    pruefe(not js_fehler, "keine JS-Fehler " + str(js_fehler))
    br.close()

print("\nFEHLER:", fehler if fehler else "keine")
sys.exit(1 if fehler else 0)
