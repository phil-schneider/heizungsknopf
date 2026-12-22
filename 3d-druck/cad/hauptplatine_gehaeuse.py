# Gehaeuse Hauptplatine v0.1 (Entwurf) - parametrisch, CadQuery
# Koordinaten: x wie auf der Platine, Y = 66 - y_Platine (Platine von oben gesehen, nicht gespiegelt),
# z = 0 = Innenboden. "Unten" (Y = 0) ist die Seite mit USB und 12 V.
# 17.11.2026: Deckelpfosten verschlankt (Ø 8,0, unten Ring Ø 6,4). Positionen gegen hauptplatine.kicad_pcb geprueft (Loecher, RJ45, USB-C, 12-V-Klemme,
# JST-Stecker, LEDs, Taster stimmen). Bauhoehen laut Datenblatt: RJ45 12,7 mm, USB-C 3,3 mm.
import cadquery as cq, os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stl')
os.makedirs(OUT, exist_ok=True)

PCB_W, PCB_H, PCB_T = 70.0, 66.0, 1.6
HOLES = [(35.0, 3.6), (66.4, 3.6), (3.6, 50.4), (66.4, 32.5)]     # Platinenkoordinaten
WALL, FLOOR, LID_T = 2.5, 2.5, 2.5
GAP = 0.7                       # Luft rund um die Platine
STANDOFF = 4.5                  # Platz fuer Loetpins unter der Platine
HEAD = 20.0                     # Bauhoehe ueber der Platine (JST-Stecker stehen senkrecht)
INS_D, INS_DEPTH = 4.0, 6.2     # ruthex M3x5.7
M3_CLR, M3_HEAD = 3.4, 6.0     # Senkung fuer DIN-912-Kopf Ø 5,5
CLR = 0.35                      # FDM

Z_PCB = STANDOFF + PCB_T        # Platinenoberseite
ZW = Z_PCB + HEAD               # Oberkante Wand
X0, X1 = -GAP, PCB_W + GAP
Y0, Y1 = -GAP, PCB_H + GAP

def P(x, y):                    # Platine -> Gehaeuse
    return x, PCB_H - y

def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0).translate(
        ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))

def cyl(x, y, z0, z1, d):
    return cq.Workplane('XY').workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)

# Oeffnungen (Platinenkoordinaten)
RJ_Y = (30.6, 46.4)             # RJ45 zum Bedienteil, linke Wand
USB_X = 30.0                    # USB-C, untere Wand
V12_X = (54.0, 67.0)            # 12-V-Klemme, untere Wand
NOTCH_BOTTOM = [6.0, 18.0]      # Endschalter, DS18B20 (x)
NOTCH_RIGHT = [15.0, 43.25]     # Motor, AS5600 (y)
NOTCH_W, NOTCH_D = 6.0, 9.0
LEDS = [(21.5, 23.0), (26.0, 23.0)]
TASTER = [(5.0, 25.5), (14.0, 25.5)]    # RESET, BOOT
EARS = [(12.0, 'top'), (58.0, 'top'), (44.0, 'bottom')]

def wanne():
    w = (cq.Workplane('XY').workplane(offset=-FLOOR)
         .center((X0 + X1) / 2, (Y0 + Y1) / 2).rect(X1 - X0 + 2 * WALL, Y1 - Y0 + 2 * WALL)
         .extrude(ZW + FLOOR).edges('|Z').fillet(4.0))
    inner = box(X0, X1, Y0, Y1, 0, ZW + 1).edges('|Z').fillet(1.5)
    w = w.cut(inner)
    # Dome mit Gewindeeinsatz unter den Platinenloechern
    for h in HOLES:
        x, y = P(*h)
        w = w.union(cyl(x, y, -0.1, STANDOFF, 8.0))
        w = w.cut(cyl(x, y, STANDOFF - INS_DEPTH, STANDOFF + 0.1, INS_D))
    # RJ45 links
    ya, yb = PCB_H - RJ_Y[1], PCB_H - RJ_Y[0]
    w = w.cut(box(X0 - WALL - 1, X0 + 1, ya, yb, Z_PCB - 0.3, Z_PCB + 13.6))
    # USB-C und 12 V unten
    w = w.cut(box(USB_X - 6.5, USB_X + 6.5, Y0 - WALL - 1, Y0 + 1, Z_PCB - 2.0, Z_PCB + 5.5))
    w = w.cut(box(V12_X[0], V12_X[1], Y0 - WALL - 1, Y0 + 1, Z_PCB + 0.5, Z_PCB + 8.0))
    # Kabelkerben (oben offen, damit die Stecker beim Einlegen nicht durch muessen)
    for x in NOTCH_BOTTOM:
        w = w.cut(box(x - NOTCH_W / 2, x + NOTCH_W / 2, Y0 - WALL - 1, Y0 + 1, ZW - NOTCH_D, ZW + 1))
    for yb_ in NOTCH_RIGHT:
        y = PCB_H - yb_
        w = w.cut(box(X1 - 1, X1 + WALL + 1, y - NOTCH_W / 2, y + NOTCH_W / 2, ZW - NOTCH_D, ZW + 1))
    # Lueftung in der oberen Wand (bei ESP-Antenne und Treiber)
    for i in range(8):
        x = 38.0 + i * 3.5
        w = w.cut(box(x - 0.8, x + 0.8, Y1 - 1, Y1 + WALL + 1, Z_PCB + 4, ZW - 5))
    # Wandlaschen
    for (x, side) in EARS:
        yc = Y1 + WALL + 6.0 if side == 'top' else Y0 - WALL - 6.0
        ye = Y1 + WALL - 1 if side == 'top' else Y0 - WALL + 1
        ear = cyl(x, yc, -FLOOR, -FLOOR + 3.0, 13.0).union(
            box(x - 6.5, x + 6.5, min(yc, ye), max(yc, ye), -FLOOR, -FLOOR + 3.0))
        w = w.union(ear).cut(cyl(x, yc, -FLOOR - 1, 2, 4.5))
    return w

def deckel():
    d = (cq.Workplane('XY').workplane(offset=ZW)
         .center((X0 + X1) / 2, (Y0 + Y1) / 2).rect(X1 - X0 + 2 * WALL, Y1 - Y0 + 2 * WALL)
         .extrude(LID_T).edges('|Z').fillet(4.0).faces('>Z').edges().fillet(1.0))
    # Zentrierrand
    lip = box(X0 + CLR, X1 - CLR, Y0 + CLR, Y1 - CLR, ZW - 2.0, ZW + 0.1).edges('|Z').fillet(1.3)
    lip = lip.cut(box(X0 + CLR + 1.6, X1 - CLR - 1.6, Y0 + CLR + 1.6, Y1 - CLR - 1.6, ZW - 3, ZW + 0.2))
    d = d.union(lip)
    # Pfosten druecken die Platine auf die Dome; Schraube M3x10 von vorne, Kopf tief versenkt
    for h in HOLES:
        x, y = P(*h)
        # unten nur ein Ring Ø 6,4 auf der Platine (daneben liegen ein 0603-Widerstand und ein JST-Stecker),
        # darueber Ø 8,0 (Abstand zu den Bauteil-Sperrflaechen laut KiCad: 4,05 mm vom Lochmittelpunkt)
        post = cyl(x, y, Z_PCB + 0.1, Z_PCB + 1.6, 6.4).union(cyl(x, y, Z_PCB + 1.5, ZW + 0.1, 8.0))
        if h == HOLES[2]:                                   # neben der RJ45-Buchse abflachen
            post = post.cut(box(x - 6, x + 6, y + 3.9, y + 8, 0, ZW + 1))
        d = d.union(post)
        d = d.cut(cyl(x, y, Z_PCB - 1, ZW + LID_T + 1, M3_CLR))
        d = d.cut(cyl(x, y, Z_PCB + 0.1 + 3.0, ZW + LID_T + 1, M3_HEAD))
    # LED-Fenster und Tasterloecher
    for l in LEDS:
        x, y = P(*l); d = d.cut(cyl(x, y, ZW - 1, ZW + LID_T + 1, 2.6))
    for t in TASTER:
        x, y = P(*t); d = d.cut(cyl(x, y, ZW - 1, ZW + LID_T + 1, 2.2))
    # Lueftung ueber Motortreiber und Spannungswandler
    for (cx, cy_) in [(45.0, 15.0), (42.0, 58.0)]:
        x, y = P(cx, cy_)
        for i in range(5):
            xx = x - 8 + i * 4.0
            d = d.cut(box(xx - 0.8, xx + 0.8, y - 7, y + 7, ZW - 1, ZW + LID_T + 1))
    return d

if __name__ == '__main__':
    for n, p in {'hp_wanne': wanne(), 'hp_deckel': deckel()}.items():
        cq.exporters.export(p, os.path.join(OUT, n + '.stl'), tolerance=0.05, angularTolerance=0.2)
        bb = p.val().BoundingBox()
        print(f'{n:10s} {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:6.1f} valid={p.val().isValid()} solids={p.solids().size()}')
    print('Aussen ohne Laschen:', X1 - X0 + 2 * WALL, Y1 - Y0 + 2 * WALL, ZW + FLOOR + LID_T)
