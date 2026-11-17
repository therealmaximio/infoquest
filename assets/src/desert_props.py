# ============================================================================
#  DESERT PROPS COLLECTION  -  10 stylized low-poly game props (Fortnite-like)
#  Layered rocks, Bazaar stall, Campfire, Cargo crates and pots, Gate wall,
#  Well, Date palm, Cactus, Rope fence, Barrels with a ladder.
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
COLLECTION = "Desert_Props"
TEX_NAME = "T_Desert_Props"
MAT_NAME = "M_Desert_Props_Atlas"
SEED = 44              # change for other rock / plant shapes
TEX = 1024             # atlas size in px (512 is enough for mobile)
STRIP_M = 2.5          # metres of surface per one texture wrap
GAP = 1.2              # distance between props in the row
BUDGET = {"SM_Desert_Rocks": 400, "SM_Desert_BazaarStall": 900, "SM_Desert_Campfire": 400,
          "SM_Desert_Cargo": 400, "SM_Desert_Gate": 900, "SM_Desert_Well": 900,
          "SM_Desert_DatePalm": 400, "SM_Desert_Cactus": 400, "SM_Desert_RopeFence": 400,
          "SM_Desert_Barrels": 400}

# ----------------------------- SURFACE KINDS --------------------------------
(STONE, ADOBE, ADOBE_R, ROCKLAYER, DROCK, OWOOD, DWOOD, BARREL, CLOTH, SAND, CACTUS, PALM, LEAF, SUCC,
 ROPE, POT, FLAME, COALS, FRUIT, DATES, DATEBALL, SPICE, WEAVE, WATER, LOGEND, CRATE, FLOWER, LINEN, IRON) = range(29)

# Atlas layout in px for a 1024 sheet (y = 0 is the TOP of the image)
Y_STONE, Y_ADOBE, Y_ROCK, Y_DROCK, Y_OWOOD, Y_DWOOD, Y_BARREL, Y_CLOTH = 0, 128, 256, 320, 368, 432, 496, 560
Y_SAND, Y_CACTUS, Y_PALM, Y_FOLIAGE, Y_SUCC, Y_ROPE, Y_POT, Y_T, Y_END = 624, 672, 736, 784, 848, 880, 904, 936, 1024
(X_FLAME, X_COALS, X_FRUIT, X_DATES, X_SPICE, X_WEAVE, X_WATER, X_LOGEND, X_CRATE, X_FLOWER, X_LINEN, X_IRON) = \
    (0, 64, 128, 192, 256, 320, 384, 448, 512, 576, 608, 672)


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

    def adobe(y0, h, n_patches):
        P = f3(0.90, 0.64, 0.40) * (0.93 + 0.10 * noise(h, S, 32, 32) + 0.04 * noise(h, S, 8, 8))
        t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
        A[y0:y0 + h] = np.clip(P * (1.06 - 0.16 * t ** 2), 0, 1)
        brick = [(0.90, 0.42, 0.15), (0.94, 0.52, 0.20), (0.86, 0.36, 0.14), (0.96, 0.89, 0.66)]
        for _ in range(n_patches):
            cx, cy = int(r.integers(0, S)), y0 + int(r.integers(int(h * 0.3), h - 44))
            for row in range(int(r.integers(2, 4))):
                x = cx + (15 if row % 2 else 0) + int(r.integers(-6, 6))
                for _ in range(int(r.integers(1, 4))):
                    y = cy + row * 13
                    b = np.ones((11, 28, 3), np.float32) * f3(*brick[int(r.integers(4))]) * float(r.uniform(0.92, 1.06))
                    b[:2] *= 1.14; b[-2:] *= 0.80; b[:, -2:] *= 0.86
                    A[np.ix_(np.arange(y - 2, y + 13), np.arange(x - 2, x + 30) % S)] *= 0.86
                    A[np.ix_(np.arange(y, y + 11), np.arange(x, x + 28) % S)] = np.clip(b, 0, 1)
                    x += 31

    for c in range(2):
        blocks(c * 64, 64, [(0.90, 0.80, 0.62), (0.84, 0.74, 0.58), (0.93, 0.85, 0.68)], (0.50, 0.40, 0.30), 90, 170)
    adobe(Y_ADOBE, 128, 12)

    # --- layered desert rock: cream cap, orange / yellow / orange layers ---
    R = np.ones((64, S, 3), np.float32)
    for y0, y1, c in ((0, 22, (0.95, 0.88, 0.70)), (22, 34, (0.95, 0.48, 0.20)), (34, 46, (0.98, 0.76, 0.26)), (46, 64, (0.93, 0.44, 0.20))):
        R[y0:y1] = f3(*c)
        R[y1 - 2:y1] *= 0.80
    A[Y_ROCK:Y_DROCK] = np.clip(R * (0.92 + 0.12 * noise(64, S, 8, 32)), 0, 1)

    Dr = f3(0.33, 0.31, 0.36) * (0.80 + 0.45 * noise(48, S, 8, 16))
    Dr[:3] *= 1.5
    A[Y_DROCK:Y_OWOOD] = np.clip(Dr, 0, 1)
    wood(Y_OWOOD, Y_DWOOD, (0.78, 0.50, 0.25))
    wood(Y_DWOOD, Y_BARREL, (0.50, 0.29, 0.17))

    # --- barrel: staves + 3 painted iron hoops with rivets ---
    Yb, Xb = np.mgrid[0:64, 0:S]
    Br = np.ones((64, S, 3), np.float32) * f3(0.82, 0.46, 0.20) * (0.90 + 0.18 * noise(64, S, 32, 3))
    Br[:, (np.arange(S) % 32) < 2] *= 0.6
    for y0 in (3, 28, 52):
        Br[y0:y0 + 9] = f3(0.24, 0.23, 0.27); Br[y0:y0 + 2] *= 1.6
        Br[y0 + 3:y0 + 6][:, (np.arange(S) % 64 >= 14) & (np.arange(S) % 64 < 18)] = f3(0.55, 0.55, 0.60)
    A[Y_BARREL:Y_CLOTH] = np.clip(Br, 0, 1)

    # --- bazaar cloth: orange / yellow / pink stripes, cut hem ---
    Yk, Xk = np.mgrid[0:64, 0:S]
    xs = Xk % 192
    Cl = np.ones((64, S, 3), np.float32) * f3(0.98, 0.56, 0.16)
    Cl[(xs >= 64) & (xs < 128)] = f3(0.99, 0.82, 0.25)
    Cl[xs >= 128] = f3(0.94, 0.45, 0.50)
    Cl *= 0.93 + 0.10 * noise(64, S, 16, 16)
    Cl[(Yk >= 50) & ((Xk % 40) < 5)] = f3(0.25, 0.14, 0.10)
    A[Y_CLOTH:Y_SAND] = np.clip(Cl, 0, 1)

    # --- sand: light centre -> orange rim ---
    t = np.linspace(0, 1, 48, dtype=np.float32)[:, None, None]
    Sd = (f3(0.95, 0.80, 0.52) * (1 - t ** 2) + f3(0.90, 0.52, 0.22) * t ** 2) * (0.94 + 0.10 * noise(48, S, 4, 4))
    A[Y_SAND:Y_CACTUS] = np.clip(Sd, 0, 1)

    # --- cactus rib: one rib per face, spines along the crest ---
    yy = np.arange(64)
    Ca = np.ones((64, S, 3), np.float32) * f3(0.36, 0.66, 0.20) * (0.68 + 0.48 * np.sqrt(np.clip(1 - ((yy - 30) / 34.0) ** 2, 0, 1)))[:, None, None]
    Yc, Xc = np.mgrid[0:64, 0:S]
    Ca[np.hypot((Xc % 56) - 28, Yc - 30) < 4.5] = f3(0.93, 0.92, 0.78)
    A[Y_CACTUS:Y_PALM] = np.clip(Ca * (0.95 + 0.08 * noise(64, S, 8, 32)), 0, 1)

    # --- palm trunk scales ---
    Yp, Xp = np.mgrid[0:48, 0:S]
    Pt = np.ones((48, S, 3), np.float32) * f3(0.62, 0.45, 0.30) * (0.9 + 0.2 * noise(48, S, 8, 8))
    ph = (Xp % 56) / 56.0
    Pt[np.abs(np.abs(Yp - 24) / 24.0 - (1 - ph)) < 0.10] = f3(0.34, 0.22, 0.14)
    Pt[(Xp % 56) < 3] = f3(0.34, 0.22, 0.14)
    Pt[(Xp % 56 > 40)] *= 1.18
    A[Y_PALM:Y_FOLIAGE] = np.clip(Pt, 0, 1)

    t = np.linspace(0, 1, 64, dtype=np.float32)[:, None, None]
    A[Y_FOLIAGE:Y_SUCC] = np.clip((f3(0.66, 0.84, 0.30) * (1 - t) + f3(0.22, 0.52, 0.16) * t) * (0.93 + 0.12 * noise(64, S, 8, 16)), 0, 1)
    t = np.linspace(0, 1, 32, dtype=np.float32)[:, None, None]
    A[Y_SUCC:Y_ROPE] = np.clip((f3(0.55, 0.82, 0.78) * (1 - t) + f3(0.16, 0.45, 0.62) * t) * (0.95 + 0.08 * noise(32, S, 8, 16)), 0, 1)

    Yr, Xr = np.mgrid[0:24, 0:S]
    Rp = np.ones((24, S, 3), np.float32) * f3(0.84, 0.68, 0.42)
    Rp[((Xr + Yr * 2) % 14) < 3] *= 0.62
    Rp[:3] *= 0.8; Rp[-3:] *= 0.7
    A[Y_ROPE:Y_POT] = Rp

    Po = np.ones((32, S, 3), np.float32) * f3(0.82, 0.46, 0.28) * np.linspace(1.10, 0.84, 32, dtype=np.float32)[:, None, None]
    Po[:4] *= 1.12; Po[4:6] *= 0.7; Po[13:15] = f3(0.36, 0.30, 0.34); Po[17:19] = f3(0.36, 0.30, 0.34)
    A[Y_POT:Y_T] = np.clip(Po * (0.95 + 0.08 * noise(32, S, 8, 32)), 0, 1)

    # --- tiles (64 px) ---
    Ys, Xs = np.mgrid[0:64, 0:64]
    def tile(x, img, emit=None):
        A[Y_T:Y_T + 64, x:x + 64] = np.clip(img, 0, 1)
        if emit is not None:
            E[Y_T:Y_T + 64, x:x + 64] = np.clip(emit, 0, 1)
    t = np.linspace(0, 1, 64, dtype=np.float32)[:, None, None]
    Fm = np.ones((64, 64, 3), np.float32) * (f3(1.0, 0.42, 0.10) * (1 - t) + f3(1.0, 0.93, 0.40) * t)
    tile(X_FLAME, Fm, Fm)
    Co = np.ones((64, 64, 3), np.float32) * f3(1.0, 0.55, 0.10); Ce = Co.copy()
    for _ in range(16):
        w, h = int(r.integers(10, 20)), int(r.integers(8, 16)); x, y = int(r.integers(0, 64 - w)), int(r.integers(0, 64 - h))
        Co[y:y + h, x:x + w] = f3(0.70, 0.28, 0.16) * float(r.uniform(0.8, 1.2)); Co[y:y + 2, x:x + w] *= 1.4; Ce[y:y + h, x:x + w] *= 0.25
    tile(X_COALS, Co, Ce)
    def balls(bg, col, hi, rad, pts):
        T = np.ones((64, 64, 3), np.float32) * f3(*bg)
        for cx, cy in pts:
            T[np.hypot(Xs - cx, Ys - cy) < rad] = f3(*col)
            T[np.hypot(Xs - cx + rad * 0.3, Ys - cy + rad * 0.3) < rad * 0.3] = f3(*hi)
        return T
    grid = [(x, y) for y in (9, 26, 43, 58) for x in (9, 26, 43, 58)]
    tile(X_FRUIT, balls((0.60, 0.30, 0.06), (0.99, 0.60, 0.10), (1.0, 0.84, 0.45), 9.5, grid))
    tile(X_DATES, balls((0.22, 0.08, 0.05), (0.52, 0.18, 0.10), (0.78, 0.40, 0.25), 7.5,
                        [(int(r.integers(4, 60)), int(r.integers(4, 60))) for _ in range(40)]))
    Sp = np.ones((64, 64, 3), np.float32)
    for (x0, y0), c in zip(((0, 0), (32, 0), (0, 32), (32, 32)), ((0.95, 0.75, 0.15), (0.20, 0.55, 0.75), (0.60, 0.15, 0.25), (0.85, 0.20, 0.12))):
        Sp[y0:y0 + 32, x0:x0 + 32] = f3(*c)
    Sp *= 0.85 + 0.3 * noise(64, 64, 2, 2)
    Sp[30:34] = f3(0.50, 0.30, 0.16); Sp[:, 30:34] = f3(0.50, 0.30, 0.16)
    tile(X_SPICE, Sp)
    Wv = np.ones((64, 64, 3), np.float32) * f3(0.86, 0.66, 0.34)
    Wv[((Xs // 8 + Ys // 8) % 2) == 0] *= 0.78
    Wv[(Ys % 8) < 1] *= 0.7; Wv[:6] = f3(0.93, 0.76, 0.42)
    tile(X_WEAVE, Wv)
    Wt = np.ones((64, 64, 3), np.float32) * f3(0.16, 0.56, 0.92) * (0.9 + 0.2 * noise(64, 64, 16, 16))
    Wt[(np.hypot(Xs - 32, Ys - 32) % 11) < 1.5] = f3(0.55, 0.85, 1.0)
    tile(X_WATER, Wt)
    d = np.hypot(Xs - 32, Ys - 32)
    Lg = np.ones((64, 64, 3), np.float32) * f3(0.45, 0.26, 0.15)
    Lg[d < 28] = f3(0.93, 0.70, 0.42)
    for rad in (8, 15, 22):
        Lg[np.abs(d - rad) < 1.4] = f3(0.72, 0.48, 0.26)
    tile(X_LOGEND, Lg)
    Cr = np.ones((64, 64, 3), np.float32) * f3(0.80, 0.52, 0.26) * (0.9 + 0.2 * noise(64, 64, 4, 32))
    for y0 in (17, 39):
        Cr[y0:y0 + 6] = f3(0.14, 0.10, 0.08)
    Cr[:, :9] = f3(0.86, 0.60, 0.32); Cr[:, -9:] = f3(0.86, 0.60, 0.32); Cr[:, 9:11] *= 0.6; Cr[:, -11:-9] *= 0.6
    for cy, cx in ((0, 0), (0, 54), (54, 0), (54, 54)):
        Cr[cy:cy + 10, cx:cx + 10] = f3(0.25, 0.24, 0.28)
    tile(X_CRATE, Cr)
    Fw = np.ones((64, 64, 3), np.float32) * f3(0.96, 0.40, 0.56)
    Fw[:, :32] *= np.linspace(0.8, 1.1, 32, dtype=np.float32)[None, :, None]
    A[Y_T:Y_T + 32, X_FLOWER:X_FLOWER + 32] = np.clip(Fw[:32, :32], 0, 1)
    tile(X_LINEN, np.ones((64, 64, 3), np.float32) * f3(0.93, 0.89, 0.76) * (0.92 + 0.12 * noise(64, 64, 16, 8)))
    Ir = np.ones((32, 32, 3), np.float32) * f3(0.26, 0.25, 0.29); Ir[:4] *= 1.6
    A[Y_T:Y_T + 32, X_IRON:X_IRON + 32] = np.clip(Ir, 0, 1)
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
            masonry(faces, Y_STONE, 2, 0.32, off)
        elif kind == ADOBE:
            by_height(faces, Y_ADOBE, Y_ROCK, off, 8.0)
        elif kind == ADOBE_R:
            around(faces, Y_ADOBE, Y_ROCK, 512, off)
        elif kind == ROCKLAYER:
            by_height(faces, Y_ROCK, Y_DROCK, off)
        elif kind == DROCK:
            strip_along(faces, Y_DROCK, Y_DROCK, Y_OWOOD)
        elif kind == OWOOD:
            strip_along(faces, Y_OWOOD, Y_OWOOD + 16, Y_DWOOD)
        elif kind == DWOOD:
            strip_along(faces, Y_DWOOD, Y_DWOOD + 16, Y_BARREL)
        elif kind == BARREL:
            around(faces, Y_BARREL, Y_CLOTH, 320, off)
        elif kind == CLOTH:
            ys = [v.co.y for f in faces for v in f.verts]
            for f in faces:
                fz = [l.vert.co.z for l in f.loops]
                roof = abs(f.normal.z) > 0.5
                for l in f.loops:
                    c = l.vert.co
                    if roof:
                        t = 0.35 + 0.6 * (c.y - min(ys)) / max(max(ys) - min(ys), 1e-4)
                    else:
                        t = 0.6 * (c.z - min(fz)) / max(max(fz) - min(fz), 1e-4)
                    put(l, c.x / 1.2 * 192, band(Y_CLOTH, Y_SAND, t, 1.0))
        elif kind == SAND:
            by_height(faces, Y_SAND, Y_CACTUS, off)
        elif kind == CACTUS:
            strip_along(faces, Y_CACTUS, Y_CACTUS, Y_PALM)
        elif kind == PALM:
            strip_along(faces, Y_PALM, Y_PALM, Y_FOLIAGE)
        elif kind in (LEAF, SUCC):
            y0, y1 = (Y_FOLIAGE, Y_SUCC) if kind == LEAF else (Y_SUCC, Y_ROPE)
            for f in faces:
                fz = [l.vert.co.z for l in f.loops]
                fo = UV_RNG.uniform(0, 1024)
                for i, l in enumerate(f.loops):
                    t = (l.vert.co.z - min(fz)) / max(max(fz) - min(fz), 1e-4)
                    put(l, fo + 14 * (i % 2), band(y0, y1, 0.2 + 0.8 * t))
        elif kind == ROPE:
            strip_along(faces, Y_ROPE, Y_ROPE, Y_POT)
        elif kind == POT:
            around(faces, Y_POT, Y_T, 256, off)
        elif kind == FLAME:
            vs = {v for f in faces for v in f.verts}
            cen = sum((v.co for v in vs), Vector()) / len(vs)
            for f in faces:
                for l in f.loops:
                    c = l.vert.co
                    put(l, X_FLAME + 32 + (c.x - cen.x) * 60, band(Y_T, Y_T + 64, (c.z - z0) / zh, 3.0))
        elif kind == DATEBALL:
            vs = {v for f in faces for v in f.verts}
            cen = sum((v.co for v in vs), Vector()) / len(vs)
            for f in faces:
                for l in f.loops:
                    n = (l.vert.co - cen).normalized()
                    put(l, X_DATES + 32 + n.x * 26, Y_T + 32 - n.z * 26)
        elif kind in (FLOWER, IRON):
            fit_each(faces, (X_FLOWER if kind == FLOWER else X_IRON) + 3, Y_T + 3, 26, 26)
        else:                                      # 64 px tiles
            x0 = {COALS: X_COALS, FRUIT: X_FRUIT, DATES: X_DATES, SPICE: X_SPICE, WEAVE: X_WEAVE, WATER: X_WATER,
                  LOGEND: X_LOGEND, CRATE: X_CRATE, LINEN: X_LINEN}[kind]
            if kind in (COALS, WATER):
                fit(faces, x0, Y_T, 64, 64)
            else:
                fit_each(faces, x0, Y_T, 64, 64)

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


def pot(x, y, z, k, sides=8, lid=True):
    p = lathe([(0, 0.16 * k), (0.10 * k, 0.26 * k), (0.34 * k, 0.33 * k), (0.56 * k, 0.24 * k), (0.62 * k, 0.27 * k)], x, y, z, sides)
    kill(p, lambda f: f.normal.z < -0.9)
    commit(p, POT, smooth=True)
    if lid:
        box((0.13 * k, 0.13 * k, 0.10 * k), (x, y, z + 0.67 * k), POT, rot=(0, 0, 0.78))


def crate(x, y, z, sx, sy, sz, top=None, rot=0.0):
    """Slatted crate: slats, gaps and iron corners are painted. top = tile for the goods."""
    m = Matrix.Translation((x, y, z + sz / 2)) @ Matrix.Rotation(rot, 4, 'Z')
    box((sx, sy, sz), (0, 0, 0), lambda f: (top if (top is not None and f.normal.z > 0.9) else CRATE), drop=("-Z",), parent=m)


def crooked_post(x, y, h, rad, rng, kind, sides=5):
    pts = [(x, y, 0.0), (x + rng.uniform(-0.09, 0.09), y + rng.uniform(-0.05, 0.05), h * 0.4),
           (x + rng.uniform(-0.09, 0.09), y + rng.uniform(-0.05, 0.05), h * 0.72), (x, y, h)]
    rings = []
    for i, c in enumerate(pts):
        rr = rad * (1.0 - 0.12 * i)
        rings.append([Vector(c) + Vector((rr * math.cos(2 * math.pi * k / sides), rr * math.sin(2 * math.pi * k / sides), 0))
                      for k in range(sides)])
    p = loft(rings)
    kill(p, lambda f: f.normal.z < -0.9)
    commit(p, lambda f: LOGEND if f.normal.z > 0.9 else kind, smooth=True)


def flame(x, y, z, k):
    commit(lathe([(0, 0.03 * k), (0.12 * k, 0.12 * k), (0.30 * k, 0.07 * k), (0.44 * k, 0.005)], x, y, z, 5), FLAME, smooth=True)


# ----------------------------- THE 10 PROPS ---------------------------------
def build_rocks(rng):
    mound(rng, 0, 0, 1.75, 1.3, 0.06, 8, SAND)
    for x, y, z, sx, sy, sz in ((0.45, 0.25, 0.0, 0.95, 0.72, 0.62), (0.25, 0.2, 0.55, 1.12, 0.80, 0.42), (0.45, 0.25, 0.93, 0.80, 0.62, 0.55)):
        p = lathe([(0, 0.80), (0.25, 1.0), (0.70, 1.0), (1.0, 0.72)], 0, 0, 0, 8)
        for v in p.verts:
            v.co.x *= 1 + rng.uniform(-0.09, 0.09); v.co.y *= 1 + rng.uniform(-0.09, 0.09)
        kill(p, lambda f: f.normal.z < -0.9)
        commit(p, ROCKLAYER, Matrix.Translation((x, y, z)) @ Matrix.Rotation(rng.uniform(0, 3), 4, 'Z') @ Matrix.Diagonal((sx, sy, sz, 1)))
    for n, ln, dr, z in ((8, 0.62, 0.10, 0.12), (6, 0.42, -0.12, 0.2), (4, 0.24, -0.26, 0.24)):   # succulent
        leaves(rng, (-0.85, -0.45, z), n, ln, dr, SUCC)
    p = lathe([(0, 0.16), (0.14, 0.26), (0.34, 0.24), (0.44, 0.10)], 1.25, -0.5, 0.03, 8)       # barrel cactus
    kill(p, lambda f: f.normal.z < -0.9)
    commit(p, CACTUS, smooth=True)


def build_stall(rng):
    mound(rng, 0, 0, 2.3, 1.8, 0.06, 10, SAND)
    for sx in (-1, 1):
        for sy, h in ((-1, 2.5), (1, 2.9)):
            crooked_post(sx * 1.6, sy * 1.0, h, 0.10, rng, DWOOD)
    ys, zs = (-1.15, -0.3, 0.5, 1.15), (2.38, 2.50, 2.70, 2.82)
    p = bmesh.new()
    for (ya, za), (yb, zb) in zip(zip(ys, zs), list(zip(ys, zs))[1:]):
        q = [Vector((-1.7, ya, za)), Vector((1.7, ya, za)), Vector((1.7, yb, zb)), Vector((-1.7, yb, zb))]
        poly(p, q, Vector((0, 0, 1))); poly(p, [v - Vector((0, 0, 0.015)) for v in q], Vector((0, 0, -1)))
    for y, z, sg in ((ys[0], zs[0], -1), (ys[-1], zs[-1], 1)):                  # hanging hems (2 sides, 15 mm apart)
        q = [Vector((-1.7, y, z)), Vector((1.7, y, z)), Vector((1.7, y, z - 0.32)), Vector((-1.7, y, z - 0.32))]
        poly(p, q, Vector((0, sg, 0))); poly(p, [v - Vector((0, sg * 0.015, 0)) for v in q], Vector((0, -sg, 0)))
    commit(p, CLOTH)
    crate(-0.95, -0.2, 0.05, 0.62, 0.62, 0.46, FRUIT)                       # goods are painted on the crate tops
    blob(rng, -0.95, -0.2, 0.56, 0.24, 0.24, 0.16, DATEBALL)
    crate(-0.30, -0.15, 0.05, 0.62, 0.62, 0.42, SPICE)
    crate(0.36, -0.25, 0.05, 0.62, 0.62, 0.46, DATES, rot=0.2)
    p = lathe([(0, 0.26), (0.40, 0.36)], 0.95, 0.25, 0.05, 8)               # basket of dates
    kill(p, lambda f: f.normal.z < -0.9)
    commit(p, lambda f: DATES if f.normal.z > 0.9 else WEAVE, smooth=True)
    pot(1.25, -0.35, 0.05, 0.95)
    pot(0.55, 0.55, 0.05, 1.15)


def build_campfire(rng):
    mound(rng, 0, 0, 1.6, 1.6, 0.05, 12, SAND)
    for i in range(10):
        a = 2 * math.pi * i / 10
        s = rng.uniform(0.25, 0.31)
        rock(rng, 0.92 * math.cos(a), 0.92 * math.sin(a), s, s * 0.9, s * 1.05, DROCK)
    p = bmesh.new()
    poly(p, [Vector((0.74 * math.cos(2 * math.pi * i / 10), 0.74 * math.sin(2 * math.pi * i / 10), 0.07)) for i in range(10)],
         Vector((0, 0, 1)))
    commit(p, COALS)                                                        # glowing embers
    for i in range(4):
        a = 2 * math.pi * i / 4 + 0.4
        p = tube((0.62 * math.cos(a), 0.62 * math.sin(a), 0.12), (0.06 * math.cos(a), 0.06 * math.sin(a), 0.52), 0.10, 6)
        commit(p, lambda f, d=Vector((math.cos(a), math.sin(a), -0.6)).normalized(): LOGEND if abs(f.normal.dot(d)) > 0.9 else DWOOD,
               smooth=True)
    flame(0.0, 0.0, 0.42, 1.9)
    flame(-0.20, 0.08, 0.38, 1.2)
    flame(0.20, -0.05, 0.38, 1.1)


def build_cargo(rng):
    mound(rng, 0, 0, 2.0, 1.4, 0.05, 8, SAND)
    crate(-0.85, 0.35, 0.04, 1.2, 0.75, 0.55)
    crate(-0.85, 0.35, 0.59, 1.15, 0.72, 0.52, rot=0.06)
    crate(0.95, 0.30, 0.04, 1.0, 0.75, 0.55, FRUIT)                         # open crate of oranges
    blob(rng, 0.95, 0.30, 0.62, 0.36, 0.26, 0.16, DATEBALL)
    box((1.0, 0.06, 0.72), (0.95, 0.80, 0.86), CRATE, rot=(-0.35, 0, 0))    # lid
    p = lathe([(0, 0.26), (0.32, 0.33), (0.40, 0.20), (0.46, 0.05)], -0.45, -0.45, 0.04, 8)   # lidded basket
    kill(p, lambda f: f.normal.z < -0.9)
    commit(p, WEAVE, smooth=True)
    pot(0.15, -0.20, 0.04, 1.25)
    pot(0.55, -0.60, 0.04, 0.75)
    pot(0.85, -0.35, 0.04, 0.95)


def build_gate(rng):
    hw, th, top, r_in, r_out, zc = 2.3, 0.28, 3.0, 0.95, 1.30, 1.45
    n = 8
    ang = [math.pi - math.pi * i / n for i in range(n + 1)]
    p = bmesh.new()                                                         # wall with an arched opening
    for y, ny in ((-th, -1), (th, 1)):
        for s in (-1, 1):
            poly(p, [Vector((s * hw, y, 0)), Vector((s * r_out, y, 0)), Vector((s * r_out, y, top)), Vector((s * hw, y, top))],
                 Vector((0, ny, 0)))
        for a0, a1 in zip(ang, ang[1:]):
            x0, x1 = r_out * math.cos(a0), r_out * math.cos(a1)
            poly(p, [Vector((x0, y, zc + r_out * math.sin(a0))), Vector((x1, y, zc + r_out * math.sin(a1))),
                     Vector((x1, y, top)), Vector((x0, y, top))], Vector((0, ny, 0)))
    poly(p, [Vector((-hw, -th, top)), Vector((hw, -th, top)), Vector((hw, th, top)), Vector((-hw, th, top))], Vector((0, 0, 1)))
    commit(p, ADOBE)
    pts = [(-1.0, 0.0, 0.0)] + [(math.cos(a), math.sin(a), zc) for a in ang] + [(1.0, 0.0, 0.0)]   # stone arch
    rows = [(Vector((c * r_in, 0, z + s * r_in)), Vector((c * r_out, 0, z + s * r_out))) for c, s, z in pts]
    p = bmesh.new()
    for (i0, o0), (i1, o1) in zip(rows, rows[1:]):
        out_dir = ((o0 + o1) - (i0 + i1)).normalized()
        f, b = Vector((0, -th - 0.06, 0)), Vector((0, th + 0.06, 0))
        poly(p, (i0 + f, o0 + f, o1 + f, i1 + f), Vector((0, -1, 0)))
        poly(p, (i0 + b, o0 + b, o1 + b, i1 + b), Vector((0, 1, 0)))
        poly(p, (i0 + f, i0 + b, i1 + b, i1 + f), -out_dir)
    bmesh.ops.remove_doubles(p, verts=p.verts[:], dist=0.0005)
    commit(p, STONE)
    for s in (-1, 1):                                                       # bulbous towers
        x = s * (hw + 0.55)
        p = lathe([(0, 0.78), (0.50, 0.98), (1.20, 0.92), (1.75, 0.62), (3.30, 0.60), (3.42, 0.74), (3.80, 0.74)], x, 0, 0, 10)
        kill(p, lambda f: f.normal.z < -0.9)
        commit(p, ADOBE_R, smooth=True)
        pot(s * 1.55, -0.62, 0.0, 0.85, sides=6, lid=False)
    for i in range(5):                                                      # battlements and beam ends
        x = -1.5 + i * 0.75
        box((0.34, 2 * th, 0.30), (x, 0, top + 0.15), ADOBE, drop=("-Z",))
        box((0.22, 0.30, 0.22), (x, -th - 0.10, top - 0.30), DWOOD, drop=("+Y",))


def build_well(rng):
    ro, ri, h, n = 1.0, 0.72, 0.62, 10
    mound(rng, 0, 0, 1.75, 1.5, 0.05, 12, SAND)
    commit(ring_band(ro, 0.0, ro, h, n, "out"), STONE)
    commit(ring_band(ro + 0.05, h - 0.02, ri, h - 0.02, n, "up"), STONE)
    commit(ring_band(ri, 0.40, ri, h, n, "in"), STONE)
    p = bmesh.new()
    poly(p, [Vector((ri * math.cos(2 * math.pi * i / n), ri * math.sin(2 * math.pi * i / n), 0.48)) for i in range(n)],
         Vector((0, 0, 1)))
    commit(p, WATER)
    for s in (-1, 1):
        crooked_post(s * 1.22, 0, 1.85, 0.12, rng, DWOOD)
    commit(tube((-1.45, 0, 1.55), (1.45, 0, 1.55), 0.05, 5), DWOOD, smooth=True)
    p = tube((-0.95, 0, 1.55), (0.95, 0, 1.55), 0.17, 8)
    commit(p, lambda f: LOGEND if abs(f.normal.x) > 0.9 else OWOOD, smooth=True)
    commit(tube((-0.35, 0, 1.55), (0.35, 0, 1.55), 0.22, 8), ROPE, smooth=True)
    box((0.045, 0.045, 0.55), (0.30, -0.2, 1.22), ROPE, rot=(0.25, 0, 0))
    p = lathe([(0, 0.17), (0.36, 0.23)], 0.55, -0.62, h - 0.02, 8)          # bucket on the rim
    kill(p, lambda f: f.normal.z < -0.9)
    commit(p, lambda f: IRON if f.normal.z > 0.9 else BARREL, smooth=True)


def build_palm(rng):
    mound(rng, 0, 0, 1.0, 1.0, 0.14, 10, SAND)
    pts = [(0.25, 0, 0.1), (0.18, 0, 0.8), (0.02, 0, 1.5), (-0.10, 0, 2.2), (-0.05, 0, 2.8)]
    curved_tube(pts, [0.24, 0.20, 0.17, 0.15, 0.13], 6, PALM)
    top = Vector(pts[-1])
    p = bmesh.new()                                                         # 8 fronds, 2 bent quads each, double sided
    for i in range(8):
        a = 2 * math.pi * i / 8 + rng.uniform(-0.15, 0.15)
        d, s = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        ln, w = rng.uniform(1.1, 1.35), 0.30
        a0, a1, a2 = top, top + d * ln * 0.55 + Vector((0, 0, 0.32)), top + d * ln + Vector((0, 0, -0.25 - rng.uniform(0, 0.2)))
        for q in ([a0 - s * 0.08, a0 + s * 0.08, a1 + s * w, a1 - s * w], [a1 - s * w, a1 + s * w, a2 + s * 0.05, a2 - s * 0.05]):
            poly(p, q, Vector((0, 0, 1))); poly(p, [v - Vector((0, 0, 0.015)) for v in q], Vector((0, 0, -1)))
    commit(p, LEAF)
    blob(rng, -0.05, 0.0, 2.55, 0.26, 0.26, 0.30, DATEBALL)


def build_cactus(rng):
    mound(rng, 0, 0, 0.95, 0.95, 0.12, 10, SAND)
    for x, y in ((-0.5, -0.45), (-0.3, -0.6)):
        rock(rng, x, y, 0.11, 0.10, 0.10, DROCK)
    p = lathe([(0, 0.30), (0.30, 0.35), (1.95, 0.35), (2.25, 0.24), (2.36, 0.03)], 0, 0, 0.08, 8)   # every face = one rib
    kill(p, lambda f: f.normal.z < -0.9)
    commit(p, CACTUS, smooth=True)
    for s, z0, ln, up, rad in ((-1, 1.05, 0.62, 0.95, 0.20), (1, 0.75, 0.50, 0.60, 0.16)):
        curved_tube([(s * 0.25, 0, z0), (s * (0.3 + ln * 0.75), 0, z0 + 0.02), (s * (0.3 + ln), 0, z0 + 0.28),
                     (s * (0.3 + ln), 0, z0 + up)], [rad, rad, rad, rad * 0.8], 6, CACTUS)
    leaves(rng, (-0.92, 0, 2.06), 5, 0.24, 0.05, FLOWER)


def build_fence(rng):
    mound(rng, 0, 0, 2.1, 0.55, 0.10, 12, SAND)
    for x, y in ((-1.45, -0.32), (1.5, -0.28)):
        rock(rng, x, y, 0.16, 0.13, 0.10, DROCK)
    xs = [-1.75 + i * 0.5 for i in range(8)]
    for i, x in enumerate(xs):
        end = i in (0, 7)
        crooked_post(x, 0.0, rng.uniform(1.25, 1.55) + (0.1 if end else 0), 0.115 if end else 0.095, rng, DWOOD)
    for z in (0.78, 0.94):                                                  # ropes
        commit(tube((xs[0], -0.13, z), (xs[-1], -0.13, z), 0.045, 4), ROPE, smooth=True)
    for x in (xs[0], xs[-1]):
        p = tube((x, 0, 0.68), (x, 0, 1.04), 0.16, 6)
        kill(p, lambda f: abs(f.normal.z) > 0.9)
        commit(p, ROPE, smooth=True)


def build_barrels(rng):
    mound(rng, 0, 0, 1.75, 1.3, 0.10, 10, SAND)
    def barrel(x, y, k):
        p = lathe([(0, 0.40 * k), (0.32 * k, 0.52 * k), (0.72 * k, 0.52 * k), (1.04 * k, 0.40 * k)], x, y, 0.10, 10)
        kill(p, lambda f: f.normal.z < -0.9)
        return p
    commit(barrel(-0.55, -0.30, 0.82), lambda f: OWOOD if f.normal.z > 0.9 else BARREL, smooth=True)
    commit(barrel(0.45, 0.20, 1.15), lambda f: LINEN if f.normal.z > 0.9 else BARREL, smooth=True)
    zt = 0.10 + 1.04 * 1.15
    p = bmesh.new()                                                         # cloth cover with a zig-zag edge
    n = 10
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        r0, r1 = 0.50, 0.56
        d0, d1 = (0.34 if i % 2 else 0.20), (0.20 if i % 2 else 0.34)
        poly(p, [Vector((0.45 + r0 * math.cos(a0), 0.20 + r0 * math.sin(a0), zt + 0.02)),
                 Vector((0.45 + r0 * math.cos(a1), 0.20 + r0 * math.sin(a1), zt + 0.02)),
                 Vector((0.45 + r1 * math.cos(a1), 0.20 + r1 * math.sin(a1), zt - d1)),
                 Vector((0.45 + r1 * math.cos(a0), 0.20 + r1 * math.sin(a0), zt - d0))],
             Vector((math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0)))
    bmesh.ops.remove_doubles(p, verts=p.verts[:], dist=0.0005)
    commit(p, LINEN, smooth=True)
    m = Matrix.Translation((1.02, -0.52, 0.10)) @ Matrix.Rotation(0.28, 4, 'X')    # ladder
    for s in (-1, 1):
        box((0.07, 0.06, 1.45), (s * 0.22, 0, 0.72), OWOOD, parent=m)
    for i in range(5):
        box((0.56, 0.05, 0.09), (0, -0.04, 0.2 + i * 0.27), OWOOD, drop=("+X", "-X"), parent=m)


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
    for name, fn in (("SM_Desert_Rocks", build_rocks), ("SM_Desert_BazaarStall", build_stall),
                     ("SM_Desert_Campfire", build_campfire), ("SM_Desert_Cargo", build_cargo),
                     ("SM_Desert_Gate", build_gate), ("SM_Desert_Well", build_well),
                     ("SM_Desert_DatePalm", build_palm), ("SM_Desert_Cactus", build_cactus),
                     ("SM_Desert_RopeFence", build_fence), ("SM_Desert_Barrels", build_barrels)):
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
