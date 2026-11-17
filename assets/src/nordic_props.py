# ============================================================================
#  NORDIC PROPS COLLECTION  -  8 stylized low-poly game props (Fortnite-like)
#  Rocks, Firewood + stump + axe, Snowman, Well, Sled with gifts, Fir tree,
#  Village gate, Fence section.
#  Blender 4.x  |  Scripting tab -> Open -> Run Script
#  Result: 8 separate meshes that SHARE ONE material and ONE 1024px atlas
#  (the whole prop set = 1 draw-call group). Every mesh has its origin at the
#  centre of its base; objects are only laid out in a row (object location).
#  All small detail is painted into the atlas instead of being modelled.
#  NOTE: U coordinate tiles horizontally -> texture Wrap Mode must be "Repeat".
# ============================================================================
import bpy
import bmesh
import math
import random
import numpy as np
from mathutils import Vector, Matrix, Euler

# ----------------------------- SETTINGS -------------------------------------
COLLECTION = "Nordic_Props"
TEX_NAME = "T_Nordic_Props"
MAT_NAME = "M_Nordic_Props_Atlas"
SEED = 21              # change for other rock shapes / snow / stone layout
TEX = 1024             # atlas size in px (512 is enough for mobile)
STRIP_M = 2.5          # metres of wood / bark per one texture wrap
GAP = 1.2              # distance between props in the row
BUDGET = {"SM_Nordic_Rocks": 400, "SM_Nordic_Firewood": 400, "SM_Nordic_Snowman": 400,
          "SM_Nordic_Well": 900, "SM_Nordic_SledGifts": 400, "SM_Nordic_FirTree": 400,
          "SM_Nordic_Gate": 900, "SM_Nordic_Fence": 400}

# ----------------------------- SURFACE KINDS --------------------------------
(STONE, SNOW, DWOOD, OWOOD, BARK, ROCK, FIR, FIRUNDER, SLATE, ROPE, SCARF, SCARF_RING,
 LANTERN, LOGEND, STUMPTOP, ICE, SHIELD, METAL, CARROT, RIBBON, COAL) = range(21)
GIFT = 30                       # GIFT + colour index (0 red, 1 green, 2 pink)

# Atlas layout in px for a 1024 sheet (y = 0 is the TOP of the image)
Y_STONE, Y_SNOW, Y_DHL, Y_OHL, Y_BARK = 0, 256, 352, 416, 496      # masonry | snow | dark wood | orange wood
Y_ROCK, Y_FIR, Y_SLATE, Y_ROPE, Y_SCARF = 544, 608, 656, 704, 728  # bark | rock | fir | slate | rope
Y_A, Y_B, Y_LANT, Y_END = 760, 888, 952, 1016                      # scarf | tiles A | tiles B | lantern
X_LOG, X_STUMP, X_ICE, X_SHIELD, X_METAL = 0, 128, 256, 384, 544   # tiles A (128 px high)
X_RIBBON, X_COAL = 384, 448                                        # tiles B: 6 gift tiles, ribbon, coal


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

    # --- stone masonry, 4 courses ---
    stone = [(0.55, 0.52, 0.50), (0.63, 0.55, 0.45), (0.47, 0.48, 0.54), (0.52, 0.50, 0.53)]
    for c in range(4):
        blocks(c * 64, 64, stone, (0.17, 0.16, 0.19), 70, 150)

    # --- snow: white on top -> blue shadow at the bottom ---
    t = np.linspace(0, 1, 96, dtype=np.float32)[:, None, None] ** 1.6
    Sn = (f3(0.97, 0.98, 1.0) * (1 - t) + f3(0.60, 0.72, 0.93) * t) * (0.96 + 0.06 * noise(96, S, 16, 32))
    Sn[r.integers(4, 60, 200), r.integers(0, S, 200)] = 1.0
    A[Y_SNOW:Y_DHL] = np.clip(Sn, 0, 1)

    wood(Y_DHL, Y_OHL, (0.25, 0.16, 0.13))                   # dark timber
    wood(Y_OHL, Y_BARK, (0.76, 0.43, 0.20))                  # orange wood

    # --- bark ---
    Bk = f3(0.44, 0.23, 0.15) * (0.62 + 0.60 * noise(48, S, 3, 64) + 0.12 * noise(48, S, 2, 8))
    xs = np.arange(S)
    for _ in range(7):
        y = 3 + int(r.integers(0, 40))
        yy = y + np.round(1.5 * np.sin(xs / S * 2 * np.pi * int(r.integers(2, 7)) + float(r.uniform(0, 6)))).astype(int)
        Bk[yy, xs] *= 0.55
    A[Y_BARK:Y_ROCK] = np.clip(Bk, 0, 1)

    # --- blue-grey rock with scratches ---
    n1 = noise(64, S, 16, 32)
    Rk = (f3(0.38, 0.45, 0.58) * (1 - n1) + f3(0.27, 0.31, 0.45) * n1) * (0.92 + 0.14 * noise(64, S, 4, 4))
    for _ in range(90):
        x, y, ln = int(r.integers(0, S - 12)), int(r.integers(3, 58)), int(r.integers(4, 11))
        for k in range(ln):
            Rk[y + k // 3, x + k] *= 0.68
    A[Y_ROCK:Y_FIR] = np.clip(Rk, 0, 1)

    # --- fir boughs: dark under the snow, painted scalloped lower edge ---
    Yf, Xf = np.mgrid[0:48, 0:S]
    Fr = np.ones((48, S, 3), np.float32) * f3(0.13, 0.46, 0.28)
    Fr *= np.linspace(0.72, 1.12, 48, dtype=np.float32)[:, None, None] * (0.93 + 0.12 * noise(48, S, 8, 16))
    d = np.hypot((Xf % 64) - 32, (Yf - 14) * 1.0)
    Fr[(d > 28) & (d <= 31)] *= 1.30                         # lit rim of every scallop
    Fr[d > 31] = f3(0.05, 0.22, 0.14)                        # gaps between scallops
    A[Y_FIR:Y_SLATE] = np.clip(Fr, 0, 1)

    # --- slate shingles, 2 staggered rows ---
    Sl = np.ones((48, S, 3), np.float32) * f3(0.31, 0.32, 0.42)
    for row in range(2):
        ys = slice(row * 24, row * 24 + 24)
        xo = (np.arange(S) + row * 24) % S
        Sl[ys] *= np.repeat(r.uniform(0.82, 1.14, S // 48 + 1).astype(np.float32), 48)[xo][None, :, None]
        Sl[ys][:, (xo % 48) < 2] *= 0.5
        Sl[row * 24:row * 24 + 2] *= 1.25
        Sl[row * 24 + 21:row * 24 + 24] *= 0.50
    A[Y_SLATE:Y_ROPE] = np.clip(Sl * (0.94 + 0.10 * noise(48, S, 8, 8)), 0, 1)

    # --- rope ---
    Yr, Xr = np.mgrid[0:24, 0:S]
    Rp = np.ones((24, S, 3), np.float32) * f3(0.78, 0.63, 0.42)
    Rp[((Xr + Yr * 2) % 12) < 3] *= 0.66
    Rp[:3] *= 0.8; Rp[-3:] *= 0.7
    A[Y_ROPE:Y_SCARF] = Rp

    # --- knitted scarf ---
    Yk, Xk = np.mgrid[0:32, 0:S]
    Sc = np.where(((Xk % 96) < 48)[..., None], f3(0.84, 0.16, 0.13), f3(0.96, 0.72, 0.17)) * np.ones((32, S, 3), np.float32)
    Sc[(Xk % 4) < 1] *= 0.88; Sc[(Yk % 4) < 1] *= 0.92
    A[Y_SCARF:Y_A] = Sc

    # --- tiles A: log end | stump top | ice | shield | metal | carrot ---
    Yt, Xt = np.mgrid[0:128, 0:128]
    d = np.hypot(Xt - 64, Yt - 64)
    L = np.ones((128, 128, 3), np.float32) * f3(0.42, 0.20, 0.12)
    L[d < 57] = f3(0.99, 0.80, 0.36); L[d < 47] = f3(0.97, 0.50, 0.15)
    for rad in (12, 24, 36):
        L[np.abs(d - rad) < 2] = f3(0.86, 0.36, 0.10)
    L[d < 4] = f3(0.86, 0.36, 0.10)
    A[Y_A:Y_B, X_LOG:X_LOG + 128] = L
    St = np.ones((128, 128, 3), np.float32) * f3(0.50, 0.28, 0.17)
    St[d < 58] = f3(0.88, 0.68, 0.44)
    St[(d < 58) & ((d % 10) < 2)] = f3(0.72, 0.50, 0.30)
    A[Y_A:Y_B, X_STUMP:X_STUMP + 128] = St
    Ic = f3(0.66, 0.88, 0.97) * (0.80 + 0.30 * noise(128, 128, 32, 32)) * np.ones((128, 128, 3), np.float32)
    for _ in range(9):                                       # cracks
        x, y, ang = float(r.uniform(10, 118)), float(r.uniform(10, 118)), float(r.uniform(0, 6.28))
        for _ in range(int(r.integers(30, 80))):
            ang += float(r.normal(0, 0.25)); x += math.cos(ang); y += math.sin(ang)
            if 1 <= x < 126 and 1 <= y < 126:
                Ic[int(y), int(x)] = (0.95, 0.99, 1.0); Ic[int(y) + 1, int(x)] *= 0.86
    A[Y_A:Y_B, X_ICE:X_ICE + 128] = np.clip(Ic, 0, 1)
    Ys, Xs = np.mgrid[0:128, 0:96]
    Sh = np.ones((128, 96, 3), np.float32) * f3(0.70, 0.40, 0.19) * (0.90 + 0.18 * noise(128, 96, 64, 3))
    Sh[(Xs < 7) | (Xs > 88) | (Ys < 7)] = f3(0.42, 0.22, 0.11)
    Sh[(np.abs(Xs - 48) < 5) & (Ys > 20) & (Ys < 100)] = f3(0.90, 0.62, 0.32)
    Sh[(np.abs(Ys - 48) < 5) & (np.abs(Xs - 48) < 26)] = f3(0.90, 0.62, 0.32)
    Sh[np.abs(np.hypot(Xs - 48, Ys - 48) - 26) < 3] = f3(0.50, 0.27, 0.13)
    A[Y_A:Y_B, X_SHIELD:X_SHIELD + 96] = np.clip(Sh, 0, 1)
    Mt = f3(0.33, 0.33, 0.37) * (0.80 + 0.40 * noise(64, 64, 8, 16)) * np.ones((64, 64, 3), np.float32)
    Mt[52:58] *= 1.45; Mt[58:] *= 0.7; Mt[:3] *= 1.3
    A[Y_A:Y_A + 64, X_METAL:X_METAL + 64] = np.clip(Mt, 0, 1)
    Cr = np.ones((64, 64, 3), np.float32) * f3(0.97, 0.46, 0.10)
    Cr[(np.arange(64) % 12) < 2] *= 0.80
    A[Y_A + 64:Y_B, X_METAL:X_METAL + 64] = Cr

    # --- tiles B: 3 gifts (side + top) with painted ribbons, ribbon, coal ---
    ribbon = f3(0.99, 0.75, 0.15)
    for i, c in enumerate(((0.87, 0.17, 0.12), (0.38, 0.72, 0.17), (0.94, 0.29, 0.52))):
        side = np.ones((64, 64, 3), np.float32) * f3(*c) * (0.94 + 0.10 * noise(64, 64, 16, 16))
        side[:18] *= 1.10; side[18:21] *= 0.62; side[-3:] *= 0.8          # lid
        side[:, 24:40] = ribbon; side[:, 24:26] *= 0.82; side[:, 38:40] *= 0.82
        top = np.ones((64, 64, 3), np.float32) * f3(*c) * 1.12
        top[:, 24:40] = ribbon; top[24:40, :] = ribbon
        top[:2] *= 0.8; top[-2:] *= 0.8; top[:, :2] *= 0.8; top[:, -2:] *= 0.8
        A[Y_B:Y_LANT, i * 128:i * 128 + 64] = np.clip(side, 0, 1)
        A[Y_B:Y_LANT, i * 128 + 64:i * 128 + 128] = np.clip(top, 0, 1)
    A[Y_B:Y_LANT, X_RIBBON:X_RIBBON + 64] = ribbon * (0.9 + 0.15 * noise(64, 64, 16, 16))
    Cl = np.ones((64, 32, 3), np.float32) * f3(0.07, 0.07, 0.08)
    Cl[20:26, 10:16] = (0.30, 0.30, 0.33)
    A[Y_B:Y_LANT, X_COAL:X_COAL + 32] = Cl

    # --- lantern strip: iron cap, glowing panes behind bars, iron base ---
    Ln = np.ones((64, S, 3), np.float32) * f3(0.13, 0.12, 0.15)
    Le = np.zeros((64, S, 3), np.float32)
    xl = np.arange(S) % 32
    pane = (xl >= 4) & (xl < 28)
    for y0, y1 in ((20, 30), (33, 43), (46, 54)):
        g = f3(1.0, 0.80, 0.25) if y0 < 40 else f3(1.0, 0.62, 0.14)
        Ln[y0:y1, pane] = g; Le[y0:y1, pane] = g
    Ln[:3] *= 1.6; Ln[16:18] *= 1.7
    A[Y_LANT:Y_END] = np.clip(Ln, 0, 1)
    E[Y_LANT:Y_END] = Le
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
            masonry(faces, Y_STONE, 4, 0.37, off)
        elif kind == SNOW:                         # high = white, low = blue shadow
            for f in faces:
                n = f.normal
                for l in f.loops:
                    c = l.vert.co
                    d = c.x if abs(n.x) <= abs(n.y) else c.y
                    put(l, d / 4.0 * 1024 + off, band(Y_SNOW, Y_DHL, (c.z - z0) / zh, 4.0))
        elif kind == DWOOD:
            strip_along(faces, Y_DHL, Y_DHL + 16, Y_OHL)
        elif kind == OWOOD:
            strip_along(faces, Y_OHL, Y_OHL + 16, Y_BARK)
        elif kind == BARK:
            strip_along(faces, Y_BARK, Y_BARK, Y_ROCK)
        elif kind == ROCK:
            strip_along(faces, Y_ROCK, Y_ROCK, Y_FIR)
        elif kind == FIR:
            around(faces, Y_FIR, Y_SLATE, 64 * 6, 0)
        elif kind == FIRUNDER:
            fit_each(faces, 8, Y_FIR + 2, 16, 8)
        elif kind == SLATE:
            strip_along(faces, Y_SLATE, Y_SLATE, Y_ROPE)
        elif kind == ROPE:
            strip_along(faces, Y_ROPE, Y_ROPE, Y_SCARF)
        elif kind == SCARF:
            strip_along(faces, Y_SCARF, Y_SCARF, Y_A)
        elif kind == SCARF_RING:
            around(faces, Y_SCARF, Y_A, 96 * 4, off)
        elif kind == LANTERN:
            around(faces, Y_LANT, Y_END, 32 * 6, 16)
        elif kind == LOGEND:
            fit_each(faces, X_LOG, Y_A, 128, 128)
        elif kind == STUMPTOP:
            fit(faces, X_STUMP, Y_A, 128, 128)
        elif kind == ICE:
            fit(faces, X_ICE, Y_A, 128, 128)
        elif kind == SHIELD:
            fit_each(faces, X_SHIELD, Y_A, 96, 128)
        elif kind == METAL:
            fit_each(faces, X_METAL, Y_A, 64, 64)
        elif kind == CARROT:
            fit_each(faces, X_METAL, Y_A + 64, 64, 64)
        elif kind == RIBBON:
            fit_each(faces, X_RIBBON + 8, Y_B + 8, 48, 48)
        elif kind == COAL:
            fit_each(faces, X_COAL, Y_B, 32, 64)
        else:                                      # GIFT + colour: sides and lid top
            x0 = (kind - GIFT) * 128
            fit_each([f for f in faces if abs(f.normal.z) < 0.5], x0, Y_B, 64, 64)
            fit_each([f for f in faces if abs(f.normal.z) >= 0.5], x0 + 64, Y_B, 64, 64)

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


def snow_cap(cx, cy, z, sx, sy, h=0.09):
    """Small pillow of snow on a post / plank."""
    p = loft([rect_ring(cx, cy, z, sx, sy), rect_ring(cx, cy, z + h * 0.6, sx, sy),
              rect_ring(cx, cy, z + h, sx * 0.7, sy * 0.7)])
    kill(p, lambda f: f.normal.z < -0.9)
    commit(p, SNOW, smooth=True)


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


def mound(rng, cx, cy, rx, ry, h, n=10):
    """Low snow drift the asset stands on."""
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
    commit(p, SNOW, smooth=True)


# ----------------------------- THE 8 PROPS ----------------------------------
def build_rocks(rng):
    for x, y, sx, sy, sz in ((-0.55, 0.15, 0.78, 0.72, 1.05), (0.80, 0.25, 0.78, 0.70, 0.62),
                             (0.25, -0.60, 0.56, 0.56, 0.50)):
        m = Matrix.Translation((x, y, sz * 0.72)) @ Matrix.Rotation(rng.uniform(0, 3), 4, 'Z') \
            @ Matrix.Diagonal((sx, sy, sz, 1))
        p = ico(2)
        for v in p.verts:
            v.co *= 1 + rng.uniform(-0.09, 0.07)
        p.transform(m)
        kill(p, lambda f: face_center(f).z < 0.03)
        for v in p.verts:
            v.co.z = max(v.co.z, 0.0)
        commit(p, ROCK)                                     # flat shaded facets
        q = ico(2, 1.10)                                    # snow cap = top of a bigger sphere
        kill(q, lambda f: face_center(f).z < 0.74)
        for v in q.verts:
            if v.co.z < 0.80:
                v.co.z -= rng.uniform(0.02, 0.12)           # uneven dripping edge
        commit(q, SNOW, m, smooth=True)


def build_firewood(rng):
    r = 0.20
    mound(rng, 0, 0, 1.0, 0.95, 0.05, 12)
    rows = [(-0.41, r + 0.04), (0.0, r + 0.04), (0.41, r + 0.04),
            (-0.205, r + 0.04 + 0.355), (0.205, r + 0.04 + 0.355), (0.0, r + 0.04 + 0.71)]
    for x, z in rows:
        j = rng.uniform(-0.05, 0.05)
        p = tube((x, -0.55 + j, z), (x, 0.55 + j, z), r, 8)
        commit(p, lambda f: LOGEND if abs(f.normal.y) > 0.9 else BARK, smooth=True)
    box((0.34, 0.9, 0.13), (0, 0, rows[-1][1] + r), SNOW, bevel=0.05, drop=("-Z",), smooth=True)
    # chopping stump + axe
    sx = 1.55
    p = lathe([(0, 0.44), (0.14, 0.34), (0.52, 0.31)], sx, 0, 0, 8)
    kill(p, lambda f: f.normal.z < -0.9)
    commit(p, lambda f: STUMPTOP if f.normal.z > 0.9 else BARK, smooth=True)
    p = loft([rect_ring(sx, 0, 0.47, 0.02, 0.34), rect_ring(sx, 0, 0.93, 0.13, 0.24)])   # axe head
    commit(p, METAL)
    p = tube((sx - 0.02, 0, 0.84), (sx + 0.62, 0, 1.30), 0.04, 6)
    commit(p, OWOOD, smooth=True)


def build_snowman(rng):
    mound(rng, 0, 0, 1.0, 1.0, 0.10, 8)
    balls = [(0.50, 0.56), (1.27, 0.43), (1.88, 0.33)]
    for i, (z, rad) in enumerate(balls):
        p = ico(2, rad)
        for v in p.verts:
            v.co *= 1 + rng.uniform(-0.03, 0.03)
        p.transform(Matrix.Translation((0, 0, z)))
        others = [b for j, b in enumerate(balls) if j != i]
        kill(p, lambda f: face_center(f).z < 0.02 or any(
            (face_center(f) - Vector((0, 0, oz))).length < orad * 0.93 for oz, orad in others))
        commit(p, SNOW, smooth=True)
    hz, hr = balls[2]
    # bucket hat (tilted)
    p = lathe([(0, 0.27), (0.34, 0.20)], 0, 0, 0, 8)
    kill(p, lambda f: f.normal.z < -0.9)
    commit(p, METAL, Matrix.Translation((0.05, 0.02, hz + hr * 0.72)) @ Matrix.Rotation(0.22, 4, 'Y'), smooth=True)
    # carrot nose
    p = lathe([(0, 0.07), (0.42, 0.006)], 0, 0, 0, 6)
    kill(p, lambda f: f.normal.z < -0.9)
    commit(p, CARROT, Matrix.Translation((0, -hr + 0.04, hz)) @ Matrix.Rotation(math.pi / 2, 4, 'X'), smooth=True)
    # coal: eyes, buttons, smile
    for x in (-0.12, 0.12):
        box((0.075, 0.05, 0.075), (x, -math.sqrt(hr ** 2 - 0.12 ** 2 - 0.1 ** 2) + 0.005, hz + 0.10), COAL,
            rot=(0, 0.78, 0), drop=("+Y",))
    for z in (1.40, 1.20):
        y = -math.sqrt(balls[1][1] ** 2 - (z - balls[1][0]) ** 2)
        box((0.085, 0.05, 0.085), (0, y + 0.005, z), COAL, rot=(0, 0.78, 0), drop=("+Y",))
    p = bmesh.new()
    for x in (-0.13, -0.065, 0.0, 0.065, 0.13):
        z = hz - 0.135 + 0.045 * (x / 0.13) ** 2
        y = -math.sqrt(max(hr ** 2 - (z - hz) ** 2 - x ** 2, 0.0)) - 0.012
        s = 0.02
        poly(p, [Vector((x - s, y, z - s)), Vector((x + s, y, z - s)),
                 Vector((x + s, y, z + s)), Vector((x - s, y, z + s))], Vector((0, -1, 0)))
    commit(p, COAL)
    # stick arms
    for s in (-1, 1):
        box((0.55, 0.05, 0.05), (s * 0.62, 0, 1.45), BARK, rot=(0, -s * 0.45, 0))
        box((0.20, 0.04, 0.04), (s * 0.80, 0, 1.63), BARK, rot=(0, -s * 1.2, 0))
    # scarf
    p = lathe([(0, 0.385), (0.17, 0.33)], 0, 0, 1.55, 10)
    kill(p, lambda f: abs(f.normal.z) > 0.9)
    commit(p, SCARF_RING, smooth=True)
    box((0.17, 0.05, 0.50), (0.13, -0.415, 1.32), SCARF, rot=(-0.12, 0, 0.0))


def build_well(rng):
    ro, ri, h, n = 0.85, 0.60, 0.75, 10
    mound(rng, 0, 0, 1.55, 1.35, 0.05, 12)
    commit(ring_band(ro, 0.0, ro, h, n, "out"), STONE)
    commit(ring_band(ro + 0.05, h, ri, h, n, "up"), STONE)             # cap stones
    commit(ring_band(ro + 0.05, h - 0.16, ro + 0.05, h, n, "out"), STONE)
    commit(ring_band(ri, 0.52, ri, h, n, "in"), STONE)
    p = bmesh.new()
    poly(p, [Vector((ri * math.cos(2 * math.pi * i / n), ri * math.sin(2 * math.pi * i / n), 0.55))
             for i in range(n)], Vector((0, 0, 1)))
    commit(p, ICE)
    for s in (-1, 1):                                                   # posts with tiny roofs
        box((0.20, 0.26, 2.05), (s * 1.0, 0, 1.025), OWOOD, bevel=0.03, bevel_axis="Z", drop=("-Z",))
        for t in (-1, 1):
            box((0.56, 0.36, 0.05), (s * 1.0, t * 0.13, 2.14), SLATE, rot=(-t * 0.62, 0, 0))
            box((0.50, 0.30, 0.06), (s * 1.0, t * 0.12, 2.20), SNOW, rot=(-t * 0.62, 0, 0),
                bevel=0.025, drop=("-Z",), smooth=True)
    p = tube((-0.9, 0, 1.55), (0.9, 0, 1.55), 0.15, 8)                  # windlass
    kill(p, lambda f: abs(f.normal.x) > 0.9)
    commit(p, OWOOD, smooth=True)
    commit(tube((-0.32, 0, 1.55), (0.32, 0, 1.55), 0.20, 8), ROPE, smooth=True)
    box((0.045, 0.045, 0.42), (0.18, -0.18, 1.25), ROPE)
    p = lathe([(0, 0.15), (0.32, 0.21)], 0.18, -0.18, 0.74, 8)          # bucket
    kill(p, lambda f: f.normal.z < -0.9)
    commit(p, lambda f: COAL if f.normal.z > 0.9 else OWOOD, smooth=True)
    box((0.34, 0.06, 0.06), (1.25, 0, 1.55), METAL)                     # crank
    box((0.06, 0.06, 0.32), (1.40, 0, 1.42), METAL)


def build_sled(rng):
    path = [(0.95, 0.04), (-0.55, 0.04), (-0.82, 0.09), (-1.00, 0.23), (-1.07, 0.43), (-1.0, 0.61), (-0.86, 0.69)]
    for s in (-1, 1):                                                   # curved runners
        rings = []
        for i, (y, z) in enumerate(path):
            ya, za = path[max(i - 1, 0)]
            yb, zb = path[min(i + 1, len(path) - 1)]
            t = Vector((0, yb - ya, zb - za)).normalized()
            nrm = Vector((0, -t.z, t.y)) * 0.045
            c = Vector((s * 0.42, y, z))
            rings.append([c - nrm + Vector((0.035, 0, 0)), c + nrm + Vector((0.035, 0, 0)),
                          c + nrm - Vector((0.035, 0, 0)), c - nrm - Vector((0.035, 0, 0))])
        commit(loft(rings), OWOOD)
        for y in (-0.30, 0.55):
            box((0.07, 0.10, 0.38), (s * 0.42, y, 0.26), OWOOD, drop=("+Z", "-Z"))
    for y in (-0.30, 0.55):
        box((0.98, 0.10, 0.07), (0, y, 0.455), OWOOD)
    box((0.86, 0.06, 0.06), (0, -0.86, 0.69), OWOOD)
    for i in range(5):                                                  # deck planks
        box((0.175, 1.5, 0.045), (-0.38 + i * 0.19, 0.12, 0.512), OWOOD, drop=("-Z",))
    top = 0.535
    box((0.62, 0.52, 0.34), (-0.10, 0.48, top + 0.17), GIFT + 1, drop=("-Z",))
    box((0.44, 0.44, 0.40), (0.14, -0.20, top + 0.20), GIFT + 2, drop=("-Z",))
    box((0.50, 0.40, 0.28), (-0.12, 0.46, top + 0.34 + 0.14), GIFT + 0, rot=(0, 0, 0.15), drop=("-Z",))
    for bx, by, bz in ((-0.12, 0.46, top + 0.62), (0.14, -0.20, top + 0.40)):       # bows
        for s in (-1, 1):
            box((0.17, 0.07, 0.08), (bx + s * 0.09, by, bz + 0.05), RIBBON, rot=(0, -s * 0.5, 0))
        box((0.07, 0.08, 0.07), (bx, by, bz + 0.035), RIBBON)


def build_fir(rng):
    n = 12
    mound(rng, 0, 0, 0.6, 0.6, 0.12, 10)
    p = lathe([(0, 0.21), (0.12, 0.15), (0.55, 0.13)], 0, 0, 0, 6)
    kill(p, lambda f: abs(f.normal.z) > 0.9)
    commit(p, BARK, smooth=True)
    tiers = [(0.45, 1.25, 0.98, 0.40), (1.02, 1.80, 0.80, 0.31), (1.57, 2.30, 0.61, 0.21), (2.07, 2.75, 0.43, 0.09)]
    for zb, zt, rb, rt in tiers:
        ang = [2 * math.pi * i / n for i in range(n)]
        topv = [Vector((rt * math.cos(a), rt * math.sin(a), zt)) for a in ang]
        botv = [Vector(((rb if i % 2 else rb * 0.90) * math.cos(a), (rb if i % 2 else rb * 0.90) * math.sin(a),
                        zb + (0.0 if i % 2 else 0.07))) for i, a in enumerate(ang)]
        p = bmesh.new()                                                 # green skirt
        vt, vb = [p.verts.new(c) for c in topv], [p.verts.new(c) for c in botv]
        for i in range(n):
            j = (i + 1) % n
            p.faces.new((vb[i], vb[j], vt[j], vt[i]))
        under = p.faces.new(vb[::-1])
        p.normal_update()
        commit(p, lambda f: FIRUNDER if f.normal.z < -0.5 else FIR, smooth=True)
        k = 0.52                                                        # snow blanket on the upper half
        p = bmesh.new()
        st = [p.verts.new(Vector(((rt + 0.03) * math.cos(a), (rt + 0.03) * math.sin(a), zt + 0.03))) for a in ang]
        sb = []
        for i, a in enumerate(ang):
            kk = k + (0.10 if i % 2 else -0.06) + rng.uniform(-0.03, 0.03)
            rad = rt + (rb - rt) * kk + 0.05
            sb.append(p.verts.new(Vector((rad * math.cos(a), rad * math.sin(a), zt + (zb - zt) * kk + 0.04))))
        for i in range(n):
            j = (i + 1) % n
            p.faces.new((sb[i], sb[j], st[j], st[i]))
        commit(p, SNOW, smooth=True)
    p = lathe([(0, 0.17), (0.25, 0.10), (0.48, 0.012)], 0, 0, 2.70, 8)   # snowy tip
    kill(p, lambda f: abs(f.normal.z) > 0.9)
    commit(p, SNOW, smooth=True)


def build_gate(rng):
    for s in (-1, 1):
        x = s * 2.0
        box((0.98, 0.98, 1.30), (x, 0, 0.65), STONE, bevel=0.05, bevel_axis="Z", drop=("-Z",))
        box((0.90, 0.90, 1.32), (x, 0, 1.95), STONE, bevel=0.05, bevel_axis="Z", drop=("+Z", "-Z"))
        box((1.16, 1.16, 0.20), (x, 0, 2.70), STONE, bevel=0.04)
        box((0.98, 0.98, 0.08), (x, 0, 2.83), SNOW, bevel=0.035, drop=("-Z",), smooth=True)
        p = lathe([(0, 0.11), (0.08, 0.17), (0.42, 0.17), (0.50, 0.11), (0.60, 0.03)], x, 0, 2.84, 6)   # lantern
        kill(p, lambda f: f.normal.z < -0.9)
        commit(p, LANTERN)
        mound(rng, x + s * 0.1, -0.45, 0.85, 0.55, 0.16, 8)
        x0, z0, x1, z1 = s * 1.52, 1.50, s * 0.95, 2.12                  # braces
        ang = math.atan2(z1 - z0, x1 - x0)
        box((math.hypot(x1 - x0, z1 - z0), 0.16, 0.14), ((x0 + x1) / 2, 0, (z0 + z1) / 2), DWOOD,
            rot=(0, -ang, 0), drop=("+X", "-X"))
        box((0.10, 0.30, 0.34), (s * 0.62, 0, 2.66), DWOOD, drop=("-Z",))  # little roof supports
    box((5.3, 0.34, 0.42), (0, 0, 2.30), DWOOD, bevel=0.05, bevel_axis="X")
    for t in (-1, 1):                                                   # shingle roof over the beam
        box((2.0, 0.56, 0.06), (0, t * 0.21, 2.98), SLATE, rot=(-t * 0.55, 0, 0))
    box((1.1, 0.34, 0.06), (-0.35, -0.20, 3.045), SNOW, rot=(0.55, 0, 0), bevel=0.025, drop=("-Z",), smooth=True)
    box((0.9, 0.30, 0.06), (0.45, 0.22, 3.04), SNOW, rot=(-0.55, 0, 0), bevel=0.025, drop=("-Z",), smooth=True)
    for y, ny in ((-0.19, -1), (0.19, 1)):                              # painted shield, both sides
        p = bmesh.new()
        poly(p, [Vector((-0.28, y, 2.52)), Vector((0.28, y, 2.52)), Vector((0.28, y, 2.14)),
                 Vector((0.0, y, 1.86)), Vector((-0.28, y, 2.14))], Vector((0, ny, 0)))
        commit(p, SHIELD)


def build_fence(rng):
    mound(rng, 0, 0, 1.95, 0.48, 0.09, 12)
    for s in (-1, 1):
        x = s * 1.5
        box((0.24, 0.24, 1.25), (x, 0, 0.625), OWOOD, bevel=0.03, bevel_axis="Z", drop=("+Z", "-Z"))
        box((0.34, 0.34, 0.26), (x, 0, 1.36), OWOOD, bevel=0.04)
        snow_cap(x, 0, 1.49, 0.37, 0.37, 0.12)
    for z in (0.45, 0.95):
        box((3.0, 0.07, 0.14), (0, 0.03, z), OWOOD, drop=("+X", "-X"))
    for i in range(5):
        x, h = -1.0 + i * 0.5, rng.uniform(1.0, 1.16)
        box((0.31, 0.07, h), (x, -0.045, h / 2 + 0.07), OWOOD, rot=(0, rng.uniform(-0.04, 0.04), 0), drop=("-Z",))
        snow_cap(x, -0.045, h + 0.06, 0.33, 0.11, 0.08)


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
    for name, fn in (("SM_Nordic_Rocks", build_rocks), ("SM_Nordic_Firewood", build_firewood),
                     ("SM_Nordic_Snowman", build_snowman), ("SM_Nordic_Well", build_well),
                     ("SM_Nordic_SledGifts", build_sled), ("SM_Nordic_FirTree", build_fir),
                     ("SM_Nordic_Gate", build_gate), ("SM_Nordic_Fence", build_fence)):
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
