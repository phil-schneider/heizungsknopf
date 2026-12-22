# Gehaeuse Bedienteil v0.5 "gedreht" - parametrisch, CadQuery
# Koordinaten: x = Breite (0 = Mitte, +x = rechts von vorne gesehen), y = Hoehe (0 = Innenboden),
# z = Tiefe (+z = Front, z = 0 = Vorderseite Rueckdeckel). Alle Masse in mm.
#
# v0.5 (10.12.2026): kleineres Gehaeuse, 76 x 90 statt 80,5 x 124 (Tiefe 28,4 statt 25,1).
#  - Bedienplatine um 180 Grad gedreht: Tasten unten, RJ45-Buchse oben (Oeffnung nach oben).
#    Die obere Taste ist jetzt SW2 (bisher MINUS) -> Firmware: Pins der Tasten tauschen (IO2 <-> IO8).
#    Die Kappen bleiben: "+" oben, "-" unten.
#  - Display sitzt vor dem oberen Teil der Platine und vor der RJ45-Buchse. Dafuer liegt die Front
#    17,3 statt 14 mm vor der Platine (Buchse 12,7 + 0,5 Luft + Display 4,1).
#  - Netzwerkkabel: Stecker liegt im Gehaeuse hinter dem Display, Kabel geht oben heraus
#    (Oeffnung in der Oberseite, durch die der Stecker eingesteckt wird; Rastnase von oben erreichbar).
#  - Displaybereich der Front GLEICH WIE v0.4 (Fenster 58 x 29,5, WIN_DY 1,3, Haken oben bei x = +-21,
#    Klammerdome unten bei x = +-30), damit der Probedruck "display_testrahmen" aus v0.4 weiter gilt.
#    Statt der seitlichen Fuehrungsrippen fuehren jetzt die Seitenwaende das Display (gleiche Lage, +-35,5).
#  - Tastenkappen: Kragen 14 statt 15,5 mm (das Display beginnt knapp ueber der oberen Taste).
#  - Platine: unten zwei Dome mit Einsatz (wie bisher). Oben keine Dome (laegen hinter dem Display und
#    waeren nicht druckbar), stattdessen Schraube M3 x 12 von hinten durch Deckel und Platine mit
#    Mutter M3 auf der Platinenvorderseite.
#  - v0.5b (14.12.2026): Sichtfenster 2 mm hoeher (WIN_DY 3,3 statt 1,3). Probedruck (rechte Haelfte, PLA):
#    oben verdeckte der Rahmen ca. 1-2 mm des Bildes, unten sah man den schwarzen Glasrand.
#    Rueckdeckel: Schiene und Anschlag buendig mit der Oberkante (vorher 0,35 mm tiefer), damit er stehend druckbar ist.
#  - Nur 4 Schrauben: die zwei Eckschrauben oben samt Domen sind entfallen (Wunsch 10.12.).
#    Der Rueckdeckel haengt ueber die Platine an den unteren Domen; am Gitter haelt die Schiene ihn zusaetzlich.
#  - Lueftungsschlitze beim SHT40, der jetzt unten links sitzt.
#  - Gitterhalter und Gegenplatte unveraendert (Teile aus v0.3/v0.4 passen).
#  - Zwei Ausfuehrungen: "probedruck_schale" (Seitenwaende und Boden offen, ohne Deckel, zum Anprobieren)
#    und die richtige Schale mit Rueckdeckel.
#
# ANNAHMEN (nicht gemessen, mit dem Probedruck pruefen):
#  A1 RJ45-Buchse 12,7 mm hoch (Datenblatt 54602-908LF); das Display liegt 0,5 mm davor.
#  A2 Stecker samt Tuelle passt in die 23 mm ueber der Buchse und durch die Oeffnung oben (15 x 17,8 mm);
#     Rastnase von oben mit Finger oder Schraubenzieher erreichbar.
#  A3 J2 mit angeloeteten Litzen hoechstens 12 mm hoch (Platz bis zum Display 13,2 mm).
#  A4 Display-Litzen: von der linken Displaykante bis J2 (jetzt rechts) ca. 8 cm, Weg unter der Buchse durch.
#  A5 Lage des Bildbereichs wie v0.4 (WIN_DY 1,3, nach Foto 05.12.).
#  A6 Tastenkragen 14 mm haelt die Kappe im Loch 12,8 mm.
#  A7 Mutter M3 an den oberen Platinenloechern hat auf der Vorderseite Platz (Layout: dort keine Bauteile).
import cadquery as cq
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stl_v05')
os.makedirs(OUT, exist_ok=True)

# ---------------- Parameter ----------------
WALL, FRONT, COVER_T = 2.5, 2.5, 3.0
CLR = 0.35
INS_D, INS_DEPTH = 4.0, 6.0
M3_CLR, M3_HEAD = 3.3, 6.0
NUT_AF, NUT_H = 5.5, 2.4         # Mutter M3 (DIN 934)

PCB_W, PCB_H, PCB_T = 48.0, 62.0, 1.6
BTN_X_PCB = 24.0
BTN_Y_PCB = {'SW1': 11.5, 'SW2': 28.5}      # KiCad-Koordinaten (von der Oberkante im Layout)
HOLES_PCB = [(4, 4), (44, 4), (4, 58), (44, 58)]
SHT_PCB = (43.5, 22.0)
J2_PCB = (4.0, (40.0, 47.62))
RJ_X_PCB = 24.15
RJ_H = 12.7                      # Hoehe RJ45 ueber Platine (Datenblatt 54602-908LF)
BTN_H = 7.0
UNDER_PCB = 4.0
FLANGE_D = 14.0                  # Kragen der Tastenkappe (v0.4: 15,5)
BTN_HOLE = 12.8

DISP_W, DISP_H = 70.3, 48.2
DISP_T = 4.1
WIN_W, WIN_H = 58.0, 29.5        # wie v0.4
WIN_DX, WIN_DY = 0.0, 3.3        # v0.5b: Probedruck 14.12.: Fenster sass ca. 2 mm zu tief (v0.4: 1,3)
GAP_RJ_DISP = 0.5

# Stecker (Huellkurve fuer die Pruefung; Stecker 11,7 breit, mit Rastnase ca. 11 hoch)
PLUG_W, PLUG_OPEN_W = 11.8, 15.0

# ---------------- Gitter der Ofentuer ----------------
RING_DI, RING_DA, RING_PITCH, RING_T, KLAMMER_B = 29.0, 33.2, 33.2, 23.5, 10.0

# ---------------- abgeleitete Masse ----------------
PCB_X0 = -BTN_X_PCB
PCB_Y0 = 0.3
def pcb(xp, yp):                 # Platinenkoordinate (KiCad) -> Gehaeuse, Platine um 180 Grad gedreht
    return PCB_X0 + (PCB_W - xp), PCB_Y0 + yp

Z_PCB_BOT = UNDER_PCB
Z_PCB_TOP = Z_PCB_BOT + PCB_T
Z_DISP_BACK = Z_PCB_TOP + RJ_H + GAP_RJ_DISP
Z_FRONT_IN = Z_DISP_BACK + DISP_T
D = Z_FRONT_IN + FRONT
BTN_OBEN = pcb(BTN_X_PCB, BTN_Y_PCB['SW2'])      # Kappe "+" (Firmware tauscht die Pins)
BTN_UNTEN = pcb(BTN_X_PCB, BTN_Y_PCB['SW1'])     # Kappe "-"
BTN = [BTN_OBEN, BTN_UNTEN]
DISP_Y0 = round(BTN_OBEN[1] + FLANGE_D / 2 + CLR, 1)
DISP_Y1 = DISP_Y0 + DISP_H
INNER_H = DISP_Y1 + 0.5
INNER_W = DISP_W + 2 * CLR       # Waende fuehren das Display
OW, OH = INNER_W + 2 * WALL, INNER_H + 2 * WALL
OY0 = -WALL
ZR = -COVER_T
CX_DISP, CY_DISP = 0.0, (DISP_Y0 + DISP_Y1) / 2
R_OUT, R_IN = 5.0, 1.0
RJ_X = pcb(RJ_X_PCB, 0)[0]
RJ_Y0, RJ_Y1 = PCB_Y0 + PCB_H - 18.3, PCB_Y0 + PCB_H - 0.5   # Buchse, Oeffnung oben bei RJ_Y1
HOLES = [pcb(*h) for h in HOLES_PCB]
HOLES_UNTEN = [h for h in HOLES if h[1] < 30]
HOLES_OBEN = [h for h in HOLES if h[1] >= 30]

def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0).translate(
        ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))

def cyl(x, y, z0, z1, d):
    return cq.Workplane('XY').workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)

def hexnut(x, y, z0, z1):
    return (cq.Workplane('XY').workplane(offset=z0).center(x, y)
            .polygon(6, NUT_AF / 0.8660254).extrude(z1 - z0))

# ======================= Gehaeuseschale =======================
def shell():
    outer = (cq.Workplane('XY').workplane(offset=ZR)
             .center(0, OY0 + OH / 2).rect(OW, OH).extrude(D - ZR)
             .edges('|Z').fillet(R_OUT).faces('>Z').edges().fillet(2.0))
    inner = box(-INNER_W / 2, INNER_W / 2, 0, INNER_H, ZR - 1, Z_FRONT_IN)
    inner = inner.edges('|Z').fillet(R_IN)
    s = outer.cut(inner)

    # Sichtfenster (wie v0.4)
    wx, wy = CX_DISP + WIN_DX, CY_DISP + WIN_DY
    win = (cq.Workplane('XY').workplane(offset=Z_FRONT_IN - 0.01).center(wx, wy)
           .rect(WIN_W, WIN_H).workplane(offset=FRONT + 0.02)
           .rect(WIN_W + 2 * FRONT, WIN_H + 2 * FRONT).loft())
    s = s.cut(win)

    for (bx, by) in BTN:
        s = s.cut(cyl(bx, by, Z_FRONT_IN - 1, D + 1, BTN_HOLE))

    # Platinendome nur unten (oben Schraube + Mutter)
    for (x, y) in HOLES_UNTEN:
        s = s.union(cyl(x, y, Z_PCB_TOP, Z_FRONT_IN + 0.1, 8.0))
        s = s.cut(cyl(x, y, Z_PCB_TOP - 0.1, Z_PCB_TOP + INS_DEPTH + 0.5, INS_D))

    # Display: Haken oben und Klammerdome unten (wie v0.4)
    for sx in (-1, 1):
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

    # Oeffnung oben fuer Stecker und Kabel (von hinten bis kurz vor das Display)
    s = s.cut(box(RJ_X - PLUG_OPEN_W / 2, RJ_X + PLUG_OPEN_W / 2, INNER_H - 1, OH + 1,
                  0.5, Z_DISP_BACK - 0.5))

    # Lueftung beim SHT40 (unten links): Front, linke Wand, Boden
    tx, ty = pcb(*SHT_PCB)
    for i in range(4):
        x = tx - 4.5 + i * 3.0
        s = s.cut(box(x - 0.75, x + 0.75, ty - 8, ty + 8, Z_FRONT_IN - 1, D + 1))
    for i in range(5):
        y = ty - 8 + i * 4.0
        s = s.cut(box(-OW / 2 - 1, -INNER_W / 2 + 1, y - 0.75, y + 0.75, Z_PCB_TOP + 2, Z_FRONT_IN - 3))
    for i in range(4):
        x = tx - 4.5 + i * 3.0
        s = s.cut(box(x - 0.75, x + 0.75, OY0 - 1, 0.2, Z_PCB_TOP + 2, Z_FRONT_IN - 3))
    return s

# ======================= Rueckdeckel mit Schiene =======================
CH_X0, CH_X1 = -12.0, 12.0
RAIL_H, DOVE, STOP_H = 5.0, 2.0, 4.0

def cover_screws():
    return list(HOLES)          # nur die 4 Platinenloecher (Eckschrauben oben entfallen, Wunsch 10.12.)

def cover():
    c = (cq.Workplane('XY').workplane(offset=ZR).center(0, INNER_H / 2)
         .rect(INNER_W - 2 * CLR, INNER_H - 2 * CLR).extrude(COVER_T)
         .edges('|Z').fillet(max(R_IN - CLR, 0.3)))
    for i, (x, y) in enumerate(cover_screws()):
        if i < 4:
            c = c.union(cyl(x, y, 0, Z_PCB_BOT, 7.0))
        c = c.cut(cyl(x, y, ZR - 1, Z_PCB_BOT + 1, M3_CLR))
    ytop = INNER_H - CLR           # v0.5b: Schiene und Anschlag buendig mit der Deckelkante (stehend druckbar)
    for (xa, sgn) in ((CH_X0, -1), (CH_X1, 1)):
        prof = (cq.Workplane('XZ')
                .polyline([(xa, ZR), (xa + sgn * 4, ZR), (xa + sgn * 4, ZR - RAIL_H),
                           (xa - sgn * DOVE, ZR - RAIL_H)]).close()
                .extrude(-(ytop - 8)).translate((0, 8, 0)))
        c = c.union(prof)
    c = c.union(box(CH_X0 - 2, CH_X1 + 2, ytop - STOP_H, ytop, ZR - RAIL_H, ZR))
    return c

# ======================= Gitterhalter (unveraendert) =======================
GH_XC = (CH_X0 + CH_X1) / 2
GH_LEN, GH_W, GH_BASE_T, GH_GAP = 76.0, 44.0, 3.0, 0.3
GH_Y1 = INNER_H - CLR - STOP_H
GH_Y0 = GH_Y1 - GH_LEN
RING_Y = ((GH_Y0 + GH_Y1) / 2 - RING_PITCH / 2, (GH_Y0 + GH_Y1) / 2 + RING_PITCH / 2)
Z_GITTER_V = ZR - RAIL_H - GH_GAP - GH_BASE_T
Z_GITTER_H = Z_GITTER_V - RING_T
STEG_R, STEG_L, SENK_T = RING_DI / 2 - 0.4, 4.5, 3.5
POST_D, POST_L, GP_T = 10.0, 18.0, 4.0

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
            st = box(6.5, STEG_R, -1.25, 1.25, Z_GITTER_V - STEG_L, Z_GITTER_V + 0.1).rotate(
                (0, 0, 0), (0, 0, 1), 45 + 90 * k).translate((GH_XC, ry, 0))
            z = z.union(st)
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
         .union(cyl(0, 0, stem, stem + 1.5, FLANGE_D))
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

# ======================= Probedruck =======================
# Gleiche Schale, aber mit grossen Fenstern in beiden Seitenwaenden: weniger Material, schneller gedruckt,
# und man sieht beim Anprobieren hinein (Stecker, Litzen, Abstand Buchse - Display).
# Ohne Rueckdeckel: die Platine wird zum Test nur mit 2 Schrauben M3 x 8 von hinten in die unteren Dome geschraubt.
def probedruck():
    s = shell()
    for sx in (-1, 1):
        x0, x1 = sorted((sx * (INNER_W / 2 - 0.5), sx * (OW / 2 + 1)))
        s = s.cut(box(x0, x1, 8.0, INNER_H - 10.0, ZR - 1, Z_FRONT_IN - 1.5))
    s = s.cut(box(-26.0, 26.0, OY0 - 1, 0.2, ZR - 1, Z_FRONT_IN - 1.5))   # Boden offen
    return s

def vol(a, b):
    try:
        return a.intersect(b).val().Volume()
    except Exception:
        return 0.0

def einbauteile():
    """Platine, Bauteile, Display, Stecker, Schrauben - fuer Pruefung und Vorschau."""
    t = {}
    t['platine'] = box(PCB_X0, PCB_X0 + PCB_W, PCB_Y0, PCB_Y0 + PCB_H, Z_PCB_BOT, Z_PCB_TOP)
    t['rj45'] = box(RJ_X - 7.6, RJ_X + 7.6, RJ_Y0, RJ_Y1, Z_PCB_TOP, Z_PCB_TOP + RJ_H)
    # Stecker mit Tuelle und Kabel, als Huellkurve vom Steckplatz bis ueber das Gehaeuse (= Einsteckweg)
    t['stecker'] = box(RJ_X - PLUG_W / 2, RJ_X + PLUG_W / 2, RJ_Y1, OH + 25,
                       Z_PCB_TOP + 1.0, Z_PCB_TOP + 12.2)
    jx, (jy0, jy1) = J2_PCB
    x, ya = pcb(jx, jy0); _, yb = pcb(jx, jy1)
    t['j2_mit_litzen'] = box(x - 1.4, x + 1.4, ya - 1.3, yb + 1.3, Z_PCB_TOP, Z_PCB_TOP + 12.0)
    tx, ty = pcb(*SHT_PCB)
    t['sht40'] = box(tx - 0.8, tx + 0.8, ty - 0.8, ty + 0.8, Z_PCB_TOP, Z_PCB_TOP + 0.8)
    t['display'] = box(-DISP_W / 2, DISP_W / 2, DISP_Y0, DISP_Y1, Z_DISP_BACK, Z_FRONT_IN - 0.05)
    k = None
    for (bx, by) in BTN:
        kk = box(bx - 6, bx + 6, by - 6, by + 6, Z_PCB_TOP, Z_PCB_TOP + 3.5)
        k = kk if k is None else k.union(kk)
    t['taster'] = k
    sc = None
    for (x, y) in cover_screws():
        kk = cyl(x, y, ZR - 3.0, ZR, 5.5)
        sc = kk if sc is None else sc.union(kk)
    t['deckelschrauben'] = sc
    mu = None
    for (x, y) in HOLES_OBEN:
        kk = hexnut(x, y, Z_PCB_TOP, Z_PCB_TOP + NUT_H).union(cyl(x, y, Z_PCB_TOP, Z_PCB_TOP + 3.6, 2.9))
        mu = kk if mu is None else mu.union(kk)
    t['muttern_oben'] = mu
    return t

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
        cq.exporters.export(p, os.path.join(OUT, n + '.step'))
        bb = p.val().BoundingBox()
        print(f'{n:19s} {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:6.1f}  valid={p.val().isValid()} solids={p.solids().size()} vol={p.val().Volume():.1f}')
    ringe, klammern = gitter()
    cq.exporters.export(ringe, os.path.join(OUT, 'env_gitter_ringe.stl'), tolerance=0.1, angularTolerance=0.3)
    cq.exporters.export(klammern, os.path.join(OUT, 'env_gitter_klammern.stl'), tolerance=0.1, angularTolerance=0.3)
    print(f'Aussen {OW:.1f} x {OH:.1f} x {D - ZR:.1f} mm (B x H x T, ohne Schiene) | Innen {INNER_W:.1f} x {INNER_H:.1f}')
    print('Tasten oben/unten:', BTN, '| Display y', DISP_Y0, '-', round(DISP_Y1, 1), '| Z Front innen', round(Z_FRONT_IN, 2))
    print('RJ45 x', round(RJ_X, 2), 'y', round(RJ_Y0, 1), '-', round(RJ_Y1, 1), '| Loecher', HOLES)

    S, C, G, P = parts['schale'], parts['rueckdeckel'], parts['gitterhalter'], parts['gitter_gegenplatte']
    zkopf = ZR - 0.3 - SENK_T
    teile = {'schale': S, 'rueckdeckel': C, 'gitterhalter': G, 'gegenplatte': P,
             'gitter_ringe': ringe, 'gitter_klammern': klammern}
    teile.update(einbauteile())
    teile['taste_plus'] = parts['taste_plus'].translate((BTN[0][0], BTN[0][1], Z_PCB_TOP + BTN_H + 0.1))
    teile['taste_minus'] = parts['taste_minus'].translate((BTN[1][0], BTN[1][1], Z_PCB_TOP + BTN_H + 0.1))
    kl = None
    for sx in (-1, 1):
        k = parts['displayklammer'].translate((sx * 30.0, DISP_Y0 - 3.5, Z_DISP_BACK - 1.5))
        k = k.union(cyl(sx * 30.0, DISP_Y0 - 3.5, Z_DISP_BACK - 4.5, Z_DISP_BACK - 1.5, 5.5))
        kl = k if kl is None else kl.union(k)
    teile['displayklammern'] = kl
    hs = None
    for ry in RING_Y:
        k = cyl(GH_XC, ry, zkopf, zkopf + 3.0, 5.5).union(cyl(GH_XC, ry, zkopf - 16, zkopf, 3.0))
        hs = k if hs is None else hs.union(k)
    teile['halteschrauben'] = hs
    erlaubt = {('gitter_ringe', 'gitter_klammern'), ('rj45', 'stecker'), ('muttern_oben', 'platine')}
    names = list(teile); bad = 0
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            v = vol(teile[a], teile[b])
            if v > 0.01 and (a, b) not in erlaubt and (b, a) not in erlaubt:
                bad += 1; print(f'  !! {a} x {b}: {v:.2f} mm3')
    # Tasten muessen frei bis zum Anschlag (Taster gedrueckt, 0,5 mm) laufen
    for n in ('taste_plus', 'taste_minus'):
        tt = teile[n].translate((0, 0, -0.5))
        for m in ('schale', 'display', 'taster'):
            v = vol(tt, teile[m])
            if v > 0.01:
                bad += 1; print(f'  !! {n} gedrueckt x {m}: {v:.2f} mm3')
    geh = C.union(teile['deckelschrauben'])
    for dy in range(5, 90, 5):
        for n in ('gitterhalter', 'gitter_klammern', 'gitter_ringe', 'halteschrauben'):
            v = vol(geh.translate((0, dy, 0)), teile[n])
            if v > 0.01:
                bad += 1; print(f'  !! Aufschieben dy={dy}: rueckdeckel x {n}: {v:.2f} mm3')
    test = probedruck()
    cq.exporters.export(test, os.path.join(OUT, 'probedruck_schale.stl'), tolerance=0.05, angularTolerance=0.2)
    cq.exporters.export(test, os.path.join(OUT, 'probedruck_schale.step'))
    print(f'Probedruck Schale vol={test.val().Volume():.1f} (Schale {S.val().Volume():.1f})')
    for n in ('platine', 'rj45', 'stecker', 'display', 'j2_mit_litzen', 'taster', 'displayklammern'):
        v = vol(test, teile[n])
        if v > 0.01:
            bad += 1; print(f'  !! probedruck x {n}: {v:.2f} mm3')
    print('ERGEBNIS:', 'OK, keine Ueberschneidung' if not bad else f'{bad} PROBLEME')
