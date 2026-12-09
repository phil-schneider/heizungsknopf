# Motoraufsatz v0.4b: Magnet + AS5600, damit Drehen von Hand erkannt wird.
# 09.12.2026: Variante B gewaehlt (Magnet auf der Motorwelle). Variante A (Sensor ueber der Kappe) verworfen,
#   weil die Kappe zugaenglich bleiben muss; der Code dafuer bleibt nur zum Vergleich.
# Druckteile B: motor_v04b_magnethuelse, motor_v04b_sensorhalter (ASA, Ausrichtung wie eingebaut,
#   Sensorhalter mit Baumstuetzen unter Arm und Platinenaufnahme).
# Baut auf motoraufsatz.py (v0.3) auf, gleiche Koordinaten:
#   Knopfachse = z, z = 0 = Oberseite Blende, -y = vorne, +x = rechts.
# Zwei Varianten:
#   A) Magnet oben in der Kappe, Sensor auf einem abschraubbaren Buegel ueber dem Knopf
#      (absolute Knopfstellung, misst hinter dem Getriebespiel; Halter bekommt zwei Tuerme)
#   B) Magnet auf dem oberen Wellenende des Motors, Sensorhalter unter den vorderen Motorschrauben
#      (Halter und Kappe bleiben wie v0.3; Motor dreht 1,27 Umdrehungen -> Umdrehungen mitzaehlen)
# Magnet: Ø6 x 2,5 mm, diametral magnetisiert (liegt den meisten AS5600-Modulen bei).
# AS5600-Modul: weisses Standardmodul 23 x 23 x 1,6 mm (Haendlerangabe), 4 Eckloecher Ø3,7, Chip mittig.
#   Bauteilseite zeigt nach unten zum Magneten; Kabel von oben an die Loetaugen loeten.
import cadquery as cq, math, os
from motoraufsatz import *

MAG_D, MAG_H = 6.0, 2.5
MAG_POCKET_D = 6.3
PCB_W, PCB_T = 23.0, 1.6          # Haendlerangabe, bei Lieferung nachmessen
CHIP_H = 1.5                      # SOIC-8 ueber der Platine
GAP = 1.5                         # Luft Magnet -> Chip (AS5600: 0,5 ... 3 mm)
CORNER = 4.0                      # Auflage nur in den Ecken (dort sind die Befestigungsloecher, keine Bauteile)
RIM = 1.6                         # Rand um die Platine
POCKET_CLR = 0.25

def sensor_pcb(cx, cy, z_bot):
    """Platine + Chip (nur Darstellung)."""
    p = box(cx - PCB_W / 2, cx + PCB_W / 2, cy - PCB_W / 2, cy + PCB_W / 2, z_bot, z_bot + PCB_T)
    chip = box(cx - 2.5, cx + 2.5, cy - 3.1, cy + 3.1, z_bot - CHIP_H, z_bot)
    return p, chip

def pcb_tray(cx, cy, z_bot):
    """Aufnahme fuer die Platine: Auflage nur in den vier Ecken, sonst offen (Chip, Bauteile, Loetstellen)."""
    a = PCB_W / 2 + POCKET_CLR + RIM
    t = box(cx - a, cx + a, cy - a, cy + a, z_bot - 2.0, z_bot + PCB_T + 0.6)
    i = PCB_W / 2 + POCKET_CLR
    t = t.cut(box(cx - i, cx + i, cy - i, cy + i, z_bot, z_bot + 10))           # Tasche fuer die Platine
    o = PCB_W / 2 - CORNER
    t = t.cut(box(cx - o, cx + o, cy - i, cy + i, z_bot - 5, z_bot + 1))         # Fenster: Kreuz bis auf
    t = t.cut(box(cx - i, cx + i, cy - o, cy + o, z_bot - 5, z_bot + 1))         #   die vier Eckauflagen
    return t

# ======================= Variante A: Magnet in der Kappe =======================
MAG_A_TOP = Z_CAP_TOP + 1.0                  # Magnet bis 1 mm ueber die Kappe (Sockel Ø12)
Z_PCB_A = MAG_A_TOP + GAP + CHIP_H           # Unterseite Platine
Z_BRIDGE = Z_PCB_A - 2.0                     # Unterseite Buegel
TOWER_XY = (25.5, -21.6)
TOWER_D = 8.0

def kappe_magnet():
    k = kappe()
    k = k.union(cyl(0, 0, Z_CAP_TOP - CAP_TOP_T, Z_CAP_TOP, 8.4))        # Sichtloch zu
    k = k.union(cyl(0, 0, Z_CAP_TOP - 0.1, MAG_A_TOP, 12.0))             # Sockel
    k = k.cut(cyl(0, 0, MAG_A_TOP - MAG_H, MAG_A_TOP + 1, MAG_POCKET_D))  # Magnettasche (Boden 1 mm)
    return k

def magnet_a():
    return cyl(0, 0, MAG_A_TOP - MAG_H, MAG_A_TOP, MAG_D)

def halter_tuerme():
    h = halter()
    tx, ty = TOWER_XY
    for sx in (-1, 1):
        t = cyl(sx * tx, ty, Z_MOTOR, Z_BRIDGE, TOWER_D)
        t = t.cut(box(-100, 100, Y_WI, 100, -50, 0.0))                  # Luft vor der Blendenfront bleibt
        h = h.union(t)
        h = h.cut(cyl(sx * tx, ty, Z_BRIDGE - INS_L - 0.3, Z_BRIDGE + 1, INS_D))   # ruthex von oben
    return h

def buegel():
    tx, ty = TOWER_XY
    b = pcb_tray(0, 0, Z_PCB_A)
    zt = Z_BRIDGE + 3.0
    for sx in (-1, 1):
        L = math.hypot(tx, ty); ang = math.degrees(math.atan2(ty, sx * tx))
        arm = (cq.Workplane('XY').workplane(offset=Z_BRIDGE).center(L / 2, 0).rect(L, 8.0).extrude(3.0)
               .rotate((0, 0, 0), (0, 0, 1), ang))
        b = b.union(arm).union(cyl(sx * tx, ty, Z_BRIDGE, zt, 9.0))
    i = PCB_W / 2 + POCKET_CLR
    b = b.cut(box(-i, i, -i, i, Z_PCB_A, Z_PCB_A + 10))              # Arme nicht in die Platinentasche
    o = PCB_W / 2 - CORNER
    b = b.cut(box(-o, o, -i, i, Z_PCB_A - 5, Z_PCB_A + 1)).cut(box(-i, i, -o, o, Z_PCB_A - 5, Z_PCB_A + 1))
    for sx in (-1, 1):
        b = b.cut(cyl(sx * tx, ty, Z_BRIDGE - 1, zt + 1, M3_CLR))
    return b

# ======================= Variante B: Magnet auf der Motorwelle =======================
Z_SHAFT_TOP = Z_MOTOR + SHAFT_L                # 16,0
SLEEVE_Z0 = PIN_Z1 + 0.5                       # 11,0
MAG_B_TOP = Z_SHAFT_TOP + 0.5 + MAG_H          # 1 mm... 0,5 mm Kunststoff ueber dem Wellenende
Z_PCB_B = MAG_B_TOP + GAP + CHIP_H
POST_Y0, POST_Y1 = Y_MOT - 23.5, Y_MOT - 19.5  # vor dem Ritzel (Zahnkopf bis y = -60)

SLEEVE_BORE = SHAFT_D + 0.15                  # FDM: Loecher werden etwas kleiner -> straff
def wellen_magnethalter():
    s = cyl(0, Y_MOT, SLEEVE_Z0, MAG_B_TOP, 11.0)
    bore = cyl(0, Y_MOT, SLEEVE_Z0 - 1, Z_SHAFT_TOP, SLEEVE_BORE)
    # D-Bohrung passend zur Abflachung der Welle (0,5 mm): Huelse kann nicht verdrehen
    flat = SHAFT_D / 2 - SHAFT_FLAT + 0.1
    bore = bore.cut(box(flat, 10, Y_MOT - 10, Y_MOT + 10, SLEEVE_Z0 - 2, Z_SHAFT_TOP + 1))
    s = s.cut(bore)
    s = s.cut(cyl(0, Y_MOT, MAG_B_TOP - MAG_H, MAG_B_TOP + 1, MAG_POCKET_D))   # Magnet einkleben
    return s

def magnet_b():
    return cyl(0, Y_MOT, MAG_B_TOP - MAG_H, MAG_B_TOP, MAG_D)

def sensorhalter_welle():
    zb = Z_PLATE_TOP                                         # liegt auf der Motorplatte
    BASE_T = 2.0                                             # mit M3 x 10 bleiben 4 mm Gewinde im Motor (wie M3 x 8 bisher)
    base = box(-21, 21, Y_MOT - 23.5, Y_MOT - 12.0, zb, zb + BASE_T)
    base = base.cut(cyl(0, Y_MOT, zb - 1, zb + 5, 2 * HUB_R + 2.0))
    for sx in (-1, 1):                                       # vordere Motorschrauben (M3 x 10 statt x 8)
        base = base.cut(cyl(sx * NEMA_HOLES / 2, Y_MOT - NEMA_HOLES / 2, zb - 1, zb + 5, M3_CLR))
    PW = 9.0                                                  # halbe Pfostenbreite (Schraubenkoepfe ab x = 12,75)
    post = box(-PW, PW, POST_Y0, POST_Y1, zb + BASE_T - 0.1, Z_PCB_B - 1.9)
    tray = pcb_tray(0, Y_MOT, Z_PCB_B)
    a = PCB_W / 2 + POCKET_CLR + RIM
    arm = box(-PW, PW, POST_Y0, Y_MOT - a + 0.1, Z_PCB_B - 2.0, Z_PCB_B)
    za = Z_PCB_B - 2.0                                        # Knotenblech unter dem Arm (45 Grad)
    gus = (cq.Workplane('YZ').workplane(offset=-PW)
           .polyline([(POST_Y1 - 0.1, za - 6.0), (POST_Y1 - 0.1, za + 0.1), (POST_Y1 + 6.0, za + 0.1)]).close()
           .extrude(2 * PW))
    return base.union(post).union(arm).union(gus).union(tray)

# ======================= Pruefung + Export =======================
if __name__ == '__main__':
    env = umgebung()
    A = {'a_kappe_magnet': kappe_magnet(), 'a_halter_tuerme': halter_tuerme(), 'a_buegel': buegel(),
         'ritzel': ritzel(), 'a_magnet': magnet_a()}
    pa, ca = sensor_pcb(0, 0, Z_PCB_A); A['a_as5600'] = pa; A['a_chip'] = ca
    B = {'b_kappe': kappe(), 'b_halter': halter(), 'ritzel': ritzel(), 'b_magnethalter': wellen_magnethalter(),
         'b_magnet': magnet_b(), 'b_sensorhalter': sensorhalter_welle()}
    pb, cb = sensor_pcb(0, Y_MOT, Z_PCB_B); B['b_as5600'] = pb; B['b_chip'] = cb
    for d in (A, B):
        for n, p in d.items():
            cq.exporters.export(p, os.path.join(OUT, n + '.stl'), tolerance=0.03, angularTolerance=0.15)
    for n, e in env.items():
        cq.exporters.export(e, os.path.join(OUT, 'env_' + n + '.stl'), tolerance=0.05)
    # Druckdateien Variante B: Ausrichtung wie eingebaut, Unterseite auf z = 0, Mitte auf x = y = 0
    DRUCK = os.path.join(OUT, 'druck_v04b'); os.makedirs(DRUCK, exist_ok=True)
    for n, p in (('motor_v04b_magnethuelse', B['b_magnethalter']), ('motor_v04b_sensorhalter', B['b_sensorhalter'])):
        bb = p.val().BoundingBox()
        q = p.translate((-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))
        cq.exporters.export(q, os.path.join(DRUCK, n + '.stl'), tolerance=0.01, angularTolerance=0.1)
        print(f'{n:26s} {bb.xlen:5.1f} x {bb.ylen:5.1f} x {bb.zlen:5.1f} mm  valid={p.val().isValid()} '
              f'solids={p.solids().size()} vol={p.val().Volume()/1000:.2f} cm3')
    bad = 0
    def chk(name, a, b):
        global bad
        v = vol(a, b)
        if v > 0.01:
            bad += 1; print(f'  !! {name}: {v:.2f} mm3')
    print('--- Variante A ---')
    stat_a = {'halter': A['a_halter_tuerme'], 'buegel': A['a_buegel'], 'pcb': pa, 'chip': ca}
    for n, o in stat_a.items():
        for e in ('blende', 'taster_r', 'zuender_l', 'traeger', 'motor', 'welle'):
            chk(f'{n} x {e}', o, env[e])
    chk('halter x buegel', A['a_halter_tuerme'], A['a_buegel'])
    chk('buegel x pcb', A['a_buegel'], pa); chk('buegel x chip', A['a_buegel'], ca)
    chk('kappe x magnet', A['a_kappe_magnet'], A['a_magnet'])
    rot = A['a_kappe_magnet'].cut(cyl(0, 0, GEAR_Z0 - 0.5, GEAR_Z1 + 0.01, 80).cut(cyl(0, 0, 0, 30, 2 * CAP_RO)))
    worst = 0
    for a in range(0, 360, 10):
        kr = rot.rotate((0, 0, 0), (0, 0, 1), a)
        for n, o in (('halter', A['a_halter_tuerme']), ('buegel', A['a_buegel']), ('chip', ca), ('ritzel', A['ritzel'])):
            v = vol(kr, o); worst = max(worst, v)
            if v > 0.01: print(f'  !! Kappe {a} Grad x {n}: {v:.2f}')
    bad += worst > 0.01
    print(f'  Magnet oben z={MAG_A_TOP:.1f}, Chip z={Z_PCB_A - CHIP_H:.1f} (Luft {GAP}), Platine oben z={Z_PCB_A + PCB_T:.1f}, '
          f'Buegel z={Z_BRIDGE:.1f}..{Z_PCB_A + PCB_T + 0.6:.1f}, Traeger {G_TRAEGER}')
    print('--- Variante B ---')
    sh = B['b_sensorhalter']
    for e in ('blende', 'taster_r', 'zuender_l', 'traeger', 'motor', 'welle'):
        chk(f'sensorhalter x {e}', sh, env[e])
    chk('sensorhalter x halter', sh, B['b_halter']); chk('sensorhalter x pcb', sh, pb)
    welle_d = env['welle'].cut(box(SHAFT_D / 2 - SHAFT_FLAT, 10, Y_MOT - 10, Y_MOT + 10, 0, 30))   # Welle mit Abflachung
    chk('magnethalter x welle', B['b_magnethalter'], welle_d); chk('magnethalter x ritzel', B['b_magnethalter'], B['ritzel'])
    chk('magnethalter x magnet', B['b_magnethalter'], B['b_magnet'])
    rot_k = B['b_kappe'].cut(cyl(0, 0, GEAR_Z0 - 0.5, GEAR_Z1 + 0.01, 80).cut(cyl(0, 0, 0, 30, 2 * CAP_RO)))
    for a in range(0, 360, 10):
        kr = rot_k.rotate((0, 0, 0), (0, 0, 1), a)
        chk(f'Kappe {a} Grad x sensorhalter', kr, sh)
        rr = B['ritzel'].union(B['b_magnethalter']).rotate((0, Y_MOT, 0), (0, Y_MOT, 1), a)
        chk(f'Ritzel {a} Grad x sensorhalter', rr, sh); chk(f'Ritzel {a} Grad x chip', rr, cb)
    print(f'  Wellenende z={Z_SHAFT_TOP}, Magnet oben z={MAG_B_TOP:.1f}, Chip z={Z_PCB_B - CHIP_H:.1f}')
    print('ERGEBNIS:', 'OK, keine Ueberschneidung' if not bad else f'{bad} PROBLEME')
