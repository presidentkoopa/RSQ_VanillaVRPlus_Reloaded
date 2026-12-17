"""meshcube.py: a real-world gun's own model (the set's built OBJ parts) sampled into cubes in the parent game's colours.

Owner, 2026-12-16: "some of these are supposed to be real world guns; when real world gun, references can be useful if we
can retain art style." The shape comes from our model of the real gun; every cube takes the nearest colour (in Lab) from
the parent's own art for that gun (its pickup voxel or sprite), so the gun stays in its game's style.

The OBJs are tools/lib/mesh.py's: metres, y-up (x, z, -y), grip at the origin, texture v flipped. One cube per Q metres
(a quarter cube; 4 make a main cube), the inside filled across, then full one-colour blocks joined into whole cubes."""
import os, math
import numpy as np
from PIL import Image

Q = 0.002		# 2 mm a quarter cube


def read_obj(path):
    V, T, tris = [], [], []
    for ln in open(path):
        w = ln.split()
        if not w: continue
        if w[0] == 'v':
            ox, oy, oz = (float(x) for x in w[1:4]); V.append((ox, -oz, oy))
        elif w[0] == 'vt': T.append(tuple(float(x) for x in w[1:3]))
        elif w[0] == 'f':
            idx = [tuple(int(a) - 1 if a else -1 for a in (c.split('/') + ['', ''])[:2]) for c in w[1:]]
            for i in range(1, len(idx) - 1): tris.append((idx[0], idx[i], idx[i + 1]))
    return V, T, tris


def _lab(rgb):
    c = np.asarray(rgb, float) / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.9505, 1.0, 1.089])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


class Palette:
    """The parent's colours for one gun; to() gives the nearest one to any colour."""
    def __init__(self, colours):
        self.rgb = sorted(set(tuple(int(v) for v in c) for c in colours))
        self.lab = _lab(self.rgb); self.memo = {}

    def to(self, c):
        c = tuple(int(v) for v in c)
        if c not in self.memo:
            d = ((self.lab - _lab(c)) ** 2).sum(1)
            self.memo[c] = self.rgb[int(d.argmin())]
        return self.memo[c]


class SpritePaint:
    """Colour from the parent's side-view sprite instead of the model's texture: a cube takes the sprite pixel at the same
    place along and up the gun (the model's side box laid on the sprite's), shaded by the model's texture there, then
    snapped to the sprite's own colours. For a model whose texture says nothing about the game's look (one colour all over)."""
    def __init__(self, sprite_path):
        im = Image.open(sprite_path).convert('RGBA'); self.w, self.h = im.size
        a = np.array(im); op = a[..., 3] >= 128
        ys, xs = np.nonzero(op); self.box = (xs.min(), xs.max(), ys.min(), ys.max())
        # every pixel takes its nearest opaque pixel's colour (grown outward ring by ring)
        col = a[..., :3].astype(int); have = op.copy()
        while not have.all():
            grow = have.copy(); nc = col.copy()
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                sh = np.roll(have, (dy, dx), (0, 1)); sc = np.roll(col, (dy, dx), (0, 1))
                take = sh & ~grow; nc[take] = sc[take]; grow |= take
            col, have = nc, grow
        self.col = col; self.pal = Palette([tuple(c) for c in a[op][:, :3]])

    def colour(self, x, z, gbox, texel, mean_lum):
        gx0, gx1, gz0, gz1 = gbox; x0, x1, y0, y1 = self.box
        sx = int(round(x0 + (x - gx0) / max(1, gx1 - gx0) * (x1 - x0))); sy = int(round(y1 - (z - gz0) / max(1, gz1 - gz0) * (y1 - y0)))
        c = self.col[min(self.h - 1, max(0, sy)), min(self.w - 1, max(0, sx))]
        k = min(1.35, max(0.65, (0.3 * texel[0] + 0.59 * texel[1] + 0.11 * texel[2]) / max(1.0, mean_lum)))
        return self.pal.to(tuple(min(255, int(v * k)) for v in c))


def _dense(forge, grid, name, palette, paint, q):
    """Fine cubes (q under 1.5 mm): the inside is filled in dense arrays and every full 4 x 4 x 4 block of one colour and
    part goes in as one whole cube before anything is handed to forge, so tens of millions of inside cubes cost nothing."""
    keys = np.array(list(grid.keys())); lo = keys.min(0); hi = keys.max(0)
    # dimensions rounded up to whole main cubes, aligned so blocks match forge's main cells
    lo = (lo // 4) * 4; hi = ((hi // 4) + 1) * 4 - 1; X, Y, Z = hi - lo + 1
    cols = {}; parts = {}
    ci = np.zeros((X, Y, Z), np.int32); pi = np.zeros((X, Y, Z), np.int16)
    for (x, y, z), (c, part) in grid.items():
        k = tuple(int(v) for v in c)
        ci[x - lo[0], y - lo[1], z - lo[2]] = cols.setdefault(k, len(cols) + 1)
        pi[x - lo[0], y - lo[1], z - lo[2]] = parts.setdefault(part, len(parts) + 1)
    solid = ci > 0
    # inside: between the first and last outside cube of each row across (y); it takes the nearest outside cube's colour
    first = np.where(solid.any(1), solid.argmax(1), Y); last = np.where(solid.any(1), Y - 1 - solid[:, ::-1, :].argmax(1), -1)
    yy = np.arange(Y, dtype=np.int32)[None, :, None]
    inside = (yy >= first[:, None, :]) & (yy <= last[:, None, :]) & ~solid
    del first, last
    fwd = np.maximum.accumulate(np.where(solid, yy, np.int32(0)).astype(np.int32), 1)
    # one x slab at a time, so the gathers stay small
    for x0 in range(0, X, 64):
        sl = slice(x0, min(X, x0 + 64)); ins = inside[sl]
        gx = np.arange(sl.start, sl.stop)[:, None, None]; gz = np.arange(Z)[None, None, :]
        ci[sl] = np.where(ins, ci[gx, fwd[sl], gz], ci[sl]); pi[sl] = np.where(ins, pi[gx, fwd[sl], gz], pi[sl])
    del fwd, inside
    rcol = {v: k for k, v in cols.items()}; rpart = {v: k for k, v in parts.items()}
    if paint:
        xs_, zs_ = np.nonzero(solid.any(1)); gbox = (xs_.min(), xs_.max(), zs_.min(), zs_.max())
        mean_lum = float(np.mean([0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2] for c in cols]))
    m = forge.Model('mesh_' + name)
    B = ci.reshape(X // 4, 4, Y // 4, 4, Z // 4, 4).transpose(0, 2, 4, 1, 3, 5).reshape(X // 4, Y // 4, Z // 4, 64)
    P = pi.reshape(X // 4, 4, Y // 4, 4, Z // 4, 4).transpose(0, 2, 4, 1, 3, 5).reshape(X // 4, Y // 4, Z // 4, 64)
    full = (B.min(3) == B.max(3)) & (B[..., 0] > 0) & (P.min(3) == P.max(3))
    def colour(c, x, z):
        if paint: return paint.colour(x, z, gbox, c, mean_lum)
        return palette.to(c) if palette else c
    whole = 0
    for bx, by, bz in zip(*np.nonzero(full)):
        c = rcol[int(B[bx, by, bz, 0])]
        cell = (int(bx + lo[0] // 4), int(by + lo[1] // 4), int(bz + lo[2] // 4))
        m.full[cell] = [colour(c, bx * 4, bz * 4), 1, rpart[int(P[bx, by, bz, 0])]]; whole += 1
    part_cells = np.nonzero((B > 0).any(3) & ~full)
    fine = 0
    for bx, by, bz in zip(*part_cells):
        for i in range(64):
            v = int(B[bx, by, bz, i])
            if not v: continue
            a, b, e = i // 16, (i // 4) % 4, i % 4
            qx, qy, qz = int(bx * 4 + a + lo[0]), int(by * 4 + b + lo[1]), int(bz * 4 + e + lo[2])
            m.put_q(qx, qy, qz, colour(rcol[v], bx * 4 + a, bz * 4 + e), cid=1, part=rpart[int(P[bx, by, bz, i])]); fine += 1
    m.notes.append('%s: dense at %.2f mm, %d whole cubes, %d quarter cubes' % (name, q * 1000, whole, fine))
    return m


def model(forge, join_blocks, objdir, name, palette=None, q=Q, paint=None):
    """forge.Model of the parts in objdir (every <part>.obj but the _h / _w hold and world copies). palette: snap the
    texture's colours to it; paint: a SpritePaint that colours from the sprite instead."""
    grid = {}
    parts = sorted(f[:-4] for f in os.listdir(objdir) if f.endswith('.obj') and '_' not in f[:-4])
    for part in parts:
        f = os.path.join(objdir, part + '.obj')
        mtl = [l.split()[1] for l in open(f) if l.startswith('usemtl')][0]
        tex = Image.open(os.path.join(objdir, mtl)).convert('RGB'); W, H = tex.size; px = tex.load()
        V, T, tris = read_obj(f)
        for tri in tris:
            P = [np.array(V[a]) for a, _ in tri]; U = [np.array(T[b]) if b >= 0 else np.zeros(2) for _, b in tri]
            e = max(np.linalg.norm(P[1] - P[0]), np.linalg.norm(P[2] - P[0]), np.linalg.norm(P[2] - P[1]))
            n = max(1, int(math.ceil(e / (q * 0.4))))
            a = np.arange(n + 1)
            wa, wb = np.meshgrid(a, a, indexing='ij'); keep = (wa + wb) <= n
            wa = wa[keep] / n; wb = wb[keep] / n
            pts = P[0] + np.outer(wa, P[1] - P[0]) + np.outer(wb, P[2] - P[0])
            uvs = U[0] + np.outer(wa, U[1] - U[0]) + np.outer(wb, U[2] - U[0])
            cells = np.floor(pts / q).astype(int)
            us = (np.mod(uvs[:, 0], 1.0) * W).astype(int) % W; vs = ((1.0 - np.mod(uvs[:, 1], 1.0)) * H).astype(int) % H
            for (x, y, z), u, v in zip(map(tuple, cells), us, vs):
                if (x, y, z) not in grid: grid[(x, y, z)] = (px[int(u), int(v)], part)
    if q < 0.0015: return _dense(forge, grid, name, palette, paint, q)
    rows = {}
    for (x, y, z) in grid: rows.setdefault((x, z), []).append(y)
    filled = dict(grid)
    for (x, z), ys in rows.items():
        ys.sort()
        for y in range(ys[0], ys[-1] + 1):
            if (x, y, z) not in filled:
                near = min(ys, key=lambda v: abs(v - y)); filled[(x, y, z)] = grid[(x, near, z)]
    m = forge.Model('mesh_' + name)
    if paint:
        xs_ = [k[0] for k in filled]; zs_ = [k[2] for k in filled]; gbox = (min(xs_), max(xs_), min(zs_), max(zs_))
        mean_lum = float(np.mean([0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2] for c, _ in filled.values()]))
    for (x, y, z), (c, part) in filled.items():
        if paint: c = paint.colour(x, z, gbox, c, mean_lum)
        elif palette: c = palette.to(c)
        m.put_q(x, y, z, tuple(c), cid=1, part=part)
    joined = join_blocks(m)
    m.notes.append('%s: %s sampled at %.1f mm, %d cubes, %d blocks joined' % (name, objdir, q * 1000, len(filled), joined))
    return m


def kvx_colours(kvx_obj):
    return [tuple(min(255, v * 4) for v in kvx_obj.pal[c]) for c in set(kvx_obj.vox.values())]


def sprite_colours(path):
    im = Image.open(path).convert('RGBA')
    return [c[:3] for c in im.getdata() if c[3] >= 128]
