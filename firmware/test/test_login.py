# Web-Test für „Anmeldung ändern“ (ab 1.14.0) gegen mock_geraet.py.
# Aufruf in firmware/test:  python3 mock_geraet.py ../heizung_ui.js 8767 &  python3 test_login.py 8767
import json, sys, urllib.request
from playwright.sync_api import sync_playwright
U = "http://127.0.0.1:%s" % (sys.argv[1] if len(sys.argv) > 1 else "8767")
fehler = 0
def ist(t, ok):
    global fehler
    print(("ok     " if ok else "FEHLER ") + t); fehler += not ok
def log(): return [x for x in json.load(urllib.request.urlopen(U + "/_log")) if x.get("id") == "text/Anmeldung"]
def status(**k): urllib.request.urlopen(U + "/_status", json.dumps(k).encode()).read()
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport={"width": 390, "height": 800}); js = []; urls = []
    g.on("pageerror", lambda e: js.append(str(e))); g.on("request", lambda r: urls.append(r.url))
    g.goto(U); g.wait_for_timeout(1500)
    ist("ohne lg kein Hinweis", g.get_by_text("Bitte Passwort ändern").count() == 0)
    status(lg=2); g.wait_for_timeout(500)
    ist("Standard-Passwort: Hinweis", g.get_by_text("Bitte Passwort ändern").count() == 1)
    if len(sys.argv) > 2: g.screenshot(path=sys.argv[2] + "_start.png")
    g.get_by_text("Passwort ändern …").click()
    def setze(u, a, c):
        g.fill("#hz-lu", u); g.fill("#hz-lp", a); g.fill("#hz-lq", c); g.click('[data-a="lgs"]'); g.wait_for_timeout(200)
        return g.inner_text("#hz-lf") if g.locator("#hz-lf").count() else ""
    ist("zu kurz", "8 Zeichen" in setze("admin", "kurz", "kurz"))
    ist("verschieden", "verschieden" in setze("admin", "geheim99", "geheim98"))
    ist("Umlaute", "Umlaute" in setze("admin", "gehäim999", "gehäim999"))
    ist("Benutzer mit Leerzeichen", "Benutzer" in setze("a b", "geheim99", "geheim99"))
    ist("Standard-Passwort abgelehnt", "bekannte" in setze("admin", "heizung123", "heizung123"))
    ist("bis hier nichts gesendet", not log())
    if len(sys.argv) > 2: g.screenshot(path=sys.argv[2] + "_dialog.png")
    setze("philipp", "ge heim&99+x", "ge heim&99+x"); g.wait_for_timeout(400)
    ist("richtig angekommen (Sonderzeichen)", [x["v"] for x in log()] == ["philipp:ge heim&99+x"])
    ist("Passwort steht in keiner Adresse", not any("heim" in x and "99" in x for x in urls))
    g.wait_for_timeout(3500)
    ist("Seite neu geladen, Hinweis weg", g.locator("#hz-dlg.an").count() == 0 and g.get_by_text("Bitte Passwort ändern").count() == 0)
    g.locator('[data-a="einst"]').click(); g.wait_for_timeout(300)
    ist("Karte in den Einstellungen", g.get_by_text("Benutzer und Passwort der Weboberfläche").count() == 1)
    ist("nicht in der Sicherung", "Anmeldung" not in g.evaluate("JSON.stringify(localStorage)"))
    ist("keine JS-Fehler", not js); b.close()
sys.exit(fehler)
