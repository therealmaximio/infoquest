# ============================================================================
#  JAPANESE TEA HOUSE (MINKA)  -  stylized low-poly game asset (Fortnite-like)
#  Blender 4.x  |  Scripting tab -> Open -> Run Script
#  Result: ONE mesh, ONE material, origin at base centre (0,0,0).
#  Roof tiles, shoji lattice, rafters, planks, wood grain and stone are PAINTED
#  into a procedural 1024px trim-sheet atlas instead of being modelled.
#  NOTE: U coordinate tiles horizontally -> texture Wrap Mode must be "Repeat"
#  (default in Unity / Unreal / Godot).
#  Budget: <= 1800 tris (actual count is printed in the console / Info bar)
# ============================================================================
import bpy
import bmesh
import math
import random
import numpy as np
from mathutils import Vector, Matrix, Euler

# ----------------------------- SETTINGS -------------------------------------
ASSET_NAME = "SM_Japanese_TeaHouse"
COLLECTION = "Asset_JapaneseTeaHouse"
TEX_NAME = "T_JapaneseHouse"
TRI_BUDGET = 1800
ADD_LANTERNS = True    # 4 paper lanterns on brackets
ADD_STONES = True      # river stones along the walls
TAPER = 0.05           # cartoon "top-heavy" widening (0 = straight walls)
SEED = 11              # change for another stone layout / tile tones
TEX = 1024             # atlas size in px (512 is enough for mobile)

# House dimensions (metres). Front (shoji door + deck) = -Y, gables = +-X
W, D = 5.0, 3.6
Z0 = 0.30                               # top of the stone base / wall bottom
EAVE_Y = 2.55                           # roof half-span (walls end at D/2)
LX = W / 2 + 0.55                       # roof half-length (gable overhang)
RT = 0.14                               # roof slab thickness
YS = [0.0, 0.6, 1.2, D / 2, 2.2, EAVE_Y]            # profile stations (half)
YF = [-y for y in reversed(YS[1:])] + YS             # full profile, 11 points


def roof_top(y):
    """Concave Japanese roof curve with a small flick at the eave."""
    s = abs(y) / EAVE_Y
    return 3.9 - 1.55 * s - 0.88 * s * (1 - s) + (0.06 if s > 0.99 else 0.0)


def lift(x, y):
    """Corners of the roof sweep upwards (piecewise linear along X)."""
    a, s = abs(x), abs(y) / EAVE_Y
    k = 0.05 * a / (0.55 * LX) if a <= 0.55 * LX else 0.05 + 0.37 * (a - 0.55 * LX) / (0.45 * LX)
    return k * (0.35 + 0.65 * s)


# ----------------------------- SURFACE KINDS --------------------------------
(STONE, PLASTER, TIMBER, TILES, TILE_END, RAFTER, RIDGE, ROCK,
 DECK, SHOJI, LANTERN, DARK) = range(12)

# Atlas layout in px for a 1024 sheet (y = 0 is the TOP of the image)
Y_STONE, Y_PLASTER, Y_HL, Y_GRAIN = 0, 128, 288, 304        # cobble | plaster | navy timber
Y_TILES, Y_TEND, Y_RAFT, Y_RIDGE = 368, 560, 592, 624       # roof tiles | tile ends | rafters | ridge
Y_ROCK, Y_PLANK, Y_OHL, Y_OGRAIN = 672, 736, 800, 816       # river rock | deck planks | orange wood
Y_MISC = 864                                                # shoji | lantern | dark
X_SHOJI, X_LANT, X_DARK = 0, 256, 352
TILE_PX_M = 32 / 0.30                                       # one roof tile column = 0.30 m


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

    # --- cobble stone base (2 courses) ---
    mortar = f3(0.19, 0.19, 0.21)
    pal = [(0.50, 0.49, 0.50), (0.57, 0.50, 0.43), (0.42, 0.45, 0.50), (0.47, 0.46, 0.42)]
    A[Y_STONE:Y_PLASTER] = mortar
    for row in range(2):
        x = start = int(r.integers(0, 80))
        while x < start + S:
            w = min(int(r.integers(80, 150)), start + S - x)
            if start + S - x - w < 50:
                w = start + S - x
            w2 = w - 6
            blk = np.ones((58, w2, 3), np.float32) * f3(*pal[int(r.integers(4))]) * float(r.uniform(0.9, 1.1))
            blk *= np.linspace(1.08, 0.92, 58, dtype=np.float32)[:, None, None] * (0.95 + 0.1 * noise(58, w2, 8, 8))
            blk[:2] *= 1.16; blk[:, :2] *= 1.10; blk[-2:] *= 0.80; blk[:, -2:] *= 0.86
            for cy, cx in ((slice(0, 3), slice(0, 3)), (slice(0, 3), slice(-3, None)),
                           (slice(-3, None), slice(0, 3)), (slice(-3, None), slice(-3, None))):
                blk[cy, cx] = mortar
            A[np.ix_(np.arange(row * 64 + 3, row * 64 + 61), np.arange(x + 3, x + 3 + w2) % S)] = np.clip(blk, 0, 1)
            x += w

    # --- white plaster ---
    P = f3(0.95, 0.95, 0.93) * (0.94 + 0.07 * noise(160, S, 32, 32) + 0.03 * noise(160, S, 8, 8))
    g = np.linspace(0, 1, 160, dtype=np.float32)[:, None, None] ** 3
    A[Y_PLASTER:Y_HL] = np.clip(P * (1 - 0.14 * g * f3(0.7, 0.8, 1.0)), 0, 1)

    # --- wood strips: highlight band + grain band (navy timber, orange wood) ---
    def wood(y_hl, y_end, col):
        h = y_end - y_hl
        T = f3(*col) * (0.80 + 0.28 * noise(h, S, 2, 128) + 0.14 * noise(h, S, 4, 32))
        T[0:16] *= 1.6
        T[16:21] *= 1.5; T[-5:] *= 1.3                       # worn edges of every beam
        xs = np.arange(S)
        for _ in range(5):
            y = 24 + int(r.integers(0, h - 32))
            yy = y + np.round(1.5 * np.sin(xs / S * 2 * np.pi * int(r.integers(2, 6)) + float(r.uniform(0, 6)))).astype(int)
            T[yy, xs] *= 0.70
        A[y_hl:y_end] = np.clip(T, 0, 1)
    wood(Y_HL, Y_TILES, (0.15, 0.18, 0.31))
    wood(Y_OHL, Y_MISC, (0.66, 0.37, 0.18))

    # --- roof tiles: round tiles in columns, 6 overlapping courses ---
    xs = np.arange(S) % 32
    shape = np.where(np.abs(xs - 16) <= 10, 0.50 + 0.50 * np.sqrt(np.clip(1 - ((xs - 16) / 10.0) ** 2, 0, 1)), 0.30)
    round_mask = (np.abs(xs - 16) <= 10)
    Tl = np.ones((192, S, 3), np.float32) * f3(0.21, 0.22, 0.26) * (0.55 + 0.75 * shape)[None, :, None]
    tone = r.uniform(0.84, 1.14, (6, 32)).astype(np.float32)
    tone = np.repeat(np.repeat(tone, 32, axis=0), 32, axis=1)
    Tl *= np.where(round_mask[None, :], tone, 1.0)[..., None]
    Tl *= 0.94 + 0.12 * noise(192, S, 16, 16)
    for c in range(6):
        Tl[c * 32:c * 32 + 3] *= 0.50                         # shadow under the upper tile
        Tl[c * 32 + 3:c * 32 + 6] *= 1.22                     # lit lip
        Tl[c * 32 + 28:c * 32 + 32] *= 0.86
    A[Y_TILES:Y_TEND] = np.clip(Tl, 0, 1)

    # --- round tile ends along the eave ---
    Yg, Xg = np.mgrid[0:32, 0:S]
    d = np.hypot((Xg % 32) - 16, Yg - 16)
    Te = np.ones((32, S, 3), np.float32) * f3(0.09, 0.09, 0.12)
    Te[d < 12] = f3(0.42, 0.43, 0.48)
    Te[d < 8.5] = f3(0.26, 0.27, 0.32)
    Te[d < 3] = f3(0.36, 0.37, 0.42)
    A[Y_TEND:Y_RAFT] = Te

    # --- rafters under the eaves ---
    Rf = np.ones((32, S, 3), np.float32) * f3(0.15, 0.09, 0.09)
    xr = np.arange(S) % 32
    Rf[:, (xr >= 8) & (xr < 22)] = f3(0.74, 0.34, 0.16)
    Rf[:, (xr >= 8) & (xr < 10)] = f3(0.90, 0.48, 0.24)
    Rf[:, (xr >= 19) & (xr < 22)] = f3(0.50, 0.22, 0.11)
    A[Y_RAFT:Y_RIDGE] = Rf

    # --- ridge: row of stacked round tiles ---
    yy = np.arange(48)
    cyl = (0.55 + 0.6 * np.sqrt(np.clip(1 - ((yy - 20) / 26.0) ** 2, 0, 1)))[:, None, None]
    Rd = np.ones((48, S, 3), np.float32) * f3(0.19, 0.20, 0.24) * cyl
    Rd *= np.repeat(r.uniform(0.86, 1.12, S // 64).astype(np.float32), 64)[None, :, None]
    xc = np.arange(S) % 64
    Rd[:, xc < 3] *= 0.45; Rd[:, (xc >= 3) & (xc < 6)] *= 1.25
    Rd[30:33] *= 0.6; Rd[33:35] *= 1.15
    A[Y_RIDGE:Y_ROCK] = np.clip(Rd, 0, 1)

    # --- river rock: mottled, lit top, mossy bottom ---
    n1, n2 = noise(64, S, 16, 32), noise(64, S, 8, 8)
    Rk = f3(0.60, 0.58, 0.58) * (1 - n1) + f3(0.68, 0.58, 0.50) * n1
    Rk *= 0.90 + 0.18 * n2
    t = np.linspace(0, 1, 64, dtype=np.float32)[:, None, None]
    Rk *= 1.12 - 0.30 * t
    moss = np.clip((t - 0.62) * 3.0, 0, 1) * (0.4 + 0.6 * noise(64, S, 8, 16))
    Rk = Rk * (1 - moss) + f3(0.42, 0.50, 0.28) * moss
    A[Y_ROCK:Y_PLANK] = np.clip(Rk, 0, 1)

    # --- deck planks (one plank = 64 px) ---
    Pk = np.ones((64, S, 3), np.float32) * f3(0.76, 0.45, 0.22)
    Pk *= np.repeat(r.uniform(0.86, 1.10, S // 64).astype(np.float32), 64)[None, :, None]
    Pk *= 0.90 + 0.20 * noise(64, S, 32, 2)
    xp = np.arange(S) % 64
    Pk[:, xp < 3] *= 0.40; Pk[:, (xp >= 3) & (xp < 6)] *= 1.18
    A[Y_PLANK:Y_OHL] = np.clip(Pk, 0, 1)

    # --- shoji: glowing paper + wooden lattice (8 x 5 cells of 32 px) ---
    Ys, Xs = np.mgrid[0:160, 0:256]
    d = np.clip(np.hypot((Xs - 128) / 170.0, (Ys - 80) / 120.0), 0, 1)[..., None]
    paper = f3(1.0, 0.88, 0.58) * (1 - d) + f3(0.98, 0.60, 0.24) * d
    paper *= np.repeat(np.repeat(r.uniform(0.93, 1.05, (5, 8)).astype(np.float32), 32, 0), 32, 1)[..., None]
    paper = np.clip(paper, 0, 1)
    line = ((Xs % 32 < 2) | (Xs % 32 >= 30) | (Ys % 32 < 2) | (Ys % 32 >= 30))
    sh, em = paper.copy(), paper.copy()
    sh[line] = f3(0.52, 0.27, 0.14); em[line] = 0.0
    A[Y_MISC:Y_MISC + 160, X_SHOJI:X_SHOJI + 256] = sh
    E[Y_MISC:Y_MISC + 160, X_SHOJI:X_SHOJI + 256] = em

    # --- paper lantern: ribs, dark caps (painted) ---
    v = np.abs(np.linspace(-1, 1, 160, dtype=np.float32))[:, None, None]
    L = np.ones((160, 96, 3), np.float32) * (f3(1.0, 0.93, 0.74) * (1 - v) + f3(1.0, 0.66, 0.30) * v)
    Le = L.copy()
    for y in range(24, 140, 14):
        L[y:y + 2] *= 0.84
    L[:16] = f3(0.14, 0.13, 0.15); L[-16:] = f3(0.14, 0.13, 0.15)
    Le[:16] = 0.0; Le[-16:] = 0.0
    A[Y_MISC:Y_MISC + 160, X_LANT:X_LANT + 96] = L
    E[Y_MISC:Y_MISC + 160, X_LANT:X_LANT + 96] = Le
    A[Y_MISC:Y_MISC + 160, X_DARK:X_DARK + 32] = (0.06, 0.05, 0.06)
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
    img_e = make_image(TEX_NAME + "_Emissive", emis)
    name = "M_JapaneseHouse_Atlas"
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (300, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (0, 0)
    tc = nt.nodes.new("ShaderNodeTexImage"); tc.location = (-320, 120); tc.image = img_c
    te = nt.nodes.new("ShaderNodeTexImage"); te.location = (-320, -180); te.image = img_e
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    nt.links.new(tc.outputs["Color"], bsdf.inputs["Base Color"])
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

    def strip_along(faces, y_hl, y_grain, y_end):  # grain follows the longest edge
        for f in faces:
            e = max(f.edges, key=lambda ed: ed.calc_length())
            ud = (e.verts[1].co - e.verts[0].co).normalized()
            vd = f.normal.cross(ud)
            dv = [l.vert.co.dot(vd) for l in f.loops]
            lo, ext = min(dv), max(max(dv) - min(dv), 1e-4)
            y0, y1 = (y_hl, y_grain) if ext < 0.07 else (y_grain, y_end)   # chamfer = highlight
            fo = UV_RNG.uniform(0, 1024)
            for l, d in zip(f.loops, dv):
                put(l, l.vert.co.dot(ud) / 4.0 * 1024 + fo, band(y0, y1, (d - lo) / ext))

    for kind, faces in groups.items():
        zs = [v.co.z for f in faces for v in f.verts]
        z0, zh = min(zs), max(max(zs) - min(zs), 1e-4)
        off = UV_RNG.uniform(0, 1024)

        if kind == STONE:
            k = max(1, min(2, round(zh / 0.3)))
            hc = zh / k
            for f in faces:
                n = f.normal
                if abs(n.z) < 0.8:
                    for l in f.loops:
                        c = l.vert.co
                        d = c.x if abs(n.y) >= abs(n.x) else c.y + 7.0
                        put(l, d / hc * 64 + off, band(0, k * 64, (c.z - z0) / zh, 1.0))
                else:
                    xs = [l.vert.co.x for l in f.loops]; ys = [l.vert.co.y for l in f.loops]
                    ex, ey = max(xs) - min(xs), max(ys) - min(ys)
                    for l in f.loops:
                        c = l.vert.co
                        du, dv, ext = (c.x, c.y - min(ys), ey) if ex >= ey else (c.y, c.x - min(xs), ex)
                        put(l, du / max(ext, 1e-4) * 60 + off, band(0, 64, dv / max(ext, 1e-4)))

        elif kind == PLASTER:
            zb, zt = Z0 - 0.05, roof_top(0) + 0.2
            for f in faces:
                n = f.normal
                for l in f.loops:
                    c = l.vert.co
                    d = c.x if abs(n.y) >= abs(n.x) else c.y + 5.0
                    put(l, d / 8.0 * 1024, band(Y_PLASTER, Y_HL, (c.z - zb) / (zt - zb)))

        elif kind == TIMBER:
            strip_along(faces, Y_HL, Y_GRAIN, Y_TILES)

        elif kind == TILES:                        # columns run down the slope
            for f in faces:
                for l in f.loops:
                    c = l.vert.co
                    put(l, c.x * TILE_PX_M, band(Y_TILES, Y_TEND, 1 - abs(c.y) / EAVE_Y, 0.5))

        elif kind == TILE_END:                     # same phase as the tile columns
            for f in faces:
                fz = [l.vert.co.z for l in f.loops]
                for l in f.loops:
                    c = l.vert.co
                    put(l, c.x * TILE_PX_M, band(Y_TEND, Y_RAFT, 1.0 if c.z > sum(fz) / len(fz) else 0.0, 1.0))

        elif kind == RAFTER:
            for f in faces:
                for l in f.loops:
                    c = l.vert.co
                    put(l, c.x * TILE_PX_M * 1.5, band(Y_RAFT, Y_RIDGE, abs(c.y) / EAVE_Y))

        elif kind == RIDGE:
            strip_along(faces, Y_RIDGE, Y_RIDGE, Y_ROCK)

        elif kind == ROCK:
            for f in faces:
                for l in f.loops:
                    c = l.vert.co
                    put(l, (c.x + c.y) * 150 + off, band(Y_ROCK, Y_PLANK, (c.z - z0) / zh, 3.0))

        elif kind == DECK:                         # tops = planks, sides = orange grain
            tops = [f for f in faces if f.normal.z > 0.8]
            strip_along([f for f in faces if f.normal.z <= 0.8], Y_OHL, Y_OGRAIN, Y_MISC)
            for f in tops:
                ys = [l.vert.co.y for l in f.loops]
                for l in f.loops:
                    c = l.vert.co
                    put(l, c.x / 0.30 * 64 + off, band(Y_PLANK, Y_OHL, (c.y - min(ys)) / (max(ys) - min(ys))))

        elif kind == SHOJI:                        # whole lattice cells, never cut
            for f in faces:
                xs = [l.vert.co.x for l in f.loops]; ys = [l.vert.co.y for l in f.loops]
                fz = [l.vert.co.z for l in f.loops]
                hx = xs if max(xs) - min(xs) > max(ys) - min(ys) else ys
                wd, ht = max(hx) - min(hx), max(fz) - min(fz)
                cols = max(1, min(8, round(wd / 0.325)))
                rows = max(1, min(5, round(ht / 0.31)))
                for l, h, z in zip(f.loops, hx, fz):
                    put(l, X_SHOJI + 1 + (h - min(hx)) / wd * (cols * 32 - 2),
                        Y_MISC + 1 + (1 - (z - min(fz)) / ht) * (rows * 32 - 2))

        elif kind == LANTERN:
            vs = {v for f in faces for v in f.verts}
            cen = sum((v.co for v in vs), Vector()) / len(vs)
            for f in faces:
                for l in f.loops:
                    c = l.vert.co
                    n = (c - cen).normalized()
                    put(l, X_LANT + 48 + n.x * 30, band(Y_MISC, Y_MISC + 160, (c.z - z0) / zh, 1.0))

        else:                                      # DARK
            for f in faces:
                for i, l in enumerate(f.loops):
                    put(l, X_DARK + 10 + 10 * (i % 2), Y_MISC + 40 + 20 * (i // 2))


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
def build_base():
    box((W + 0.16, D + 0.16, Z0 + 0.02), (0, 0, (Z0 + 0.02) / 2), STONE,
        bevel=0.05, drop=("-Z",))


def build_walls():
    # the wall top follows the curved, lifted roof -> no gaps under the eaves
    rings = []
    for x in (-W / 2, -0.55 * LX, 0.0, 0.55 * LX, W / 2):
        prof = [(-D / 2, Z0 - 0.05), (D / 2, Z0 - 0.05)]
        prof += [(y, roof_top(y) - RT + lift(x, y) - 0.01) for y in reversed(YF[2:-2])]
        rings.append([Vector((x, y, z)) for y, z in prof])
    p = loft(rings)
    kill(p, lambda f: f.normal.z < -0.9 or f.normal.z > 0.3)
    commit(p, PLASTER)


def shoji(wall, x0, x1, z0, z1):
    p = bmesh.new()
    poly(p, [Vector((x0, -0.03, z0)), Vector((x1, -0.03, z0)),
             Vector((x1, -0.03, z1)), Vector((x0, -0.03, z1))], Vector((0, -1, 0)))
    commit(p, SHOJI, wall)


def rail(wall, length, x, z, h=0.16, t=0.14):
    box((length, t, h), (x, -t / 2 + 0.02, z), TIMBER, drop=HIDE, parent=wall)


def post(wall, x, z0, z1, w=0.16):
    box((w, 0.14, z1 - z0), (x, -0.05, (z0 + z1) / 2), TIMBER,
        drop=("+Y", "+Z", "-Z"), parent=wall)


def build_frame():
    top = 2.46
    for sx in (-1, 1):                                   # chunky corner posts
        for sy in (-1, 1):
            box((0.26, 0.26, top - Z0 + 0.25), (sx * W / 2, sy * D / 2, (top + Z0 + 0.25) / 2), TIMBER,
                bevel=0.045, bevel_axis="Z", drop=("+Z", "-Z"))
    # front: big shoji door between two posts
    shoji(WALL_FRONT, -1.33, 1.33, 0.50, 2.00)
    rail(WALL_FRONT, W, 0, 2.36, h=0.20, t=0.16)
    rail(WALL_FRONT, W, 0, 2.08)
    rail(WALL_FRONT, W, 0, 0.37, h=0.26)                 # sill, also closes the gap under the deck
    for s in (-1, 1):
        post(WALL_FRONT, s * 1.42, Z0, top, w=0.18)
        rail(WALL_FRONT, 1.08, s * 1.96, 1.00)
    # gable walls: band of 3 shoji windows, king post in the gable
    for wall in (WALL_RIGHT, WALL_LEFT):
        for z, h in ((0.40, 0.20), (1.00, 0.16), (2.00, 0.16), (2.38, 0.22)):
            rail(wall, D, 0, z, h=h)
        for x in (-0.62, 0.62):
            post(wall, x, Z0, top)
        post(wall, 0, top, roof_top(0) - RT + lift(W / 2, 0), w=0.18)
        for x0, x1 in ((-1.62, -0.75), (-0.50, 0.50), (0.75, 1.62)):
            shoji(wall, x0, x1, 1.10, 1.90)
    # back wall
    for z, h in ((0.40, 0.20), (1.00, 0.16), (2.00, 0.16), (2.36, 0.20)):
        rail(WALL_BACK, W, 0, z, h=h)
    for x in (-1.25, 1.25):
        post(WALL_BACK, x, Z0, top)
    shoji(WALL_BACK, -1.14, 1.14, 1.10, 1.90)


def build_roof():
    # tiled slab: curved profile lofted along the ridge, corners swept up
    rings = []
    for x in (-LX, -0.55 * LX, 0.0, 0.55 * LX, LX):
        ring = [Vector((x, y, roof_top(y) + lift(x, y))) for y in YF]
        ring += [Vector((x, y, roof_top(y) - RT + lift(x, y))) for y in reversed(YF)]
        rings.append(ring)
    p = loft(rings)
    kill(p, lambda f: f.normal.z < -0.3 and abs(face_center(f).y) < D / 2 - 0.35
         and abs(face_center(f).x) < 1.0)                 # underside inside the house

    def kind(f):
        n = f.normal
        if abs(n.x) > 0.9:
            return TIMBER                                 # gable barge boards
        if abs(n.y) > 0.85:
            return TILE_END                               # round tile ends on the eave
        return TILES if n.z > 0 else RAFTER
    commit(p, kind, smooth=True)

    # thick tile bands along both gable edges
    for s in (-1, 1):
        rings = []
        for i, y in enumerate(YF):
            z = roof_top(y) + lift(LX, y) + (0.10 if i in (0, len(YF) - 1) else 0.0)
            xa, xb = s * (LX - 0.30), s * (LX + 0.04)
            rings.append([Vector((xa, y, z - 0.04)), Vector((xb, y, z - 0.04)),
                          Vector((xb, y, z + 0.15)), Vector((xa, y, z + 0.15))])
        p = loft(rings)
        kill(p, lambda f: f.normal.z < -0.5)
        commit(p, RIDGE, smooth=True)

    # main ridge with horn-like ends
    rings = []
    for i, x in enumerate((-LX - 0.14, -0.55 * LX, 0.0, 0.55 * LX, LX + 0.14)):
        z = roof_top(0) + lift(x, 0) + (0.20 if i in (0, 4) else 0.0)
        rings.append([Vector((x, -0.18, z - 0.06)), Vector((x, 0.18, z - 0.06)),
                      Vector((x, 0.15, z + 0.24)), Vector((x, -0.15, z + 0.24))])
    p = loft(rings)
    kill(p, lambda f: f.normal.z < -0.5)
    commit(p, RIDGE)


def build_deck():
    yc = -(D / 2 + 0.575)
    box((4.6, 1.15, 0.12), (0, yc, 0.44), DECK, drop=("-Z", "+Y"))
    for x in (-2.1, 2.1):
        for y in (-(D / 2 + 1.03), -(D / 2 + 0.2)):
            box((0.14, 0.14, 0.38), (x, y, 0.19), DECK, drop=("+Z", "-Z"))
    yf = -(D / 2 + 1.15)                                  # two plank steps
    box((1.5, 0.70, 0.16), (0, yf - 0.35, 0.08), DECK, drop=("-Z",))
    box((1.5, 0.35, 0.17), (0, yf - 0.175, 0.245), DECK, drop=("-Z", "+Y"))


def build_lanterns():
    spots = [((s * (W / 2 - 0.05), -(D / 2 + 0.52)), (0.09, 0.62, 0.09), (0, 0.26)) for s in (-1, 1)]
    spots += [((s * (W / 2 + 0.52), D / 2 - 0.45), (0.62, 0.09, 0.09), (-s * 0.26, 0)) for s in (-1, 1)]
    for (x, y), arm, (ax, ay) in spots:
        box(arm, (x + ax, y + ay, 2.20), TIMBER)
        rings = []
        for dz, rad in ((-0.29, 0.085), (-0.21, 0.175), (0.21, 0.175), (0.29, 0.085)):
            rings.append([Vector((x + rad * math.cos(a * math.pi / 3), y + rad * math.sin(a * math.pi / 3),
                                  1.865 + dz)) for a in range(6)])
        commit(loft(rings), LANTERN, smooth=True)


def build_stones(rng):
    spots = [(W / 2 + 0.28, y) for y in (-1.45, -0.85, -0.2, 0.4, 0.95, 1.5)]
    spots += [(-W / 2 - 0.28, y) for y in (-1.3, -0.5, 0.3, 1.2)]
    spots += [(x, D / 2 + 0.28) for x in (-1.9, -0.9, 0.1, 1.0, 1.9)]
    for x, y in spots:
        p = bmesh.new()
        bmesh.ops.create_icosphere(p, subdivisions=1, radius=1.0)
        kill(p, lambda f: face_center(f).z < -0.3)
        sx, sy = rng.uniform(0.27, 0.40), rng.uniform(0.27, 0.40)
        sz = rng.uniform(0.24, 0.38)
        m = (Matrix.Translation((x + rng.uniform(-0.06, 0.06), y + rng.uniform(-0.06, 0.06), sz * 0.25))
             @ Matrix.Rotation(rng.uniform(0, 3.1), 4, 'Z') @ Matrix.Diagonal((sx, sy, sz, 1)))
        p.transform(m)
        for v in p.verts:
            v.co.z = max(v.co.z, 0.0)
        commit(p, ROCK, smooth=True)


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
    rng = random.Random(SEED)
    col = prepare_collection()
    build_base()
    build_walls()
    build_frame()
    build_roof()
    build_deck()
    if ADD_LANTERNS:
        build_lanterns()
    if ADD_STONES:
        build_stones(rng)
    return finalize(col)


house = main()


# ----------------------------- QUICK EXPORT ---------------------------------
# Save the .blend first (files go next to it), then uncomment the last lines.
def export_asset(obj, fmt="FBX"):
    folder = bpy.path.abspath("//")
    for n in (TEX_NAME + "_BaseColor", TEX_NAME + "_Emissive"):     # textures as PNG
        img = bpy.data.images[n]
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
