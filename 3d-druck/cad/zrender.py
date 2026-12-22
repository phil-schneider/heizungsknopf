# Einfacher Z-Buffer-Renderer (numpy), orthographisch, mit Kantenbetonung
import numpy as np

def look(az, el):
    """Kamera: az um y-Achse (0 = von vorne, +z), el nach oben."""
    a, e = np.radians(az), np.radians(el)
    d = np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)])  # zur Kamera
    right = np.cross([0, 1, 0], d); right /= np.linalg.norm(right)
    up = np.cross(d, right)
    return d, right, up

def render(meshes, az=25, el=20, size=900, pad=0.06, light=(0.3, 0.7, 0.8)):
    d, right, up = look(az, el)
    L = np.array(light, float); L /= np.linalg.norm(L)
    # Licht relativ zur Kamera
    Lw = L[0] * right + L[1] * up + L[2] * d
    pts = np.vstack([m.vertices for m, _ in meshes])
    P = np.c_[pts @ right, pts @ up]
    lo, hi = P.min(0), P.max(0); span = (hi - lo).max() * (1 + 2 * pad)
    c = (lo + hi) / 2
    W = H = size
    s = size / span
    zb = np.full((H, W), -1e9); img = np.ones((H, W, 3)); idb = np.full((H, W), -1)
    fid = 0
    for m, col in meshes:
        col = np.array(col, float)
        V = m.vertices
        X = (V @ right - c[0]) * s + W / 2
        Y = H / 2 - (V @ up - c[1]) * s
        Z = V @ d
        N = m.face_normals
        shade = 0.35 + 0.65 * np.clip(N @ Lw, 0, 1) + 0.15 * np.clip(N @ d, 0, 1)
        for t, f in enumerate(m.faces):
            if N[t] @ d <= 0:
                continue
            x, y, z = X[f], Y[f], Z[f]
            x0, x1 = int(max(np.floor(x.min()), 0)), int(min(np.ceil(x.max()), W - 1))
            y0, y1 = int(max(np.floor(y.min()), 0)), int(min(np.ceil(y.max()), H - 1))
            if x1 < x0 or y1 < y0:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            den = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
            if abs(den) < 1e-12:
                continue
            w0 = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / den
            w1 = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / den
            w2 = 1 - w0 - w1
            ins = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
            if not ins.any():
                continue
            zz = w0 * z[0] + w1 * z[1] + w2 * z[2]
            sub = zb[y0:y1 + 1, x0:x1 + 1]
            upd = ins & (zz > sub)
            sub[upd] = zz[upd]
            img[y0:y1 + 1, x0:x1 + 1][upd] = np.clip(col * min(shade[t], 1.15), 0, 1)
            idb[y0:y1 + 1, x0:x1 + 1][upd] = fid + t
        fid += len(m.faces)
    # Kanten: Tiefen- und Normalensprung
    zn = np.where(zb < -1e8, np.nan, zb)
    edge = np.zeros((H, W), bool)
    for ax in (0, 1):
        dz = np.abs(np.diff(np.nan_to_num(zn, nan=-1e3), axis=ax))
        e = dz > 0.8 / s * 3
        if ax == 0:
            edge[1:, :] |= e
        else:
            edge[:, 1:] |= e
    img[edge] = img[edge] * 0.35
    return img
