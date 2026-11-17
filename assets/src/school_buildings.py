# ============================================================================
#  BIT'S SCHOOL BUILDINGS  -  school building + lighthouse (stylized low-poly)
#  Windows, doors, clock, gears and lighthouse stripes are painted in the atlas.
#  Blender 4.x  |  Scripting tab -> Open -> Run Script
#  Result: 2 separate meshes that SHARE ONE material and ONE 1024px atlas.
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
COLLECTION = "School_Buildings"
TEX_NAME = "T_School_Buildings"
MAT_NAME = "M_School_Buildings_Atlas"
SEED = 61              # change for other rock shapes
TEX = 1024             # atlas size in px
STRIP_M = 4.0          # metres of surface per one texture wrap
GAP = 3.0              # distance between the buildings in the row
BUDGET = {"SM_School_Building": 2500, "SM_School_Lighthouse": 1500}

# ----------------------------- SURFACE KINDS --------------------------------
(STONE, ROOFRED, LHBODY, SHINGLE, DOME, DOME8, ROCK, WHITE, RED, YELLOW, BLUE, IRON, GREYROOF, CREAM, DARK,
 FACADE, GEARW, DOORS, SIGN, CLOCK, ROBOF, LHWIN, PLAIN, COTTAGE, PANE, LHDOOR) = range(26)

# Atlas layout in px for a 1024 sheet (y = 0 is the TOP of the image)
Y_STONE, Y_ROOFRED, Y_LHBODY, Y_SHINGLE, Y_DOME, Y_ROCK, Y_SW, Y_BIG = 0, 128, 192, 448, 512, 576, 624, 704
SWATCH = {k: i for i, k in enumerate((WHITE, RED, YELLOW, BLUE, IRON, GREYROOF, CREAM, DARK))}
SW_COL = [(0.93, 0.93, 0.90), (0.90, 0.20, 0.16), (0.99, 0.76, 0.10), (0.13, 0.42, 0.86), (0.52, 0.52, 0.56),
          (0.50, 0.51, 0.56), (0.96, 0.90, 0.74), (0.27, 0.27, 0.31)]
TILES = {FACADE: (0, Y_BIG, 128, 320, True), GEARW: (128, Y_BIG, 128, 320, True), DOORS: (256, Y_BIG, 128, 192, True),
         SIGN: (256, Y_BIG + 192, 128, 64, True), CLOCK: (384, Y_BIG, 128, 128, True), ROBOF: (384, Y_BIG + 128, 64, 64, True),
         LHWIN: (448, Y_BIG + 128, 64, 64, True), PLAIN: (384, Y_BIG + 192, 64, 64, True),
         COTTAGE: (448, Y_BIG + 192, 64, 64, True), PANE: (512, Y_BIG, 64, 128, True), LHDOOR: (576, Y_BIG, 64, 128, True)}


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

    def grid(h, w):
        g = np.mgrid[0:h, 0:w].astype(np.float32)
        return g[0], g[1]

    def tile(x, y, img, emit=None):
        h, w = img.shape[:2]
        A[y:y + h, x:x + w] = np.clip(img, 0, 1)
        if emit is not None:
            E[y:y + h, x:x + w] = np.clip(emit, 0, 1)

    def full(h, w, col, n=0.06):
        return np.ones((h, w, 3), np.float32) * f3(*col) * (1 - n / 2 + n * noise(h, w, 16, 16))

    def outline(T, x0, y0, x1, y1, t, col):
        c = f3(*col)
        T[y0:y0 + t, x0:x1] = c; T[y1 - t:y1, x0:x1] = c; T[y0:y1, x0:x0 + t] = c; T[y0:y1, x1 - t:x1] = c

    def star_mask(Yq, Xq, cx, cy, R):
        th = np.arctan2(Xq - cx, -(Yq - cy))
        ph = np.abs(((th + math.pi / 5) % (2 * math.pi / 5)) - math.pi / 5)
        return np.hypot(Xq - cx, Yq - cy) < R * math.sin(math.pi / 10) / np.sin(math.pi / 10 + ph)

    def balls(bg, cols, rad, n, hw=64):
        T = full(hw, hw, bg)
        Yq, Xq = grid(hw, hw)
        for _ in range(n):
            cx, cy = float(r.uniform(0, hw)), float(r.uniform(0, hw))
            T[np.hypot(Xq - cx, Yq - cy) < rad] = f3(*cols[int(r.integers(len(cols)))])
            T[np.hypot(Xq - cx + rad * 0.3, Yq - cy + rad * 0.3) < rad * 0.3] *= 1.15
        return T

    for i, c in enumerate(SW_COL):                 # flat colour swatches: light top -> dark bottom
        T = np.ones((48, 48, 3), np.float32) * f3(*c) * np.linspace(1.14, 0.80, 48, dtype=np.float32)[:, None, None]
        tile(i * 48, Y_SW, T * (0.97 + 0.06 * noise(48, 48, 8, 8)))

    for c in range(2):
        blocks(c * 64, 64, [(0.66, 0.60, 0.54), (0.60, 0.56, 0.52), (0.72, 0.66, 0.58)], (0.38, 0.34, 0.32), 80, 150)
    flat(Y_ROOFRED, 64, (0.90, 0.24, 0.18))
    A[Y_ROOFRED:Y_LHBODY, (np.arange(S) % 256) < 3] *= 0.70
    Yl, Xl = grid(256, S)                                      # lighthouse: red / white stripes, top -> bottom
    L = np.ones((256, S, 3), np.float32) * f3(0.88, 0.20, 0.16)
    L[((Yl // 51.2).astype(int) % 2) == 1] = f3(0.95, 0.94, 0.90)
    L *= 0.94 + 0.08 * noise(256, S, 32, 32)
    L[(Yl % 51.2) < 2] *= 0.82
    for _ in range(26):                                        # a few brick outlines
        x, y = int(r.integers(0, S - 40)), int(r.integers(6, 244))
        L[y:y + 10, x:x + 26] *= 0.90; L[y + 1:y + 9, x + 1:x + 25] *= 1.08
    A[Y_LHBODY:Y_SHINGLE] = np.clip(L, 0, 1)
    Yh, Xh = grid(64, S)                                       # red shingles, 2 rows
    Sh = np.ones((64, S, 3), np.float32) * f3(0.88, 0.24, 0.18) * (0.90 + 0.18 * noise(64, S, 32, 40))
    Sh[((Xh + 20 * (Yh // 32)) % 40) < 2] *= 0.6
    Sh[(Yh % 32) > 28] *= 0.6; Sh[(Yh % 32) < 3] *= 1.15
    A[Y_SHINGLE:Y_DOME] = np.clip(Sh, 0, 1)
    Dm = np.ones((64, S, 3), np.float32) * f3(0.88, 0.20, 0.16) * np.linspace(1.14, 0.84, 64, dtype=np.float32)[:, None, None]
    Dm[:, (np.arange(S) % 128) < 5] *= 0.68; Dm[:, ((np.arange(S) % 128) >= 5) & ((np.arange(S) % 128) < 8)] *= 1.15
    A[Y_DOME:Y_ROCK] = np.clip(Dm * (0.95 + 0.07 * noise(64, S, 16, 16)), 0, 1)
    Rk = f3(0.60, 0.60, 0.63) * (0.90 + 0.18 * noise(48, S, 24, 64))
    Rk[:4] *= 1.25
    A[Y_ROCK:Y_SW] = np.clip(Rk, 0, 1)

    plaster = (0.96, 0.90, 0.74)
    white, glass = f3(0.97, 0.97, 0.95), f3(0.30, 0.72, 0.95)

    def window(T, x, y, w, h):
        T[y - 4:y + h + 4, x - 4:x + w + 4] = white
        T[y + h + 4:y + h + 10, x - 8:x + w + 8] = f3(0.84, 0.83, 0.80)
        T[y:y + h, x:x + w] = glass * np.linspace(1.10, 0.82, h, dtype=np.float32)[:, None, None]
        T[y:y + h, x + w // 2 - 2:x + w // 2 + 2] = white; T[y + h // 2 - 2:y + h // 2 + 2, x:x + w] = white

    F = full(320, 128, plaster)                                # facade bay: 2 windows + string course
    window(F, 26, 38, 76, 92); window(F, 26, 196, 76, 92)
    F[158:168] = f3(0.92, 0.91, 0.88); F[168:171] *= 0.8
    tile(0, Y_BIG, F)
    Gw = full(320, 128, plaster)                               # tower front: gear + window
    Yg, Xg = grid(320, 128)
    dg, ag = np.hypot(Xg - 64, Yg - 96), np.arctan2(Yg - 96, Xg - 64)
    Gw[dg < 40 + 9 * (np.cos(10 * ag) > 0) + 3] = f3(0.36, 0.36, 0.40)
    Gw[dg < 40 + 9 * (np.cos(10 * ag) > 0)] = f3(0.64, 0.64, 0.68)
    Gw[dg < 30] = f3(0.46, 0.46, 0.50); Gw[(dg < 28) & (np.abs(np.sin(3 * ag)) > 0.25)] = f3(0.96, 0.90, 0.74) * 0.80
    Gw[dg < 13] = f3(0.64, 0.64, 0.68)
    window(Gw, 32, 206, 64, 80)
    tile(128, Y_BIG, Gw)
    Dr = full(192, 128, plaster)                               # double doors
    Dr[14:192, 10:118] = white
    Dr[22:192, 18:110] = f3(0.12, 0.48, 0.86) * (0.92 + 0.12 * noise(170, 92, 64, 4))
    for x in (41, 64, 87):
        Dr[22:192, x - 1:x + 1] = f3(0.06, 0.28, 0.58)
    for x in (22, 45, 68, 91):
        Dr[36:112, x:x + 16] = f3(0.60, 0.90, 0.98)
    Dr[112:130, 60:62] = f3(0.9, 0.8, 0.4); Dr[112:130, 66:68] = f3(0.9, 0.8, 0.4)
    tile(256, Y_BIG, Dr)
    Ys, Xs = grid(64, 128)
    Sg = full(64, 128, SW_COL[4])
    es = np.hypot((Xs - 64) / 62.0, (Ys - 32) / 30.0)
    Sg[es < 1] = f3(0.60, 0.61, 0.66); Sg[es < 0.86] = f3(0.95, 0.94, 0.88)
    tile(256, Y_BIG + 192, Sg)
    Yc, Xc = grid(128, 128)
    dc, ac = np.hypot(Xc - 64, Yc - 64), np.arctan2(Xc - 64, -(Yc - 64))
    Ck = full(128, 128, plaster)
    Ck[dc < 58] = f3(0.40, 0.41, 0.46); Ck[dc < 55] = f3(0.66, 0.68, 0.72); Ck[dc < 46] = f3(0.97, 0.96, 0.92)
    Ck[(dc > 37) & (dc < 44) & (np.abs(((ac + math.pi / 12) % (math.pi / 6)) - math.pi / 12) < 0.05)] = f3(0.25, 0.22, 0.20)
    Ck[(np.abs(Xc - 64) < 2.5) & (Yc < 66) & (Yc > 30)] = f3(0.20, 0.18, 0.18)                 # minute hand: 12
    Ck[(np.abs((Xc - 64) * 0.5 - (Yc - 64) * 0.866) < 2.8) & (Xc >= 63) & (Yc >= 63) & (dc < 26)] = f3(0.20, 0.18, 0.18)   # hour: 4
    Ck[dc < 4.5] = f3(0.85, 0.65, 0.20)
    tile(384, Y_BIG, Ck)
    Y6, X6 = grid(64, 64)
    Ro = full(64, 64, (0.93, 0.93, 0.92)); Re = np.zeros((64, 64, 3), np.float32)
    Ro[18:48, 7:57] = f3(0.14, 0.17, 0.24)
    for cx in (22, 42):
        m = np.hypot(X6 - cx, Y6 - 33) < 6.5
        Ro[m] = f3(0.30, 0.92, 1.0); Re[m] = f3(0.25, 0.85, 1.0)
    tile(384, Y_BIG + 128, Ro, Re)
    Lw = full(64, 64, (0.62, 0.62, 0.66)); Lw[10:58, 12:52] = f3(0.20, 0.26, 0.38); Lw[10:58, 30:34] = f3(0.62, 0.62, 0.66)
    tile(448, Y_BIG + 128, Lw)
    tile(384, Y_BIG + 192, full(64, 64, plaster))
    Ct = full(64, 64, (0.95, 0.90, 0.78)); Ct[50:] = f3(0.62, 0.60, 0.58) * (0.85 + 0.3 * noise(14, 64, 7, 16))
    Ct[16:42, 22:42] = f3(0.60, 0.60, 0.64); Ct[20:38, 26:38] = f3(0.24, 0.30, 0.42)
    tile(448, Y_BIG + 192, Ct)
    Yp, Xp = grid(128, 64)                                     # lantern pane (emissive)
    glow = np.clip(1.25 - np.hypot((Xp - 32) / 30.0, (Yp - 70) / 62.0), 0.35, 1.0)[..., None]
    Pn = f3(1.0, 0.80, 0.34) * (1 - glow) + f3(1.0, 0.97, 0.78) * glow
    Pe = Pn * 0.95
    for sl in (np.s_[:6], np.s_[-6:], np.s_[:, :4], np.s_[:, -4:]):
        Pn[sl] = f3(0.40, 0.38, 0.42); Pe[sl] = 0
    tile(512, Y_BIG, Pn, Pe)
    Ld = full(128, 64, (0.62, 0.62, 0.66))                     # lighthouse door: stone arch + blue planks
    arch = ((Yp >= 40) & (np.abs(Xp - 32) < 22)) | (np.hypot(Xp - 32, Yp - 40) < 22)
    Ld[(np.arange(128) % 22) < 2] *= 0.7
    Ld[arch] = (f3(0.14, 0.50, 0.88) * (0.90 + 0.14 * noise(128, 64, 64, 4)))[arch]
    Ld[arch & ((Xp % 11) < 1.5)] *= 0.62
    Ld[np.hypot(Xp - 46, Yp - 84) < 3.5] = f3(0.92, 0.76, 0.30)
    tile(576, Y_BIG, Ld)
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

        if kind in SWATCH:                         # flat colour: V = height inside the part
            x0 = SWATCH[kind] * 48
            for f in faces:
                for i, l in enumerate(f.loops):
                    put(l, x0 + 10 + 28 * (i % 2), band(Y_SW, Y_SW + 48, (l.vert.co.z - z0) / zh, 5.0))
        elif kind in TILES:                        # painted tile: whole group or every face
            tx, ty, tw, th_, each = TILES[kind]
            (fit_each if each else fit)(faces, tx, ty, tw, th_)
        elif kind == STONE:
            masonry(faces, Y_STONE, 2, 0.40, off)
        elif kind == ROOFRED:
            strip_along(faces, Y_ROOFRED, Y_ROOFRED, Y_LHBODY)
        elif kind == LHBODY:
            around(faces, Y_LHBODY, Y_SHINGLE, 1024, 0)
        elif kind == SHINGLE:
            for f in faces:
                for l in f.loops:
                    put(l, l.vert.co.y * 256, band(Y_SHINGLE, Y_DOME, (l.vert.co.z - z0) / zh, 1.0))
        elif kind in (DOME, DOME8):
            around(faces, Y_DOME, Y_ROCK, 512 if kind == DOME else 1024, 0)
        else:                                      # ROCK
            strip_along(faces, Y_ROCK, Y_ROCK, Y_SW)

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


def solid(profile, x, y, z, sides, kind, caps="t", smooth=True):
    """Lathe; caps: 't' keeps the top cap, 'b' keeps the bottom cap."""
    p = lathe(profile, x, y, z, sides)
    lo, hi = z + profile[0][0], z + profile[-1][0]
    kill(p, lambda f: (len(f.verts) > 4 or sides <= 4) and abs(f.normal.z) > 0.99 and
         ((abs(face_center(f).z - lo) < 1e-4 and "b" not in caps) or (abs(face_center(f).z - hi) < 1e-4 and "t" not in caps)))
    commit(p, kind, smooth=smooth)


def cyl(x, y, z0, z1, r0, r1, sides, kind, caps="t", smooth=True):
    solid([(z0, r0), (z1, r1)], x, y, 0, sides, kind, caps, smooth)


def sphere(x, y, z, rx, rz, kind, sides=6, rings=4):
    prof = [(-math.cos(math.pi * k / rings) * rz, max(math.sin(math.pi * k / rings) * rx, 0.03 * rx)) for k in range(rings + 1)]
    solid(prof, x, y, z, sides, kind, caps="t")


def pipe(points, radii, sides, kind):
    """Tube along a polyline without twisting (handles, trunks, water jets)."""
    pts = [Vector(c) for c in points]
    if not isinstance(radii, (list, tuple)):
        radii = [radii] * len(pts)
    rings, u = [], None
    for i, c in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if u is None:
            u = d.orthogonal().normalized()
        else:
            u = u - d * u.dot(d)
            u = u.normalized() if u.length > 1e-3 else d.orthogonal().normalized()
        w = d.cross(u)
        rings.append([c + radii[i] * (u * math.cos(2 * math.pi * k / sides) + w * math.sin(2 * math.pi * k / sides))
                      for k in range(sides)])
    commit(loft(rings), kind, smooth=True)


def ngon(coords, normal, kind):
    p = bmesh.new()
    poly(p, [Vector(c) for c in coords], Vector(normal))
    commit(p, kind)


def disc(x, y, z, rad, sides, kind):
    ngon([(x + rad * math.cos(2 * math.pi * i / sides), y + rad * math.sin(2 * math.pi * i / sides), z) for i in range(sides)],
         (0, 0, 1), kind)


def wall(x0, y0, x1, y1, z0, z1, kinds, nrm):
    """Wall strip split into bays; every bay shows one painted tile (windows, doors, clock)."""
    n = len(kinds)
    for i, k in enumerate(kinds):
        ax, ay = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
        bx, by = x0 + (x1 - x0) * (i + 1) / n, y0 + (y1 - y0) * (i + 1) / n
        ngon([(ax, ay, z0), (bx, by, z0), (bx, by, z1), (ax, ay, z1)], nrm, k)


# ----------------------------- THE 2 BUILDINGS ------------------------------
def build_school(rng):
    Z0, Z1, ZR, ZT, ZE, YF = 0.8, 4.8, 5.0, 5.5, 6.0, -3.2
    box((7.4, 4.1, Z0), (0, 0, Z0 / 2), STONE, drop=("-Z", "+Z"))
    box((3.1, 2.2, Z0), (0, -3.1, Z0 / 2), STONE, drop=("-Z", "+Y"))          # entrance plinth + landing
    wall(-3.65, -2, -1.5, -2, Z0, Z1, [FACADE, FACADE], (0, -1, 0))
    wall(1.5, -2, 3.65, -2, Z0, Z1, [FACADE, FACADE], (0, -1, 0))
    wall(-3.65, 2, 3.65, 2, Z0, Z1, [FACADE] * 6, (0, 1, 0))
    ngon([(-3.65, -2, ZR), (3.65, -2, ZR), (3.65, 2, ZR), (-3.65, 2, ZR)], (0, 0, 1), GREYROOF)
    for xa, xb, s in ((-3.65, -1.5, -1), (1.5, 3.65, -1), (-3.65, 3.65, 1)):   # red eaves
        ngon([(xa, s * 2.0, ZR + 0.08), (xb, s * 2.0, ZR + 0.08), (xb, s * 2.4, 4.45), (xa, s * 2.4, 4.45)], (0, s, 0.7), ROOFRED)
        ngon([(xa, s * 2.0, 4.45), (xb, s * 2.0, 4.45), (xb, s * 2.4, 4.45), (xa, s * 2.4, 4.45)], (0, 0, -1), WHITE)
        ngon([(xa, s * 2.0, ZR + 0.08), (xb, s * 2.0, ZR + 0.08), (xb, s * 2.0, ZR), (xa, s * 2.0, ZR)], (0, -s, 0), ROOFRED)
    for s in (-1, 1):                                                           # corner towers
        xa, xb = s * 3.65, s * 5.45
        xl, xr = min(xa, xb), max(xa, xb)
        box((1.95, 4.75, Z0), (s * 4.55, -0.15, Z0 / 2), STONE, drop=("-Z", "+Z"))
        wall(xl, -2.45, xr, -2.45, Z0, ZT, [GEARW], (0, -1, 0))
        wall(xl, 2.15, xr, 2.15, Z0, ZT, [FACADE], (0, 1, 0))
        wall(xb, -2.45, xb, 2.15, Z0, ZT, [FACADE] * 3, (s, 0, 0))
        wall(xa, -2.45, xa, -2.0, Z0, ZT, [PLAIN], (-s, 0, 0))
        wall(xa, -2.0, xa, 2.0, ZR, ZT, [PLAIN], (-s, 0, 0))
        wall(xa, 2.0, xa, 2.15, Z0, ZT, [PLAIN], (-s, 0, 0))
        box((2.1, 4.9, 0.25), (s * 4.55, -0.15, ZT + 0.125), WHITE)
        solid([(0, 0.85), (0.3, 0.8), (0.62, 0.55), (0.8, 0.15)], s * 4.55, -0.6, ZT + 0.25, 8, DOME)
    for xa, xb, za, zb, k in ((-1.5, -0.8, Z0, ZE, PLAIN), (0.8, 1.5, Z0, ZE, PLAIN), (-0.8, 0.8, Z0, 3.1, DOORS),
                              (-0.8, 0.8, 3.1, 4.4, PLAIN), (-0.8, 0.8, 4.4, ZE, CLOCK)):   # entrance block front
        wall(xa, YF, xb, YF, za, zb, [k], (0, -1, 0))
    for s in (-1, 1):
        wall(s * 1.5, YF, s * 1.5, -2.0, Z0, ZE, [PLAIN], (s, 0, 0))
        wall(s * 1.5, -2.0, s * 1.5, -0.8, ZR, ZE, [PLAIN], (s, 0, 0))
        cyl(s * 0.95, -4.0, Z0, 2.86, 0.12, 0.12, 8, WHITE, caps="")
    wall(-1.5, -0.8, 1.5, -0.8, ZR, ZE, [PLAIN], (0, 1, 0))
    box((3.3, 2.7, 0.25), (0, -2.0, ZE + 0.125), WHITE)
    solid([(0, 1.1), (0.4, 1.02), (0.8, 0.7), (1.02, 0.2)], 0, -2.0, ZE + 0.25, 8, DOME)
    box((2.4, 0.95, 0.3), (0, -3.72, 3.0), YELLOW, bevel=0.06)                # canopy
    p = tube((0, -4.22, 3.58), (0, -4.12, 3.58), 0.42, 10)                      # oval sign (blank)
    p.transform(Matrix.Diagonal((1.7, 1, 1, 1)))
    commit(p, lambda f: SIGN if f.normal.y < -0.9 else IRON, smooth=True)
    for i in range(3):                                                          # stairs
        h = Z0 * (3 - i) / 4
        box((2.4, 0.37, h), (0, -4.38 - 0.36 * i, h / 2), STONE, drop=("-Z", "+Y"))
    for s in (-1, 1):
        xl, xr = sorted((s * 1.2, s * 1.55))
        p = bmesh.new()
        for x, nx in ((xl, -1), (xr, 1)):
            poly(p, [Vector((x, y, z)) for y, z in ((-4.2, 1.05), (-5.3, 0.35), (-5.3, 0.0), (-4.2, 0.0))], Vector((nx, 0, 0)))
        poly(p, [Vector((xl, -4.2, 1.05)), Vector((xr, -4.2, 1.05)), Vector((xr, -5.3, 0.35)), Vector((xl, -5.3, 0.35))], Vector((0, -0.5, 1)))
        poly(p, [Vector((xl, -5.3, 0.35)), Vector((xr, -5.3, 0.35)), Vector((xr, -5.3, 0)), Vector((xl, -5.3, 0))], Vector((0, -1, 0)))
        commit(p, WHITE)
        box((0.45, 0.4, 0.45), (s * 1.375, -5.45, 0.225), WHITE, drop=("-Z",))
    zt = ZE + 1.27                                                              # robot head on the dome
    cyl(0, -2.0, zt - 0.1, zt + 0.12, 0.12, 0.12, 6, IRON, caps="")
    box((0.7, 0.55, 0.5), (0, -2.0, zt + 0.35), lambda f: ROBOF if f.normal.y < -0.9 else WHITE, bevel=0.08)
    for s in (-1, 1):
        commit(tube((s * 0.34, -2.0, zt + 0.35), (s * 0.42, -2.0, zt + 0.35), 0.13, 6), IRON, smooth=True)
    commit(tube((0, -2.0, zt + 0.6), (0, -2.0, zt + 0.95), 0.02, 4), IRON)
    blob(rng, 0, -2.0, zt + 1.0, 0.08, 0.08, 0.08, RED)


def build_lighthouse(rng):
    for i in range(7):
        a = 2 * math.pi * i / 7 + rng.uniform(-0.15, 0.15)
        k = rng.uniform(0.85, 1.15)
        rock(rng, 2.05 * math.cos(a), 2.05 * math.sin(a), 0.95 * k, 0.8 * k, 0.8 * k, ROCK, sub=2 if i % 2 == 0 else 1)
    cyl(0, 0, 0, 0.9, 1.9, 1.82, 12, STONE)
    solid([(0.9, 1.6), (5.6, 1.15)], 0, 0, 0, 12, LHBODY, caps="")             # stripes are painted
    solid([(5.6, 1.15), (5.9, 1.72), (6.02, 1.72)], 0, 0, 0, 12, IRON)
    commit(ring_band(1.66, 6.38, 1.66, 6.46, 12, "out"), IRON)
    commit(ring_band(1.60, 6.38, 1.60, 6.46, 12, "in"), IRON)
    commit(ring_band(1.66, 6.46, 1.60, 6.46, 12, "up"), IRON)
    for i in range(12):
        a = 2 * math.pi * i / 12
        box((0.05, 0.05, 0.4), (1.63 * math.cos(a), 1.63 * math.sin(a), 6.22), IRON, rot=(0, 0, a), drop=("-Z", "+Z"))
    cyl(0, 0, 6.02, 6.3, 1.0, 1.0, 12, IRON)
    p = lathe([(6.3, 0.86), (7.5, 0.86)], 0, 0, 0, 8)
    kill(p, lambda f: abs(f.normal.z) > 0.9)
    commit(p, PANE)                                                             # glowing lantern (emissive)
    p = lathe([(7.5, 1.08), (7.6, 1.08), (7.62, 0.98), (7.98, 0.82), (8.28, 0.48), (8.42, 0.12)], 0, 0, 0, 8)
    commit(p, lambda f: RED if face_center(f).z < 7.615 else DOME8, smooth=True)
    sphere(0, 0, 8.57, 0.17, 0.17, RED, 6, 4)
    box((0.8, 0.35, 1.3), (0, -1.62, 1.55), lambda f: LHDOOR if f.normal.y < -0.9 else IRON, drop=("+Y", "-Z"))
    m = Matrix.Rotation(0.6, 4, 'Z')
    d = m.to_3x3() @ Vector((0, -1, 0))
    box((0.36, 0.25, 0.5), (0, -1.27, 4.4), lambda f: LHWIN if f.normal.dot(d) > 0.9 else IRON, parent=m)
    box((1.2, 1.0, 0.85), (2.0, -0.5, 1.275), COTTAGE, drop=("-Z", "+Z"))       # keeper's hut
    p = bmesh.new()
    for s in (-1, 1):
        poly(p, [Vector((2.0 + s * 0.72, -1.1, 1.66)), Vector((2.0 + s * 0.72, 0.1, 1.66)), Vector((2.0, 0.1, 2.2)), Vector((2.0, -1.1, 2.2))],
             Vector((s, 0, 1)))
    commit(p, SHINGLE)
    for y, ny in ((-1.0, -1), (0.0, 1)):
        ngon([(1.4, y, 1.7), (2.6, y, 1.7), (2.0, y, 2.15)], (0, ny, 0), CREAM)
    box((0.25, 0.25, 0.5), (2.35, -0.2, 2.15), CREAM, drop=("-Z",))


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
    for name, fn in (("SM_School_Building", build_school), ("SM_School_Lighthouse", build_lighthouse)):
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
