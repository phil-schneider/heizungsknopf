# Nachbildung der ESPHome-Display-Lambda aus heizung.yaml (128 x 64, 1 Bit)
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import os

TZ = ZoneInfo('Europe/Zurich')
FD = '/home/claude/fonts/'
F = {
    'gross': ImageFont.truetype(FD + 'Roboto-Bold.ttf', 40),
    'temp': ImageFont.truetype(FD + 'Roboto-Medium.ttf', 26),
    'fett': ImageFont.truetype(FD + 'Roboto-Bold.ttf', 14),
    'klein': ImageFont.truetype(FD + 'Roboto-Regular.ttf', 12),
    'mini': ImageFont.truetype(FD + 'Roboto-Regular.ttf', 10),
}
WT = ['Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So']
PLAN = {d: [(360, 5), (510, 2), (1020, 5), (1350, 1)] for d in range(5)}
PLAN.update({d: [(480, 5), (780, 3), (1020, 5), (1380, 1)] for d in (5, 6)})


class Disp:
    def __init__(s):
        s.im = Image.new('1', (128, 64), 0)
        s.d = ImageDraw.Draw(s.im)
        s.d.fontmode = '1'

    def print(s, x, y, f, text, align='TOP_LEFT', color=1):
        font = F[f]
        asc, desc = font.getmetrics()
        w = font.getlength(text)
        if 'CENTER' in align and ('LEFT' not in align and 'RIGHT' not in align):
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


def naechster(tag, minute):
    for vor in range(8):
        d = (tag + vor) % 7
        for (m, l) in PLAN[d]:
            if vor > 0 or m > minute:
                return d, m, l, vor
    return None


def fmt_datum(t, wtag): return (WT[t.weekday()] + ' ' if wtag else '') + t.strftime('%d.%m.')
def fmt_zeit(t): return t.strftime('%H:%M')


def screen(now, stufe=5, basis=5, temp=21.4, wlan=True, zeitplan=True, manuell=False,
           boost_ende=None, urlaub_ende=None, ui_mode=0, menu_idx=0, edit_tage=7,
           hinweis=None, homing=False, homing_fehler=False):
    it = Disp()
    if hinweis:
        it.rect(0, 0, 128, 64); it.rect(2, 2, 124, 60)
        if not hinweis[1]:
            it.print(64, 32, 'fett', hinweis[0], 'CENTER')
        else:
            it.print(64, 24, 'fett', hinweis[0], 'CENTER')
            it.print(64, 42, 'klein', hinweis[1], 'CENTER')
        return it.im
    if ui_mode == 1:
        it.print(0, 0, 'mini', 'MENÜ')
        it.print(127, 0, 'mini', '+/- wählen', 'TOP_RIGHT')
        it.hline(0, 11, 128)
        punkte = ['Zeitplan', 'Boost 1 h', 'Urlaub', 'Referenzfahrt', 'Exit']
        for i in range(5):
            y = 13 + i * 10
            sel = i == menu_idx
            if sel: it.frect(0, y, 128, 10)
            c = 0 if sel else 1
            it.print(3, y - 1, 'mini', punkte[i], color=c)
            r = ''
            if i == 0: r = 'EIN' if zeitplan else 'AUS'
            elif i == 1: r = 'aktiv' if boost_ende else ''
            elif i == 2: r = ('bis ' + fmt_datum(urlaub_ende, False)) if urlaub_ende else 'AUS'
            if r: it.print(125, y - 1, 'mini', r, 'TOP_RIGHT', color=c)
        return it.im
    if ui_mode == 2:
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
    it.print(127, 0, 'mini', now.strftime('%H:%M'), 'TOP_RIGHT')
    it.hline(0, 11, 128)
    st = stufe
    if st <= 0: it.print(0, 54, 'gross', '*', 'BASELINE_LEFT')
    else: it.print(0, 47, 'gross', str(st), 'BASELINE_LEFT')
    for i in range(7):
        x, h = 27 + i * 5, 6 + i * 3
        (it.frect if i < st else it.rect)(x, 47 - h, 3, h)
    it.print(127, 45, 'temp', f'{temp:.1f}°'.replace('.', ','), 'BASELINE_RIGHT')
    it.hline(0, 50, 128)
    y = 62
    if homing: it.print(0, y, 'klein', 'Referenzfahrt…', 'BASELINE_LEFT'); return it.im
    if homing_fehler: it.print(0, y, 'klein', 'Endschalter?', 'BASELINE_LEFT'); return it.im
    if boost_ende:
        it.fcircle(5, 59, 3); it.ftri(2, 58, 8, 58, 5, 52)
        it.print(13, y, 'klein', 'Boost bis ' + fmt_zeit(boost_ende), 'BASELINE_LEFT')
        it.print(127, y, 'mini', '> *' if basis <= 0 else f'> {basis}', 'BASELINE_RIGHT')
        return it.im
    if urlaub_ende:
        it.rect(0, 55, 10, 7)
        it.line(3, 55, 3, 53); it.line(3, 53, 6, 53); it.line(6, 53, 6, 55)
        it.print(13, y, 'klein', 'Urlaub bis ' + fmt_datum(urlaub_ende, False), 'BASELINE_LEFT')
        return it.im
    it.circle(5, 57, 4); it.line(5, 57, 5, 54); it.line(5, 57, 7, 57)
    if not zeitplan:
        it.line(0, 62, 10, 52)
        it.print(13, y, 'klein', 'Zeitplan aus', 'BASELINE_LEFT')
        return it.im
    nt, nm, ns, nv = naechster(now.weekday(), now.hour * 60 + now.minute)
    z = (f'{WT[nt]} ' if nv > 0 else '') + f'{nm // 60:02d}:{nm % 60:02d}'
    s2 = '*' if ns <= 0 else str(ns)
    if manuell:
        it.print(13, y, 'klein', f'{z} > {s2}', 'BASELINE_LEFT')
        it.print(127, y, 'mini', 'manuell', 'BASELINE_RIGHT')
    else:
        it.print(13, y, 'klein', f'{z} > Stufe {s2}', 'BASELINE_LEFT')
    return it.im


def big(im, px=6, on=(236, 244, 255), off=(10, 12, 16), gap=1):
    """Pixelbild vergrössern, wie ein echtes OLED (leichter Glanz)."""
    W, H = im.size
    out = Image.new('RGB', (W * px, H * px), off)
    d = ImageDraw.Draw(out)
    a = im.load()
    for y in range(H):
        for x in range(W):
            if a[x, y]:
                d.rectangle([x * px, y * px, x * px + px - 1 - gap, y * px + px - 1 - gap], fill=on)
    glow = out.filter(ImageFilter.GaussianBlur(px * 0.9))
    return Image.blend(out, Image.composite(out, glow, out.convert('L').point(lambda v: 255 if v > 60 else 0)), 0.0) if False else Image.eval(
        Image.merge('RGB', [Image.eval(c, lambda v: v) for c in out.split()]), lambda v: v)


NOW = datetime(2026, 11, 16, 19, 42, tzinfo=TZ)     # Montag
SCREENS = {
    'normal': dict(stufe=5, basis=5),
    'manuell': dict(stufe=3, basis=3, manuell=True),
    'boost': dict(stufe=7, basis=5, boost_ende=NOW + timedelta(minutes=60)),
    'urlaub': dict(stufe=1, basis=1, urlaub_ende=(NOW + timedelta(days=7)).replace(hour=12, minute=0)),
    'zeitplan_aus': dict(stufe=0, basis=0, zeitplan=False),
    'menu': dict(ui_mode=1, menu_idx=1),
    'urlaub_einstellen': dict(ui_mode=2, edit_tage=7),
    'hinweis': dict(hinweis=('Boost aktiv', 'bis ' + fmt_zeit(NOW + timedelta(minutes=60)))),
    'nacht': None,
}

if __name__ == '__main__':
    os.makedirs('out/oled', exist_ok=True)
    for n, kw in SCREENS.items():
        if kw is None:   # Nacht: nächster Wechsel morgen
            im = screen(NOW.replace(hour=23, minute=10), stufe=1, basis=1)
        else:
            im = screen(NOW, **kw)
        im.save(f'out/oled/{n}_raw.png')
        big(im).save(f'out/oled/{n}.png')
    print('ok')
