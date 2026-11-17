# ============================================================================
#  SNOWY ALPINE HOUSE  -  stylized low-poly game asset (Fortnite-like)
#  Blender 4.x  |  Scripting tab -> Open -> Run Script
#  Result: ONE mesh, ONE material, origin at base centre (0,0,0).
#  All small detail (masonry, wood grain, planks, hinges, edge highlights,
#  snow shading) is PAINTED into a procedural 1024px trim-sheet atlas instead
#  of being modelled -> polycount stays low, 1 draw call.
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
ASSET_NAME = "SM_Snowy_AlpineHouse"
COLLECTION = "Asset_SnowyAlpineHouse"
TRI_BUDGET = 1500
ADD_LIGHTS = True      # garland of glowing bulbs on the gable (+140 tris)
ADD_SNOWDRIFTS = True  # snow mounds at the base
TAPER = 0.08           # cartoon "top-heavy" widening (0 = straight walls)
SEED = 7               # change for another snow shape / stone layout
TEX = 1024             # atlas size in px (512 is enough for mobile)

# House dimensions (metres)
W, D = 4.0, 3.4        # wall width (X) / depth (Y). Front = -Y
FH = 0.55              # stone foundation height
WH = 2.30              # eave height (top of side walls)
RIDGE = 3.90           # gable apex
OVER_X, OVER_Y = 0.45, 0.40   # roof overhang
ROOF_T = 0.14          # wooden roof thickness

SLOPE = (RIDGE - WH) / (W / 2)
EAVE_X = W / 2 + OVER_X
ROOF_Y = D / 2 + OVER_Y


def roof_under(x):
    return RIDGE - SLOPE * abs(x)


def roof_top(x):
    return roof_under(x) + ROOF_T


# ----------------------------- SURFACE KINDS --------------------------------
# Each part is tagged with a "kind"; the kind decides which strip of the atlas
# its faces are mapped to (see uv_map).
STONE, PLASTER, TIMBER, DOOR, SNOW, GLOW, ARCH, DARK = range(8)
BULB = 10                       # BULB + colour index (0..3)

ARCH_RIN, ARCH_ROUT, ARCH_ZC = 0.52, 0.80, 1.25

# Atlas layout in px for a 1024 sheet (y = 0 is the TOP of the image)
#   0..256   stone masonry, 4 courses        (tiles in U)
# 256..512   plaster with exposed stones      (tiles in U)
# 512..528   timber edge highlight            (tiles in U)
# 528..608   timber grain                     (tiles in U)
# 608..736   snow gradient                    (tiles in U)
# 736..992   tiles: door | window pane | 4 bulbs | dark
Y_STONE, Y_PLASTER, Y_HL, Y_GRAIN, Y_SNOW, Y_MISC, Y_END = 0, 256, 512, 528, 608, 736, 992
X_DOOR, X_PANE, X_BULB, X_DARK = 0, 256, 384, 640
BULB_COLORS = [(1.0, 0.82, 0.15), (0.25, 0.50, 1.0), (1.0, 0.25, 0.35), (0.25, 0.90, 0.40)]


def paint_atlas(seed):
    """Paints base-colour and emission maps (1024 layout, sRGB values)."""
    r = np.random.default_rng(seed)
    S = 1024
    A = np.full((S, S, 3), 0.5, np.float32)
    E = np.zeros((S, S, 3), np.float32)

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

    mortar = np.array((0.20, 0.19, 0.22), np.float32)
    stone_pal = [(0.58, 0.57, 0.58), (0.66, 0.59, 0.49), (0.48, 0.51, 0.58), (0.54, 0.52, 0.50)]

    def paint_stone(x, y, w, h, gap=3):
        w2, h2 = w - 2 * gap, h - 2 * gap
        if w2 < 6 or h2 < 6:
            return
        col = np.array(stone_pal[int(r.integers(len(stone_pal)))], np.float32)
        blk = np.ones((h2, w2, 3), np.float32) * col * float(r.uniform(0.88, 1.10))
        blk *= np.linspace(1.07, 0.93, h2, dtype=np.float32)[:, None, None]
        blk *= 0.95 + 0.10 * noise(h2, w2, 8, 8)
        blk[:2] *= 1.16; blk[:, :2] *= 1.10          # painted edge highlight
        blk[-2:] *= 0.80; blk[:, -2:] *= 0.86        # painted edge shadow
        for _ in range(int(r.integers(0, 3))):       # chips / scratches
            cx, cy, ln = int(r.integers(4, w2 - 4)), int(r.integers(4, h2 - 4)), int(r.integers(4, 10))
            for k in range(ln):
                yy, xx = cy + k // 2, cx + k
                if yy < h2 - 2 and xx < w2 - 2:
                    blk[yy, xx] *= 0.72
        for cy, cx in ((0, 0), (0, -2), (-2, 0), (-2, -2)):   # rounded corners
            blk[cy:cy + 2 if cy == 0 else None, cx:cx + 2 if cx == 0 else None] = mortar
        rows = np.arange(y + gap, y + gap + h2)
        cols = np.arange(x + gap, x + gap + w2) % S
        A[np.ix_(rows, cols)] = np.clip(blk, 0, 1)

    # --- stone masonry ---
    A[Y_STONE:Y_PLASTER] = mortar
    for row in range(4):
        x = start = int(r.integers(0, 80))
        end = start + S
        while True:
            rest = end - x
            if rest < 176:
                paint_stone(x, row * 64, rest, 64); break
            if rest < 264:
                paint_stone(x, row * 64, rest // 2, 64)
                paint_stone(x + rest // 2, row * 64, rest - rest // 2, 64); break
            w = int(r.integers(88, 176))
            paint_stone(x, row * 64, w, 64)
            x += w

    # --- plaster ---
    P = np.array((0.93, 0.92, 0.89), np.float32) * (0.93 + 0.09 * noise(256, S, 32, 32)
                                                   + 0.03 * noise(256, S, 8, 8))
    g = np.linspace(0, 1, 256, dtype=np.float32)[:, None, None] ** 3
    A[Y_PLASTER:Y_HL] = P * (1 - 0.18 * g * np.array((0.6, 0.8, 1.0), np.float32))
    for _ in range(9):                               # exposed stones near the bottom
        paint_stone(int(r.integers(0, S)), Y_PLASTER + int(r.integers(184, 224)),
                    int(r.integers(44, 84)), int(r.integers(20, 30)), gap=1)

    # --- timber (highlight band + grain band) ---
    T = np.array((0.27, 0.17, 0.13), np.float32) * (0.78 + 0.30 * noise(96, S, 2, 128)
                                                   + 0.16 * noise(96, S, 4, 32))
    T[0:16] *= 1.55
    T[16:21] *= 1.45; T[91:96] *= 1.25               # worn edges of every beam
    xs = np.arange(S)
    for _ in range(8):                               # dark wavy grain lines
        y = 24 + int(r.integers(0, 62))
        yy = y + np.round(2.0 * np.sin(xs / S * 2 * np.pi * int(r.integers(2, 6))
                                       + float(r.uniform(0, 6)))).astype(int)
        T[yy, xs] *= 0.68
    Yg, Xg = np.mgrid[0:96, 0:S]
    for _ in range(4):                               # knots
        cx, cy = int(r.integers(40, S - 40)), int(r.integers(34, 78))
        d = ((Xg - cx) / 15.0) ** 2 + ((Yg - cy) / 6.0) ** 2
        T[d < 1.0] *= 0.78; T[d < 0.35] *= 0.70
    A[Y_HL:Y_SNOW] = np.clip(T, 0, 1)

    # --- snow: white on top -> blue shadow at the bottom ---
    t = np.linspace(0, 1, 128, dtype=np.float32)[:, None, None] ** 1.6
    Sn = np.array((0.97, 0.98, 1.0), np.float32) * (1 - t) + np.array((0.60, 0.72, 0.93), np.float32) * t
    Sn = Sn * (0.96 + 0.06 * noise(128, S, 16, 32))
    Sn[r.integers(4, 84, 220), r.integers(0, S, 220)] = 1.0     # sparkles
    A[Y_SNOW:Y_MISC] = np.clip(Sn, 0, 1)

    # --- door tile: planks + iron hinges ---
    door = np.zeros((256, 256, 3), np.float32)
    edges = [0, 51, 102, 154, 205, 256]
    for x0, x1 in zip(edges, edges[1:]):
        w = x1 - x0
        pl = np.ones((256, w, 3), np.float32) * np.array((0.80, 0.49, 0.21), np.float32)
        pl *= float(r.uniform(0.88, 1.08)) * (0.90 + 0.20 * noise(256, w, 64, 2))
        pl[:, :3] *= 1.18
        pl[:, -3:] *= 0.42
        door[:, x0:x1] = pl
    door[196:] *= np.linspace(1.0, 0.72, 60, dtype=np.float32)[:, None, None]
    iron = np.array((0.17, 0.16, 0.19), np.float32)
    for y in (48, 186):
        door[y:y + 18, 0:124] = iron
        door[y:y + 3, 0:124] = iron * 1.9
        door[y + 4:y + 14, 124:132] = iron
        for x in (14, 60, 106):
            door[y + 6:y + 12, x:x + 6] = (0.46, 0.46, 0.50)
    A[Y_MISC:Y_END, X_DOOR:X_DOOR + 256] = np.clip(door, 0, 1)

    # --- glowing window pane ---
    Yp, Xp = np.mgrid[0:256, 0:128]
    d = np.clip(np.hypot((Xp - 64) / 80.0, (Yp - 128) / 150.0), 0, 1)[..., None]
    pane = np.array((1.0, 0.88, 0.48), np.float32) * (1 - d) + np.array((0.97, 0.52, 0.12), np.float32) * d
    A[Y_MISC:Y_END, X_PANE:X_PANE + 128] = pane
    E[Y_MISC:Y_END, X_PANE:X_PANE + 128] = pane

    # --- bulbs + dark ---
    Yb, Xb = np.mgrid[0:64, 0:64]
    d = np.clip(np.hypot(Xb - 22, Yb - 22) / 44.0, 0, 1)[..., None]
    for i, c in enumerate(BULB_COLORS):
        c = np.array(c, np.float32)
        x = X_BULB + 64 * i
        A[Y_MISC:Y_MISC + 64, x:x + 64] = np.clip(c * (1.0 - 0.35 * d) + 0.35 * (1 - d) ** 3, 0, 1)
        E[Y_MISC:Y_MISC + 64, x:x + 64] = c
    A[Y_MISC:Y_MISC + 64, X_DARK:X_DARK + 64] = (0.05, 0.04, 0.04)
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
    img_c = make_image("T_SnowyHouse_BaseColor", base)
    img_e = make_image("T_SnowyHouse_Emissive", emis)
    name = "M_SnowyHouse_Atlas"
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


def uv_map(part, kind):
    """Writes UVs for a finished part (world space, before the cartoon taper)."""
    uvl = part.loops.layers.uv.verify()
    part.normal_update()

    def put(loop, u_px, y_px):
        loop[uvl].uv = (u_px / 1024.0, 1.0 - y_px / 1024.0)

    def band(y0, y1, t, pad=2.5):                 # t: 0 = bottom of band, 1 = top
        return y1 - pad - min(1.0, max(0.0, t)) * (y1 - y0 - 2 * pad)

    zs = [v.co.z for v in part.verts]
    z0, zh = min(zs), max(max(zs) - min(zs), 1e-4)
    off = UV_RNG.uniform(0, 1024)

    if kind == STONE:
        k = max(1, min(4, round(zh / 0.3)))       # number of masonry courses
        c0 = UV_RNG.randint(0, 4 - k) * 64
        hc = zh / k
        for f in part.faces:
            n = f.normal
            if abs(n.z) < 0.8:                    # walls: courses run horizontally
                for l in f.loops:
                    c = l.vert.co
                    d = c.x if abs(n.y) >= abs(n.x) else c.y + 7.0
                    put(l, d / hc * 64 + off, band(c0, c0 + k * 64, (c.z - z0) / zh, 1.0))
            else:                                 # tops: one course
                xs = [l.vert.co.x for l in f.loops]; ys = [l.vert.co.y for l in f.loops]
                ex, ey = max(xs) - min(xs), max(ys) - min(ys)
                for l in f.loops:
                    c = l.vert.co
                    du, dv, ext = (c.x, c.y - min(ys), ey) if ex >= ey else (c.y, c.x - min(xs), ex)
                    put(l, du / max(ext, 1e-4) * 60 + off, band(c0, c0 + 64, dv / max(ext, 1e-4)))

    elif kind == ARCH:                            # U follows the arch -> wedge stones
        rm, wd = (ARCH_RIN + ARCH_ROUT) / 2, ARCH_ROUT - ARCH_RIN
        ys = [v.co.y for v in part.verts]
        for f in part.faces:
            front = f.normal.y < -0.9
            for l in f.loops:
                c = l.vert.co
                if c.z <= ARCH_ZC:
                    s = c.z if c.x < 0 else ARCH_ZC + math.pi * rm + (ARCH_ZC - c.z)
                    rad = abs(c.x)
                else:
                    s = ARCH_ZC + rm * (math.pi - math.atan2(c.z - ARCH_ZC, c.x))
                    rad = math.hypot(c.x, c.z - ARCH_ZC)
                t = (rad - ARCH_RIN) / wd if front else (c.y - min(ys)) / (max(ys) - min(ys))
                put(l, s / wd * 64 + off, band(192, 256, t))

    elif kind == TIMBER:                          # grain runs along the longest edge
        for f in part.faces:
            e = max(f.edges, key=lambda ed: ed.calc_length())
            ud = (e.verts[1].co - e.verts[0].co).normalized()
            vd = f.normal.cross(ud)
            dv = [l.vert.co.dot(vd) for l in f.loops]
            lo, ext = min(dv), max(max(dv) - min(dv), 1e-4)
            y0, y1 = (Y_HL, Y_GRAIN) if ext < 0.09 else (Y_GRAIN, Y_SNOW)   # chamfer = highlight
            fo = UV_RNG.uniform(0, 1024)
            for l, d in zip(f.loops, dv):
                put(l, l.vert.co.dot(ud) / 4.0 * 1024 + fo, band(y0, y1, (d - lo) / ext))

    elif kind == PLASTER:
        zb = FH - 0.05
        for f in part.faces:
            n = f.normal
            for l in f.loops:
                c = l.vert.co
                d = c.x if abs(n.y) >= abs(n.x) else c.y + 5.0
                put(l, d / 6.8 * 1024, band(Y_PLASTER, Y_HL, (c.z - zb) / (RIDGE - zb)))

    elif kind == SNOW:                            # high = white, low = blue shadow
        for f in part.faces:
            n = f.normal
            for l in f.loops:
                c = l.vert.co
                d = c.x if abs(n.x) <= abs(n.y) else c.y
                put(l, d / 6.0 * 1024 + off, band(Y_SNOW, Y_MISC, (c.z - z0) / zh, 4.0))

    elif kind == DOOR:
        for f in part.faces:
            for l in f.loops:
                c = l.vert.co
                tu = (c.x + ARCH_RIN) / (2 * ARCH_RIN)
                tv = (c.z - 0.14) / (ARCH_ZC + ARCH_RIN - 0.14)
                put(l, X_DOOR + 3 + tu * 250, band(Y_MISC, Y_END, tv, 3.0))

    elif kind == GLOW:
        for f in part.faces:
            xs = [l.vert.co.x for l in f.loops]; ys = [l.vert.co.y for l in f.loops]
            fz = [l.vert.co.z for l in f.loops]
            hx = xs if max(xs) - min(xs) > max(ys) - min(ys) else ys
            for l, h, z in zip(f.loops, hx, fz):
                tu = (h - min(hx)) / (max(hx) - min(hx))
                put(l, X_PANE + 4 + tu * 120, band(Y_MISC, Y_END, (z - min(fz)) / (max(fz) - min(fz)), 4.0))

    elif kind >= BULB:
        cen = sum((v.co for v in part.verts), Vector()) / len(part.verts)
        x0 = X_BULB + 64 * (kind - BULB) + 32
        for f in part.faces:
            for l in f.loops:
                n = (l.vert.co - cen).normalized()
                put(l, x0 + n.x * 20, Y_MISC + 32 - n.z * 20)

    else:                                         # DARK
        for f in part.faces:
            for i, l in enumerate(f.loops):
                put(l, X_DARK + 24 + 16 * (i % 2), Y_MISC + 24 + 16 * (i // 2))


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


def box(size, loc, mat, rot=(0, 0, 0), bevel=0.0, bevel_axis=None,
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
    commit(p, mat, m, smooth)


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


# ----------------------------- BUILD PARTS ----------------------------------
def build_foundation():
    box((W + 0.4, D + 0.4, FH), (0, 0, FH / 2), STONE, bevel=0.10, drop=("-Z",))
    # door step
    box((1.5, 0.6, 0.14), (0, -(D / 2 + 0.5), 0.07), STONE, drop=("-Z", "+Y"))


def build_walls():
    z0 = FH - 0.05
    prof = [(-W / 2, z0), (W / 2, z0), (W / 2, WH), (0, RIDGE), (-W / 2, WH)]
    rings = [[Vector((x, y, z)) for x, z in prof] for y in (-D / 2, D / 2)]
    p = loft(rings)
    kill(p, lambda f: f.normal.z < -0.9 or f.normal.z > 0.3)   # bottom + under roof
    commit(p, PLASTER)


def build_timber():
    h = WH - FH + 0.1
    zc = FH + h / 2 - 0.05
    # 4 chunky corner posts
    for sx in (-1, 1):
        for sy in (-1, 1):
            box((0.30, 0.30, h), (sx * W / 2, sy * D / 2, zc), TIMBER,
                bevel=0.05, bevel_axis="Z", drop=("+Z", "-Z"))
    hide = ("+Y", "+X", "-X")
    # sill beams (front one is split by the door)
    for x in (-(W / 2 + 0.75) / 2, (W / 2 + 0.75) / 2):
        box((W / 2 - 0.75, 0.2, 0.22), (x, -0.07, FH + 0.1), TIMBER,
            drop=hide, parent=WALL_FRONT)
    box((W, 0.2, 0.22), (0, -0.07, FH + 0.1), TIMBER, drop=hide, parent=WALL_BACK)
    for wall in (WALL_RIGHT, WALL_LEFT):
        box((D, 0.2, 0.22), (0, -0.07, FH + 0.1), TIMBER, drop=hide, parent=wall)
        box((0.2, 0.14, h), (-0.85, -0.05, zc), TIMBER,
            drop=("+Y", "+Z", "-Z"), parent=wall)
    # big belt beams under the gables (ends stick out)
    for wall in (WALL_FRONT, WALL_BACK):
        box((W + 0.6, 0.26, 0.30), (0, -0.10, WH), TIMBER,
            bevel=0.05, bevel_axis="X", drop=("+Y",), drop_thr=0.5, parent=wall)
        # half-timber frame in the gable: 2 posts + 2 diagonal braces
        for s in (-1, 1):
            zt = roof_under(0.6) + 0.05
            zb = WH + 0.1
            box((0.2, 0.16, zt - zb), (s * 0.6, -0.05, (zt + zb) / 2), TIMBER,
                drop=("+Y", "+Z", "-Z"), parent=wall)
            x0, z0, x1, z1 = s * 1.75, WH + 0.1, s * 0.62, WH + 1.0
            ang = math.atan2(z1 - z0, x1 - x0)
            box((math.hypot(x1 - x0, z1 - z0), 0.14, 0.18),
                ((x0 + x1) / 2, -0.05, (z0 + z1) / 2), TIMBER,
                rot=(0, -ang, 0), drop=hide, parent=wall)
    # two posts on the back wall
    for x in (-0.7, 0.7):
        box((0.2, 0.14, h), (x, -0.05, zc), TIMBER,
            drop=("+Y", "+Z", "-Z"), parent=WALL_BACK)


def build_door():
    r_in, r_out, zc = ARCH_RIN, ARCH_ROUT, ARCH_ZC
    yf, yb, yd = -0.30, 0.02, -0.23      # arch front / back, door panel (wall space)
    # path of the arch: left leg -> half circle -> right leg
    pts = [(-1.0, 0.0, 0.0)]             # (cos, sin, z of centre)
    for i in range(7):
        a = math.pi - math.pi * i / 6
        pts.append((math.cos(a), math.sin(a), zc))
    pts.append((1.0, 0.0, 0.0))
    p = bmesh.new()
    rows = []
    for c, s, z in pts:
        vin, vout = Vector((c * r_in, 0, z + s * r_in)), Vector((c * r_out, 0, z + s * r_out))
        rows.append((vin, vout))
    for (i0, o0), (i1, o1) in zip(rows, rows[1:]):
        out_dir = ((o0 + o1) - (i0 + i1)).normalized()
        f, b = Vector((0, yf, 0)), Vector((0, yb, 0))
        poly(p, (i0 + f, o0 + f, o1 + f, i1 + f), Vector((0, -1, 0)))     # front
        poly(p, (o0 + f, o0 + b, o1 + b, o1 + f), out_dir)                # outer
        poly(p, (i0 + f, i0 + b, i1 + b, i1 + f), -out_dir)               # inner
    bmesh.ops.remove_doubles(p, verts=p.verts[:], dist=0.0005)
    commit(p, ARCH, WALL_FRONT)
    # door panel (one n-gon)
    p = bmesh.new()
    shape = [Vector((-r_in, yd, 0.14)), Vector((r_in, yd, 0.14))]
    for i in range(7):
        a = math.pi * i / 6
        shape.append(Vector((math.cos(a) * r_in, yd, zc + math.sin(a) * r_in)))
    poly(p, shape, Vector((0, -1, 0)))
    commit(p, DOOR, WALL_FRONT)
    # door knob
    box((0.09, 0.07, 0.09), (0.30, yd - 0.035, 0.95), TIMBER,
        drop=("+Y",), parent=WALL_FRONT)


def build_window(wall, x, z):
    m = wall @ Matrix.Translation((x, 0, z))
    box((0.72, 0.14, 0.86), (0, -0.07, 0), TIMBER, drop=("+Y",), parent=m)
    box((0.92, 0.26, 0.09), (0, -0.13, -0.47), STONE, drop=("+Y",), parent=m)
    box((0.86, 0.22, 0.07), (0, -0.14, -0.39), SNOW, drop=("+Y", "-Z"), parent=m)
    p = bmesh.new()                       # 4 glowing panes, dark cross stays visible
    for xa, xb in ((-0.28, -0.03), (0.03, 0.28)):
        for za, zb in ((-0.33, -0.03), (0.03, 0.35)):
            poly(p, [Vector((xa, -0.145, za)), Vector((xb, -0.145, za)),
                     Vector((xb, -0.145, zb)), Vector((xa, -0.145, zb))],
                 Vector((0, -1, 0)))
    commit(p, GLOW, m)


def build_roof(rng):
    # wooden roof = 2 slabs (tops are hidden under the snow -> deleted)
    for s in (-1, 1):
        prof = [(0, RIDGE), (s * EAVE_X, roof_under(EAVE_X)),
                (s * EAVE_X, roof_top(EAVE_X)), (0, RIDGE + ROOF_T)]
        p = loft([[Vector((x, y, z)) for x, z in prof] for y in (-ROOF_Y, ROOF_Y)])
        kill(p, lambda f: f.normal.z > 0.3 or abs(face_center(f).x) < 0.01)
        commit(p, TIMBER)

    # fat snow blanket: lumpy profile lofted along the ridge
    half = [(0.55, 0.50), (1.35, 0.44), (2.10, 0.40)]        # x, snow thickness
    right = [(x, roof_top(x) + t) for x, t in half]
    right += [(EAVE_X + 0.20, roof_top(EAVE_X) + 0.16),      # bulge over the eave
              (EAVE_X + 0.17, roof_under(EAVE_X) - 0.06)]    # droop
    inner = (EAVE_X - 0.02, roof_under(EAVE_X) + 0.03)
    base = [(0.0, RIDGE + ROOF_T + 0.40)] + right + [inner, (0.0, RIDGE + ROOF_T - 0.02),
            (-inner[0], inner[1])] + [(-x, z) for x, z in reversed(right)]
    n_outer = 1 + len(right)
    ys = [-ROOF_Y - 0.10, -ROOF_Y * 0.45, 0.0, ROOF_Y * 0.45, ROOF_Y + 0.10]
    rings = []
    for k, y in enumerate(ys):
        ring = []
        for i, (x, z) in enumerate(base):
            is_inner = n_outer <= i < n_outer + 3
            if not is_inner:
                z += rng.uniform(-0.05, 0.08) + (0.05 if 0 < k < len(ys) - 1 else 0.0)
            ring.append(Vector((x, y, z)))
        rings.append(ring)
    p = loft(rings)
    kill(p, lambda f: f.normal.z < -0.3 and abs(face_center(f).x) < EAVE_X - 0.15)
    commit(p, SNOW, smooth=True)


def build_chimney():
    cx, cy = 1.15, 0.70
    box((0.62, 0.62, 1.75), (cx, cy, 3.875), STONE,
        bevel=0.05, bevel_axis="Z", drop=("+Z", "-Z"))
    box((0.82, 0.82, 0.20), (cx, cy, 4.82), STONE, bevel=0.05, drop=("-Z",))
    box((0.74, 0.74, 0.10), (cx, cy, 4.96), SNOW, bevel=0.04, drop=("-Z",), smooth=True)
    p = bmesh.new()                       # dark flue opening
    h = 0.20
    poly(p, [Vector((cx - h, cy - h, 5.012)), Vector((cx + h, cy - h, 5.012)),
             Vector((cx + h, cy + h, 5.012)), Vector((cx - h, cy + h, 5.012))],
         Vector((0, 0, 1)))
    commit(p, DARK)


def build_lights():
    y = -ROOF_Y - 0.02
    for i, x in enumerate((-2.1, -1.4, -0.7, 0.0, 0.7, 1.4, 2.1)):
        p = bmesh.new()
        bmesh.ops.create_icosphere(p, subdivisions=1, radius=0.13)
        commit(p, BULB + i % 4,
               Matrix.Translation((x, y, roof_under(x) - 0.17)), smooth=True)


def build_snowdrifts():
    for (x, y), (sx, sy, sz) in (((-W / 2 - 0.15, -D / 2 - 0.2), (0.85, 0.60, 0.38)),
                                 ((W / 2 + 0.2, D / 2 - 0.3), (0.60, 0.95, 0.42)),
                                 ((W / 2 + 0.1, -D / 2 - 0.25), (0.55, 0.50, 0.28))):
        p = bmesh.new()
        bmesh.ops.create_icosphere(p, subdivisions=2, radius=1.0)
        kill(p, lambda f: face_center(f).z < -0.05)
        for v in p.verts:
            v.co.z = max(v.co.z, 0.0)
        commit(p, SNOW, Matrix.Translation((x, y, 0)) @ Matrix.Diagonal((sx, sy, sz, 1)),
               smooth=True)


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
    build_foundation()
    build_walls()
    build_timber()
    build_door()
    build_window(WALL_FRONT, 0.0, WH + 0.80)     # gable window
    build_window(WALL_RIGHT, 0.35, FH + 1.00)
    build_window(WALL_LEFT, -0.35, FH + 1.00)
    build_roof(rng)
    build_chimney()
    if ADD_LIGHTS:
        build_lights()
    if ADD_SNOWDRIFTS:
        build_snowdrifts()
    return finalize(col)


house = main()


# ----------------------------- QUICK EXPORT ---------------------------------
# Save the .blend first (files go next to it), then uncomment the last lines.
def export_asset(obj, fmt="FBX"):
    folder = bpy.path.abspath("//")
    for n in ("T_SnowyHouse_BaseColor", "T_SnowyHouse_Emissive"):   # textures as PNG
        img = bpy.data.images[n]
        img.filepath_raw = folder + n + ".png"
        img.file_format = 'PNG'
        img.save()
    for o in bpy.context.view_layer.objects:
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
