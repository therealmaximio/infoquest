# ============================================================================
#  JAPANESE PROPS COLLECTION  -  10 stylized low-poly game props (Fortnite-like)
#  Bamboo grove, Bamboo fountain, Stone lantern, Torii gate, Taiko drum,
#  Sake barrels, Arched bridge, Cherry tree, Pine tree, Bamboo fence + gate.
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
COLLECTION = "Japanese_Props"
TEX_NAME = "T_Japanese_Props"
MAT_NAME = "M_Japanese_Props_Atlas"
SEED = 8               # change for other rock / tree shapes
TEX = 1024             # atlas size in px (512 is enough for mobile)
STRIP_M = 2.5          # metres of wood / bamboo per one texture wrap
GAP = 1.2              # distance between props in the row
BUDGET = {"SM_Japan_BambooGrove": 400, "SM_Japan_Fountain": 900, "SM_Japan_StoneLantern": 400,
          "SM_Japan_Torii": 900, "SM_Japan_TaikoDrum": 400, "SM_Japan_SakeBarrels": 400,
          "SM_Japan_Bridge": 900, "SM_Japan_CherryTree": 400, "SM_Japan_PineTree": 400,
          "SM_Japan_BambooFence": 900}

# ----------------------------- SURFACE KINDS --------------------------------
(STONE, ROCKP, MOSSROCK, DROCK, BAMBOO, YBAMBOO, RED, RED_ROUND, OWOOD, DWOOD, BARK, FOLIAGE, LEAF,
 PINK, DIRT, SLATE, BARREL, DRUMHEAD, WATER, GATEDOOR, GLOW, STUMP, HOLLOW, GOLD) = range(24)
EMBLEM = 40                     # EMBLEM + colour index (0 red, 1 blue, 2 gold)

# Atlas layout in px for a 1024 sheet (y = 0 is the TOP of the image)
Y_STONE, Y_ROCKP, Y_MOSS, Y_DROCK, Y_BAMBOO, Y_YBAMBOO = 0, 128, 176, 240, 288, 352
Y_RED, Y_OWOOD, Y_DWOOD, Y_BARK, Y_FOLIAGE, Y_PINK = 400, 464, 528, 592, 640, 704
Y_DIRT, Y_SLATE, Y_BARREL, Y_T, Y_END = 768, 816, 864, 928, 1024
X_DRUM, X_WATER, X_GATE, X_EMB, X_GLOW, X_STUMP, X_HOLLOW, X_GOLD = 0, 96, 192, 288, 480, 544, 608, 672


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

    # --- light stone blocks (2 courses) ---
    for c in range(2):
        blocks(c * 64, 64, [(0.66, 0.64, 0.60), (0.60, 0.60, 0.63), (0.70, 0.67, 0.62)], (0.30, 0.29, 0.31), 90, 170)

    # --- plain carved stone with scratches and moss specks ---
    Rp = f3(0.57, 0.58, 0.62) * (0.88 + 0.20 * noise(48, S, 8, 16) + 0.06 * noise(48, S, 2, 2))
    for _ in range(70):
        x, y, ln = int(r.integers(0, S - 12)), int(r.integers(3, 42)), int(r.integers(4, 11))
        for k in range(ln):
            Rp[y + k // 3, x + k] *= 0.72
    Yg, Xg = np.mgrid[0:48, 0:S]
    for _ in range(26):
        cx, cy = int(r.integers(0, S)), int(r.integers(4, 44))
        Rp[np.hypot((Xg - cx) / 1.8, Yg - cy) < float(r.uniform(2, 5))] = f3(0.50, 0.70, 0.22)
    A[Y_ROCKP:Y_MOSS] = np.clip(Rp, 0, 1)

    # --- mossy rock: moss on top, grey stone below ---
    t = np.linspace(0, 1, 64, dtype=np.float32)[:, None, None]
    Mr = f3(0.52, 0.54, 0.58) * (1.08 - 0.40 * t) * (0.92 + 0.14 * noise(64, S, 8, 8))
    edge = 0.30 + 0.18 * noise(64, S, 64, 12)
    moss = np.clip((edge - t) * 14, 0, 1)
    Mr = Mr * (1 - moss) + f3(0.52, 0.74, 0.20) * (0.88 + 0.2 * noise(64, S, 4, 4)) * moss
    A[Y_MOSS:Y_DROCK] = np.clip(Mr, 0, 1)

    # --- black stone / lacquer ---
    Dr = f3(0.13, 0.13, 0.16) * (0.75 + 0.6 * noise(48, S, 8, 32))
    Dr[:3] *= 1.9; Dr[-3:] *= 0.6
    A[Y_DROCK:Y_BAMBOO] = np.clip(Dr, 0, 1)

    # --- bamboo: painted nodes every 128 px, round shading across ---
    def bamboo(y, h, col):
        yy = np.arange(h)
        shade = (0.72 + 0.42 * np.sqrt(np.clip(1 - ((yy - h * 0.42) / (h * 0.62)) ** 2, 0, 1)))[:, None, None]
        B = np.ones((h, S, 3), np.float32) * f3(*col) * shade * (0.94 + 0.10 * noise(h, S, 4, 64))
        xn = np.arange(S) % 128
        B[:, xn < 7] *= 0.42
        B[:, (xn >= 7) & (xn < 13)] *= 1.22
        B[:, xn >= 122] *= 1.15
        A[y:y + h] = np.clip(B, 0, 1)
    bamboo(Y_BAMBOO, 64, (0.38, 0.70, 0.17))
    bamboo(Y_YBAMBOO, 48, (0.82, 0.78, 0.27))

    wood(Y_RED, Y_OWOOD, (0.82, 0.17, 0.11))                 # red lacquered wood
    wood(Y_OWOOD, Y_DWOOD, (0.80, 0.50, 0.24))               # orange wood
    wood(Y_DWOOD, Y_BARK, (0.27, 0.18, 0.16))                # dark wood

    # --- patchwork bark ---
    blocks(Y_BARK, 48, [(0.52, 0.28, 0.15), (0.43, 0.22, 0.13), (0.76, 0.52, 0.22), (0.58, 0.31, 0.16)],
           (0.20, 0.10, 0.07), 40, 90, gap=2)

    # --- foliage: light top -> dark underside ---
    t = np.linspace(0, 1, 64, dtype=np.float32)[:, None, None]
    Fo = (f3(0.46, 0.78, 0.36) * (1 - t) + f3(0.08, 0.34, 0.24) * t) * (0.93 + 0.12 * noise(64, S, 8, 16))
    A[Y_FOLIAGE:Y_PINK] = np.clip(Fo, 0, 1)

    # --- cherry blossom cloud with painted flowers ---
    Pk = (f3(1.0, 0.82, 0.82) * (1 - t) + f3(0.86, 0.42, 0.56) * t) * (0.95 + 0.08 * noise(64, S, 8, 16))
    Yp, Xp = np.mgrid[0:64, 0:S]
    for _ in range(46):
        cx, cy = int(r.integers(10, S - 10)), int(r.integers(9, 50))
        for k in range(5):
            a = k * 2 * math.pi / 5 + float(r.uniform(0, 1))
            Pk[np.hypot(Xp - cx - 4.5 * math.cos(a), Yp - cy - 4.5 * math.sin(a)) < 3.4] = f3(1.0, 0.94, 0.96)
        Pk[np.hypot(Xp - cx, Yp - cy) < 2.2] = f3(0.96, 0.46, 0.56)
    A[Y_PINK:Y_DIRT] = np.clip(Pk, 0, 1)

    # --- dirt with pebbles: top of band = centre of the mound ---
    t = np.linspace(0, 1, 48, dtype=np.float32)[:, None, None]
    Di = (f3(0.62, 0.41, 0.22) * (1 - t) + f3(0.42, 0.26, 0.14) * t) * (0.90 + 0.18 * noise(48, S, 4, 4))
    Yd, Xd = np.mgrid[0:48, 0:S]
    for _ in range(40):
        cx, cy = int(r.integers(0, S)), int(r.integers(4, 44))
        Di[np.hypot((Xd - cx) / 1.6, Yd - cy) < float(r.uniform(1.5, 3.5))] = f3(0.62, 0.60, 0.62)
    A[Y_DIRT:Y_SLATE] = np.clip(Di, 0, 1)

    # --- slate roof tiles, 2 staggered rows ---
    Sl = np.ones((48, S, 3), np.float32) * f3(0.30, 0.31, 0.40)
    for row in range(2):
        ys = slice(row * 24, row * 24 + 24)
        xo = (np.arange(S) + row * 24) % S
        Sl[ys] *= np.repeat(r.uniform(0.82, 1.14, S // 48 + 1).astype(np.float32), 48)[xo][None, :, None]
        Sl[ys][:, (xo % 48) < 2] *= 0.5
        Sl[row * 24:row * 24 + 2] *= 1.25
        Sl[row * 24 + 21:row * 24 + 24] *= 0.50
    A[Y_SLATE:Y_BARREL] = np.clip(Sl * (0.94 + 0.10 * noise(48, S, 8, 8)), 0, 1)

    # --- sake barrel: cream staves, two painted rope bands ---
    Yb, Xb = np.mgrid[0:64, 0:S]
    Br = np.ones((64, S, 3), np.float32) * f3(0.97, 0.93, 0.81) * (0.95 + 0.07 * noise(64, S, 32, 4))
    Br[:, (np.arange(S) % 32) < 2] *= 0.74
    rope = f3(0.82, 0.67, 0.40) * np.where(((Xb + Yb * 2) % 10) < 3, 0.68, 1.0)[..., None]
    for y0 in (9, 46):
        Br[y0:y0 + 9] = rope[y0:y0 + 9]
        Br[y0 + 9:y0 + 11] *= 0.7
    Br[:4] = f3(0.80, 0.50, 0.24); Br[-4:] = f3(0.70, 0.40, 0.20)
    A[Y_BARREL:Y_T] = np.clip(Br, 0, 1)

    # --- tiles: drum head | water | gate door | 3 emblems | glow | stump | hollow | gold ---
    Yt, Xt = np.mgrid[0:96, 0:96]
    d, th = np.hypot(Xt - 48, Yt - 48), np.arctan2(Yt - 48, Xt - 48)
    Dh = np.ones((96, 96, 3), np.float32) * f3(0.55, 0.12, 0.08)
    Dh[d < 46] = f3(0.97, 0.91, 0.75)
    Dh[(d < 31) & (d > 5) & (((th + d * 0.16) % (2 * math.pi)) < 2.5)] = f3(0.76, 0.23, 0.13)
    for k in range(16):
        a = k * 2 * math.pi / 16
        Dh[np.hypot(Xt - 48 - 40 * math.cos(a), Yt - 48 - 40 * math.sin(a)) < 3.6] = f3(0.10, 0.09, 0.11)
    A[Y_T:Y_END, X_DRUM:X_DRUM + 96] = Dh
    Wt = np.ones((96, 96, 3), np.float32) * f3(0.20, 0.80, 0.80) * (0.90 + 0.20 * noise(96, 96, 16, 16))
    Wt[(d % 13) < 2] = f3(0.70, 0.97, 0.95)
    A[Y_T:Y_END, X_WATER:X_WATER + 96] = np.clip(Wt, 0, 1)
    Gd = np.ones((96, 96, 3), np.float32) * f3(0.84, 0.56, 0.26) * (0.90 + 0.18 * noise(96, 96, 48, 3))
    Gd[:, (np.arange(96) % 16) < 2] *= 0.6
    for y0 in (8, 44, 78):
        Gd[y0:y0 + 10] = f3(0.92, 0.66, 0.34); Gd[y0 + 10:y0 + 12] *= 0.6
    Gd[12:22, 86:96] = f3(0.2, 0.2, 0.24); Gd[72:82, 86:96] = f3(0.2, 0.2, 0.24)
    A[Y_T:Y_END, X_GATE:X_GATE + 96] = np.clip(Gd, 0, 1)
    Ye, Xe = np.mgrid[0:64, 0:64]
    de, te = np.hypot(Xe - 32, Ye - 32), np.arctan2(Ye - 32, Xe - 32)
    for i, c in enumerate(((0.88, 0.20, 0.16), (0.20, 0.44, 0.88), (0.92, 0.70, 0.20))):
        Em = np.ones((64, 64, 3), np.float32) * f3(0.97, 0.93, 0.81)
        Em[de < 27] = f3(*c)
        Em[(de < 27) & (((te * 3 / (2 * math.pi) + de / 27.0) % 1.0) < 0.10)] = f3(0.97, 0.93, 0.81)
        A[Y_T:Y_T + 64, X_EMB + i * 64:X_EMB + i * 64 + 64] = Em
    Gl = np.ones((64, 64, 3), np.float32) * f3(0.52, 0.53, 0.57)
    dg = np.clip(np.hypot(Xe - 32, Ye - 32) / 30.0, 0, 1)[..., None]
    glow = f3(1.0, 0.88, 0.45) * (1 - dg) + f3(1.0, 0.62, 0.16) * dg
    Gl[11:53, 11:53] = glow[11:53, 11:53]
    Gl[9:11, 9:55] *= 0.6; Gl[9:55, 9:11] *= 0.6
    A[Y_T:Y_T + 64, X_GLOW:X_GLOW + 64] = Gl
    E[Y_T + 11:Y_T + 53, X_GLOW + 11:X_GLOW + 53] = glow[11:53, 11:53]
    St = np.ones((64, 64, 3), np.float32) * f3(0.38, 0.70, 0.17)
    St[de < 28] = f3(0.95, 0.86, 0.62)
    St[(de < 28) & ((de % 8) < 1.6)] = f3(0.86, 0.70, 0.44)
    A[Y_T:Y_T + 64, X_STUMP:X_STUMP + 64] = St
    Ho = np.ones((64, 64, 3), np.float32) * f3(0.38, 0.70, 0.17)
    Ho[de < 30] = f3(0.84, 0.76, 0.38); Ho[de < 21] = f3(0.26, 0.18, 0.10)
    A[Y_T:Y_T + 64, X_HOLLOW:X_HOLLOW + 64] = Ho
    Go = np.ones((32, 32, 3), np.float32) * f3(0.94, 0.71, 0.22)
    Go[:10, :10] *= 1.15; Go[-6:] *= 0.78
    A[Y_T:Y_T + 32, X_GOLD:X_GOLD + 32] = np.clip(Go, 0, 1)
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
            masonry(faces, Y_STONE, 2, 0.35, off)
        elif kind == ROCKP:
            strip_along(faces, Y_ROCKP, Y_ROCKP, Y_MOSS)
        elif kind == MOSSROCK:
            by_height(faces, Y_MOSS, Y_DROCK, off)
        elif kind == DROCK:
            strip_along(faces, Y_DROCK, Y_DROCK, Y_BAMBOO)
        elif kind == BAMBOO:
            strip_along(faces, Y_BAMBOO, Y_BAMBOO, Y_YBAMBOO)
        elif kind == YBAMBOO:
            strip_along(faces, Y_YBAMBOO, Y_YBAMBOO, Y_RED)
        elif kind == RED:
            strip_along(faces, Y_RED, Y_RED + 16, Y_OWOOD)
        elif kind == RED_ROUND:
            around(faces, Y_RED + 20, Y_OWOOD - 6, 256, off)
        elif kind == OWOOD:
            strip_along(faces, Y_OWOOD, Y_OWOOD + 16, Y_DWOOD)
        elif kind == DWOOD:
            strip_along(faces, Y_DWOOD, Y_DWOOD + 16, Y_BARK)
        elif kind == BARK:
            strip_along(faces, Y_BARK, Y_BARK, Y_FOLIAGE)
        elif kind == FOLIAGE:
            by_height(faces, Y_FOLIAGE, Y_PINK, off)
        elif kind == LEAF:                         # leaf base (highest point) = light, tip = dark
            for f in faces:
                fz = [l.vert.co.z for l in f.loops]
                fo = UV_RNG.uniform(0, 1024)
                for i, l in enumerate(f.loops):
                    t = (l.vert.co.z - min(fz)) / max(max(fz) - min(fz), 1e-4)
                    put(l, fo + 14 * (i % 2), band(Y_FOLIAGE, Y_PINK, 0.25 + 0.75 * t))
        elif kind == PINK:
            around(faces, Y_PINK, Y_DIRT, 256, off)
        elif kind == DIRT:
            by_height(faces, Y_DIRT, Y_SLATE, off)
        elif kind == SLATE:
            strip_along(faces, Y_SLATE, Y_SLATE, Y_BARREL)
        elif kind == BARREL:
            around(faces, Y_BARREL, Y_T, 256, off)
        elif kind == DRUMHEAD:
            fit_each(faces, X_DRUM, Y_T, 96, 96)
        elif kind == WATER:
            fit_each(faces, X_WATER, Y_T, 96, 96)
        elif kind == GATEDOOR:
            fit_each(faces, X_GATE, Y_T, 96, 96)
        elif kind == GLOW:
            fit_each(faces, X_GLOW, Y_T, 64, 64)
        elif kind == STUMP:
            fit_each(faces, X_STUMP, Y_T, 64, 64)
        elif kind == HOLLOW:
            fit_each(faces, X_HOLLOW, Y_T, 64, 64)
        elif kind == GOLD:
            fit_each(faces, X_GOLD + 4, Y_T + 4, 24, 24)
        else:                                      # EMBLEM + colour
            fit_each(faces, X_EMB + (kind - EMBLEM) * 64, Y_T, 64, 64)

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
    """Quads between two circles; hint = 'up' | 'in' | 'out' fixes the normals."""
    p = bmesh.new()
    for i in range(sides):
        a0, a1 = 2 * math.pi * i / sides, 2 * math.pi * (i + 1) / sides
        am = (a0 + a1) / 2
        want = {"up": Vector((0, 0, 1)), "out": Vector((math.cos(am), math.sin(am), 0)),
                "in": Vector((-math.cos(am), -math.sin(am), 0))}[hint]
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


def stalk(p0, p1, radius, kind=None, end=None, sides=6):
    """Bamboo stalk: painted nodes come from the texture."""
    p = tube(p0, p1, radius, sides)
    d = (Vector(p1) - Vector(p0)).normalized()
    kill(p, lambda f: f.normal.dot(d) < -0.9)
    commit(p, lambda f: (end if end is not None else HOLLOW) if f.normal.dot(d) > 0.9 else (kind if kind is not None else BAMBOO),
           smooth=True)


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


def arch_beam(xs, zf, y, w, h, kind, smooth=False):
    """Beam that follows the bridge arch: rings along X."""
    rings = []
    for i, x in enumerate(xs):
        xa, xb = xs[max(i - 1, 0)], xs[min(i + 1, len(xs) - 1)]
        t = Vector((xb - xa, 0, zf(xb) - zf(xa))).normalized()
        n = Vector((-t.z, 0, t.x)) * (h / 2)
        c = Vector((x, y, zf(x)))
        rings.append([c - n - Vector((0, w / 2, 0)), c - n + Vector((0, w / 2, 0)),
                      c + n + Vector((0, w / 2, 0)), c + n - Vector((0, w / 2, 0))])
    commit(loft(rings), kind, smooth=smooth)


# ----------------------------- THE 10 PROPS ---------------------------------
def build_bamboo_grove(rng):
    mound(rng, 0, 0, 1.75, 1.35, 0.14, 10, DIRT)
    specs = [(-1.0, 0.2, 1.75, 0.11, True), (-0.62, 0.42, 2.75, 0.14, True), (-0.22, 0.55, 2.55, 0.14, False),
             (0.12, 0.30, 2.05, 0.11, True), (0.45, 0.55, 2.95, 0.15, False), (0.85, 0.36, 2.65, 0.14, True),
             (1.2, 0.12, 1.55, 0.10, True)]
    for x, y, h, rad, leafy in specs:
        top = (x * 1.12 + rng.uniform(-0.05, 0.05), y, h)
        stalk((x, y, 0.05), top, rad)
        if leafy:
            leaves(rng, (top[0], top[1], top[2] + 0.04), 6, 0.62, 0.34)
    for x in (-0.42, 0.52):                                             # cut stumps
        stalk((x, -0.45, 0.05), (x, -0.45, 0.42), 0.21, end=STUMP, sides=8)


def build_fountain(rng):
    n = 8
    commit(ring_band(1.18, 0.0, 1.06, 0.40, n, "out"), STONE)
    commit(ring_band(1.06, 0.40, 0.76, 0.40, n, "up"), STONE)
    commit(ring_band(0.76, 0.18, 0.76, 0.40, n, "in"), STONE)
    p = bmesh.new()
    poly(p, [Vector((0.76 * math.cos(2 * math.pi * i / n), 0.76 * math.sin(2 * math.pi * i / n), 0.27))
             for i in range(n)], Vector((0, 0, 1)))
    commit(p, WATER)
    for x, y, h, rad in ((1.05, 0.78, 1.25, 0.15), (1.36, 0.52, 1.75, 0.17), (1.62, 0.20, 1.2, 0.15)):
        stalk((x, y, 0), (x, y, h), rad, sides=8)
    stalk((1.30, 0.50, 1.38), (0.30, 0.10, 1.02), 0.12, sides=8)        # spout
    curved_tube([(0.33, 0.11, 1.0), (0.12, 0.03, 0.82), (0.04, 0.0, 0.5), (0.02, 0.0, 0.27)],
                [0.085, 0.085, 0.075, 0.10], 6, WATER)
    leaves(rng, (1.02, 0.60, 0.85), 3, 0.42, 0.18)
    leaves(rng, (1.72, 0.05, 0.80), 4, 0.46, 0.2)


def build_lantern(rng):
    box((1.0, 1.0, 0.22), (0, 0, 0.11), ROCKP, bevel=0.05, drop=("-Z",))
    p = lathe([(0, 0.44), (0.14, 0.40)], 0, 0, 0.22, 8)
    kill(p, lambda f: f.normal.z < -0.9)
    commit(p, ROCKP, smooth=True)
    p = ico(2, 0.40)
    kill(p, lambda f: abs(face_center(f).z) > 0.33)
    commit(p, ROCKP, Matrix.Translation((0, 0, 0.70)), smooth=True)
    box((0.96, 0.96, 0.17), (0, 0, 1.13), ROCKP, bevel=0.05)
    box((0.60, 0.60, 0.50), (0, 0, 1.46), GLOW, drop=("+Z", "-Z"))      # 4 painted glowing windows
    commit(hip_skirt([(0.20, 2.02, 0.0), (0.50, 1.84, 0.02), (0.80, 1.76, 0.14)], 0.09), ROCKP)
    box((0.34, 0.34, 0.14), (0, 0, 2.06), ROCKP)
    p = lathe([(0, 0.07), (0.07, 0.15), (0.19, 0.17), (0.31, 0.10), (0.35, 0.02)], 0, 0, 2.12, 6)
    kill(p, lambda f: f.normal.z < -0.9)
    commit(p, ROCKP, smooth=True)


def build_torii(rng):
    for s in (-1, 1):
        x = s * 1.35
        for ang in (0.4, 1.9, 3.5, 5.0):                               # black base stones
            rock(rng, x + 0.30 * math.cos(ang), 0.30 * math.sin(ang), 0.30, 0.27, 0.42, DROCK)
        p = ico(2, 0.43)
        kill(p, lambda f: face_center(f).z < -0.30)
        commit(p, RED_ROUND, Matrix.Translation((x, 0, 0.72)), smooth=True)
        p = tube((x, 0, 1.0), (x, 0, 3.0), 0.14, 8)
        kill(p, lambda f: abs(f.normal.z) > 0.9)
        commit(p, RED, smooth=True)
        box((0.40, 0.40, 0.12), (x, 0, 2.92), RED, drop=("+Z",))
    box((3.5, 0.15, 0.27), (0, 0, 2.25), RED)
    box((3.8, 0.22, 0.24), (0, 0, 3.10), RED, bevel=0.03, bevel_axis="X")
    xs = [-2.2, -1.75, -1.1, 0.0, 1.1, 1.75, 2.2]                       # black curved top beam
    rings = []
    for x in xs:
        z = 3.22 + 0.30 * (abs(x) / 2.2) ** 2.4
        hh = 0.20 + 0.10 * (abs(x) / 2.2) ** 2
        rings.append([Vector((x, -0.20, z)), Vector((x, 0.20, z)),
                      Vector((x, 0.26, z + hh)), Vector((x, -0.26, z + hh))])
    commit(loft(rings), DROCK)
    box((0.34, 0.08, 0.44), (0, -0.02, 2.68), GOLD, bevel=0.02)


def build_taiko(rng):
    zc = 1.02
    rings = [[Vector((rad * math.cos(2 * math.pi * i / 12), y, zc + rad * math.sin(2 * math.pi * i / 12)))
              for i in range(12)] for y, rad in ((-0.52, 0.50), (-0.18, 0.585), (0.18, 0.585), (0.52, 0.50))]
    commit(loft(rings), lambda f: DRUMHEAD if abs(f.normal.y) > 0.9 else RED, smooth=True)
    for y in (-0.36, 0.36):                                             # X-shaped stand
        for s in (-1, 1):
            box((0.13, 0.15, 1.45), (0, y, 0.52), DWOOD, rot=(0, s * 0.72, 0), bevel=0.02, bevel_axis="Z")
    box((0.12, 0.72, 0.12), (0, 0, 0.50), DWOOD, drop=("+Y", "-Y"))
    for s in (-1, 1):                                                   # drum sticks
        commit(tube((s * 0.07 - 0.18, -0.28, zc + 0.615), (s * 0.07 + 0.12, 0.34, zc + 0.615), 0.035, 5), OWOOD, smooth=True)


def build_barrels(rng):
    for x in (-0.72, 0.0, 0.72):                                        # pallet
        box((0.16, 1.95, 0.12), (x, 0, 0.06), OWOOD, drop=("+Z", "-Z"))
    for i in range(4):
        box((1.95, 0.44, 0.06), (0, -0.735 + i * 0.49, 0.15), OWOOD, drop=("-Z",))
    k = 0
    for layer in range(2):
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y, z = sx * 0.47, sy * 0.47, 0.18 + layer * 0.80
                p = lathe([(0, 0.36), (0.38, 0.445), (0.76, 0.36)], x, y, z, 8)
                kill(p, lambda f: f.normal.z < -0.9)
                commit(p, lambda f: OWOOD if f.normal.z > 0.9 else BARREL, smooth=True)
                q = bmesh.new()                                         # emblem decal on the outer side
                yy = y + sy * 0.452
                poly(q, [Vector((x - 0.17, yy, z + 0.21)), Vector((x + 0.17, yy, z + 0.21)),
                         Vector((x + 0.17, yy, z + 0.55)), Vector((x - 0.17, yy, z + 0.55))], Vector((0, sy, 0)))
                commit(q, EMBLEM + (0, 1, 0, 2, 1, 0, 2, 0)[k])
                k += 1


def build_bridge(rng):
    zf = lambda x: 0.52 + 0.55 * (1 - (x / 2.3) ** 2)
    xs9 = [-2.3 + i * 4.6 / 8 for i in range(9)]
    xs5 = [-2.3 + i * 4.6 / 4 for i in range(5)]
    arch_beam(xs9, zf, 0.0, 1.75, 0.10, OWOOD)                          # deck: every segment = one plank
    for s in (-1, 1):
        arch_beam(xs5, lambda x: zf(x) - 0.16, s * 0.72, 0.14, 0.22, DWOOD)
        arch_beam(xs5, lambda x: zf(x) + 0.80, s * 0.80, 0.09, 0.09, RED)
        arch_beam(xs5, lambda x: zf(x) + 0.45, s * 0.80, 0.06, 0.07, RED)
        for x in (-1.15, -0.4, 0.4, 1.15):
            box((0.09, 0.07, 0.80), (x, s * 0.80, zf(x) + 0.42), RED, drop=("+Z", "-Z"))
        for e in (-1, 1):
            x = e * 2.05
            box((0.22, 0.22, 1.0), (x, s * 0.80, zf(x) + 0.50), RED, bevel=0.03, bevel_axis="Z", drop=("-Z",))
            commit(ico(1, 0.15), GOLD, Matrix.Translation((x, s * 0.80, zf(x) + 1.12)), smooth=True)
            box((0.20, 0.20, zf(x) - 0.2), (x, s * 0.72, (zf(x) - 0.2) / 2 + 0.1), OWOOD, drop=("+Z", "-Z"))
            box((0.42, 0.42, 0.16), (x, s * 0.72, 0.08), STONE, drop=("-Z",))


def build_cherry(rng):
    for x, y, s in ((-0.62, -0.05, 0.62), (0.15, -0.60, 0.66), (0.72, 0.20, 0.60)):
        rock(rng, x, y, s, s * 0.95, s * 1.0, MOSSROCK, sub=2 if s > 0.63 else 1)
    curved_tube([(0.05, 0, 0.1), (0.22, 0, 0.55), (0.0, 0, 1.0), (-0.12, 0, 1.4), (0.05, 0, 1.75)],
                [0.20, 0.15, 0.12, 0.10, 0.08], 6, DWOOD)
    curved_tube([(0.0, 0, 1.0), (-0.45, 0.05, 1.25), (-0.75, 0.05, 1.5)], [0.06, 0.05, 0.04], 4, DWOOD)
    curved_tube([(-0.05, 0, 1.3), (0.45, -0.05, 1.45), (0.8, 0.0, 1.65)], [0.06, 0.05, 0.04], 4, DWOOD)
    blob(rng, 0.05, 0.0, 2.25, 0.85, 0.80, 0.62, PINK, sub=2)
    blob(rng, -0.85, 0.05, 1.75, 0.60, 0.55, 0.45, PINK)
    blob(rng, 0.88, 0.0, 1.9, 0.58, 0.55, 0.45, PINK)
    blob(rng, 0.0, -0.55, 1.85, 0.52, 0.45, 0.40, PINK)
    blob(rng, 0.1, 0.55, 1.95, 0.55, 0.45, 0.40, PINK)


def build_pine(rng):
    mound(rng, 0, 0, 0.85, 0.80, 0.22, 8, MOSSROCK)
    for x, y in ((-0.55, -0.35), (0.6, -0.3)):
        rock(rng, x, y, 0.24, 0.22, 0.30, ROCKP)
    pts = [(0.0, 0, 0.15), (0.05, 0, 0.6), (0.55, 0, 1.0), (0.45, 0, 1.45), (-0.2, 0, 1.75), (-0.25, 0, 2.15), (0.1, 0, 2.5)]
    curved_tube(pts, [0.24, 0.21, 0.19, 0.17, 0.15, 0.12, 0.08], 6, BARK)   # every face = one bark plate
    for a in (0.5, 3.6):                                                # roots
        box((0.55, 0.11, 0.11), (0.28 * math.cos(a), 0.28 * math.sin(a), 0.25), BARK,
            rot=(0, 0.45, a), drop=("-X",))
    clouds = [((1.25, 0, 1.25), (0.55, 0, 1.0), 0.50), ((-0.95, 0, 1.15), (-0.1, 0, 0.95), 0.36),
              ((-1.0, 0, 2.2), (-0.22, 0, 1.8), 0.55), ((1.0, 0, 2.3), (0.4, 0, 1.5), 0.45), ((0.15, 0, 3.0), (0.1, 0, 2.5), 0.62)]
    for c, start, s in clouds:
        curved_tube([start, (c[0], 0, c[2] - 0.1)], [0.06, 0.04], 3, BARK)
        blob(rng, c[0] - s * 0.35, 0.0, c[2], s * 0.8, s * 0.75, s * 0.42, FOLIAGE)
        blob(rng, c[0] + s * 0.40, 0.05, c[2] + 0.03, s * 0.75, s * 0.70, s * 0.40, FOLIAGE)


def build_fence(rng):
    for s in (-1, 1):
        for i in range(2):                                              # stone footing
            box((0.86, 0.36, 0.30), (s * (1.25 + i * 0.88), 0, 0.15), STONE, bevel=0.04, bevel_axis="Y", drop=("-Z",))
        for i in range(6):                                              # bamboo stalks (green / yellow)
            x, h = s * (0.94 + i * 0.29), rng.uniform(1.55, 1.95)
            stalk((x, 0, 0.28), (x, 0, 0.28 + h), 0.135, kind=(BAMBOO, YBAMBOO, BAMBOO)[i % 3])
        for z in (0.85, 1.45):                                          # rails + rope knots
            stalk((s * 0.78, -0.17, z), (s * 2.6, -0.17, z), 0.075, kind=YBAMBOO)
            for x in (1.23, 2.1):
                box((0.13, 0.13, 0.20), (s * x, -0.17, z), DROCK, rot=(0, 0.5, 0))
        box((0.30, 0.34, 2.15), (s * 0.60, 0, 1.075), DROCK, bevel=0.04, bevel_axis="Z", drop=("-Z",))  # gate pillars
        box((0.44, 0.045, 1.55), (s * 0.225, 0, 0.90), lambda f: GATEDOOR if abs(f.normal.y) > 0.9 else OWOOD)
    box((1.9, 0.26, 0.16), (0, 0, 2.20), DWOOD)
    for t in (-1, 1):                                                   # tiled roof over the gate
        box((2.1, 0.62, 0.07), (0, t * 0.24, 2.45), SLATE, rot=(-t * 0.5, 0, 0))
    stalk((-1.1, 0, 2.60), (1.1, 0, 2.60), 0.08, kind=DROCK, end=DROCK)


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
    for name, fn in (("SM_Japan_BambooGrove", build_bamboo_grove), ("SM_Japan_Fountain", build_fountain),
                     ("SM_Japan_StoneLantern", build_lantern), ("SM_Japan_Torii", build_torii),
                     ("SM_Japan_TaikoDrum", build_taiko), ("SM_Japan_SakeBarrels", build_barrels),
                     ("SM_Japan_Bridge", build_bridge), ("SM_Japan_CherryTree", build_cherry),
                     ("SM_Japan_PineTree", build_pine), ("SM_Japan_BambooFence", build_fence)):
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
