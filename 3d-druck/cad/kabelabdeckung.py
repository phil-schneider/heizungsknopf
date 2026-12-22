# Kabelabdeckung fuer die Steckeroeffnung oben im Bedienteil v0.5
# Koordinaten wie bedienteil_gehaeuse_v05.py: x Breite (0 = Mitte), y Hoehe (0 = Innenboden), z Tiefe (+z = Front).
#
# v0.2 (15.12.2026, Wunsch des Nutzers):
#  - Hinten ganz offen: keine hintere Zunge mehr, nur zwei seitliche Zungen. Die Abdeckung laesst sich
#    jederzeit bei eingestecktem Kabel aufsetzen und abziehen.
#  - Schraeg (Keil): vorne flach (3 mm), nach hinten ansteigend auf 8,5 mm (v0.1: ueberall 11 mm).
#  - Das Flachkabel biegt direkt ueber der Tuelle nach hinten ab und laeuft unter dem schraegen Dach hinaus.
#  - Druck: mit der offenen Rueckseite auf der Platte, ohne Stuetzen (Zungen hinten 45 Grad angeschraegt).
# v0.1 (14.12.2026): Haube mit Dach + Frontwand, 11 mm hoch, U-Zunge (links, rechts, hinten).
# Annahmen: Tuelle ca. 9,5 mm breit und endet an der Oberseite (Foto), Flachkabel ca. 5,6 x 1,5 mm,
#           laesst sich mit ca. 2 mm Innenradius biegen.
import cadquery as cq
import bedienteil_gehaeuse_v05 as G
from bedienteil_gehaeuse_v05 import box

# ---------------- Parameter ----------------
SPIEL = 0.15          # Luft Zunge -> Wand der Oeffnung
ZUNGE_T = 1.3         # Dicke der Steckzungen
ZUNGE_L = G.WALL + 3.0  # wie weit die Zungen unter die Oberseite reichen
RIPPE = 0.3           # Klemmrippen (=> 0,15 mm Uebermass)
WAND = 2.0            # Seitenwand
H_VORNE = 3.0         # Aussenhoehe vorne ueber der Oberseite
H_HINTEN = 8.5        # Aussenhoehe hinten
DACH_T = 1.6          # Dachdicke (senkrecht gemessen)
FRONT_T = 2.0         # Frontwand
HINTEN = G.ZR         # endet buendig mit der Gehaeuserueckseite

OX0, OX1 = G.RJ_X - G.PLUG_OPEN_W / 2, G.RJ_X + G.PLUG_OPEN_W / 2
OZ0, OZ1 = 0.5, G.Z_DISP_BACK - 0.5
YT = G.OY0 + G.OH     # Oberseite Gehaeuse
ZV = OZ1 + FRONT_T    # Vorderkante der Abdeckung
STEIG = (H_HINTEN - H_VORNE) / (ZV - HINTEN)

def y_dach(z):        # Oberkante Dach (aussen)
    return YT + H_VORNE + (ZV - z) * STEIG

def prisma(x0, x1, pts):
    """Profil in der y-z-Ebene (Liste (z, y)), zwischen x0 und x1 extrudiert."""
    w = cq.Workplane('YZ', origin=(x0, 0, 0)).polyline([(y, z) for (z, y) in pts]).close()
    return w.extrude(x1 - x0)

def abdeckung():
    ax0, ax1 = OX0 - WAND, OX1 + WAND
    zb = HINTEN
    aussen_pts = [(zb, YT), (ZV, YT), (ZV, y_dach(ZV)), (zb, y_dach(zb))]
    aussen = prisma(ax0, ax1, aussen_pts)
    aussen = aussen.edges('|Y and >Z').fillet(2.0)             # vordere Ecken rund
    innen = prisma(OX0, OX1, [(zb - 1, YT - 1), (OZ1, YT - 1), (OZ1, y_dach(OZ1) - DACH_T),
                              (zb - 1, y_dach(zb - 1) - DACH_T)])
    h = aussen.cut(innen)
    # seitliche Zungen + Verstaerkung innen an den Seitenwaenden (bis unters Dach)
    zx0, zx1 = OX0 + SPIEL, OX1 - SPIEL
    zz0, zz1 = OZ0 + SPIEL, OZ1 - SPIEL
    y0 = YT - ZUNGE_L
    z_ = []
    for (xa, xb) in ((OX0 - 0.01, zx0 + ZUNGE_T), (zx1 - ZUNGE_T, OX1 + 0.01)):
        # oberhalb der Oberseite: ganze Laenge bis hinten (druckt auf der Platte)
        z_.append(prisma(xa, xb, [(zb, YT), (OZ1, YT), (OZ1, y_dach(OZ1) - 0.2), (zb, y_dach(zb) - 0.2)]))
    for (xa, xb) in ((zx0, zx0 + ZUNGE_T), (zx1 - ZUNGE_T, zx1)):
        # in der Oeffnung: hinten unter 45 Grad angeschraegt (stuetzenfrei, faedelt beim Einstecken)
        z_.append(prisma(xa, xb, [(zz0, YT + 0.01), (zz1, YT + 0.01), (zz1, y0), (zz0 + ZUNGE_L, y0)]))
    for p in z_:
        h = h.union(p)
    # Klemmrippen aussen an den Zungen
    for z in (zz0 + ZUNGE_L + 2.0, zz1 - 3.0):
        for (xa, xb) in ((zx0 - RIPPE, zx0), (zx1, zx1 + RIPPE)):
            h = h.union(box(xa, xb, y0 + 1.0, YT - 0.3, z - 0.5, z + 0.5))
    # Fase an der Unterkante aussen
    for (xa, sgn) in ((zx0 - RIPPE, 1), (zx1 + RIPPE, -1)):
        f = (cq.Workplane('XY').polyline([(xa, y0 - 0.01), (xa + sgn * 0.8, y0 - 0.01), (xa, y0 + 1.2)]).close()
             .extrude(zz1 - zz0 + 2).translate((0, 0, zz0 - 1)))
        h = h.cut(f)
    return h

def kabel():
    """Tuelle + Flachkabel (Darstellung): biegt ueber der Tuelle nach hinten, laeuft unter dem Dach hinaus,
    hinter dem Gehaeuse zum Gitter und dort hoch."""
    import math
    zc = G.Z_PCB_TOP + 6.6
    tuelle = box(G.RJ_X - 4.75, G.RJ_X + 4.75, G.RJ_Y1 + 6.0, YT, zc - 4.0, zc + 4.0)
    w, t, r = 5.6, 1.5, 2.75         # r = Mittellinie (Innenradius 2)
    y1 = YT + 0.1
    a = math.atan(STEIG)             # Kabel laeuft parallel zum Dach
    th = math.pi / 2 - a             # Drehung von "hoch" nach "hinten-oben"
    yA, zA = y1 + r * math.sin(th), zc - r + r * math.cos(th)
    zB = -8.0
    yB = yA + (zA - zB) * STEIG
    pfad = (cq.Workplane('YZ').moveTo(YT - 1.0, zc).lineTo(y1, zc)
            .tangentArcPoint((yA, zA), relative=False).lineTo(yB, zB)
            .tangentArcPoint((yB + 4.0, -11.0), relative=False).lineTo(yB + 45, -11.0))
    prof = cq.Workplane('XZ', origin=(0, YT - 1.0, 0)).center(G.RJ_X, zc).rect(w, t)
    return tuelle, prof.sweep(pfad, transition='round')

if __name__ == '__main__':
    import os
    h = abdeckung()
    S = G.shell(); E = G.einbauteile()
    tuelle, k = kabel()
    bb = h.val().BoundingBox()
    print(f'Abdeckung {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm  valid={h.val().isValid()} '
          f'solids={h.solids().size()} vol={h.val().Volume():.0f}  ueber Oberseite {bb.ymax - YT:.1f}')
    def vol(a, b):
        try: return a.intersect(b).val().Volume()
        except Exception: return 0.0
    print('Abdeckung x Schale (nur Rippen-Uebermass erwartet):', round(vol(h, S), 2), 'mm3')
    unten = box(-50, 50, 0, YT, -20, 40)
    for n in ('stecker', 'display', 'rj45'):
        print(f'Abdeckung x {n}:', round(vol(h, E[n].intersect(unten)), 2))
    print('Abdeckung x Tuelle:', round(vol(h, tuelle), 2), '| x Kabel:', round(vol(h, k), 2))
    print('Kabel x Schale:', round(vol(k, S), 2))
    # Abziehen nach oben: Abdeckung 30 mm hochschieben, darf Kabel/Tuelle nie treffen (hinten offen)
    for dy in (2, 5, 10):
        print(f'  angehoben {dy} mm x Tuelle:', round(vol(h.translate((0, dy, 0)), tuelle), 2))
    # Abziehen nach vorne-oben (Kabel laeuft hinten hinaus): Abdeckung nach vorne schieben
    os.makedirs('out', exist_ok=True)
    # Drucklage: offene Rueckseite (z = HINTEN) auf die Platte
    p = h.translate((0, 0, -HINTEN)).rotate((0, 0, 0), (0, 1, 0), 0)
    pb = p.val().BoundingBox()
    p = p.translate((-pb.center.x, -pb.center.y, -pb.zmin))
    pb = p.val().BoundingBox()
    print('Drucklage:', round(pb.xlen, 1), round(pb.ylen, 1), round(pb.zlen, 1))
    cq.exporters.export(h, 'out/kabelabdeckung_einbaulage.stl', tolerance=0.02, angularTolerance=0.1)
    cq.exporters.export(p, 'out/kabelabdeckung.stl', tolerance=0.02, angularTolerance=0.1)
    cq.exporters.export(p, 'out/kabelabdeckung.step')
    cq.exporters.export(tuelle, 'out/tuelle.stl', tolerance=0.05, angularTolerance=0.2)
    cq.exporters.export(k, 'out/kabel.stl', tolerance=0.05, angularTolerance=0.2)
