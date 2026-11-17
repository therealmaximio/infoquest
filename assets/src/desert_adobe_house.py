# ============================================================================
#  DESERT ADOBE HOUSE  -  stylized low-poly game asset (Fortnite-like)
#  Blender 4.x  |  Scripting tab -> Open -> Run Script
#  Result: ONE mesh, ONE material, origin at base centre (0,0,0).
#  Exposed brick patches, stone blocks, the window, cloth stripes, log rings
#  and wood grain live in a procedural 1024px trim-sheet atlas.
#  NOTE: U coordinate tiles horizontally -> texture Wrap Mode must be "Repeat"
#  (default in Unity / Unreal / Godot).
#  Budget: <= 1500 tris (actual count is printed in the console / Info bar)
# ============================================================================
import bpy
import bmesh
import math
import random
import numpy as np
from mathutils import Vector, Matrix, Euler

# ----------------------------- SETTINGS -------------------------------------
ASSET_NAME = "SM_Desert_AdobeHouse"
COLLECTION = "Asset_DesertAdobeHouse"
TEX_NAME = "T_DesertAdobe"
MAT_NAME = "M_DesertAdobe_Atlas"
TRI_BUDGET = 1500
ADD_AWNING = True      # striped cloth on two poles
ADD_POTS = True        # 2 clay jars
ADD_SAND = True        # sand patch under the house
TAPER = -0.04          # negative = slightly narrower at the top (adobe walls lean in)
SEED = 3               # change for another brick-patch layout
TEX = 1024             # atlas size in px (512 is enough for mobile)

# Dimensions (metres). Front (door, awning) = -Y, staircase on +X
W, D, H = 4.2, 4.0, 3.0
ARCH_X, ARCH_RIN, ARCH_ROUT, ARCH_ZC = -0.7, 0.50, 0.74, 1.25
WALL_TOP = 3.7                           # V range of the adobe strip (0 .. WALL_TOP m)


# ----------------------------- SURFACE KINDS --------------------------------
(ADOBE, STONE, ARCH, WOOD, LOGEND, CLOTH, POT, SAND, WINDOW, DOORWAY, DARK) = range(11)

# Atlas layout in px for a 1024 sheet (y = 0 is the TOP of the image)
Y_ADOBE, Y_STONE, Y_HL, Y_GRAIN, Y_CLOTH, Y_POT, Y_SAND, Y_MISC = 0, 256, 320, 336, 400, 464, 528, 592
X_WIN, X_LOG, X_DOORWAY, X_DARK = 0, 96, 160, 256           # window 96x128 | log end 64x64 | doorway 96x128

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

    # --- adobe plaster with patches of exposed bricks ---
    P = f3(0.90, 0.64, 0.40) * (0.93 + 0.10 * noise(256, S, 32, 32) + 0.04 * noise(256, S, 8, 8))
    t = np.linspace(0, 1, 256, dtype=np.float32)[:, None, None]
    P *= 1.06 - 0.16 * t ** 2
    A[Y_ADOBE:Y_STONE] = np.clip(P, 0, 1)
    brick = [(0.90, 0.42, 0.15), (0.94, 0.52, 0.20), (0.86, 0.36, 0.14), (0.96, 0.89, 0.66)]
    for _ in range(11):                                       # clusters (kept below the top 30%)
        cx, cy = int(r.integers(0, S)), int(r.integers(84, 226))
        for row in range(int(r.integers(2, 4))):
            x = cx + (15 if row % 2 else 0) + int(r.integers(-6, 6))
            for _ in range(int(r.integers(1, 4))):
                y = cy + row * 15
                rows, cols = np.arange(y, min(y + 13, 254)), np.arange(x, x + 28) % S
                b = np.ones((len(rows), 28, 3), np.float32) * f3(*brick[int(r.integers(4))]) * float(r.uniform(0.92, 1.06))
                b[:2] *= 1.14; b[-2:] *= 0.80; b[:, -2:] *= 0.86
                A[np.ix_(np.arange(max(y - 2, 0), min(y + 15, 256)), np.arange(x - 2, x + 30) % S)] *= 0.86
                A[np.ix_(rows, cols)] = np.clip(b, 0, 1)
                x += 31

    # --- grey stone: footing, coping slabs, door arch ---
    blocks(Y_STONE, 64, [(0.64, 0.60, 0.62), (0.56, 0.54, 0.60), (0.68, 0.64, 0.60)], (0.30, 0.26, 0.27), 70, 130)
    wood(Y_HL, Y_CLOTH, (0.52, 0.30, 0.17))

    # --- striped awning cloth ---
    xs = np.arange(S) % 256
    C = np.ones((64, S, 3), np.float32) * f3(0.63, 0.30, 0.67)
    C[:, (xs >= 100) & (xs < 114)] = f3(0.96, 0.72, 0.20)
    C[:, (xs >= 114) & (xs < 242)] = f3(0.20, 0.68, 0.70)
    C[:, xs >= 242] = f3(0.96, 0.72, 0.20)
    C *= 0.92 + 0.12 * noise(64, S, 16, 16)
    C[-7:] *= 0.74; C[:3] *= 0.85
    A[Y_CLOTH:Y_POT] = np.clip(C, 0, 1)

    terracotta(Y_POT, (0.78, 0.44, 0.30))

    # --- sand: light centre (top of band) -> orange rim (bottom) ---
    t = np.linspace(0, 1, 64, dtype=np.float32)[:, None, None]
    Sd = (f3(0.94, 0.79, 0.50) * (1 - t ** 2) + f3(0.86, 0.58, 0.28) * t ** 2) * (0.94 + 0.10 * noise(64, S, 8, 8))
    Sd[r.integers(0, 56, 500), r.integers(0, S, 500)] *= 0.86
    A[Y_SAND:Y_MISC] = np.clip(Sd, 0, 1)

    # --- blue window (painted frame + panes) ---
    Wn = np.ones((128, 96, 3), np.float32) * f3(0.17, 0.42, 0.86)
    Wn[:4] *= 1.25; Wn[-4:] *= 0.75
    for x0 in (11, 52):
        for y0 in (11, 49, 87):
            Wn[y0:y0 + 30, x0:x0 + 33] = f3(0.08, 0.10, 0.18)
            Wn[y0:y0 + 3, x0:x0 + 33] = f3(0.05, 0.06, 0.12)
            Wn[y0 + 18:y0 + 30, x0 + 20:x0 + 33] = f3(0.14, 0.18, 0.30)
    A[Y_MISC:Y_MISC + 128, X_WIN:X_WIN + 96] = Wn

    # --- log end with growth rings ---
    Yl, Xl = np.mgrid[0:64, 0:64]
    d = np.hypot(Xl - 32, Yl - 32)
    Lg = np.ones((64, 64, 3), np.float32) * f3(0.40, 0.22, 0.12)
    Lg[d < 29] = f3(0.84, 0.58, 0.34)
    for rad in (8, 15, 22):
        Lg[np.abs(d - rad) < 1.5] = f3(0.62, 0.38, 0.20)
    Lg[(np.abs(Xl - Yl) < 1.5) & (d < 20)] = f3(0.62, 0.38, 0.20)
    A[Y_MISC:Y_MISC + 64, X_LOG:X_LOG + 64] = Lg

    # --- dark doorway with a hint of floor slabs ---
    t = np.linspace(0, 1, 128, dtype=np.float32)[:, None, None]
    Dw = np.ones((128, 96, 3), np.float32) * (f3(0.05, 0.03, 0.03) * (1 - t) + f3(0.24, 0.15, 0.10) * t)
    Dw[108:110] *= 1.6; Dw[110:, 30:32] *= 0.5; Dw[110:, 64:66] *= 0.5
    A[Y_MISC:Y_MISC + 128, X_DOORWAY:X_DOORWAY + 96] = np.clip(Dw, 0, 1)
    A[Y_MISC:Y_MISC + 64, X_DARK:X_DARK + 32] = (0.07, 0.05, 0.05)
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
                put(l, l.vert.co.dot(ud) / 4.0 * 1024 + fo, band(y0, y1, (d - lo) / ext))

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

        if kind == ADOBE:                         # V = real height -> brick patches stay low
            ys = [v.co.y for f in faces for v in f.verts]
            for f in faces:
                n = f.normal
                for l in f.loops:
                    c = l.vert.co
                    if abs(n.z) < 0.7:
                        d = c.x if abs(n.y) >= abs(n.x) else c.y + 5.0
                        put(l, d / 14.0 * 1024 + off, band(Y_ADOBE, Y_STONE, c.z / WALL_TOP))
                    else:                          # tops: clean plaster from the top of the strip
                        t = (c.y - min(ys)) / max(max(ys) - min(ys), 1e-4)
                        put(l, c.x / 14.0 * 1024 + off, band(Y_ADOBE, Y_STONE, 0.78 + 0.2 * t))
        elif kind == STONE:
            masonry(faces, Y_STONE, 1, 0.3, off)
        elif kind == ARCH:                         # U follows the arch -> wedge stones
            rm, wd = (ARCH_RIN + ARCH_ROUT) / 2, ARCH_ROUT - ARCH_RIN
            ys = [v.co.y for f in faces for v in f.verts]
            for f in faces:
                front = f.normal.y < -0.9
                for l in f.loops:
                    c = l.vert.co
                    x = c.x - ARCH_X
                    if c.z <= ARCH_ZC:
                        s = c.z if x < 0 else ARCH_ZC + math.pi * rm + (ARCH_ZC - c.z)
                        rad = abs(x)
                    else:
                        s = ARCH_ZC + rm * (math.pi - math.atan2(c.z - ARCH_ZC, x))
                        rad = math.hypot(x, c.z - ARCH_ZC)
                    t = (rad - ARCH_RIN) / wd if front else (c.y - min(ys)) / (max(ys) - min(ys))
                    put(l, s / wd * 64 + off, band(Y_STONE, Y_HL, t))
        elif kind == WOOD:
            strip_along(faces, Y_HL, Y_GRAIN, Y_CLOTH)
        elif kind == LOGEND:
            fit(faces, X_LOG, Y_MISC, 64, 64)
        elif kind == CLOTH:                        # stripes run from the wall to the poles
            ys = [v.co.y for f in faces for v in f.verts]
            for f in faces:
                for l in f.loops:
                    c = l.vert.co
                    put(l, c.x / 0.9 * 256, band(Y_CLOTH, Y_POT, (c.y - min(ys)) / (max(ys) - min(ys)), 1.0))
        elif kind == POT:
            around(faces, Y_POT, Y_SAND, 256, off)
        elif kind == SAND:                         # raised centre = light, rim on the ground = orange
            for f in faces:
                for l in f.loops:
                    c = l.vert.co
                    put(l, (c.x + c.y * 0.6) / 6.0 * 1024, band(Y_SAND, Y_MISC, 1.0 if c.z > 0.02 else 0.0, 3.0))
        elif kind == WINDOW:
            fit(faces, X_WIN, Y_MISC, 96, 128)
        elif kind == DOORWAY:
            fit(faces, X_DOORWAY, Y_MISC, 96, 128)
        else:                                      # DARK
            fit(faces, X_DARK + 8, Y_MISC + 8, 16, 16)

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
def lathe(profile, x, y, z, sides):
    """Solid of revolution from (height, radius) pairs."""
    rings = [[Vector((x + rad * math.cos(2 * math.pi * a / sides),
                      y + rad * math.sin(2 * math.pi * a / sides), z + h)) for a in range(sides)]
             for h, rad in profile]
    return loft(rings)


def build_body():
    box((W + 0.14, D + 0.14, 0.28), (0, 0, 0.14), STONE, drop=("-Z",))          # stone footing
    box((W, D, H), (0, 0, H / 2), ADOBE, bevel=0.14, drop=("-Z",))              # soft adobe block
    for sx in (-1, 1):                                                           # corner merlons
        for sy in (-1, 1):
            box((0.78, 0.78, 0.62), (sx * (W / 2 - 0.33), sy * (D / 2 - 0.33), H + 0.24), ADOBE,
                bevel=0.12, drop=("-Z",))
    for sy in (-1, 1):                                                           # parapet + stone coping
        box((W - 1.1, 0.34, 0.26), (0, sy * (D / 2 - 0.19), H + 0.08), ADOBE, drop=("-Z", "+X", "-X"))
        box((W - 1.2, 0.44, 0.10), (0, sy * (D / 2 - 0.19), H + 0.26), STONE)
    for sx in (-1, 1):
        box((0.34, D - 1.1, 0.26), (sx * (W / 2 - 0.19), 0, H + 0.08), ADOBE, drop=("-Z", "+Y", "-Y"))
        box((0.44, D - 1.2, 0.10), (sx * (W / 2 - 0.19), 0, H + 0.26), STONE)


def build_vigas():
    for x in (-1.5, -0.75, 0.0, 0.75, 1.5):                                      # log ends
        rings = [[Vector((x + 0.17 * math.cos(a * math.pi / 3), y, 2.56 + 0.17 * math.sin(a * math.pi / 3)))
                  for a in range(6)] for y in (-D / 2 - 0.48, -D / 2 + 0.1)]
        p = loft(rings)
        kill(p, lambda f: f.normal.y > 0.9)
        commit(p, lambda f: LOGEND if f.normal.y < -0.9 else WOOD, smooth=True)


def build_door():
    r_in, r_out, zc = ARCH_RIN, ARCH_ROUT, ARCH_ZC
    yf, yb, yd = -D / 2 - 0.20, -D / 2 + 0.03, -D / 2 - 0.05
    pts = [(-1.0, 0.0, 0.0)]
    for i in range(7):
        a = math.pi - math.pi * i / 6
        pts.append((math.cos(a), math.sin(a), zc))
    pts.append((1.0, 0.0, 0.0))
    rows = [(Vector((ARCH_X + c * r_in, 0, z + s * r_in)), Vector((ARCH_X + c * r_out, 0, z + s * r_out)))
            for c, s, z in pts]
    p = bmesh.new()
    for (i0, o0), (i1, o1) in zip(rows, rows[1:]):
        out_dir = ((o0 + o1) - (i0 + i1)).normalized()
        f, b = Vector((0, yf, 0)), Vector((0, yb, 0))
        poly(p, (i0 + f, o0 + f, o1 + f, i1 + f), Vector((0, -1, 0)))
        poly(p, (o0 + f, o0 + b, o1 + b, o1 + f), out_dir)
        poly(p, (i0 + f, i0 + b, i1 + b, i1 + f), -out_dir)
    bmesh.ops.remove_doubles(p, verts=p.verts[:], dist=0.0005)
    commit(p, ARCH)
    p = bmesh.new()                                                              # dark opening (1 n-gon)
    shape = [Vector((ARCH_X - r_in, yd, 0.0)), Vector((ARCH_X + r_in, yd, 0.0))]
    for i in range(7):
        a = math.pi * i / 6
        shape.append(Vector((ARCH_X + math.cos(a) * r_in, yd, zc + math.sin(a) * r_in)))
    poly(p, shape, Vector((0, -1, 0)))
    commit(p, DOORWAY)
    box((1.6, 0.55, 0.08), (ARCH_X, -D / 2 - 0.36, 0.04), STONE, drop=("-Z", "+Y"))


def build_window():
    x, y = 1.15, -D / 2 - 0.02
    p = bmesh.new()
    poly(p, [Vector((x - 0.3, y, 1.05)), Vector((x + 0.3, y, 1.05)),
             Vector((x + 0.3, y, 1.90)), Vector((x - 0.3, y, 1.90))], Vector((0, -1, 0)))
    commit(p, WINDOW)
    box((0.92, 0.14, 0.17), (x, y - 0.05, 2.0), WOOD, drop=("+Y",))
    box((0.82, 0.18, 0.10), (x, y - 0.07, 0.99), STONE, drop=("+Y",))


def build_stairs():
    n, tread, rise = 10, 0.36, H / 10                                            # up to the roof
    y0, x0, x1 = -D / 2 + 0.2, W / 2 - 0.05, W / 2 + 0.95
    prof = [(y0, 0.0)]
    for i in range(n):
        prof += [(y0 + i * tread, (i + 1) * rise), (y0 + (i + 1) * tread, (i + 1) * rise)]
    prof.append((y0 + n * tread, 0.0))
    p = loft([[Vector((x, y, z)) for y, z in prof] for x in (x0, x1)])
    kill(p, lambda f: f.normal.z < -0.9 or f.normal.x < -0.9)
    commit(p, ADOBE)


def build_awning():
    xa, xb = -2.0, 0.6
    ys = (-D / 2 - 0.02, -D / 2 - 0.85, -D / 2 - 1.70)
    zs = (2.18, 1.90, 1.78)                                                      # slight sag
    p = bmesh.new()
    for (ya, za), (yb, zb) in zip(zip(ys, zs), list(zip(ys, zs))[1:]):
        quad = [Vector((xa, ya, za)), Vector((xb, ya, za)), Vector((xb, yb, zb)), Vector((xa, yb, zb))]
        poly(p, quad, Vector((0, 0, 1)))
        poly(p, quad, Vector((0, 0, -1)))                                        # underside
    flap = [Vector((xa, ys[2], zs[2])), Vector((xb, ys[2], zs[2])),
            Vector((xb, ys[2] - 0.03, zs[2] - 0.22)), Vector((xa, ys[2] - 0.03, zs[2] - 0.22))]
    poly(p, flap, Vector((0, -1, 0)))
    poly(p, flap, Vector((0, 1, 0)))
    commit(p, CLOTH)
    for x in (xa - 0.02, xb + 0.02):                                             # leaning poles
        box((0.15, 0.15, 2.16), (x, ys[2] - 0.18, 1.06), WOOD, rot=(-0.17, 0, 0),
            bevel=0.03, bevel_axis="Z", drop=("-Z",))
    box((xb - xa + 0.5, 0.10, 0.10), ((xa + xb) / 2, ys[2] - 0.01, zs[2] - 0.03), WOOD)


def build_pots():
    for x, y, k in ((-1.62, -D / 2 - 0.5, 1.0), (0.12, -D / 2 - 0.62, 0.85)):
        prof = [(0, 0.16 * k), (0.20 * k, 0.31 * k), (0.42 * k, 0.28 * k), (0.53 * k, 0.15 * k), (0.60 * k, 0.21 * k)]
        p = lathe(prof, x, y, 0.0, 8)
        kill(p, lambda f: f.normal.z < -0.9)
        commit(p, lambda f: DARK if f.normal.z > 0.9 else POT, smooth=True)


def build_sand(rng):
    cx, cy, rx, ry, n = 0.35, -0.75, 4.0, 4.1, 12
    outer, inner = [], []
    for i in range(n):
        a, k = 2 * math.pi * i / n, rng.uniform(0.88, 1.08)
        outer.append(Vector((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a), 0.0)))
        inner.append(Vector((cx + rx * k * 0.86 * math.cos(a), cy + ry * k * 0.86 * math.sin(a), 0.05)))
    p = bmesh.new()
    vo, vi = [p.verts.new(c) for c in outer], [p.verts.new(c) for c in inner]
    for i in range(n):
        j = (i + 1) % n
        p.faces.new((vo[i], vo[j], vi[j], vi[i]))
    p.faces.new(vi)
    bmesh.ops.recalc_face_normals(p, faces=p.faces[:])
    p.normal_update()
    if sum(f.normal.z for f in p.faces) < 0:
        bmesh.ops.reverse_faces(p, faces=p.faces[:])
    commit(p, SAND, smooth=True)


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
    build_body()
    build_vigas()
    build_door()
    build_window()
    build_stairs()
    if ADD_AWNING:
        build_awning()
    if ADD_POTS:
        build_pots()
    if ADD_SAND:
        build_sand(rng)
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
