# ============================================================================
#  DESERT DOMED HUT  -  stylized low-poly game asset (Fortnite-like)
#  Blender 4.x  |  Scripting tab -> Open -> Run Script
#  Result: ONE mesh, ONE material, origin at base centre (0,0,0).
#  The arched door, the pointed windows, dome tiles with a zig-zag band and
#  brick patches are painted into a procedural 1024px trim-sheet atlas.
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
ASSET_NAME = "SM_Desert_DomeHut"
COLLECTION = "Asset_DesertDomeHut"
TEX_NAME = "T_DesertDomeHut"
MAT_NAME = "M_DesertDomeHut_Atlas"
TRI_BUDGET = 1500
TAPER = 0.0
SEED = 23
TEX = 1024             # atlas size in px (512 is enough for mobile)
STRIP_M = 4.0
W = D = 3.0            # (unused wall helpers)

# Dimensions (metres). Door faces -Y
R0, R1, WALL_Z0, WALL_Z1 = 1.95, 1.78, 0.25, 2.45        # wall radius bottom / top


# ----------------------------- SURFACE KINDS --------------------------------
(STONE, ADOBE, WOOD, DOME, GOLD, DOORF, WINDOWF) = range(7)

# Atlas layout in px for a 1024 sheet (y = 0 is the TOP of the image)
Y_STONE, Y_ADOBE, Y_WOOD, Y_DOME, Y_GOLD, Y_MISC = 0, 128, 256, 320, 512, 544     # two wall facets 112 x 256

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
        blocks(c * 64, 64, [(0.74, 0.68, 0.60), (0.68, 0.64, 0.60), (0.80, 0.73, 0.62)], (0.36, 0.30, 0.27), 90, 170)
    adobe(Y_ADOBE, 128, 9)
    wood(Y_WOOD, Y_DOME, (0.72, 0.44, 0.22))

    # --- dome: 5 courses of turquoise tiles + a zig-zag band at the bottom ---
    for c in range(5):
        blocks(Y_DOME + c * 32, 32, [(0.25, 0.78, 0.80), (0.20, 0.70, 0.76), (0.32, 0.84, 0.84)], (0.10, 0.42, 0.48), 60, 110, gap=2)
    Yz, Xz = np.mgrid[0:32, 0:S]
    Zz = np.ones((32, S, 3), np.float32) * f3(0.18, 0.30, 0.74)
    tri = np.abs(((Xz % 64) / 32.0) - 1.0) * 22 + 4
    Zz[np.abs(Yz - tri) < 4] = f3(0.98, 0.52, 0.14)
    Zz[:2] = f3(0.10, 0.20, 0.50); Zz[-3:] = f3(0.86, 0.66, 0.44)
    A[Y_DOME + 160:Y_GOLD] = Zz
    flat(Y_GOLD, 32, (0.95, 0.72, 0.22))

    # --- wall facets: adobe background + painted door / window ---
    base = f3(0.90, 0.64, 0.40)
    Yd, Xd = np.mgrid[0:256, 0:112]
    bg = np.ones((256, 112, 3), np.float32) * base * (0.94 + 0.08 * noise(256, 112, 32, 32))
    bg *= (1.06 - 0.16 * np.linspace(0, 1, 256, dtype=np.float32)[:, None, None] ** 2)
    D = bg.copy()                                              # door: stone arch + plank door with iron bands
    dr = np.hypot(Xd - 56, Yd - 120)
    inside = ((Yd >= 120) & (np.abs(Xd - 56) < 30)) | (dr < 30)
    frame = (((Yd >= 120) & (np.abs(Xd - 56) < 46)) | (dr < 46)) & ~inside
    stone = np.ones((256, 112, 3), np.float32) * f3(0.72, 0.68, 0.62) * (0.9 + 0.2 * noise(256, 112, 8, 8))
    th = np.arctan2(Yd - 120, Xd - 56)
    stone[frame & (Yd < 120) & ((np.round(th * 12 / math.pi) % 3) == 0) & (np.abs(th * 12 / math.pi - np.round(th * 12 / math.pi)) < 0.12)] *= 0.5
    stone[(Yd >= 120) & ((Yd % 34) < 3)] *= 0.5
    D[frame] = stone[frame]
    leaf = np.ones((256, 112, 3), np.float32) * f3(0.70, 0.42, 0.20) * (0.88 + 0.2 * noise(256, 112, 64, 3))
    leaf[:, (np.arange(112) % 12) < 2] *= 0.6
    for y0 in (140, 215):
        leaf[y0:y0 + 12] = f3(0.26, 0.25, 0.29); leaf[y0:y0 + 2] *= 1.6
    leaf[np.abs(np.hypot(Xd - 74, Yd - 185) - 6) < 2] = f3(0.26, 0.25, 0.29)
    D[inside] = leaf[inside]
    A[Y_MISC:Y_MISC + 256, 0:112] = np.clip(D, 0, 1)
    Wn = bg.copy()                                             # pointed blue window
    wy = (Yd - 96) / 60.0
    inside = (np.abs(Xd - 56) < 24 * np.clip(1.15 - np.clip(-wy, 0, 1) ** 2 * 1.15, 0, 1)) & (Yd > 40) & (Yd < 170)
    frame = (np.abs(Xd - 56) < 4 + 24 * np.clip(1.15 - np.clip(-wy, 0, 1) ** 2 * 1.0, 0, 1)) & (Yd > 34) & (Yd < 176) & ~inside
    Wn[frame] *= 0.62
    glass = np.ones((256, 112, 3), np.float32) * (f3(0.12, 0.42, 0.90) + 0.25 * noise(256, 112, 32, 32))
    Wn[inside] = glass[inside]
    A[Y_MISC:Y_MISC + 256, 112:224] = np.clip(Wn, 0, 1)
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
        elif kind == ADOBE:
            around(faces, Y_ADOBE, Y_WOOD, 768, off)
        elif kind == WOOD:
            strip_along(faces, Y_WOOD, Y_WOOD + 16, Y_DOME)
        elif kind == DOME:
            around(faces, Y_DOME, Y_GOLD, 1024, 0)
        elif kind == GOLD:
            for f in faces:
                fit([f], 16 + UV_RNG.randint(0, 20) * 40, Y_GOLD, 40, 32)
        elif kind == DOORF:
            fit(faces, 0, Y_MISC, 112, 256)
        else:                                      # WINDOWF: every window facet separately
            for f in faces:
                fit([f], 112, Y_MISC, 112, 256)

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


def build_base():
    commit(ring_band(R0 + 0.22, 0.0, R0 + 0.20, WALL_Z0, 16, "out"), STONE)
    commit(ring_band(R0 + 0.20, WALL_Z0, R0 - 0.05, WALL_Z0, 16, "up"), STONE)
    box((1.3, 0.60, 0.25), (0, -R0 - 0.40, 0.125), STONE, drop=("-Z", "+Y"))
    box((1.5, 0.55, 0.12), (0, -R0 - 0.85, 0.06), STONE, drop=("-Z", "+Y"))


def build_wall():
    p = ring_band(R0, WALL_Z0, R1, WALL_Z1, 12, "out")
    p.transform(Matrix.Rotation(math.pi / 12, 4, 'Z'))             # one flat facet looks at -Y: the door

    def kind(f):
        n = f.normal
        if n.y < -0.93:
            return DOORF
        if n.y < -0.40 and abs(n.x) > 0.75:
            return WINDOWF
        return ADOBE
    commit(p, kind)


def build_roof():
    z = WALL_Z1
    commit(ring_band(R1 + 0.10, z - 0.10, R1 + 0.10, z + 0.14, 12, "out"), WOOD)      # ring beam
    commit(ring_band(R1 + 0.10, z + 0.14, R1 - 0.15, z + 0.14, 12, "up"), WOOD)
    commit(ring_band(R1 + 0.10, z - 0.10, R1 - 0.02, z - 0.10, 12, "down"), WOOD)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        box((0.55, 0.26, 0.24), ((R1 + 0.22) * math.cos(a), (R1 + 0.22) * math.sin(a), z + 0.03), WOOD, rot=(0, 0, a))
    p = lathe([(0, 1.74), (0.25, 1.70), (0.70, 1.45), (1.05, 1.0), (1.28, 0.45), (1.36, 0.10)], 0, 0, z + 0.14, 16)
    kill(p, lambda f: f.normal.z < -0.9)
    commit(p, DOME, smooth=True)                                                    # tiles + zig-zag are painted
    p = lathe([(0, 0.24), (0.08, 0.24), (0.12, 0.10), (0.30, 0.20), (0.44, 0.13), (0.52, 0.02)], 0, 0, z + 1.46, 6)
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
    build_wall()
    build_roof()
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
