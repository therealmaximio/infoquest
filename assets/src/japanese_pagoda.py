# ============================================================================
#  JAPANESE TWO-TIER PAGODA  -  stylized low-poly game asset (Fortnite-like)
#  Blender 4.x  |  Scripting tab -> Open -> Run Script
#  Result: ONE mesh, ONE material, origin at base centre (0,0,0).
#  Roof tiles, the studded door, the whole upper storey (beams, lattice windows)
#  and stone blocks live in a procedural 1024px trim-sheet atlas.
#  NOTE: U coordinate tiles horizontally -> texture Wrap Mode must be "Repeat"
#  (default in Unity / Unreal / Godot).
#  Budget: <= 2500 tris (actual count is printed in the console / Info bar)
# ============================================================================
import bpy
import bmesh
import math
import random
import numpy as np
from mathutils import Vector, Matrix, Euler

# ----------------------------- SETTINGS -------------------------------------
ASSET_NAME = "SM_Japanese_Pagoda"
COLLECTION = "Asset_JapanesePagoda"
TEX_NAME = "T_JapanesePagoda"
MAT_NAME = "M_JapanesePagoda_Atlas"
TRI_BUDGET = 2500
TAPER = 0.03           # cartoon "top-heavy" widening (0 = straight walls)
SEED = 14
TEX = 1024             # atlas size in px (512 is enough for mobile)
STRIP_M = 4.0          # metres of wood per one texture wrap

# Dimensions (metres). Front (door, steps) = -Y
W = D = 3.4            # lower body
Z0, Z1 = 0.50, 2.60    # lower body bottom / top
UP = 1.25              # upper body half size
LOWER_ROOF = [(1.50, 3.26, 0.0), (1.95, 2.97, 0.02), (2.40, 2.80, 0.08), (2.85, 2.76, 0.26)]
UPPER_ROOF = [(0.45, 5.80, 0.0), (1.00, 5.14, 0.0), (1.60, 4.76, 0.05), (2.15, 4.64, 0.28)]


# ----------------------------- SURFACE KINDS --------------------------------
(STONE, PLASTER, DWOOD, RED, RED_ROUND, TILES, TILE_END, RAFTER, GOLD, UPPERWALL, DOOR) = range(11)

# Atlas layout in px for a 1024 sheet (y = 0 is the TOP of the image)
Y_STONE, Y_PLASTER, Y_DWOOD, Y_RED, Y_TILES, Y_TEND, Y_RAFT, Y_GOLD, Y_UPPER, Y_MISC = \
    0, 128, 256, 320, 384, 576, 608, 640, 672, 768
TILE_PX_M = 32 / 0.30

def paint_atlas(seed):
    """Paints base-colour and emission maps (1024 layout, sRGB values)."""
    r = np.random.default_rng(seed)
    S = 1024
    A = np.full((S, S, 3), 0.5, np.float32)
    E = np.zeros((S, S, 3), np.float32)
    f3 = lambda *c: np.array(c, np.float32)

    def noise(h, w, cy, cx):
        gh, gw = h // cy + 2, max(1, w // cx)
        g = r.random((gh, gw)).astype(np.float32)
        yy, xx = np.arange(h) / cy, np.arange(w) / cx
        y0, x0 = np.floor(yy).astype(int), np.floor(xx).astype(int)
        fy, fx = (yy - y0)[:, None], (xx - x0)[None, :]
        fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
        x1, x0, y1 = (x0 + 1) % gw, x0 % gw, y0 + 1
        top = g[y0][:, x0] * (1 - fx) + g[y0][:, x1] * fx
        bot = g[y1][:, x0] * (1 - fx) + g[y1][:, x1] * fx
        return (top * (1 - fy) + bot * fy)[..., None]

    def blocks(y, h, pal, mortar, wmin, wmax, gap=3):
        """One course of stone blocks, tiles in U."""
        A[y:y + h] = f3(*mortar)
        x = start = int(r.integers(0, 80))
        while x < start + S:
            w = min(int(r.integers(wmin, wmax)), start + S - x)
            if start + S - x - w < wmin * 0.6:
                w = start + S - x
            w2, h2 = w - 2 * gap, h - 2 * gap
            blk = np.ones((h2, w2, 3), np.float32) * f3(*pal[int(r.integers(len(pal)))]) * float(r.uniform(0.94, 1.04))
            blk *= np.linspace(1.04, 0.94, h2, dtype=np.float32)[:, None, None] * (0.96 + 0.08 * noise(h2, w2, 8, 8))
            blk[:2] *= 1.10; blk[:, :2] *= 1.06; blk[-2:] *= 0.84; blk[:, -2:] *= 0.90
            for cy, cx in ((slice(0, 2), slice(0, 2)), (slice(0, 2), slice(-2, None)),
                           (slice(-2, None), slice(0, 2)), (slice(-2, None), slice(-2, None))):
                blk[cy, cx] = f3(*mortar)
            A[np.ix_(np.arange(y + gap, y + gap + h2), np.arange(x + gap, x + gap + w2) % S)] = np.clip(blk, 0, 1)
            x += w

    def flat(y, h, col, x0=0, w=S):
        """Flat painted band with a lit top edge and a shaded bottom edge."""
        B = np.ones((h, w, 3), np.float32) * f3(*col) * (0.93 + 0.12 * noise(h, w, 8, 16))
        B[:3] *= 1.18; B[-3:] *= 0.78
        A[y:y + h, x0:x0 + w] = np.clip(B, 0, 1)

    def wood(y_hl, y_end, col):
        """16 px edge-highlight band + grain band."""
        h = y_end - y_hl
        T = f3(*col) * (0.80 + 0.28 * noise(h, S, 2, 128) + 0.14 * noise(h, S, 4, 32))
        T[0:16] *= 1.45
        T[16:21] *= 1.35; T[-5:] *= 1.2
        xs = np.arange(S)
        for _ in range(5):
            y = 24 + int(r.integers(0, h - 32))
            yy = y + np.round(1.5 * np.sin(xs / S * 2 * np.pi * int(r.integers(2, 6)) + float(r.uniform(0, 6)))).astype(int)
            T[yy, xs] *= 0.70
        A[y_hl:y_end] = np.clip(T, 0, 1)

    def terracotta(y, col):
        t = np.linspace(0, 1, 64, dtype=np.float32)[:, None, None]
        P = np.ones((64, S, 3), np.float32) * f3(*col) * (1.10 - 0.28 * t) * (0.94 + 0.10 * noise(64, S, 16, 32))
        P[:6] *= 1.15; P[6:9] *= 0.72; P[40:42] *= 0.80; P[42:44] *= 1.12
        A[y:y + 64] = np.clip(P, 0, 1)

    for c in range(2):
        blocks(c * 64, 64, [(0.72, 0.71, 0.72), (0.66, 0.66, 0.70), (0.76, 0.74, 0.71)], (0.36, 0.35, 0.38), 100, 180)
    P = f3(0.96, 0.96, 0.95) * (0.94 + 0.07 * noise(128, S, 32, 32) + 0.03 * noise(128, S, 8, 8))
    g = np.linspace(0, 1, 128, dtype=np.float32)[:, None, None] ** 3
    A[Y_PLASTER:Y_DWOOD] = np.clip(P * (1 - 0.12 * g * f3(0.7, 0.8, 1.0)), 0, 1)
    wood(Y_DWOOD, Y_RED, (0.20, 0.13, 0.13))
    wood(Y_RED, Y_TILES, (0.84, 0.13, 0.10))

    # --- dark roof tiles, tile ends, red rafters ---
    xs = np.arange(S) % 32
    shape = np.where(np.abs(xs - 16) <= 10, 0.50 + 0.50 * np.sqrt(np.clip(1 - ((xs - 16) / 10.0) ** 2, 0, 1)), 0.30)
    Tl = np.ones((192, S, 3), np.float32) * f3(0.20, 0.20, 0.26) * (0.55 + 0.75 * shape)[None, :, None]
    tone = np.repeat(np.repeat(r.uniform(0.84, 1.14, (6, 32)).astype(np.float32), 32, axis=0), 32, axis=1)
    Tl *= np.where((np.abs(xs - 16) <= 10)[None, :], tone, 1.0)[..., None] * (0.94 + 0.12 * noise(192, S, 16, 16))
    for c in range(6):
        Tl[c * 32:c * 32 + 3] *= 0.50
        Tl[c * 32 + 3:c * 32 + 6] *= 1.22
    A[Y_TILES:Y_TEND] = np.clip(Tl, 0, 1)
    Yg, Xg = np.mgrid[0:32, 0:S]
    d = np.hypot((Xg % 32) - 16, Yg - 16)
    Te = np.ones((32, S, 3), np.float32) * f3(0.09, 0.09, 0.12)
    Te[d < 12] = f3(0.40, 0.41, 0.47); Te[d < 8.5] = f3(0.24, 0.25, 0.31)
    A[Y_TEND:Y_RAFT] = Te
    Rf = np.ones((32, S, 3), np.float32) * f3(0.30, 0.06, 0.06)
    xr = np.arange(S) % 32
    Rf[:, (xr >= 8) & (xr < 22)] = f3(0.86, 0.14, 0.10)
    Rf[:, (xr >= 8) & (xr < 10)] = f3(0.98, 0.30, 0.22)
    A[Y_RAFT:Y_GOLD] = Rf
    flat(Y_GOLD, 32, (0.95, 0.72, 0.22))

    # --- upper storey wall: beams, posts, lattice windows (period 128 px) ---
    Yu, Xu = np.mgrid[0:96, 0:S]
    Uw = np.ones((96, S, 3), np.float32) * f3(0.96, 0.96, 0.95) * (0.96 + 0.05 * noise(96, S, 16, 16))
    xp = Xu % 128
    dark = f3(0.20, 0.13, 0.13)
    lat = (xp >= 18) & (xp < 62) & (Yu >= 18) & (Yu < 78)
    Uw[lat] = f3(0.40, 0.27, 0.22)
    Uw[lat & ((xp % 8) < 4)] = f3(0.16, 0.10, 0.10)
    Uw[(xp < 10) | (Yu < 10) | (Yu >= 86)] = dark
    Uw[(xp >= 14) & (xp < 18) & (Yu >= 14) & (Yu < 82)] = dark
    Uw[(xp >= 62) & (xp < 66) & (Yu >= 14) & (Yu < 82)] = dark
    A[Y_UPPER:Y_MISC] = np.clip(Uw, 0, 1)

    # --- red double door with gold studs and ring handles ---
    Yd, Xd = np.mgrid[0:160, 0:128]
    Dr = np.ones((160, 128, 3), np.float32) * f3(0.84, 0.14, 0.10) * (0.92 + 0.12 * noise(160, 128, 32, 4))
    Dr[(Xd < 7) | (Xd >= 121) | (Yd < 7)] = f3(0.20, 0.13, 0.13)
    Dr[:, 62:66] *= 0.45
    gold = f3(0.97, 0.76, 0.25)
    for sx in (20, 44, 84, 108):
        for sy in range(22, 150, 20):
            Dr[np.hypot(Xd - sx, Yd - sy) < 3.6] = gold
    for hx in (52, 76):
        dh = np.hypot(Xd - hx, Yd - 92)
        Dr[(dh < 9) & (dh > 5)] = gold; Dr[dh < 3] = gold
    A[Y_MISC:Y_MISC + 160, 0:128] = np.clip(Dr, 0, 1)
    return A, E


def make_image(name, arr):
    if TEX != arr.shape[0]:                       # simple box downscale (TEX = 512 / 256)
        k = arr.shape[0] // TEX
        arr = arr.reshape(TEX, k, TEX, k, 3).mean(axis=(1, 3))
    old = bpy.data.images.get(name)
    if old:
        bpy.data.images.remove(old)
    img = bpy.data.images.new(name, TEX, TEX, alpha=False)
    rgba = np.ones((TEX, TEX, 4), np.float32)
    rgba[..., :3] = arr[::-1]                     # Blender's origin is bottom-left
    img.pixels.foreach_set(rgba.ravel())
    img.pack()
    return img


def make_material():
    base, emis = paint_atlas(SEED)
    img_c = make_image(TEX_NAME + "_BaseColor", base)
    img_e = make_image(TEX_NAME + "_Emissive", emis) if emis.max() > 0 else None
    name = MAT_NAME
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (300, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (0, 0)
    tc = nt.nodes.new("ShaderNodeTexImage"); tc.location = (-320, 120); tc.image = img_c
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    nt.links.new(tc.outputs["Color"], bsdf.inputs["Base Color"])
    if img_e:                                     # only assets with glowing parts
        te = nt.nodes.new("ShaderNodeTexImage"); te.location = (-320, -180); te.image = img_e
        for n in ("Emission Color", "Emission"):
            if n in bsdf.inputs:
                nt.links.new(te.outputs["Color"], bsdf.inputs[n]); break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = 2.5
    bsdf.inputs["Roughness"].default_value = 0.85
    for n in ("Specular IOR Level", "Specular"):
        if n in bsdf.inputs:
            bsdf.inputs[n].default_value = 0.2; break
    return mat


# ----------------------------- UV MAPPING (trim sheet) ----------------------
UV_RNG = random.Random(SEED + 1)


def uv_map(part, kind_of):
    """Writes UVs for a finished part (world space, before the cartoon taper).
    kind_of = a kind, or a function face -> kind (mixed parts like the roof)."""
    uvl = part.loops.layers.uv.verify()
    part.normal_update()
    groups = {}
    for f in part.faces:
        groups.setdefault(kind_of(f) if callable(kind_of) else kind_of, []).append(f)

    def put(loop, u_px, y_px):
        loop[uvl].uv = (u_px / 1024.0, 1.0 - y_px / 1024.0)

    def band(y0, y1, t, pad=2.5):                 # t: 0 = bottom of band, 1 = top
        return y1 - pad - min(1.0, max(0.0, t)) * (y1 - y0 - 2 * pad)

    def strip_along(faces, y_hl, y_grain, y_end):  # texture follows the longest edge
        for f in faces:
            e = max(f.edges, key=lambda ed: ed.calc_length())
            ud = (e.verts[1].co - e.verts[0].co).normalized()
            vd = f.normal.cross(ud)
            dv = [l.vert.co.dot(vd) for l in f.loops]
            lo, ext = min(dv), max(max(dv) - min(dv), 1e-4)
            y0, y1 = (y_hl, y_grain) if ext < 0.07 else (y_grain, y_end)   # chamfer = highlight
            fo = UV_RNG.uniform(0, 1024)
            for l, d in zip(f.loops, dv):
                put(l, l.vert.co.dot(ud) / STRIP_M * 1024 + fo, band(y0, y1, (d - lo) / ext))

    def around(faces, y0, y1, px_turn, off):       # cylindrical: U wraps around Z axis
        vs = {v for f in faces for v in f.verts}
        cen = sum((v.co for v in vs), Vector()) / len(vs)
        zs = [v.co.z for v in vs]
        z0, zh = min(zs), max(max(zs) - min(zs), 1e-4)
        for f in faces:
            ang = [math.atan2(l.vert.co.y - cen.y, l.vert.co.x - cen.x) for l in f.loops]
            if max(ang) - min(ang) > math.pi:
                ang = [a + 2 * math.pi if a < 0 else a for a in ang]
            for l, a in zip(f.loops, ang):
                put(l, a / (2 * math.pi) * px_turn + off, band(y0, y1, (l.vert.co.z - z0) / zh, 1.5))

    def fit(faces, x0, y0, w, h):                  # planar fit of the whole group into a tile
        cs = [l.vert.co for f in faces for l in f.loops]
        ext = [max(c[i] for c in cs) - min(c[i] for c in cs) for i in range(3)]
        ua = 0 if ext[0] >= ext[1] else 1
        va = 2 if ext[2] > 1e-3 else 1 - ua
        u0, v0 = min(c[ua] for c in cs), min(c[va] for c in cs)
        for f in faces:
            for l in f.loops:
                c = l.vert.co
                put(l, x0 + 1.5 + (c[ua] - u0) / max(ext[ua], 1e-4) * (w - 3),
                    y0 + 1.5 + (1 - (c[va] - v0) / max(ext[va], 1e-4)) * (h - 3))

    def fit_each(faces, x0, y0, w, h):             # every face gets the whole tile
        for f in faces:
            fit([f], x0, y0, w, h)

    def by_height(faces, y0, y1, off, m=4.0):       # V = height inside the part (top = top of band)
        zs = [v.co.z for f in faces for v in f.verts]
        lo, hh = min(zs), max(max(zs) - min(zs), 1e-4)
        for f in faces:
            n = f.normal
            for l in f.loops:
                c = l.vert.co
                d = c.x if abs(n.x) <= abs(n.y) else c.y
                put(l, d / m * 1024 + off, band(y0, y1, (c.z - lo) / hh, 4.0))

    def masonry(faces, y_top, max_k, course_m, off):   # block courses on walls, pavers on tops
        zs = [v.co.z for f in faces for v in f.verts]
        z0, zh = min(zs), max(max(zs) - min(zs), 1e-4)
        k = max(1, min(max_k, round(zh / course_m)))
        hc = zh / k
        for f in faces:
            n = f.normal
            if abs(n.z) < 0.8:
                for l in f.loops:
                    c = l.vert.co
                    d = c.x if abs(n.y) >= abs(n.x) else c.y + 7.0
                    put(l, d / hc * 64 + off, band(y_top, y_top + k * 64, (c.z - z0) / zh, 1.0))
            else:
                xs = [l.vert.co.x for l in f.loops]; ys = [l.vert.co.y for l in f.loops]
                ex, ey = max(xs) - min(xs), max(ys) - min(ys)
                ext = max(min(ex, ey), 1e-4)
                rows = max(1, min(max_k, round(ext / (course_m * 1.3))))
                for l in f.loops:
                    c = l.vert.co
                    du, dv = (c.x, c.y - min(ys)) if ex >= ey else (c.y, c.x - min(xs))
                    put(l, du / ext * 64 * rows * 0.7 + off, band(y_top, y_top + rows * 64, dv / ext, 1.0))

    for kind, faces in groups.items():
        zs = [v.co.z for f in faces for v in f.verts]
        z0, zh = min(zs), max(max(zs) - min(zs), 1e-4)
        off = UV_RNG.uniform(0, 1024)

        if kind == STONE:
            masonry(faces, Y_STONE, 2, 0.30, off)
        elif kind == PLASTER:
            for f in faces:
                n = f.normal
                for l in f.loops:
                    c = l.vert.co
                    d = c.x if abs(n.y) >= abs(n.x) else c.y + 5.0
                    put(l, d / 8.0 * 1024, band(Y_PLASTER, Y_DWOOD, (c.z - z0) / zh))
        elif kind == DWOOD:
            strip_along(faces, Y_DWOOD, Y_DWOOD + 16, Y_RED)
        elif kind == RED:
            strip_along(faces, Y_RED, Y_RED + 16, Y_TILES)
        elif kind == RED_ROUND:
            around(faces, Y_RED + 20, Y_TILES - 6, 256, off)
        elif kind == TILES:                        # columns run down the slope of each side
            ms = [max(abs(v.co.x), abs(v.co.y)) for f in faces for v in f.verts]
            m0, mh = min(ms), max(max(ms) - min(ms), 1e-4)
            for f in faces:
                n = f.normal
                for l in f.loops:
                    c = l.vert.co
                    d = c.x if abs(n.y) >= abs(n.x) else c.y
                    put(l, d * TILE_PX_M, band(Y_TILES, Y_TEND, 1 - (max(abs(c.x), abs(c.y)) - m0) / mh, 0.5))
        elif kind == TILE_END:
            for f in faces:
                n = f.normal
                fz = [l.vert.co.z for l in f.loops]
                for l in f.loops:
                    c = l.vert.co
                    d = c.x if abs(n.y) >= abs(n.x) else c.y
                    put(l, d * TILE_PX_M, band(Y_TEND, Y_RAFT, 1.0 if c.z > sum(fz) / len(fz) else 0.0, 1.0))
        elif kind == RAFTER:
            ms = [max(abs(v.co.x), abs(v.co.y)) for f in faces for v in f.verts]
            m0, mh = min(ms), max(max(ms) - min(ms), 1e-4)
            for f in faces:
                for l in f.loops:
                    c = l.vert.co
                    d = c.x if abs(c.y) >= abs(c.x) else c.y
                    put(l, d * TILE_PX_M * 1.5, band(Y_RAFT, Y_GOLD, (max(abs(c.x), abs(c.y)) - m0) / mh))
        elif kind == GOLD:
            for f in faces:
                fit([f], 16 + UV_RNG.randint(0, 20) * 40, Y_GOLD, 40, 32)
        elif kind == UPPERWALL:                    # 3 painted bays per side
            for f in faces:
                n = f.normal
                for l in f.loops:
                    c = l.vert.co
                    d = c.x if abs(n.y) >= abs(n.x) else c.y
                    put(l, (d + UP) / (2 * UP) * 384, band(Y_UPPER, Y_MISC, (c.z - z0) / zh, 0.5))
        else:                                      # DOOR
            fit(faces, 0, Y_MISC, 128, 160)

# ----------------------------- GEOMETRY HELPERS -----------------------------
BM = bmesh.new()       # the whole house is built in one bmesh (no bpy.ops)
BM.loops.layers.uv.new("UVMap")
AXES = {"+X": Vector((1, 0, 0)), "-X": Vector((-1, 0, 0)),
        "+Y": Vector((0, 1, 0)), "-Y": Vector((0, -1, 0)),
        "+Z": Vector((0, 0, 1)), "-Z": Vector((0, 0, -1))}


def commit(part, kind, matrix=None, smooth=False):
    """UV-map a finished part and move it into the main bmesh."""
    if matrix is not None:
        part.transform(matrix)
    for f in part.faces:
        f.smooth = smooth
    uv_map(part, kind)
    tmp = bpy.data.meshes.new("_tmp_part")
    part.to_mesh(tmp)
    tmp.uv_layers[0].name = "UVMap"
    part.free()
    BM.from_mesh(tmp)
    bpy.data.meshes.remove(tmp)


def kill(part, test):
    """Delete hidden faces (never seen by the player)."""
    part.normal_update()
    dead = [f for f in part.faces if test(f)]
    if dead:
        bmesh.ops.delete(part, geom=dead, context='FACES')


def box(size, loc, kind, rot=(0, 0, 0), bevel=0.0, bevel_axis=None,
        drop=(), drop_thr=0.9, parent=None, smooth=False):
    """Box with optional 1-segment bevel. `drop` = local sides to delete."""
    p = bmesh.new()
    bmesh.ops.create_cube(p, size=1.0)
    for v in p.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    if bevel > 0:
        edges = p.edges[:]
        if bevel_axis:
            i = "XYZ".index(bevel_axis)
            edges = [e for e in edges
                     if abs((e.verts[1].co - e.verts[0].co).normalized()[i]) > 0.99]
        bmesh.ops.bevel(p, geom=edges, offset=bevel, offset_type='OFFSET',
                        segments=1, profile=0.5, affect='EDGES')
    if drop:
        kill(p, lambda f: any(f.normal.dot(AXES[d]) > drop_thr for d in drop))
    m = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4()
    if parent is not None:
        m = parent @ m
    commit(p, kind, m, smooth)


def poly(part, coords, want_normal):
    """Single face with a guaranteed normal direction."""
    f = part.faces.new([part.verts.new(c) for c in coords])
    f.normal_update()
    if f.normal.dot(want_normal) < 0:
        f.normal_flip()
    return f


def loft(rings):
    """Closed solid from a list of profile rings (lists of Vector)."""
    p = bmesh.new()
    vr = [[p.verts.new(c) for c in ring] for ring in rings]
    n = len(rings[0])
    for a, b in zip(vr, vr[1:]):
        for i in range(n):
            j = (i + 1) % n
            p.faces.new((a[i], a[j], b[j], b[i]))
    p.faces.new(vr[0])
    p.faces.new(vr[-1][::-1])
    bmesh.ops.recalc_face_normals(p, faces=p.faces[:])
    return p


def face_center(f):
    return f.calc_center_median()


# Local frames of the 4 walls: x = along the wall, -Y = outwards, y=0 = surface
WALL_FRONT = Matrix.Translation((0, -D / 2, 0))
WALL_BACK = Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation((0, -D / 2, 0))
WALL_RIGHT = Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Translation((0, -W / 2, 0))
WALL_LEFT = Matrix.Rotation(-math.pi / 2, 4, 'Z') @ Matrix.Translation((0, -W / 2, 0))
HIDE = ("+Y", "+X", "-X")                # beam faces that are never visible


# ----------------------------- BUILD PARTS ----------------------------------
def hip_skirt(rings, thick, cx=0.0, cy=0.0):
    """4-sided curved roof skirt with lifted corners.
    rings = [(half_size, z, corner_lift), ...] from the top (inner) to the eave (outer)."""
    def pts(h, z, lift):
        sq = [(h, -h, 1), (h, 0, 0), (h, h, 1), (0, h, 0), (-h, h, 1), (-h, 0, 0), (-h, -h, 1), (0, -h, 0)]
        return [Vector((cx + x, cy + y, z + lift * c)) for x, y, c in sq]
    p = bmesh.new()
    top = [[p.verts.new(c) for c in pts(*r)] for r in rings]
    h, z, l = rings[-1]
    bot = [p.verts.new(c - Vector((0, 0, thick))) for c in pts(h, z, l)]
    inn = [p.verts.new(c) for c in pts(rings[0][0], z - thick, 0)]
    for a, b in list(zip(top, top[1:])) + [(top[-1], bot), (bot, inn)]:
        for i in range(8):
            j = (i + 1) % 8
            p.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(p, faces=p.faces[:])
    p.normal_update()
    p.faces.ensure_lookup_table()
    if p.faces[0].normal.z < 0:
        bmesh.ops.reverse_faces(p, faces=p.faces[:])
        p.normal_update()
    return p


def lathe(profile, x, y, z, sides):
    rings = [[Vector((x + rad * math.cos(2 * math.pi * a / sides),
                      y + rad * math.sin(2 * math.pi * a / sides), z + h)) for a in range(sides)]
             for h, rad in profile]
    return loft(rings)


def tube(p0, p1, radius, sides):
    p0, p1 = Vector(p0), Vector(p1)
    d = (p1 - p0).normalized()
    a = d.orthogonal().normalized()
    b = d.cross(a)
    ring = lambda c: [c + radius * (a * math.cos(2 * math.pi * i / sides) + b * math.sin(2 * math.pi * i / sides))
                      for i in range(sides)]
    return loft([ring(p0), ring(p1)])


def roof(rings):
    """Tiled skirt + gold hip ridges + gold corner caps."""
    p = hip_skirt(rings, 0.12)
    commit(p, lambda f: TILES if f.normal.z > 0.25 else (RAFTER if f.normal.z < -0.25 else TILE_END), smooth=True)
    (h0, z0, l0), (h1, z1, l1) = rings[0], rings[-1]
    for sx in (-1, 1):
        for sy in (-1, 1):
            commit(tube((sx * h0, sy * h0, z0 + 0.04), (sx * (h1 + 0.02), sy * (h1 + 0.02), z1 + l1 + 0.05), 0.085, 4), GOLD)
            box((0.34, 0.34, 0.20), (sx * h1, sy * h1, z1 + l1 + 0.02), GOLD, rot=(0, 0, math.pi / 4), bevel=0.04)


def build_base():
    box((5.7, 5.7, Z0), (0, 0, Z0 / 2), STONE, bevel=0.07, drop=("-Z",))
    box((1.7, 0.70, 0.17), (0, -3.2, 0.085), STONE, drop=("-Z", "+Y"))
    box((1.7, 0.35, 0.17), (0, -3.025, 0.255), STONE, drop=("-Z", "+Y"))


def build_lower():
    box((W, D, Z1 - Z0), (0, 0, (Z0 + Z1) / 2), PLASTER, drop=("+Z", "-Z"))
    for wall in (WALL_FRONT, WALL_BACK, WALL_RIGHT, WALL_LEFT):
        front = wall is WALL_FRONT
        for z, h in ((Z0 + 0.12, 0.24), (2.48, 0.24)):
            box((W, 0.14, h), (0, -0.05, z), DWOOD, drop=HIDE, parent=wall)
        for s in (-1, 1):
            box((0.16, 0.14, Z1 - Z0), (s * 0.72, -0.05, (Z0 + Z1) / 2), DWOOD, drop=("+Y", "+Z", "-Z"), parent=wall)
            box((0.98, 0.12, 0.14), (s * 1.21, -0.04, 1.25), DWOOD, drop=HIDE, parent=wall)
        if not front:
            box((1.28, 0.12, 0.14), (0, -0.04, 1.25), DWOOD, drop=HIDE, parent=wall)
    p = bmesh.new()                                                    # painted studded door
    y = -D / 2 - 0.03
    poly(p, [Vector((-0.64, y, Z0)), Vector((0.64, y, Z0)), Vector((0.64, y, 2.36)), Vector((-0.64, y, 2.36))],
         Vector((0, -1, 0)))
    commit(p, DOOR)
    for sx in (-1, 1):                                                 # red lacquered corner columns
        for sy in (-1, 1):
            x, y = sx * 2.0, sy * 2.0
            box((0.62, 0.62, 0.16), (x, y, Z0 + 0.08), STONE, drop=("-Z",))
            p = lathe([(0, 0.24), (0.50, 0.37), (1.0, 0.25), (1.5, 0.36), (2.05, 0.24)], x, y, Z0 + 0.16, 6)
            kill(p, lambda f: abs(f.normal.z) > 0.9)
            commit(p, RED_ROUND, smooth=True)


def build_balcony():
    zf = LOWER_ROOF[0][1] - 0.06
    box((3.56, 3.56, 0.14), (0, 0, zf + 0.07), RED, drop=("-Z",))
    for i in range(4):
        m = Matrix.Rotation(i * math.pi / 2, 4, 'Z') @ Matrix.Translation((0, -1.70, zf + 0.14))
        for z, h in ((0.50, 0.07), (0.27, 0.05)):
            box((3.4, 0.06, h), (0, 0, z), RED, drop=("+X", "-X"), parent=m)
        for x in (-0.85, 0.0, 0.85):
            box((0.06, 0.06, 0.50), (x, 0, 0.25), RED, drop=("+Z", "-Z"), parent=m)
        box((0.11, 0.11, 0.62), (1.70, 0, 0.31), RED, drop=("-Z",), parent=m)
    z0, z1 = zf + 0.14, UPPER_ROOF[-1][1]
    box((2 * UP, 2 * UP, z1 - z0), (0, 0, (z0 + z1) / 2), UPPERWALL, drop=("+Z", "-Z"))   # fully painted storey


def build_top():
    h, z, _ = UPPER_ROOF[0]
    box((2 * h + 0.5, 0.40, 0.32), (0, 0, z + 0.08), GOLD, bevel=0.06)
    box((2 * h + 0.1, 2 * h + 0.1, 0.10), (0, 0, z), GOLD, drop=("-Z",))
    p = lathe([(0, 0.13), (0.16, 0.17), (0.30, 0.08), (0.46, 0.15), (0.62, 0.07), (0.78, 0.12), (1.5, 0.012)], 0, 0, z + 0.24, 6)
    kill(p, lambda f: f.normal.z < -0.9)
    commit(p, GOLD, smooth=True)


# ----------------------------- SCENE HELPERS --------------------------------
def prepare_collection():
    if bpy.context.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    col = bpy.data.collections.get(COLLECTION)
    if col is None:
        col = bpy.data.collections.new(COLLECTION)
        bpy.context.scene.collection.children.link(col)
    for ob in list(col.objects):          # only this asset's collection is cleared
        data = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        if data and data.users == 0:
            bpy.data.meshes.remove(data)
    return col


def finalize(col):
    # cartoon taper: everything gets slightly wider towards the top
    top = max(v.co.z for v in BM.verts)
    for v in BM.verts:
        k = 1.0 + TAPER * (v.co.z / top)
        v.co.x *= k
        v.co.y *= k
    # centre on X/Y, base exactly on Z = 0  ->  origin = centre of the base
    xs, ys, zs = zip(*[v.co for v in BM.verts])
    off = Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(zs)))
    for v in BM.verts:
        v.co -= off
    # smooth-shaded parts keep crisp silhouettes (= Shade Auto Smooth 50 deg)
    limit = math.radians(50)
    for e in BM.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > limit:
            e.smooth = False

    me = bpy.data.meshes.new(ASSET_NAME)
    BM.to_mesh(me)
    BM.free()
    me.materials.append(make_material())
    if hasattr(me, "use_auto_smooth"):    # Blender 4.0 only
        me.use_auto_smooth = True
        me.auto_smooth_angle = math.pi
    me.update()

    ob = bpy.data.objects.new(ASSET_NAME, me)
    col.objects.link(ob)
    for o in bpy.context.view_layer.objects:
        if o is not None:
            o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    me.calc_loop_triangles()
    tris = len(me.loop_triangles)
    msg = "%s: %d tris (budget %d), %d verts, %d material, atlas %dpx" % (
        ASSET_NAME, tris, TRI_BUDGET, len(me.vertices), len(me.materials), TEX)
    print(("OK  " if tris <= TRI_BUDGET else "OVER BUDGET  ") + msg)
    return ob


def main():
    col = prepare_collection()
    build_base()
    build_lower()
    roof(LOWER_ROOF)
    build_balcony()
    roof(UPPER_ROOF)
    build_top()
    return finalize(col)


house = main()


# ----------------------------- QUICK EXPORT ---------------------------------
# Save the .blend first (files go next to it), then uncomment the last lines.
def export_asset(obj, fmt="FBX"):
    folder = bpy.path.abspath("//")
    for n in (TEX_NAME + "_BaseColor", TEX_NAME + "_Emissive"):     # textures as PNG
        img = bpy.data.images.get(n)
        if img is None:
            continue
        img.filepath_raw = folder + n + ".png"
        img.file_format = 'PNG'
        img.save()
    for o in bpy.context.view_layer.objects:
        if o is not None:
            o.select_set(False)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    if fmt == "FBX":      # Unreal / Unity
        bpy.ops.export_scene.fbx(filepath=folder + obj.name + ".fbx", use_selection=True,
                                 object_types={'MESH'}, mesh_smooth_type='FACE',
                                 use_triangles=True, apply_scale_options='FBX_SCALE_ALL',
                                 axis_forward='-Z', axis_up='Y', bake_anim=False,
                                 path_mode='COPY', embed_textures=True)
    else:                 # GLB: Godot / web / Roblox (textures are embedded)
        bpy.ops.export_scene.gltf(filepath=folder + obj.name + ".glb", export_format='GLB',
                                  use_selection=True, export_apply=True)
    print("Exported to", folder)


# export_asset(house, "FBX")
# export_asset(house, "GLB")
