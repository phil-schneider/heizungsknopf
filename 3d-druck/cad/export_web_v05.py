# Meshes fuer die 3D-Seite: int16 (0,01 mm) + Indizes, base64
import numpy as np, trimesh, json, base64, struct
import bedienteil_gehaeuse_v05 as G
def L(n): return trimesh.load(f'stl_v05/{n}.stl')
def cq2tm(w):
    v, f = w.val().tessellate(0.05, 0.2)
    return trimesh.Trimesh(np.array([(p.x, p.y, p.z) for p in v]), np.array(f))
E = {n: cq2tm(w) for n, w in G.einbauteile().items()}
E['stecker'] = E['stecker'].slice_plane([0, G.OH + 10, 0], [0, -1, 0], cap=True)
def tr(m, x, y, z): m = m.copy(); m.apply_translation([x, y, z]); return m
zb = G.Z_PCB_TOP + G.BTN_H + 0.1
parts = []  # (id, gruppe, varianten, farbe, mesh)
parts += [('schale', 'schale', 'r', '#1d1f22', L('schale')),
          ('probe', 'schale', 'p', '#9aa3ad', L('probedruck_schale')),
          ('deckel', 'deckel', 'r', '#2c2f33', L('rueckdeckel')),
          ('taste_plus', 'tasten', 'pr', '#f3f2ee', tr(L('taste_plus'), *G.BTN[0], zb)),
          ('taste_minus', 'tasten', 'pr', '#f3f2ee', tr(L('taste_minus'), *G.BTN[1], zb))]
kl = trimesh.util.concatenate([tr(L('displayklammer'), sx * 30.0, G.DISP_Y0 - 3.5, G.Z_DISP_BACK - 1.5) for sx in (-1, 1)])
parts.append(('klammern', 'einbau', 'pr', '#6b6f75', kl))
farbe = {'platine': '#1f7a45', 'rj45': '#c9ccd0', 'stecker': '#e6cf6e', 'j2_mit_litzen': '#d9a21b',
         'sht40': '#4a4a4a', 'display': '#0f1a26', 'taster': '#3a3a3a', 'deckelschrauben': '#d6d6d6', 'muttern_oben': '#d6d6d6'}
for n, m in E.items():
    if n == 'deckelschrauben':
        parts.append((n, 'deckel', 'r', farbe[n], m))
    else:
        parts.append((n, 'einbau', 'pr', farbe[n], m))
parts += [('gitterhalter', 'gitter', 'r', '#3b8fd9', L('gitterhalter')),
          ('gegenplatte', 'gitter', 'r', '#f08a1c', L('gitter_gegenplatte')),
          ('ringe', 'gitter', 'r', '#8d6446', L('env_gitter_ringe')),
          ('klammern_gitter', 'gitter', 'r', '#6f4a31', L('env_gitter_klammern'))]
meta = []; blob = bytearray()
for pid, grp, var, col, m in parts:
    m = m.copy(); m.merge_vertices()
    v = np.round(np.asarray(m.vertices) * 100).astype('<i2')
    f = np.asarray(m.faces)
    it = '<u2' if len(v) < 65536 else '<u4'
    while len(blob) % 4: blob.append(0)
    ov = len(blob); blob += v.tobytes()
    while len(blob) % 4: blob.append(0)
    of = len(blob); blob += f.astype(it).tobytes()
    meta.append(dict(id=pid, g=grp, v=var, c=col, ov=ov, nv=len(v), of=of, nf=len(f), u32=it == '<u4'))
open('web_meta.json', 'w').write(json.dumps(meta))
open('web_blob.b64', 'w').write(base64.b64encode(bytes(blob)).decode())
print(len(blob), 'Bytes,', sum(p['nf'] for p in meta), 'Dreiecke')
