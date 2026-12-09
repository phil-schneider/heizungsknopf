# Motoraufsatz fuer den Thermostatknopf v0.4 - parametrisch, CadQuery
# Der Motor passt NICHT ueber den Knopf (nur 40,5 mm bis zum Quertraeger).
# Deshalb: Kappe mit Zahnkranz auf dem Knopf, Ritzel davor, NEMA17 haengt senkrecht VOR der Blende.
# Koordinaten: Knopfachse = z-Achse, z = 0 = Oberseite der weissen Blende,
# -y = vorne (zum Bediener), +x = rechts (Taster Stern/Punkt), -x = links (Zuender).
# Masse: siehe claude/messwerte.md (16.11.2026)
#
# v0.4 (9.12.2026): Kappe zweifarbig mit Stern, Ziffern 1-7 und Strichen (0,6 mm eingelegt), Mechanik unveraendert wie v0.3.
#   Druckteile: motor_kappe_v04_koerper (schwarz) + motor_kappe_v04_zeichen (weiss), ersetzt motor_kappe_zahnkranz.
# 17.11.2026 nachmittags: Toleranzen fuer FDM-Druck (ASA) vergroessert: Flankenspiel 0,30, Kappe +0,1, Wellenbohrung 5,35.
# Aenderungen v0.3 gegenueber v0.2 (Nachpruefung 17.11.2026):
#  - Nocken der Kappe streiften beim Drehen das Ritzel -> Ritzel 1 mm niedriger, Pruefung ueber 360 Grad
#  - Mitnehmer der Kappe fuellen jetzt die Luecken zwischen den Rippen (vorher ca. 10 Grad Spiel)
#  - Halter: zwei Beine vor der Blendenfront mit Stellschrauben (Kippmoment des Motors, Toleranz H1)
#  - mehr Luft zwischen Kappe, Zahnkranz und Rahmen
#  - Ritzel mit runder Bohrung, Gewindestift hoeher (trifft sicher die Abflachung der Welle)
import cadquery as cq, math, os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stl')
os.makedirs(OUT, exist_ok=True)

# ---------------- gemessen am Ofen ----------------
A_KNOB_D = 35.7        # A Knopf-Ø ueber die Rippen (35,6-35,8)
KNOB_D_TOP = 34.0      # Knopf-Ø oben an der Zahlenscheibe
B_KNOB_H = 19.4        # B Knopfhoehe ueber der Blende
C_RIPPEN_N = 16        # C Anzahl Rippen (erhaben), ca. 1,5-1,8 mm breit, ca. 0,7 mm hoch (aus Fotos)
RIPPEN_H = 0.7         # so weit greifen die Mitnehmer zwischen die Rippen
NUT_B = 2.4            # Nutbreite fuer eine Rippe
D_LINKS = 23.4         # D Knopfrand -> Zuender links
E_RECHTS = 11.5        # E Knopfrand -> Taster rechts
F_NACHBAR_H = 27.7     # F Hoehe der Nachbartaster
G_TRAEGER = 40.5       # G Blende -> Unterkante Quertraeger
H1_VORN = 1.0          # H1 Knopfrand -> Vorderkante Blende (aus Foto, +-1 mm)
H2_BLENDE_H = 22.9     # H2 Hoehe der Blende vorne
BLENDE_T = 43.7        # Tiefe der Blende (vorne -> hinten)

# ---------------- Bauteile ----------------
NEMA = 42.3; NEMA_HOLES = 31.0; NEMA_PILOT = 22.0; MOTOR_L = 40.0
SHAFT_D, SHAFT_L, SHAFT_FLAT = 5.0, 24.0, 0.5
INS_D, INS_L = 4.0, 5.7                 # ruthex M3
M3_CLR = 3.4
CLR = 0.3

# ---------------- Verzahnung ----------------
MODUL = 1.5
Z_RAD, Z_RITZEL = 34, 22                # Uebersetzung 1,55 : 1; Zahnkranz aussen Ø 54
FLANKENSPIEL = 0.30                     # 0,15 fuer SLS/MJF; 0,30 fuer FDM (Toleranz +-0,3)
ACHSABSTAND = MODUL * (Z_RAD + Z_RITZEL) / 2      # 42,0 mm
GEAR_Z0, GEAR_Z1 = 6.0, 11.5            # Zahnkranz an der Kappe
PIN_Z0, PIN_Z1 = 5.5, 10.5              # Ritzel endet 1 mm unter den Nocken der Kappe

# ---------------- abgeleitet ----------------
Y_F = -(A_KNOB_D / 2 + H1_VORN)         # Vorderkante der Blende
Y_B = Y_F + BLENDE_T                    # Hinterkante der Blende
Y_MOT = -ACHSABSTAND                    # Motorachse
GRIP = 13.5                             # so tief greift die Kappe ueber den Knopf
CAP_WALL, CAP_TOP_T = 2.5, 2.5
CAP_RI = A_KNOB_D / 2 + 0.35            # FDM: etwas mehr Luft
CAP_RO = CAP_RI + CAP_WALL
Z_SK_BOT = B_KNOB_H - GRIP
Z_CAP_TOP = B_KNOB_H + 0.5 + CAP_TOP_T
BOSS_RO = 24.3                          # Nocken fuer die zwei Gewindestifte
BOSS_Z1 = 20.0
Z_MOTOR = -8.0                          # Motorflansch; Unterkante -48, Druckregler beginnt bei ca. -57
PLATE_T = 4.0
Z_PLATE_TOP = Z_MOTOR + PLATE_T
HUB_R = 9.5
FRAME_T = 4.0                           # Rahmen auf der Blende
FRAME_W = 27.5                          # halbe Breite (Taster rechts beginnt bei 29,35)
WALL_GAP = 1.5                          # Luft Wand <-> Blendenfront (nimmt H1 von 0 bis 2,5 mm auf)
WALL_T = 2.5
Y_WI = Y_F - WALL_GAP                   # Innenseite der vorderen Wand
Y_WO = Y_WI - WALL_T
LEG_X0, LEG_X1 = 22.0, 33.0             # Beine links/rechts neben dem Motor
LEG_T = 6.5
LEG_Z = -20.0                           # Beine reichen 20 mm an der Blendenfront hinunter (Blende 22,9)
STELL_X, STELL_Z = 27.5, -15.0          # Stellschrauben M3 druecken gegen die Blendenfront

def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0).translate(
        ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))

def cyl(x, y, z0, z1, d):
    return cq.Workplane('XY').workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)

def ycyl(x, z, y0, y1, d):
    """Zylinder entlang y von y0 bis y1."""
    return cq.Workplane('XZ').workplane(offset=-y0).center(x, z).circle(d / 2).extrude(-(y1 - y0))

def xcyl(y, z, x0, x1, d):
    """Zylinder entlang x von x0 bis x1."""
    return cq.Workplane('YZ').workplane(offset=x0).center(y, z).circle(d / 2).extrude(x1 - x0)

def zahnrad_2d(m, z, phase=0.0, spiel=FLANKENSPIEL, n=7):
    """Evolventen-Stirnrad als Punktliste (Eingriffswinkel 20 Grad)."""
    al = math.radians(20); inv = lambda a: math.tan(a) - a
    rp = m * z / 2; rb = rp * math.cos(al); ra = rp + m; rf = rp - 1.25 * m
    s = math.pi * m / 2 - spiel
    def psi(r):
        r = max(r, rb)
        return s / (2 * rp) + inv(al) - inv(math.acos(rb / r))
    rs = [rf + (ra - rf) * i / n for i in range(n + 1)]
    pts = []
    for i in range(z):
        th = phase + 2 * math.pi * i / z
        pts.append((rf * math.cos(th - math.pi / z), rf * math.sin(th - math.pi / z)))
        for r in rs:
            pts.append((r * math.cos(th - psi(r)), r * math.sin(th - psi(r))))
        for r in reversed(rs):
            pts.append((r * math.cos(th + psi(r)), r * math.sin(th + psi(r))))
    return pts

def zahnrad(m, z, z0, z1, phase=0.0, x=0, y=0):
    return (cq.Workplane('XY').workplane(offset=z0).polyline(zahnrad_2d(m, z, phase)).close()
            .extrude(z1 - z0).translate((x, y, 0)))

# ======================= Kappe mit Zahnkranz =======================
def kappe():
    k = cyl(0, 0, Z_SK_BOT, Z_CAP_TOP, 2 * CAP_RO)
    k = k.union(zahnrad(MODUL, Z_RAD, GEAR_Z0, GEAR_Z1, phase=-math.pi / 2))
    zc = (GEAR_Z1 + BOSS_Z1) / 2
    for sx in (-1, 1):                                       # Nocken fuer Gewindestifte (links/rechts)
        k = k.union(box(min(sx * (CAP_RI + 1), sx * BOSS_RO), max(sx * (CAP_RI + 1), sx * BOSS_RO),
                        -4.2, 4.2, GEAR_Z1, BOSS_Z1))
    k = k.cut(cyl(0, 0, Z_SK_BOT - 1, Z_CAP_TOP - CAP_TOP_T, 2 * CAP_RI))
    k = k.cut(cyl(0, 0, 0, 100, 8.0))                        # Sichtloch oben
    # Mitnehmer: Ring mit 16 Nuten, in denen die Rippen des Knopfs laufen
    ring = cyl(0, 0, Z_SK_BOT + 1.5, 16.0, 2 * (CAP_RI + 0.3)).cut(
        cyl(0, 0, 0, 30, 2 * (CAP_RI - RIPPEN_H)))
    for i in range(C_RIPPEN_N):
        ring = ring.cut(box(15, 20, -NUT_B / 2, NUT_B / 2, 0, 30).rotate(
            (0, 0, 0), (0, 0, 1), i * 360.0 / C_RIPPEN_N))
    k = k.union(ring)
    for sx in (-1, 1):                                       # Gewindeeinsatz + Durchgang fuer den Stift
        xa, xb = sorted((sx * BOSS_RO + sx * 0.1, sx * (BOSS_RO - INS_L - 0.1)))
        k = k.cut(xcyl(0, zc, xa, xb, INS_D))
        xa, xb = sorted((sx * BOSS_RO, sx * (CAP_RI - RIPPEN_H - 0.5)))
        k = k.cut(xcyl(0, zc, xa, xb, 3.2))
    return k

# ======================= Zeichen auf der Kappe (v0.4, zweifarbig) =======================
# Winkel vom Knopf abgemessen (Foto 9.12.2026, Knopf von oben): 30,8 Grad pro Stufe, Stern 105,6 Grad vor der 1,
# die 1 sitzt 5,7 Grad neben einer Rippe. Winkel ab Nocken +x, gegen den Uhrzeigersinn von oben gesehen.
# Die Zahlen steigen im Uhrzeigersinn. Oberkante jedes Zeichens zeigt zur Mitte (vorne aufrecht lesbar).
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'   # auf anderen Rechnern anpassen
STUFE1_GRAD = 28.2        # Zahl 1 (5,7 + 22,5: gleiche Steckposition wie die alte Kappe mit den Papierzetteln)
STUFE_GRAD = -30.8        # pro Stufe
STERN_GRAD = STUFE1_GRAD + 105.6
ZIFFERN = (1, 2, 3, 4, 5, 6, 7)
ZIFFER_H, ZIFFER_R = 6.0, 14.6          # Hoehe der Ziffer (radial), Mitte ab Knopfachse
STERN_D, STERN_R = 6.6, 14.2            # Stern Spitze zu Spitze
STRICH_R0, STRICH_R1, STRICH_B = 18.4, 20.2, 1.2   # Strich je Position am Rand der Oberseite
INLAY_T = 0.6                           # buendig eingelegt, 3 Lagen bei 0,2 mm

def winkel(s):
    return STUFE1_GRAD + (s - 1) * STUFE_GRAD

def ziffer(s):
    t = cq.Workplane('XY').text(str(s), 10, INLAY_T, fontPath=FONT, halign='center', valign='center')
    bb = t.val().BoundingBox()
    f = ZIFFER_H / bb.ylen
    sol = t.val().translate(cq.Vector(-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, 0))
    sol = sol.transformGeometry(cq.Matrix([[f, 0, 0, 0], [0, f, 0, 0], [0, 0, 1, 0]]))
    a = winkel(s)
    sol = sol.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), a + 90)
    sol = sol.translate(cq.Vector(ZIFFER_R * math.cos(math.radians(a)), ZIFFER_R * math.sin(math.radians(a)),
                                  Z_CAP_TOP - INLAY_T))
    return cq.Workplane('XY').add(sol)

def stern():
    """8-zackiger Stern wie auf dem Knopf: 4 lange und 4 kurze Spitzen."""
    a0 = math.radians(STERN_GRAD); pts = []
    for i in range(16):
        r = (STERN_D / 2 if i % 4 == 0 else STERN_D / 2 * 0.6) if i % 2 == 0 else STERN_D / 2 * 0.3
        t = a0 + i * math.pi / 8
        pts.append((STERN_R * math.cos(a0) + r * math.cos(t), STERN_R * math.sin(a0) + r * math.sin(t)))
    return cq.Workplane('XY').workplane(offset=Z_CAP_TOP - INLAY_T).polyline(pts).close().extrude(INLAY_T)

def kappe_zeichen():
    e = stern()
    for s in ZIFFERN:
        e = e.union(ziffer(s))
    for a in [winkel(s) for s in ZIFFERN] + [STERN_GRAD]:
        st = box(STRICH_R0, STRICH_R1, -STRICH_B / 2, STRICH_B / 2, Z_CAP_TOP - INLAY_T, Z_CAP_TOP)
        e = e.union(st.rotate((0, 0, 0), (0, 0, 1), a))
    return e

# ======================= Ritzel =======================
def ritzel():
    r = zahnrad(MODUL, Z_RITZEL, PIN_Z0, PIN_Z1, phase=math.pi / 2 + math.pi / Z_RITZEL, y=Y_MOT)
    z0 = Z_PLATE_TOP + 0.7
    r = r.union(cyl(0, Y_MOT, z0, PIN_Z0 + 0.1, 2 * HUB_R))
    # Runde Bohrung: die Laenge der Abflachung an der Motorwelle ist nicht bekannt (15 oder 20 mm),
    # eine D-Bohrung ueber die ganze Nabe koennte unten auf dem runden Wellenteil klemmen.
    r = r.cut(cyl(0, Y_MOT, z0 - 1, PIN_Z1 + 1, SHAFT_D + 0.35))   # FDM: Loecher werden kleiner
    zc = 3.0                                                 # Gewindestift von vorne auf die Abflachung der Welle
    yf = Y_MOT - HUB_R
    r = r.cut(ycyl(0, zc, yf - 0.1, yf + INS_L + 0.2, INS_D))
    r = r.cut(ycyl(0, zc, yf, Y_MOT - 1.5, 3.2))
    return r

# ======================= Halter (liegt auf der Blende, Motor haengt davor) =======================
def halter():
    h = box(-FRAME_W, FRAME_W, Y_WO, Y_B - 1.0, 0, FRAME_T)   # Rahmen liegt auf der Blende
    h = h.union(box(-FRAME_W, FRAME_W, Y_WO, Y_WI, -0.1, FRAME_T))
    h = h.union(box(-LEG_X1, LEG_X1, Y_WO, Y_WI, Z_MOTOR, 0.0))          # Wand vor der Blendenfront
    for sx in (-1, 1):                                        # Beine neben dem Motor
        xa, xb = sorted((sx * LEG_X0, sx * LEG_X1))
        h = h.union(box(xa, xb, Y_WI - LEG_T, Y_WI, LEG_Z, Z_MOTOR + 0.1))
    h = h.cut(cyl(0, 0, -1, 10, A_KNOB_D + 1.1))              # Loch fuer den Knopf (haelt den Halter in Position)
    h = h.cut(box(-FRAME_W - 1, -(A_KNOB_D / 2 + 0.5), Y_F + 5, Y_B - 8, -1, 1.5))   # frei ueber dem weissen Stopfen links
    # Motorplatte vor der Blende
    pw = 25.5
    p = box(-pw, pw, Y_MOT - 23.5, Y_WI, Z_MOTOR, Z_PLATE_TOP).edges('|Z and <Y').fillet(4.0)
    h = h.union(p)
    for sx in (-1, 1):                                        # Stuetzrippen
        g = (cq.Workplane('YZ').workplane(offset=sx * 23.5 - 2.0)
             .polyline([(Y_WO, Z_PLATE_TOP - 0.1), (Y_WO, FRAME_T), (Y_MOT - 12, Z_PLATE_TOP - 0.1)]).close().extrude(4.0))
        h = h.union(g)
    h = h.cut(cyl(0, Y_MOT, Z_MOTOR - 1, Z_PLATE_TOP + 1, NEMA_PILOT + 0.6))
    for sx in (-1, 1):
        for sy in (-1, 1):
            h = h.cut(cyl(sx * NEMA_HOLES / 2, Y_MOT + sy * NEMA_HOLES / 2, Z_MOTOR - 1, Z_PLATE_TOP + 1, M3_CLR))
    for sx in (-1, 1):                                        # Stellschrauben: Einsatz von vorne
        yf = Y_WI - LEG_T
        h = h.cut(ycyl(sx * STELL_X, STELL_Z, yf - 0.1, yf + INS_L + 0.2, INS_D))
        h = h.cut(ycyl(sx * STELL_X, STELL_Z, yf, Y_WI + 0.1, 3.3))
    return h

# ======================= Umgebung (nur fuer Pruefung und Vorschau) =======================
def umgebung():
    xr = A_KNOB_D / 2 + E_RECHTS; xl = -(A_KNOB_D / 2 + D_LINKS)
    return {
        'blende': box(-62, 62, Y_F, Y_B, -H2_BLENDE_H, 0),
        'knopf': cyl(0, 0, 0, B_KNOB_H, A_KNOB_D - 2 * RIPPEN_H - 0.3),      # Knopf ohne Rippen
        'taster_r': box(xr, xr + 24, Y_F + 3, Y_B - 3, 0, F_NACHBAR_H),
        'zuender_l': box(xl - 22, xl, Y_F + 6, Y_B - 6, 0, F_NACHBAR_H),
        'motor': box(-NEMA / 2, NEMA / 2, Y_MOT - NEMA / 2, Y_MOT + NEMA / 2, Z_MOTOR - MOTOR_L, Z_MOTOR)
                 .union(cyl(0, Y_MOT, Z_MOTOR, Z_MOTOR + 2.0, NEMA_PILOT)),
        'welle': cyl(0, Y_MOT, Z_MOTOR, Z_MOTOR + SHAFT_L, SHAFT_D),
        'traeger': box(-80, 80, Y_F, Y_B + 10, G_TRAEGER, G_TRAEGER + 25),
        # Druckregler (Zylinder mit orangem Deckel) links unter dem Knopf, etwa buendig mit der Blendenfront
        'druckregler': cyl(-20, Y_F + 8, -95, -57, 16),
    }

def vol(a, b):
    try:
        return a.intersect(b).val().Volume()
    except Exception:
        return 0.0

if __name__ == '__main__':
    parts = {'motor_kappe_zahnkranz': kappe(), 'motor_ritzel': ritzel(), 'motor_halter': halter()}
    for n, p in parts.items():
        cq.exporters.export(p, os.path.join(OUT, n + '.stl'), tolerance=0.03, angularTolerance=0.15)
        bb = p.val().BoundingBox()
        print(f'{n:22s} {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:6.1f}  valid={p.val().isValid()} solids={p.solids().size()} vol={p.val().Volume()/1000:.1f} cm3')
    # v0.4: Kappe zweifarbig = Koerper (schwarz) + Zeichen (weiss), gleiche Koordinaten -> in Bambu Studio als ein Objekt laden
    Z = kappe_zeichen().intersect(parts['motor_kappe_zahnkranz'])
    KK = parts['motor_kappe_zahnkranz'].cut(Z)
    for n, p in (('motor_kappe_v04_koerper', KK), ('motor_kappe_v04_zeichen', Z)):
        cq.exporters.export(p, os.path.join(OUT, n + '.stl'), tolerance=0.02, angularTolerance=0.1)
    print(f'Kappe v0.4: Koerper {KK.val().Volume()/1000:.2f} + Zeichen {Z.val().Volume()/1000:.3f} = '
          f'{(KK.val().Volume() + Z.val().Volume())/1000:.2f} cm3 (Kappe {parts["motor_kappe_zahnkranz"].val().Volume()/1000:.2f}),'
          f' Zeichen {len(Z.solids().vals())} Teile, valid={KK.val().isValid() and Z.val().isValid()}')
    env = umgebung()
    for n, e in env.items():
        cq.exporters.export(e, os.path.join(OUT, 'env_' + n + '.stl'), tolerance=0.05)
    K, R, H = parts['motor_kappe_zahnkranz'], parts['motor_ritzel'], parts['motor_halter']
    print('--- 1) Ruhelage: Schnittvolumen in mm3 (soll 0 sein) ---')
    names = list(parts); bad = 0
    for i in range(3):
        for j in range(i + 1, 3):
            v = vol(parts[names[i]], parts[names[j]]); bad += v > 0.01
            print(f'  {names[i]} x {names[j]}: {v:.2f}')
        for n, e in env.items():
            v = vol(parts[names[i]], e); bad += v > 0.01
            if v > 0.01: print(f'  !! {names[i]} x {n}: {v:.2f}')
    print('--- 2) Kappe ueber 360 Grad gegen Halter, Ritzel (oberhalb Zahnkranz), Welle, Taster, Traeger ---')
    ohne_zahn = K.cut(cyl(0, 0, GEAR_Z0 - 0.5, GEAR_Z1 + 0.01, 80).cut(cyl(0, 0, 0, 30, 2 * CAP_RO)))
    hind = [('halter', H), ('ritzel', R)] + [(n, env[n]) for n in ('welle', 'taster_r', 'zuender_l', 'traeger', 'blende')]
    worst = {}
    for a in range(0, 360, 5):
        kr = ohne_zahn.rotate((0, 0, 0), (0, 0, 1), a)
        for n, o in hind:
            v = vol(kr, o)
            if v > worst.get(n, (0, 0))[0]: worst[n] = (v, a)
    print('  groesste Schnittvolumen:', {n: (round(v, 2), a) for n, (v, a) in worst.items()} or 'keine')
    bad += len(worst)
    print('--- 3) Zahneingriff: Kappe und Ritzel gemeinsam gedreht ueber eine Zahnteilung ---')
    vmax = 0
    for i in range(0, 22):
        a = i * 0.5
        kr = K.rotate((0, 0, 0), (0, 0, 1), a)
        rr = R.rotate((0, Y_MOT, 0), (0, Y_MOT, 1), -a * Z_RAD / Z_RITZEL)
        vmax = max(vmax, vol(kr, rr))
    print(f'  groesstes Schnittvolumen Zahnkranz x Ritzel: {vmax:.3f} mm3'); bad += vmax > 0.01
    print('--- Masse ---')
    print('Achsabstand', ACHSABSTAND, '| Blende y', Y_F, Y_B, '| Kappe z', round(Z_SK_BOT, 1), Z_CAP_TOP,
          '| Abziehen: Oberkante', Z_CAP_TOP + GRIP, '<', G_TRAEGER, '| Motor z', Z_MOTOR - MOTOR_L, Z_MOTOR)
    print('Luft: Zahnkranz-Taster rechts', round(A_KNOB_D / 2 + E_RECHTS - MODUL * (Z_RAD + 2) / 2, 2),
          '| Nocken-Taster rechts', round(A_KNOB_D / 2 + E_RECHTS - math.hypot(BOSS_RO, 4.2), 2),
          '| Rahmen-Zahnkranz', GEAR_Z0 - FRAME_T, '| Rahmen-Ritzel', PIN_Z0 - FRAME_T,
          '| Ritzel-Nocken', GEAR_Z1 - PIN_Z1)
    print('ERGEBNIS:', 'OK, keine Ueberschneidung' if not bad else f'{bad} PROBLEME')
