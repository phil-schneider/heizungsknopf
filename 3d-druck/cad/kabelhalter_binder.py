# Kabelhalter mit Kabelbinder (ohne Kleben, ohne Loch, glatte Unterseite) - 4 Varianten, CadQuery, Stand 20.12.2026
# Koordinaten wie kabelhalter.py: x quer zu den Kabeln, y = Kabelrichtung, z = 0 Unterseite.
# Unterseite: 90-Grad-V-Nut (oeffnung 10 mm, 5 mm tief) - sitzt auf Rundstab/Rohr ca. 5-30 mm und auf glatten Flaechen.
# Binder: Tunnel 5,2 x 1,8 mm, fuer Kabelbinder bis 4,8 mm (Nylon) bzw. 4,6 mm (Edelstahl).
import cadquery as cq, math, os
FLAT_W, FLAT_T = 5.6, 1.5
MOTOR_D = 6.0
TB, TH = 5.2, 1.8              # Binder-Tunnel Breite x Hoehe
VW, VD = 10.0, 5.0             # V-Nut Oeffnung, Tiefe
ZT = VD + 0.8                  # Unterkante Befestigungs-Tunnel

def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane('XY').box(x1-x0, y1-y0, z1-z0).translate(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2))
def prism_y(pts, y0, y1):       # Profil (x,z), laengs y
    return cq.Workplane('XZ', origin=(0, y0, 0)).polyline(pts).close().extrude(-(y1-y0))
def prism_x(pts, x0, x1):       # Profil (y,z), laengs x
    return cq.Workplane('YZ', origin=(x0, 0, 0)).polyline(pts).close().extrude(x1-x0)
def cyl_y(xc, zc, r, y0, y1):
    return cq.Workplane('XZ', origin=(0, y0, 0)).center(xc, zc).circle(r).extrude(-(y1-y0))

def vnut_y(s, y0, y1, xc=0):    # V-Nut laengs y
    return s.cut(prism_y([(xc-VW/2, -0.01), (xc+VW/2, -0.01), (xc, VD)], y0-1, y1+1))
def fasen_y(s, x0, x1, z0, z1, y0, y1, f=1.0):   # 45-Grad-Fasen an den 4 Laengskanten (Binder liegt weich an)
    for (x, dx) in ((x0, 1), (x1, -1)):
        for (z, dz) in ((z0, 1), (z1, -1)):
            s = s.cut(prism_y([(x-dx*0.01, z-dz*0.01), (x+dx*f, z-dz*0.01), (x-dx*0.01, z+dz*f)], y0-1, y1+1))
    return s
def sattel(s, xa, ztop, y0, y1):
    """Oben: flache Mulde fuers Netzwerkkabel (6,0 x 0,6) und runde Mulde fuers Motorkabel (Ø D+0,2, 2 mm tief)."""
    ri = MOTOR_D/2 + 0.1
    s = s.cut(box(xa+1.0, xa+1.0+FLAT_W+0.4, y0-1, y1+1, ztop-0.6, ztop+5))
    xc = xa + 1.0 + FLAT_W + 0.4 + 1.2 + ri
    return s.cut(cyl_y(xc, ztop - 2.0 + ri, ri, y0-1, y1+1)), xc

def tunnel_x(s, x0, x1, yc, z0):
    return s.cut(box(x0-1, x1+1, yc-TB/2, yc+TB/2, z0, z0+TH))

# ---------- E: laengs, zwei Binder (Kabel laufen parallel zum Stab) ----------
def var_e():
    W = 24.0; x0, x1 = -8.0, 8.0; top = ZT + TH + 1.0 + 2.0
    s = box(x0, x1, 0, W, 0, top)
    s = vnut_y(s, 0, W)
    s = tunnel_x(s, x0, x1, 4.6, ZT)              # Binder 1: um den Stab
    s = tunnel_x(s, x0, x1, W-4.6, ZT)            # Binder 2: um die Kabel
    s = fasen_y(s, x0, x1, 0, top, 0, W)
    s, xc = sattel(s, x0, top, 0, W)
    return s, dict(W=W, top=top, xc=xc, x0=x0)

# ---------- F: Kreuzhalter (Kabel kreuzen den Stab im rechten Winkel) ----------
def var_f():
    W = 14.0; x0, x1 = -8.0, 8.0; zk = ZT + TH + 1.0; top = zk + TH + 1.0 + 2.0
    s = box(x0, x1, 0, W, 0, top)
    s = s.cut(prism_x([(W/2-VW/2, -0.01), (W/2+VW/2, -0.01), (W/2, VD)], x0-1, x1+1))   # V-Nut quer (Stab laeuft in x)
    s = s.cut(box(-TB/2, TB/2, -1, W+1, ZT, ZT+TH))                                       # Binder 1 laengs y um den Stab
    s = tunnel_x(s, x0, x1, W/2, zk)                                                       # Binder 2 quer um die Kabel
    s = fasen_y(s, x0, x1, zk, top, 0, W)
    for (y, dy) in ((0, 1), (W, -1)):              # Fasen unten an den Stirnseiten fuer Binder 1
        s = s.cut(prism_x([(y-dy*0.01, -0.01), (y+dy*1.2, -0.01), (y-dy*0.01, 1.2)], x0-1, x1+1))
    s, xc = sattel(s, x0, top, 0, W)
    return s, dict(W=W, top=top, xc=xc, x0=x0, zk=zk)

# ---------- G: ein Binder + Schnappclip (Kabel klemmen ohne zweiten Binder) ----------
def var_g():
    W = 12.0; base = ZT + TH + 1.2
    ri = MOTOR_D/2; ro = ri + 1.5
    s0 = -7.0; s1 = s0 + FLAT_T + 0.25; w0, w2 = s0 - 1.6, s1 + 1.6
    xc = w2 + 0.6 + ro; x0, x1 = w0, xc + ro
    s = box(x0, x1, 0, W, 0, base)
    s = vnut_y(s, 0, W, (x0+x1)/2)
    s = tunnel_x(s, x0, x1, W/2, ZT)
    s = fasen_y(s, x0, x1, 0, base, 0, W)
    zb = base + FLAT_W + 0.35; ztop = zb + 1.1
    s = s.union(box(w0, w2, 0, W, base-0.1, ztop)).cut(box(s0, s1, -1, W+1, base, ztop+1))
    for f, d in ((s0, 1), (s1, -1)):
        s = s.union(prism_y([(f, zb-0.35), (f+d*0.22, zb), (f, ztop-0.1)], 0, W))
        s = s.cut(prism_y([(f-d*0.01, ztop+0.01), (f-d*0.7, ztop+0.01), (f-d*0.01, ztop-0.7)], 0, W))
    zc = base + ri; o = 0.72*MOTOR_D
    s = s.union(cyl_y(xc, zc, ro, 0, W)).cut(cyl_y(xc, zc, ri, -1, W+1))
    s = s.cut(box(xc-o/2, xc+o/2, -1, W+1, zc, zc+ro+1))
    zt = zc + math.sqrt(ro**2 - (o/2)**2)
    s = s.cut(prism_y([(xc-o/2, zt-0.9), (xc+o/2, zt-0.9), (xc+o/2+0.9, zt+0.2), (xc-o/2-0.9, zt+0.2)], -1, W+1))
    return s, dict(W=W, base=base, xc=xc, zc=zc, slot=(s0+s1)/2, x0=x0, x1=x1)

# ---------- H: Abstandshalter 15 mm (Luftspalt zum warmen Teil) ----------
ABST = 15.0
def var_h():
    W = 12.0; x0, x1 = -8.0, 8.0
    fuss = ZT + TH + 1.2; kopf0 = fuss + ABST; zk = kopf0 + 0.8; top = zk + TH + 1.0 + 2.0
    s = box(x0, x1, 0, W, 0, fuss).union(box(-2.2, 2.2, 0, W, fuss-0.1, kopf0+0.1)).union(box(x0, x1, 0, W, kopf0, top))
    for z, d in ((fuss, 1), (kopf0, -1)):          # Ausrundung Steg -> Fuss/Kopf (Kehle 3 mm)
        for sx in (-1, 1):
            s = s.union(prism_y([(sx*2.1, z), (sx*5.2, z), (sx*2.1, z+d*3.1)], 0, W))
    s = vnut_y(s, 0, W)
    s = tunnel_x(s, x0, x1, W/2, ZT)
    s = tunnel_x(s, x0, x1, W/2, zk)
    s = fasen_y(s, x0, x1, 0, fuss, 0, W)
    s = fasen_y(s, x0, x1, kopf0, top, 0, W)
    s, xc = sattel(s, x0, top, 0, W)
    return s, dict(W=W, top=top, xc=xc, x0=x0, zk=zk, fuss=fuss, kopf0=kopf0)

TEILE = {'E_laengs_2binder': var_e, 'F_kreuz_2binder': var_f, 'G_binder_clip': var_g, 'H_abstand_15mm': var_h}
if __name__ == '__main__':
    import sys
    OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'; os.makedirs(OUT, exist_ok=True)
    for n, f in TEILE.items():
        p = f()[0]; v = p.val(); bb = v.BoundingBox()
        print(f'{n:18s} {bb.xlen:5.1f} x {bb.ylen:5.1f} x {bb.zlen:5.1f}  valid={v.isValid()} solids={p.solids().size()} vol={v.Volume():.0f}')
        cq.exporters.export(p, f'{OUT}/{n}.stl', tolerance=0.02, angularTolerance=0.1)
