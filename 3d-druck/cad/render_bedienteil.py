# Vorschau Bedienteil v0.3 am Ringgitter: python3 bedienteil_gehaeuse.py && python3 render_bedienteil.py
import numpy as np, trimesh, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
import bedienteil_gehaeuse as G
from zrender import render
C = matplotlib.colors.to_rgb
def L(n): return trimesh.load(f'stl/{n}.stl')
def bx(x0, x1, y0, y1, z0, z1):
    m = trimesh.creation.box(extents=[x1 - x0, y1 - y0, z1 - z0]); m.apply_translation([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]); return m
def cy(x, y, z0, z1, d):
    m = trimesh.creation.cylinder(radius=d / 2, height=z1 - z0, sections=32); m.apply_translation([x, y, (z0 + z1) / 2]); return m
ZK = G.ZR - 0.3 - G.SENK_T
def scene(ex=0.0, gehaeuse=True, gitter=True):
    out = []
    def add(m, col, dz=0.0):
        m = m.copy(); m.apply_translation([0, 0, dz]); out.append((m, C(col)))
    zg = 3.2 * ex                                  # Gehaeuse nach vorne
    if gehaeuse:
        add(L('schale'), '#1c1c1c', zg); add(L('rueckdeckel'), '#2e2e2e', zg)
        for (x, y), n in zip(G.BTN, ['taste_plus', 'taste_minus']):
            b = L(n); b.apply_translation([x, y, G.Z_PCB_TOP + G.BTN_H + 0.1]); add(b, '#f4f4f2', zg)
            cl = b.bounds[1][2]; z0 = cl - G.SYM_D + 0.05
            add(bx(x - 3.5, x + 3.5, y - 0.6, y + 0.6, z0, cl - 0.05), '#111111', zg)
            if n == 'taste_plus': add(bx(x - 0.6, x + 0.6, y - 3.5, y + 3.5, z0, cl - 0.05), '#111111', zg)
        add(bx(-G.DISP_W / 2, G.DISP_W / 2, G.DISP_Y0, G.DISP_Y1, G.Z_DISP_BACK, G.Z_FRONT_IN - 0.05), '#16202a', zg)
    add(L('gitterhalter'), '#3b8fd9', 1.2 * ex)
    for ry in G.RING_Y:
        add(cy(G.GH_XC, ry, ZK, ZK + 3.0, 5.5), '#d0d0d0', 2.0 * ex)
        add(cy(G.GH_XC, ry, ZK - 16, ZK, 3.0), '#d0d0d0', 2.0 * ex)
    if gitter:
        add(L('env_gitter_ringe'), '#9a6a48'); add(L('env_gitter_klammern'), '#7a4f33')
    add(L('gitter_gegenplatte'), '#f08a1c', -1.6 * ex)
    return out
views = [('Am Gitter montiert', scene(), 28, 14, 'vorschau_bedienteil_1.png'),
         ('Halterung auseinandergezogen (von schräg vorne)', scene(18), 62, 14, 'vorschau_bedienteil_2.png'),
         ('Von hinten: Gegenplatte hinter dem Gitter', scene(), 152, 12, 'vorschau_bedienteil_3.png'),
         ('Halter am Gitter, Gehäuse abgenommen', scene(gehaeuse=False), 28, 14, 'vorschau_bedienteil_4.png')]
for t, sc, az, el, fn in views:
    fig, ax = plt.subplots(figsize=(8, 8), dpi=110)
    ax.imshow(render(sc, az, el, size=880)); ax.set_title(t, fontsize=15); ax.axis('off')
    plt.tight_layout(); plt.savefig(fn, bbox_inches='tight', facecolor='white'); plt.close()
