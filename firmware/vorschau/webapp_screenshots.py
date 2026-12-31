"""Bilder der Weboberfläche (heizung_ui.js) im Handyformat, mit simuliertem Gerät. Stand Firmware 1.14.0.

Aufruf:  python3 webapp_screenshots.py [ausgabeordner]      (Standard: ../../anleitung/bilder)
Braucht Python mit Playwright und Chromium (pip install playwright; playwright install chromium).
Optional: Umgebungsvariable CHROME=/pfad/zu/chrome, falls Playwrights Chromium fehlt.
Alle Werte sind Beispieldaten, die Uhr steht fest auf Montag, 11.01.2027, 19:42.
"""
import json, math, os, sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from playwright.sync_api import sync_playwright

HIER = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HIER, '../../anleitung/bilder')
UI = open(os.path.join(HIER, '../heizung_ui.js'), encoding='utf-8').read()
TZ = ZoneInfo('Europe/Zurich')
NOW = datetime(2027, 1, 11, 19, 42, tzinfo=TZ)
T = int(NOW.timestamp())
BASE = 'http://heizung.local/'
WT = ['Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So']
B64 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'
WERKTAG, SAMSTAG, SONNTAG = '06:00=5 08:30=2 17:00=5 22:30=1', '08:00=5 13:00=M 17:00=5.5 23:00=1', '08:00=5 13:00=3 17:00=5 22:30=1'
NORMAL = [WERKTAG] * 5 + [SAMSTAG, SONNTAG]
FERIEN = ['08:30=5 12:00=4 17:00=5 23:00=1'] * 7


def eintraege(plan):
    for e in plan.split():
        z, l = e.split('=')
        yield int(z[:2]) * 60 + int(z[3:]), 0 if l == 'M' else float(l)


def code(x, n): return ''.join(B64[(x >> (6 * i)) & 63] for i in reversed(range(n)))


def vorlage(name, woche):          # Format wie hz::vorlage_lesen
    return name + '|' + '.'.join(''.join(code(m * 16 + int(l * 2), 3) for m, l in eintraege(p)) for p in woche)


def verlauf():                     # Format wie hz::vl_text, erfundene Temperaturen passend zum Plan
    start = (T // 3600 - 14 * 24 + 1) * 3600
    ev, stunden, temp, stufe = [], [], 18.0, 1.0
    for i in range(14 * 24):
        summe = brenner = 0
        for m in range(60):
            t = start + i * 3600 + m * 60
            if t > T: break
            d = datetime.fromtimestamp(t, TZ)
            for mi, l in eintraege(NORMAL[d.weekday()]):
                if l and mi == d.hour * 60 + d.minute:
                    stufe = l; ev.append((t, l))
            ziel = 14.5 + stufe * 1.35 + 0.5 * math.sin(i / 31)
            temp += (ziel - temp) / (150 if ziel > temp else 420)
            summe += temp; brenner += ziel > temp + 0.15 or (stufe > 3 and m % 3 == 0)
        n = m + 1 if t <= T else m
        stunden.append(code(round(summe / n * 10) + 200, 2) + code(min(60, brenner), 1))
    h0 = start // 3600
    return 'V2;%d;%s;%s' % (h0, ''.join(stunden), ''.join(code(t // 60 - h0 * 60, 3) + code(int(l * 2), 1) for t, l in ev))


def zustand(status, extra):
    w = {'sensor/Raumtemperatur': 20.9, 'sensor/Luftfeuchte': 48, 'number/Stufe': 5, 'number/Boost Stufe': 7, 'number/Boost Dauer': 60,
         'number/Urlaub Stufe': 1, 'number/Urlaub Tage': 0, 'number/Helligkeit': 60, 'number/Helligkeit gedimmt': 1,
         'number/Vorladung gedimmt': 2, 'number/Display um Wechsel': 10, 'number/Temperatur Korrektur': 0, 'number/Brenner Schwelle': 35,
         'time/Urlaub Heizen ab': '12:00:00', 'time/Display an von': '07:00:00', 'time/Display an bis': '22:00:00',
         'switch/Zeitplan': True, 'switch/Display gedimmt an': False, 'switch/Display aus im Urlaub': True, 'switch/Tasten tauschen': True,
         'number/Vorlage aktiv': 1, 'text/Vorlage 1': vorlage('Normal', NORMAL), 'text/Vorlage 2': vorlage('Ferien', FERIEN),
         'text/Vorlage 3': '', 'text/Vorlage 4': '', 'text/Vorlage 5': '', 'text_sensor/Verlauf': verlauf()}
    w.update({'text/Plan ' + d: p for d, p in zip(WT, NORMAL)})
    w.update(extra or {})
    st = dict(fk=0, s=5, b=5, zp=1, ov=0, be=0, ue=0, t=T, h=1, hl=0, hf=0, tu=1, tm=0, nd='', nt='22:30', ns=1,
              **{'as': 0}, ak=0, hd=0, bl=0, pm=0, lg=1)
    st.update(status or {})
    w['text_sensor/Status'] = json.dumps(st)
    return [dict(id=k, value=v, state=str(v)) for k, v in w.items()]


INIT = """
window.__STATES = %s;
window.fetch = async () => new Response('', {status: 200});
window.EventSource = class {
  constructor() { this.l = {}; setTimeout(() => { this.onopen && this.onopen();
    for (const s of window.__STATES) (this.l.state || []).forEach(f => f({data: JSON.stringify(s)})); }, 30); }
  addEventListener(t, f) { (this.l[t] = this.l[t] || []).push(f); }
  close() {}
};
"""
HTML = ('<!doctype html><html lang="de"><head><meta charset="utf-8"></head><body><esp-app></esp-app><script src="0.js"></script>'
        '<style>body,button,input{font-family:Roboto,"Noto Color Emoji",sans-serif!important}</style></body></html>')


def antwort(route):
    url = route.request.url[len(BASE):].split('?')[0]
    if url == '': return route.fulfill(body=HTML, content_type='text/html; charset=utf-8')
    if url == '0.js': return route.fulfill(body=UI, content_type='application/javascript; charset=utf-8')
    return route.fulfill(body='', status=200)


def karte(titel): return f'.k:has(> .kt:text-matches("^{titel}"))'


def bild(br, name, status=None, extra=None, klick=(), element=None, bis=None, vorher=None, hoehe=844):
    """element = nur diese Karte(n); bis = Startseite von oben bis zum Ende dieser Karte."""
    ctx = br.new_context(viewport={'width': 390, 'height': hoehe}, device_scale_factor=2, is_mobile=True, has_touch=True,
                         color_scheme='dark', locale='de-CH', timezone_id='Europe/Zurich')
    page = ctx.new_page()
    fehler = []
    page.on('pageerror', lambda e: fehler.append(str(e)))
    page.clock.install(time=T); page.clock.set_fixed_time(T)
    page.add_init_script(INIT % json.dumps(zustand(status, extra)))
    page.route(BASE + '**', antwort)
    page.goto(BASE); page.clock.run_for(1000); page.wait_for_selector('.oled')
    for k in klick:
        page.locator(k).first.click(); page.clock.run_for(500)
    if vorher: vorher(page); page.clock.run_for(300)
    ziel = os.path.join(OUT, f'web_{name}.png')
    if element == ['.blatt']:          # Dialog: fest am unteren Rand, nur der sichtbare Ausschnitt
        page.screenshot(path=ziel, clip=page.locator('.blatt').bounding_box())
    elif element or bis:
        boxen = [page.locator(e).first.bounding_box() for e in (element or [bis])]
        oben = min(b['y'] for b in boxen) - 8 if element else 0
        unten = max(b['y'] + b['height'] for b in boxen) + 8
        y0 = page.evaluate('scrollY')
        page.screenshot(path=ziel, full_page=True, clip=dict(x=0, y=oben + y0, width=390, height=unten - oben))
    else:
        page.screenshot(path=ziel)
    ctx.close()
    assert not fehler, fehler
    print('ok', name)


def zeige_stunde(page):
    b = page.locator('#hz-verlauf .vsvg').bounding_box()
    page.mouse.click(b['x'] + b['width'] * 0.62, b['y'] + 60)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=os.environ.get('CHROME'), args=['--lang=de-CH'],
                               env={**os.environ, 'LANG': 'de_CH.UTF-8', 'LANGUAGE': 'de_CH:de', 'LC_ALL': 'de_CH.UTF-8'})   # Uhrzeiten mit 24 h
        ue = int((NOW + timedelta(days=7)).replace(hour=12, minute=0).timestamp())
        bild(br, 'start', bis=karte('Urlaub'))
        bild(br, 'boost', dict(s=7, be=T + 3600), element=[karte('Boost läuft')])
        bild(br, 'urlaub_aktiv', dict(s=1, b=1, ue=ue), {'number/Urlaub Tage': 7}, element=[karte('Urlaub aktiv')])
        bild(br, 'urlaub_dialog', klick=['button[data-a="urlaub"]'], element=['.blatt'])
        bild(br, 'verlauf', element=['#hz-verlauf'], vorher=zeige_stunde, hoehe=2400)
        bild(br, 'wochenplan', element=[karte('Wochenplan')], hoehe=2400)
        bild(br, 'tag', klick=['.tag[data-v="5"]'], element=['.blatt'])
        bild(br, 'vorlagen', klick=['[data-a="vl"]'], element=['.blatt'])
        bild(br, 'vorlage_speichern', klick=['[data-a="vs"]'], element=['.blatt'])
        bild(br, 'sichern', klick=['[data-a="einst"]'], element=[karte('Einstellungen sichern'), karte('Firmware-Update')], hoehe=5200)
        bild(br, 'anzeige', klick=['[data-a="einst"]'], element=[karte('Anzeige')], hoehe=5200)
        bild(br, 'login', klick=['[data-a="einst"]', '[data-a="lg"]'], element=['.blatt'])
        br.close()
