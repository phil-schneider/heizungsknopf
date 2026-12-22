# Kabelhalter fuer Netzwerk-Flachkabel + Motorkabel (umwickelt) - 4 Varianten, CadQuery, Stand 20.12.2026
# Koordinaten: x quer zu den Kabeln, y = Kabelrichtung (0..W), z = 0 Klebeflaeche.
# Alle Teile sind Profile laengs y -> STEHEND drucken (Stirnseite y=0 auf der Platte):
# dann biegen sich Schnappbuegel und Haken innerhalb der Lagen und brechen nicht an den Lagengrenzen.
import cadquery as cq, math, os
FLAT_W, FLAT_T = 5.6, 1.5      # Flachkabel (Annahme, nachmessen)
MOTOR_D = 6.0                  # Motorkabel mit Klebeband (Annahme, nachmessen)
W = 11.0                       # Laenge in Kabelrichtung
T = 2.6                        # Grundplatte
HOLE, CSK = 3.4, 7.0           # Schraubloch M3 / 3-3,5-mm-Holzschraube, Senkung 90 Grad
GR_W, GR_D, GR_P = 0.8, 0.4, 1.6   # Rillen auf der Klebeseite (laengs y, an beiden Enden offen)

def box(x0, x1, z0, z1, y0=0, y1=W):
    return cq.Workplane('XY').box(x1-x0, y1-y0, z1-z0).translate(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2))
def cyl(xc, zc, r, y0=0, y1=W):
    return cq.Workplane('XZ', origin=(0, y0, 0)).center(xc, zc).circle(r).extrude(-(y1-y0))
def prism(pts):
    return cq.Workplane('XZ').polyline(pts).close().extrude(-W)
def arc(xc, zc, ri, ro, a0, a1, n=48):
    a = [math.radians(a0 + (a1-a0)*i/n) for i in range(n+1)]
    pts = [(xc+ro*math.cos(t), zc+ro*math.sin(t)) for t in a] + [(xc+ri*math.cos(t), zc+ri*math.sin(t)) for t in reversed(a)]
    return prism(pts)

def loch(s, x, ztop):
    """Durchgangsloch mit 90-Grad-Senkung oben; Kleber steigt hoch und bildet einen Niet."""
    s = s.cut(cq.Workplane('XY').workplane(offset=-1).center(x, W/2).circle(HOLE/2).extrude(ztop+2))
    h = (CSK-HOLE)/2
    cone = cq.Solid.makeCone(HOLE/2, CSK/2+0.5, h+0.5, cq.Vector(x, W/2, ztop-h), cq.Vector(0, 0, 1))
    return s.cut(cq.Workplane().add(cone))

def rillen(s, x0, x1):
    n = int((x1-x0)/GR_P) + 2
    for i in range(n):
        x = x0 + 0.6 + i*GR_P
        if x + GR_W > x1 - 0.4: break
        s = s.cut(box(x, x+GR_W, -1, GR_D))
    return s

def rund(s, xc, zc):
    """Schnappring fuer das Motorkabel, Oeffnung oben 72 % von D, mit Einfuehrtrichter."""
    ri = MOTOR_D/2; ro = ri + 1.5; o = 0.72*MOTOR_D
    s = s.union(cyl(xc, zc, ro)).cut(cyl(xc, zc, ri))
    s = s.cut(box(xc-o/2, xc+o/2, zc, zc+ro+1))
    zt = zc + math.sqrt(ro**2 - (o/2)**2)
    return s.cut(prism([(xc-o/2, zt-0.9), (xc+o/2, zt-0.9), (xc+o/2+0.9, zt+0.2), (xc-o/2-0.9, zt+0.2)]))

# ---------------- A: Schnappclip von oben ----------------
def var_a():
    ri = MOTOR_D/2; ro = ri + 1.5
    w1, s0, s1 = 9.0, 10.6, 10.6 + FLAT_T + 0.25        # Schlitz fuer das hochkant stehende Flachkabel
    w2 = s1 + 1.6
    xc = w2 + 0.6 + ro; x1 = xc + ro
    zb = T + FLAT_W + 0.35; ztop = zb + 1.1
    s = box(0, x1, 0, T).union(box(w1, w2, T-0.1, ztop)).cut(box(s0, s1, T, ztop+1))
    for f, d in ((s0, 1), (s1, -1)):                    # Rastnasen: lange Rampe oben, steile Kante unten
        s = s.union(prism([(f, zb-0.35), (f+d*0.22, zb), (f, ztop-0.1)]))
        s = s.cut(prism([(f-d*0.01, ztop+0.01), (f-d*0.7, ztop+0.01), (f-d*0.01, ztop-0.7)]))   # Einfuehrfase
    s = rund(s, xc, T + ri)
    s = rillen(s, 0, x1)
    return loch(s, 4.5, T), x1

# ---------------- B: Grundteil + Klemmdeckel zum Aufklipsen ----------------
ZL = T + MOTOR_D - 0.3                                    # Deckelunterseite (0,3 mm Klemmung)
BX0, BX1 = -9.4, 9.1                                      # Aussenkanten der Waende
def var_b_grund():
    s = box(BX0, BX1, 0, T)
    s = s.union(box(BX0, -7.8, T-0.1, T+4.0)).union(box(7.5, BX1, T-0.1, T+4.0))
    s = s.cut(cyl(4.0, T + MOTOR_D/2, MOTOR_D/2 + 0.1))                       # Mulde fuers Motorkabel
    for x, d in ((BX0, 1), (BX1, -1)):
        s = s.cut(box(min(x, x+d*0.6), max(x, x+d*0.6), T+1.4, T+2.4))        # Rastkerbe aussen
        s = s.cut(prism([(x-d*0.01, T+4.01), (x+d*0.8, T+4.01), (x-d*0.01, T+3.2)]))  # Fase oben aussen
    s = rillen(s, BX0, BX1)
    return loch(s, 0.0, T)
def var_b_deckel():
    g, t = 0.2, 1.4
    xa0, xa1 = BX0 - g - t, BX1 + g + t
    s = box(xa0, xa1, ZL, ZL + 1.6)
    s = s.union(box(-7.0, -2.0, T + FLAT_T - 0.2, ZL + 0.1))                  # Druckleiste aufs Flachkabel
    for xo, xi, d in ((xa0, BX0 - g, 1), (xa1, BX1 + g, -1)):
        s = s.union(box(min(xo, xi), max(xo, xi), T + 1.4, ZL + 0.1))          # Haken
        # Rastnase: oben waagrecht (haelt), unten angeschraegt (rastet ein)
        s = s.union(prism([(xi, T+2.35), (xi+d*0.75, T+2.35), (xi+d*0.75, T+2.0), (xi, T+1.4)]))
    return s

# ---------------- C: seitlich einschieben, flach ----------------
def var_c():
    ri = MOTOR_D/2; ro = ri + 1.5
    rt = T + FLAT_T + 0.25                                 # Unterkante Dach ueber dem Flachkabel
    zs = rt + 1.4                                          # Hoehe Mittelsteg
    xr = -4.5 - 0.2 - ri; zc = T + ri                      # Motorkabel links, Haken offen nach links unten
    tip = 4.5 + FLAT_W + 0.4                               # Flachkabel rechts unter dem Dach
    x0, x1 = xr - ri - 1.2, tip + 1.0
    s = box(x0, x1, 0, T).union(box(-4.5, 4.5, T-0.1, zs))
    s = s.union(box(4.4, tip, rt, zs))
    s = s.union(prism([(tip, rt+0.01), (tip-1.3, rt+0.01), (tip-0.35, rt-0.3), (tip, rt-0.3)]))   # Rastnase
    s = s.union(arc(xr, zc, ri, ro, -10, 145)).cut(cyl(xr, zc, ri))
    a = math.radians(145)
    s = s.union(cyl(xr + (ri+0.75)*math.cos(a), zc + (ri+0.75)*math.sin(a), 0.75))       # runde Spitze
    s = s.cut(prism([(x0-0.01, T+0.01), (x0+1.0, T+0.01), (x0-0.01, T-1.0)]))            # Einfuehrfase
    s = rillen(s, x0, x1)
    return loch(s, 0.0, zs), (x0, x1)

# ---------------- D: Sattel fuer Kabelbinder (Edelstahl bis 4,8 mm) ----------------
def var_d():
    ri = MOTOR_D/2
    b0 = 9.0; f0 = b0 + 1.2; f1 = f0 + FLAT_W + 0.4; xc = f1 + 1.2 + ri + 0.1; b1 = xc + ri + 1.4
    top = T + 5.0
    s = box(0, b1, 0, T).union(box(b0, b1, T-0.1, top))
    s = s.cut(box(f0, f1, top - 0.6, top + 1))                       # flache Mulde
    s = s.cut(cyl(xc, top - 2.0 + ri + 0.1, ri + 0.1))               # runde Mulde
    s = s.cut(box(b0 - 0.1, b1 + 0.1, T, T + 1.8, W/2 - 2.6, W/2 + 2.6))   # Tunnel fuer den Binder
    for x in (b0, b1):
        s = s.cut(cyl(x, top, 1.0, W/2 - 2.6, W/2 + 2.6))           # Kanten fuer den Binder gerundet
    s = rillen(s, 0, b1)
    return loch(s, 4.5, T), b1

if __name__ == '__main__':
    import sys
    OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'; os.makedirs(OUT, exist_ok=True)
    teile = {}
    for d in (5.0, 6.0, 7.0):
        MOTOR_D = d; ZL = T + MOTOR_D - 0.3
        teile[f'A_schnappclip_D{d:.0f}'] = var_a()[0]
    MOTOR_D = 6.0; ZL = T + MOTOR_D - 0.3
    teile['B_grundteil'] = var_b_grund(); teile['B_deckel'] = var_b_deckel()
    teile['C_seitlich'] = var_c()[0]; teile['D_kabelbinder'] = var_d()[0]
    for n, p in teile.items():
        v = p.val(); bb = v.BoundingBox()
        print(f'{n:22s} {bb.xlen:5.1f} x {bb.ylen:5.1f} x {bb.zlen:5.1f}  valid={v.isValid()} solids={p.solids().size()} vol={v.Volume():.0f}')
        cq.exporters.export(p, f'{OUT}/{n}.stl', tolerance=0.02, angularTolerance=0.1)
    print('Deckel x Grundteil:', round(teile['B_deckel'].intersect(teile['B_grundteil']).val().Volume(), 3))
