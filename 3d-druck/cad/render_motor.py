# Vorschau Motoraufsatz v0.3: python3 motoraufsatz.py && python3 render_motor.py
import numpy as np, trimesh, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from zrender import render
C = matplotlib.colors.to_rgb
def L(n): return trimesh.load(f'stl/{n}.stl')
R = trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0])   # z-up -> y-up fuer den Renderer
def scene(ex=0, traeger=False, teile=True):
    out = []
    def add(n, col, dz=0):
        m = L(n).copy(); m.apply_translation([0, 0, dz]); m.apply_transform(R); out.append((m, C(col)))
    add('env_blende', '#e9e2cf'); add('env_knopf', '#151515')
    add('env_taster_r', '#2a2a2a'); add('env_zuender_l', '#2a2a2a')
    if traeger: add('env_traeger', '#4a4a4a')
    add('env_druckregler', '#b8b8b8')
    if teile:
        add('motor_halter', '#3b8fd9', 0)
        add('env_motor', '#9aa0a6', -1.3 * ex)
        add('env_welle', '#c8c8c8', -1.3 * ex)
        add('motor_ritzel', '#f2c200', 0.6 * ex)
        add('motor_kappe_zahnkranz', '#f08a1c', 1.6 * ex)
    return out
views = [('Montiert, von vorne oben', scene(), 18, 38, 'vorschau_motor_1.png'),
         ('Von links', scene(traeger=True), -72, 12, 'vorschau_motor_2.png'),
         ('Einzelteile auseinandergezogen', scene(22), 30, 22, 'vorschau_motor_3.png')]
for t, sc, az, el, fn in views:
    fig, ax = plt.subplots(figsize=(8, 8), dpi=110)
    ax.imshow(render(sc, az, el, size=880)); ax.set_title(t, fontsize=15); ax.axis('off')
    plt.tight_layout(); plt.savefig(fn, bbox_inches='tight', facecolor='white'); plt.close()
