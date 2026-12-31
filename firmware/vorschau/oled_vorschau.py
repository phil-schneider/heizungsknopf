"""Nachbildung der Display-Ansichten aus heizung.yaml (128 x 64, 1 Bit), Stand Firmware 1.14.0.

Aufruf:  python3 oled_vorschau.py [ausgabeordner]      (Standard: ../../anleitung/bilder)
Braucht Pillow und die Schrift Roboto als variable Schrift (Google Fonts, Datei Roboto[wdth,wght].ttf);
anderer Pfad über die Umgebungsvariable ROBOTO.
Wird die Anzeige in heizung.yaml geändert, hier nachziehen.
"""
from PIL import Image, ImageDraw, ImageFont
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import os, sys

TZ = ZoneInfo('Europe/Zurich')
ROBOTO = os.environ.get('ROBOTO', '/usr/share/fonts/truetype/google-fonts/ofl/roboto/Roboto[wdth,wght].ttf')


def schrift(gewicht, px):
    f = ImageFont.truetype(ROBOTO, px)
    f.set_variation_by_axes([gewicht if a['name'] in (b'Weight', 'Weight') else 100 for a in f.get_variation_axes()])
    return f


F = {'gross': schrift(700, 40), 'temp': schrift(500, 26), 'fett': schrift(700, 14),
     'klein': schrift(400, 12), 'bruch': schrift(700, 16), 'mini': schrift(400, 10)}
WT = ['Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So']


class Disp:
    def __init__(s):
        s.im = Image.new('1', (128, 64), 0)
        s.d = ImageDraw.Draw(s.im)
        s.d.fontmode = '1'

    def print(s, x, y, f, text, align='TOP_LEFT', color=1):
        font = F[f]
        asc, desc = font.getmetrics()
        w = font.getlength(text)
        if align in ('CENTER', 'TOP_CENTER'):
            x0 = x - w / 2
        elif 'RIGHT' in align:
            x0 = x - w
        else:
            x0 = x
        if align.startswith('BASELINE'):
            y0 = y - asc
        elif align.startswith('BOTTOM'):
            y0 = y - (asc + desc)
        elif align.startswith('CENTER'):
            y0 = y - (asc + desc) / 2
        else:
            y0 = y
        s.d.text((round(x0), round(y0)), text, font=font, fill=color)

    def rect(s, x, y, w, h, c=1): s.d.rectangle([x, y, x + w - 1, y + h - 1], outline=c)
    def frect(s, x, y, w, h, c=1): s.d.rectangle([x, y, x + w - 1, y + h - 1], fill=c)
    def hline(s, x, y, w): s.d.line([x, y, x + w - 1, y], fill=1)
    def line(s, x1, y1, x2, y2): s.d.line([x1, y1, x2, y2], fill=1)
    def circle(s, x, y, r): s.d.ellipse([x - r, y - r, x + r, y + r], outline=1)
    def fcircle(s, x, y, r): s.d.ellipse([x - r, y - r, x + r, y + r], fill=1)
    def ftri(s, *p): s.d.polygon([(p[0], p[1]), (p[2], p[3]), (p[4], p[5])], fill=1)


def fmt_datum(t, wtag): return (WT[t.weekday()] + ' ' if wtag else '') + t.strftime('%d.%m.')
def fmt_zeit(t): return t.strftime('%H:%M')
def stufe_txt(s): return f'{s:g}'.replace('.', ',')


def screen(now, stufe=5, temp=20.9, feuchte=48, wlan=True, wochenplan=True, wechsel=('22:30', 1), zusatz='',
           boost_ende=None, danach=5, urlaub_ende=None, ui=0, menu_idx=0, edit_tage=7, info=None,
           hinweis=None, meldung=None, funk_weg=False):
    """wechsel = (Zeit, Stufe oder 'M'); zusatz = 'geändert' | 'von Hand' | 'manuell'; ui wie ui_mode in der YAML."""
    it = Disp()
    if hinweis:
        it.rect(0, 0, 128, 64); it.rect(2, 2, 124, 60)
        if not hinweis[1]:
            it.print(64, 32, 'fett', hinweis[0], 'CENTER')
        else:
            it.print(64, 24, 'fett', hinweis[0], 'CENTER')
            it.print(64, 42, 'klein', hinweis[1], 'CENTER')
        return it.im
    if ui == 1:
        it.print(0, 0, 'mini', 'MENÜ')
        it.print(127, 0, 'mini', '+/- wählen', 'TOP_RIGHT')
        it.hline(0, 11, 128)
        punkte = ['Modus', 'Boost 1 h', 'Urlaub', 'Referenzfahrt', 'Info', 'Login zurücksetzen', 'Exit']
        erste = menu_idx - 4 if menu_idx > 4 else 0
        for i in range(erste, min(erste + 5, 7)):
            y = 13 + (i - erste) * 10
            sel = i == menu_idx
            if sel: it.frect(0, y, 128, 10)
            c = 0 if sel else 1
            it.print(3, y - 1, 'mini', punkte[i], color=c)
            r = ''
            if i == 0: r = 'Wochenplan' if wochenplan else 'Manuell'
            elif i == 1: r = 'aktiv' if boost_ende else ''
            elif i == 2: r = ('bis ' + fmt_datum(urlaub_ende, False)) if urlaub_ende else 'AUS'
            elif i == 4: r = '>'
            if r: it.print(125, y - 1, 'mini', r, 'TOP_RIGHT', color=c)
        return it.im
    if ui == 4:
        it.print(0, 0, 'mini', 'LOGIN ZURÜCKSETZEN?')
        it.hline(0, 11, 128)
        it.print(0, 15, 'mini', 'Benutzer und Passwort')
        it.print(0, 26, 'mini', 'wie in der Firmware.')
        it.print(0, 37, 'mini', 'Gerät startet neu.')
        it.print(0, 52, 'mini', '+ Ja')
        it.print(127, 52, 'mini', '- Nein', 'TOP_RIGHT')
        return it.im
    if ui == 3:
        nr, titel, zeilen = info
        it.print(0, 0, 'mini', f'INFO {nr}/6')
        it.print(127, 0, 'mini', titel, 'TOP_RIGHT')
        it.hline(0, 11, 128)
        for n, (l, r) in enumerate(zeilen):
            it.print(0, 12 + n * 10, 'mini', l)
            it.print(127, 12 + n * 10, 'mini', r, 'TOP_RIGHT')
        return it.im
    if ui == 2:
        it.print(0, 0, 'mini', 'URLAUB')
        it.print(127, 0, 'mini', 'beide = OK', 'TOP_RIGHT')
        it.hline(0, 11, 128)
        it.print(6, 28, 'fett', '-', 'CENTER_LEFT')
        it.print(122, 28, 'fett', '+', 'CENTER_RIGHT')
        it.print(62, 40, 'temp', str(edit_tage), 'BASELINE_RIGHT')
        it.print(66, 39, 'klein', 'Tag' if edit_tage == 1 else 'Tage', 'BASELINE_LEFT')
        it.hline(0, 45, 128)
        if edit_tage == 0:
            it.print(64, 55, 'klein', 'Urlaub beenden', 'CENTER')
        else:
            e = (now + timedelta(days=edit_tage)).replace(hour=12, minute=0)
            it.print(0, 62, 'klein', 'bis ' + fmt_datum(e, True), 'BASELINE_LEFT')
            it.print(127, 62, 'mini', fmt_zeit(e), 'BASELINE_RIGHT')
        return it.im
    # Kopfzeile
    it.frect(0, 6, 2, 3); it.frect(3, 4, 2, 5); it.frect(6, 1, 2, 8)
    if not wlan: it.line(0, 0, 9, 9)
    it.print(29, 0, 'mini', now.strftime('%H:%M'))
    if funk_weg:
        it.print(127, 0, 'mini', 'Thermometer?', 'TOP_RIGHT')
    else:
        f = f'{feuchte} %'
        it.print(127, 0, 'mini', f, 'TOP_RIGHT')
        fx = round(127 - F['mini'].getlength(f))
        for i, e in enumerate([2, 2, 1, 1, 0, 0, 0, 1]): it.hline(fx - 8 + e, 1 + i, 5 - 2 * e)
    it.hline(0, 11, 128)
    # Stufe, halbe Stufe als Bruch, Temperatur
    it.print(0, 47, 'gross', str(int(stufe)), 'BASELINE_LEFT')
    if stufe % 1:
        it.print(32, 16, 'bruch', '1', 'TOP_CENTER')
        it.frect(26, 32, 12, 2)
        it.print(32, 32, 'bruch', '2', 'TOP_CENTER')
    it.print(127, 45, 'temp', f'{temp:.1f}°'.replace('.', ','), 'BASELINE_RIGHT')
    it.hline(0, 50, 128)
    # Fusszeile
    y = 62
    if meldung: it.print(0, y, 'klein', meldung, 'BASELINE_LEFT'); return it.im
    if boost_ende:
        it.fcircle(5, 59, 3); it.ftri(2, 58, 8, 58, 5, 52)
        it.print(13, y, 'klein', 'Boost bis ' + fmt_zeit(boost_ende), 'BASELINE_LEFT')
        it.print(127, y, 'mini', '> ' + stufe_txt(danach), 'BASELINE_RIGHT')
        return it.im
    if urlaub_ende:
        it.rect(0, 55, 10, 7)
        it.line(3, 55, 3, 53); it.line(3, 53, 6, 53); it.line(6, 53, 6, 55)
        it.print(13, y, 'klein', 'Urlaub bis ' + fmt_datum(urlaub_ende, False), 'BASELINE_LEFT')
        return it.im
    it.circle(5, 57, 4); it.line(5, 57, 5, 54); it.line(5, 57, 7, 57)
    if not wochenplan:
        it.line(0, 62, 10, 52)
        it.print(13, y, 'klein', 'Manueller Modus', 'BASELINE_LEFT')
        return it.im
    z, ns = wechsel
    if zusatz:
        it.print(13, y, 'klein', f'{z} > {ns if ns == "M" else stufe_txt(ns)}', 'BASELINE_LEFT')
        it.print(127, y, 'mini', zusatz, 'BASELINE_RIGHT')
    else:
        it.print(13, y, 'klein', f'{z} > ' + ('Manuell' if ns == 'M' else 'Stufe ' + stufe_txt(ns)), 'BASELINE_LEFT')
    return it.im


def big(im, px=5, rand=8, on=(236, 244, 255), off=(10, 12, 16)):
    """Pixelbild vergrössern, mit feinem Raster wie auf dem OLED."""
    W, H = im.size
    out = Image.new('RGB', (W * px + 2 * rand, H * px + 2 * rand), off)
    d = ImageDraw.Draw(out)
    a = im.load()
    for y in range(H):
        for x in range(W):
            if a[x, y]:
                d.rectangle([rand + x * px, rand + y * px, rand + x * px + px - 2, rand + y * px + px - 2], fill=on)
    return out


NOW = datetime(2027, 1, 11, 19, 42, tzinfo=TZ)     # Montag, Beispieldaten
UE = (NOW + timedelta(days=7)).replace(hour=12, minute=0)
H1 = NOW + timedelta(minutes=60)
SCREENS = {
    'normal': dict(),
    'halbe_stufe': dict(stufe=3.5, wochenplan=False),
    'geaendert': dict(stufe=4, zusatz='geändert'),
    'boost': dict(stufe=7, boost_ende=H1),
    'urlaub': dict(stufe=1, temp=14.2, urlaub_ende=UE),
    'menue': dict(ui=1),
    'menue_unten': dict(ui=1, menu_idx=6),
    'urlaub_einstellen': dict(ui=2),
    'login': dict(ui=4),
    'info': dict(ui=3, info=(1, 'Netzwerk', [('IP', '192.168.1.47'), ('Name', 'heizung.local'), ('WLAN', 'MeinWLAN'), ('Signal', '-58 dBm')])),
    'hinweis_manuell': dict(hinweis=('Manueller Modus', 'Stufe 5,5')),
}

if __name__ == '__main__':
    ziel = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../anleitung/bilder')
    os.makedirs(ziel, exist_ok=True)
    for n, kw in SCREENS.items():
        big(screen(NOW, **kw)).save(os.path.join(ziel, f'display_{n}.png'), optimize=True)
    print('ok', len(SCREENS))
