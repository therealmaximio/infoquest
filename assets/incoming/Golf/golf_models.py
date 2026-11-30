#!/usr/bin/env python3
"""
===============================================================================
  INFOQUEST HD  ·  K-GOLF-M  ("Мінігольф" & "Мармурова траса" 3D Asset Pack)
  Blender 4.5 LTS  |  Headless: blender -b --factory-startup -P golf_models.py
===============================================================================
  Set:       Golf  (Collection: COL_Golf)
  Material:  MAT_Golf_Atlas  (Base Color: T_Golf_BC, Emission: T_Golf_E)
  Atlas:     2048 x 2048 px (procedural numpy, zero external files/network)
  Tint Band: Horizontal neutral band V in [0.875, 1.000] (top 256 px of atlas)
  Axes:      Blender Z-up, facade -Y -> Game Y-up, facade -Z via iqa_export.py.
  Scale:     mg_golf.js CELL = 1.45m; mg_marble.js LENGTH = 1.65m, RADIUS = 0.25m.
  SEED:      20261201

  Objects (12 models x 3 explicit LODs = 36 SM_Golf_* meshes):
    1. SM_Golf_BitBall_LOD0/1/2          — Golf/Marble ball with Bit's glowing face (R=0.22m, centered)
    2. SM_Golf_AimArrow_LOD0/1/2         — Glowing golden direction pointer chevron
    3. SM_Golf_Putter_LOD0/1/2           — Movable golf putter club (origin at grip top)
    4. SM_Golf_HoleCup_LOD0/1/2          — Sunken minigolf hole cup + glowing goal ring
    5. SM_Golf_Flag_1_LOD0/1/2           — Striped flagpole + red pennant "1"
    6. SM_Golf_Flag_2_LOD0/1/2           — Striped flagpole + blue pennant "2"
    7. SM_Golf_Flag_3_LOD0/1/2           — Striped flagpole + gold pennant "3"
    8. SM_Golf_Wall_LOD0/1/2             — 1.45m timber & stone minigolf bumper wall
    9. SM_Golf_Windmill_LOD0/1/2         — Classic stylized minigolf windmill obstacle
   10. SM_Golf_Windmill_Blades_LOD0/1/2  — Movable 4-blade rotor (origin at hub, spin Y)
   11. SM_Golf_MarbleStart_LOD0/1/2      — Cyber marble track launch cradle
   12. SM_Golf_MarbleCup_LOD0/1/2        — Ornate golden marble track finish trophy cup
===============================================================================
"""

import math
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Euler

COLLECTION_NAME = "COL_Golf"
MAT_NAME = "MAT_Golf_Atlas"
TEX_BC_NAME = "T_Golf_BC"
TEX_E_NAME = "T_Golf_E"
ATLAS_SIZE = 2048
SEED = 20261201


def px_rect_uv(x0, y0, x1, y1, pad=6):
    s = float(ATLAS_SIZE)
    return ((x0 + pad) / s, 1.0 - (y1 - pad) / s, (x1 - pad) / s, 1.0 - (y0 + pad) / s)


# -------------------------- ATLAS LAYOUT (2048x2048) -------------------------
# Band 0 (y:   0..256): Neutral Tint Band V in [0.875, 1.000]
# Band 1 (y: 256..512): Bit-Face Visor (0..512) | Flag "1" (512..1024) | Flag "2" (1024..1536) | Flag "3" (1536..2048)
# Band 2 (y: 512..768): Golf Dimpled White (0..512) | Warm Wood Planks (512..1280) | Stone Brick (1280..2048)
# Band 3 (y: 768..1024): Swatch Row A (8 x 256px) — Solid Stylized Colors:
#   0: Dark Navy / Hole Interior (#16252B)   4: Windmill Red Roof (#E63946)
#   1: Cream White (#F8F9FA)                 5: Cyber Blue Grip (#216BDB)
#   2: Trophy Gold (#FCC21A)                 6: Fairway Green (#38A83D)
#   3: Chrome Alloy (#DCE4EE)                7: Red/White Bumper Trim
# Band 4 (y:1024..1280): Swatch Row B (8 x 256px) — Emissive & Accents:
#   0: Cyan Bit Glow (#38E8FF)               4: White Glow (#FFFFFF)
#   1: Gold Arrow Glow (#FFBE2E)             5: Checkered Trim (finish cup)
#   2: Emerald Goal Ring (#32F07C)           6: Wood Dark Beam (#5C3B1E)
#   3: Red Pennant Base (#E84C3D)            7: Windmill Sail Cream (#FFF6E0)

UV_TINT         = px_rect_uv(0,    0,    2048, 256,  pad=8)
UV_BIT_FACE     = px_rect_uv(8,    264,  504,  504,  pad=4)
UV_FLAG_1       = px_rect_uv(520,  264,  1016, 504,  pad=4)
UV_FLAG_2       = px_rect_uv(1032, 264,  1528, 504,  pad=4)
UV_FLAG_3       = px_rect_uv(1544, 264,  2040, 504,  pad=4)

UV_GOLF_DIMPLE  = px_rect_uv(8,    520,  504,  760,  pad=4)
UV_WOOD         = px_rect_uv(520,  520,  1272, 760,  pad=4)
UV_STONE        = px_rect_uv(1288, 520,  2040, 760,  pad=4)

# Row A
UV_DARK         = px_rect_uv(0,    768,  256,  1024, pad=12)
UV_WHITE        = px_rect_uv(256,  768,  512,  1024, pad=12)
UV_GOLD         = px_rect_uv(512,  768,  768,  1024, pad=12)
UV_ALLOY        = px_rect_uv(768,  768,  1024, 1024, pad=12)
UV_RED          = px_rect_uv(1024, 768,  1280, 1024, pad=12)
UV_BLUE         = px_rect_uv(1280, 768,  1536, 1024, pad=12)
UV_GREEN        = px_rect_uv(1536, 768,  1792, 1024, pad=12)
UV_BUMPER_RW    = px_rect_uv(1792, 768,  2048, 1024, pad=8)

# Row B
UV_E_CYAN       = px_rect_uv(0,    1024, 256,  1280, pad=12)
UV_E_GOLD       = px_rect_uv(256,  1024, 512,  1280, pad=12)
UV_E_EMERALD    = px_rect_uv(512,  1024, 768,  1280, pad=12)
UV_PENNANT_RED  = px_rect_uv(768,  1024, 1024, 1280, pad=12)
UV_E_WHITE      = px_rect_uv(1024, 1024, 1280, 1280, pad=12)
UV_CHECKER      = px_rect_uv(1280, 1024, 1536, 1280, pad=4)
UV_WOOD_DARK    = px_rect_uv(1536, 1024, 1792, 1280, pad=12)
UV_SAIL         = px_rect_uv(1792, 1024, 2048, 1280, pad=12)


def draw_digit(img, digit, fg_col):
    """Crisp thick cartoon 5x7 bitmap digit centered on a 256x512 flag tile."""
    patterns = {
        1: [
            "..11.",
            ".111.",
            "..11.",
            "..11.",
            "..11.",
            "..11.",
            ".1111",
        ],
        2: [
            ".111.",
            "1...1",
            "....1",
            "..11.",
            ".1...",
            "1....",
            "11111",
        ],
        3: [
            ".111.",
            "1...1",
            "....1",
            "..11.",
            "....1",
            "1...1",
            ".111.",
        ],
    }
    pat = patterns[digit]
    cell = 22
    oy = (256 - 7 * cell) // 2
    ox = (512 - 5 * cell) // 2 - 20
    for r, row in enumerate(pat):
        for c, ch in enumerate(row):
            if ch == "1":
                y0, y1 = oy + r * cell, oy + (r + 1) * cell
                x0, x1 = ox + c * cell, ox + (c + 1) * cell
                img[y0:y1, x0:x1] = fg_col


def paint_atlas(seed=SEED):
    rng = np.random.default_rng(seed)
    S = ATLAS_SIZE
    A = np.full((S, S, 3), 0.20, dtype=np.float32)
    E = np.zeros((S, S, 3), dtype=np.float32)
    c3 = lambda *rgb: np.array(rgb, dtype=np.float32)

    # ---- Band 0 (0..256): Neutral Tint Band ----
    yy0 = np.linspace(0.0, 1.0, 256, dtype=np.float32)[:, None, None]
    A[0:256, :] = np.clip(c3(0.95, 0.96, 0.98) * (1.05 - 0.18 * yy0), 0.0, 1.0)

    # ---- Band 1.0 (256..512, 0..512): Bit-Face Visor (cute glowing cyan eyes + happy smile!) ----
    bf = np.ones((256, 512, 3), dtype=np.float32) * c3(0.08, 0.12, 0.22)
    bf_e = np.zeros((256, 512, 3), dtype=np.float32)
    # Bezel border
    bf[:18, :] = bf[-18:, :] = bf[:, :22] = bf[:, -22:] = c3(0.24, 0.30, 0.42)
    # Two bright glowing cyan oval eyes
    by, bx = np.mgrid[0:256, 0:512]
    for ex in (168, 344):
        d = ((bx - ex) / 42.0) ** 2 + ((by - 108) / 48.0) ** 2
        eye = d < 1.0
        bf = np.where(eye[..., None], c3(0.32, 0.96, 0.88), bf)
        bf_e = np.where(eye[..., None], c3(0.28, 0.95, 0.85), bf_e)
        # Cute specular highlight dot
        hi = ((bx - (ex - 12)) / 12.0) ** 2 + ((by - 88) / 12.0) ** 2 < 1.0
        bf = np.where(hi[..., None], c3(0.96, 1.0, 1.0), bf)
        bf_e = np.where(hi[..., None], c3(0.95, 1.0, 1.0), bf_e)
    # Cute happy curved smile arc
    sm_r = np.hypot((bx - 256.0) / 1.35, (by - 142.0))
    smile = (sm_r > 48.0) & (sm_r < 64.0) & (by > 168)
    bf = np.where(smile[..., None], c3(0.32, 0.96, 0.88), bf)
    bf_e = np.where(smile[..., None], c3(0.28, 0.95, 0.85), bf_e)
    A[256:512, 0:512] = bf
    E[256:512, 0:512] = bf_e

    # ---- Band 1.1..1.3: Pennant Flags 1 (Red), 2 (Blue), 3 (Gold) ----
    flag_specs = [
        (1, 512,  c3(0.92, 0.25, 0.22), c3(0.99, 0.99, 0.99)),
        (2, 1024, c3(0.16, 0.50, 0.90), c3(0.99, 0.99, 0.99)),
        (3, 1536, c3(0.98, 0.72, 0.14), c3(0.16, 0.20, 0.28)),
    ]
    for dig, x0, bg_c, fg_c in flag_specs:
        fl = np.ones((256, 512, 3), dtype=np.float32) * bg_c
        fl *= (1.05 - 0.16 * np.linspace(0.0, 1.0, 256, dtype=np.float32)[:, None, None])
        # Crisp white/dark border stripe along top & bottom
        fl[0:16, :] = fl[240:256, :] = fg_c
        draw_digit(fl, dig, fg_c)
        A[256:512, x0:x0 + 512] = np.clip(fl, 0.0, 1.0)

    # ---- Band 2.0 (512..768, 0..512): Subtle Dimpled Golf Ball White ----
    gy, gx = np.mgrid[0:256, 0:512]
    dimp = np.sin(gx * math.pi / 24.0) ** 2 * np.sin(gy * math.pi / 24.0) ** 2
    gb = c3(0.96, 0.97, 0.94) * (0.93 + 0.08 * dimp[..., None])
    A[512:768, 0:512] = np.clip(gb, 0.0, 1.0)

    # ---- Band 2.1 (512..768, 512..1280): Warm Minigolf Timber Wood Planks ----
    wy, wx = np.mgrid[0:256, 0:768]
    grain = np.sin(wx * 0.05 + np.sin(wy * 0.09) * 2.0) * 0.04
    wood = c3(0.66, 0.44, 0.24) * (1.0 + grain[..., None]) * (1.05 - 0.16 * (wy / 256.0))[..., None]
    for py in (64, 128, 192):
        wood[py - 3:py + 3, :] *= 0.64
    A[512:768, 512:1280] = np.clip(wood, 0.0, 1.0)

    # ---- Band 2.2 (512..768, 1280..2048): Cozy Stylized Stone Blocks (Windmill / Wall) ----
    sy, sx = np.mgrid[0:256, 0:768]
    row = sy // 64
    col_off = (row % 2) * 64
    mortar = ((sy % 64) < 5) | (((sx + col_off) % 128) < 5)
    stone_v = 0.88 + 0.12 * (((row * 7 + (sx + col_off) // 128 * 13) % 5) / 4.0)
    st = c3(0.84, 0.82, 0.76) * stone_v[..., None]
    st = np.where(mortar[..., None], c3(0.56, 0.54, 0.50), st)
    A[512:768, 1280:2048] = np.clip(st, 0.0, 1.0)

    # ---- Row A (768..1024): Solid Stylized Colors ----
    yy = np.linspace(0.0, 1.0, 256, dtype=np.float32)[:, None, None]
    row_a = [
        (0.10, 0.18, 0.20),  # Dark hole/navy
        (0.95, 0.96, 0.97),  # Cream white
        (0.99, 0.77, 0.14),  # Trophy gold
        (0.84, 0.88, 0.93),  # Chrome alloy
        (0.90, 0.23, 0.25),  # Windmill red roof
        (0.15, 0.45, 0.88),  # Cyber blue grip
        (0.24, 0.72, 0.30),  # Fairway green
    ]
    for idx, rgb in enumerate(row_a):
        x0, x1 = idx * 256, (idx + 1) * 256
        shine = 0.09 * np.exp(-((yy - 0.24) / 0.12) ** 2)
        A[768:1024, x0:x1] = np.clip(c3(*rgb) * (1.05 - 0.20 * yy) + shine, 0.0, 1.0)
    # 7: Red/White Bumper Trim
    py, px = np.mgrid[0:256, 0:256]
    rw = np.where((((px + py) // 48) % 2 == 0)[..., None], c3(0.92, 0.22, 0.20), c3(0.96, 0.97, 0.98))
    A[768:1024, 1792:2048] = rw

    # ---- Row B (1024..1280): Emissive & Special ----
    em_list = [
        (0, c3(0.22, 0.92, 1.00)),  # Cyan
        (1, c3(1.00, 0.78, 0.18)),  # Gold arrow
        (2, c3(0.20, 0.94, 0.50)),  # Emerald goal
    ]
    for idx, col in em_list:
        x0, x1 = idx * 256, (idx + 1) * 256
        A[1024:1280, x0:x1] = col
        E[1024:1280, x0:x1] = col * 0.95
    # 3: Red pennant solid
    A[1024:1280, 768:1024] = np.clip(c3(0.92, 0.26, 0.22) * (1.05 - 0.18 * yy), 0.0, 1.0)
    # 4: White glow
    A[1024:1280, 1024:1280] = c3(0.98, 0.99, 1.00)
    E[1024:1280, 1024:1280] = c3(0.92, 0.96, 1.00)
    # 5: Checkered finish rim
    cy, cx = np.mgrid[0:256, 0:256]
    chk = (((cy // 32) + (cx // 32)) % 2 == 0)[..., None]
    A[1024:1280, 1280:1536] = np.where(chk, c3(0.97, 0.97, 0.98), c3(0.12, 0.14, 0.18))
    # 6: Dark wood beam
    A[1024:1280, 1536:1792] = np.clip(c3(0.36, 0.22, 0.12) * (1.04 - 0.18 * yy), 0.0, 1.0)
    # 7: Windmill sail cream + frame grid
    sy, sx = np.mgrid[0:256, 0:256]
    sgrid = ((sy % 64) < 6) | ((sx % 64) < 6)
    sail = np.where(sgrid[..., None], c3(0.54, 0.34, 0.18), c3(0.99, 0.95, 0.84))
    A[1024:1280, 1792:2048] = sail

    return A, E


def make_material(mat_name=MAT_NAME, bc_name=TEX_BC_NAME, e_name=TEX_E_NAME):
    A, E = paint_atlas(SEED)
    S = ATLAS_SIZE

    def make_img(name, arr):
        if name in bpy.data.images:
            bpy.data.images.remove(bpy.data.images[name])
        img = bpy.data.images.new(name, width=S, height=S, alpha=False, float_buffer=False)
        rgba = np.ones((S, S, 4), dtype=np.float32)
        rgba[:, :, :3] = np.flipud(arr)
        img.pixels.foreach_set(rgba.ravel())
        img.pack()
        img.colorspace_settings.name = 'sRGB'
        return img

    img_bc = make_img(bc_name, A)
    img_e = make_img(e_name, E)

    if mat_name in bpy.data.materials:
        bpy.data.materials.remove(bpy.data.materials[mat_name])
    mat = bpy.data.materials.new(mat_name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.38
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.40

    t_bc = nt.nodes.new("ShaderNodeTexImage")
    t_bc.image = img_bc
    t_bc.extension = 'REPEAT'

    t_e = nt.nodes.new("ShaderNodeTexImage")
    t_e.image = img_e
    t_e.extension = 'REPEAT'

    nt.links.new(t_bc.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(t_e.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 2.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


# -------------------------- BEVEL-SAFE MESH BUILDER --------------------------
def assign_box_uv(bm, faces, uv_rect, front_planar=False):
    uv_layer = bm.loops.layers.uv.verify()
    u0, v0, u1, v1 = uv_rect
    du, dv = u1 - u0, v1 - v0
    if not faces:
        return
    pts = [v.co for f in faces for v in f.verts]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    sz = Vector((max(hi.x - lo.x, 1e-4), max(hi.y - lo.y, 1e-4), max(hi.z - lo.z, 1e-4)))
    for f in faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for lp in f.loops:
            p = lp.vert.co
            if front_planar:
                tu = (p.x - lo.x) / sz.x
                tv = (p.z - lo.z) / sz.z
            elif az >= ax and az >= ay:
                tu, tv = (p.x - lo.x) / sz.x, (p.y - lo.y) / sz.y
            elif ax >= ay:
                tu, tv = (p.y - lo.y) / sz.y, (p.z - lo.z) / sz.z
            else:
                tu, tv = (p.x - lo.x) / sz.x, (p.z - lo.z) / sz.z
            lp[uv_layer].uv = (u0 + tu * du, v0 + tv * dv)


class MeshBuilder:
    def __init__(self):
        self.bm = bmesh.new()
        self.bm.loops.layers.uv.verify()

    def _snap(self):
        return set(self.bm.faces), set(self.bm.verts)

    def _diff(self, pf, pv):
        return [f for f in self.bm.faces if f not in pf], [v for v in self.bm.verts if v not in pv]

    def box(self, center, size, uv_rect, bevel=0.0, segs=1, rot=(0.0, 0.0, 0.0), smooth=False, front_planar=False):
        bm = self.bm
        pf, pv = self._snap()
        verts = bmesh.ops.create_cube(bm, size=1.0)["verts"]
        bmesh.ops.scale(bm, vec=Vector(size), verts=verts)
        if bevel > 0.0 and segs > 0:
            edges = list({e for v in verts for e in v.link_edges})
            bmesh.ops.bevel(bm, geom=edges, offset=bevel, offset_type='OFFSET',
                            segments=segs, profile=0.5, affect='EDGES', clamp_overlap=True)
        faces, fverts = self._diff(pf, pv)
        if any(abs(a) > 1e-6 for a in rot):
            bmesh.ops.transform(bm, matrix=Euler(rot, 'XYZ').to_matrix().to_4x4(), verts=fverts)
        bmesh.ops.translate(bm, vec=Vector(center), verts=fverts)
        bm.normal_update()
        assign_box_uv(bm, faces, uv_rect, front_planar=front_planar)
        for f in faces:
            f.smooth = smooth
        return faces

    def tapered_box(self, center, size_bot, size_top, height, uv_rect, bevel=0.0, segs=1, rot=(0.0, 0.0, 0.0), shift_top=(0.0, 0.0), smooth=False):
        bm = self.bm
        pf, pv = self._snap()
        hx0, hy0 = size_bot[0] * 0.5, size_bot[1] * 0.5
        hx1, hy1 = size_top[0] * 0.5, size_top[1] * 0.5
        sx, sy = shift_top
        hz = height * 0.5
        pts = [
            (-hx0, -hy0, -hz), (hx0, -hy0, -hz), (hx0, hy0, -hz), (-hx0, hy0, -hz),
            (-hx1 + sx, -hy1 + sy, hz), (hx1 + sx, -hy1 + sy, hz),
            (hx1 + sx, hy1 + sy, hz), (-hx1 + sx, hy1 + sy, hz),
        ]
        vs = [bm.verts.new(p) for p in pts]
        for q in [
            (vs[0], vs[3], vs[2], vs[1]), (vs[4], vs[5], vs[6], vs[7]),
            (vs[0], vs[1], vs[5], vs[4]), (vs[1], vs[2], vs[6], vs[5]),
            (vs[2], vs[3], vs[7], vs[6]), (vs[3], vs[0], vs[4], vs[7]),
        ]:
            bm.faces.new(q)
        if bevel > 0.0 and segs > 0:
            edges = list({e for v in vs for e in v.link_edges})
            bmesh.ops.bevel(bm, geom=edges, offset=bevel, offset_type='OFFSET',
                            segments=segs, profile=0.5, affect='EDGES', clamp_overlap=True)
        faces, fverts = self._diff(pf, pv)
        if any(abs(a) > 1e-6 for a in rot):
            bmesh.ops.transform(bm, matrix=Euler(rot, 'XYZ').to_matrix().to_4x4(), verts=fverts)
        bmesh.ops.translate(bm, vec=Vector(center), verts=fverts)
        bm.normal_update()
        assign_box_uv(bm, faces, uv_rect)
        for f in faces:
            f.smooth = smooth
        return faces

    def cylinder(self, center, r1, r2, depth, segs, uv_rect, rot=(0.0, 0.0, 0.0), bevel=0.0, bsegs=1, smooth=True):
        bm = self.bm
        pf, pv = self._snap()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth)
        faces, fverts = self._diff(pf, pv)
        if bevel > 0.0 and bsegs > 0:
            cap_edges = [e for f in faces if len(f.verts) > 4 for e in f.edges]
            if cap_edges:
                bmesh.ops.bevel(bm, geom=list(set(cap_edges)), offset=bevel, offset_type='OFFSET',
                                segments=bsegs, profile=0.5, affect='EDGES', clamp_overlap=True)
            faces, fverts = self._diff(pf, pv)
        if any(abs(a) > 1e-6 for a in rot):
            bmesh.ops.transform(bm, matrix=Euler(rot, 'XYZ').to_matrix().to_4x4(), verts=fverts)
        bmesh.ops.translate(bm, vec=Vector(center), verts=fverts)
        bm.normal_update()
        assign_box_uv(bm, faces, uv_rect)
        for f in faces:
            f.smooth = smooth
        return faces

    def sphere(self, center, radii, u_segs, v_segs, uv_rect, rot=(0.0, 0.0, 0.0), smooth=True, front_planar=False):
        bm = self.bm
        pf, pv = self._snap()
        verts = bmesh.ops.create_uvsphere(bm, u_segments=u_segs, v_segments=v_segs, radius=1.0)["verts"]
        bmesh.ops.scale(bm, vec=Vector(radii), verts=verts)
        if any(abs(a) > 1e-6 for a in rot):
            bmesh.ops.transform(bm, matrix=Euler(rot, 'XYZ').to_matrix().to_4x4(), verts=verts)
        bmesh.ops.translate(bm, vec=Vector(center), verts=verts)
        faces, _ = self._diff(pf, pv)
        bm.normal_update()
        assign_box_uv(bm, faces, uv_rect, front_planar=front_planar)
        for f in faces:
            f.smooth = smooth
        return faces

    def torus(self, center, major_r, minor_r, maj_segs, min_segs, uv_rect, rot=(0.0, 0.0, 0.0), smooth=True):
        bm = self.bm
        pf, pv = self._snap()
        rings = []
        for i in range(maj_segs):
            a = 2.0 * math.pi * i / maj_segs
            ca, sa = math.cos(a), math.sin(a)
            ring = []
            for j in range(min_segs):
                b = 2.0 * math.pi * j / min_segs
                r = major_r + minor_r * math.cos(b)
                ring.append(bm.verts.new((r * ca, r * sa, minor_r * math.sin(b))))
            rings.append(ring)
        for i in range(maj_segs):
            r0, r1 = rings[i], rings[(i + 1) % maj_segs]
            for j in range(min_segs):
                jn = (j + 1) % min_segs
                bm.faces.new((r0[j], r1[j], r1[jn], r0[jn]))
        faces, fverts = self._diff(pf, pv)
        if any(abs(a) > 1e-6 for a in rot):
            bmesh.ops.transform(bm, matrix=Euler(rot, 'XYZ').to_matrix().to_4x4(), verts=fverts)
        bmesh.ops.translate(bm, vec=Vector(center), verts=fverts)
        bm.normal_update()
        assign_box_uv(bm, faces, uv_rect)
        for f in faces:
            f.smooth = smooth
        return faces

    def finalize(self, name, mat, col, loc, ground_zero=True):
        bm = self.bm
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if ground_zero and len(bm.verts) > 0:
            min_z = min(v.co.z for v in bm.verts)
            if abs(min_z) > 1e-5:
                bmesh.ops.translate(bm, vec=Vector((0.0, 0.0, -min_z)), verts=bm.verts)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(mat)
        me.update()
        obj = bpy.data.objects.new(name, me)
        obj.location = Vector(loc)
        col.objects.link(obj)
        return obj


# ======================== 1. BIT-FACE GOLF / MARBLE BALL =====================
def build_bit_ball(lod, mat, col, loc):
    """Rolling golf & marble ball with Bit's glowing cyan TV face & mini ear-caps (R=0.22m, origin at center)."""
    mb = MeshBuilder()
    u_s = 22 if lod == 0 else (14 if lod == 1 else 8)
    v_s = 14 if lod == 0 else (10 if lod == 1 else 6)
    sm = lod < 2

    # Main white dimpled golf ball sphere centered at (0, 0, 0)
    mb.sphere((0, 0, 0), (0.22, 0.22, 0.22), u_s, v_s, UV_GOLF_DIMPLE, smooth=sm)
    # Curved Bit TV-screen face visor proudly embedded on front (-Y)
    mb.box((0, -0.195, 0.01), (0.24, 0.06, 0.14), UV_BIT_FACE, bevel=0.014 if lod == 0 else 0.0, segs=1, front_planar=True)
    # Cute mini blue Bit ear-pads on left/right sides + glowing cyan equator accent
    for sx in (-1, 1):
        mb.cylinder((sx * 0.21, 0.0, 0.0), 0.055, 0.045, 0.04, max(8, u_s // 2), UV_BLUE, rot=(0, math.pi / 2, 0), smooth=sm)

    return mb.finalize(f"SM_Golf_BitBall_LOD{lod}", mat, col, loc, ground_zero=False)


# ======================== 2. AIM DIRECTION ARROW =============================
def build_aim_arrow(lod, mat, col, loc):
    """Glowing golden-orange aim chevron arrow pointing toward -Y (forward)."""
    mb = MeshBuilder()
    b0 = 0.012 if lod == 0 else 0.0
    # Shaft + pointed arrowhead along -Y
    mb.box((0, 0.06, 0.05), (0.11, 0.22, 0.07), UV_E_GOLD, bevel=b0, segs=1)
    mb.tapered_box((0, -0.14, 0.05), (0.28, 0.07), (0.04, 0.05), 0.24, UV_E_GOLD, bevel=b0, segs=1, rot=(math.pi / 2, 0, 0))
    return mb.finalize(f"SM_Golf_AimArrow_LOD{lod}", mat, col, loc, ground_zero=True)


# ======================== 3. GOLF PUTTER CLUB ================================
def build_putter(lod, mat, col, loc):
    """Stylized cyber golf putter (1.02m tall, origin at grip top (0,0,0) for Bit's hand swing around X)."""
    mb = MeshBuilder()
    cs = 12 if lod == 0 else (8 if lod == 1 else 6)
    b0 = 0.012 if lod == 0 else 0.0
    sm = lod < 2

    # Soft cyber-blue rubber grip handle (Z: -0.26 .. +0.02)
    mb.cylinder((0, 0, -0.12), 0.030, 0.034, 0.28, cs, UV_BLUE, smooth=sm)
    mb.sphere((0, 0, 0.02), (0.036, 0.036, 0.026), max(8, cs), 5, UV_GOLD, smooth=sm)
    # Sleek chrome shaft (Z: -0.92 .. -0.26)
    mb.cylinder((0, 0, -0.59), 0.017, 0.022, 0.66, max(6, cs // 2), UV_ALLOY, smooth=sm)
    # Chunky stylized toy putter head at bottom (Z: -1.00 .. -0.90) with glowing cyan sweet-spot bar!
    mb.tapered_box((0.08, 0, -0.96), (0.26, 0.11), (0.22, 0.09), 0.10, UV_DARK, bevel=b0, segs=1, smooth=sm)
    mb.box((0.08, -0.056, -0.96), (0.18, 0.02, 0.055), UV_E_CYAN)
    mb.box((0.08,  0.056, -0.96), (0.18, 0.02, 0.055), UV_GOLD)

    return mb.finalize(f"SM_Golf_Putter_LOD{lod}", mat, col, loc, ground_zero=False)


# ======================== 4. HOLE CUP ========================================
def build_hole_cup(lod, mat, col, loc):
    """Minigolf sunken goal cup (Ø 0.80m x 0.09m, minZ=0) with glowing emerald goal ring."""
    mb = MeshBuilder()
    cs = 24 if lod == 0 else (14 if lod == 1 else 8)
    sm = lod < 2

    # Dark inner hole base disc
    mb.cylinder((0, 0, 0.025), 0.38, 0.38, 0.05, cs, UV_DARK, smooth=sm)
    # Crisp white plastic cup collar + glowing emerald goal rim
    mb.torus((0, 0, 0.045), 0.37, 0.042, cs, 8 if lod == 0 else 4, UV_WHITE, smooth=sm)
    mb.torus((0, 0, 0.055), 0.41, 0.024, cs, 8 if lod == 0 else 4, UV_E_EMERALD, smooth=sm)

    return mb.finalize(f"SM_Golf_HoleCup_LOD{lod}", mat, col, loc, ground_zero=True)


# ======================== 5-7. HOLE FLAGS (1, 2, 3) ==========================
def build_flag(num, lod, mat, col, loc):
    """Numbered minigolf hole flag (1.42m tall, minZ=0) with crisp digit 1 / 2 / 3 on pennant."""
    mb = MeshBuilder()
    cs = 12 if lod == 0 else (8 if lod == 1 else 6)
    b0 = 0.010 if lod == 0 else 0.0
    sm = lod < 2

    flag_uv = {1: UV_FLAG_1, 2: UV_FLAG_2, 3: UV_FLAG_3}[num]

    # Small weighted collar at base (Z: 0.0 .. 0.07)
    mb.cylinder((0, 0, 0.035), 0.11, 0.07, 0.07, cs, UV_DARK, smooth=sm)
    # Tall crisp white/gold flagpole (Z: 0.06 .. 1.38)
    mb.cylinder((0, 0, 0.72), 0.034, 0.028, 1.32, max(6, cs // 2), UV_WHITE, smooth=sm)
    # Golden ball finial at top
    mb.sphere((0, 0, 1.40), (0.065, 0.065, 0.065), max(8, cs), 6, UV_GOLD, smooth=sm)
    # Waving numbered pennant extending along +X (visible from both -Y and +Y!)
    mb.box((0.32, 0.0, 1.15), (0.58, 0.045, 0.36), flag_uv, bevel=b0, segs=1, front_planar=True)
    # Two gold attachment rings around flagpole
    if lod <= 1:
        for rz in (1.02, 1.28):
            mb.torus((0, 0, rz), 0.042, 0.012, max(8, cs), 4, UV_GOLD, smooth=sm)

    return mb.finalize(f"SM_Golf_Flag_{num}_LOD{lod}", mat, col, loc, ground_zero=True)


# ======================== 8. MINIGOLF BUMPER WALL ============================
def build_wall(lod, mat, col, loc):
    """1.45m x 1.45m x 0.68m stylized timber & stone minigolf wall block matching CELL=1.45m."""
    mb = MeshBuilder()
    b0 = 0.032 if lod == 0 else (0.018 if lod == 1 else 0.0)
    bs = 2 if lod == 0 else (1 if lod == 1 else 0)
    sm = lod < 2

    # Stone foundation skirt (Z: 0.0 .. 0.24)
    mb.tapered_box((0, 0, 0.12), (1.44, 1.44), (1.38, 1.38), 0.24, UV_STONE, bevel=b0 * 0.7, segs=bs)
    # Warm timber bumper body (Z: 0.24 .. 0.60)
    mb.box((0, 0, 0.42), (1.32, 1.32, 0.36), UV_WOOD, bevel=b0, segs=bs, smooth=sm)
    # Top red/white racing-bumper cap rail (Z: 0.58 .. 0.68)
    mb.tapered_box((0, 0, 0.63), (1.38, 1.38), (1.28, 1.28), 0.10, UV_BUMPER_RW, bevel=b0 * 0.5, segs=bs)
    # Corner dark wood posts
    if lod <= 1:
        for sx in (-1, 1):
            for sy in (-1, 1):
                mb.box((sx * 0.62, sy * 0.62, 0.36), (0.18, 0.18, 0.64), UV_WOOD_DARK, bevel=b0 * 0.3, segs=1)

    return mb.finalize(f"SM_Golf_Wall_LOD{lod}", mat, col, loc, ground_zero=True)


# ======================== 9-10. MINIGOLF WINDMILL + BLADES ===================
def build_windmill(lod, mat, col, loc):
    """Iconic stylized minigolf windmill obstacle with ball tunnel underneath (1.42x1.42x2.28m, minZ=0)."""
    mb = MeshBuilder()
    b0 = 0.030 if lod == 0 else (0.016 if lod == 1 else 0.0)
    bs = 2 if lod == 0 else (1 if lod == 1 else 0)
    cs = 14 if lod == 0 else (10 if lod == 1 else 6)
    sm = lod < 2

    # Twin side stone piers leaving a clear 0.56m-wide ball tunnel in the center (Z: 0.0 .. 0.66)
    for sx in (-1, 1):
        mb.box((sx * 0.48, 0, 0.33), (0.42, 1.24, 0.66), UV_STONE, bevel=b0 * 0.6, segs=bs)
    # Tunnel arch lintel + glowing emerald target rim around tunnel entrance
    mb.box((0, 0, 0.74), (1.38, 1.26, 0.22), UV_WOOD_DARK, bevel=b0 * 0.5, segs=bs)
    mb.box((0, -0.64, 0.66), (0.64, 0.04, 0.08), UV_E_EMERALD)

    # Tapered stone windmill tower upper body (Z: 0.84 .. 1.80)
    mb.tapered_box((0, 0, 1.32), (1.24, 1.16), (0.90, 0.86), 0.96, UV_STONE, bevel=b0, segs=bs, smooth=sm)
    # Cozy glowing warm window on side + rotor hub axle collar on front (-Y)
    mb.cylinder((0, -0.54, 1.50), 0.14, 0.12, 0.22, max(8, cs), UV_WOOD_DARK, rot=(math.pi / 2, 0, 0), smooth=sm)
    mb.sphere((0, -0.66, 1.50), (0.11, 0.08, 0.11), max(8, cs // 2), 6, UV_GOLD, smooth=sm)
    # Bright red conical/pyramidal windmill roof cap (Z: 1.80 .. 2.28)
    mb.cylinder((0, 0, 2.04), 0.74, 0.06, 0.50, 8, UV_RED, bevel=b0 * 0.4, bsegs=1, smooth=False)
    mb.sphere((0, 0, 2.30), (0.09, 0.09, 0.09), max(8, cs // 2), 5, UV_GOLD, smooth=sm)

    return mb.finalize(f"SM_Golf_Windmill_LOD{lod}", mat, col, loc, ground_zero=True)


def build_windmill_blades(lod, mat, col, loc):
    """Movable 4-blade windmill rotor (origin at hub (0,0,0), spin around Y axis; mount at (0, -0.66, 1.50))."""
    mb = MeshBuilder()
    b0 = 0.012 if lod == 0 else 0.0
    # Center axle cap
    mb.cylinder((0, 0, 0), 0.11, 0.11, 0.12, 10 if lod < 2 else 6, UV_GOLD, rot=(math.pi / 2, 0, 0), smooth=lod < 2)
    # 4 timber spars + cream framed windmill sails
    for i in range(4):
        a = i * math.pi * 0.5 + math.pi * 0.25
        ca, sa = math.cos(a), math.sin(a)
        # Main timber spar
        mb.box((ca * 0.54, 0.0, sa * 0.54), (1.02, 0.06, 0.075), UV_WOOD_DARK, bevel=b0, segs=1, rot=(0, -a, 0))
        # Cream gridded sail panel offset cleanly from hub
        px, pz = ca * 0.62 - sa * 0.14, sa * 0.62 + ca * 0.14
        mb.box((px, -0.02, pz), (0.72, 0.035, 0.24), UV_SAIL, bevel=b0 * 0.5, segs=1, rot=(0, -a, 0))
    return mb.finalize(f"SM_Golf_Windmill_Blades_LOD{lod}", mat, col, loc, ground_zero=False)


# ======================== 11. MARBLE TRACK START CRADLE ======================
def build_marble_start(lod, mat, col, loc):
    """Cyber-tech marble launch cradle (1.04x1.08x0.36m, minZ=0) matching mg_marble.js."""
    mb = MeshBuilder()
    b0 = 0.024 if lod == 0 else (0.014 if lod == 1 else 0.0)
    bs = 2 if lod == 0 else (1 if lod == 1 else 0)
    sm = lod < 2

    # Heavy beveled navy launcher deck
    mb.tapered_box((0, 0, 0.12), (1.04, 1.08), (0.94, 0.98), 0.24, UV_DARK, bevel=b0, segs=bs, smooth=sm)
    # Twin side guide rails with glowing cyan launch strips
    for sy in (-1, 1):
        mb.box((0, sy * 0.44, 0.28), (0.92, 0.14, 0.16), UV_BLUE, bevel=b0 * 0.5, segs=bs)
        mb.box((0, sy * 0.44, 0.37), (0.78, 0.06, 0.03), UV_E_CYAN)
    # Rear launch bumper stopper
    mb.box((-0.44, 0, 0.28), (0.14, 0.78, 0.18), UV_GOLD, bevel=b0 * 0.4, segs=1)

    return mb.finalize(f"SM_Golf_MarbleStart_LOD{lod}", mat, col, loc, ground_zero=True)


# ======================== 12. MARBLE TRACK FINISH CUP ========================
def build_marble_cup(lod, mat, col, loc):
    """Ornate golden trophy bowl for marble track finish (Ø 1.18m x 0.52m, minZ=0)."""
    mb = MeshBuilder()
    cs = 20 if lod == 0 else (12 if lod == 1 else 8)
    sm = lod < 2

    # Pedestal base + checkered finish band
    mb.cylinder((0, 0, 0.08), 0.46, 0.36, 0.16, cs, UV_DARK, smooth=sm)
    mb.cylinder((0, 0, 0.22), 0.42, 0.54, 0.16, cs, UV_CHECKER, smooth=sm)
    # Golden trophy cup funnel walls + inner target floor
    mb.cylinder((0, 0, 0.34), 0.54, 0.58, 0.12, cs, UV_GOLD, smooth=sm)
    mb.cylinder((0, 0, 0.37), 0.44, 0.44, 0.07, cs, UV_DARK, smooth=sm)
    # Chunky glowing gold & emerald rim rings!
    mb.torus((0, 0, 0.44), 0.54, 0.068, cs, 8 if lod == 0 else 4, UV_GOLD, smooth=sm)
    mb.torus((0, 0, 0.47), 0.47, 0.028, cs, 8 if lod == 0 else 4, UV_E_EMERALD, smooth=sm)

    return mb.finalize(f"SM_Golf_MarbleCup_LOD{lod}", mat, col, loc, ground_zero=True)


# ============================= SCENE ASSEMBLY ================================
BUILDERS = [
    ("BitBall",         build_bit_ball,                 0.0),
    ("AimArrow",        build_aim_arrow,                1.4),
    ("Putter",          build_putter,                   2.8),
    ("HoleCup",         build_hole_cup,                 4.4),
    ("Flag_1",          lambda l, m, c, p: build_flag(1, l, m, c, p), 6.2),
    ("Flag_2",          lambda l, m, c, p: build_flag(2, l, m, c, p), 7.8),
    ("Flag_3",          lambda l, m, c, p: build_flag(3, l, m, c, p), 9.4),
    ("Wall",            build_wall,                     11.6),
    ("Windmill",        build_windmill,                 14.2),
    ("Windmill_Blades", build_windmill_blades,          16.8),
    ("MarbleStart",     build_marble_start,             19.2),
    ("MarbleCup",       build_marble_cup,               21.6),
]


def build_all():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for me in list(bpy.data.meshes):
        if me.users == 0:
            bpy.data.meshes.remove(me)

    col = bpy.data.collections.get(COLLECTION_NAME) or bpy.data.collections.new(COLLECTION_NAME)
    if col.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(col)

    mat = make_material()
    created = {}
    for name, fn, x_off in BUILDERS:
        created[name] = []
        for lod in (0, 1, 2):
            obj = fn(lod, mat, col, (x_off, lod * 3.0, 0.0))
            created[name].append(obj)
    return created, mat


if __name__ == "__main__":
    build_all()
    print(f"K-GOLF-M built {len(BUILDERS) * 3} SM_Golf_* objects.")
