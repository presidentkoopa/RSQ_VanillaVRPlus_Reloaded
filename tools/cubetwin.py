#!/usr/bin/env python3
"""cubetwin.py: GUN LOOK (owner, 2026-12-16/17: the cube look as a menu option in every set, Cube by default, maximum detail).

Every gun model under one model folder gets a cube twin: the same model sampled into cubes of about 2 mm in its OWN
coordinates and surface order (one cube surface per original surface, so every moving part stays its own part), each
cube the nearest colour from the parent game's own art for that gun. Every class whose MODELDEF draws one of those
models gets a twin class with the same blocks pointing at the cubes (a surface hidden with a clear skin stays hidden).
A handler (generated) swaps each such actor to its twin's definition with A_ChangeModel while the player's Gun Look is
Cube: the gun in hand, its off-hand copy, the held parts, dropped magazines, pickups. Because a twin is the same geometry
to within one cube, every reload number the set already has stays true for it (the build checks each surface's box and
prints the largest difference).

    python3 tools/cubetwin.py <config.json>

config: tree (an unpacked pk3), models ("models/rsvp/"), cube ("models/rsvp_cube/"), twin ("RSVPC_"), cvar ("rsvp_look"),
modeldefs (glob), palettes {folder suffix: png path | "PLAYPAL:<png>"}, cm_per_unit {folder suffix: n, "*": n},
cube_mm (2.0), clear_skins ["rsvp_clear.png"], zscript ("zscript/rsvpc/gunlook.zs"), handler ("RSVPC_GunLook"),
out_modeldef ("MODELDEF.rsvpcube")."""
import os, sys, re, json, glob, math
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = ['/home/claude/presidentkoopa/rsq_brutaldoom_reloaded/tools/rsm_nades', os.path.join(HERE, 'lib'),
                os.environ.get('CUBEKIT', '/home/claude/blender-cubekit')]
import md3io, forge, forge_sprite
from meshcube import Palette, _lab
forge.NOISE = 0.0


_W = {}
def iwad_lumps():
    """the IWAD's palette and lump table (WS_IWAD, else /home/claude/gamedata/doom2.wad): its art is read here, never copied"""
    if not _W:
        import struct
        W = open(os.environ.get('WS_IWAD', '/home/claude/gamedata/doom2.wad'), 'rb').read()
        n, off = struct.unpack_from('<4xii', W, 0); L = {}
        for i in range(n):
            o, sz, nm = struct.unpack_from('<ii8s', W, off + 16 * i); L[nm.rstrip(b'\0').decode()] = (o, sz)
        o, sz = L['PLAYPAL']; _W['pal'] = [tuple(W[o + 3 * i:o + 3 * i + 3]) for i in range(256)]; _W['W'] = W; _W['L'] = L
    return _W['pal'], _W['W'], _W['L']


def iwad_sprite(name):
    """the colours of one picture lump of the IWAD (Doom's picture format)"""
    import struct
    pal, W, L = iwad_lumps(); o, sz = L[name]; w, h = struct.unpack_from('<HH', W, o); cols = struct.unpack_from('<%di' % w, W, o + 8); out = []
    for x in range(w):
        p = o + cols[x]
        while W[p] != 255:
            ln = W[p + 1]; out += [pal[W[p + 3 + k]] for k in range(ln)]; p += ln + 4
    return out


def blocks(path):
    t = open(path, errors='replace').read()
    return [(m.group(1), m.group(0)) for m in re.finditer(r'Model\s+(\w+)\s*\{.*?\n\}', t, re.S)]


def surface_textures(tree, folder, md3name, blks):
    """the texture each surface of a model wears, from the first MODELDEF block that draws it"""
    m = md3io.read(os.path.join(tree, folder, md3name)); n = len(m['surfs'])
    tex = [None] * n
    for _, b in blks:
        p = re.search(r'Path\s+"([^"]+)"', b)
        if not p or p.group(1).rstrip('/') != folder.rstrip('/'): continue
        for idx, f in re.findall(r'Model\s+(\d+)\s+"([^"]+)"', b):
            if f != md3name: continue
            sk = re.search(r'\bSkin\s+%s\s+"([^"]+)"' % idx, b)
            for si, t in re.findall(r'SurfaceSkin\s+%s\s+(\d+)\s+"([^"]+)"' % idx, b):
                if tex[int(si)] is None and 'clear' not in t: tex[int(si)] = t
            if sk:
                for i in range(n):
                    if tex[i] is None: tex[i] = sk.group(1)
    for i, s in enumerate(m['surfs']):
        if tex[i] is None:
            sh = s['shaders'][0] if isinstance(s.get('shaders'), list) and s['shaders'] else b''
            sh = sh[0] if isinstance(sh, tuple) else sh
            tex[i] = os.path.basename(sh.rstrip(b'\0').decode(errors='replace')) if sh else None
    return m, tex


def cubify(tree, folder, md3name, blks, pal, q):
    """the twin: one forge.Model per surface (parts may overlap in space, as the original's do), and the original"""
    m, tex = surface_textures(tree, folder, md3name, blks)
    imgs = {}
    def texel(t, u, v):
        if not t: return (128, 128, 128)
        if t not in imgs:
            p = os.path.join(tree, folder, t)
            imgs[t] = Image.open(p).convert('RGB') if os.path.isfile(p) else None
        im = imgs[t]
        if im is None: return (128, 128, 128)
        W, H = im.size; return im.getpixel((int(u % 1.0 * W) % W, int(v % 1.0 * H) % H))
    models = []
    for si, s in enumerate(m['surfs']):
        model = forge.Model('%s_%d' % (md3name, si)); models.append(model)
        V = np.asarray(s['xyz'][0], float); ST = np.asarray(s['st'], float); grid = {}
        for tri in np.asarray(s['tris']):
            P = V[tri]; U = ST[tri]
            e = max(np.linalg.norm(P[1] - P[0]), np.linalg.norm(P[2] - P[0]), np.linalg.norm(P[2] - P[1]))
            n = max(1, int(math.ceil(e / (q * 0.4))))
            a = np.arange(n + 1); wa, wb = np.meshgrid(a, a, indexing='ij'); keep = (wa + wb) <= n
            wa = wa[keep] / n; wb = wb[keep] / n
            pts = P[0] + np.outer(wa, P[1] - P[0]) + np.outer(wb, P[2] - P[0])
            uvs = U[0] + np.outer(wa, U[1] - U[0]) + np.outer(wb, U[2] - U[0])
            for c, uv in zip(map(tuple, np.floor(pts / q).astype(int)), uvs):
                if c not in grid: grid[c] = texel(tex[si], uv[0], uv[1])
        # the inside of this part, across (y), between its outside cubes
        rows = {}
        for (x, y, z) in grid: rows.setdefault((x, z), []).append(y)
        full = dict(grid)
        for (x, z), ys in rows.items():
            ys.sort()
            for y in range(ys[0], ys[-1] + 1):
                if (x, y, z) not in full: full[(x, y, z)] = grid[(x, min(ys, key=lambda v: abs(v - y)), z)]
        for (x, y, z), c in full.items(): model.put_q(x, y, z, pal.to(c), cid=1, part=str(si))
        forge_sprite.join_blocks(model)
    return models, m


def enc(n):
    x, y, z = n
    lat = int(round(math.atan2(y, x) * 255 / (2 * math.pi))) & 255 if (abs(x) > 1e-6 or abs(y) > 1e-6) else 0
    lng = int(round(math.acos(max(-1, min(1, z))) * 255 / (2 * math.pi))) & 255
    return np.int16(np.uint16((lng << 8) | lat).view(np.int16))


def write(model, orig, q, out_md3, skin_name):
    """the twin, in the original's units (a quarter cube is q of them) and surface order; its palette skin beside it"""
    F = [f for mm in model for f in mm.faces()]; k = 4.0 * q		# forge faces are in main cubes: 4 quarters
    pal = sorted(set(tuple(int(c) for c in f[3]) for f in F)) or [(128, 128, 128)]; idx = {c: i for i, c in enumerate(pal)}
    per = 64; W = per * 4; H = max(4, 4 * ((len(pal) + per - 1) // per)); tex = Image.new('RGB', (W, H))
    for c, i in idx.items():
        for dy in range(4):
            for dx in range(4): tex.putpixel(((i % per) * 4 + dx, (i // per) * 4 + dy), c)
    tex.save(os.path.join(os.path.dirname(out_md3), skin_name))
    surfs = []; boxes = {}
    for si, s0 in enumerate(orig['surfs']):
        xyz = []; st = []; nrm = []; tris = []
        for part, corners, d, rgb in F:
            if part != str(si): continue
            i = idx[tuple(int(c) for c in rgb)]; u = ((i % per) * 4 + 2) / W; v = ((i // per) * 4 + 2) / H
            b = len(xyz)
            for c in corners: xyz.append(np.array(c) * k); st.append((u, v)); nrm.append(enc(d))
            a0, a1, a2 = (np.array(corners[j]) for j in (0, 1, 2))
            if np.dot(np.cross(a1 - a0, a2 - a0), d) > 0: tris += [(b, b + 2, b + 1), (b, b + 3, b + 2)]
            else: tris += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
        if not tris:		# keep the surface's index: one degenerate triangle at the original's first point
            p0 = np.asarray(s0['xyz'][0][0], float); xyz = [p0, p0, p0]; st = [(0.01, 0.01)] * 3; nrm = [np.int16(0)] * 3; tris = [(0, 1, 2)]
        name = s0['name'] if isinstance(s0['name'], bytes) else str(s0['name']).encode()
        surfs.append(dict(name=name.rstrip(b'\0') or b's%d' % si, tris=np.array(tris), st=np.array(st), xyz=np.array(xyz, float),
                          nrm=np.array(nrm, dtype='<i2'), shader=skin_name.encode()))
        ov = np.asarray(s0['xyz'][0], float); cv = np.array(xyz, float)
        if len(np.asarray(s0['tris'])): ov = ov[np.unique(np.asarray(s0['tris']).ravel())]	# only what its triangles draw
        if len(ov) and len(tris) > 1: boxes[si] = float(np.abs(np.r_[ov.min(0) - cv.min(0), ov.max(0) - cv.max(0)]).max())
    md3io.write(out_md3, os.path.basename(out_md3)[:-4].encode(), surfs)
    return len(F), len(pal), boxes


def main():
    C = json.load(open(sys.argv[1])); tree = C['tree']; MP = C['models']; CP = C['cube']
    mdfs = sorted(f for f in glob.glob(os.path.join(tree, C['modeldefs'])) if not f.endswith(C['out_modeldef']))
    allb = [b for f in mdfs for b in blocks(f)]
    uses = {}		# folder -> md3 names drawn from it
    for cls, b in allb:
        p = re.search(r'Path\s+"([^"]+)"', b)
        if p and p.group(1).startswith(MP):
            for f in re.findall(r'Model\s+\d+\s+"([^"]+)"', b): uses.setdefault(p.group(1).rstrip('/'), set()).add(f)
    def rule(table, folder, default=None):
        best = None
        for k, v in table.items():
            if k != '*' and folder.endswith(k) and (best is None or len(k) > len(best[0])): best = (k, v)
        return best[1] if best else table.get('*', default)
    report = []; worst = 0.0
    for folder in sorted(uses):
        src = rule(C['palettes'], folder)
        if src == 'PLAYPAL': pal = Palette(iwad_lumps()[0])
        elif src.startswith('IWAD:'): pal = Palette(iwad_sprite(src[5:]))
        else:
            im = Image.open(src).convert('RGBA'); pal = Palette([c[:3] for c in im.getdata() if c[3] >= 128])
        q = (C.get('cube_mm', 2.0) / 10.0) / rule(C['cm_per_unit'], folder, 1.0)
        od = os.path.join(tree, CP + folder[len(MP):]); os.makedirs(od, exist_ok=True)
        for clear in C.get('clear_skins', []):
            cp = os.path.join(tree, folder, clear)
            if os.path.isfile(cp): Image.open(cp).save(os.path.join(od, clear))
        for md3name in sorted(uses[folder]):
            if not md3name.lower().endswith('.md3') or not os.path.isfile(os.path.join(tree, folder, md3name)): continue
            model, orig = cubify(tree, folder, md3name, allb, pal, q)
            nf, nc, boxes = write(model, orig, q, os.path.join(od, md3name), md3name[:-4] + '_cube.png')
            dev = max(boxes.values()) if boxes else 0.0; worst = max(worst, dev / q)
            report.append('%-34s %-18s faces %6d colours %4d  q %.3f  part boxes within %.2f cubes' % (folder[len(MP):], md3name, nf, nc, q, dev / q))
            print(report[-1], flush=True)
    # twin classes: every class with a block drawing one of these models, all its blocks, the models swapped
    twins = sorted(set(cls for cls, b in allb if re.search(r'Path\s+"%s' % re.escape(MP), b)))
    out = ['// GUN LOOK: GENERATED by tools/cubetwin.py. The cube twins of the gun models (%s), under twin classes the handler' % CP,
           '// %s switches to with A_ChangeModel while the player\'s Gun Look (%s) is Cube.' % (C['handler'], C['cvar'])]
    for cls, b in allb:
        if cls not in twins: continue
        p = re.search(r'Path\s+"([^"]+)"', b)
        nb = re.sub(r'Model\s+%s\b' % cls, 'Model %s%s' % (C['twin'], cls), b, count=1)
        if p and p.group(1).startswith(MP):
            folder = p.group(1).rstrip('/'); nb = nb.replace('Path "%s"' % p.group(1), 'Path "%s%s"' % (CP, folder[len(MP):]))
            files = dict(re.findall(r'Model\s+(\d+)\s+"([^"]+)"', b))
            def skin(mm):
                i = mm.group(1); f = files.get(i, '')
                return 'Skin %s "%s"' % (i, f[:-4] + '_cube.png') if f.lower().endswith('.md3') else mm.group(0)
            def sskin(mm):
                i, s_, t = mm.group(1), mm.group(2), mm.group(3); f = files.get(i, '')
                if 'clear' in t or not f.lower().endswith('.md3'): return mm.group(0)
                return 'SurfaceSkin %s %s "%s"' % (i, s_, f[:-4] + '_cube.png')
            nb = re.sub(r'\bSkin\s+(\d+)\s+"[^"]+"', skin, nb)
            nb = re.sub(r'SurfaceSkin\s+(\d+)\s+(\d+)\s+"([^"]+)"', sskin, nb)
        out.append(nb)
    open(os.path.join(tree, C['out_modeldef']), 'w').write('\n'.join(out) + '\n')
    # zscript: the twin classes and the handler
    z = ['// GUN LOOK: GENERATED by tools/cubetwin.py (see its header). Do not edit.']
    for c in twins: z.append('class %s%s : Actor { Default { +NOINTERACTION; +NOBLOCKMAP; } }' % (C['twin'], c))
    cases = '\n'.join('\t\tcase \'%s\': return \'%s%s\';' % (c, C['twin'], c) for c in twins)
    z.append('''
// Swaps each actor that draws a gun model to its cube twin's MODELDEF while the Gun Look is Cube, and back. A player's own
// items follow that player's setting; things in the world (pickups, dropped magazines, parts) follow the first player's.
class %(H)s : EventHandler
{
	int applied[MAXPLAYERS];
	int lastWorld;

	static Name TwinOf(Name c)
	{
		switch (c)
		{
%(cases)s
		}
		return 'None';
	}
	static int LookOf(PlayerInfo p) { let c = CVar.GetCVar('%(cv)s', p); return c ? clamp(c.GetInt(), 0, 1) : 1; }
	static int WorldLook() { for (int i = 0; i < MAXPLAYERS; i++) if (playeringame[i]) return LookOf(players[i]); return 1; }
	static void Apply(Actor a, int look)
	{
		if (!a) return;
		Name t = TwinOf(a.GetClassName());
		if (t == 'None') return;
		a.A_ChangeModel(look ? t : a.GetClassName());
	}

	override void OnRegister() { for (int i = 0; i < MAXPLAYERS; i++) applied[i] = -1; lastWorld = -1; }

	override void WorldThingSpawned(WorldEvent e)
	{
		if (!e.Thing || TwinOf(e.Thing.GetClassName()) == 'None') return;
		let inv = Inventory(e.Thing);
		int look = (inv && inv.Owner && inv.Owner.player) ? LookOf(inv.Owner.player) : WorldLook();
		Apply(e.Thing, look);
	}

	override void WorldTick()
	{
		for (int i = 0; i < MAXPLAYERS; i++)
		{
			if (!playeringame[i] || !players[i].mo) continue;
			int want = LookOf(players[i]);
			// every tic, cheaply: a picked-up item spawned under another setting is put right here
			for (let it = players[i].mo.Inv; it; it = it.Inv)
				if (applied[i] != want || it.GetAge() < 2) Apply(it, want);
			applied[i] = want;
		}
		int w = WorldLook();
		if (w != lastWorld)
		{
			lastWorld = w;
			let ti = ThinkerIterator.Create('Actor');
			Actor a;
			while (a = Actor(ti.Next()))
				if (!(a is 'Inventory') || !Inventory(a).Owner) Apply(a, w);
		}
	}
}
''' % dict(H=C['handler'], cases=cases, cv=C['cvar']))
    zp = os.path.join(tree, C['zscript']); os.makedirs(os.path.dirname(zp), exist_ok=True)
    open(zp, 'w').write('\n'.join(z))
    open(os.path.join(tree, 'GUNLOOK.txt'), 'w').write('\n'.join(report) + '\nworst part box difference: %.2f cubes\ntwin classes: %d\n' % (worst, len(twins)))
    print('twins %d, worst part box difference %.2f cubes' % (len(twins), worst))


if __name__ == '__main__': main()
