# ============================================================================
#  ANCIENT PROPS COLLECTION  -  10 stylized low-poly game props (Fortnite-like)
#  Mosaic arch, Amphorae with crate, Olive tree in a pot, Cypress, Two-tier
#  fountain, Bronze brazier, Marble bench, Market stall, Ruins, Balustrade.
#  Blender 4.x  |  Scripting tab -> Open -> Run Script
#  Result: 10 separate meshes that SHARE ONE material and ONE 1024px atlas.
#  Every mesh has its origin at the centre of its base; objects are only laid
#  out in a row (object location). Detail is painted into the atlas.
#  NOTE: U coordinate tiles horizontally -> texture Wrap Mode must be "Repeat".
# ============================================================================
import bpy
import bmesh
import math
import random
import numpy as np
from mathutils import Vector, Matrix, Euler

# ----------------------------- SETTINGS -------------------------------------
COLLECTION = "Ancient_Props"
TEX_NAME = "T_Ancient_Props"
MAT_NAME = "M_Ancient_Props_Atlas"
SEED = 31              # change for other marble veins / tree shapes
TEX = 1024             # atlas size in px (512 is enough for mobile)
STRIP_M = 2.5          # metres of surface per one texture wrap
GAP = 1.2              # distance between props in the row
BUDGET = {"SM_Ancient_Arch": 900, "SM_Ancient_Amphorae": 400, "SM_Ancient_OliveTree": 400,
          "SM_Ancient_Cypress": 400, "SM_Ancient_Fountain": 900, "SM_Ancient_Brazier": 400,
          "SM_Ancient_Bench": 400, "SM_Ancient_MarketStall": 900, "SM_Ancient_Ruins": 400,
          "SM_Ancient_Balustrade": 900}

# ----------------------------- SURFACE KINDS --------------------------------
(BLOCKS, MARBLE, MARBLE_R, SANDSTONE, MOSAIC, TERRA, TERRA_FLAT, OWOOD, BRONZE, BRONZE_FLAT, FOLIAGE, LEAF,
 CYPRESS, CLOTH, STALLWALL, SAND, WATER, WATER_FLOW, TRUNK, FLUTED, FLAME, COALS, FRUIT, BREAD, GOLD, OLIVE,
 WEAVE) = range(27)

# Atlas layout in px for a 1024 sheet (y = 0 is the TOP of the image)
Y_BLOCKS, Y_MARBLE, Y_SANDSTONE, Y_MOSAIC, Y_TERRA, Y_OWOOD, Y_BRONZE = 0, 128, 224, 288, 336, 400, 464
Y_FOLIAGE, Y_CYPRESS, Y_CLOTH, Y_STALL, Y_SAND, Y_WATER, Y_TRUNK, Y_FLUTED, Y_T, Y_END = \
    512, 576, 640, 704, 768, 800, 848, 880, 928, 1024
X_FLAME, X_COALS, X_FRUIT, X_BREAD, X_GOLD, X_OLIVE, X_WEAVE = 0, 64, 160, 224, 288, 320, 352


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

    def veins(y0, y1, n, strength=0.80):
        for _ in range(n):
            x, y = int(r.integers(0, S)), float(r.uniform(y0 + 3, y1 - 3))
            dy = float(r.uniform(-0.6, 0.6))
            for _ in range(int(r.integers(60, 260))):
                x = (x + 1) % S
                dy = float(np.clip(dy + r.normal(0, 0.25), -1.2, 1.2))
                y = float(np.clip(y + dy, y0 + 1, y1 - 3))
                A[int(y), x] *= strength
                A[int(y) + 1, x] *= (1 + strength) / 2

    marble = [(0.95, 0.95, 0.97), (0.92, 0.93, 0.96), (0.97, 0.96, 0.95)]
    for c in range(2):
        blocks(c * 64, 64, marble, (0.66, 0.67, 0.73), 110, 200, gap=2)
    veins(Y_BLOCKS, Y_MARBLE, 16)
    A[Y_MARBLE:Y_SANDSTONE] = f3(0.96, 0.96, 0.98) * (0.94 + 0.08 * noise(96, S, 32, 32))
    veins(Y_MARBLE, Y_SANDSTONE, 22, 0.82)

    # --- sandstone with cracks ---
    Ss = f3(0.88, 0.80, 0.63) * (0.90 + 0.16 * noise(64, S, 16, 32) + 0.05 * noise(64, S, 4, 4))
    Ss[:4] *= 1.12; Ss[-4:] *= 0.82
    A[Y_SANDSTONE:Y_MOSAIC] = np.clip(Ss, 0, 1)
    veins(Y_SANDSTONE, Y_MOSAIC, 8, 0.55)

    # --- mosaic band: blue tiles, gold spirals and borders, stone margins ---
    Ym, Xm = np.mgrid[0:48, 0:S]
    gold = f3(0.95, 0.74, 0.22)
    Mo = np.ones((48, S, 3), np.float32) * f3(0.88, 0.80, 0.63)
    tiles = np.where((r.random((3, S // 10 + 1)) < 0.5)[..., None], f3(0.15, 0.30, 0.82), f3(0.26, 0.58, 0.92))
    inner = np.repeat(np.repeat(tiles, 10, axis=0), 10, axis=1)[:30, :S]
    inner[(Ym[9:39] % 10 == 0) | (Xm[9:39] % 10 == 0)] *= 0.75
    Mo[9:39] = inner
    xp, d = Xm % 48, np.hypot((Xm % 48) - 24, Ym - 24)
    Mo[(np.abs(d - 9) < 1.7) | (d < 2.5) | (np.abs(Ym - 24 - 9 * np.sin(xp / 48 * 2 * np.pi)) < 1.4) & (d > 10)] = gold
    Mo[6:9] = gold; Mo[39:42] = gold
    A[Y_MOSAIC:Y_TERRA] = np.clip(Mo, 0, 1)

    # --- painted terracotta: black band with a wavy line ---
    Yt, Xt = np.mgrid[0:64, 0:S]
    Tc = np.ones((64, S, 3), np.float32) * f3(0.88, 0.47, 0.24) * (0.94 + 0.10 * noise(64, S, 16, 32))
    Tc *= np.linspace(1.08, 0.86, 64, dtype=np.float32)[:, None, None]
    black = f3(0.15, 0.11, 0.10)
    Tc[20:42] = black; Tc[16:18] = black; Tc[45:47] = black; Tc[55:61] = black
    Tc[(np.abs(Yt - 31 - 5 * np.sin(Xt / 32 * 2 * np.pi)) < 1.8)] = f3(0.97, 0.46, 0.15)
    Tc[:7] = f3(0.93, 0.55, 0.30); Tc[7:9] *= 0.7
    A[Y_TERRA:Y_OWOOD] = np.clip(Tc, 0, 1)

    wood(Y_OWOOD, Y_BRONZE, (0.74, 0.47, 0.24))

    # --- bronze ---
    Bz = f3(0.50, 0.34, 0.14) * (0.75 + 0.5 * noise(48, S, 8, 32))
    Bz[:7] = f3(0.84, 0.66, 0.27); Bz[7:9] *= 0.6
    for _ in range(60):
        x, y, ln = int(r.integers(0, S - 12)), int(r.integers(10, 44)), int(r.integers(4, 11))
        for k in range(ln):
            Bz[y + k // 3, x + k] *= 1.5
    A[Y_BRONZE:Y_FOLIAGE] = np.clip(Bz, 0, 1)

    # --- foliage: light top -> dark underside ---
    t = np.linspace(0, 1, 64, dtype=np.float32)[:, None, None]
    A[Y_FOLIAGE:Y_CYPRESS] = np.clip((f3(0.62, 0.84, 0.34) * (1 - t) + f3(0.20, 0.48, 0.18) * t)
                                     * (0.93 + 0.12 * noise(64, S, 8, 16)), 0, 1)

    # --- cypress with painted swirls ---
    Yc, Xc = np.mgrid[0:64, 0:S]
    Cy = np.ones((64, S, 3), np.float32) * f3(0.12, 0.40, 0.20) * (0.90 + 0.18 * noise(64, S, 16, 16))
    Cy *= np.linspace(1.12, 0.82, 64, dtype=np.float32)[:, None, None]
    for cx, cy, rad in ((26, 20, 17), (74, 44, 17)):
        dx, dy = (Xc % 96) - cx, Yc - cy
        dd, th = np.hypot(dx, dy), np.arctan2(dy, dx)
        Cy[(dd < rad) & (((th + dd * 0.42) % (2 * math.pi)) < 1.5)] = f3(0.50, 0.76, 0.22)
    A[Y_CYPRESS:Y_CLOTH] = np.clip(Cy, 0, 1)

    # --- striped awning with a scalloped hem ---
    Yk, Xk = np.mgrid[0:64, 0:S]
    Cl = np.where(((Xk % 128) < 64)[..., None], f3(0.18, 0.50, 0.90), f3(0.96, 0.96, 0.96)) * np.ones((64, S, 3), np.float32)
    Cl *= 0.93 + 0.10 * noise(64, S, 16, 16)
    hem = Yk >= 46
    Cl[hem] = f3(0.08, 0.20, 0.42)
    Cl[hem & (np.hypot((Xk % 32) - 16, (Yk - 46) * 1.1) < 15)] = f3(0.97, 0.96, 0.92)
    Cl[44:47] = f3(0.97, 0.96, 0.92)
    A[Y_CLOTH:Y_STALL] = np.clip(Cl, 0, 1)

    # --- plastered counter with exposed stones ---
    Sw = f3(0.94, 0.87, 0.71) * (0.92 + 0.12 * noise(64, S, 16, 32))
    A[Y_STALL:Y_SAND] = np.clip(Sw, 0, 1)
    for _ in range(46):
        w, h = int(r.integers(26, 60)), int(r.integers(10, 18))
        x, y = int(r.integers(0, S)), Y_STALL + int(r.choice([2, 44, 46, 30 + int(r.integers(0, 12))]))
        g = f3(0.56, 0.55, 0.58) * float(r.uniform(0.85, 1.15))
        blk = np.ones((h, w, 3), np.float32) * g
        blk[:2] *= 1.15; blk[-2:] *= 0.75
        A[np.ix_(np.arange(y, min(y + h, Y_SAND)), np.arange(x, x + w) % S)] = np.clip(blk[:min(y + h, Y_SAND) - y], 0, 1)

    A[Y_SAND:Y_WATER] = np.clip(f3(0.86, 0.69, 0.41) * (0.88 + 0.22 * noise(32, S, 4, 4)), 0, 1)

    # --- water ---
    Yw, Xw = np.mgrid[0:48, 0:S]
    Wa = np.ones((48, S, 3), np.float32) * f3(0.24, 0.84, 0.84) * (0.92 + 0.14 * noise(48, S, 16, 32))
    Wa[np.abs(((Yw + 5 * np.sin(Xw / 64 * 2 * np.pi)) % 12) - 6) < 1.0] = f3(0.75, 0.98, 0.96)
    A[Y_WATER:Y_TRUNK] = np.clip(Wa, 0, 1)

    # --- old olive trunk ---
    Tk = f3(0.50, 0.44, 0.40) * (0.70 + 0.55 * noise(32, S, 3, 64))
    A[Y_TRUNK:Y_FLUTED] = np.clip(Tk, 0, 1)

    # --- fluted column drum (painted flutes) ---
    xf = np.arange(S) % 32
    Fl = np.ones((48, S, 3), np.float32) * f3(0.95, 0.95, 0.97) * (0.70 + 0.34 * np.abs(np.sin(np.pi * xf / 32)))[None, :, None]
    Fl[:5] = f3(0.97, 0.97, 0.99); Fl[5:7] *= 0.75; Fl[-5:] *= 0.9
    A[Y_FLUTED:Y_T] = np.clip(Fl * (0.95 + 0.07 * noise(48, S, 16, 32)), 0, 1)

    # --- tiles: flame | coals | fruit | bread | gold | olive | weave ---
    t = np.linspace(0, 1, 96, dtype=np.float32)[:, None, None]
    Fm = np.ones((96, 64, 3), np.float32) * (f3(1.0, 0.50, 0.10) * (1 - t) + f3(1.0, 0.93, 0.42) * t)
    A[Y_T:Y_END, X_FLAME:X_FLAME + 64] = Fm
    E[Y_T:Y_END, X_FLAME:X_FLAME + 64] = Fm
    Co = np.ones((96, 96, 3), np.float32) * f3(1.0, 0.55, 0.10)
    Ce = Co.copy()
    for _ in range(26):
        w, h = int(r.integers(12, 26)), int(r.integers(10, 20))
        x, y = int(r.integers(0, 96 - w)), int(r.integers(0, 96 - h))
        Co[y:y + h, x:x + w] = f3(0.42, 0.20, 0.15) * float(r.uniform(0.8, 1.2)); Co[y:y + 2, x:x + w] *= 1.5
        Ce[y:y + h, x:x + w] = 0.0
    A[Y_T:Y_END, X_COALS:X_COALS + 96] = np.clip(Co, 0, 1)
    E[Y_T:Y_END, X_COALS:X_COALS + 96] = Ce
    Ys, Xs = np.mgrid[0:64, 0:64]
    Fr = np.ones((64, 64, 3), np.float32) * f3(0.35, 0.22, 0.10)
    for cx, cy in ((14, 14), (36, 12), (54, 22), (20, 34), (42, 36), (12, 52), (32, 54)):
        dd = np.hypot(Xs - cx, Ys - cy)
        Fr[dd < 11] = f3(0.99, 0.60, 0.10); Fr[np.hypot(Xs - cx + 3, Ys - cy + 3) < 3] = f3(1.0, 0.82, 0.45)
    for cx, cy in ((52, 44), (58, 50), (50, 54), (56, 58), (46, 48)):
        Fr[np.hypot(Xs - cx, Ys - cy) < 4.5] = f3(0.45, 0.20, 0.50)
    A[Y_T:Y_T + 64, X_FRUIT:X_FRUIT + 64] = Fr
    Bd = np.ones((64, 64, 3), np.float32) * f3(0.86, 0.58, 0.28) * (0.9 + 0.2 * noise(64, 64, 16, 16))
    for k in range(3):
        Bd[np.abs((Xs - Ys) - (k - 1) * 22) < 3] = f3(0.98, 0.88, 0.66)
    A[Y_T:Y_T + 64, X_BREAD:X_BREAD + 64] = np.clip(Bd, 0, 1)
    Go = np.ones((32, 32, 3), np.float32) * f3(0.94, 0.71, 0.22)
    Go[:10, :10] *= 1.15; Go[-6:] *= 0.78
    A[Y_T:Y_T + 32, X_GOLD:X_GOLD + 32] = np.clip(Go, 0, 1)
    Ol = np.ones((32, 32, 3), np.float32) * f3(0.13, 0.08, 0.13)
    Ol[6:12, 6:12] = (0.45, 0.38, 0.48)
    A[Y_T:Y_T + 32, X_OLIVE:X_OLIVE + 32] = Ol
    Wv = np.ones((64, 64, 3), np.float32) * f3(0.84, 0.62, 0.30)
    Wv[((Xs // 8 + Ys // 8) % 2) == 0] *= 0.78
    Wv[(Ys % 8) < 1] *= 0.7; Wv[:6] = f3(0.92, 0.72, 0.38)
    A[Y_T:Y_T + 64, X_WEAVE:X_WEAVE + 64] = np.clip(Wv, 0, 1)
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

        if kind == BLOCKS:
            masonry(faces, Y_BLOCKS, 2, 0.35, off)
        elif kind == MARBLE:
            strip_along(faces, Y_MARBLE, Y_MARBLE, Y_SANDSTONE)
        elif kind == MARBLE_R:
            around(faces, Y_MARBLE, Y_SANDSTONE, 320, off)
        elif kind == SANDSTONE:
            strip_along(faces, Y_SANDSTONE, Y_SANDSTONE, Y_MOSAIC)
        elif kind == MOSAIC:
            strip_along(faces, Y_MOSAIC, Y_MOSAIC, Y_TERRA)
        elif kind == TERRA:
            around(faces, Y_TERRA, Y_OWOOD, 256, off)
        elif kind == TERRA_FLAT:
            fit_each(faces, UV_RNG.randint(0, 900), Y_TERRA + 1, 40, 6)
        elif kind == OWOOD:
            strip_along(faces, Y_OWOOD, Y_OWOOD + 16, Y_BRONZE)
        elif kind == BRONZE:
            around(faces, Y_BRONZE, Y_FOLIAGE, 256, off)
        elif kind == BRONZE_FLAT:
            strip_along(faces, Y_BRONZE + 10, Y_BRONZE + 10, Y_FOLIAGE)
        elif kind == FOLIAGE:
            by_height(faces, Y_FOLIAGE, Y_CYPRESS, off)
        elif kind == LEAF:
            for f in faces:
                fz = [l.vert.co.z for l in f.loops]
                fo = UV_RNG.uniform(0, 1024)
                for i, l in enumerate(f.loops):
                    t = (l.vert.co.z - min(fz)) / max(max(fz) - min(fz), 1e-4)
                    put(l, fo + 14 * (i % 2), band(Y_FOLIAGE, Y_CYPRESS, 0.25 + 0.75 * t))
        elif kind == CYPRESS:                      # every ring of faces gets its own row of swirls
            rows = {}
            for f in faces:
                rows.setdefault(round(min(l.vert.co.z for l in f.loops), 2), []).append(f)
            for grp in rows.values():
                around(grp, Y_CYPRESS, Y_CLOTH, 96 * 3, UV_RNG.uniform(0, 1024))
        elif kind == CLOTH:                        # roof = stripes, vertical flaps = scalloped hem
            ys = [v.co.y for f in faces for v in f.verts]
            for f in faces:
                fz = [l.vert.co.z for l in f.loops]
                roof = abs(f.normal.z) > 0.5
                for l in f.loops:
                    c = l.vert.co
                    if roof:
                        t = 0.35 + 0.6 * (c.y - min(ys)) / max(max(ys) - min(ys), 1e-4)
                    else:
                        t = 0.72 * (c.z - min(fz)) / max(max(fz) - min(fz), 1e-4)
                    d = c.x if abs(f.normal.x) < 0.7 else c.y
                    put(l, d / 0.8 * 128, band(Y_CLOTH, Y_STALL, t, 1.0))
        elif kind == STALLWALL:
            by_height(faces, Y_STALL, Y_SAND, off, 6.0)
        elif kind == SAND:
            by_height(faces, Y_SAND, Y_WATER, off)
        elif kind == WATER:                        # flat water surface
            cs = [l.vert.co for f in faces for l in f.loops]
            y0, ye = min(c.y for c in cs), max(max(c.y for c in cs) - min(c.y for c in cs), 1e-4)
            for f in faces:
                for l in f.loops:
                    c = l.vert.co
                    put(l, c.x / 3.0 * 1024 + off, band(Y_WATER, Y_TRUNK, (c.y - y0) / ye, 2.0))
        elif kind == WATER_FLOW:
            strip_along(faces, Y_WATER, Y_WATER, Y_TRUNK)
        elif kind == TRUNK:
            strip_along(faces, Y_TRUNK, Y_TRUNK, Y_FLUTED)
        elif kind == FLUTED:
            around(faces, Y_FLUTED, Y_T, 320, 0)
        elif kind == FLAME:
            vs = {v for f in faces for v in f.verts}
            cen = sum((v.co for v in vs), Vector()) / len(vs)
            for f in faces:
                for l in f.loops:
                    c = l.vert.co
                    put(l, X_FLAME + 32 + (c.x - cen.x) * 60, band(Y_T, Y_END, (c.z - z0) / zh, 3.0))
        elif kind == COALS:
            fit(faces, X_COALS, Y_T, 96, 96)
        elif kind == FRUIT:
            fit(faces, X_FRUIT, Y_T, 64, 64)
        elif kind == BREAD:
            vs = {v for f in faces for v in f.verts}
            cen = sum((v.co for v in vs), Vector()) / len(vs)
            for f in faces:
                for l in f.loops:
                    n = (l.vert.co - cen).normalized()
                    put(l, X_BREAD + 32 + n.x * 26, Y_T + 32 - n.y * 26)
        elif kind == GOLD:
            fit_each(faces, X_GOLD + 4, Y_T + 4, 24, 24)
        elif kind == OLIVE:
            fit_each(faces, X_OLIVE + 2, Y_T + 2, 28, 28)
        else:                                      # WEAVE
            fit_each(faces, X_WEAVE, Y_T, 64, 64)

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


# ----------------------------- SHAPE HELPERS --------------------------------
def begin():
    """Start a new asset (fresh bmesh)."""
    global BM
    BM = bmesh.new()
    BM.loops.layers.uv.new("UVMap")


def ico(sub, radius=1.0):
    p = bmesh.new()
    bmesh.ops.create_icosphere(p, subdivisions=sub, radius=radius)
    return p


def lathe(profile, x, y, z, sides):
    """Solid of revolution from (height, radius) pairs."""
    rings = [[Vector((x + rad * math.cos(2 * math.pi * a / sides),
                      y + rad * math.sin(2 * math.pi * a / sides), z + h)) for a in range(sides)]
             for h, rad in profile]
    return loft(rings)


def tube(p0, p1, radius, sides):
    """Cylinder between two points (with end caps)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = (p1 - p0).normalized()
    a = d.orthogonal().normalized()
    b = d.cross(a)
    ring = lambda c: [c + radius * (a * math.cos(2 * math.pi * i / sides) + b * math.sin(2 * math.pi * i / sides))
                      for i in range(sides)]
    return loft([ring(p0), ring(p1)])


def rect_ring(cx, cy, z, sx, sy):
    return [Vector((cx - sx / 2, cy - sy / 2, z)), Vector((cx + sx / 2, cy - sy / 2, z)),
            Vector((cx + sx / 2, cy + sy / 2, z)), Vector((cx - sx / 2, cy + sy / 2, z))]


def ring_band(r0, z0, r1, z1, sides, hint, cx=0.0, cy=0.0):
    """Quads between two circles; hint = 'up' | 'down' | 'in' | 'out' fixes the normals."""
    p = bmesh.new()
    for i in range(sides):
        a0, a1 = 2 * math.pi * i / sides, 2 * math.pi * (i + 1) / sides
        am = (a0 + a1) / 2
        want = {"up": Vector((0, 0, 1)), "out": Vector((math.cos(am), math.sin(am), 0)),
                "in": Vector((-math.cos(am), -math.sin(am), 0)), "down": Vector((0, 0, -1))}[hint]
        poly(p, [Vector((cx + r0 * math.cos(a0), cy + r0 * math.sin(a0), z0)),
                 Vector((cx + r0 * math.cos(a1), cy + r0 * math.sin(a1), z0)),
                 Vector((cx + r1 * math.cos(a1), cy + r1 * math.sin(a1), z1)),
                 Vector((cx + r1 * math.cos(a0), cy + r1 * math.sin(a0), z1))], want)
    bmesh.ops.remove_doubles(p, verts=p.verts[:], dist=0.0005)
    return p


def mound(rng, cx, cy, rx, ry, h, n=10, kind=None):
    """Low mound the asset stands on."""
    outer, inner = [], []
    for i in range(n):
        a, k = 2 * math.pi * i / n, rng.uniform(0.88, 1.08)
        outer.append(Vector((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a), 0.0)))
        inner.append(Vector((cx + rx * k * 0.62 * math.cos(a), cy + ry * k * 0.62 * math.sin(a), h)))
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
    commit(p, kind, smooth=True)


def leaves(rng, c, n, length, droop, kind=None):
    """Fan of diamond-shaped leaves around a point (double sided)."""
    p = bmesh.new()
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-0.2, 0.2)
        d, s = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        ln = length * rng.uniform(0.85, 1.1)
        quad = [Vector(c), Vector(c) + d * ln * 0.5 + s * ln * 0.24 + Vector((0, 0, -droop * 0.25)),
                Vector(c) + d * ln + Vector((0, 0, -droop)),
                Vector(c) + d * ln * 0.5 - s * ln * 0.24 + Vector((0, 0, -droop * 0.25))]
        poly(p, quad, Vector((0, 0, 1)))
        poly(p, quad, Vector((0, 0, -1)))
    commit(p, LEAF if kind is None else kind)


def rock(rng, x, y, sx, sy, sz, kind, sub=1):
    p = ico(sub)
    for v in p.verts:
        v.co *= 1 + rng.uniform(-0.10, 0.10)
    p.transform(Matrix.Translation((x, y, sz * 0.45)) @ Matrix.Rotation(rng.uniform(0, 3), 4, 'Z')
                @ Matrix.Diagonal((sx, sy, sz, 1)))
    kill(p, lambda f: face_center(f).z < 0.02)
    for v in p.verts:
        v.co.z = max(v.co.z, 0.0)
    commit(p, kind)


def blob(rng, x, y, z, sx, sy, sz, kind, sub=1):
    p = ico(sub)
    for v in p.verts:
        v.co *= 1 + rng.uniform(-0.06, 0.06)
    commit(p, kind, Matrix.Translation((x, y, z)) @ Matrix.Rotation(rng.uniform(0, 3), 4, 'Z')
           @ Matrix.Diagonal((sx, sy, sz, 1)), smooth=True)


def curved_tube(points, radii, sides, kind):
    """Tube along a polyline (trunks, water jet)."""
    rings = []
    for i, c in enumerate(points):
        c = Vector(c)
        a, b = Vector(points[max(i - 1, 0)]), Vector(points[min(i + 1, len(points) - 1)])
        d = (b - a).normalized()
        u = d.cross(Vector((0, 1, 0)))
        u = u.normalized() if u.length > 0.2 else Vector((1, 0, 0))
        w = d.cross(u).normalized()
        rings.append([c + radii[i] * (u * math.cos(2 * math.pi * k / sides) + w * math.sin(2 * math.pi * k / sides))
                      for k in range(sides)])
    p = loft(rings)
    commit(p, kind, smooth=True)


def amphora(x, y, z, k, sides=8, tilt=None, handles=True):
    """Painted amphora (black band + wave come from the texture)."""
    prof = [(0, 0.16 * k), (0.06 * k, 0.20 * k), (0.42 * k, 0.40 * k), (0.72 * k, 0.33 * k),
            (0.88 * k, 0.17 * k), (1.0 * k, 0.24 * k)]
    m = Matrix.Translation((x, y, z)) @ (tilt if tilt is not None else Matrix.Identity(4))
    p = lathe(prof, 0, 0, 0, sides)
    kill(p, lambda f: f.normal.z < -0.9)
    commit(p, lambda f: OLIVE if f.normal.z > 0.9 else TERRA, m, smooth=True)
    for s in ((-1, 1) if handles else ()):
        box((0.07 * k, 0.07 * k, 0.34 * k), (s * 0.31 * k, 0, 0.80 * k), TERRA_FLAT, rot=(0, s * 0.35, 0), parent=m)


def marble_ball(x, y, z, rad):
    p = lathe([(-rad, 0.01), (-rad * 0.7, rad * 0.72), (0, rad), (rad * 0.7, rad * 0.72), (rad, 0.01)], x, y, z, 8)
    kill(p, lambda f: abs(f.normal.z) > 0.98)
    commit(p, MARBLE_R, smooth=True)


# ----------------------------- THE 10 PROPS ---------------------------------
def build_arch(rng):
    r_in, r_out, zc, yh = 0.85, 1.25, 2.05, 0.25
    for s in (-1, 1):
        x = s * (r_in + r_out) / 2
        box((0.86, 0.80, 0.14), (x, 0, 0.07), MARBLE, drop=("-Z",))
        box((0.74, 0.68, 0.50), (x, 0, 0.39), MARBLE, drop=("-Z",))
        box((0.56, 0.52, 1.20), (x, 0, 1.24), MARBLE, drop=("+Z", "-Z"))
        box((0.76, 0.70, 0.21), (x, 0, 1.945), MARBLE, bevel=0.04)
    n = 8
    pts = [(math.cos(math.pi - math.pi * i / n), math.sin(math.pi - math.pi * i / n)) for i in range(n + 1)]
    p = bmesh.new()
    for (c0, s0), (c1, s1) in zip(pts, pts[1:]):
        i0, o0 = Vector((c0 * r_in, 0, zc + s0 * r_in)), Vector((c0 * r_out, 0, zc + s0 * r_out))
        i1, o1 = Vector((c1 * r_in, 0, zc + s1 * r_in)), Vector((c1 * r_out, 0, zc + s1 * r_out))
        out_dir = ((o0 + o1) - (i0 + i1)).normalized()
        f, b = Vector((0, -yh, 0)), Vector((0, yh, 0))
        poly(p, (i0 + f, o0 + f, o1 + f, i1 + f), Vector((0, -1, 0)))
        poly(p, (i0 + b, o0 + b, o1 + b, i1 + b), Vector((0, 1, 0)))
        poly(p, (o0 + f, o0 + b, o1 + b, o1 + f), out_dir)
        poly(p, (i0 + f, i0 + b, i1 + b, i1 + f), -out_dir)
    bmesh.ops.remove_doubles(p, verts=p.verts[:], dist=0.0005)
    commit(p, lambda f: MOSAIC if abs(f.normal.y) > 0.9 else SANDSTONE)     # painted mosaic on both fronts
    p = loft([rect_ring(0, 0, zc + r_in - 0.08, 0.34, 0.62), rect_ring(0, 0, zc + r_out + 0.12, 0.52, 0.62)])
    commit(p, SANDSTONE)                                                    # keystone


def build_amphorae(rng):
    for x in (-0.85, 0.0, 0.85):
        box((0.16, 1.7, 0.12), (x, 0, 0.06), OWOOD, drop=("+Z", "-Z"))
    for i in range(4):
        box((2.1, 0.38, 0.06), (0, -0.63 + i * 0.42, 0.15), OWOOD, drop=("-Z",))
    z0, cx, cy, w, d, h = 0.18, -0.38, 0.12, 1.15, 0.80, 0.52                 # open crate
    box((w, 0.05, h), (cx, cy - d / 2, z0 + h / 2), OWOOD, drop=("-Z",))
    box((w, 0.05, h), (cx, cy + d / 2, z0 + h / 2), OWOOD, drop=("-Z",))
    box((0.05, d, h), (cx - w / 2, cy, z0 + h / 2), OWOOD, drop=("-Z", "+Y", "-Y"))
    box((0.05, d, h), (cx + w / 2, cy, z0 + h / 2), OWOOD, drop=("-Z", "+Y", "-Y"))
    box((w, 0.05, d * 0.9), (cx, cy + d / 2 + 0.16, z0 + h + 0.30), OWOOD, rot=(-0.45, 0, 0))   # lid
    for x in (-0.66, -0.10):
        amphora(cx + 0.38 + x, cy, z0 + 0.03, 0.80, sides=6, handles=False)
    amphora(0.72, 0.15, 0.18, 1.12)
    p = lathe([(0, 0.15), (0.12, 0.19), (0.30, 0.19), (0.36, 0.13)], 0.48, -0.52, 0.18, 8)   # small jar
    kill(p, lambda f: f.normal.z < -0.9)
    commit(p, lambda f: BREAD if f.normal.z > 0.9 else TERRA, smooth=True)


def build_olive(rng):
    p = lathe([(0, 0.46), (0.50, 0.62), (0.52, 0.70), (0.70, 0.70)], 0, 0, 0, 10)
    kill(p, lambda f: abs(f.normal.z) > 0.9)
    commit(p, TERRA, smooth=True)
    commit(ring_band(0.70, 0.70, 0.58, 0.70, 10, "up"), TERRA_FLAT)
    p = bmesh.new()
    poly(p, [Vector((0.58 * math.cos(2 * math.pi * i / 10), 0.58 * math.sin(2 * math.pi * i / 10), 0.62)) for i in range(10)],
         Vector((0, 0, 1)))
    commit(p, OLIVE)
    commit(ring_band(0.58, 0.62, 0.58, 0.70, 10, "in"), TERRA_FLAT)
    curved_tube([(0.0, 0, 0.6), (0.12, 0, 0.95), (-0.05, 0, 1.25), (0.0, 0, 1.5)], [0.17, 0.13, 0.11, 0.09], 6, TRUNK)
    clouds = [(-1.0, 0.0, 1.55, 0.50), (-0.35, 0.1, 2.1, 0.46), (0.45, -0.05, 2.25, 0.50), (1.05, 0.0, 1.9, 0.46)]
    for x, y, z, s in clouds:
        curved_tube([(0.0, 0, 1.35), (x * 0.8, y, z - 0.15)], [0.07, 0.04], 3, TRUNK)
        blob(rng, x - s * 0.3, y, z, s * 0.8, s * 0.75, s * 0.6, FOLIAGE)
        blob(rng, x + s * 0.35, y + 0.05, z + 0.05, s * 0.75, s * 0.7, s * 0.55, FOLIAGE)
        box((0.15, 0.12, 0.19), (x, y - s * 0.62, z + 0.05), OLIVE, rot=(0.3, 0.5, 0))


def build_cypress(rng):
    mound(rng, 0, 0, 0.95, 0.9, 0.2, 8, SAND)
    for a in (0.3, 1.6, 2.6):
        rock(rng, 0.55 * math.cos(a) , -0.55 * math.sin(a), 0.13, 0.12, 0.14, MARBLE)
    p = lathe([(0, 0.20), (0.45, 0.15)], 0, 0, 0.15, 6)
    kill(p, lambda f: abs(f.normal.z) > 0.9)
    commit(p, TRUNK, smooth=True)
    prof = [(0, 0.22), (0.25, 0.62), (0.95, 0.72), (1.8, 0.58), (2.55, 0.34), (3.15, 0.03)]
    p = lathe(prof, 0, 0, 0.55, 10)
    kill(p, lambda f: f.normal.z > 0.98)
    commit(p, CYPRESS, smooth=True)                                         # swirls are painted
    for i in range(6):                                                      # a few lumps for the silhouette
        a, z = i * 2.4, 0.95 + i * 0.36
        rad = 0.70 - 0.11 * i
        blob(rng, rad * math.cos(a), rad * math.sin(a), z, 0.26, 0.26, 0.30, CYPRESS)


def build_fountain(rng):
    n = 8
    commit(ring_band(1.95, 0.0, 1.90, 0.36, n, "out"), BLOCKS)
    commit(ring_band(1.90, 0.36, 1.58, 0.36, n, "up"), BLOCKS)
    commit(ring_band(1.58, 0.20, 1.58, 0.36, n, "in"), BLOCKS)
    p = bmesh.new()
    poly(p, [Vector((1.58 * math.cos(2 * math.pi * i / n), 1.58 * math.sin(2 * math.pi * i / n), 0.26)) for i in range(n)],
         Vector((0, 0, 1)))
    commit(p, WATER)

    def bowl(z, rad, sides):
        p = lathe([(0, rad * 0.25), (0.14, rad * 0.78), (0.30, rad)], 0, 0, z, sides)
        kill(p, lambda f: abs(f.normal.z) > 0.95)
        commit(p, MARBLE_R, smooth=True)
        commit(ring_band(rad, z + 0.30, rad * 0.82, z + 0.30, sides, "up"), MARBLE)
        q = bmesh.new()
        poly(q, [Vector((rad * 0.82 * math.cos(2 * math.pi * i / sides), rad * 0.82 * math.sin(2 * math.pi * i / sides),
                         z + 0.27)) for i in range(sides)], Vector((0, 0, 1)))
        commit(q, WATER)
    p = lathe([(0, 0.52), (0.14, 0.52), (0.20, 0.30), (0.50, 0.44), (0.80, 0.40), (1.0, 0.24)], 0, 0, 0.2, 8)
    kill(p, lambda f: abs(f.normal.z) > 0.95)
    commit(p, MARBLE_R, smooth=True)
    bowl(1.18, 1.10, 12)
    p = lathe([(0, 0.20), (0.22, 0.30), (0.46, 0.16)], 0, 0, 1.45, 8)
    kill(p, lambda f: abs(f.normal.z) > 0.95)
    commit(p, MARBLE_R, smooth=True)
    bowl(1.90, 0.62, 10)
    commit(tube((0, 0, 2.17), (0, 0, 2.62), 0.07, 5), BRONZE_FLAT, smooth=True)   # spout
    commit(tube((0, 0, 2.58), (0.22, 0, 2.58), 0.06, 5), BRONZE_FLAT, smooth=True)
    for a in (0.6, 2.2, 3.7, 5.3):                                          # water falling into the pool
        c, s = math.cos(a), math.sin(a)
        curved_tube([(1.02 * c, 1.02 * s, 1.50), (1.22 * c, 1.22 * s, 1.36), (1.28 * c, 1.28 * s, 0.27)],
                    [0.09, 0.08, 0.10], 4, WATER_FLOW)
    for a in (1.4, 4.5):
        c, s = math.cos(a), math.sin(a)
        curved_tube([(0.56 * c, 0.56 * s, 2.21), (0.70 * c, 0.70 * s, 2.10), (0.74 * c, 0.74 * s, 1.46)],
                    [0.06, 0.055, 0.07], 4, WATER_FLOW)


def build_brazier(rng):
    box((1.05, 1.05, 0.20), (0, 0, 0.10), MARBLE, bevel=0.04, bevel_axis="Z", drop=("-Z",))
    box((0.78, 0.78, 0.62), (0, 0, 0.51), MARBLE, drop=("+Z", "-Z"))
    box((1.02, 1.02, 0.15), (0, 0, 0.895), MARBLE, bevel=0.04, bevel_axis="Z")
    for s in (-1, 1):                                                       # scrolls under the top slab
        commit(tube((s * 0.46, -0.48, 0.80), (s * 0.46, 0.48, 0.80), 0.10, 6), MARBLE, smooth=True)
    zb = 1.09
    for a in (0.8, 2.4, 3.9, 5.5):
        box((0.12, 0.12, 0.16), (0.36 * math.cos(a), 0.36 * math.sin(a), 1.04), BRONZE_FLAT, drop=("+Z", "-Z"))
    p = lathe([(0, 0.22), (0.12, 0.46), (0.30, 0.62), (0.40, 0.65)], 0, 0, zb, 10)
    kill(p, lambda f: abs(f.normal.z) > 0.95)
    commit(p, BRONZE, smooth=True)
    commit(ring_band(0.65, zb + 0.40, 0.56, zb + 0.40, 10, "up"), BRONZE_FLAT)
    p = bmesh.new()
    poly(p, [Vector((0.56 * math.cos(2 * math.pi * i / 10), 0.56 * math.sin(2 * math.pi * i / 10), zb + 0.36)) for i in range(10)],
         Vector((0, 0, 1)))
    commit(p, COALS)
    for s in (-1, 1):
        box((0.10, 0.22, 0.22), (s * 0.70, 0, zb + 0.24), BRONZE_FLAT)
    for x, y, z, k in ((0.0, 0.05, 0.30, 1.5), (-0.26, -0.05, 0.0, 0.9), (0.27, 0.0, 0.02, 0.85), (0.0, -0.22, -0.02, 0.8)):
        p = lathe([(0, 0.03 * k), (0.12 * k, 0.12 * k), (0.30 * k, 0.07 * k), (0.42 * k, 0.005)], x, y, zb + 0.38 + z, 5)
        commit(p, FLAME, smooth=True)                                       # glowing flames


def build_bench(rng):
    for s in (-1, 1):
        x = s * 0.85
        box((0.62, 0.78, 0.14), (x, 0, 0.07), MARBLE, bevel=0.03, bevel_axis="Y", drop=("-Z",))
        box((0.34, 0.66, 0.36), (x, 0, 0.32), MARBLE, drop=("+Z", "-Z"))
        for t in (-1, 1):
            commit(tube((x + t * 0.20, -0.33, 0.40), (x + t * 0.20, 0.33, 0.40), 0.115, 8), MARBLE, smooth=True)
    box((2.5, 0.86, 0.16), (0, 0, 0.58), MARBLE, bevel=0.035, bevel_axis="X", drop=("+Z",))
    p = bmesh.new()                                                         # top: marble | mosaic | marble
    for y0, y1 in ((-0.395, -0.15), (-0.15, 0.15), (0.15, 0.395)):
        poly(p, [Vector((-1.25, y0, 0.66)), Vector((1.25, y0, 0.66)), Vector((1.25, y1, 0.66)), Vector((-1.25, y1, 0.66))],
             Vector((0, 0, 1)))
    commit(p, lambda f: MOSAIC if abs(face_center(f).y) < 0.1 else MARBLE)


def build_stall(rng):
    for sx in (-1, 1):
        for sy, h in ((-1, 2.25), (1, 2.65)):
            box((0.13, 0.13, h), (sx * 1.45, sy * 0.85, h / 2), OWOOD, bevel=0.025, bevel_axis="Z", drop=("-Z",))
    for sy, z in ((-1, 2.10), (1, 2.50)):
        box((3.25, 0.12, 0.12), (0, sy * 0.85, z), OWOOD)
    ys, zs = (-1.0, -0.2, 0.5, 1.0), (2.20, 2.34, 2.52, 2.62)
    p = bmesh.new()                                                         # awning (double sided)
    for (ya, za), (yb, zb) in zip(zip(ys, zs), list(zip(ys, zs))[1:]):
        q = [Vector((-1.5, ya, za)), Vector((1.5, ya, za)), Vector((1.5, yb, zb)), Vector((-1.5, yb, zb))]
        poly(p, q, Vector((0, 0, 1))); poly(p, q, Vector((0, 0, -1)))
    for y, z in ((ys[0], zs[0]), (ys[-1], zs[-1])):
        q = [Vector((-1.5, y, z)), Vector((1.5, y, z)), Vector((1.5, y, z - 0.30)), Vector((-1.5, y, z - 0.30))]
        poly(p, q, Vector((0, -1, 0))); poly(p, q, Vector((0, 1, 0)))
    commit(p, CLOTH)
    box((2.2, 0.75, 0.78), (0, 0.05, 0.39), STALLWALL, drop=("-Z", "+Z"))    # counter
    box((2.7, 1.0, 0.13), (0, 0.0, 0.845), OWOOD, bevel=0.03, bevel_axis="X")
    top = 0.91
    p = lathe([(0, 0.30), (0.26, 0.42)], 0.05, 0.05, top, 8)                # basket of fruit
    kill(p, lambda f: f.normal.z < -0.9)
    commit(p, lambda f: FRUIT if f.normal.z > 0.9 else WEAVE, smooth=True)
    for x, y, z in ((0.85, -0.1, 0.07), (1.10, 0.15, 0.07), (0.97, 0.03, 0.19)):
        blob(rng, x, y, top + z, 0.24, 0.16, 0.085, BREAD)
    for x, k in ((-0.95, 0.52), (-0.66, 0.45)):
        amphora(x, 0.05, top, k, sides=6)
    amphora(1.55, -0.55, 0.16, 0.75, sides=6, tilt=Matrix.Rotation(0.5, 4, 'Y'))


def build_ruins(rng):
    box((2.3, 1.7, 0.26), (0.15, 0.0, 0.13), SANDSTONE, bevel=0.06, drop=("-Z",))
    for x, y, s in ((-1.25, -0.75, 0.42), (1.2, -0.95, 0.5), (1.6, 0.3, 0.45)):   # grass mounds
        rock(rng, x, y, s, s * 0.9, s * 0.45, FOLIAGE)
    # standing broken column: flutes are painted
    cx, cy = 0.75, 0.25
    p = lathe([(0, 0.44), (0.10, 0.44), (0.15, 0.35)], cx, cy, 0.26, 10)
    kill(p, lambda f: abs(f.normal.z) > 0.9)
    commit(p, MARBLE_R, smooth=True)
    p = lathe([(0, 0.34), (1.45, 0.31)], cx, cy, 0.41, 10)
    kill(p, lambda f: f.normal.z < -0.9)
    for v in p.verts:
        if v.co.z > 1.5:
            v.co.z += rng.uniform(-0.22, 0.12)                              # jagged break
    commit(p, lambda f: MARBLE if f.normal.z > 0.5 else FLUTED, smooth=True)
    # fallen drum
    p = tube((-1.45, 0.35, 0.60), (-0.05, 0.75, 0.62), 0.36, 10)
    commit(p, lambda f: MARBLE if abs(f.normal.dot(Vector((0.96, 0.27, 0)))) > 0.9 else FLUTED, smooth=True)
    # ionic capital lying in front
    box((0.80, 0.50, 0.12), (-0.25, -0.35, 0.72), MARBLE)
    for s in (-1, 1):
        commit(tube((-0.25 + s * 0.36, -0.60, 0.55), (-0.25 + s * 0.36, -0.10, 0.55), 0.14, 8), MARBLE, smooth=True)
    box((0.50, 0.44, 0.30), (-0.25, -0.35, 0.41), MARBLE, drop=("+Z", "-Z"))
    leaves(rng, (1.08, 0.0, 1.0), 5, 0.36, 0.2)                              # ivy
    leaves(rng, (1.15, -0.25, 0.48), 6, 0.42, 0.12)


def build_balustrade(rng):
    for s in (-1, 1):
        x = s * 1.45
        box((0.74, 0.62, 0.30), (x, 0, 0.15), MARBLE, bevel=0.03, bevel_axis="Z", drop=("-Z",))
        box((0.58, 0.48, 0.72), (x, 0, 0.66), MARBLE, drop=("+Z", "-Z"))
        box((0.78, 0.66, 0.20), (x, 0, 1.12), MARBLE, bevel=0.04)
        marble_ball(x, 0, 1.43, 0.22)
    box((2.3, 0.44, 0.26), (0, 0, 0.13), MARBLE, drop=("-Z", "+X", "-X"))
    box((2.3, 0.46, 0.045), (0, 0, 0.283), TERRA_FLAT, drop=("-Z", "+X", "-X"))   # orange stripe
    box((2.3, 0.40, 0.13), (0, 0, 1.01), MARBLE, drop=("+X", "-X"))
    for i in range(5):
        x = -0.84 + i * 0.42
        p = lathe([(0, 0.11), (0.06, 0.11), (0.10, 0.065), (0.30, 0.155), (0.50, 0.075), (0.64, 0.075)], x, 0, 0.305, 6)
        kill(p, lambda f: abs(f.normal.z) > 0.9)
        commit(p, MARBLE_R, smooth=True)


# ----------------------------- SCENE HELPERS --------------------------------
def prepare_collection():
    if bpy.context.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    col = bpy.data.collections.get(COLLECTION)
    if col is None:
        col = bpy.data.collections.new(COLLECTION)
        bpy.context.scene.collection.children.link(col)
    for ob in list(col.objects):          # only this collection is cleared
        data = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        if data and data.users == 0:
            bpy.data.meshes.remove(data)
    return col


MATERIAL = None
CURSOR_X = 0.0


def finish(col, name):
    """Turn the current bmesh into an object: origin = centre of the base."""
    global MATERIAL, CURSOR_X
    xs, ys, zs = zip(*[v.co for v in BM.verts])
    off = Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(zs)))
    for v in BM.verts:
        v.co -= off
    limit = math.radians(50)              # = Shade Auto Smooth 50 deg
    for e in BM.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > limit:
            e.smooth = False
    me = bpy.data.meshes.new(name)
    BM.to_mesh(me)
    BM.free()
    if MATERIAL is None:
        MATERIAL = make_material()        # painted once, shared by all props
    me.materials.append(MATERIAL)
    if hasattr(me, "use_auto_smooth"):    # Blender 4.0 only
        me.use_auto_smooth = True
        me.auto_smooth_angle = math.pi
    me.update()
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    width = max(xs) - min(xs)
    ob.location = (CURSOR_X + width / 2, 0, 0)        # layout only; mesh origin stays at its base
    CURSOR_X += width + GAP
    me.calc_loop_triangles()
    tris = len(me.loop_triangles)
    print("%s %-22s %4d tris (budget %d)" % ("OK  " if tris <= BUDGET[name] else "OVER", name, tris, BUDGET[name]))
    return ob


def main():
    col = prepare_collection()
    props = []
    for name, fn in (("SM_Ancient_Arch", build_arch), ("SM_Ancient_Amphorae", build_amphorae),
                     ("SM_Ancient_OliveTree", build_olive), ("SM_Ancient_Cypress", build_cypress),
                     ("SM_Ancient_Fountain", build_fountain), ("SM_Ancient_Brazier", build_brazier),
                     ("SM_Ancient_Bench", build_bench), ("SM_Ancient_MarketStall", build_stall),
                     ("SM_Ancient_Ruins", build_ruins), ("SM_Ancient_Balustrade", build_balustrade)):
        begin()
        fn(random.Random(SEED + len(props)))
        props.append(finish(col, name))
    return props


props = main()


# ----------------------------- QUICK EXPORT ---------------------------------
# Save the .blend first (files go next to it), then uncomment the last line.
# Every prop is exported to its own file with the origin at (0,0,0).
def export_all(objs, fmt="GLB"):
    folder = bpy.path.abspath("//")
    for n in (TEX_NAME + "_BaseColor", TEX_NAME + "_Emissive"):
        img = bpy.data.images.get(n)
        if img:
            img.filepath_raw = folder + n + ".png"
            img.file_format = 'PNG'
            img.save()
    for obj in objs:
        for o in bpy.context.view_layer.objects:
            if o is not None:
                o.select_set(False)
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        keep = obj.location.copy()
        obj.location = (0, 0, 0)
        if fmt == "FBX":      # Unreal / Unity
            bpy.ops.export_scene.fbx(filepath=folder + obj.name + ".fbx", use_selection=True,
                                     object_types={'MESH'}, mesh_smooth_type='FACE',
                                     use_triangles=True, apply_scale_options='FBX_SCALE_ALL',
                                     axis_forward='-Z', axis_up='Y', bake_anim=False,
                                     path_mode='COPY', embed_textures=True)
        else:                 # GLB: Godot / web / Roblox (textures are embedded)
            bpy.ops.export_scene.gltf(filepath=folder + obj.name + ".glb", export_format='GLB',
                                      use_selection=True, export_apply=True)
        obj.location = keep
    print("Exported to", folder)


# export_all(props, "GLB")
# export_all(props, "FBX")
