# Gehaeuse Bedienteil v0.4 - parametrisch, CadQuery
# Koordinaten: x = Breite (0 = Mitte), y = Hoehe (0 = Innenboden), z = Tiefe (+z = Front,
# z = 0 = Vorderseite Rueckdeckel). Alle Masse in mm.
#
# v0.4 (05.12.2026): FEHLER BEHOBEN - Tasterpositionen. In v0.3 war die Position von Pad 1 des
#  KiCad-Footprints SW_PUSH-12mm (17,75 / 9 und 26) als Tastermitte verwendet worden. Die Tastermitte
#  liegt aber 6,25 mm rechts und 2,5 mm tiefer: (24,0 / 11,5 und 28,5) = genau Platinenmitte.
#  Folge in v0.3: Tasterloecher 6,25 mm seitlich und 2,5 mm versetzt zu den echten Tastern.
#  v0.4: Platine sitzt jetzt mittig im Gehaeuse (Taster mittig unter dem Display, Platinendome bei x = +-20).
#  Dadurch aendern sich Schale und Rueckdeckel (Schraubenpositionen). Der Schwalbenschwanz-Kanal ist
#  auf die Mitte verschoben (-12..12 statt -6..18); Gitterhalter und Gegenplatte sind als Teile unveraendert.
#  Lueftungsschlitze unten jetzt relativ zum SHT40.
#  Sichtfenster: v0.3 lag ca. 3 mm zu weit Richtung Oberkante (Foto 05.12.: Platine sichtbar). Jetzt WIN_DY 1,3 statt 4,3
#  und Fensterhoehe 29,5 (= Viewing Area 57,01 x 29,49 des Standard-Panels 60,5 x 37); damit +-1 mm Reserve nach beiden Seiten.
# v0.3 (17.11.2026): Display nach Messung, Displayklammern bei x = +-30, Gitterhalter fuer Ringgitter.
import cadquery as cq
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stl')
os.makedirs(OUT, exist_ok=True)

# ---------------- Parameter (nach Messung anpassen) ----------------
WALL, FRONT, COVER_T = 2.5, 2.5, 3.0
CLR = 0.35                      # Spiel Passungen (FDM, Toleranz +-0,3; fuer SLS/MJF 0,25)
INS_D, INS_DEPTH = 4.0, 6.0     # ruthex M3x5.7: Bohrung 4.0
M3_CLR, M3_HEAD = 3.3, 6.0

PCB_W, PCB_H, PCB_T = 48.0, 62.0, 1.6
BTN_X_PCB = 24.0                # Tastermitte auf der Platine (KiCad: Pad 1 bei 17,75 + 6,25)
BTN_Y_PCB = (11.5, 28.5)        # PLUS, MINUS (KiCad: Pad 1 bei 9 / 26, + 2,5)
HOLES_PCB = [(4, 4), (44, 4), (4, 58), (44, 58)]
SHT_PCB = (43.5, 22.0)
RJ_X_PCB = 24.15                # Mitte RJ45-Oeffnung
GAP_PCB_FRONT = 14.0            # Platinenoberseite -> Front innen (RJ45 ca. 12,7 hoch)
BTN_H = 7.0                     # Tasterhoehe ueber Platine (TS-1003)
UNDER_PCB = 4.0                 # Platz unter Platine (Loetpins, Distanzhuelsen)

DISP_W, DISP_H = 70.3, 48.2     # Modul-Platine gemessen 17.11.2026; Glas mit Rahmen 63,2 x 39,4
DISP_T = 4.1                    # Glasfront bis Rueckseite Modulplatine
WIN_W, WIN_H = 58.0, 29.5       # Sichtfenster = Viewing Area des Panels 57,01 x 29,49 (aktive Flaeche 55,01 x 27,49)
WIN_DX, WIN_DY = 0.0, 1.3       # Versatz Sichtfenster zur Modulmitte (v0.3: 4,3 -> ca. 3 mm zu hoch, Foto 05.12.)
GAP_DISP_PCB = 8.0

INNER_W = 75.5

# ---------------- Gitter der Ofentuer (gemessen 16.11.2026) ----------------
RING_DI = 29.0
RING_DA = 33.2
RING_PITCH = 33.2
RING_T = 23.5
KLAMMER_B = 10.0

# ---------------- abgeleitete Masse ----------------
PCB_X0 = -BTN_X_PCB             # Taster mittig unter dem Display (= Platine mittig)
PCB_Y0 = 0.3
def pcb(xp, yp):                # Platinenkoordinate -> Gehaeuse
    return PCB_X0 + xp, PCB_Y0 + PCB_H - yp

Z_PCB_BOT = UNDER_PCB
Z_PCB_TOP = Z_PCB_BOT + PCB_T
Z_FRONT_IN = Z_PCB_TOP + GAP_PCB_FRONT
D = Z_FRONT_IN + FRONT
DISP_Y0 = PCB_Y0 + PCB_H + GAP_DISP_PCB
DISP_Y1 = DISP_Y0 + DISP_H
INNER_H = DISP_Y1 + 0.5
Z_DISP_BACK = Z_FRONT_IN - DISP_T
OW, OH = INNER_W + 2 * WALL, INNER_H + 2 * WALL
OY0 = -WALL
ZR = -COVER_T
CX_DISP = 0.0
CY_DISP = (DISP_Y0 + DISP_Y1) / 2
BTN = [pcb(BTN_X_PCB, y) for y in BTN_Y_PCB]
R_OUT = 5.0

def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0).translate(
        ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))

def cyl(x, y, z0, z1, d):
    return cq.Workplane('XY').workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)

# ======================= Gehaeuseschale =======================
def shell():
    outer = (cq.Workplane('XY').workplane(offset=ZR)
             .center(0, OY0 + OH / 2).rect(OW, OH).extrude(D - ZR)
             .edges('|Z').fillet(R_OUT).faces('>Z').edges().fillet(2.0))
    inner = box(-INNER_W / 2, INNER_W / 2, 0, INNER_H, ZR - 1, Z_FRONT_IN)
    inner = inner.edges('|Z').fillet(R_OUT - WALL)
    s = outer.cut(inner)

    wx, wy = CX_DISP + WIN_DX, CY_DISP + WIN_DY
    win = (cq.Workplane('XY').workplane(offset=Z_FRONT_IN - 0.01).center(wx, wy)
           .rect(WIN_W, WIN_H).workplane(offset=FRONT + 0.02)
           .rect(WIN_W + 2 * FRONT, WIN_H + 2 * FRONT).loft())
    s = s.cut(win)

    for (bx, by) in BTN:
        s = s.cut(cyl(bx, by, Z_FRONT_IN - 1, D + 1, 12.8))

    for (hx, hy) in HOLES_PCB:
        x, y = pcb(hx, hy)
        s = s.union(cyl(x, y, Z_PCB_TOP, Z_FRONT_IN + 0.1, 8.0))
        s = s.cut(cyl(x, y, Z_PCB_TOP - 0.1, Z_PCB_TOP + INS_DEPTH + 0.5, INS_D))

    for sx in (-1, 1):
        xe = sx * (DISP_W / 2 + CLR)
        s = s.union(box(min(xe, xe + sx * 1.2), max(xe, xe + sx * 1.2),
                        DISP_Y0 + 4, DISP_Y1 - 4, Z_DISP_BACK, Z_FRONT_IN + 0.1))
        hx = sx * 21.0
        s = s.union(box(hx - 4, hx + 4, DISP_Y1 - 2.0, INNER_H + 0.1,
                        Z_DISP_BACK - 1.6, Z_DISP_BACK - 0.1))
        s = s.union(box(hx - 4, hx + 4, DISP_Y1 + CLR, INNER_H + 0.1,
                        Z_DISP_BACK - 1.6, Z_FRONT_IN + 0.1))
        cx, cy = sx * 30.0, DISP_Y0 - 3.5
        dome = cyl(cx, cy, Z_DISP_BACK, Z_FRONT_IN + 0.1, 8.0).cut(
            box(-40, 40, DISP_Y0 - CLR, 200, -10, 40))
        s = s.union(dome)
        s = s.cut(cyl(cx, cy, Z_DISP_BACK - 0.1, Z_DISP_BACK + INS_DEPTH, INS_D))

    for sx in (-1, 1):
        cx, cy = sx * (INNER_W / 2 - 3.6), INNER_H - 3.6
        zt = Z_DISP_BACK - 2.5
        xw = sx * (INNER_W / 2 + 0.1)
        dome = (cyl(cx, cy, 0, zt, 8.0)
                .union(box(min(cx, xw), max(cx, xw), cy - 4, INNER_H + 0.1, 0, zt))
                .union(box(cx - 4, cx + 4, cy, INNER_H + 0.1, 0, zt)))
        s = s.union(dome.cut(box(-80, 80, -10, 200, ZR - 5, 0)))
        s = s.cut(cyl(cx, cy, -0.1, INS_DEPTH, INS_D))

    rx = PCB_X0 + RJ_X_PCB
    s = s.cut(box(rx - 8.0, rx + 8.0, OY0 - 1, 1.0, Z_PCB_TOP - 0.6, Z_FRONT_IN - 0.6))

    tx, ty = pcb(*SHT_PCB)
    for i in range(4):
        x = tx - 4.5 + i * 3.0
        s = s.cut(box(x - 0.75, x + 0.75, ty - 8, ty + 8, Z_FRONT_IN - 1, D + 1))
    for i in range(5):
        y = ty - 8 + i * 4.0
        s = s.cut(box(INNER_W / 2 - 1, OW / 2 + 1, y - 0.75, y + 0.75, Z_PCB_TOP + 2, Z_FRONT_IN - 3))
    for i in range(4):
        x = tx - 4.5 + i * 3.0
        s = s.cut(box(x - 0.75, x + 0.75, OY0 - 1, 1, Z_PCB_TOP + 2, Z_FRONT_IN - 3))
    return s

# ======================= Rueckdeckel mit Schiene =======================
CH_X0, CH_X1 = -12.0, 12.0      # Schwalbenschwanz-Kanal mittig (zwischen den Schrauben bei x = +-20)
RAIL_H = 5.0
DOVE = 2.0
STOP_H = 4.0

def cover_screws():
    pts = [pcb(hx, hy) for (hx, hy) in HOLES_PCB]
    pts += [(sx * (INNER_W / 2 - 3.6), INNER_H - 3.6) for sx in (-1, 1)]
    return pts

def cover():
    c = (cq.Workplane('XY').workplane(offset=ZR).center(0, INNER_H / 2)
         .rect(INNER_W - 2 * CLR, INNER_H - 2 * CLR).extrude(COVER_T)
         .edges('|Z').fillet(R_OUT - WALL - CLR))
    for i, (x, y) in enumerate(cover_screws()):
        if i < 4:
            c = c.union(cyl(x, y, 0, Z_PCB_BOT, 7.0))
        c = c.cut(cyl(x, y, ZR - 1, Z_PCB_BOT + 1, M3_CLR))
    ytop = INNER_H - 2 * CLR
    for (xa, sgn) in ((CH_X0, -1), (CH_X1, 1)):
        prof = (cq.Workplane('XZ')
                .polyline([(xa, ZR), (xa + sgn * 4, ZR), (xa + sgn * 4, ZR - RAIL_H),
                           (xa - sgn * DOVE, ZR - RAIL_H)]).close()
                .extrude(-(ytop - 8)).translate((0, 8, 0)))
        c = c.union(prof)
    c = c.union(box(CH_X0 - 2, CH_X1 + 2, ytop - STOP_H, ytop, ZR - RAIL_H, ZR))
    return c

# ======================= Gitterhalter (vorne am Gitter) =======================
GH_XC = (CH_X0 + CH_X1) / 2
GH_LEN = 76.0
GH_W = 44.0
GH_BASE_T = 3.0
GH_GAP = 0.3
GH_Y1 = INNER_H - 2 * CLR - STOP_H
GH_Y0 = GH_Y1 - GH_LEN
RING_Y = ((GH_Y0 + GH_Y1) / 2 - RING_PITCH / 2, (GH_Y0 + GH_Y1) / 2 + RING_PITCH / 2)
Z_GITTER_V = ZR - RAIL_H - GH_GAP - GH_BASE_T
Z_GITTER_H = Z_GITTER_V - RING_T
STEG_R = RING_DI / 2 - 0.4
STEG_L = 4.5
SENK_T = 3.5
POST_D, POST_L = 10.0, 18.0
GP_T = 4.0

def gitterhalter():
    hw = (CH_X1 - CH_X0) / 2
    w0 = hw - 0.3 * DOVE / RAIL_H - CLR
    w1 = hw - DOVE - CLR
    z0, z1, z2 = ZR - 0.3, ZR - RAIL_H, ZR - RAIL_H - GH_GAP - 0.05
    g = (cq.Workplane('XZ')
         .polyline([(GH_XC - w0, z0), (GH_XC + w0, z0), (GH_XC + w1, z1), (GH_XC + w1, z2),
                    (GH_XC - w1, z2), (GH_XC - w1, z1)]).close()
         .extrude(-GH_LEN).translate((0, GH_Y0, 0)))
    base = box(GH_XC - GH_W / 2, GH_XC + GH_W / 2, GH_Y0, GH_Y1, Z_GITTER_V, Z_GITTER_V + GH_BASE_T)
    g = g.union(base.edges('|Z').fillet(4.0))
    for ry in RING_Y:
        z = cyl(GH_XC, ry, Z_GITTER_V - STEG_L, Z_GITTER_V + 0.1, 16.0).cut(
            cyl(GH_XC, ry, Z_GITTER_V - STEG_L - 1, Z_GITTER_V + 1, 12.0))
        for k in range(4):
            s = box(6.5, STEG_R, -1.25, 1.25, Z_GITTER_V - STEG_L, Z_GITTER_V + 0.1).rotate(
                (0, 0, 0), (0, 0, 1), 45 + 90 * k).translate((GH_XC, ry, 0))
            z = z.union(s)
        g = g.union(z)
        g = g.cut(cyl(GH_XC, ry, Z_GITTER_V - STEG_L - 1, z0 + 1, M3_CLR + 0.1))
        g = g.cut(cyl(GH_XC, ry, z0 - SENK_T, z0 + 1, 6.2))
    return g

def gegenplatte():
    p = box(GH_XC - 20, GH_XC + 20, RING_Y[0] - 20, RING_Y[1] + 20, Z_GITTER_H - GP_T, Z_GITTER_H)
    p = p.edges('|Z').fillet(6.0)
    for ry in RING_Y:
        p = p.union(cyl(GH_XC, ry, Z_GITTER_H - 0.1, Z_GITTER_H + POST_L, POST_D))
        zt = Z_GITTER_H + POST_L
        p = p.cut(cyl(GH_XC, ry, zt - INS_DEPTH - 0.2, zt + 0.1, INS_D))
        p = p.cut(cyl(GH_XC, ry, zt - 15.0, zt, M3_CLR + 0.1))
    return p

def gitter(nx=(-1, 0, 1), ny=(-1, 0, 1, 2)):
    g = None
    for i in nx:
        for j in ny:
            cx, cy = GH_XC + i * RING_PITCH, RING_Y[0] + j * RING_PITCH
            r = cyl(cx, cy, Z_GITTER_H, Z_GITTER_V, RING_DA).cut(cyl(cx, cy, Z_GITTER_H - 1, Z_GITTER_V + 1, RING_DI))
            g = r if g is None else g.union(r)
    kl = None
    for i in nx:
        for j in ny:
            cx, cy = GH_XC + i * RING_PITCH, RING_Y[0] + j * RING_PITCH
            for (dx, dy) in ((RING_PITCH / 2, 0), (0, RING_PITCH / 2)):
                if (dx and i == nx[-1]) or (dy and j == ny[-1]):
                    continue
                k = box(cx + dx - KLAMMER_B / 2, cx + dx + KLAMMER_B / 2, cy + dy - KLAMMER_B / 2,
                        cy + dy + KLAMMER_B / 2, Z_GITTER_H, Z_GITTER_V)
                kl = k if kl is None else kl.union(k)
    return g, kl

# ======================= Tasten =======================
SYM_D = 0.8

def button(sym):
    z_act = Z_PCB_TOP + BTN_H + 0.1
    z_fl = Z_FRONT_IN - 0.3
    stem = z_fl - 1.5 - z_act
    cap_len = D + 1.5 - z_act
    b = (cyl(0, 0, 0, stem + 0.01, 8.0)
         .union(cyl(0, 0, stem, stem + 1.5, 15.5))
         .union(cyl(0, 0, stem + 1.5, cap_len, 12.0)))
    b = b.faces('>Z').edges().fillet(1.0)
    if sym == '+':
        sy = box(-3.5, 3.5, -0.6, 0.6, cap_len - SYM_D, cap_len + 1).union(
             box(-0.6, 0.6, -3.5, 3.5, cap_len - SYM_D, cap_len + 1))
    else:
        sy = box(-3.5, 3.5, -0.6, 0.6, cap_len - SYM_D, cap_len + 1)
    return b.cut(sy), cap_len, stem

def disp_clip():
    c = box(-5, 5, -4, 6.5, 0, 1.5)
    return c.cut(cyl(0, 0, -1, 3, M3_CLR))

def vol(a, b):
    try:
        return a.intersect(b).val().Volume()
    except Exception:
        return 0.0

if __name__ == '__main__':
    parts = {}
    parts['schale'] = shell()
    parts['rueckdeckel'] = cover()
    parts['gitterhalter'] = gitterhalter()
    parts['gitter_gegenplatte'] = gegenplatte()
    parts['taste_plus'] = button('+')[0]
    parts['taste_minus'] = button('-')[0]
    parts['displayklammer'] = disp_clip()
    for n, p in parts.items():
        cq.exporters.export(p, os.path.join(OUT, n + '.stl'), tolerance=0.05, angularTolerance=0.2)
        bb = p.val().BoundingBox()
        print(f'{n:19s} {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:6.1f}  valid={p.val().isValid()} solids={p.solids().size()} vol={p.val().Volume():.1f}')
    ringe, klammern = gitter()
    print('Tasten (Gehaeuse):', BTN, '| Platinendome:', [pcb(*h) for h in HOLES_PCB])
    print('Platine x', PCB_X0, PCB_X0 + PCB_W, '| RJ45-Mitte x', PCB_X0 + RJ_X_PCB, '| SHT40', pcb(*SHT_PCB))
    zkopf = ZR - 0.3 - SENK_T
    S, C, G, P = parts['schale'], parts['rueckdeckel'], parts['gitterhalter'], parts['gitter_gegenplatte']
    tasten = [parts[n].translate((bx, by, Z_PCB_TOP + BTN_H + 0.1))
              for (bx, by), n in zip(BTN, ('taste_plus', 'taste_minus'))]
    rx = PCB_X0 + RJ_X_PCB
    teile = {'schale': S, 'rueckdeckel': C, 'gitterhalter': G, 'gegenplatte': P,
             'gitter_ringe': ringe, 'gitter_klammern': klammern,
             'platine': box(PCB_X0, PCB_X0 + PCB_W, PCB_Y0, PCB_Y0 + PCB_H, Z_PCB_BOT, Z_PCB_TOP),
             'rj45': box(rx - 7.6, rx + 7.6, PCB_Y0 + 0.5, PCB_Y0 + 18.3, Z_PCB_TOP, Z_PCB_TOP + 12.7),
             'display': box(-DISP_W / 2, DISP_W / 2, DISP_Y0, DISP_Y1, Z_DISP_BACK, Z_FRONT_IN - 0.05),
             'taste_plus': tasten[0], 'taste_minus': tasten[1]}
    # Taster-Koerper 12 x 12 x 3,5 auf der Platine (TS-1003), damit auch die Lage geprueft wird
    for (bx, by) in BTN:
        k = box(bx - 6, bx + 6, by - 6, by + 6, Z_PCB_TOP, Z_PCB_TOP + 3.5)
        teile['taster'] = k if 'taster' not in teile else teile['taster'].union(k)
    for (x, y) in cover_screws():
        k = cyl(x, y, ZR - 3.0, ZR, 5.5)
        teile['deckelschrauben'] = k if 'deckelschrauben' not in teile else teile['deckelschrauben'].union(k)
    for ry in RING_Y:
        k = cyl(GH_XC, ry, zkopf, zkopf + 3.0, 5.5).union(cyl(GH_XC, ry, zkopf - 16, zkopf, 3.0))
        teile['halteschrauben'] = k if 'halteschrauben' not in teile else teile['halteschrauben'].union(k)
    erlaubt = {('gitter_ringe', 'gitter_klammern')}
    names = list(teile); bad = 0
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            v = vol(teile[names[i]], teile[names[j]])
            if v > 0.01 and (names[i], names[j]) not in erlaubt:
                bad += 1; print(f'  !! {names[i]} x {names[j]}: {v:.2f} mm3')
    geh = C.union(teile['deckelschrauben'])
    for dy in range(5, 85, 5):
        for n in ('gitterhalter', 'gitter_klammern', 'gitter_ringe', 'halteschrauben'):
            v = vol(geh.translate((0, dy, 0)), teile[n])
            if v > 0.01:
                bad += 1; print(f'  !! Aufschieben dy={dy}: rueckdeckel x {n}: {v:.2f} mm3')
    # Testrahmen: nur der Displaybereich der Schale (Front, Fenster, Haken, Klammerdome) zum schnellen Anprobieren
    test = S.intersect(box(-60, 60, DISP_Y0 - 9, INNER_H + 10, Z_DISP_BACK - 2.0, D + 1))
    cq.exporters.export(test, os.path.join(OUT, 'display_testrahmen.stl'), tolerance=0.05, angularTolerance=0.2)
    bb = test.val().BoundingBox(); print('Testrahmen', round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1))
    print('ERGEBNIS:', 'OK, keine Ueberschneidung' if not bad else f'{bad} PROBLEME')
