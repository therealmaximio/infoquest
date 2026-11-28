#!/usr/bin/env python3
"""
===============================================================================
  INFOQUEST HD  ·  K-TD-M  ("Захисти сервер 3D" — Tower Defense 3D Asset Pack)
  Blender 4.5 LTS  |  Headless: blender -b --factory-startup -P td_models.py
===============================================================================
  Set:       TD  (Collection: COL_TD)
  Material:  MAT_TD_Atlas  (Base Color: T_TD_BC, Emission: T_TD_E)
  Atlas:     2048 x 2048 px (procedural numpy, zero external files/network)
  Tint Band: Horizontal neutral band V in [0.875, 1.000] (top 256 px of atlas)
  Axes:      Blender Z-up, facade -Y -> Game Y-up, facade -Z via iqa_export.py.
  Scale:     Designed for mg_td.js CELL = 1.35m (12x8 grid).
  SEED:      20261130

  Objects (20 models x 3 explicit LODs = 60 SM_TD_* meshes):
    Core & Pad:
      1. SM_TD_ServerCore_LOD0/1/2    — School Server Rack + glowing shield halo
      2. SM_TD_Pad_LOD0/1/2           — High-tech tower foundation pad
    3 Antivirus Towers x 3 Levels:
      3-5.  SM_TD_Firewall_L1/L2/L3   — Orange shield emitter bastion (slow)
      6-8.  SM_TD_Scanner_L1/L2/L3    — Cyan cyber radar & laser spire (fast)
      9-11. SM_TD_Patch_L1/L2/L3      — Purple/green update-rocket battery (AoE)
    4 Virus Enemies (kind 0..3) + 5 Movable Parts:
      12-13. SM_TD_VirusGlitch + SM_TD_VirusGlitch_Legs       (kind 0: pixel bug)
      14-16. SM_TD_VirusSpam   + SM_TD_VirusSpam_WingL/WingR  (kind 1: spam mail)
      17-18. SM_TD_VirusTrojan + SM_TD_VirusTrojan_Wheel      (kind 2: mini trojan)
      19-20. SM_TD_VirusX      + SM_TD_VirusX_Ring            (kind 3: crystal boss)
===============================================================================
"""

import math
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Euler

COLLECTION_NAME = "COL_TD"
MAT_NAME = "MAT_TD_Atlas"
TEX_BC_NAME = "T_TD_BC"
TEX_E_NAME = "T_TD_E"
ATLAS_SIZE = 2048
SEED = 20261130


def px_rect_uv(x0, y0, x1, y1, pad=6):
    s = float(ATLAS_SIZE)
    return ((x0 + pad) / s, 1.0 - (y1 - pad) / s, (x1 - pad) / s, 1.0 - (y0 + pad) / s)


# -------------------------- ATLAS LAYOUT (2048x2048) -------------------------
# Band 0 (y:   0..256): Neutral Tint Band V in [0.875, 1.000]
# Band 1 (y: 256..512): Server Rack Front Panel (left 1024) | Wood Planks for Trojan (right 1024)
# Band 2 (y: 512..768): Spam Envelope Front (left 1024)     | Cyber Tech Metal Grid (right 1024)
# Band 3 (y: 768..1024): Swatch Row A (8 x 256px) — Solid Stylized Materials:
#   0: Dark Navy Steel (#1F2C3D)     4: Firewall Orange (#F28E46)
#   1: Light Tech White (#EDF2F7)    5: Scanner Blue (#2B8CD6)
#   2: Gold Upgrade Trim (#FCC21A)   6: Patch Purple (#8E63D9)
#   3: Gunmetal Alloy (#5C6B7D)      7: Patch Emerald (#2ECC71)
# Band 4 (y:1024..1280): Swatch Row B (8 x 256px) — Virus & Special Materials:
#   0: Glitch Indigo (#2B3A67)       4: VirusX Deep Violet (#3B0F4D)
#   1: Glitch Electric Blue (#4DABF7)5: VirusX Crimson Crystal (#E84560)
#   2: Spam Pink (#F783AC)           6: Trojan Ribbon Red (#E63329)
#   3: Spam Deep Magenta (#6A286B)   7: Dark Rubber / Tire (#1C1F26)
# Band 5 (y:1280..1536): Swatch Row C (8 x 256px) — Emissive Glows (BC + Emission):
#   0: Cyan Laser Glow (#38E8FF)     4: Crimson Virus Glow (#FF4769)
#   1: Orange Firewall Glow (#FF9B30)5: Gold Energy Glow (#FFE055)
#   2: Emerald Patch Glow (#38F28A)  6: White Core Glow (#FFFFFF)
#   3: Purple Virus Glow (#B05CFF)   7: Soft Shield Holo Blue (#52D1FF)
# Band 6-7 (y:1536..2048): Hex Tech Armor Pattern (left) + Pixel Glitch Grid (right)

UV_TINT         = px_rect_uv(0,    0,    2048, 256,  pad=8)
UV_SERVER_FACE  = px_rect_uv(16,   256,  1008, 512,  pad=4)
UV_WOOD         = px_rect_uv(1040, 256,  2032, 512,  pad=4)
UV_ENVELOPE     = px_rect_uv(16,   512,  1008, 768,  pad=4)
UV_TECH_GRID    = px_rect_uv(1040, 512,  2032, 768,  pad=4)

# Row A (y: 768..1024)
UV_NAVY         = px_rect_uv(0,    768,  256,  1024, pad=12)
UV_WHITE        = px_rect_uv(256,  768,  512,  1024, pad=12)
UV_GOLD         = px_rect_uv(512,  768,  768,  1024, pad=12)
UV_ALLOY        = px_rect_uv(768,  768,  1024, 1024, pad=12)
UV_ORANGE       = px_rect_uv(1024, 768,  1280, 1024, pad=12)
UV_BLUE         = px_rect_uv(1280, 768,  1536, 1024, pad=12)
UV_PURPLE       = px_rect_uv(1536, 768,  1792, 1024, pad=12)
UV_EMERALD      = px_rect_uv(1792, 768,  2048, 1024, pad=12)

# Row B (y: 1024..1280)
UV_GLITCH_DARK  = px_rect_uv(0,    1024, 256,  1280, pad=12)
UV_GLITCH_BLUE  = px_rect_uv(256,  1024, 512,  1280, pad=12)
UV_SPAM_PINK    = px_rect_uv(512,  1024, 768,  1280, pad=12)
UV_SPAM_DARK    = px_rect_uv(768,  1024, 1024, 1280, pad=12)
UV_VX_DARK      = px_rect_uv(1024, 1024, 1280, 1280, pad=12)
UV_VX_CRIMSON   = px_rect_uv(1280, 1024, 1536, 1280, pad=12)
UV_RIBBON_RED   = px_rect_uv(1536, 1024, 1792, 1280, pad=12)
UV_RUBBER       = px_rect_uv(1792, 1024, 2048, 1280, pad=12)

# Row C Emissive (y: 1280..1536)
UV_E_CYAN       = px_rect_uv(0,    1280, 256,  1536, pad=12)
UV_E_ORANGE     = px_rect_uv(256,  1280, 512,  1536, pad=12)
UV_E_EMERALD    = px_rect_uv(512,  1280, 768,  1536, pad=12)
UV_E_PURPLE     = px_rect_uv(768,  1280, 1024, 1536, pad=12)
UV_E_CRIMSON    = px_rect_uv(1024, 1280, 1280, 1536, pad=12)
UV_E_GOLD       = px_rect_uv(1280, 1280, 1536, 1536, pad=12)
UV_E_WHITE      = px_rect_uv(1536, 1280, 1792, 1536, pad=12)
UV_E_SHIELD     = px_rect_uv(1792, 1280, 2048, 1536, pad=12)

# Band 6-7
UV_HEX_ARMOR    = px_rect_uv(16,   1552, 1008, 2032, pad=8)
UV_PIXEL_GLITCH = px_rect_uv(1040, 1552, 2032, 2032, pad=8)


def paint_atlas(seed=SEED):
    """Paints stylized 2048x2048 Base Color & Emission atlases with baked AO and clean cartoon readability."""
    rng = np.random.default_rng(seed)
    S = ATLAS_SIZE
    A = np.full((S, S, 3), 0.16, dtype=np.float32)
    E = np.zeros((S, S, 3), dtype=np.float32)
    c3 = lambda *rgb: np.array(rgb, dtype=np.float32)

    def soft_noise(h, w, step=16):
        gh, gw = max(2, h // step + 2), max(2, w // step + 2)
        g = rng.random((gh, gw)).astype(np.float32)
        yy = np.linspace(0, gh - 2, h, dtype=np.float32)
        xx = np.linspace(0, gw - 2, w, dtype=np.float32)
        y0, x0 = np.floor(yy).astype(int), np.floor(xx).astype(int)
        fy, fx = (yy - y0)[:, None], (xx - x0)[None, :]
        fy = fy * fy * (3.0 - 2.0 * fy)
        fx = fx * fx * (3.0 - 2.0 * fx)
        top = g[y0][:, x0] * (1.0 - fx) + g[y0][:, x0 + 1] * fx
        bot = g[y0 + 1][:, x0] * (1.0 - fx) + g[y0 + 1][:, x0 + 1] * fx
        return (top * (1.0 - fy) + bot * fy)[..., None]

    # ---- Band 0 (0..256): Neutral Tint Band ----
    yy0 = np.linspace(0.0, 1.0, 256, dtype=np.float32)[:, None, None]
    spec0 = 0.08 * np.exp(-((yy0 - 0.25) / 0.12) ** 2)
    A[0:256, :] = np.clip(c3(0.94, 0.95, 0.97) * (1.05 - 0.20 * yy0) + spec0, 0.0, 1.0)

    # ---- Band 1 Left (256..512, 0..1024): School Server Rack Front Panel ----
    sv = np.ones((256, 1024, 3), dtype=np.float32) * c3(0.12, 0.19, 0.27)
    sv_e = np.zeros((256, 1024, 3), dtype=np.float32)
    # 4 horizontal server blade trays with ventilation slats and glowing emerald/cyan LEDs
    for bi in range(4):
        y0 = 16 + bi * 58
        sv[y0:y0 + 44, 36:988] = c3(0.18, 0.27, 0.37)
        sv[y0 + 4:y0 + 40, 56:760] = c3(0.08, 0.12, 0.18)
        # Ventilation slots
        for vx in range(72, 740, 28):
            sv[y0 + 10:y0 + 34, vx:vx + 12] = c3(0.24, 0.34, 0.45)
        # Glowing status LEDs on right side of each blade
        for li, (lx, lcol) in enumerate([(800, c3(0.22, 0.96, 0.62)), (852, c3(0.22, 0.92, 1.00)), (904, c3(0.22, 0.96, 0.62))]):
            sv[y0 + 13:y0 + 31, lx:lx + 32] = lcol
            sv_e[y0 + 13:y0 + 31, lx:lx + 32] = lcol * 0.95
    A[256:512, 0:1024] = sv
    E[256:512, 0:1024] = sv_e

    # ---- Band 1 Right (256..512, 1024..2048): Stylized Warm Wood Planks (Trojan Horse) ----
    wh, ww = 256, 1024
    wy, wx = np.mgrid[0:wh, 0:ww]
    grain = np.sin(wx * 0.04 + soft_noise(wh, ww, 20)[..., 0] * 4.5) * 0.05
    wood = c3(0.56, 0.35, 0.18) * (1.0 + grain[..., None]) * (1.05 - 0.16 * (wy / 256.0))[..., None]
    # Horizontal plank seams + bolts
    for py in (64, 128, 192):
        wood[py - 3:py + 3, :] *= 0.62
    for px in range(128, ww, 256):
        wood[:, px - 2:px + 2] *= 0.72
    A[256:512, 1024:2048] = np.clip(wood, 0.0, 1.0)

    # ---- Band 2 Left (512..768, 0..1024): Cartoon Spam Envelope Front ----
    eh, ew = 256, 1024
    ey, ex = np.mgrid[0:eh, 0:ew]
    eu, ev = ex / float(ew), ey / float(eh)
    env = c3(0.98, 0.90, 0.94) * (1.03 - 0.14 * ev[..., None])
    # Bold pink-magenta airmail border stripe
    bdr = (eu < 0.04) | (eu > 0.96) | (ev < 0.08) | (ev > 0.92)
    env = np.where(bdr[..., None], c3(0.94, 0.38, 0.62), env)
    # Diagonal V-flap crease lines meeting at center
    flap_d = np.abs(ev - (0.08 + 1.10 * np.minimum(eu, 1.0 - eu)))
    env = np.where((flap_d < 0.032)[..., None], c3(0.55, 0.16, 0.42), env)
    # Glowing red-pink warning seal in middle of envelope
    seal_r = np.hypot((eu - 0.5) * 2.0, (ev - 0.56) * 1.4)
    env_e = np.zeros((eh, ew, 3), dtype=np.float32)
    in_seal = seal_r < 0.22
    env = np.where(in_seal[..., None], c3(0.96, 0.24, 0.52), env)
    env_e = np.where(in_seal[..., None], c3(0.92, 0.20, 0.48), env_e)
    A[512:768, 0:1024] = np.clip(env, 0.0, 1.0)
    E[512:768, 0:1024] = env_e

    # ---- Band 2 Right (512..768, 1024..2048): Cyber Tech Metal Grid ----
    ty, tx = np.mgrid[0:256, 0:1024]
    tgrid = np.ones((256, 1024, 3), dtype=np.float32) * c3(0.22, 0.29, 0.38)
    seam = ((ty % 64) < 4) | ((tx % 64) < 4)
    tgrid = np.where(seam[..., None], c3(0.12, 0.16, 0.22), tgrid)
    tgrid *= (1.04 - 0.15 * (ty / 256.0))[..., None]
    A[512:768, 1024:2048] = np.clip(tgrid, 0.0, 1.0)

    # ---- Helper for shaded swatches ----
    def fill_row(y_start, colors, emissive=False):
        yy = np.linspace(0.0, 1.0, 256, dtype=np.float32)[:, None, None]
        for idx, rgb in enumerate(colors):
            x0, x1 = idx * 256, (idx + 1) * 256
            col = c3(*rgb)
            if emissive:
                gy, gx = np.mgrid[0:256, 0:256]
                r2 = ((gx - 128.0) / 128.0) ** 2 + ((gy - 128.0) / 128.0) ** 2
                core = np.clip(1.12 - 0.28 * r2, 0.72, 1.12)[..., None]
                A[y_start:y_start + 256, x0:x1] = np.clip(col * core, 0.0, 1.0)
                E[y_start:y_start + 256, x0:x1] = np.clip(col * core, 0.0, 1.0)
            else:
                shine = 0.09 * np.exp(-((yy - 0.24) / 0.12) ** 2)
                tile = np.clip(col * (1.06 - 0.22 * yy) + shine, 0.0, 1.0)
                A[y_start:y_start + 256, x0:x1] = tile

    # Band 3: Solid Tech & Tower Colors
    fill_row(768, [
        (0.14, 0.20, 0.29),  # Navy steel
        (0.93, 0.95, 0.98),  # Tech white
        (0.99, 0.76, 0.14),  # Gold upgrade trim
        (0.42, 0.48, 0.56),  # Gunmetal alloy
        (0.96, 0.52, 0.20),  # Firewall orange
        (0.18, 0.56, 0.86),  # Scanner cyber blue
        (0.56, 0.36, 0.86),  # Patch purple
        (0.18, 0.78, 0.44),  # Patch emerald
    ], emissive=False)

    # Band 4: Virus & Character Colors
    fill_row(1024, [
        (0.17, 0.23, 0.42),  # Glitch dark indigo
        (0.28, 0.68, 0.98),  # Glitch electric blue
        (0.96, 0.50, 0.68),  # Spam pink
        (0.40, 0.16, 0.42),  # Spam dark magenta
        (0.24, 0.07, 0.32),  # VirusX deep violet
        (0.92, 0.26, 0.38),  # VirusX crimson
        (0.92, 0.22, 0.18),  # Trojan gift ribbon red
        (0.13, 0.15, 0.19),  # Rubber / dark
    ], emissive=False)

    # Band 5: Emissive Glows
    fill_row(1280, [
        (0.20, 0.92, 1.00),  # Cyan laser
        (1.00, 0.60, 0.16),  # Orange firewall
        (0.22, 0.96, 0.54),  # Emerald patch
        (0.70, 0.34, 1.00),  # Purple virus glow
        (1.00, 0.26, 0.40),  # Crimson crystal glow
        (1.00, 0.88, 0.26),  # Gold energy glow
        (0.98, 0.99, 1.00),  # Pure white core
        (0.32, 0.84, 1.00),  # Shield holo cyan
    ], emissive=True)

    # ---- Band 6-7 Left (1536..2048, 0..1024): Stylized Hex Energy Armor ----
    hy, hx = np.mgrid[0:512, 0:1024]
    hex_p = ((hx // 32 + hy // 32) % 2 == 0) & (((hx % 32) < 3) | ((hy % 32) < 3))
    hx_img = np.ones((512, 1024, 3), dtype=np.float32) * c3(0.20, 0.30, 0.42)
    hx_img = np.where(hex_p[..., None], c3(0.22, 0.82, 0.98), hx_img)
    A[1536:2048, 0:1024] = hx_img
    E[1536:2048, 0:1024] = np.where(hex_p[..., None], c3(0.10, 0.55, 0.72), 0.0)

    # ---- Band 6-7 Right (1536..2048, 1024..2048): Pixel Glitch Virus Pattern ----
    py, px = np.mgrid[0:512, 0:1024]
    gx, gy = px // 32, py // 32
    gh = ((gx * 73856093) ^ (gy * 19349663)) % 11
    pg = np.ones((512, 1024, 3), dtype=np.float32) * c3(0.18, 0.24, 0.42)
    pg_e = np.zeros((512, 1024, 3), dtype=np.float32)
    c_hi = (gh == 0) | (gh == 3)
    c_gl = (gh == 7)
    pg = np.where(c_hi[..., None], c3(0.30, 0.68, 0.98), pg)
    pg = np.where(c_gl[..., None], c3(0.68, 0.34, 0.98), pg)
    pg_e = np.where(c_gl[..., None], c3(0.55, 0.25, 0.92), pg_e)
    A[1536:2048, 1024:2048] = pg
    E[1536:2048, 1024:2048] = pg_e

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
    bsdf.inputs["Roughness"].default_value = 0.40
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.38

    t_bc = nt.nodes.new("ShaderNodeTexImage")
    t_bc.image = img_bc
    t_bc.extension = 'REPEAT'

    t_e = nt.nodes.new("ShaderNodeTexImage")
    t_e.image = img_e
    t_e.extension = 'REPEAT'

    nt.links.new(t_bc.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(t_e.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 2.1
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


# -------------------------- BEVEL-SAFE MESH BUILDER --------------------------
def assign_box_uv(bm, faces, uv_rect):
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
            if az >= ax and az >= ay:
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

    def box(self, center, size, uv_rect, bevel=0.0, segs=1, rot=(0.0, 0.0, 0.0), smooth=False):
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
        assign_box_uv(bm, faces, uv_rect)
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

    def sphere(self, center, radii, u_segs, v_segs, uv_rect, rot=(0.0, 0.0, 0.0), smooth=True, clip_z_min=None):
        bm = self.bm
        pf, pv = self._snap()
        verts = bmesh.ops.create_uvsphere(bm, u_segments=u_segs, v_segments=v_segs, radius=1.0)["verts"]
        if clip_z_min is not None:
            for v in verts:
                if v.co.z < clip_z_min:
                    v.co.z = clip_z_min
        bmesh.ops.scale(bm, vec=Vector(radii), verts=verts)
        if any(abs(a) > 1e-6 for a in rot):
            bmesh.ops.transform(bm, matrix=Euler(rot, 'XYZ').to_matrix().to_4x4(), verts=verts)
        bmesh.ops.translate(bm, vec=Vector(center), verts=verts)
        faces, _ = self._diff(pf, pv)
        bm.normal_update()
        assign_box_uv(bm, faces, uv_rect)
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

    def crystal(self, center, r_mid, h_bot, h_top, sides, uv_rect, rot=(0.0, 0.0, 0.0)):
        """Sharp stylized faceted crystal prism (zero smooth, crisp silhouette)."""
        bm = self.bm
        pf, pv = self._snap()
        v_bot = bm.verts.new((0, 0, -h_bot))
        v_top = bm.verts.new((0, 0, h_top))
        ring = [bm.verts.new((r_mid * math.cos(2 * math.pi * i / sides), r_mid * math.sin(2 * math.pi * i / sides), 0.0)) for i in range(sides)]
        for i in range(sides):
            inext = (i + 1) % sides
            bm.faces.new((v_bot, ring[inext], ring[i]))
            bm.faces.new((v_top, ring[i], ring[inext]))
        faces, fverts = self._diff(pf, pv)
        if any(abs(a) > 1e-6 for a in rot):
            bmesh.ops.transform(bm, matrix=Euler(rot, 'XYZ').to_matrix().to_4x4(), verts=fverts)
        bmesh.ops.translate(bm, vec=Vector(center), verts=fverts)
        bm.normal_update()
        assign_box_uv(bm, faces, uv_rect)
        for f in faces:
            f.smooth = False
        return faces

    def finalize(self, name, mat, col, loc, ground_zero=False):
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


# ======================== 1. SCHOOL SERVER CORE (TDCore) =====================
def build_server_core(lod, mat, col, loc):
    """«Сервер школи» — glowing data rack with Wi-Fi antennas & energy shield halo (1.35x1.25x2.25m, minZ=0)."""
    mb = MeshBuilder()
    b0 = 0.035 if lod == 0 else (0.02 if lod == 1 else 0.0)
    bs = 2 if lod == 0 else (1 if lod == 1 else 0)
    cs = 16 if lod == 0 else (10 if lod == 1 else 6)
    sm = lod < 2

    # Heavy beveled cyber-pedestal base (Z: 0.0 .. 0.24)
    mb.tapered_box((0, 0, 0.12), (1.32, 1.24), (1.16, 1.08), 0.24, UV_NAVY, bevel=b0, segs=bs, smooth=sm)
    # Glowing emerald base trim strip
    mb.box((0, 0, 0.24), (1.18, 1.10, 0.05), UV_E_EMERALD)

    # Main server rack cabinet (Z: 0.26 .. 1.82)
    mb.box((0, 0, 1.04), (1.06, 0.94, 1.56), UV_NAVY, bevel=b0, segs=bs, smooth=sm)
    # Front blade panel with glowing status LEDs (faces -Y)
    mb.box((0, -0.48, 1.04), (0.90, 0.04, 1.38), UV_SERVER_FACE)
    # Back ventilation panel (+Y)
    mb.box((0, 0.48, 1.04), (0.86, 0.04, 1.30), UV_TECH_GRID)
    # Side white armor ribs & glowing cyan data conduits
    for sx in (-1, 1):
        mb.box((sx * 0.55, 0, 1.04), (0.08, 0.78, 1.38), UV_WHITE, bevel=b0 * 0.4, segs=1)
        mb.box((sx * 0.59, 0, 1.04), (0.04, 0.16, 1.16), UV_E_CYAN)

    # Top server cap + dual glowing Wi-Fi antennas + energy-shield halo ring!
    mb.tapered_box((0, 0, 1.90), (1.14, 1.02), (0.92, 0.82), 0.18, UV_WHITE, bevel=b0 * 0.6, segs=bs, smooth=sm)
    for sx in (-1, 1):
        mb.cylinder((sx * 0.30, 0, 2.12), 0.035, 0.025, 0.32, max(6, cs // 2), UV_ALLOY, smooth=sm)
        mb.sphere((sx * 0.30, 0, 2.30), (0.075, 0.075, 0.075), max(8, cs // 2), max(6, cs // 2), UV_E_CYAN, smooth=sm)

    # Iconic glowing energy-shield halo ring framing the school server
    mb.torus((0, 0, 1.16), 0.78, 0.042, cs + 4, 8 if lod == 0 else 4, UV_E_SHIELD, rot=(0.14, 0, 0), smooth=sm)
    if lod <= 1:
        mb.torus((0, 0, 1.64), 0.66, 0.030, cs + 2, 6 if lod == 0 else 4, UV_E_EMERALD, rot=(-0.12, 0, 0), smooth=sm)

    return mb.finalize(f"SM_TD_ServerCore_LOD{lod}", mat, col, loc, ground_zero=True)


# ======================== 2. TOWER PAD =======================================
def build_pad(lod, mat, col, loc):
    """High-tech octagonal tower socket pad (1.28x1.28x0.24m, minZ=0) matching CELL=1.35m."""
    mb = MeshBuilder()
    segs = 8
    sm = False
    mb.cylinder((0, 0, 0.09), 0.64, 0.56, 0.18, segs, UV_NAVY, bevel=0.02 if lod == 0 else 0.0, bsegs=1, smooth=sm)
    mb.cylinder((0, 0, 0.20), 0.52, 0.48, 0.06, segs, UV_ALLOY, smooth=sm)
    mb.torus((0, 0, 0.21), 0.49, 0.028, 16 if lod == 0 else (10 if lod == 1 else 8), 8 if lod == 0 else 4, UV_E_CYAN, smooth=lod < 2)
    return mb.finalize(f"SM_TD_Pad_LOD{lod}", mat, col, loc, ground_zero=True)


# ======================== SHARED TOWER BASE HELPER ===========================
def add_tower_base(mb, level, accent_uv, glow_uv, lod):
    b0 = 0.028 if lod == 0 else (0.015 if lod == 1 else 0.0)
    bs = 2 if lod == 0 else (1 if lod == 1 else 0)
    cs = 16 if lod == 0 else (10 if lod == 1 else 8)
    sm = lod < 2

    # Base octagonal pedestal (Z: 0.0 .. 0.34)
    mb.cylinder((0, 0, 0.17), 0.56, 0.48, 0.34, 8, UV_NAVY, bevel=b0, bsegs=bs, smooth=False)
    # 4 corner armor buttresses
    for i in range(4):
        a = math.pi * 0.25 + i * math.pi * 0.5
        mb.box((math.cos(a) * 0.44, math.sin(a) * 0.44, 0.19), (0.16, 0.16, 0.30), accent_uv, bevel=b0 * 0.4, segs=1, rot=(0, 0, a))
    # Mid tech waist (Z: 0.34 .. 0.68)
    mb.cylinder((0, 0, 0.51), 0.42, 0.36, 0.34, cs, UV_WHITE, bevel=b0 * 0.5, bsegs=1, smooth=sm)
    # Upgrade gold rings for L2 and L3 (clear instant visual level progression!)
    if level >= 2:
        mb.torus((0, 0, 0.38), 0.45, 0.040, cs, 8 if lod == 0 else 4, UV_GOLD, smooth=sm)
    if level >= 3:
        mb.torus((0, 0, 0.62), 0.41, 0.044, cs, 8 if lod == 0 else 4, UV_GOLD, smooth=sm)
        mb.torus((0, 0, 0.49), 0.42, 0.025, cs, 8 if lod == 0 else 4, glow_uv, smooth=sm)


# ======================== 3-5. FIREWALL TOWERS (L1 / L2 / L3) ================
def build_firewall_tower(level, lod, mat, col, loc):
    """«Фаєрвол» (orange slowing shield bastion, levels 1..3)."""
    mb = MeshBuilder()
    b0 = 0.025 if lod == 0 else (0.014 if lod == 1 else 0.0)
    bs = 2 if lod == 0 else (1 if lod == 1 else 0)
    cs = 14 if lod == 0 else (10 if lod == 1 else 6)
    sm = lod < 2

    add_tower_base(mb, level, UV_ORANGE, UV_E_ORANGE, lod)

    # Central shield generator core (Z: 0.68 .. 1.18 + level*0.18)
    h_core = 0.48 + (level - 1) * 0.16
    z_mid = 0.68 + h_core * 0.5
    mb.tapered_box((0, 0, z_mid), (0.64, 0.56), (0.56, 0.48), h_core, UV_ORANGE, bevel=b0, segs=bs, smooth=sm)

    # Front curved shield barrier plate facing -Y (larger & more layered at L2/L3)
    sh_w = 0.78 + (level - 1) * 0.14
    sh_h = 0.52 + (level - 1) * 0.14
    mb.box((0, -0.34, z_mid + 0.04), (sh_w, 0.10, sh_h), UV_NAVY, bevel=b0 * 0.5, segs=bs)
    # Glowing orange firewall energy bars across front shield
    for bi in range(level + 1):
        bz = z_mid - sh_h * 0.28 + bi * (sh_h * 0.56 / max(1, level))
        mb.box((0, -0.40, bz), (sh_w * 0.84, 0.05, 0.075), UV_E_ORANGE)

    # L2+: twin flanking plasma shield coils
    if level >= 2:
        for sx in (-1, 1):
            mb.cylinder((sx * 0.44, -0.06, z_mid + 0.05), 0.11, 0.09, h_core * 0.9, max(6, cs // 2), UV_ALLOY, smooth=sm)
            mb.torus((sx * 0.44, -0.06, z_mid + 0.14), 0.13, 0.028, max(8, cs), 4, UV_E_ORANGE, smooth=sm)

    # L3: top Aegis glowing fire-crystal prism + crown fins
    z_top = 0.68 + h_core
    mb.tapered_box((0, 0, z_top + 0.07), (0.60, 0.52), (0.44, 0.38), 0.14, UV_WHITE, bevel=b0 * 0.5, segs=bs)
    if level == 1:
        mb.sphere((0, 0, z_top + 0.22), (0.14, 0.14, 0.14), max(8, cs // 2), 6, UV_E_ORANGE, smooth=sm)
    elif level == 2:
        mb.crystal((0, 0, z_top + 0.30), 0.17, 0.14, 0.28, 6, UV_E_ORANGE)
    else:
        mb.crystal((0, 0, z_top + 0.38), 0.22, 0.18, 0.36, 6, UV_E_ORANGE)
        mb.torus((0, 0, z_top + 0.34), 0.36, 0.032, cs, 8 if lod == 0 else 4, UV_E_GOLD, rot=(0.35, 0.2, 0), smooth=sm)
        for sx in (-1, 1):
            mb.box((sx * 0.34, 0.10, z_top + 0.26), (0.08, 0.24, 0.38), UV_GOLD, rot=(0, sx * -0.25, 0))

    return mb.finalize(f"SM_TD_Firewall_L{level}_LOD{lod}", mat, col, loc, ground_zero=True)


# ======================== 6-8. SCANNER TOWERS (L1 / L2 / L3) =================
def build_scanner_tower(level, lod, mat, col, loc):
    """«Сканер» (cyber-blue laser radar spire, levels 1..3)."""
    mb = MeshBuilder()
    b0 = 0.025 if lod == 0 else (0.014 if lod == 1 else 0.0)
    bs = 2 if lod == 0 else (1 if lod == 1 else 0)
    cs = 16 if lod == 0 else (10 if lod == 1 else 6)
    sm = lod < 2

    add_tower_base(mb, level, UV_BLUE, UV_E_CYAN, lod)

    # Rising cyber-spire column (taller with level)
    col_h = 0.44 + (level - 1) * 0.22
    z_mid = 0.68 + col_h * 0.5
    mb.cylinder((0, 0, z_mid), 0.30, 0.22, col_h, cs, UV_BLUE, bevel=b0 * 0.5, bsegs=1, smooth=sm)

    # Turret scanner head & angled radar dish facing -Y
    z_head = 0.68 + col_h + 0.14
    mb.box((0, 0.04, z_head), (0.50 + (level - 1) * 0.08, 0.48, 0.34), UV_NAVY, bevel=b0, segs=bs, smooth=sm)
    # Radar dish + glowing cyan laser emitter eye
    dish_r = 0.28 + (level - 1) * 0.05
    mb.cylinder((0, -0.24, z_head), dish_r, dish_r * 0.55, 0.14, cs, UV_WHITE, rot=(math.pi / 2, 0, 0), smooth=sm)
    mb.sphere((0, -0.32, z_head), (0.12 + (level - 1) * 0.02, 0.09, 0.12 + (level - 1) * 0.02), max(8, cs // 2), 6, UV_E_CYAN, smooth=sm)

    # L2+: twin flanking side laser barrels + glowing focus rings
    if level >= 2:
        for sx in (-1, 1):
            mb.cylinder((sx * 0.34, -0.14, z_head), 0.075, 0.055, 0.52, max(6, cs // 2), UV_ALLOY, rot=(math.pi / 2, 0, 0), smooth=sm)
            mb.cylinder((sx * 0.34, -0.41, z_head), 0.06, 0.06, 0.05, max(6, cs // 2), UV_E_CYAN, rot=(math.pi / 2, 0, 0), smooth=sm)

    # L3: top orbital triple-ring cyber-antenna & bright cyan beacon crystal
    if level >= 3:
        mb.cylinder((0, 0.04, z_head + 0.34), 0.05, 0.03, 0.42, max(6, cs // 2), UV_WHITE, smooth=sm)
        mb.torus((0, 0.04, z_head + 0.36), 0.32, 0.032, cs, 8 if lod == 0 else 4, UV_E_CYAN, rot=(0.45, 0, 0), smooth=sm)
        mb.torus((0, 0.04, z_head + 0.36), 0.26, 0.026, cs, 8 if lod == 0 else 4, UV_GOLD, rot=(-0.45, 0.3, 0), smooth=sm)
        mb.sphere((0, 0.04, z_head + 0.58), (0.11, 0.11, 0.11), max(8, cs // 2), 6, UV_E_WHITE, smooth=sm)
    elif level == 2:
        mb.torus((0, -0.22, z_head), 0.34, 0.028, cs, 4, UV_E_CYAN, rot=(math.pi / 2, 0, 0), smooth=sm)

    return mb.finalize(f"SM_TD_Scanner_L{level}_LOD{lod}", mat, col, loc, ground_zero=True)


# ======================== 9-11. PATCH ROCKET TOWERS (L1 / L2 / L3) ===========
def build_patch_tower(level, lod, mat, col, loc):
    """«Оновлення» (purple & emerald AoE update-rocket launcher, levels 1..3)."""
    mb = MeshBuilder()
    b0 = 0.025 if lod == 0 else (0.014 if lod == 1 else 0.0)
    bs = 2 if lod == 0 else (1 if lod == 1 else 0)
    cs = 14 if lod == 0 else (10 if lod == 1 else 6)
    sm = lod < 2

    add_tower_base(mb, level, UV_PURPLE, UV_E_EMERALD, lod)

    # Launcher body / turret housing (Z: 0.68 .. 1.18+)
    z_pod = 0.96 + (level - 1) * 0.14
    pod_w = 0.68 + (level - 1) * 0.12
    pod_h = 0.46 + (level - 1) * 0.10
    mb.tapered_box((0, 0.02, z_pod), (pod_w, 0.64), (pod_w * 0.92, 0.58), pod_h, UV_PURPLE, bevel=b0, segs=bs, rot=(-0.22, 0, 0), smooth=sm)

    # Update-rocket tubes angled upward toward -Y (L1=2, L2=4, L3=6 glowing emerald-tipped rockets!)
    if level == 1:
        tubes = [(-0.18, 0.0), (0.18, 0.0)]
    elif level == 2:
        tubes = [(-0.20, -0.10), (0.20, -0.10), (-0.20, 0.12), (0.20, 0.12)]
    else:
        tubes = [(-0.26, -0.11), (0.0, -0.11), (0.26, -0.11), (-0.26, 0.13), (0.0, 0.13), (0.26, 0.13)]
    for tx, tz in tubes:
        mb.cylinder((tx, -0.24, z_pod + tz + 0.06), 0.088, 0.088, 0.34, max(6, cs // 2), UV_NAVY, rot=(math.pi / 2 - 0.22, 0, 0), smooth=sm)
        # Glowing emerald update-warhead nosecone poking out!
        mb.cylinder((tx, -0.43, z_pod + tz + 0.10), 0.072, 0.015, 0.14, max(6, cs // 2), UV_E_EMERALD, rot=(math.pi / 2 - 0.22, 0, 0), smooth=sm)

    # Side glowing capacitor drums (L2/L3)
    if level >= 2:
        for sx in (-1, 1):
            mb.cylinder((sx * (pod_w * 0.56), 0.04, z_pod - 0.02), 0.11, 0.11, 0.40, max(6, cs // 2), UV_EMERALD, rot=(math.pi / 2, 0, 0), smooth=sm)
            mb.cylinder((sx * (pod_w * 0.56), -0.17, z_pod - 0.02), 0.08, 0.08, 0.04, max(6, cs // 2), UV_E_EMERALD, rot=(math.pi / 2, 0, 0), smooth=sm)

    # Top glowing targeting crystal / update arrow chevron on L3
    z_top = z_pod + pod_h * 0.5 + 0.16
    if level == 3:
        mb.box((0, 0.06, z_top + 0.04), (0.48, 0.28, 0.18), UV_GOLD, bevel=b0 * 0.4, segs=1)
        mb.crystal((0, 0.06, z_top + 0.32), 0.18, 0.14, 0.28, 6, UV_E_EMERALD)
        mb.torus((0, 0.06, z_top + 0.28), 0.34, 0.030, cs, 8 if lod == 0 else 4, UV_E_PURPLE, rot=(0.25, 0, 0), smooth=sm)
    elif level == 2:
        mb.sphere((0, 0.06, z_top + 0.04), (0.13, 0.13, 0.13), max(8, cs // 2), 6, UV_E_EMERALD, smooth=sm)

    return mb.finalize(f"SM_TD_Patch_L{level}_LOD{lod}", mat, col, loc, ground_zero=True)


# ======================== 12-13. VIRUS 0: GLITCH BUG + LEGS ==================
def build_virus_glitch(lod, mat, col, loc):
    """Kind 0: «Глюк-жучок» — cute pixelated cyber-beetle (0.92x0.96x0.86m, minZ=0)."""
    mb = MeshBuilder()
    b0 = 0.025 if lod == 0 else (0.014 if lod == 1 else 0.0)
    bs = 2 if lod == 0 else (1 if lod == 1 else 0)
    sm = lod < 2

    # Main blocky pixelated bug shell (Z: 0.16 .. 0.72)
    mb.tapered_box((0, 0.02, 0.42), (0.64, 0.76), (0.56, 0.66), 0.48, UV_PIXEL_GLITCH, bevel=b0, segs=bs, smooth=False)
    # Upper electric-blue pixelated carapace blocks (glitched silhouette!)
    mb.box((0, 0.06, 0.68), (0.46, 0.48, 0.16), UV_GLITCH_BLUE, bevel=b0 * 0.5, segs=bs)
    if lod <= 1:
        mb.box((-0.24, 0.26, 0.74), (0.14, 0.14, 0.14), UV_E_PURPLE)
        mb.box(( 0.28, 0.32, 0.62), (0.12, 0.12, 0.12), UV_E_CYAN)
        mb.box(( 0.00, 0.44, 0.46), (0.14, 0.14, 0.14), UV_GLITCH_BLUE)
    # 2 big cute glowing visor eyes on front (-Y)
    for sx in (-1, 1):
        mb.box((sx * 0.15, -0.37, 0.46), (0.18, 0.08, 0.16), UV_NAVY)
        mb.box((sx * 0.15, -0.41, 0.46), (0.12, 0.04, 0.10), UV_E_CYAN)
        # Cute pixel antennae curving up
        mb.box((sx * 0.18, -0.18, 0.80), (0.07, 0.07, 0.22), UV_GLITCH_DARK, rot=(0.25, sx * 0.2, 0))
        mb.box((sx * 0.22, -0.22, 0.92), (0.11, 0.11, 0.11), UV_E_GOLD)
    # Ground contact shadow-skid / belly feet stub so standalone minZ=0 cleanly
    mb.box((0, 0.02, 0.09), (0.44, 0.54, 0.18), UV_GLITCH_DARK, bevel=b0 * 0.3, segs=1)

    return mb.finalize(f"SM_TD_VirusGlitch_LOD{lod}", mat, col, loc, ground_zero=True)


def build_virus_glitch_legs(lod, mat, col, loc):
    """Movable 6 pixel bug legs (origin at body center (0,0,0), rock around X/Z for scuttling!)."""
    mb = MeshBuilder()
    b0 = 0.012 if lod == 0 else 0.0
    for sx in (-1, 1):
        for ly in (-0.22, 0.02, 0.26):
            mb.box((sx * 0.38, ly, -0.06), (0.24, 0.08, 0.09), UV_GLITCH_BLUE, bevel=b0, segs=1, rot=(0, sx * 0.35, 0))
            mb.box((sx * 0.48, ly, -0.18), (0.09, 0.08, 0.20), UV_NAVY, bevel=b0, segs=1)
    return mb.finalize(f"SM_TD_VirusGlitch_Legs_LOD{lod}", mat, col, loc, ground_zero=False)


# ======================== 14-16. VIRUS 1: SPAM MAIL + WINGS ==================
def build_virus_spam(lod, mat, col, loc):
    """Kind 1: «Лист-спам з крилами» — mischievous cartoon envelope monster (0.86x0.42x0.82m, minZ=0)."""
    mb = MeshBuilder()
    b0 = 0.022 if lod == 0 else (0.012 if lod == 1 else 0.0)
    bs = 2 if lod == 0 else (1 if lod == 1 else 0)
    sm = lod < 2

    # Chunky cartoon envelope body (Z: 0.12 .. 0.72)
    mb.box((0, 0, 0.42), (0.86, 0.28, 0.58), UV_SPAM_PINK, bevel=b0, segs=bs, smooth=sm)
    # Front envelope face with V-flap & glowing seal (-Y)
    mb.box((0, -0.15, 0.42), (0.80, 0.04, 0.52), UV_ENVELOPE)
    # 3 mischievous glowing eyes across upper brow
    for ex, ez in ((-0.22, 0.56), (0.0, 0.60), (0.22, 0.56)):
        mb.box((ex, -0.175, ez), (0.14, 0.05, 0.12), UV_SPAM_DARK)
        mb.box((ex, -0.195, ez), (0.09, 0.03, 0.07), UV_E_GOLD)
    # Little cartoon dangling paper-tail feet at bottom so minZ=0
    for sx in (-1, 1):
        mb.box((sx * 0.22, 0, 0.06), (0.14, 0.14, 0.12), UV_SPAM_DARK, bevel=b0 * 0.3, segs=1)
    # Top cheeky envelope flap crest
    mb.tapered_box((0, 0.02, 0.76), (0.76, 0.22), (0.34, 0.16), 0.14, UV_SPAM_DARK, bevel=b0 * 0.4, segs=1)

    return mb.finalize(f"SM_TD_VirusSpam_LOD{lod}", mat, col, loc, ground_zero=True)


def build_virus_spam_wing(side, lod, mat, col, loc):
    """Movable letter-wing (side=-1 Left, +1 Right; origin at shoulder hinge, flap around Y/Z!)."""
    mb = MeshBuilder()
    b0 = 0.012 if lod == 0 else 0.0
    # Main paper-letter wing feather extending outward along side*X
    mb.tapered_box((side * 0.22, 0.02, 0.04), (0.44, 0.06), (0.36, 0.05), 0.26, UV_WHITE, bevel=b0, segs=1, rot=(0.15, side * -0.22, 0))
    mb.box((side * 0.34, 0.04, 0.10), (0.28, 0.05, 0.16), UV_SPAM_PINK, bevel=b0, segs=1, rot=(0.15, side * -0.35, 0))
    sname = "WingL" if side < 0 else "WingR"
    return mb.finalize(f"SM_TD_VirusSpam_{sname}_LOD{lod}", mat, col, loc, ground_zero=False)


# ======================== 17-18. VIRUS 2: MINI TROJAN + WHEEL ================
def build_virus_trojan(lod, mat, col, loc):
    """Kind 2: «Троянчик на колесах» — chibi wooden robot horse with gift bow & 1 glowing eye (0.88x1.10x1.06m)."""
    mb = MeshBuilder()
    b0 = 0.022 if lod == 0 else (0.012 if lod == 1 else 0.0)
    bs = 2 if lod == 0 else (1 if lod == 1 else 0)
    sm = lod < 2

    # Rolling chassis base platform (Z: 0.10 .. 0.24)
    mb.box((0, 0, 0.17), (0.76, 0.98, 0.14), UV_NAVY, bevel=b0 * 0.5, segs=bs)
    # Ground skid rails under platform so standalone minZ=0 cleanly
    for sx in (-1, 1):
        mb.box((sx * 0.28, 0, 0.05), (0.10, 0.84, 0.10), UV_RUBBER)

    # Chunky chibi wooden barrel horse torso (Z: 0.24 .. 0.72)
    mb.tapered_box((0, 0.06, 0.48), (0.68, 0.78), (0.60, 0.70), 0.48, UV_WOOD, bevel=b0, segs=bs, smooth=sm)
    # Festive red gift ribbon wrapped around belly + bow on back!
    mb.box((0, 0.06, 0.48), (0.71, 0.14, 0.50), UV_RIBBON_RED, bevel=b0 * 0.3, segs=1)
    for sx in (-1, 1):
        mb.box((sx * 0.14, 0.08, 0.76), (0.20, 0.14, 0.12), UV_RIBBON_RED, bevel=b0 * 0.4, segs=1, rot=(0, sx * -0.35, 0))

    # Horse neck & blocky cute head facing -Y (Z: 0.62 .. 1.06)
    mb.tapered_box((0, -0.26, 0.74), (0.34, 0.34), (0.30, 0.28), 0.32, UV_WOOD, bevel=b0 * 0.6, segs=bs, rot=(0.24, 0, 0))
    mb.tapered_box((0, -0.38, 0.94), (0.40, 0.48), (0.34, 0.38), 0.28, UV_WOOD, bevel=b0 * 0.6, segs=bs)
    # Glowing orange cyclops visor eye peeking out of front slot!
    mb.box((0, -0.60, 0.94), (0.28, 0.06, 0.11), UV_NAVY)
    mb.box((0, -0.63, 0.94), (0.18, 0.04, 0.07), UV_E_ORANGE)
    # Twin wooden ears + blocky tail
    for sx in (-1, 1):
        mb.box((sx * 0.12, -0.24, 1.12), (0.08, 0.09, 0.14), UV_WOOD)
    mb.box((0, 0.48, 0.54), (0.14, 0.18, 0.28), UV_WOOD, rot=(0.45, 0, 0))

    return mb.finalize(f"SM_TD_VirusTrojan_LOD{lod}", mat, col, loc, ground_zero=True)


def build_virus_trojan_wheel(lod, mat, col, loc):
    """Movable wooden/iron wheel for Trojan (R=0.16m, W=0.10m, origin at hub, spin around X)."""
    mb = MeshBuilder()
    segs = 14 if lod == 0 else (10 if lod == 1 else 6)
    sm = lod < 2
    mb.cylinder((0, 0, 0), 0.16, 0.16, 0.10, segs, UV_RUBBER, rot=(0, math.pi / 2, 0), bevel=0.015 if lod == 0 else 0.0, bsegs=1, smooth=sm)
    mb.cylinder((0, 0, 0), 0.11, 0.11, 0.11, segs, UV_WOOD, rot=(0, math.pi / 2, 0), smooth=sm)
    mb.cylinder((0, 0, 0), 0.045, 0.045, 0.125, max(6, segs // 2), UV_GOLD, rot=(0, math.pi / 2, 0), smooth=sm)
    return mb.finalize(f"SM_TD_VirusTrojan_Wheel_LOD{lod}", mat, col, loc, ground_zero=False)


# ======================== 19-20. VIRUS 3: CRYSTAL VIRUS-X + RING =============
def build_virus_x(lod, mat, col, loc):
    """Kind 3: «Кристал Вірусу-X» — mini crystal overlord with crown & glowing crimson eyes (0.94x0.94x1.28m)."""
    mb = MeshBuilder()
    sm = False

    # Base floating-crystal dark pedestal foot (so minZ=0 cleanly)
    mb.crystal((0, 0, 0.56), 0.38, 0.56, 0.56, 6 if lod < 2 else 5, UV_VX_DARK)
    # Glowing crimson crystal spikes bursting from shoulders & back
    spikes = [
        ((-0.34, 0.06, 0.78), 0.14, 0.18, 0.34, (0.15, -0.55, 0)),
        (( 0.34, 0.06, 0.78), 0.14, 0.18, 0.34, (0.15,  0.55, 0)),
        (( 0.00, 0.28, 0.84), 0.15, 0.18, 0.38, (-0.50, 0.0, 0)),
    ]
    for pos, r, hb, ht, rot in spikes:
        mb.crystal(pos, r, hb, ht, 5 if lod < 2 else 4, UV_E_CRIMSON, rot=rot)

    # Fierce cute glowing crimson visor eyes facing -Y
    for sx in (-1, 1):
        mb.box((sx * 0.13, -0.34, 0.66), (0.15, 0.07, 0.09), UV_E_CRIMSON, rot=(0, sx * -0.22, 0))
    # Broken-data virus crown on top (Z: 1.06 .. 1.28)
    for i in range(4 if lod < 2 else 3):
        a = 2.0 * math.pi * i / (4 if lod < 2 else 3) + 0.4
        mb.crystal((math.cos(a) * 0.18, math.sin(a) * 0.18, 1.14), 0.065, 0.08, 0.18, 4, UV_E_PURPLE)

    return mb.finalize(f"SM_TD_VirusX_LOD{lod}", mat, col, loc, ground_zero=True)


def build_virus_x_ring(lod, mat, col, loc):
    """Movable orbiting ring of 6 glowing violet crystal shards (origin at center, spin around Z!)."""
    mb = MeshBuilder()
    count = 6 if lod < 2 else 4
    for i in range(count):
        a = 2.0 * math.pi * i / count
        uv = UV_E_PURPLE if i % 2 == 0 else UV_E_CRIMSON
        mb.crystal((math.cos(a) * 0.56, math.sin(a) * 0.56, 0.0), 0.085, 0.10, 0.14, 4, uv, rot=(0.3, 0.2, a))
    return mb.finalize(f"SM_TD_VirusX_Ring_LOD{lod}", mat, col, loc, ground_zero=False)


# ============================= SCENE ASSEMBLY ================================
BUILDERS = [
    ("ServerCore",       lambda l, m, c, p: build_server_core(l, m, c, p),         0.0),
    ("Pad",              lambda l, m, c, p: build_pad(l, m, c, p),                 2.4),
    ("Firewall_L1",      lambda l, m, c, p: build_firewall_tower(1, l, m, c, p),   4.6),
    ("Firewall_L2",      lambda l, m, c, p: build_firewall_tower(2, l, m, c, p),   6.8),
    ("Firewall_L3",      lambda l, m, c, p: build_firewall_tower(3, l, m, c, p),   9.0),
    ("Scanner_L1",       lambda l, m, c, p: build_scanner_tower(1, l, m, c, p),   11.4),
    ("Scanner_L2",       lambda l, m, c, p: build_scanner_tower(2, l, m, c, p),   13.6),
    ("Scanner_L3",       lambda l, m, c, p: build_scanner_tower(3, l, m, c, p),   15.8),
    ("Patch_L1",         lambda l, m, c, p: build_patch_tower(1, l, m, c, p),     18.2),
    ("Patch_L2",         lambda l, m, c, p: build_patch_tower(2, l, m, c, p),     20.4),
    ("Patch_L3",         lambda l, m, c, p: build_patch_tower(3, l, m, c, p),     22.6),
    ("VirusGlitch",      lambda l, m, c, p: build_virus_glitch(l, m, c, p),       25.2),
    ("VirusGlitch_Legs", lambda l, m, c, p: build_virus_glitch_legs(l, m, c, p),  27.2),
    ("VirusSpam",        lambda l, m, c, p: build_virus_spam(l, m, c, p),         29.4),
    ("VirusSpam_WingL",  lambda l, m, c, p: build_virus_spam_wing(-1, l, m, c, p),31.2),
    ("VirusSpam_WingR",  lambda l, m, c, p: build_virus_spam_wing( 1, l, m, c, p),32.6),
    ("VirusTrojan",      lambda l, m, c, p: build_virus_trojan(l, m, c, p),       34.8),
    ("VirusTrojan_Wheel",lambda l, m, c, p: build_virus_trojan_wheel(l, m, c, p), 36.8),
    ("VirusX",           lambda l, m, c, p: build_virus_x(l, m, c, p),            39.0),
    ("VirusX_Ring",      lambda l, m, c, p: build_virus_x_ring(l, m, c, p),       41.2),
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
    print(f"K-TD-M built {len(BUILDERS) * 3} SM_TD_* objects.")
