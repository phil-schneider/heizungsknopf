# Vorschau Bedienteil v0.5 (gedreht): python3 bedienteil_gehaeuse_v05.py && python3 render_bedienteil_v05.py
import numpy as np, trimesh, matplotlib, cadquery as cq
matplotlib.use('Agg'); import matplotlib.pyplot as plt
import bedienteil_gehaeuse_v05 as G
from zrender import render
C = matplotlib.colors.to_rgb
def L(n): return trimesh.load(f'stl_v05/{n}.stl')
def cq2tm(w):
    v, f = w.val().tessellate(0.05, 0.2)
    return trimesh.Trimesh(np.array([(p.x, p.y, p.z) for p in v]), np.array(f))
E = {n: cq2tm(w) for n, w in G.einbauteile().items()}
ZK = G.ZR - 0.3 - G.SENK_T
FARBE = {'platine': '#1f6f3a', 'rj45': '#b8b8b8', 'stecker': '#e8d27a', 'j2_mit_litzen': '#d4a017',
         'sht40': '#555555', 'display': '#16202a', 'taster': '#333333', 'deckelschrauben': '#d0d0d0',
         'muttern_oben': '#d0d0d0'}
def scene(schale_name='schale', schale=True, gitter=True, einbau=False, deckel=True, schnitt=None, stecker_kurz=True):
    out = []
    def add(m, col):
        if schnitt is not None:
            m = m.slice_plane([schnitt, 0, 0], [-1, 0, 0], cap=True)
            if m is None or len(m.faces) == 0:
                return
        out.append((m, C(col)))
    if schale:
        add(L(schale_name), '#1c1c1c' if schale_name == 'schale' else '#8a8f96')
    if deckel:
        add(L('rueckdeckel'), '#2e2e2e')
    for (x, y), n in zip(G.BTN, ['taste_plus', 'taste_minus']):
        b = L(n); b.apply_translation([x, y, G.Z_PCB_TOP + G.BTN_H + 0.1]); add(b, '#f4f4f2')
    if schale and not einbau:
        add(E['display'], '#16202a')
    if einbau:
        for n, m in E.items():
            if not deckel and n == 'deckelschrauben':
                continue
            if n == 'stecker' and stecker_kurz:   # nur Stecker + 30 mm Kabel zeigen
                m = m.slice_plane([0, G.OH + 8, 0], [0, -1, 0], cap=True)
            add(m, FARBE[n])
    if gitter:
        add(L('gitterhalter'), '#3b8fd9')
        for ry in G.RING_Y:
            add(trimesh.creation.cylinder(radius=2.75, height=3, transform=trimesh.transformations.translation_matrix([G.GH_XC, ry, ZK + 1.5])), '#d0d0d0')
        add(L('env_gitter_ringe'), '#9a6a48'); add(L('env_gitter_klammern'), '#7a4f33')
        add(L('gitter_gegenplatte'), '#f08a1c')
    return out
views = [('v0.5 am Gitter, von vorne', scene(einbau=True), 22, 12, 'v05_1_vorne.png'),
         ('Ohne Schale: Platine gedreht, Stecker hinter dem Display', scene(schale=False, gitter=False, einbau=True), 35, 22, 'v05_2_innen.png'),
         ('Schnitt in der Mitte (von der Seite)', scene(gitter=False, einbau=True, schnitt=0.0), 90, 0, 'v05_3_schnitt.png'),
         ('Probedruck mit Display, Platine und Stecker', scene(schale_name='probedruck_schale', deckel=False, gitter=False, einbau=True), -40, 15, 'v05_5_probedruck.png'),
         ('Von hinten oben: Öffnung für den Stecker', scene(gitter=False, einbau=True), 160, 35, 'v05_4_hinten.png')]
for t, sc, az, el, fn in views:
    fig, ax = plt.subplots(figsize=(8, 8), dpi=100)
    ax.imshow(render(sc, az, el, size=800)); ax.set_title(t, fontsize=14); ax.axis('off')
    plt.tight_layout(); plt.savefig(fn, bbox_inches='tight', facecolor='white'); plt.close()
    print(fn)
