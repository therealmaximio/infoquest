# ============================================================================
#  ANCIENT ROUND TEMPLE (THOLOS)  -  stylized low-poly game asset (Fortnite-like)
#  Blender 4.x  |  Scripting tab -> Open -> Run Script
#  Result: ONE mesh, ONE material, origin at base centre (0,0,0).
#  Marble blocks, the meander frieze, dome tiles and the door are painted
#  into a procedural 1024px trim-sheet atlas.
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
ASSET_NAME = "SM_Ancient_Tholos"
COLLECTION = "Asset_AncientTholos"
TEX_NAME = "T_AncientTholos"
MAT_NAME = "M_AncientTholos_Atlas"
TRI_BUDGET = 2500
TAPER = 0.0            # round temple: no taper
SEED = 17
TEX = 1024             # atlas size in px (512 is enough for mobile)
STRIP_M = 4.0
W = D = 3.0            # (unused wall helpers)

# Dimensions (metres). Door faces -Y
STEPS = [(3.35, 0.0), (3.05, 0.15), (2.75, 0.30)]   # radius, bottom z of every step
FLOOR = 0.45
CELLA_R, COL_R, ENT_R = 1.5, 2.3, 2.65
ENT_Z0, ENT_Z1 = 3.15, 3.85


# ----------------------------- SURFACE KINDS --------------------------------
(MARBLE, COLUMN, GOLD, ENTAB, DOME, DOOR) = range(6)

# Atlas layout in px for a 1024 sheet (y = 0 is the TOP of the image)
Y_MARBLE, Y_COLUMN, Y_GOLD, Y_ENTAB, Y_DOME, Y_MISC = 0, 256, 384, 416, 512, 704     # door tile 80 x 256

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

    marble = [(0.93, 0.93, 0.95), (0.90, 0.91, 0.94), (0.95, 0.94, 0.93)]
    for c in range(4):
        blocks(c * 64, 64, marble, (0.62, 0.63, 0.69), 120, 220, gap=2)
    veins(Y_MARBLE, Y_COLUMN, 30)
    A[Y_COLUMN:Y_GOLD] = f3(0.96, 0.96, 0.98) * (0.95 + 0.07 * noise(128, S, 32, 32))
    veins(Y_COLUMN, Y_GOLD, 14, 0.84)
    for y in (Y_COLUMN + 42, Y_COLUMN + 84):                 # drum joints
        A[y:y + 2] *= 0.78
    flat(Y_GOLD, 32, (0.95, 0.72, 0.22))

    # --- entablature: marble / gold line / blue frieze with a gold meander / gold line / marble ---
    Ye, Xe = np.mgrid[0:96, 0:S]
    En = np.ones((96, S, 3), np.float32) * f3(0.95, 0.95, 0.97) * (0.95 + 0.06 * noise(96, S, 16, 32))
    gold = f3(0.96, 0.74, 0.22)
    En[24:72] = f3(0.17, 0.42, 0.84)
    key = np.zeros((12, 8), bool)
    key[1, :] = True; key[1:10, 7] = True; key[9, 2:] = True; key[4:10, 2] = True; key[4, 2:6] = True; key[4:8, 5] = True
    big = np.repeat(np.repeat(key, 4, axis=0), 4, axis=1)                      # 48 x 32 px cell
    En[24:72][np.tile(big, (1, S // 32))] = gold
    En[20:24] = gold; En[72:77] = gold
    En[16:18] *= 0.8; En[80:82] *= 0.8
    A[Y_ENTAB:Y_DOME] = np.clip(En, 0, 1)

    # --- dome: 6 courses of terracotta tiles ---
    for c in range(6):
        blocks(Y_DOME + c * 32, 32, [(0.90, 0.42, 0.24), (0.86, 0.38, 0.22), (0.94, 0.47, 0.27)], (0.45, 0.16, 0.10),
               70, 120, gap=2)

    # --- door facet: marble blocks with an arched orange door in a gold frame ---
    Yd, Xd = np.mgrid[0:256, 0:80]
    T = np.ones((256, 80, 3), np.float32) * f3(0.93, 0.93, 0.95) * (0.95 + 0.06 * noise(256, 80, 16, 16))
    for y in (64, 128, 192):
        T[y:y + 2] *= 0.72
    T[0:64, 38:40] *= 0.72
    dr = np.hypot(Xd - 40, Yd - 150)
    inside = ((Yd >= 150) & (np.abs(Xd - 40) < 24)) | (dr < 24)
    frame = (((Yd >= 150) & (np.abs(Xd - 40) < 31)) | (dr < 31)) & ~inside
    T[frame] = f3(0.96, 0.74, 0.22)
    leaf = np.ones((256, 80, 3), np.float32) * f3(0.93, 0.42, 0.15) * (0.92 + 0.12 * noise(256, 80, 32, 4))
    for x0, x1 in ((21, 37), (43, 59)):
        for y0, y1 in ((158, 196), (204, 246)):
            leaf[y0:y1, x0:x1] *= 0.86
            leaf[y0:y0 + 2, x0:x1] *= 0.75
    T[inside] = leaf[inside]
    T[np.hypot(Xd - 55, Yd - 200) < 3.2] = f3(0.98, 0.80, 0.30)
    A[Y_MISC:Y_MISC + 256, 0:80] = np.clip(T, 0, 1)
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

        if kind == MARBLE:
            masonry(faces, Y_MARBLE, 4, 0.62, off)
        elif kind == COLUMN:
            around(faces, Y_COLUMN, Y_GOLD, 256, off)
        elif kind == GOLD:
            for f in faces:
                fit([f], 16 + UV_RNG.randint(0, 20) * 40, Y_GOLD, 40, 32)
        elif kind == ENTAB:                        # exactly one wrap -> the meander closes
            around(faces, Y_ENTAB, Y_DOME, 1024, 0)
        elif kind == DOME:
            around(faces, Y_DOME, Y_MISC, 1024, 0)
        else:                                      # DOOR facet
            fit(faces, 0, Y_MISC, 80, 256)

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


def build_steps():
    n = 16
    for i, (rad, z) in enumerate(STEPS):
        nxt = STEPS[i + 1][0] if i + 1 < len(STEPS) else CELLA_R - 0.1
        commit(ring_band(rad, z, rad, z + 0.15, n, "out"), MARBLE)
        commit(ring_band(rad, z + 0.15, nxt, z + 0.15, n, "up"), MARBLE)


def build_cella():
    p = ring_band(CELLA_R, FLOOR, CELLA_R, ENT_Z0, 12, "out")
    p.transform(Matrix.Rotation(math.pi / 12, 4, 'Z'))             # one flat facet looks at -Y: the door
    commit(p, lambda f: DOOR if f.normal.y < -0.95 else MARBLE)


def build_columns():
    for k in range(8):
        a = math.pi / 8 + k * math.pi / 4
        x, y = COL_R * math.cos(a), COL_R * math.sin(a)
        box((0.54, 0.54, 0.10), (x, y, FLOOR + 0.05), GOLD, rot=(0, 0, a), drop=("-Z",))
        p = lathe([(0, 0.27), (0.10, 0.21)], x, y, FLOOR + 0.10, 8)
        kill(p, lambda f: abs(f.normal.z) > 0.9)
        commit(p, GOLD, smooth=True)
        z, top = FLOOR + 0.20, ENT_Z0 - 0.20
        p = lathe([(0, 0.21), ((top - z) * 0.5, 0.20), (top - z, 0.17)], x, y, z, 8)
        kill(p, lambda f: abs(f.normal.z) > 0.9)
        commit(p, COLUMN, smooth=True)
        p = lathe([(0, 0.17), (0.10, 0.26)], x, y, top, 8)
        kill(p, lambda f: abs(f.normal.z) > 0.9)
        commit(p, GOLD, smooth=True)
        box((0.58, 0.58, 0.10), (x, y, ENT_Z0 - 0.05), GOLD, rot=(0, 0, a), drop=("+Z",))


def build_top():
    n = 16
    commit(ring_band(ENT_R, ENT_Z0, ENT_R, ENT_Z1, n, "out"), ENTAB, smooth=True)     # painted meander frieze
    commit(ring_band(ENT_R, ENT_Z0, CELLA_R - 0.05, ENT_Z0, n, "down"), MARBLE)
    commit(ring_band(ENT_R, ENT_Z1, ENT_R + 0.10, ENT_Z1 + 0.10, n, "out"), MARBLE, smooth=True)
    commit(ring_band(ENT_R + 0.10, ENT_Z1 + 0.10, 2.25, ENT_Z1 + 0.10, n, "up"), MARBLE)
    p = lathe([(0, 2.28), (0.45, 2.02), (0.85, 1.52), (1.10, 0.86), (1.22, 0.14)], 0, 0, ENT_Z1 + 0.10, n)
    kill(p, lambda f: f.normal.z < -0.9)
    commit(p, DOME, smooth=True)
    p = lathe([(0, 0.22), (0.08, 0.22), (0.12, 0.10), (0.30, 0.21), (0.44, 0.13), (0.52, 0.02)], 0, 0, ENT_Z1 + 1.30, 6)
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
    build_steps()
    build_cella()
    build_columns()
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
