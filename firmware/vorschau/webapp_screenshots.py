# Screenshots der Weboberfläche (heizung_ui.js) im Handyformat, mit simuliertem ESPHome
import json, os, sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from playwright.sync_api import sync_playwright

TZ = ZoneInfo('Europe/Zurich')
NOW = datetime(2026, 11, 16, 19, 42, tzinfo=TZ)
T = int(NOW.timestamp())
BASE = 'http://heizung.local/'
WEB = '/home/claude/web/'
OUT = '/home/claude/out/web/'
os.makedirs(OUT, exist_ok=True)

PLAN_WT = '06:00=5 08:30=2 17:00=5 22:30=1'
PLAN_WE = '08:00=5 13:00=3 17:00=5 23:00=1'


def states(status, extra=None):
    s = {
        'sensor/Raumtemperatur': {'value': 21.4, 'state': '21.4 °C'},
        'sensor/Luftfeuchte': {'value': 41.0, 'state': '41.0 %'},
        'sensor/Ofentemperatur': {'value': 58.5, 'state': '58.5 °C'},
        'binary_sensor/Brenner': {'value': True, 'state': 'ON'},
        'binary_sensor/Endschalter': {'value': False, 'state': 'OFF'},
        'sensor/Motorposition': {'value': 790, 'state': '790'},
        'sensor/WLAN Signal': {'value': -58, 'state': '-58 dBm'},
        'text_sensor/IP': {'value': '192.168.1.47', 'state': '192.168.1.47'},
        'number/Boost Stufe': {'value': 7}, 'number/Boost Dauer': {'value': 60},
        'number/Urlaub Stufe': {'value': 1}, 'number/Urlaub Tage': {'value': 0},
        'number/Helligkeit': {'value': 60}, 'number/Temperatur Korrektur': {'value': -1.5},
        'number/Brenner Schwelle': {'value': 35}, 'number/Schritte pro Stufe': {'value': 150},
        'number/Position Stern': {'value': 40}, 'number/Maximale Position': {'value': 1200},
        'time/Urlaub Heizen ab': {'value': '12:00:00'}, 'time/Referenz Uhrzeit': {'value': '03:30:00'},
        'switch/Richtung umkehren': {'value': False}, 'switch/Referenz taeglich': {'value': True},
        'switch/Zeitplan': {'value': bool(status.get('zp', 1))},
    }
    for d in ['Mo', 'Di', 'Mi', 'Do', 'Fr']:
        s['text/Plan ' + d] = {'value': PLAN_WT, 'state': PLAN_WT}
    s['text/Plan Sa'] = {'value': PLAN_WE, 'state': PLAN_WE}
    s['text/Plan So'] = {'value': '09:00=5 13:00=3 17:00=6 22:00=1', 'state': '09:00=5 13:00=3 17:00=6 22:00=1'}
    st = dict(s=5, b=5, zp=1, ov=0, be=0, ue=0, t=T, h=1, hl=0, hf=0, nd='', nt='22:30', ns=1)
    st.update(status)
    s['text_sensor/Status'] = {'value': json.dumps(st), 'state': json.dumps(st)}
    if extra: s.update(extra)
    return [dict(id=k, **v) for k, v in s.items()]


INIT = """
window.__STATES = %s;
window.fetch = async () => new Response('', {status: 200});
class FakeES {
  constructor(u) { this.l = {}; setTimeout(() => { this.onopen && this.onopen();
    for (const s of window.__STATES) (this.l.state || []).forEach(f => f({data: JSON.stringify(s)})); }, 30); }
  addEventListener(t, f) { (this.l[t] = this.l[t] || []).push(f); }
  close() {}
}
window.EventSource = FakeES;
"""

HTML = """<!doctype html><html lang="de"><head><meta charset="utf-8">
<link rel="stylesheet" href="emoji.css">
<style>body,#hz,.oled,button,input{font-family:Roboto,"DejaVu Sans","Noto Color Emoji",sans-serif}</style>
</head><body><esp-app></esp-app><script src="0.js"></script></body></html>"""


def handler(route):
    url = route.request.url[len(BASE):].split('?')[0]
    if url in ('', 'index.html'):
        return route.fulfill(body=HTML, content_type='text/html; charset=utf-8')
    if url == '0.js':
        return route.fulfill(path=WEB + '0.js', content_type='application/javascript')
    if url == 'emoji.css':
        css = open(WEB + 'node_modules/@fontsource/noto-color-emoji/index.css').read()
        return route.fulfill(body=css.replace('./files/', 'files/'), content_type='text/css')
    if url.startswith('files/'):
        return route.fulfill(path=WEB + 'node_modules/@fontsource/noto-color-emoji/' + url)
    return route.fulfill(body='', status=200)


def shoot(br, name, status, scheme='dark', actions=None, scroll=None, full=False, extra=None):
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=3, is_mobile=True,
                         has_touch=True, color_scheme=scheme, locale='de-CH', timezone_id='Europe/Zurich')
    page = ctx.new_page()
    page.clock.install(time=NOW.timestamp())
    page.clock.set_fixed_time(NOW.timestamp())
    page.add_init_script(INIT % json.dumps(states(status, extra)))
    page.route(BASE + '**', handler)
    page.goto(BASE)
    page.wait_for_timeout(600)
    page.evaluate('document.fonts.ready')
    for a in actions or []:
        page.click(a)
        page.wait_for_timeout(300)
    if scroll is not None:
        page.evaluate(f'window.scrollTo(0, {scroll})'); page.wait_for_timeout(200)
    page.wait_for_timeout(400)
    page.screenshot(path=OUT + name + '.png', full_page=full)
    ctx.close()
    print('ok', name)


if __name__ == '__main__':
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--lang=de-CH'], env={**os.environ, 'LANG': 'de_CH.UTF-8', 'LANGUAGE': 'de_CH:de', 'LC_ALL': 'de_CH.UTF-8'})
        shoot(br, 'start', {})
        shoot(br, 'start_lang', {}, full=True)
        shoot(br, 'wochenplan', {}, scroll=560)
        shoot(br, 'tag_dialog', {}, actions=['.tag[data-v="0"]'])
        shoot(br, 'urlaub_dialog', {}, actions=['button[data-a="urlaub"]'])
        shoot(br, 'einstellungen', {}, actions=['[data-a="einst"]'])
        shoot(br, 'boost', dict(s=7, b=5, be=T + 3600))
        ue = int((NOW + timedelta(days=7)).replace(hour=12, minute=0).timestamp())
        shoot(br, 'urlaub_aktiv', dict(s=1, b=1, ue=ue, nt='', ns=-1),
              extra={'number/Urlaub Tage': {'value': 7}})
        shoot(br, 'start_hell', {}, scheme='light')
        br.close()
