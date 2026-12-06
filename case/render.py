"""Pictures of the case. Run: python render.py out.png  (needs numpy, trimesh, manifold3d, matplotlib)
Coloured blocks = the worst-case part sizes the fit check uses."""
import sys, os, numpy as np, trimesh, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import design as D
def unit(v): v = np.array(v, float); return v / np.linalg.norm(v)
def render(items, fwd, pad=12, ppm=7, lims=None):
    f = unit(fwd); r = unit(np.cross(f, (0, 1, 0))); u = np.cross(r, f)
    P = [(m.vertices @ r, m.vertices @ u, m.vertices @ f, m, c) for m, c in items]
    if lims is None:
        lims = (min(p[0].min() for p in P) - pad, max(p[0].max() for p in P) + pad, min(p[1].min() for p in P) - pad, max(p[1].max() for p in P) + pad)
    x0, x1, y0, y1 = lims; W, H = int((x1 - x0) * ppm), int((y1 - y0) * ppm)
    img = np.ones((H, W, 3)); zb = np.full((H, W), np.inf); nb = np.zeros((H, W, 3)); ob = -np.ones((H, W), int)
    light = unit(-f + 0.55 * u - 0.35 * r)
    for k, (sx, sy, sz, m, c) in enumerate(P):
        X = (sx - x0) * ppm; Y = (y1 - sy) * ppm
        for tri, n in zip(m.faces, m.face_normals):
            if n @ f > 0.02: continue
            xs, ys, zs = X[tri], Y[tri], sz[tri]
            a0, a1, b0, b1 = max(int(xs.min()), 0), min(int(xs.max()) + 2, W), max(int(ys.min()), 0), min(int(ys.max()) + 2, H)
            if a0 >= a1 or b0 >= b1: continue
            den = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
            if abs(den) < 1e-9: continue
            gx, gy = np.meshgrid(np.arange(a0, a1) + 0.5, np.arange(b0, b1) + 0.5)
            l0 = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / den
            l1 = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / den
            l2 = 1 - l0 - l1; ins = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
            z = l0 * zs[0] + l1 * zs[1] + l2 * zs[2]
            sub = zb[b0:b1, a0:a1]; w = ins & (z < sub)
            if not w.any(): continue
            sub[w] = z[w]; shade = 0.45 + 0.6 * max(n @ light, 0)
            img[b0:b1, a0:a1][w] = np.clip(np.array(c) * shade, 0, 1); nb[b0:b1, a0:a1][w] = n; ob[b0:b1, a0:a1][w] = k
    edge = np.zeros((H, W), bool)
    for ax in (0, 1):
        dn = np.linalg.norm(nb - np.roll(nb, 2, ax), axis=2) > 0.45
        do = ob != np.roll(ob, 2, ax)
        zf = np.where(np.isinf(zb), 1e4, zb); dz = np.abs(zf - 2 * np.roll(zf, 2, ax) + np.roll(zf, 4, ax)) > 3
        edge |= dn | do | np.roll(dz, -2, ax)
    img[edge] *= 0.35
    return img, lims
base, lid = D.to_mesh(D.base()), D.to_mesh(D.lid(True))
P = {k: D.to_mesh(v) for k, v in D.stand_ins().items()}
G, O = (0.62, 0.64, 0.67), (0.95, 0.55, 0.10)
COL = {"esp32": (0.15, 0.6, 0.3), "max3232": (0.20, 0.45, 0.85), "nuts": (0.85, 0.75, 0.15), "cable": (0.2, 0.2, 0.2)}
R = trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0])     # renderer "up" is +Y
def T(m, dz=0):
    c = m.copy(); c.apply_translation([0, 0, dz]); c.apply_transform(R); return c
fig = plt.figure(figsize=(16, 8.2), dpi=110)
def panel(pos, img, lims, title):
    ax = fig.add_axes(pos); ax.imshow(img, extent=lims, interpolation='antialiased'); ax.set_aspect('equal'); ax.axis('off'); ax.set_title(title, fontsize=14, loc='left')
parts = [(T(m), COL[k]) for k, m in P.items()]
img, l = render([(T(base), G)] + parts + [(T(lid, 45), O)], (-0.75, -0.8, -1.0), ppm=5)
panel([0.01, 0.02, 0.52, 0.92], img, l, "Lid snaps on (6 hooks). No screws, no ties")
img, l = render([(T(base), G)] + parts, (0.0, -1.0, -0.001), ppm=5)
panel([0.54, 0.02, 0.45, 0.92], img, l, "Top view: green ESP32, blue MAX3232+DB9, yellow wire nuts")
plt.savefig(sys.argv[1], facecolor='white'); print("saved", sys.argv[1])

# second picture: lid from below (snap hooks, cable tongue, the two leaf springs) and the print layout
if len(sys.argv) > 2:
    fig2 = plt.figure(figsize=(16, 7), dpi=110)
    def panel2(pos, img, lims, title):
        ax = fig2.add_axes(pos); ax.imshow(img, extent=lims, interpolation='antialiased'); ax.set_aspect('equal'); ax.axis('off'); ax.set_title(title, fontsize=14, loc='left')
    img, l = render([(T(lid), O)], (-0.6, 0.9, -0.8), ppm=5)
    panel2([0.01, 0.02, 0.5, 0.9], img, l, "Lid from below: 6 snap hooks, cable tongue, 2 leaf springs")
    bp, lp = D.to_mesh(D.base()), D.to_mesh(D.lid())
    lp.apply_translation([0, -lp.bounds[0][1] - lp.extents[1] - 18, 0])
    img, l = render([(T(bp), G), (T(lp), O)], (-0.5, -0.9, -0.9), ppm=4)
    panel2([0.52, 0.02, 0.47, 0.9], img, l, "Print layout: both parts flat, no supports")
    fig2.savefig(sys.argv[2], facecolor='white'); print("saved", sys.argv[2])
