#!/usr/bin/env python3
"""Builds iqa_decor.js (window.DECOR_SRC):
  1. Stylized Blender models (Atlas 'decor' + Emission 'decorE', 3 LODs):
     - DesertLamp: ornate Arabian brass/copper street lantern with carved sandstone plinth & glowing amber glass
     - WinterLamp: Nordic carved timber street lantern with snow-draped wooden gable roof & glowing amber glass
     - PortalPad: sculpted octagonal beveled stone portal pedestal with bronze corner studs (replaces flat white disc!)
  2. Hand-picked desert/ancient temple decor from Toon Deserted Temples v1.0.3 (shared Atlas 'tfd', 3 LODs):
     - TFD_Sundial, TFD_Brazier, TFD_Altar, TFD_Urn, TFD_Rug
"""

import json
import os
import subprocess
import tarfile
import tempfile

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(SCRIPT_DIR)))
TEMPLES_PKG = r"E:\3D\3D\Toon Deserted Temples v1.0.3.unitypackage"
OUT_JS = os.path.join(ROOT, "iqa_decor.js")

BLENDER_CANDIDATES = [
    os.environ.get("BLENDER_BIN", ""),
    r"C:\Program Files\Blender Foundation\Blender 4.5\blender.exe",
    os.path.expanduser("~/Applications/Blender.app/Contents/MacOS/Blender"),
    "blender",
]
BLENDER = next((p for p in BLENDER_CANDIDATES if p and (os.path.exists(p) or p == "blender")), "blender")

TFD_SPECS = [
    {"id": "TFD_Sundial", "fbx": "TFD_Sundial_01A.fbx", "target_h": 2.3},
    {"id": "TFD_Brazier", "fbx": "TFD_Braizer_01A.fbx", "target_h": 1.65},
    {"id": "TFD_Altar",   "fbx": "TFD_Altar_01A.fbx",   "target_h": 1.9},
    {"id": "TFD_Urn",     "fbx": "TFD_Urn_01A.fbx",     "target_h": 1.25},
    {"id": "TFD_Rug",     "fbx": "TFD_Blanket_01A.fbx", "target_w": 2.6},
]

BLENDER_SCRIPT = r'''
import base64, json, math, os, struct, sys
import bpy, bmesh
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
EXTRACT_DIR, SPEC_JSON, OUT_JSON = argv[0], argv[1], argv[2]
spec = json.load(open(SPEC_JSON, encoding="utf-8"))

tmp_dir = os.path.join(EXTRACT_DIR, "_out")
os.makedirs(tmp_dir, exist_ok=True)
b64 = lambda b: base64.b64encode(b).decode("ascii")
q16 = lambda x, a, b: int(round((x - a) / max(b - a, 1e-6) * 65534 - 32767))

def clear_scene():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.meshes):
        if m.users == 0: bpy.data.meshes.remove(m)

def save_webp_img(im, size=512, qual=90):
    if im.size[0] > size:
        im.scale(size, max(1, size * im.size[1] // im.size[0]))
    out_p = os.path.join(tmp_dir, f"t_{len(os.listdir(tmp_dir))}.webp")
    sc = bpy.context.scene
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    s = sc.render.image_settings
    s.file_format = 'WEBP'
    s.quality = qual
    s.color_mode = 'RGB'
    im.save_render(out_p, scene=sc)
    with open(out_p, "rb") as fh:
        return "data:image/webp;base64," + b64(fh.read())

# ---- Palette Atlas for Custom Stylized Models (8x8 color grid = 64 swatches, crisp & tiny) ----
# Each swatch cell (cx, cy) in 0..7 has UV center ((cx+0.5)/8, (cy+0.5)/8)
PAL = {
    "sand_base":   (0, 0, (0.86, 0.72, 0.48), (0.0, 0.0, 0.0)),
    "sand_dark":   (1, 0, (0.68, 0.52, 0.32), (0.0, 0.0, 0.0)),
    "copper":      (2, 0, (0.76, 0.48, 0.24), (0.0, 0.0, 0.0)),
    "bronze_dark": (3, 0, (0.36, 0.24, 0.16), (0.0, 0.0, 0.0)),
    "gold":        (4, 0, (0.96, 0.78, 0.26), (0.0, 0.0, 0.0)),
    "amber_glow":  (5, 0, (1.00, 0.90, 0.56), (1.00, 0.84, 0.36)),
    "ember_glow":  (6, 0, (1.00, 0.46, 0.14), (0.96, 0.36, 0.06)),
    "ice_glow":    (7, 0, (0.58, 0.90, 1.00), (0.36, 0.74, 0.98)),
    "wood_warm":   (0, 1, (0.56, 0.35, 0.20), (0.0, 0.0, 0.0)),
    "wood_dark":   (1, 1, (0.34, 0.21, 0.12), (0.0, 0.0, 0.0)),
    "iron":        (2, 1, (0.24, 0.28, 0.36), (0.0, 0.0, 0.0)),
    "snow":        (3, 1, (0.94, 0.98, 1.00), (0.0, 0.0, 0.0)),
    "ice_trim":    (4, 1, (0.72, 0.89, 0.99), (0.0, 0.0, 0.0)),
    "wood_light":  (5, 1, (0.76, 0.56, 0.34), (0.0, 0.0, 0.0)),
    "wicker":      (6, 1, (0.82, 0.64, 0.38), (0.0, 0.0, 0.0)),
    "straw":       (7, 1, (0.93, 0.80, 0.42), (0.0, 0.0, 0.0)),
    "stone_light": (0, 2, (0.86, 0.88, 0.91), (0.0, 0.0, 0.0)),
    "stone_mid":   (1, 2, (0.64, 0.68, 0.74), (0.0, 0.0, 0.0)),
    "stone_dark":  (2, 2, (0.42, 0.46, 0.54), (0.0, 0.0, 0.0)),
    "terracotta":  (3, 2, (0.78, 0.39, 0.27), (0.0, 0.0, 0.0)),
    "roof_red":    (4, 2, (0.74, 0.22, 0.18), (0.0, 0.0, 0.0)),
    "soil":        (5, 2, (0.30, 0.20, 0.13), (0.0, 0.0, 0.0)),
    "charcoal":    (6, 2, (0.16, 0.16, 0.20), (0.0, 0.0, 0.0)),
    "lacquer_red": (7, 2, (0.76, 0.16, 0.18), (0.0, 0.0, 0.0)),
    "leaf_bright": (0, 3, (0.30, 0.70, 0.30), (0.0, 0.0, 0.0)),
    "leaf_deep":   (1, 3, (0.18, 0.50, 0.24), (0.0, 0.0, 0.0)),
    "fl_coral":    (2, 3, (0.98, 0.38, 0.38), (0.0, 0.0, 0.0)),
    "fl_gold":     (3, 3, (1.00, 0.82, 0.22), (0.0, 0.0, 0.0)),
    "fl_pink":     (4, 3, (0.98, 0.54, 0.72), (0.0, 0.0, 0.0)),
    "fl_violet":   (5, 3, (0.68, 0.56, 0.98), (0.0, 0.0, 0.0)),
    "cream":       (6, 3, (0.97, 0.94, 0.86), (0.0, 0.0, 0.0)),
    "sakura_blm":  (7, 3, (1.00, 0.74, 0.84), (0.0, 0.0, 0.0)),
    "tent_orange": (0, 4, (0.92, 0.40, 0.14), (0.0, 0.0, 0.0)),
    "tent_blue":   (1, 4, (0.18, 0.52, 0.86), (0.0, 0.0, 0.0)),
    "tent_dark":   (2, 4, (0.18, 0.14, 0.14), (0.0, 0.0, 0.0)),
    "picnic_red":  (3, 4, (0.86, 0.22, 0.24), (0.0, 0.0, 0.0)),
    "duck_head":   (4, 4, (0.12, 0.52, 0.34), (0.0, 0.0, 0.0)),
    "duck_tan":    (5, 4, (0.76, 0.62, 0.44), (0.0, 0.0, 0.0)),
    "duck_bill":   (6, 4, (0.98, 0.58, 0.08), (0.0, 0.0, 0.0)),
    "eye_dark":    (7, 4, (0.09, 0.10, 0.14), (0.0, 0.0, 0.0)),
    "duck_white":  (0, 5, (0.98, 0.97, 0.92), (0.0, 0.0, 0.0)),
    "duck_wing":   (1, 5, (0.92, 0.85, 0.64), (0.0, 0.0, 0.0)),
    "pumpkin":     (2, 5, (0.94, 0.48, 0.12), (0.0, 0.0, 0.0)),
    "tunic_berry": (3, 5, (0.82, 0.24, 0.44), (0.0, 0.0, 0.0)),
    "ice_crystal": (4, 5, (0.44, 0.80, 0.99), (0.20, 0.54, 0.82)),
    "club_wall":   (5, 5, (0.16, 0.20, 0.34), (0.0, 0.0, 0.0)),
    "club_trim":   (6, 5, (0.28, 0.34, 0.50), (0.0, 0.0, 0.0)),
    "glass_dark":  (7, 5, (0.08, 0.14, 0.24), (0.04, 0.12, 0.22)),
    "cyan_glow":   (0, 6, (0.22, 0.92, 1.00), (0.18, 0.86, 1.00)),
    "violet_glow": (1, 6, (0.68, 0.42, 1.00), (0.58, 0.30, 1.00)),
    "pink_glow":   (2, 6, (1.00, 0.38, 0.72), (0.94, 0.28, 0.62)),
    "brick_warm":  (3, 6, (0.76, 0.40, 0.24), (0.0, 0.0, 0.0)),
    "brick_dark":  (4, 6, (0.58, 0.28, 0.17), (0.0, 0.0, 0.0)),
    "cork":        (5, 6, (0.80, 0.62, 0.40), (0.0, 0.0, 0.0)),
    "school_yellow":(6, 6, (1.00, 0.78, 0.22), (0.0, 0.0, 0.0)),
    "water_cyan":  (7, 6, (0.14, 0.84, 0.98), (0.06, 0.45, 0.65)),
    "pad_tint":    (0, 7, (1.00, 1.00, 1.00), (0.0, 0.0, 0.0)),  # top row V in [0.875..1.0] for per-instance tinting!
    "pad_glow":    (1, 7, (0.96, 0.98, 1.00), (0.35, 0.35, 0.35)),
    "bus_glass":   (2, 7, (0.28, 0.74, 0.96), (0.05, 0.16, 0.28)),
    "purple_crystal":(3, 7, (0.68, 0.22, 0.98), (0.48, 0.14, 0.86)),
    "lime_bright": (4, 7, (0.48, 0.88, 0.22), (0.0, 0.0, 0.0)),
    "teal_roof":   (5, 7, (0.14, 0.44, 0.50), (0.0, 0.0, 0.0)),
    "olive_leaf":  (6, 7, (0.36, 0.64, 0.20), (0.0, 0.0, 0.0)),
    "obsidian":    (7, 7, (0.11, 0.09, 0.16), (0.02, 0.01, 0.04)),
}

def make_palette_textures():
    W = 128
    c_img = bpy.data.images.new("decor_c", W, W)
    e_img = bpy.data.images.new("decor_e", W, W)
    cp = [0.5, 0.5, 0.5, 1.0] * (W * W)
    ep = [0.0, 0.0, 0.0, 1.0] * (W * W)
    cell = W // 8
    for name, (cx, cy, rgb, ergb) in PAL.items():
        for py in range(cy * cell, (cy + 1) * cell):
            for px in range(cx * cell, (cx + 1) * cell):
                idx = (py * W + px) * 4
                # subtle vertical gradient inside cell for soft toy shading
                g = 0.94 + 0.08 * ((py - cy * cell) / max(1, cell - 1))
                cp[idx:idx+4] = [min(1.0, rgb[0] * g), min(1.0, rgb[1] * g), min(1.0, rgb[2] * g), 1.0]
                ep[idx:idx+4] = [ergb[0], ergb[1], ergb[2], 1.0]
    c_img.pixels[:] = cp
    e_img.pixels[:] = ep
    c_b64 = save_webp_img(c_img, 128, 92)
    e_b64 = save_webp_img(e_img, 128, 92)
    bpy.data.images.remove(c_img)
    bpy.data.images.remove(e_img)
    return c_b64, e_b64

def paint_bm(bm, swatch_name):
    cx, cy, _, _ = PAL[swatch_name]
    uv_layer = bm.loops.layers.uv.verify()
    u, v = (cx + 0.5) / 8.0, (cy + 0.5) / 8.0
    for f in bm.faces:
        for lp in f.loops:
            lp[uv_layer].uv = (u, v)

def add_cyl(parts, segs, r1, r2, depth, pos, swatch, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth)
    m = Matrix.Translation(pos) @ Matrix.Rotation(rot[0], 4, 'X') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[2], 4, 'Z')
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    paint_bm(bm, swatch)
    parts.append(bm)

def add_box(parts, size, pos, swatch, rot=(0, 0, 0), bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    sm = Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    bmesh.ops.transform(bm, matrix=sm, verts=bm.verts)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=1, affect='EDGES')
    m = Matrix.Translation(pos) @ Matrix.Rotation(rot[0], 4, 'X') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[2], 4, 'Z')
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    paint_bm(bm, swatch)
    parts.append(bm)

def add_sphere(parts, segs, rings, r, pos, swatch, scale=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=r)
    m = Matrix.Translation(pos) @ Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0))
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    paint_bm(bm, swatch)
    parts.append(bm)

def add_ico(parts, subdiv, r, pos, swatch, scale=(1, 1, 1), rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=r)
    m = Matrix.Translation(pos) @ Matrix.Rotation(rot[0], 4, 'X') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0))
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    paint_bm(bm, swatch)
    parts.append(bm)

def merge_parts(parts, name, flat=False):
    bm = bmesh.new()
    for p in parts:
        me = bpy.data.meshes.new("_tmp")
        p.to_mesh(me)
        p.free()
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    me_out = bpy.data.meshes.new(name)
    bm.to_mesh(me_out)
    bm.free()
    for poly in me_out.polygons:
        poly.use_smooth = not flat
    obj = bpy.data.objects.new(name, me_out)
    bpy.context.scene.collection.objects.link(obj)
    if not flat:
        es = obj.modifiers.new("es", "EDGE_SPLIT")
        es.split_angle = math.radians(38)
    return obj

def build_desert_lamp():
    """Ornate Arabian copper/sandstone street lantern (Blender Z-up, height ~3.1m)."""
    P = []
    # Stepped octagonal carved sandstone base
    add_cyl(P, 8, 0.36, 0.32, 0.22, (0, 0, 0.11), "sand_base")
    add_cyl(P, 8, 0.28, 0.24, 0.18, (0, 0, 0.31), "sand_dark")
    add_cyl(P, 8, 0.20, 0.15, 0.14, (0, 0, 0.47), "copper")
    # Tapered bronze post + ornamental rings
    add_cyl(P, 10, 0.10, 0.075, 2.05, (0, 0, 1.56), "bronze_dark")
    for rz in (0.62, 1.50, 2.38):
        add_cyl(P, 10, 0.12, 0.12, 0.08, (0, 0, rz), "gold")
    # Decorative curved swan-neck arm extending forward (-Y in Blender -> +Z in Game)
    pts = [(0, -0.02, 2.48), (0, -0.20, 2.74), (0, -0.44, 2.86), (0, -0.60, 2.78)]
    for i in range(len(pts) - 1):
        a, b = Vector(pts[i]), Vector(pts[i + 1])
        mid = (a + b) * 0.5
        d = b - a
        ang = math.atan2(d.y, d.z)
        add_cyl(P, 8, 0.048, 0.044, d.length + 0.04, mid, "copper", rot=(-ang, 0, 0))
    # Scroll brace under arm
    add_cyl(P, 8, 0.032, 0.032, 0.44, (0, -0.18, 2.36), "gold", rot=(math.radians(48), 0, 0))
    # Top finial on main post
    add_sphere(P, 10, 8, 0.11, (0, 0, 2.68), "gold", (1, 1, 1.3))
    add_cyl(P, 8, 0.04, 0.008, 0.18, (0, 0, 2.86), "gold")
    # Hanging hexagonal Arabian lantern at (0, -0.60, 2.36)
    lx, ly = 0.0, -0.60
    add_cyl(P, 8, 0.025, 0.025, 0.18, (lx, ly, 2.70), "bronze_dark")
    # Scalloped lantern dome roof
    add_cyl(P, 6, 0.27, 0.12, 0.16, (lx, ly, 2.54), "copper")
    add_sphere(P, 10, 8, 0.08, (lx, ly, 2.65), "gold")
    # Glowing hexagonal amber glass core
    add_cyl(P, 6, 0.16, 0.21, 0.44, (lx, ly, 2.25), "amber_glow")
    # 6 thin corner brass ribs around lantern glass
    for k in range(6):
        ang = k * math.pi / 3.0
        add_cyl(P, 6, 0.02, 0.02, 0.46, (lx + math.cos(ang) * 0.195, ly + math.sin(ang) * 0.195, 2.25), "bronze_dark")
    # Bottom lantern cup & drop finial
    add_cyl(P, 6, 0.10, 0.19, 0.12, (lx, ly, 1.98), "copper")
    add_sphere(P, 8, 6, 0.055, (lx, ly, 1.88), "gold")
    return merge_parts(P, "DesertLamp")

def build_winter_lamp():
    """Cozy Nordic carved timber lantern with snow-draped gable cap (Blender Z-up, height ~3.05m)."""
    P = []
    # Stone-collared base + snow mound
    add_cyl(P, 8, 0.36, 0.30, 0.24, (0, 0, 0.12), "stone_mid")
    add_cyl(P, 8, 0.28, 0.24, 0.14, (0, 0, 0.31), "stone_light")
    add_sphere(P, 10, 6, 0.22, (0.14, -0.10, 0.10), "snow", (1.2, 1.1, 0.55))
    # Sturdy squared timber post
    add_box(P, (0.20, 0.20, 2.35), (0, 0, 1.52), "wood_warm", bevel=0.025)
    # Iron collar bands
    for rz in (0.52, 1.65, 2.55):
        add_box(P, (0.24, 0.24, 0.08), (0, 0, rz), "iron", bevel=0.01)
    # Wooden crossbeam + angled diagonal knee-brace
    add_box(P, (0.14, 0.72, 0.14), (0, -0.28, 2.66), "wood_dark", bevel=0.02)
    add_box(P, (0.10, 0.52, 0.10), (0, -0.22, 2.40), "wood_warm", rot=(math.radians(-45), 0, 0), bevel=0.015)
    # Cozy snow cap resting on top of post + crossbeam
    add_box(P, (0.26, 0.80, 0.11), (0, -0.26, 2.77), "snow", bevel=0.04)
    # Lantern hanging at (0, -0.54, 2.24)
    lx, ly = 0.0, -0.54
    add_cyl(P, 8, 0.028, 0.028, 0.16, (lx, ly, 2.55), "iron")
    # Sloped iron/wood lantern roof + snow blanket on top
    add_cyl(P, 4, 0.30, 0.06, 0.18, (lx, ly, 2.44), "iron", rot=(0, 0, math.pi / 4))
    add_cyl(P, 4, 0.31, 0.07, 0.11, (lx, ly, 2.51), "snow", rot=(0, 0, math.pi / 4))
    # Warm glowing glass chamber
    add_box(P, (0.29, 0.29, 0.38), (lx, ly, 2.18), "amber_glow", bevel=0.02)
    # 4 dark iron corner frames + bottom plate
    for dx in (-0.15, 0.15):
        for dy in (-0.15, 0.15):
            add_box(P, (0.045, 0.045, 0.42), (lx + dx, ly + dy, 2.18), "iron")
    add_box(P, (0.34, 0.34, 0.08), (lx, ly, 1.96), "iron", bevel=0.015)
    # Tiny icicles under lantern base
    for dx, dy, ih in ((-0.12, -0.10, 0.14), (0.11, -0.12, 0.11), (0.0, 0.12, 0.13)):
        add_cyl(P, 6, 0.005, 0.024, ih, (lx + dx, ly + dy, 1.92 - ih * 0.5), "ice_trim")
    return merge_parts(P, "WinterLamp")

def build_portal_pad():
    """Sculpted octagonal beveled stone portal pedestal with tintable glowing inner medallion (radius 1.48m, height 0.14m)."""
    P = []
    # Outer dark beveled stone rim (radius 1.48, h=0.09)
    add_cyl(P, 8, 1.50, 1.42, 0.09, (0, 0, 0.045), "stone_dark")
    # Mid carved light stone step (radius 1.28, h=0.05)
    add_cyl(P, 8, 1.30, 1.24, 0.05, (0, 0, 0.105), "stone_light")
    # Inner recessed tintable glowing medallion (V in [0.875..1.0] so game tints it mint/gold/slate!)
    add_cyl(P, 16, 0.96, 0.94, 0.035, (0, 0, 0.125), "pad_tint")
    # Center decorative inner ring (stone_mid) + inner glowing jewel dot (pad_glow)
    add_cyl(P, 16, 0.52, 0.50, 0.038, (0, 0, 0.127), "stone_mid")
    add_cyl(P, 16, 0.40, 0.38, 0.042, (0, 0, 0.129), "pad_glow")
    # 8 bronze/gold ornamental studs around the octagonal rim
    for k in range(8):
        ang = (k + 0.5) * math.pi / 4.0
        add_cyl(P, 6, 0.10, 0.08, 0.06, (math.cos(ang) * 1.16, math.sin(ang) * 1.16, 0.13), "gold")
    return merge_parts(P, "PortalPad")

def build_flower_planter():
    """Sculpted octagonal stone-and-terracotta planter urn with lush foliage & 3D blossoms (height ~1.22m)."""
    P = []
    # Tiered beveled octagonal stone pedestal
    add_cyl(P, 8, 0.54, 0.48, 0.12, (0, 0, 0.06), "stone_dark")
    add_cyl(P, 8, 0.44, 0.48, 0.34, (0, 0, 0.29), "stone_light")
    add_cyl(P, 8, 0.55, 0.57, 0.11, (0, 0, 0.515), "terracotta")
    add_cyl(P, 8, 0.52, 0.52, 0.05, (0, 0, 0.56), "stone_light")
    # Rich dark soil mound
    add_sphere(P, 12, 8, 0.44, (0, 0, 0.56), "soil", (1.0, 1.0, 0.36))
    # Multi-lobed lush stylized bush crown
    bush_pts = [
        (0.0, 0.0, 0.84, 0.34, "leaf_bright"),
        (-0.24, 0.16, 0.77, 0.25, "leaf_deep"),
        (0.25, 0.14, 0.76, 0.24, "leaf_bright"),
        (-0.20, -0.22, 0.75, 0.24, "leaf_bright"),
        (0.22, -0.20, 0.78, 0.26, "leaf_deep"),
        (0.0, 0.26, 0.74, 0.21, "leaf_deep"),
        (0.0, -0.26, 0.74, 0.21, "leaf_bright"),
    ]
    for bx, by, bz, br, sw in bush_pts:
        add_sphere(P, 10, 8, br, (bx, by, bz), sw, (1.08, 1.08, 0.88))
    # 7 sculpted 3D blossoms (5 petals + gold center)
    blooms = [
        (0.0, 0.0, 1.15, "fl_coral", "fl_gold", 1.15),
        (-0.26, 0.14, 1.00, "fl_gold", "terracotta", 0.95),
        (0.26, 0.12, 0.99, "fl_pink", "fl_gold", 0.95),
        (-0.22, -0.22, 0.96, "fl_violet", "cream", 0.90),
        (0.23, -0.20, 1.00, "cream", "fl_gold", 0.92),
        (0.02, 0.30, 0.92, "fl_pink", "cream", 0.85),
        (-0.04, -0.30, 0.92, "fl_coral", "fl_gold", 0.85),
    ]
    for fx, fy, fz, psw, csw, sc in blooms:
        add_sphere(P, 8, 6, 0.045 * sc, (fx, fy, fz + 0.02 * sc), csw)
        for k in range(5):
            a = k * 2.0 * math.pi / 5.0
            add_sphere(P, 6, 5, 0.058 * sc, (fx + math.cos(a) * 0.072 * sc, fy + math.sin(a) * 0.072 * sc, fz), psw, (1.1, 1.1, 0.65))
    return merge_parts(P, "FlowerPlanter")

def build_bridge_arch():
    """Grand carved stone-and-timber entrance archway with pitched tiled roof eaves & 2 hanging lanterns (span 5.2m, height ~5.85m)."""
    P = []
    # Two sculpted pillars at X = -2.6, +2.6 (matching archway3 colliders!)
    for sg in (-1, 1):
        px = sg * 2.6
        # Stepped beveled stone plinth
        add_box(P, (1.16, 1.16, 0.30), (px, 0, 0.15), "stone_dark", bevel=0.04)
        add_box(P, (0.96, 0.96, 0.45), (px, 0, 0.52), "stone_mid", bevel=0.04)
        # Main fluted light-stone pillar shaft
        add_box(P, (0.76, 0.76, 3.35), (px, 0, 2.42), "stone_light", bevel=0.05)
        # Gold & dark-stone ornamental collars
        for cz in (1.15, 3.88):
            add_box(P, (0.88, 0.88, 0.14), (px, 0, cz), "gold", bevel=0.02)
        # Carved stone capital
        add_box(P, (1.02, 1.02, 0.28), (px, 0, 4.24), "stone_mid", bevel=0.04)
        add_box(P, (1.16, 1.16, 0.16), (px, 0, 4.46), "stone_light", bevel=0.03)
        # Timber knee braces curving under main lintel
        add_box(P, (0.20, 0.22, 0.98), (px - sg * 0.64, 0, 4.18), "wood_dark", rot=(0, sg * math.radians(45), 0), bevel=0.02)
        # Hanging lantern bracket & glowing amber lantern inside archway
        lx = px - sg * 0.72
        add_cyl(P, 8, 0.028, 0.028, 0.34, (lx, 0, 4.30), "iron")
        add_cyl(P, 6, 0.22, 0.09, 0.14, (lx, 0, 4.12), "copper")
        add_cyl(P, 6, 0.14, 0.17, 0.34, (lx, 0, 3.88), "amber_glow")
        add_cyl(P, 6, 0.09, 0.16, 0.10, (lx, 0, 3.66), "copper")
        # Gold finials atop side pillar caps
        add_sphere(P, 10, 8, 0.18, (px + sg * 0.46, 0, 4.96), "gold", (1, 1, 1.2))
    # Main sculpted horizontal timber & stone entablature beam (span ~6.6m)
    add_box(P, (6.50, 0.92, 0.46), (0, 0, 4.74), "wood_warm", bevel=0.04)
    add_box(P, (6.72, 1.06, 0.16), (0, 0, 5.02), "wood_dark", bevel=0.03)
    # Pitched cozy terracotta-red tiled roof gable over the archway
    for side in (-1, 1):
        add_box(P, (6.95, 0.92, 0.16), (0, side * 0.38, 5.34), "roof_red", rot=(side * math.radians(-30), 0, 0), bevel=0.03)
    # Central stone/timber gable core & gold ridge beam
    add_box(P, (6.40, 0.48, 0.42), (0, 0, 5.26), "cream", bevel=0.02)
    add_cyl(P, 8, 0.12, 0.12, 7.05, (0, 0, 5.62), "gold", rot=(0, math.pi / 2, 0))
    # Center emblem crest & end finials
    add_sphere(P, 10, 8, 0.24, (0, 0, 5.76), "gold", (1.2, 0.9, 1.15))
    for sg in (-1, 1):
        add_sphere(P, 8, 6, 0.16, (sg * 3.54, 0, 5.62), "gold")
    return merge_parts(P, "BridgeArch")

def build_camp_tent(canvas_sw="tent_orange", name="CampTent_Orange"):
    """Cozy stylized A-frame adventure tent with ridge pole, rolled flaps & warm lantern glow inside (2.4m x 2.7m x 1.85m)."""
    P = []
    # Ground sheet mat
    add_box(P, (2.36, 2.66, 0.08), (0, 0, 0.04), "wood_dark", bevel=0.02)
    # Dark cozy interior triangular core (recessed inside flaps)
    add_box(P, (1.80, 2.24, 0.90), (0, 0.08, 0.50), "tent_dark", bevel=0.02)
    # Warm glowing camp cushion / lantern inside open front entrance (-Y is front -> +Z in game)
    add_box(P, (0.76, 0.90, 0.12), (0, -0.35, 0.12), "cream", bevel=0.03)
    add_cyl(P, 8, 0.12, 0.14, 0.26, (0.0, -0.68, 0.26), "amber_glow")
    add_cyl(P, 8, 0.16, 0.08, 0.08, (0.0, -0.68, 0.42), "copper")
    # Two sloped A-frame canvas roof panels + decorative cream stripe bands
    for sg in (-1, 1):
        add_box(P, (0.14, 2.74, 2.02), (sg * 0.60, 0, 0.94), canvas_sw, rot=(0, sg * math.radians(-33), 0), bevel=0.03)
        # Cream accent stripe near bottom of canvas
        add_box(P, (0.16, 2.78, 0.24), (sg * 0.94, 0, 0.42), "cream", rot=(0, sg * math.radians(-33), 0), bevel=0.02)
        # Rolled-back front entrance flaps
        add_cyl(P, 8, 0.13, 0.13, 1.55, (sg * 0.66, -1.26, 0.80), "cream", rot=(0, sg * math.radians(-31), 0))
        # Wooden ground stakes along sides
        for sy in (-1.05, 0.0, 1.05):
            add_cyl(P, 6, 0.04, 0.05, 0.34, (sg * 1.28, sy, 0.14), "wood_light", rot=(0, sg * math.radians(22), 0))
    # Rear canvas wall
    add_box(P, (1.88, 0.14, 1.10), (0, 1.24, 0.58), canvas_sw, bevel=0.03)
    add_box(P, (1.16, 0.14, 0.72), (0, 1.24, 1.24), canvas_sw, bevel=0.03)
    # Wooden ridge pole + front/rear vertical support poles with brass caps
    add_cyl(P, 8, 0.075, 0.075, 2.98, (0, 0, 1.76), "wood_warm", rot=(math.pi / 2, 0, 0))
    for sy in (-1.38, 1.38):
        add_cyl(P, 8, 0.055, 0.065, 1.88, (0, sy, 0.94), "wood_warm")
        add_sphere(P, 8, 6, 0.09, (0, sy, 1.89), "gold")
    return merge_parts(P, name)

def build_campfire_ring():
    """Sculpted stone fire ring with glowing amber embers & crossed firewood logs (diam ~1.65m)."""
    P = []
    # Ash & glowing ember mound
    add_cyl(P, 14, 0.66, 0.62, 0.08, (0, 0, 0.04), "charcoal")
    add_sphere(P, 12, 8, 0.44, (0, 0, 0.09), "ember_glow", (1.0, 1.0, 0.32))
    # Small glowing coal chunks
    for k in range(6):
        a = k * math.pi / 3.0 + 0.3
        add_sphere(P, 6, 5, 0.11, (math.cos(a) * 0.25, math.sin(a) * 0.25, 0.14), "amber_glow" if k % 2 == 0 else "ember_glow", (1.2, 0.9, 0.7))
    # 10 sculpted cobblestone rocks forming hearth ring
    for k in range(10):
        a = k * 2.0 * math.pi / 10.0
        r = 0.72 + (0.04 if k % 2 else -0.02)
        sw = ("stone_mid", "stone_light", "stone_dark")[k % 3]
        add_box(P, (0.36, 0.28, 0.24 + (k % 3) * 0.03), (math.cos(a) * r, math.sin(a) * r, 0.13), sw, rot=(0, 0, a + 0.15), bevel=0.07)
    # 5 crossed firewood logs stacked over the embers
    for k in range(5):
        a = k * 2.0 * math.pi / 5.0 + 0.2
        add_cyl(P, 8, 0.085, 0.075, 0.98, (math.cos(a) * 0.18, math.sin(a) * 0.18, 0.26), "wood_dark" if k % 2 else "wood_warm", rot=(math.radians(66), 0, a + math.pi / 2))
    return merge_parts(P, "CampFireRing")

def build_picnic_set():
    """Chunky stylized beveled timber picnic table + benches + checkered runner & wicker basket with apples (2.0m x 1.95m)."""
    P = []
    # Tabletop planks (3 chunky beveled boards)
    for dy in (-0.29, 0.0, 0.29):
        add_box(P, (1.96, 0.26, 0.09), (0, dy, 0.77), "wood_light", bevel=0.02)
    # Two side benches
    for sg in (-1, 1):
        add_box(P, (1.96, 0.34, 0.08), (0, sg * 0.78, 0.45), "wood_light", bevel=0.02)
    # Cross-beams & chunky A-frame timber legs at X = -0.68, +0.68
    for sx in (-0.68, 0.68):
        add_box(P, (0.11, 1.72, 0.10), (sx, 0, 0.38), "wood_dark", bevel=0.015)
        add_box(P, (0.11, 0.86, 0.10), (sx, 0, 0.70), "wood_dark", bevel=0.015)
        for sg in (-1, 1):
            add_box(P, (0.11, 0.12, 0.82), (sx, sg * 0.44, 0.39), "wood_warm", rot=(sg * math.radians(-26), 0, 0), bevel=0.015)
    # Cute folded red-and-cream table runner across center
    add_box(P, (0.62, 0.92, 0.03), (0.06, 0, 0.825), "picnic_red", bevel=0.008)
    for dx in (-0.18, 0.18):
        add_box(P, (0.12, 0.93, 0.034), (0.06 + dx, 0, 0.828), "cream", bevel=0.006)
    # Woven wicker picnic basket on left side of table
    bx, by, bz = -0.44, 0.02, 0.82
    add_box(P, (0.46, 0.34, 0.26), (bx, by, bz + 0.13), "wicker", bevel=0.04)
    add_box(P, (0.50, 0.38, 0.06), (bx, by, bz + 0.27), "picnic_red", bevel=0.02)
    add_cyl(P, 8, 0.022, 0.022, 0.36, (bx, by, bz + 0.42), "wood_dark", rot=(math.pi / 2, 0, 0))
    for dy in (-0.17, 0.17):
        add_cyl(P, 6, 0.022, 0.022, 0.18, (bx, by + dy, bz + 0.34), "wood_dark")
    # Bowl + 3 bright apples on right side
    add_cyl(P, 12, 0.14, 0.22, 0.09, (0.48, -0.05, 0.86), "cream")
    for ax, ay, sw in ((0.44, -0.09, "fl_coral"), (0.54, -0.03, "fl_gold"), (0.45, 0.02, "fl_coral")):
        add_sphere(P, 8, 6, 0.075, (ax, ay, 0.94), sw)
    return merge_parts(P, "PicnicSet")

def build_pond_duck(mallard=True, name="PondDuck_Mallard"):
    """Cute smooth stylized swimming duck facing -Y in Blender (+Z in Game, length ~0.62m)."""
    P = []
    body_sw = "duck_tan" if mallard else "duck_white"
    head_sw = "duck_head" if mallard else "duck_white"
    wing_sw = "wood_warm" if mallard else "duck_wing"
    # Plump sculpted oval floating body
    add_sphere(P, 14, 10, 0.21, (0, 0.02, 0.16), body_sw, (0.95, 1.38, 0.78))
    # Cute upturned tail feather tuft (+Y = back)
    add_cyl(P, 8, 0.11, 0.02, 0.18, (0, 0.28, 0.24), wing_sw, rot=(math.radians(-58), 0, 0))
    # Sculpted folded wings on left/right flanks
    for sg in (-1, 1):
        add_sphere(P, 10, 8, 0.14, (sg * 0.17, 0.05, 0.19), wing_sw, (0.45, 1.32, 0.72))
    # Smooth neck & white collar ring (for Mallard)
    add_cyl(P, 12, 0.095, 0.085, 0.19, (0, -0.17, 0.29), body_sw, rot=(math.radians(-14), 0, 0))
    if mallard:
        add_cyl(P, 12, 0.098, 0.095, 0.045, (0, -0.18, 0.33), "cream", rot=(math.radians(-14), 0, 0))
    # Smooth rounded head
    add_sphere(P, 14, 10, 0.135, (0, -0.20, 0.42), head_sw, (0.96, 1.06, 0.96))
    # Cute wide rounded orange duck bill (-Y = forward)
    add_sphere(P, 10, 8, 0.075, (0, -0.34, 0.395), "duck_bill", (0.95, 1.32, 0.46))
    add_sphere(P, 8, 6, 0.055, (0, -0.32, 0.375), "duck_bill", (0.82, 1.05, 0.36))
    # Glossy dark eyes + cute tiny white specular dot
    for sg in (-1, 1):
        add_sphere(P, 8, 6, 0.026, (sg * 0.098, -0.275, 0.445), "eye_dark")
        add_sphere(P, 6, 5, 0.010, (sg * 0.112, -0.292, 0.456), "cream")
    return merge_parts(P, name)

def build_winter_crystal():
    """Snow-crusted granite boulder base with 5 glowing faceted frost-crystal spires (height ~1.85m)."""
    P = []
    # Sculpted granite stone & snow mound base
    add_cyl(P, 8, 0.78, 0.62, 0.34, (0, 0, 0.17), "stone_mid")
    add_sphere(P, 10, 6, 0.56, (0.14, -0.10, 0.26), "snow", (1.2, 1.1, 0.48))
    add_sphere(P, 10, 6, 0.44, (-0.22, 0.18, 0.24), "snow", (1.1, 1.0, 0.45))
    # 5 faceted hexagonal glowing crystal spires
    spires = [
        (0.0, 0.0, 0.95, 0.22, 1.48, (0.04, -0.05, 0.2), "ice_glow"),
        (0.30, -0.18, 0.66, 0.16, 1.02, (0.24, 0.22, 0.8), "ice_crystal"),
        (-0.28, -0.16, 0.62, 0.15, 0.94, (0.22, -0.24, 1.4), "ice_glow"),
        (0.14, 0.30, 0.56, 0.14, 0.84, (-0.28, 0.14, 2.1), "ice_crystal"),
        (-0.22, 0.24, 0.48, 0.12, 0.68, (-0.26, -0.22, 2.8), "ice_trim"),
    ]
    for sx, sy, sz, sr, sh, rot, sw in spires:
        add_cyl(P, 6, sr, sr * 0.72, sh * 0.72, (sx, sy, sz), sw, rot=rot)
        # Pointed crystal tip along local axis
        m = Matrix.Rotation(rot[0], 4, 'X') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[2], 4, 'Z')
        tip_off = m @ Vector((0, 0, sh * 0.50))
        add_cyl(P, 6, sr * 0.72, 0.01, sh * 0.30, (sx + tip_off.x, sy + tip_off.y, sz + tip_off.z), sw, rot=rot)
    return merge_parts(P, "WinterCrystal")

def build_sakura_lantern_post():
    """Carved dark-timber Japanese garden lantern post with pagoda roof, glowing paper lantern & sakura blossoms (height ~2.35m)."""
    P = []
    # Stone plinth & base collar
    add_cyl(P, 8, 0.42, 0.34, 0.24, (0, 0, 0.12), "stone_mid")
    add_cyl(P, 8, 0.26, 0.22, 0.16, (0, 0, 0.32), "stone_light")
    # Dark lacquer wooden post + red accent collar
    add_box(P, (0.18, 0.18, 1.38), (0, 0, 1.06), "wood_dark", bevel=0.025)
    add_box(P, (0.24, 0.24, 0.12), (0, 0, 1.56), "lacquer_red", bevel=0.02)
    # Lantern platform shelf
    add_box(P, (0.58, 0.58, 0.10), (0, 0, 1.72), "wood_dark", bevel=0.02)
    # Warm glowing washi paper lantern box + corner lattice bars
    add_box(P, (0.38, 0.38, 0.42), (0, 0, 1.98), "amber_glow", bevel=0.02)
    for dx in (-0.20, 0.20):
        for dy in (-0.20, 0.20):
            add_box(P, (0.045, 0.045, 0.44), (dx, dy, 1.98), "wood_dark")
    # Upturned curved red-lacquer pagoda roof cap + gold finial
    add_cyl(P, 4, 0.56, 0.20, 0.20, (0, 0, 2.28), "lacquer_red", rot=(0, 0, math.pi / 4))
    add_cyl(P, 4, 0.62, 0.54, 0.06, (0, 0, 2.20), "wood_dark", rot=(0, 0, math.pi / 4))
    add_sphere(P, 8, 6, 0.09, (0, 0, 2.43), "gold", (1, 1, 1.25))
    # Cute pink sakura blossom cluster nestled at stone base
    for bx, by, bz, br, sw in ((0.30, -0.18, 0.24, 0.16, "sakura_blm"), (0.40, -0.06, 0.18, 0.12, "fl_pink"), (0.20, -0.28, 0.16, 0.11, "cream")):
        add_sphere(P, 8, 6, br, (bx, by, bz), sw)
    return merge_parts(P, "SakuraLanternPost")

def build_garden_scarecrow():
    """Charming stylized garden scarecrow with wide straw hat, berry tunic, pumpkin head & glowing lantern (height ~2.35m)."""
    P = []
    # Main wooden stake & crossbar arms
    add_cyl(P, 8, 0.08, 0.07, 1.95, (0, 0, 0.98), "wood_warm")
    add_cyl(P, 8, 0.055, 0.055, 1.72, (0, 0, 1.48), "wood_warm", rot=(0, math.pi / 2, 0))
    # Berry-red patched tunic torso + belt
    add_cyl(P, 10, 0.34, 0.24, 0.78, (0, 0, 1.24), "tunic_berry")
    add_cyl(P, 10, 0.28, 0.28, 0.10, (0, 0, 1.06), "wood_dark")
    add_box(P, (0.14, 0.14, 0.12), (0, -0.27, 1.06), "gold", bevel=0.02)
    # Sleeves & straw cuff tufts
    for sg in (-1, 1):
        add_cyl(P, 8, 0.12, 0.10, 0.56, (sg * 0.44, 0, 1.48), "tunic_berry", rot=(0, math.pi / 2, 0))
        add_cyl(P, 8, 0.11, 0.16, 0.18, (sg * 0.78, 0, 1.48), "straw", rot=(0, sg * math.pi / 2, 0))
    # Straw collar & cheerful pumpkin head
    add_cyl(P, 10, 0.26, 0.16, 0.16, (0, 0, 1.66), "straw")
    add_sphere(P, 12, 10, 0.26, (0, 0, 1.92), "pumpkin", (1.08, 1.04, 0.94))
    # Cute dark eyes & smile dots on front (-Y)
    for sg in (-1, 1):
        add_sphere(P, 6, 5, 0.038, (sg * 0.095, -0.24, 1.96), "eye_dark")
    # Tilted wide-brim straw hat with red ribbon
    add_cyl(P, 14, 0.54, 0.50, 0.06, (0.02, 0.02, 2.13), "straw", rot=(0.08, -0.10, 0))
    add_cyl(P, 12, 0.28, 0.08, 0.38, (0.04, 0.04, 2.33), "straw", rot=(0.08, -0.10, 0))
    add_cyl(P, 12, 0.30, 0.27, 0.07, (0.03, 0.03, 2.18), "picnic_red", rot=(0.08, -0.10, 0))
    # Cute glowing lantern hanging from right arm
    add_cyl(P, 6, 0.02, 0.02, 0.22, (0.72, 0, 1.34), "iron")
    add_cyl(P, 6, 0.10, 0.12, 0.22, (0.72, 0, 1.15), "amber_glow")
    add_cyl(P, 6, 0.14, 0.06, 0.07, (0.72, 0, 1.28), "copper")
    return merge_parts(P, "GardenScarecrow")

def build_club_building():
    """Stylized modern Cyber & Esports Computer Club building facing -Y (+Z in game), ~5.6m x 4.4m x 4.8m."""
    P = []
    # Stepped light-stone & dark-slate terrace foundation + entrance steps (-Y front)
    add_box(P, (5.70, 4.30, 0.26), (0, 0.05, 0.13), "stone_dark", bevel=0.04)
    add_box(P, (5.40, 4.00, 0.14), (0, 0.05, 0.33), "stone_light", bevel=0.03)
    add_box(P, (2.40, 0.72, 0.16), (0, -2.28, 0.08), "stone_mid", bevel=0.03)
    add_box(P, (2.10, 0.42, 0.14), (0, -2.14, 0.22), "stone_light", bevel=0.02)
    # Glowing cyan welcome floor strip at entrance threshold
    add_box(P, (1.68, 0.14, 0.04), (0, -1.96, 0.40), "cyan_glow")
    # Main architectural indigo-slate building volume
    add_box(P, (5.10, 3.60, 3.15), (0, 0.15, 1.97), "club_wall", bevel=0.06)
    # Chamfered light-stone & metallic vertical architectural corner pilasters
    for sx in (-2.52, 2.52):
        for sy in (-1.62, 1.92):
            add_box(P, (0.42, 0.42, 3.30), (sx, sy, 2.02), "club_trim", bevel=0.04)
        # Vertical neon accent strips on front pilasters
        add_box(P, (0.09, 0.08, 2.55), (sx, -1.84, 1.96), "violet_glow")
    # Horizontal metallic facade belt & neon cornice wrap around entire top
    add_box(P, (5.46, 3.96, 0.26), (0, 0.15, 3.64), "club_trim", bevel=0.04)
    add_box(P, (5.58, 4.08, 0.11), (0, 0.15, 3.50), "cyan_glow", bevel=0.015)
    add_box(P, (5.54, 4.04, 0.09), (0, 0.15, 3.80), "violet_glow", bevel=0.015)
    # Recessed futuristic portal entrance in center front (-Y)
    add_box(P, (1.82, 0.24, 2.48), (0, -1.66, 1.64), "club_trim", bevel=0.04)
    add_box(P, (1.52, 0.14, 2.26), (0, -1.73, 1.54), "cyan_glow", bevel=0.02)
    add_box(P, (1.30, 0.14, 2.12), (0, -1.76, 1.48), "glass_dark", bevel=0.02)
    # Door vertical frame mullion & bright handles
    add_box(P, (0.07, 0.08, 2.10), (0, -1.82, 1.48), "club_trim")
    for sg in (-1, 1):
        add_box(P, (0.05, 0.08, 0.34), (sg * 0.12, -1.84, 1.42), "cyan_glow")
    # Angled modern cantilevered entrance awning canopy with neon edge
    add_box(P, (2.42, 0.96, 0.15), (0, -2.06, 2.94), "club_trim", rot=(math.radians(8), 0, 0), bevel=0.03)
    add_box(P, (2.48, 0.10, 0.09), (0, -2.52, 2.88), "pink_glow", bevel=0.015)
    # Two panoramic cyber-cafe storefront windows left & right of entrance
    for sg in (-1, 1):
        wx = sg * 1.66
        add_box(P, (1.28, 0.20, 1.62), (wx, -1.66, 1.76), "club_trim", bevel=0.03)
        add_box(P, (1.10, 0.12, 1.42), (wx, -1.72, 1.76), "glass_dark", bevel=0.015)
        # Glowing stylized gaming monitor silhouettes visible inside window!
        add_box(P, (0.52, 0.06, 0.34), (wx - sg * 0.12, -1.76, 1.72), "cyan_glow" if sg < 0 else "violet_glow", bevel=0.01)
        add_box(P, (0.14, 0.05, 0.16), (wx - sg * 0.12, -1.76, 1.48), "stone_light")
        add_box(P, (0.36, 0.06, 0.24), (wx + sg * 0.26, -1.76, 1.66), "pink_glow" if sg < 0 else "amber_glow", bevel=0.01)
        # Window sill planter ledge
        add_box(P, (1.36, 0.28, 0.12), (wx, -1.76, 0.92), "stone_light", bevel=0.02)
    # Side wall windows for 360-degree architectural detail
    for sg in (-1, 1):
        for sy in (-0.45, 0.85):
            add_box(P, (0.18, 0.92, 1.24), (sg * 2.58, sy, 1.98), "club_trim", bevel=0.03)
            add_box(P, (0.12, 0.76, 1.06), (sg * 2.63, sy, 1.98), "glass_dark")
            add_box(P, (0.06, 0.44, 0.10), (sg * 2.66, sy, 1.88), "cyan_glow" if sy < 0 else "violet_glow")
    # Sloped tech roof parapet & rooftop server/cooling penthouse
    add_box(P, (4.76, 3.26, 0.34), (0, 0.15, 3.98), "stone_dark", bevel=0.05)
    add_box(P, (1.30, 1.05, 0.56), (1.42, 0.65, 4.38), "stone_mid", bevel=0.04)
    add_cyl(P, 10, 0.28, 0.28, 0.16, (1.42, 0.65, 4.70), "iron")
    # Iconic 3D Giant Pixel-Monitor / Bit-Screen Rooftop Mascot Sign facing front!
    add_box(P, (2.24, 0.46, 1.38), (0, -0.78, 4.76), "club_trim", bevel=0.07)
    add_box(P, (1.96, 0.16, 1.12), (0, -0.98, 4.76), "glass_dark", bevel=0.02)
    # Glowing friendly pixel face / controller icon on rooftop screen
    add_box(P, (0.28, 0.08, 0.34), (-0.42, -1.06, 4.86), "cyan_glow", bevel=0.015)
    add_box(P, (0.28, 0.08, 0.34), (0.42, -1.06, 4.86), "cyan_glow", bevel=0.015)
    add_box(P, (0.68, 0.08, 0.12), (0.0, -1.06, 4.48), "pink_glow", bevel=0.015)
    # Monitor rooftop antenna & glowing orb
    add_cyl(P, 8, 0.045, 0.035, 0.52, (0, -0.78, 5.66), "stone_light")
    add_sphere(P, 10, 8, 0.14, (0, -0.78, 5.96), "cyan_glow")
    # Two stylized flanking RGB tech-bollard lamps on terrace corners
    for sg in (-1, 1):
        bx, by = sg * 2.48, -2.06
        add_box(P, (0.36, 0.36, 0.96), (bx, by, 0.48), "club_wall", bevel=0.03)
        add_box(P, (0.28, 0.28, 0.24), (bx, by, 1.06), "cyan_glow" if sg < 0 else "pink_glow", bevel=0.02)
        add_box(P, (0.40, 0.40, 0.09), (bx, by, 1.22), "club_trim", bevel=0.02)
    return merge_parts(P, "ClubBuilding")

def build_school_gate_arch():
    """Grand warm-brick & limestone school courtyard entrance gateway with lanterns & clock gable (pillars at x=+-2.3m)."""
    P = []
    # Two stately brick-and-stone gate pillars at X = -2.3, +2.3
    for sg in (-1, 1):
        px = sg * 2.3
        add_box(P, (1.12, 1.12, 0.36), (px, 0, 0.18), "stone_mid", bevel=0.04)
        add_box(P, (0.86, 0.86, 3.16), (px, 0, 1.92), "brick_warm", bevel=0.05)
        # Decorative cream stone quoins / bands
        for bz in (0.95, 2.05, 3.15):
            add_box(P, (0.94, 0.94, 0.14), (px, 0, bz), "stone_light", bevel=0.02)
        # Carved stone pillar cap & classic brass globe lantern
        add_box(P, (1.14, 1.14, 0.22), (px, 0, 3.60), "stone_light", bevel=0.04)
        add_cyl(P, 8, 0.16, 0.12, 0.18, (px, 0, 3.78), "iron")
        add_sphere(P, 12, 8, 0.24, (px, 0, 4.06), "amber_glow")
        add_cyl(P, 8, 0.24, 0.04, 0.14, (px, 0, 4.30), "iron")
        # Front wall sconce brackets
        add_box(P, (0.22, 0.26, 0.34), (px, -0.52, 2.56), "amber_glow", bevel=0.02)
        add_box(P, (0.28, 0.32, 0.08), (px, -0.52, 2.75), "iron", bevel=0.01)
    # Sculpted arched timber & stone crossbeam supporting sign & clock tower
    add_box(P, (5.70, 0.58, 0.42), (0, 0, 3.88), "wood_dark", bevel=0.04)
    add_box(P, (5.92, 0.68, 0.14), (0, 0, 4.14), "stone_light", bevel=0.03)
    # Ornamental decorative wrought-iron scroll arch brackets under beam
    for sg in (-1, 1):
        add_box(P, (0.14, 0.14, 0.86), (sg * 1.56, 0, 3.44), "iron", rot=(0, sg * math.radians(42), 0), bevel=0.015)
    # Central cream-and-brick clock tower housing above sign (sign sits at y=4.9, clock at y=7.1!)
    add_box(P, (3.68, 0.64, 0.24), (0, 0, 5.86), "wood_dark", bevel=0.03)
    add_box(P, (2.42, 0.62, 2.26), (0, 0, 7.06), "cream", bevel=0.05)
    for sg in (-1, 1):
        add_box(P, (0.28, 0.72, 2.26), (sg * 1.26, 0, 7.06), "brick_warm", bevel=0.03)
    # Pitched cozy red-tiled gable roof + spire finial
    for side in (-1, 1):
        add_box(P, (1.88, 1.06, 0.18), (side * 0.76, 0, 8.66), "roof_red", rot=(0, side * math.radians(36), 0), bevel=0.03)
    add_box(P, (2.20, 0.66, 0.70), (0, 0, 8.48), "cream", bevel=0.02)
    add_cyl(P, 8, 0.055, 0.03, 0.74, (0, 0, 9.52), "gold")
    add_sphere(P, 10, 8, 0.18, (0, 0, 9.94), "gold")
    return merge_parts(P, "SchoolGateArch")

def build_school_fence_seg():
    """Charming jumpable low brick-and-wrought-iron school courtyard fence segment (3.0m wide x 1.08m tall)."""
    P = []
    # Low warm-brick dwarf wall + stone coping ledge
    add_box(P, (3.00, 0.26, 0.36), (0, 0, 0.18), "brick_warm", bevel=0.025)
    add_box(P, (3.06, 0.32, 0.08), (0, 0, 0.39), "stone_light", bevel=0.015)
    # Brick end pillar at left edge (-1.5) so chained segments seamlessly form pillared school fence!
    add_box(P, (0.38, 0.38, 1.02), (-1.50, 0, 0.51), "brick_warm", bevel=0.03)
    add_box(P, (0.46, 0.46, 0.10), (-1.50, 0, 1.05), "stone_light", bevel=0.02)
    add_sphere(P, 8, 6, 0.09, (-1.50, 0, 1.16), "gold")
    # Wrought-iron top & bottom rails
    add_box(P, (2.78, 0.06, 0.06), (0, 0, 0.94), "iron")
    add_box(P, (2.78, 0.06, 0.05), (0, 0, 0.52), "iron")
    # 7 wrought-iron pickets with tiny gold spear tips
    for k in range(7):
        px = -1.08 + k * 0.36
        add_cyl(P, 6, 0.024, 0.024, 0.58, (px, 0, 0.72), "iron")
        add_cyl(P, 6, 0.036, 0.005, 0.10, (px, 0, 1.04), "gold")
    return merge_parts(P, "SchoolFenceSeg")

def build_school_board():
    """Cozy roofed wooden school courtyard bulletin board with colorful pinned notices (height ~2.45m)."""
    P = []
    # Two timber posts on stone feet
    for sg in (-1, 1):
        add_box(P, (0.24, 0.24, 0.22), (sg * 0.92, 0, 0.11), "stone_mid", bevel=0.02)
        add_box(P, (0.14, 0.14, 2.04), (sg * 0.92, 0, 1.12), "wood_dark", bevel=0.02)
    # Framed cork bulletin board
    add_box(P, (1.84, 0.14, 1.08), (0, 0, 1.46), "wood_warm", bevel=0.03)
    add_box(P, (1.64, 0.16, 0.88), (0, 0, 1.46), "cork", bevel=0.01)
    # 4 pinned colorful school posters on front (-Y)
    for px, pz, pw, ph, sw in ((-0.46, 1.56, 0.42, 0.48, "cream"), (0.04, 1.52, 0.38, 0.52, "fl_gold"), (0.48, 1.54, 0.36, 0.44, "ice_trim"), (-0.18, 1.18, 0.46, 0.22, "sakura_blm")):
        add_box(P, (pw, 0.03, ph), (px, -0.09, pz), sw)
        add_sphere(P, 6, 4, 0.028, (px, -0.11, pz + ph * 0.38), "fl_coral")
    # Cozy pitched mini shingle roof over board
    for side in (-1, 1):
        add_box(P, (2.22, 0.52, 0.10), (0, side * 0.22, 2.22), "roof_red", rot=(side * math.radians(-28), 0, 0), bevel=0.02)
    add_cyl(P, 8, 0.06, 0.06, 2.26, (0, 0, 2.38), "gold", rot=(0, math.pi / 2, 0))
    return merge_parts(P, "SchoolBoard")

def build_stylized_fountain():
    """Nintendo/Supercell stylized multi-tier sandstone courtyard fountain with glowing turquoise basin & bowls (diameter ~8.8m)."""
    P = []
    # Wide stepped octagonal cream-sandstone curb base (R=4.45m, height=0.82m)
    add_cyl(P, 12, 4.65, 4.55, 0.20, (0, 0, 0.10), "stone_mid")
    add_cyl(P, 12, 4.35, 4.35, 0.56, (0, 0, 0.46), "cream")
    # Sculpted overhanging coping lip segments around outer rim
    for i in range(12):
        a = i / 12.0 * math.tau
        px, py = math.cos(a) * 4.22, math.sin(a) * 4.22
        add_box(P, (0.58, 2.28, 0.16), (px, py, 0.78), "stone_light", rot=(0, 0, a), bevel=0.02)
    # Glowing crystal-turquoise outer water basin
    add_cyl(P, 12, 3.96, 3.96, 0.14, (0, 0, 0.62), "water_cyan")
    # Decorative subtle foam inner ring
    add_cyl(P, 12, 1.92, 2.02, 0.06, (0, 0, 0.70), "snow")
    # Central sculpted pedestal column
    add_cyl(P, 10, 1.48, 1.18, 0.52, (0, 0, 0.92), "stone_mid")
    add_cyl(P, 10, 0.92, 0.72, 1.05, (0, 0, 1.62), "cream")
    # Lower wide scalloped bowl brimming with turquoise water
    add_cyl(P, 12, 0.85, 2.25, 0.46, (0, 0, 2.22), "cream")
    add_cyl(P, 12, 2.34, 2.28, 0.14, (0, 0, 2.50), "stone_light")
    add_cyl(P, 12, 2.06, 2.06, 0.08, (0, 0, 2.52), "water_cyan")
    # Upper slender column + second tier bowl
    add_cyl(P, 8, 0.56, 0.42, 0.98, (0, 0, 3.00), "cream")
    add_cyl(P, 10, 0.48, 1.24, 0.34, (0, 0, 3.56), "cream")
    add_cyl(P, 10, 1.32, 1.26, 0.10, (0, 0, 3.76), "stone_light")
    add_cyl(P, 10, 1.08, 1.08, 0.06, (0, 0, 3.78), "water_cyan")
    # Top finial bud & glowing water crown
    add_cyl(P, 8, 0.28, 0.14, 0.42, (0, 0, 4.02), "stone_light")
    add_sphere(P, 8, 6, 0.34, (0, 0, 4.38), "water_cyan")
    # 4 stylized turquoise water arcs cascading from upper bowl to outer basin
    for i in range(4):
        a = i * math.pi / 2.0 + math.pi / 4.0
        for step in range(4):
            t = (step + 0.5) / 4.0
            r = 0.85 + t * 2.15
            z = 3.78 - t * t * 2.95 + math.sin(t * math.pi) * 0.48
            add_sphere(P, 6, 5, 0.16 - t * 0.03, (math.cos(a) * r, math.sin(a) * r, z), "water_cyan")
    return merge_parts(P, "StylizedFountain")

def build_stylized_school_bus():
    """Chunky low-poly sunny yellow school bus (~6.2m long along Y, front facing -Y, width ~2.35m)."""
    P = []
    # Main yellow passenger cabin & rounded nose hood
    add_box(P, (2.28, 4.90, 1.88), (0, 0.55, 1.56), "school_yellow", bevel=0.12)
    add_box(P, (1.88, 1.36, 1.08), (0, -2.42, 1.16), "school_yellow", bevel=0.10)
    # Crisp white roof cap & rooftop warning strobe
    add_box(P, (2.06, 4.66, 0.22), (0, 0.58, 2.58), "cream", bevel=0.06)
    add_box(P, (0.58, 0.32, 0.12), (0, -1.62, 2.70), "amber_glow", bevel=0.02)
    # Signature dark charcoal side belt stripe & bumpers
    add_box(P, (2.34, 4.94, 0.16), (0, 0.55, 1.28), "charcoal", bevel=0.01)
    add_box(P, (2.36, 0.26, 0.26), (0, -3.10, 0.62), "stone_dark", bevel=0.04)
    add_box(P, (2.36, 0.26, 0.26), (0, 3.04, 0.62), "stone_dark", bevel=0.04)
    # Front chrome radiator grille + glowing headlights + turn signals
    add_box(P, (1.16, 0.10, 0.58), (0, -3.11, 1.12), "stone_light", bevel=0.02)
    for gx in (-0.36, -0.12, 0.12, 0.36):
        add_box(P, (0.08, 0.12, 0.44), (gx, -3.13, 1.12), "charcoal")
    for sg in (-1, 1):
        add_cyl(P, 8, 0.18, 0.18, 0.08, (sg * 0.72, -3.11, 1.14), "amber_glow", rot=(math.pi / 2, 0, 0))
        add_box(P, (0.28, 0.08, 0.18), (sg * 0.78, 3.02, 1.08), "ember_glow", bevel=0.02)
    # Windshield & rear window (sky-reflecting cyan glass)
    add_box(P, (1.96, 0.12, 0.78), (0, -1.89, 2.02), "bus_glass", rot=(math.radians(-12), 0, 0), bevel=0.02)
    add_box(P, (1.66, 0.10, 0.74), (0, 3.01, 1.98), "bus_glass", bevel=0.02)
    # 5 side windows per side
    for sg in (-1, 1):
        for wy in (-1.22, -0.34, 0.54, 1.42, 2.30):
            add_box(P, (0.08, 0.68, 0.68), (sg * 1.14, wy, 1.98), "bus_glass", bevel=0.015)
        # Side mirrors
        add_box(P, (0.12, 0.08, 0.32), (sg * 1.28, -2.02, 1.72), "charcoal", bevel=0.015)
    # Cute red fold-out STOP paddle on driver side (-X)
    add_cyl(P, 8, 0.24, 0.24, 0.05, (-1.28, -1.28, 1.54), "picnic_red", rot=(0, math.pi / 2, 0))
    # 4 chunky tires with silver wheel hubs
    for sg in (-1, 1):
        for wy in (-2.02, 1.72):
            add_cyl(P, 12, 0.48, 0.48, 0.34, (sg * 1.02, wy, 0.48), "charcoal", rot=(0, math.pi / 2, 0))
            add_cyl(P, 10, 0.24, 0.24, 0.38, (sg * 1.02, wy, 0.48), "stone_light", rot=(0, math.pi / 2, 0))
    return merge_parts(P, "StylizedSchoolBus")

def build_stylized_balloon():
    """Vibrant 8-stripe faceted rainbow low-poly hot-air balloon with glowing burner & wicker basket (~5.6m tall)."""
    P = []
    rain = ("fl_coral", "tent_orange", "fl_gold", "lime_bright", "water_cyan", "tent_blue", "fl_violet", "fl_pink")
    # 8 rainbow vertical gore stripes built from tapered faceted panels
    rings = [(2.15, 0.72), (2.75, 1.45), (3.55, 1.92), (4.35, 1.84), (5.00, 1.24), (5.42, 0.48)]
    for i, sw in enumerate(rain):
        a0 = i / 8.0 * math.tau
        a1 = (i + 1) / 8.0 * math.tau
        am = (a0 + a1) * 0.5
        bm = bmesh.new()
        for k in range(len(rings) - 1):
            z0, r0 = rings[k]
            z1, r1 = rings[k + 1]
            v0 = bm.verts.new((math.cos(a0) * r0, math.sin(a0) * r0, z0))
            v1 = bm.verts.new((math.cos(a1) * r0, math.sin(a1) * r0, z0))
            v2 = bm.verts.new((math.cos(a1) * r1, math.sin(a1) * r1, z1))
            v3 = bm.verts.new((math.cos(a0) * r1, math.sin(a0) * r1, z1))
            bm.faces.new((v0, v1, v2, v3))
        # Top cap wedge
        zt, rt = rings[-1]
        vc = bm.verts.new((0, 0, 5.62))
        va = bm.verts.new((math.cos(a0) * rt, math.sin(a0) * rt, zt))
        vb = bm.verts.new((math.cos(a1) * rt, math.sin(a1) * rt, zt))
        bm.faces.new((va, vb, vc))
        paint_bm(bm, sw)
        P.append(bm)
    # Golden top crown button & lower throat collar
    add_sphere(P, 8, 5, 0.22, (0, 0, 5.65), "gold")
    add_cyl(P, 8, 0.64, 0.78, 0.24, (0, 0, 2.08), "gold")
    # Warm glowing burner flame inside throat
    add_sphere(P, 8, 5, 0.24, (0, 0, 1.82), "amber_glow")
    # 4 corner suspension ropes
    for sx in (-0.42, 0.42):
        for sy in (-0.42, 0.42):
            add_cyl(P, 5, 0.025, 0.025, 1.10, (sx, sy, 1.48), "iron")
    # Cozy woven wicker basket with dark wood rim & corner sandbags
    add_box(P, (1.02, 1.02, 0.88), (0, 0, 0.48), "wicker", bevel=0.05)
    add_box(P, (1.12, 1.12, 0.14), (0, 0, 0.94), "wood_dark", bevel=0.03)
    add_box(P, (0.96, 0.96, 0.10), (0, 0, 0.05), "wood_dark", bevel=0.02)
    return merge_parts(P, "StylizedBalloon")

def build_stylized_school():
    """Sunny yellow stucco school from island_school art: terracotta hipped roofs, arched cyan windows, white portico, clock gable & cupola flag!"""
    P = []
    # Stone plinth foundation (center block 9.0x6.4 + two wings 6.2x5.2 = 21.2m wide x 7.6m deep)
    add_box(P, (9.2, 6.8, 0.56), (0, 0.2, 0.28), "stone_light", bevel=0.04)
    for sg in (-1, 1):
        add_box(P, (6.4, 5.4, 0.52), (sg * 7.5, 0.5, 0.26), "stone_light", bevel=0.04)
    # Warm golden-yellow stucco walls
    add_box(P, (8.8, 6.4, 6.0), (0, 0.2, 3.52), "school_yellow", bevel=0.08)
    for sg in (-1, 1):
        add_box(P, (6.2, 5.0, 4.7), (sg * 7.4, 0.5, 2.86), "school_yellow", bevel=0.08)
    # Cream limestone corner pilasters & horizontal cornices
    for px in (-4.38, 4.38, -10.48, 10.48):
        h = 6.1 if abs(px) < 5 else 4.8
        py = -2.98 if abs(px) < 5 else -1.98
        add_box(P, (0.42, 0.42, h), (px, py, 0.52 + h * 0.5), "cream", bevel=0.03)
    add_box(P, (9.3, 6.8, 0.26), (0, 0.2, 6.56), "cream", bevel=0.03)
    for sg in (-1, 1):
        add_box(P, (6.6, 5.4, 0.24), (sg * 7.4, 0.5, 5.26), "cream", bevel=0.03)
    # Cozy terracotta hipped roofs on wings (2 tiered beveled slabs for clean low-poly hipped silhouette)
    for sg in (-1, 1):
        add_box(P, (7.2, 6.0, 0.42), (sg * 7.4, 0.5, 5.56), "terracotta", bevel=0.06)
        add_box(P, (6.1, 4.7, 0.54), (sg * 7.4, 0.5, 6.02), "terracotta", bevel=0.08)
        add_box(P, (4.8, 3.2, 0.48), (sg * 7.4, 0.5, 6.50), "roof_red", bevel=0.08)
        add_box(P, (3.6, 0.28, 0.18), (sg * 7.4, 0.5, 6.80), "cream", bevel=0.02)
    # Main central roof + triangular front clock gable pediment
    add_box(P, (9.6, 7.2, 0.46), (0, 0.2, 6.86), "terracotta", bevel=0.06)
    add_box(P, (8.2, 5.6, 0.64), (0, 0.2, 7.38), "terracotta", bevel=0.08)
    # Front central clock gable face (facing -Y -> +Z in game!)
    add_box(P, (5.2, 1.4, 2.2), (0, -2.55, 7.28), "school_yellow", bevel=0.05)
    for side in (-1, 1):
        add_box(P, (3.35, 1.88, 0.28), (side * 1.42, -2.55, 8.68), "terracotta", rot=(0, side * math.radians(34), 0), bevel=0.04)
    add_box(P, (3.6, 1.32, 1.10), (0, -2.55, 8.46), "school_yellow", bevel=0.03)
    # Round cream clock frame bezel on front gable (live hands sit at game y=7.65, z=zf+0.12)
    add_cyl(P, 16, 1.24, 1.24, 0.16, (0, -3.28, 7.65), "cream", rot=(math.pi / 2, 0, 0))
    add_cyl(P, 16, 1.06, 1.06, 0.18, (0, -3.30, 7.65), "wood_dark", rot=(math.pi / 2, 0, 0))
    # Rooftop cupola belfry + yellow flag
    add_box(P, (2.3, 2.3, 1.35), (0, -0.4, 8.32), "school_yellow", bevel=0.04)
    add_box(P, (2.5, 2.5, 0.20), (0, -0.4, 9.06), "cream", bevel=0.02)
    add_cyl(P, 4, 1.95, 0.18, 1.15, (0, -0.4, 9.72), "terracotta", rot=(0, 0, math.pi / 4))
    add_cyl(P, 6, 0.055, 0.04, 1.65, (0, -0.4, 11.05), "gold")
    add_box(P, (1.10, 0.06, 0.62), (0.56, -0.4, 11.55), "fl_gold", bevel=0.01)
    # Inviting white-columned front portico + stone steps + arched timber double doors
    add_box(P, (4.2, 1.9, 0.26), (0, -3.72, 0.13), "stone_light", bevel=0.02)
    add_box(P, (3.8, 1.4, 0.26), (0, -3.52, 0.39), "cream", bevel=0.02)
    for sg in (-1, 1):
        add_box(P, (0.56, 0.56, 0.32), (sg * 1.65, -4.22, 0.68), "cream", bevel=0.02)
        add_cyl(P, 10, 0.22, 0.20, 2.95, (sg * 1.65, -4.22, 2.28), "cream")
        add_box(P, (0.54, 0.54, 0.20), (sg * 1.65, -4.22, 3.82), "cream", bevel=0.02)
    # Portico roof pediment
    add_box(P, (4.4, 1.75, 0.26), (0, -3.65, 4.04), "cream", bevel=0.03)
    for side in (-1, 1):
        add_box(P, (2.65, 1.95, 0.22), (side * 1.12, -3.65, 4.72), "terracotta", rot=(0, side * math.radians(28), 0), bevel=0.03)
    add_box(P, (3.1, 1.60, 0.66), (0, -3.65, 4.52), "school_yellow", bevel=0.02)
    # Warm timber arched double entrance doors
    add_box(P, (2.36, 0.22, 2.96), (0, -3.02, 2.02), "cream", bevel=0.03)
    add_box(P, (1.98, 0.26, 2.68), (0, -3.04, 1.88), "wood_warm", bevel=0.02)
    add_box(P, (0.08, 0.30, 2.64), (0, -3.05, 1.88), "wood_dark")
    for sg in (-1, 1):
        add_sphere(P, 6, 4, 0.08, (sg * 0.20, -3.20, 1.72), "gold")
    # Sky-reflecting arched cyan windows across main facade & wings
    win_specs = [
        (-3.0, -3.02, 2.25), (3.0, -3.02, 2.25),
        (-3.0, -3.02, 4.85), (3.0, -3.02, 4.85),
        (-5.8, -2.02, 2.05), (-8.6, -2.02, 2.05),
        (-5.8, -2.02, 3.92), (-8.6, -2.02, 3.92),
        (5.8, -2.02, 2.05), (8.6, -2.02, 2.05),
        (5.8, -2.02, 3.92), (8.6, -2.02, 3.92),
    ]
    for wx, wy, wz in win_specs:
        add_box(P, (1.44, 0.16, 1.48), (wx, wy, wz), "cream", bevel=0.025)
        add_box(P, (1.16, 0.20, 1.22), (wx, wy - 0.02, wz), "bus_glass", bevel=0.015)
        add_box(P, (0.07, 0.24, 1.22), (wx, wy - 0.03, wz), "cream")
        add_box(P, (1.16, 0.24, 0.07), (wx, wy - 0.03, wz), "cream")
    # Lush stylized hedges flanking the front entrance steps (just like island_school art!)
    for sg in (-1, 1):
        for hx in (2.8, 3.8, 4.8):
            add_box(P, (0.96, 0.88, 0.84), (sg * hx, -3.46, 0.42), "lime_bright", bevel=0.14)
        for fx, fz, fsw in ((3.1, 0.88, "fl_pink"), (4.2, 0.88, "fl_gold"), (4.9, 0.86, "fl_pink")):
            add_sphere(P, 6, 4, 0.14, (sg * fx, -3.55, fz), fsw)
    return merge_parts(P, "StylizedSchool")

def build_pink_postbox():
    """Cute stylized Japanese round pink postbox from island_sakura art (~1.72m tall, white envelope badge on front -Y)."""
    P = []
    # Stone octagonal plinth base
    add_cyl(P, 8, 0.52, 0.46, 0.24, (0, 0, 0.12), "stone_light")
    # Cylindrical glossy pink pillar body + waist trim rings
    add_cyl(P, 12, 0.38, 0.38, 1.06, (0, 0, 0.77), "fl_pink")
    add_cyl(P, 12, 0.43, 0.43, 0.08, (0, 0, 0.28), "pink_glow")
    add_cyl(P, 12, 0.44, 0.44, 0.10, (0, 0, 1.32), "fl_pink")
    # Domed top cap & round finial button
    add_cyl(P, 12, 0.44, 0.24, 0.22, (0, 0, 1.48), "fl_pink")
    add_sphere(P, 10, 6, 0.12, (0, 0, 1.64), "pink_glow")
    # Dark mail slot visor & opening on front (-Y)
    add_box(P, (0.42, 0.12, 0.10), (0, -0.37, 1.12), "eye_dark", bevel=0.015)
    add_box(P, (0.46, 0.10, 0.06), (0, -0.39, 1.19), "pink_glow", bevel=0.01)
    # Crisp white envelope emblem on front (-Y)
    add_box(P, (0.44, 0.05, 0.30), (0, -0.39, 0.72), "cream", bevel=0.01)
    add_box(P, (0.28, 0.06, 0.04), (-0.09, -0.41, 0.76), "fl_pink", rot=(0, math.radians(32), 0))
    add_box(P, (0.28, 0.06, 0.04), (0.09, -0.41, 0.76), "fl_pink", rot=(0, math.radians(-32), 0))
    return merge_parts(P, "PinkPostbox")

def build_koi_fish():
    """Stylized low-poly orange-and-white Koi fish (~0.82m long along +Y, swimming in Sakura pond)."""
    P = []
    # Tapered sleek white body segments
    add_sphere(P, 8, 6, 0.16, (0, 0.12, 0.08), "snow", scale=(0.82, 1.75, 0.85))
    add_cyl(P, 6, 0.11, 0.04, 0.34, (0, -0.22, 0.08), "snow", rot=(math.pi / 2, 0, 0))
    # Vibrant orange Koi dorsal markings
    add_sphere(P, 6, 5, 0.12, (0, 0.20, 0.12), "tent_orange", scale=(0.76, 1.1, 0.65))
    add_sphere(P, 6, 5, 0.10, (0.02, -0.04, 0.12), "tent_orange", scale=(0.75, 0.95, 0.6))
    # Cute dark eyes
    for sg in (-1, 1):
        add_sphere(P, 6, 4, 0.032, (sg * 0.095, 0.28, 0.11), "eye_dark")
        # Fanned pectoral side fins
        add_box(P, (0.18, 0.14, 0.025), (sg * 0.16, 0.10, 0.06), "snow", rot=(0, sg * math.radians(14), sg * math.radians(-28)), bevel=0.006)
    # Flowing dorsal crest & forked tail fin
    add_box(P, (0.03, 0.24, 0.12), (0, 0.02, 0.19), "tent_orange", bevel=0.006)
    for sg in (-1, 1):
        add_box(P, (0.12, 0.20, 0.025), (sg * 0.06, -0.44, 0.08), "tent_orange", rot=(0, 0, sg * math.radians(24)), bevel=0.006)
    return merge_parts(P, "KoiFish")

def build_desert_crystal():
    """Dramatic glowing faceted purple crystal cluster rising from desert sandstone rocks (~3.2m tall)."""
    P = []
    # Warm sandstone base boulder cluster
    for rx, ry, rz, rad in ((-0.75, 0.35, 0.32, 0.52), (0.80, -0.25, 0.28, 0.48), (0.0, -0.78, 0.24, 0.44), (0.15, 0.72, 0.26, 0.46)):
        add_sphere(P, 6, 4, rad, (rx, ry, rz), "sand_dark", scale=(1.15, 1.0, 0.72))
    # 6 angled hexagonal glowing purple crystal spires
    spires = [
        (0.0,  0.0,  1.60, 0.56, 3.15, (0.04, -0.06, 0.2), "purple_crystal"),
        (-0.68, 0.22, 1.15, 0.38, 2.25, (0.24, -0.22, 0.6), "violet_glow"),
        (0.66,  0.28, 1.08, 0.36, 2.10, (-0.18, 0.26, -0.4), "purple_crystal"),
        (0.42, -0.58, 0.88, 0.32, 1.75, (-0.30, -0.18, 0.9), "violet_glow"),
        (-0.48,-0.52, 0.78, 0.28, 1.55, (0.28, 0.24, -0.8), "purple_crystal"),
        (0.08,  0.66, 0.72, 0.26, 1.42, (-0.26, 0.08, 0.3), "violet_glow"),
    ]
    for sx, sy, sz, rad, h, rot, sw in spires:
        add_cyl(P, 6, rad, rad * 0.78, h * 0.74, (sx, sy, sz - h * 0.12), sw, rot=rot)
        add_cyl(P, 6, rad * 0.78, 0.02, h * 0.28, (sx, sy, sz + h * 0.38), "violet_glow", rot=rot)
    return merge_parts(P, "DesertCrystal")

def build_fennec_fox():
    """Adorable stylized low-poly desert Fennec Fox from island_desert art (~1.05m tall, huge ears & fluffy tail)."""
    P = []
    # Sitting warm sand-cream torso & chest fluff
    add_sphere(P, 8, 6, 0.26, (0, 0.08, 0.28), "sand_base", scale=(0.95, 1.12, 1.18))
    add_sphere(P, 7, 5, 0.20, (0, -0.10, 0.30), "cream", scale=(0.88, 0.72, 1.0))
    # Front sitting legs & paws
    for sg in (-1, 1):
        add_cyl(P, 6, 0.065, 0.055, 0.30, (sg * 0.11, -0.14, 0.16), "sand_base")
        add_sphere(P, 6, 4, 0.065, (sg * 0.11, -0.18, 0.05), "cream", scale=(1.0, 1.3, 0.7))
        # Folded hind haunches
        add_sphere(P, 6, 5, 0.15, (sg * 0.18, 0.14, 0.15), "sand_base", scale=(0.8, 1.15, 0.9))
    # Cute oversized head & pointed snout facing -Y
    add_sphere(P, 8, 6, 0.26, (0, -0.06, 0.62), "sand_base", scale=(1.12, 1.0, 0.95))
    add_cyl(P, 6, 0.14, 0.05, 0.22, (0, -0.28, 0.56), "cream", rot=(math.radians(82), 0, 0))
    add_sphere(P, 6, 4, 0.042, (0, -0.39, 0.58), "eye_dark")
    # Big expressive dark eyes with white glint
    for sg in (-1, 1):
        add_sphere(P, 8, 6, 0.065, (sg * 0.13, -0.26, 0.64), "eye_dark")
        add_sphere(P, 6, 4, 0.022, (sg * 0.11, -0.31, 0.67), "snow")
        # Iconic HUGE Fennec Fox upright ears (sand outer + soft pink inner!)
        add_cyl(P, 5, 0.16, 0.02, 0.56, (sg * 0.28, -0.02, 0.96), "sand_base", rot=(math.radians(-10), sg * math.radians(32), 0))
        add_cyl(P, 5, 0.11, 0.015, 0.44, (sg * 0.27, -0.06, 0.94), "fl_pink", rot=(math.radians(-10), sg * math.radians(32), 0))
    # Giant fluffy faceted tail curled to the side
    add_sphere(P, 7, 5, 0.22, (-0.34, 0.24, 0.24), "sand_base", scale=(1.05, 1.15, 0.95))
    add_sphere(P, 6, 4, 0.16, (-0.42, 0.14, 0.26), "cream")
    return merge_parts(P, "FennecFox")

def build_winter_ice_tower():
    """Stylized glowing frost castle tower from island_winter art (~6.2m tall, ice spire & cyan doorway)."""
    P = []
    # Snow-covered rocky cliff plinth
    add_cyl(P, 8, 2.55, 2.25, 0.72, (0, 0, 0.36), "stone_mid")
    add_cyl(P, 8, 2.30, 2.18, 0.18, (0, 0, 0.78), "snow")
    # Tapered octagonal frost-stone tower shaft
    add_cyl(P, 8, 1.78, 1.48, 3.20, (0, 0, 2.38), "ice_trim")
    # Decorative corner ice-stone buttresses
    for i in range(4):
        a = i * math.pi / 2.0 + math.pi / 4.0
        add_box(P, (0.42, 0.42, 2.95), (math.cos(a) * 1.56, math.sin(a) * 1.56, 2.28), "snow", rot=(0, 0, a), bevel=0.04)
    # Glowing cyan arched portal doorway on front (-Y)
    add_box(P, (1.16, 0.32, 1.62), (0, -1.58, 1.62), "snow", bevel=0.05)
    add_box(P, (0.86, 0.38, 1.40), (0, -1.62, 1.52), "cyan_glow", bevel=0.04)
    # Glowing cyan lancet windows on upper story (4 sides)
    for i in range(4):
        a = i * math.pi / 2.0
        add_box(P, (0.46, 0.24, 0.92), (math.sin(a) * 1.46, -math.cos(a) * 1.46, 3.18), "cyan_glow", rot=(0, 0, a), bevel=0.03)
    # Flared battlement crown & crenellations
    add_cyl(P, 8, 1.56, 1.88, 0.56, (0, 0, 4.18), "snow")
    for i in range(8):
        a = i / 8.0 * math.tau
        add_box(P, (0.58, 0.42, 0.54), (math.cos(a) * 1.64, math.sin(a) * 1.64, 4.66), "ice_trim", rot=(0, 0, a), bevel=0.03)
    # Flanking crystal shards at base
    for a, r, h in ((0.6, 2.1, 1.55), (-0.7, 2.05, 1.35), (2.4, 2.15, 1.45), (-2.3, 2.0, 1.25)):
        add_cyl(P, 6, 0.34, 0.04, h, (math.cos(a) * r, math.sin(a) * r, 0.65 + h * 0.42), "ice_crystal", rot=(math.sin(a) * 0.2, -math.cos(a) * 0.2, 0))
    # Giant glowing central ice crystal spire atop the tower
    add_cyl(P, 6, 0.68, 0.52, 1.42, (0, 0, 5.12), "ice_crystal")
    add_cyl(P, 6, 0.52, 0.03, 0.72, (0, 0, 6.18), "cyan_glow")
    return merge_parts(P, "WinterIceTower")

def build_trojan_horse():
    """Iconic stylized wooden Trojan Horse from island_antique art (~3.85m tall, rolling wheels & giant orange bow!)."""
    P = []
    # Rolling timber platform chassis & 4 wooden wheels with gold hubs
    add_box(P, (1.56, 2.74, 0.22), (0, 0, 0.56), "wood_dark", bevel=0.03)
    for sg in (-1, 1):
        for wy in (-0.98, 0.98):
            add_cyl(P, 12, 0.46, 0.46, 0.22, (sg * 0.88, wy, 0.46), "wood_warm", rot=(0, math.pi / 2, 0))
            add_cyl(P, 8, 0.18, 0.18, 0.28, (sg * 0.88, wy, 0.46), "gold", rot=(0, math.pi / 2, 0))
    # 4 sturdy faceted wooden horse legs
    for sg in (-1, 1):
        for ly in (-0.86, 0.86):
            add_box(P, (0.36, 0.40, 1.36), (sg * 0.48, ly, 1.30), "wood_warm", bevel=0.03)
            add_box(P, (0.40, 0.44, 0.22), (sg * 0.48, ly, 0.74), "wood_dark", bevel=0.02)
    # Planked wooden horse barrel body (facing -Y)
    add_box(P, (1.36, 2.38, 1.18), (0, 0.04, 2.28), "wood_warm", bevel=0.10)
    add_box(P, (1.42, 2.42, 0.14), (0, 0.04, 2.02), "wood_light", bevel=0.02)
    add_box(P, (1.42, 2.42, 0.14), (0, 0.04, 2.52), "wood_light", bevel=0.02)
    # Sculpted upright wooden neck, proud head, snout & notched mane
    add_box(P, (0.72, 0.86, 1.24), (0, -0.98, 3.06), "wood_warm", rot=(math.radians(18), 0, 0), bevel=0.06)
    add_box(P, (0.64, 1.16, 0.62), (0, -1.42, 3.52), "wood_light", rot=(math.radians(-18), 0, 0), bevel=0.06)
    # Ears & wooden eyes
    for sg in (-1, 1):
        add_box(P, (0.14, 0.16, 0.34), (sg * 0.22, -1.04, 3.92), "wood_warm", rot=(math.radians(-10), sg * math.radians(12), 0), bevel=0.02)
        add_sphere(P, 6, 4, 0.07, (sg * 0.32, -1.44, 3.60), "eye_dark")
    # Stylized notched timber mane crest along back of neck
    for k in range(5):
        add_box(P, (0.18, 0.24, 0.26), (0, -0.58 - k * 0.10, 2.86 + k * 0.24), "wood_dark", bevel=0.02)
    # Faceted wooden tail at rear (+Y)
    add_box(P, (0.28, 0.36, 0.92), (0, 1.38, 2.12), "wood_dark", rot=(math.radians(24), 0, 0), bevel=0.04)
    # ICONIC GIANT VIBRANT ORANGE GIFT RIBBON & BOW tied around belly!
    add_box(P, (1.50, 0.34, 1.32), (0, 0.05, 2.28), "tent_orange", bevel=0.04)
    # Giant bow loops & flowing ribbon tails on top/sides
    add_sphere(P, 8, 5, 0.24, (0, 0.05, 2.98), "tent_orange")
    for sg in (-1, 1):
        add_box(P, (0.58, 0.28, 0.44), (sg * 0.42, 0.05, 3.16), "tent_orange", rot=(0, sg * math.radians(-26), 0), bevel=0.06)
        add_box(P, (0.22, 0.12, 0.72), (sg * 0.78, 0.14, 2.48), "tent_orange", rot=(math.radians(16), sg * math.radians(14), 0), bevel=0.02)
    return merge_parts(P, "TrojanHorse")

# ---- Unified Faceted Low-Poly Trees & 4 Biome Lesson Houses (matching all 14 concept illustrations!) ----
def build_stylized_tree_lush():
    """Chunky faceted Nintendo/Supercell sunlit lime-green tree from island_school & mode_golf (~4.4m tall)."""
    P = []
    # Flared warm brown trunk + two angled stylized branches
    add_cyl(P, 6, 0.44, 0.24, 0.45, (0, 0, 0.22), "wood_warm")
    add_cyl(P, 6, 0.26, 0.16, 1.95, (0, 0, 1.35), "wood_warm")
    add_cyl(P, 5, 0.12, 0.07, 0.95, (-0.36, 0.12, 2.15), "wood_warm", rot=(0.15, math.radians(-38), 0))
    add_cyl(P, 5, 0.12, 0.07, 0.90, (0.38, -0.14, 2.25), "wood_warm", rot=(-0.15, math.radians(36), 0))
    # 5 chunky faceted icosahedron foliage puffs catching crisp sunlit highlights!
    add_ico(P, 1, 1.12, (0.0, 0.0, 3.15), "lime_bright", scale=(1.12, 1.12, 0.92), rot=(0.2, 0.4, 0.1))
    add_ico(P, 1, 0.84, (-0.82, 0.22, 2.68), "leaf_bright", scale=(1.05, 1.0, 0.88), rot=(0.5, -0.3, 0.4))
    add_ico(P, 1, 0.82, (0.84, -0.24, 2.74), "lime_bright", scale=(1.05, 1.0, 0.88), rot=(-0.3, 0.6, 0.2))
    add_ico(P, 1, 0.76, (0.14, 0.78, 2.64), "leaf_deep", scale=(1.0, 0.96, 0.86), rot=(0.3, 0.1, 0.7))
    add_ico(P, 1, 0.72, (-0.16, -0.74, 2.72), "lime_bright", scale=(1.0, 0.96, 0.86), rot=(-0.2, -0.5, 0.3))
    return merge_parts(P, "StylizedTree_Lush", flat=True)

def build_stylized_tree_sakura():
    """Chunky faceted pink cherry blossom tree from island_sakura (~4.5m tall)."""
    P = []
    add_cyl(P, 6, 0.42, 0.24, 0.45, (0, 0, 0.22), "wood_dark")
    add_cyl(P, 6, 0.25, 0.16, 1.95, (0.05, 0, 1.35), "wood_dark", rot=(0, math.radians(5), 0))
    add_cyl(P, 5, 0.13, 0.07, 1.15, (-0.42, 0.14, 2.20), "wood_dark", rot=(0.12, math.radians(-42), 0))
    add_cyl(P, 5, 0.12, 0.07, 1.05, (0.48, -0.16, 2.30), "wood_dark", rot=(-0.14, math.radians(38), 0))
    add_ico(P, 1, 1.15, (0.06, 0.0, 3.22), "sakura_blm", scale=(1.18, 1.14, 0.84), rot=(0.1, 0.3, 0.2))
    add_ico(P, 1, 0.88, (-0.88, 0.24, 2.74), "fl_pink", scale=(1.1, 1.02, 0.82), rot=(0.4, -0.2, 0.6))
    add_ico(P, 1, 0.86, (0.92, -0.24, 2.82), "sakura_blm", scale=(1.1, 1.02, 0.82), rot=(-0.2, 0.5, 0.1))
    add_ico(P, 1, 0.76, (0.12, 0.80, 2.68), "cream", scale=(1.02, 0.96, 0.80), rot=(0.3, 0.2, 0.8))
    add_ico(P, 1, 0.74, (-0.18, -0.78, 2.78), "fl_pink", scale=(1.02, 0.96, 0.80), rot=(-0.3, -0.4, 0.4))
    return merge_parts(P, "StylizedTree_Sakura", flat=True)

def build_stylized_tree_pine_snow():
    """Chunky faceted snow-capped pine tree from island_winter (~4.8m tall)."""
    P = []
    add_cyl(P, 6, 0.32, 0.20, 1.25, (0, 0, 0.62), "wood_dark")
    # 3 tiered hexagonal pine cones topped with thick faceted snow caps!
    for zc, r, h, rotz in ((1.75, 1.55, 1.65, 0.0), (2.78, 1.22, 1.50, 0.52), (3.72, 0.86, 1.32, 0.26)):
        add_cyl(P, 6, r, 0.14, h, (0, 0, zc), "leaf_deep", rot=(0, 0, rotz))
        add_cyl(P, 6, r * 0.74, 0.04, h * 0.68, (0, 0, zc + h * 0.24), "snow", rot=(0, 0, rotz))
    return merge_parts(P, "StylizedTree_PineSnow", flat=True)

def build_stylized_tree_palm():
    """Chunky faceted curving desert palm tree from island_desert & mode_kart (~4.6m tall)."""
    P = []
    # 5 segmented leaning trunk blocks
    segs = [(0.0, 0.0, 0.42, 0.30, 0.25, 0.08), (0.08, 0.0, 1.15, 0.25, 0.21, 0.14),
            (0.22, 0.0, 1.88, 0.21, 0.18, 0.18), (0.40, 0.0, 2.58, 0.18, 0.15, 0.22),
            (0.62, 0.0, 3.24, 0.15, 0.13, 0.24)]
    for idx, (x, y, z, r1, r2, tilt) in enumerate(segs):
        add_cyl(P, 6, r1, r2, 0.80, (x, y, z), "wood_light" if idx % 2 else "wood_warm", rot=(0, tilt, 0))
    # 3 coconuts under the crown
    tx, ty, tz = 0.76, 0.0, 3.58
    for a in (0.4, 2.5, 4.6):
        add_ico(P, 0, 0.17, (tx + math.cos(a) * 0.22, ty + math.sin(a) * 0.22, tz - 0.12), "wood_dark")
    # 7 arching faceted lime palm fronds
    for i in range(7):
        a = i / 7.0 * math.tau + 0.2
        sw = "lime_bright" if i % 2 == 0 else "leaf_bright"
        for step, dist, dz, pitch, lscale in ((0, 0.58, 0.22, 0.42, 0.85), (1, 1.28, 0.02, 0.98, 0.95), (2, 1.82, -0.42, 1.48, 0.65)):
            px, py = tx + math.cos(a) * dist, ty + math.sin(a) * dist
            add_box(P, (0.78 * lscale, 0.42 * lscale, 0.10), (px, py, tz + dz), sw, rot=(0, pitch, a))
    return merge_parts(P, "StylizedTree_Palm", flat=True)

def build_stylized_tree_cypress():
    """Tall sculptural faceted Mediterranean cypress from island_antique (~5.2m tall)."""
    P = []
    add_cyl(P, 6, 0.26, 0.18, 1.05, (0, 0, 0.52), "wood_dark")
    add_cyl(P, 6, 0.72, 0.86, 1.45, (0, 0, 1.55), "olive_leaf")
    add_cyl(P, 6, 0.86, 0.62, 1.65, (0, 0, 3.00), "leaf_deep", rot=(0, 0, 0.52))
    add_cyl(P, 6, 0.62, 0.04, 1.45, (0, 0, 4.50), "olive_leaf")
    return merge_parts(P, "StylizedTree_Cypress", flat=True)

def build_stylized_house_winter():
    """Cozy snow-capped timber log cabin from island_winter (~5.2w x 4.0d x 5.2h, front door -Y)."""
    P = []
    # Stone hearth foundation
    add_box(P, (5.2, 4.2, 0.48), (0, 0, 0.24), "stone_mid", bevel=0.04)
    # Warm timber log walls + protruding corner log ends
    add_box(P, (4.8, 3.8, 2.75), (0, 0, 1.82), "wood_warm", bevel=0.06)
    for sx in (-2.42, 2.42):
        for sy in (-1.92, 1.92):
            add_box(P, (0.38, 0.38, 2.80), (sx, sy, 1.82), "wood_dark", bevel=0.03)
    # Gable triangle walls under roof
    for sy in (-1.82, 1.82):
        add_box(P, (3.2, 0.28, 1.10), (0, sy, 3.65), "wood_warm", bevel=0.03)
    # Thick cozy sculpted white snow gable roof + eaves overhang
    for side in (-1, 1):
        add_box(P, (3.45, 4.65, 0.34), (side * 1.42, 0, 3.88), "wood_dark", rot=(0, side * math.radians(34), 0), bevel=0.04)
        add_box(P, (3.52, 4.78, 0.34), (side * 1.44, 0, 4.18), "snow", rot=(0, side * math.radians(34), 0), bevel=0.07)
    add_box(P, (0.52, 4.82, 0.32), (0, 0, 4.86), "snow", bevel=0.06)
    # Cozy stone chimney with snow cap
    add_box(P, (0.76, 0.76, 1.75), (1.35, 0.75, 4.45), "stone_mid", bevel=0.04)
    add_box(P, (0.90, 0.90, 0.24), (1.35, 0.75, 5.38), "snow", bevel=0.05)
    # Front timber entrance door (-Y) + cozy snow-topped porch awning
    add_box(P, (1.42, 0.22, 2.28), (0, -1.90, 1.56), "wood_dark", bevel=0.03)
    add_box(P, (1.16, 0.26, 2.08), (0, -1.92, 1.50), "amber_glow", bevel=0.02)
    add_box(P, (1.16, 0.28, 1.05), (0, -1.94, 0.98), "wood_warm", bevel=0.01)
    add_box(P, (2.10, 0.95, 0.22), (0, -2.26, 2.86), "snow", rot=(math.radians(16), 0, 0), bevel=0.05)
    # Warm glowing yellow paned windows (front + sides + attic!)
    for wx in (-1.58, 1.58):
        add_box(P, (0.96, 0.16, 0.96), (wx, -1.90, 1.92), "wood_dark", bevel=0.02)
        add_box(P, (0.76, 0.20, 0.76), (wx, -1.92, 1.92), "amber_glow")
        add_box(P, (0.06, 0.24, 0.76), (wx, -1.93, 1.92), "wood_dark")
        add_box(P, (0.76, 0.24, 0.06), (wx, -1.93, 1.92), "wood_dark")
    add_box(P, (0.76, 0.18, 0.76), (0, -1.94, 3.68), "amber_glow", bevel=0.02)
    return merge_parts(P, "StylizedHouse_Winter", flat=True)

def build_stylized_house_sakura():
    """Stylized Japanese townhouse from island_sakura (~5.4w x 4.2d x 5.4h, curved teal pagoda roof, front -Y)."""
    P = []
    # Stone terrace foundation
    add_box(P, (5.4, 4.4, 0.46), (0, 0, 0.23), "stone_light", bevel=0.04)
    # Crisp cream plaster lower & upper stories with warm wood timber frames
    add_box(P, (4.9, 3.9, 2.65), (0, 0, 1.74), "cream", bevel=0.04)
    for sx in (-2.42, 0.0, 2.42):
        add_box(P, (0.22, 4.02, 2.68), (sx, 0, 1.74), "wood_dark")
    add_box(P, (5.05, 4.05, 0.20), (0, 0, 3.04), "lacquer_red", bevel=0.02)
    # Curved tiered deep-teal pagoda lower eave roof
    add_box(P, (6.2, 5.1, 0.28), (0, 0, 3.24), "teal_roof", bevel=0.05)
    add_box(P, (5.4, 4.3, 0.36), (0, 0, 3.52), "teal_roof", bevel=0.06)
    # Upper pavilion lantern story
    add_box(P, (3.4, 2.7, 1.18), (0, 0, 4.22), "cream", bevel=0.03)
    add_box(P, (2.2, 2.82, 0.64), (0, 0, 4.22), "amber_glow")
    # Upper upturned teal roof + golden ridge finial
    add_box(P, (4.5, 3.7, 0.26), (0, 0, 4.90), "teal_roof", bevel=0.05)
    add_box(P, (3.4, 2.5, 0.42), (0, 0, 5.20), "teal_roof", bevel=0.06)
    add_box(P, (2.6, 0.24, 0.22), (0, 0, 5.48), "gold", bevel=0.03)
    add_cyl(P, 6, 0.08, 0.03, 0.62, (0, 0, 5.84), "gold")
    # Red lacquer doorway & warm glowing shoji windows on front (-Y)
    add_box(P, (1.56, 0.20, 2.26), (0, -1.94, 1.56), "lacquer_red", bevel=0.02)
    add_box(P, (1.26, 0.24, 2.02), (0, -1.96, 1.48), "wood_warm", bevel=0.01)
    for wx in (-1.58, 1.58):
        add_box(P, (0.98, 0.16, 1.04), (wx, -1.94, 1.88), "wood_dark", bevel=0.02)
        add_box(P, (0.78, 0.20, 0.84), (wx, -1.96, 1.88), "amber_glow")
    return merge_parts(P, "StylizedHouse_Sakura", flat=True)

def build_stylized_house_desert():
    """Sunny sandstone adobe bazaar house from island_desert (~5.2w x 4.2d x 5.2h, striped awning & terracotta dome, front -Y)."""
    P = []
    # Warm golden sandstone base & stepped adobe main mass
    add_box(P, (5.2, 4.2, 0.42), (0, 0, 0.21), "sand_dark", bevel=0.04)
    add_box(P, (4.9, 3.9, 3.25), (0, 0, 2.02), "school_yellow", bevel=0.10)
    # Stepped parapet rim & rooftop terracotta dome + corner tower
    add_box(P, (5.1, 4.1, 0.34), (0, 0, 3.74), "sand_base", bevel=0.05)
    add_box(P, (1.85, 1.85, 1.15), (1.35, 0.65, 4.35), "school_yellow", bevel=0.06)
    add_sphere(P, 10, 6, 1.08, (1.35, 0.65, 4.92), "terracotta", scale=(1.0, 1.0, 0.78))
    add_sphere(P, 8, 5, 0.16, (1.35, 0.65, 5.76), "gold")
    # Arched dark-wood doorway on front (-Y)
    add_box(P, (1.52, 0.22, 2.38), (0, -1.94, 1.58), "sand_dark", bevel=0.04)
    add_box(P, (1.20, 0.26, 2.12), (0, -1.96, 1.48), "wood_dark", bevel=0.03)
    # ICONIC red-and-white striped storefront awning over front entrance (-Y)!
    for k in range(7):
        ax = -1.68 + k * 0.56
        add_box(P, (0.56, 1.25, 0.14), (ax, -2.42, 2.98), "picnic_red" if k % 2 == 0 else "cream", rot=(math.radians(24), 0, 0), bevel=0.02)
    # Flanking warm glowing hanging lanterns & arched windows
    for sg in (-1, 1):
        add_box(P, (0.86, 0.18, 0.96), (sg * 1.66, -1.94, 2.02), "sand_dark", bevel=0.03)
        add_box(P, (0.66, 0.22, 0.76), (sg * 1.66, -1.96, 2.02), "amber_glow")
        add_box(P, (0.28, 0.28, 0.38), (sg * 1.10, -2.26, 2.48), "amber_glow", bevel=0.03)
    return merge_parts(P, "StylizedHouse_Desert", flat=True)

def build_stylized_house_antique():
    """Crisp white-marble Greek temple pavilion from island_antique (~5.4w x 4.4d x 5.2h, 4 fluted columns & terracotta roof, front -Y)."""
    P = []
    # 2-step ivory marble temple stylobate plinth
    add_box(P, (5.5, 4.6, 0.26), (0, 0, 0.13), "stone_light", bevel=0.03)
    add_box(P, (5.1, 4.2, 0.26), (0, 0, 0.39), "cream", bevel=0.03)
    # Recessed sanctuary cella walls
    add_box(P, (4.3, 3.1, 3.15), (0, 0.45, 2.08), "cream", bevel=0.04)
    # 4 stately marble portico columns across front (-Y)
    for cx in (-2.05, -0.78, 0.78, 2.05):
        add_box(P, (0.48, 0.48, 0.16), (cx, -1.68, 0.60), "stone_light", bevel=0.02)
        add_cyl(P, 8, 0.20, 0.18, 2.86, (cx, -1.68, 2.08), "cream")
        add_box(P, (0.50, 0.50, 0.18), (cx, -1.68, 3.56), "stone_light", bevel=0.02)
    # Entablature frieze & terracotta pitched gable roof with golden pediment medallion
    add_box(P, (5.4, 4.4, 0.38), (0, 0, 3.82), "cream", bevel=0.03)
    add_box(P, (5.5, 4.5, 0.14), (0, 0, 4.06), "gold", bevel=0.02)
    for side in (-1, 1):
        add_box(P, (3.25, 4.65, 0.26), (side * 1.42, 0, 4.64), "terracotta", rot=(0, side * math.radians(24), 0), bevel=0.04)
    add_box(P, (3.6, 4.1, 0.78), (0, 0, 4.48), "cream", bevel=0.02)
    add_cyl(P, 8, 0.38, 0.38, 0.12, (0, -2.08, 4.58), "gold", rot=(math.pi / 2, 0, 0))
    # Royal-blue arched entrance door on cella front
    add_box(P, (1.46, 0.18, 2.38), (0, -1.08, 1.68), "gold", bevel=0.02)
    add_box(P, (1.22, 0.22, 2.18), (0, -1.10, 1.60), "tent_blue", bevel=0.02)
    return merge_parts(P, "StylizedHouse_Antique", flat=True)

# ---- Variant B Trees & 4 Biome Lesson Houses (for rich handcrafted variety!) ----
def build_stylized_tree_lush_b():
    """Tall sculptural twin-tier sunlit faceted oak (~4.9m tall)."""
    P = []
    add_cyl(P, 6, 0.40, 0.22, 0.48, (0, 0, 0.24), "wood_dark")
    add_cyl(P, 6, 0.24, 0.14, 2.35, (0, 0, 1.55), "wood_warm")
    add_cyl(P, 5, 0.11, 0.06, 0.95, (0.34, 0.16, 2.45), "wood_warm", rot=(-0.18, math.radians(34), 0))
    add_ico(P, 1, 1.05, (0.0, 0.0, 3.85), "lime_bright", scale=(1.02, 1.02, 1.05), rot=(0.4, 0.2, 0.5))
    add_ico(P, 1, 0.88, (-0.68, -0.32, 3.05), "olive_leaf", scale=(1.08, 1.0, 0.86), rot=(0.2, -0.5, 0.3))
    add_ico(P, 1, 0.86, (0.72, 0.28, 3.15), "leaf_bright", scale=(1.08, 1.0, 0.86), rot=(-0.3, 0.4, 0.6))
    add_ico(P, 1, 0.72, (0.08, -0.68, 2.95), "lime_bright", scale=(1.0, 0.95, 0.85), rot=(0.5, 0.1, 0.2))
    return merge_parts(P, "StylizedTree_LushB", flat=True)

def build_stylized_tree_sakura_b():
    """Wide spreading faceted cherry blossom tree with blush & white clusters (~4.2m tall)."""
    P = []
    add_cyl(P, 6, 0.42, 0.22, 0.42, (0, 0, 0.21), "wood_dark")
    add_cyl(P, 6, 0.24, 0.15, 1.75, (-0.06, 0, 1.22), "wood_dark", rot=(0, math.radians(-8), 0))
    add_cyl(P, 5, 0.13, 0.07, 1.25, (0.48, 0.10, 2.02), "wood_dark", rot=(0.1, math.radians(46), 0))
    add_ico(P, 1, 1.06, (-0.38, 0.10, 2.95), "fl_pink", scale=(1.22, 1.15, 0.78), rot=(0.2, 0.5, 0.3))
    add_ico(P, 1, 0.96, (0.86, 0.16, 2.68), "sakura_blm", scale=(1.18, 1.10, 0.76), rot=(-0.2, 0.3, 0.7))
    add_ico(P, 1, 0.80, (0.18, -0.78, 2.74), "cream", scale=(1.08, 1.0, 0.78), rot=(0.4, -0.3, 0.2))
    add_ico(P, 1, 0.78, (0.20, 0.84, 2.78), "sakura_blm", scale=(1.08, 1.0, 0.78), rot=(-0.3, 0.2, 0.5))
    return merge_parts(P, "StylizedTree_SakuraB", flat=True)

def build_stylized_tree_pine_snow_b():
    """Tall slender 4-tier alpine snow spruce (~5.3m tall)."""
    P = []
    add_cyl(P, 6, 0.28, 0.16, 1.35, (0, 0, 0.68), "wood_dark")
    for zc, r, h, rotz in ((1.75, 1.28, 1.45, 0.2), (2.68, 1.06, 1.35, 0.72), (3.55, 0.82, 1.25, 0.45), (4.35, 0.58, 1.15, 0.1)):
        add_cyl(P, 6, r, 0.10, h, (0, 0, zc), "leaf_deep", rot=(0, 0, rotz))
        add_cyl(P, 6, r * 0.72, 0.03, h * 0.65, (0, 0, zc + h * 0.24), "snow", rot=(0, 0, rotz))
    return merge_parts(P, "StylizedTree_PineSnowB", flat=True)

def build_stylized_house_winter_b():
    """Cozy stone-and-timber winter chalet with plaster gable, brick chimney, firewood stack & warm windows."""
    P = []
    add_box(P, (5.2, 4.2, 0.50), (0, 0, 0.25), "stone_mid", bevel=0.04)
    add_box(P, (4.8, 3.8, 1.65), (0, 0, 1.30), "stone_light", bevel=0.05)
    add_box(P, (4.9, 3.9, 1.25), (0, 0, 2.72), "cream", bevel=0.05)
    # Dark half-timber framing beams
    for sx in (-2.44, 0.0, 2.44):
        add_box(P, (0.20, 4.00, 1.28), (sx, 0, 2.72), "wood_dark")
    add_box(P, (5.00, 4.02, 0.18), (0, 0, 2.12), "wood_dark")
    # Cozy snow-draped steep roof + side dormer window
    for side in (-1, 1):
        add_box(P, (3.45, 4.65, 0.32), (side * 1.40, 0, 4.18), "wood_dark", rot=(0, side * math.radians(36), 0), bevel=0.04)
        add_box(P, (3.54, 4.80, 0.34), (side * 1.42, 0, 4.48), "snow", rot=(0, side * math.radians(36), 0), bevel=0.07)
    add_box(P, (0.50, 4.82, 0.30), (0, 0, 5.18), "snow", bevel=0.06)
    add_box(P, (0.74, 0.74, 1.70), (-1.45, 0.72, 4.65), "brick_warm", bevel=0.04)
    add_box(P, (0.88, 0.88, 0.24), (-1.45, 0.72, 5.55), "snow", bevel=0.05)
    # Warm glowing windows & timber front door (-Y)
    add_box(P, (1.38, 0.22, 2.24), (0, -1.92, 1.54), "wood_dark", bevel=0.03)
    add_box(P, (1.12, 0.26, 2.02), (0, -1.94, 1.46), "wood_warm", bevel=0.02)
    add_box(P, (0.48, 0.28, 0.56), (0, -1.95, 1.88), "amber_glow")
    for wx in (-1.52, 1.52):
        add_box(P, (0.94, 0.16, 0.92), (wx, -1.96, 2.74), "wood_dark", bevel=0.02)
        add_box(P, (0.74, 0.20, 0.72), (wx, -1.98, 2.74), "amber_glow")
    # Cozy stacked firewood logs beside the door
    for lz in (0.62, 0.84):
        for lx in (1.35, 1.62, 1.89):
            add_cyl(P, 6, 0.11, 0.11, 0.52, (lx, -2.08, lz), "wood_warm", rot=(math.pi / 2, 0, 0))
    return merge_parts(P, "StylizedHouse_WinterB", flat=True)

def build_stylized_house_sakura_b():
    """Japanese veranda townhouse with curved teal hipped roof, wooden porch & hanging red lanterns."""
    P = []
    add_box(P, (5.4, 4.4, 0.44), (0, 0, 0.22), "stone_mid", bevel=0.04)
    add_box(P, (4.8, 3.6, 2.85), (0, 0.25, 1.84), "cream", bevel=0.04)
    # Front wooden veranda deck & red-lacquer porch columns (-Y)
    add_box(P, (5.1, 1.05, 0.22), (0, -1.95, 0.46), "wood_warm", bevel=0.02)
    for px in (-2.20, -1.05, 1.05, 2.20):
        add_cyl(P, 8, 0.12, 0.12, 2.65, (px, -2.28, 1.86), "lacquer_red")
    # Wide curving tiered teal gable roof
    add_box(P, (6.1, 5.2, 0.30), (0, -0.10, 3.42), "teal_roof", bevel=0.06)
    add_box(P, (5.2, 4.2, 0.48), (0, 0.0, 3.84), "teal_roof", bevel=0.07)
    add_box(P, (4.1, 3.0, 0.56), (0, 0.10, 4.38), "teal_roof", bevel=0.07)
    add_box(P, (3.4, 0.28, 0.24), (0, 0.10, 4.76), "gold", bevel=0.03)
    # Glowing shoji sliding doors & flanking hanging red lanterns
    add_box(P, (2.20, 0.18, 2.20), (0, -1.56, 1.56), "wood_dark", bevel=0.02)
    add_box(P, (1.92, 0.22, 1.96), (0, -1.58, 1.52), "amber_glow")
    add_box(P, (0.08, 0.26, 1.96), (0, -1.59, 1.52), "wood_dark")
    for sg in (-1, 1):
        add_sphere(P, 8, 6, 0.22, (sg * 1.62, -2.26, 2.68), "fl_coral", scale=(0.88, 0.88, 1.25))
        add_sphere(P, 6, 4, 0.12, (sg * 1.62, -2.26, 2.68), "amber_glow")
    return merge_parts(P, "StylizedHouse_SakuraB", flat=True)

def build_stylized_house_desert_b():
    """Golden desert sandstone house with blue-and-white striped awning, terracotta jars & parapet terrace."""
    P = []
    add_box(P, (5.2, 4.2, 0.42), (0, 0, 0.21), "sand_dark", bevel=0.04)
    add_box(P, (4.9, 3.9, 3.35), (0, 0, 2.08), "sand_base", bevel=0.10)
    # Decorative crenelated rooftop parapet blocks
    for sx in (-2.1, -0.7, 0.7, 2.1):
        add_box(P, (0.85, 0.36, 0.42), (sx, -1.85, 3.96), "school_yellow", bevel=0.03)
        add_box(P, (0.85, 0.36, 0.42), (sx, 1.85, 3.96), "school_yellow", bevel=0.03)
    # Rooftop wooden pergola trellis & turquoise dome
    add_box(P, (2.4, 2.1, 0.92), (-1.15, 0.45, 4.20), "school_yellow", bevel=0.05)
    add_sphere(P, 10, 6, 0.92, (-1.15, 0.45, 4.72), "water_cyan", scale=(1.0, 1.0, 0.78))
    # Arched timber entrance door (-Y)
    add_box(P, (1.50, 0.22, 2.34), (0, -1.94, 1.56), "sand_dark", bevel=0.04)
    add_box(P, (1.18, 0.26, 2.08), (0, -1.96, 1.46), "wood_warm", bevel=0.03)
    # Blue-and-white striped bazaar awning!
    for k in range(7):
        ax = -1.68 + k * 0.56
        add_box(P, (0.56, 1.24, 0.14), (ax, -2.42, 2.98), "tent_blue" if k % 2 == 0 else "cream", rot=(math.radians(24), 0, 0), bevel=0.02)
    # Warm windows & terracotta amphora jars beside doorway
    for sg in (-1, 1):
        add_box(P, (0.82, 0.18, 0.92), (sg * 1.68, -1.94, 2.08), "sand_dark", bevel=0.03)
        add_box(P, (0.62, 0.22, 0.72), (sg * 1.68, -1.96, 2.08), "amber_glow")
        add_sphere(P, 8, 6, 0.28, (sg * 1.48, -2.26, 0.68), "terracotta", scale=(0.9, 0.9, 1.25))
    return merge_parts(P, "StylizedHouse_DesertB", flat=True)

def build_stylized_house_antique_b():
    """Ivory marble Greek villa with terracotta hipped roof, golden cornice & twin portico columns."""
    P = []
    add_box(P, (5.4, 4.4, 0.34), (0, 0, 0.17), "stone_light", bevel=0.03)
    add_box(P, (4.8, 3.8, 3.25), (0, 0.15, 1.96), "cream", bevel=0.05)
    # Warm terracotta hipped roof (2 stepped faceted tiers) + golden crown strip
    add_box(P, (5.5, 4.5, 0.22), (0, 0.15, 3.66), "gold", bevel=0.02)
    add_box(P, (5.4, 4.4, 0.46), (0, 0.15, 3.98), "terracotta", bevel=0.06)
    add_box(P, (4.2, 3.2, 0.56), (0, 0.15, 4.46), "terracotta", bevel=0.07)
    add_box(P, (2.9, 1.9, 0.42), (0, 0.15, 4.92), "roof_red", bevel=0.06)
    # Projecting twin-column entrance portico (-Y)
    add_box(P, (2.6, 1.1, 0.26), (0, -2.02, 0.44), "stone_light", bevel=0.02)
    for sg in (-1, 1):
        add_cyl(P, 8, 0.20, 0.18, 2.80, (sg * 1.05, -2.25, 1.96), "cream")
        add_box(P, (0.46, 0.46, 0.18), (sg * 1.05, -2.25, 3.42), "gold", bevel=0.02)
        add_box(P, (0.88, 0.18, 1.12), (sg * 1.66, -1.76, 2.08), "stone_light", bevel=0.02)
        add_box(P, (0.68, 0.22, 0.92), (sg * 1.66, -1.78, 2.08), "bus_glass")
    add_box(P, (2.8, 1.15, 0.26), (0, -2.05, 3.62), "cream", bevel=0.03)
    add_box(P, (1.42, 0.20, 2.32), (0, -1.74, 1.62), "gold", bevel=0.02)
    add_box(P, (1.18, 0.24, 2.12), (0, -1.76, 1.54), "tent_blue", bevel=0.02)
    return merge_parts(P, "StylizedHouse_AntiqueB", flat=True)

# ---- Extra House Variants (C/D per biome — Claude Art Blueprint) ----
def build_stylized_house_winter_c():
    """Nordic Stave Lodge: dark tar-wood walls, stepped double-gable snow roof, dragon finials & amber windows."""
    P = []
    add_box(P, (5.2, 4.2, 0.42), (0, 0, 0.21), "stone_mid", bevel=0.04)
    add_box(P, (4.7, 3.7, 2.60), (0, 0, 1.72), "wood_dark", bevel=0.04)
    # Corner timber trim posts
    for sx in (-2.28, 2.28):
        for sy in (-1.78, 1.78):
            add_box(P, (0.28, 0.28, 2.70), (sx, sy, 1.76), "wood_warm", bevel=0.02)
    # Lower steep snow-capped gable roof
    for sg in (-1, 1):
        add_box(P, (3.1, 4.7, 0.26), (sg * 1.38, 0, 3.68), "wood_dark", rot=(0, sg * math.radians(40), 0), bevel=0.03)
        add_box(P, (3.15, 4.82, 0.22), (sg * 1.40, 0, 3.88), "snow", rot=(0, sg * math.radians(40), 0), bevel=0.04)
    # Upper stave turret gable
    add_box(P, (2.4, 2.2, 1.10), (0, 0.2, 4.45), "wood_dark", bevel=0.03)
    for sg in (-1, 1):
        add_box(P, (1.65, 2.75, 0.22), (sg * 0.68, 0.2, 5.25), "snow", rot=(0, sg * math.radians(44), 0), bevel=0.03)
    # Dragon-head gold ridge finials
    for sy in (-1.25, 1.65):
        add_box(P, (0.20, 0.48, 0.36), (0, sy, 5.82), "gold", rot=(math.radians(-22 if sy < 0 else 22), 0, 0), bevel=0.02)
    # Door & warm glowing windows (-Y front)
    add_box(P, (1.24, 0.22, 2.05), (0, -1.86, 1.44), "wood_warm", bevel=0.03)
    add_box(P, (0.98, 0.26, 1.82), (0, -1.88, 1.36), "bronze_dark", bevel=0.02)
    add_box(P, (0.86, 0.22, 0.64), (0, -0.92, 4.45), "amber_glow")
    for sg in (-1, 1):
        add_box(P, (0.82, 0.18, 0.90), (sg * 1.48, -1.86, 1.88), "ice_trim", bevel=0.02)
        add_box(P, (0.62, 0.22, 0.70), (sg * 1.48, -1.88, 1.88), "amber_glow")
    return merge_parts(P, "StylizedHouse_WinterC", flat=True)

def build_stylized_house_sakura_c():
    """Machiya Two-Storey Townhouse: slate kawara roofs, wood lattice facade, pink noren doorway & bonsai."""
    P = []
    add_box(P, (5.2, 4.2, 0.38), (0, 0, 0.19), "stone_dark", bevel=0.03)
    # Ground floor + narrower upper floor
    add_box(P, (4.7, 3.7, 2.25), (0, 0.05, 1.50), "cream", bevel=0.04)
    add_box(P, (4.4, 3.4, 1.85), (0, 0.15, 3.65), "wood_dark", bevel=0.04)
    # Lower eaves awning & upper slate kawara roof
    add_box(P, (5.3, 1.15, 0.20), (0, -2.05, 2.66), "iron", rot=(math.radians(16), 0, 0), bevel=0.03)
    add_box(P, (5.5, 4.5, 0.32), (0, 0.15, 4.68), "club_wall", bevel=0.05)
    add_box(P, (4.5, 3.5, 0.50), (0, 0.15, 5.06), "iron", bevel=0.06)
    add_box(P, (3.8, 0.28, 0.24), (0, 0.15, 5.42), "gold", bevel=0.02)
    # Recessed pink noren curtains over doorway (-Y)
    add_box(P, (1.56, 0.20, 2.08), (-0.75, -1.80, 1.42), "wood_dark", bevel=0.02)
    add_box(P, (1.32, 0.24, 1.88), (-0.75, -1.82, 1.36), "amber_glow")
    for k in range(3):
        add_box(P, (0.40, 0.08, 0.68), (-1.18 + k * 0.43, -1.98, 2.02), "fl_pink", bevel=0.01)
    # Slatted wooden lattice window + upper glowing shoji
    add_box(P, (1.65, 0.18, 1.30), (1.18, -1.80, 1.58), "amber_glow")
    for k in range(5):
        add_box(P, (0.09, 0.24, 1.34), (0.48 + k * 0.35, -1.84, 1.58), "wood_warm")
    add_box(P, (2.60, 0.20, 1.05), (0, -1.56, 3.65), "amber_glow")
    add_box(P, (0.10, 0.24, 1.08), (0, -1.58, 3.65), "wood_dark")
    # Cute balcony bonsai pot
    add_box(P, (0.46, 0.40, 0.30), (1.72, -1.96, 2.94), "terracotta", bevel=0.02)
    add_ico(P, 1, 0.34, (1.72, -1.96, 3.36), "sakura_blm", scale=(1.1, 0.9, 0.8))
    return merge_parts(P, "StylizedHouse_SakuraC", flat=True)

def build_stylized_house_desert_c():
    """Desert Courtyard Riad: crenellated sandstone parapet, offset turquoise-domed turret & arched tile entry."""
    P = []
    add_box(P, (5.2, 4.2, 0.40), (0, 0, 0.20), "sand_dark", bevel=0.04)
    add_box(P, (4.8, 3.8, 3.15), (0, 0, 1.98), "sand_base", bevel=0.08)
    # Crenellated parapet crenellations
    for sx in (-2.0, -0.68, 0.68, 2.0):
        add_box(P, (0.68, 0.34, 0.38), (sx, -1.78, 3.74), "sand_dark", bevel=0.02)
        add_box(P, (0.68, 0.34, 0.38), (sx, 1.78, 3.74), "sand_dark", bevel=0.02)
    # Offset octagonal minaret turret + glowing cyan/turquoise dome
    add_cyl(P, 8, 1.05, 0.98, 2.05, (1.42, 0.65, 4.20), "sand_base")
    add_cyl(P, 8, 1.12, 1.12, 0.24, (1.42, 0.65, 5.26), "teal_roof")
    add_sphere(P, 8, 5, 0.96, (1.42, 0.65, 5.58), "water_cyan", scale=(1.0, 1.0, 0.95))
    add_cyl(P, 6, 0.14, 0.03, 0.65, (1.42, 0.65, 6.62), "gold")
    # Turquoise-tiled doorway arch (-Y front)
    add_box(P, (1.76, 0.24, 2.52), (-0.35, -1.90, 1.66), "teal_roof", bevel=0.04)
    add_box(P, (1.24, 0.28, 2.12), (-0.35, -1.93, 1.48), "wood_dark", bevel=0.03)
    add_sphere(P, 8, 4, 0.62, (-0.35, -1.93, 2.48), "water_cyan", scale=(1.0, 0.45, 0.72))
    # Glowing amber side window & hanging copper lantern
    add_box(P, (0.94, 0.20, 1.08), (1.38, -1.90, 2.10), "teal_roof", bevel=0.03)
    add_box(P, (0.70, 0.24, 0.84), (1.38, -1.92, 2.10), "amber_glow")
    add_cyl(P, 6, 0.18, 0.14, 0.38, (-1.65, -2.18, 2.65), "amber_glow")
    add_cyl(P, 6, 0.24, 0.08, 0.18, (-1.65, -2.18, 2.92), "copper")
    return merge_parts(P, "StylizedHouse_DesertC", flat=True)

def build_stylized_house_antique_c():
    """Peristyle Greek Villa: 4-column marble portico, terracotta triangular pediment roof & amphorae."""
    P = []
    add_box(P, (5.4, 4.4, 0.26), (0, 0, 0.13), "stone_mid", bevel=0.02)
    add_box(P, (5.1, 4.1, 0.24), (0, 0, 0.38), "stone_light", bevel=0.02)
    add_box(P, (4.6, 3.1, 3.10), (0, 0.45, 2.05), "cream", bevel=0.04)
    # 4 fluted marble portico columns (-Y front)
    for cx in (-1.95, -0.72, 0.72, 1.95):
        add_cyl(P, 8, 0.20, 0.17, 2.96, (cx, -1.68, 1.98), "cream")
        add_box(P, (0.46, 0.46, 0.18), (cx, -1.68, 3.52), "gold", bevel=0.02)
    # Entablature + crisp triangular terracotta pediment roof
    add_box(P, (5.2, 4.3, 0.32), (0, 0.08, 3.76), "stone_light", bevel=0.03)
    add_box(P, (5.28, 4.36, 0.16), (0, 0.08, 3.98), "gold", bevel=0.01)
    for sg in (-1, 1):
        add_box(P, (2.95, 4.55, 0.26), (sg * 1.32, 0.08, 4.56), "terracotta", rot=(0, sg * math.radians(24), 0), bevel=0.03)
    add_box(P, (4.3, 3.7, 0.72), (0, 0.08, 4.38), "cream", bevel=0.03)
    add_cyl(P, 6, 0.36, 0.36, 0.26, (0, -1.88, 4.52), "gold", rot=(math.pi / 2, 0, 0))
    # Doorway & terracotta amphorae
    add_box(P, (1.36, 0.20, 2.28), (0, -1.10, 1.64), "gold", bevel=0.02)
    add_box(P, (1.10, 0.24, 2.08), (0, -1.12, 1.54), "tent_blue", bevel=0.02)
    for sg in (-1, 1):
        add_sphere(P, 8, 5, 0.26, (sg * 1.35, -1.96, 0.78), "terracotta", scale=(0.9, 0.9, 1.3))
    return merge_parts(P, "StylizedHouse_AntiqueC", flat=True)

def build_stylized_house_antique_d():
    """Round Tholos House: 8-sided marble drum, colonnade, gold laurel band & conical bronze-copper dome."""
    P = []
    add_cyl(P, 8, 2.55, 2.55, 0.28, (0, 0, 0.14), "stone_mid")
    add_cyl(P, 8, 2.38, 2.38, 0.24, (0, 0, 0.40), "stone_light")
    # Main octagonal marble drum
    add_cyl(P, 8, 1.92, 1.92, 3.15, (0, 0, 2.10), "cream")
    # 6 perimeter columns (leaving front -Y doorway open)
    for k in range(6):
        ang = math.radians(30 + k * 60)
        cx, cy = math.cos(ang) * 2.14, math.sin(ang) * 2.14
        if cy < -1.6 and abs(cx) < 0.9:
            continue
        add_cyl(P, 8, 0.16, 0.14, 3.05, (cx, cy, 2.04), "cream")
        add_box(P, (0.38, 0.38, 0.16), (cx, cy, 3.60), "gold", bevel=0.02)
    # Laurel frieze & conical faceted bronze-copper roof + amber oculus finial
    add_cyl(P, 8, 2.42, 2.42, 0.30, (0, 0, 3.82), "stone_light")
    add_cyl(P, 8, 2.48, 2.48, 0.16, (0, 0, 4.04), "gold")
    add_cyl(P, 8, 2.56, 0.48, 1.55, (0, 0, 4.86), "copper")
    add_cyl(P, 8, 0.56, 0.42, 0.36, (0, 0, 5.76), "gold")
    add_ico(P, 1, 0.30, (0, 0, 6.14), "amber_glow")
    # Front arched doorway (-Y)
    add_box(P, (1.42, 0.36, 2.26), (0, -1.88, 1.65), "gold", bevel=0.03)
    add_box(P, (1.14, 0.42, 2.02), (0, -1.92, 1.54), "tent_blue", bevel=0.02)
    return merge_parts(P, "StylizedHouse_AntiqueD", flat=True)

# ---- All 4 Biome Entry Gates + Boss Gate (walkway along Y, pillars at +-X) ----
def build_stylized_gate_winter():
    """Nordic timber & snowstone gate with glowing ice-blue rune keystone (clear width >= 4.8m)."""
    P = []
    for sg in (-1, 1):
        px = sg * 3.10
        add_box(P, (1.35, 1.35, 0.50), (px, 0, 0.25), "stone_dark", bevel=0.05)
        add_box(P, (1.05, 1.05, 4.40), (px, 0, 2.65), "wood_dark", bevel=0.05)
        add_box(P, (1.28, 1.28, 0.30), (px, 0, 4.95), "stone_mid", bevel=0.04)
        # Snow-capped Nordic gable topper on each pillar
        add_cyl(P, 4, 0.92, 0.14, 1.10, (px, 0, 5.65), "snow", rot=(0, 0, math.pi / 4))
        add_box(P, (0.36, 0.36, 0.48), (px - sg * 0.62, 0, 3.65), "ice_glow", bevel=0.03)
    # Crossbeam lintel & ice-blue glowing rune keystone
    add_box(P, (6.80, 0.88, 0.72), (0, 0, 4.82), "wood_warm", bevel=0.05)
    add_box(P, (7.05, 1.02, 0.32), (0, 0, 5.32), "snow", bevel=0.05)
    add_ico(P, 1, 0.56, (0, 0, 5.65), "ice_glow", scale=(0.85, 0.55, 1.15))
    return merge_parts(P, "StylizedGate_Winter", flat=True)

def build_stylized_gate_sakura():
    """Vermilion Japanese Torii gate with dark curved kasagi beam, gold plaque & hanging lanterns."""
    P = []
    for sg in (-1, 1):
        px = sg * 2.45
        add_cyl(P, 8, 0.56, 0.48, 0.58, (px, 0, 0.29), "charcoal")
        add_cyl(P, 8, 0.34, 0.29, 4.95, (px, 0, 3.04), "lacquer_red")
        # Hanging lantern inside each pillar
        add_sphere(P, 8, 5, 0.28, (sg * 1.92, 0, 3.72), "amber_glow", scale=(0.88, 0.88, 1.22))
        add_cyl(P, 8, 0.22, 0.22, 0.10, (sg * 1.92, 0, 4.06), "charcoal")
    # Lower nuki tie-beam & upper sweeping kasagi lintel
    add_box(P, (6.10, 0.34, 0.38), (0, 0, 4.35), "lacquer_red", bevel=0.03)
    add_box(P, (6.70, 0.58, 0.46), (0, 0, 5.38), "lacquer_red", bevel=0.04)
    add_box(P, (7.25, 0.76, 0.34), (0, 0, 5.76), "charcoal", bevel=0.05)
    for sg in (-1, 1):
        add_box(P, (0.95, 0.76, 0.34), (sg * 3.65, 0, 5.95), "charcoal", rot=(0, sg * math.radians(-18), 0), bevel=0.04)
    # Center golden plaque
    add_box(P, (0.68, 0.42, 0.86), (0, 0, 4.86), "gold", bevel=0.03)
    return merge_parts(P, "StylizedGate_Sakura", flat=True)

def build_stylized_gate_desert():
    """Arabian sandstone fortress gate with twin towers, turquoise horseshoe arch & gold sun crest."""
    P = []
    for sg in (-1, 1):
        px = sg * 3.80
        add_box(P, (2.20, 1.60, 0.46), (px, 0, 0.23), "sand_dark", bevel=0.04)
        add_box(P, (1.95, 1.40, 5.20), (px, 0, 3.04), "sand_base", bevel=0.08)
        # Crenellated tower crown + turquoise band
        add_box(P, (2.06, 1.50, 0.28), (px, 0, 5.20), "water_cyan", bevel=0.03)
        for mx in (-0.65, 0.65):
            for my in (-0.48, 0.48):
                add_box(P, (0.48, 0.42, 0.46), (px + mx, my, 5.86), "sand_dark", bevel=0.03)
        add_cyl(P, 6, 0.22, 0.16, 0.42, (px - sg * 1.06, 0, 3.70), "amber_glow")
    # Arch connecting beam + gold sun glyph
    add_box(P, (5.80, 1.18, 1.10), (0, 0, 4.95), "sand_base", bevel=0.06)
    add_box(P, (5.40, 1.24, 0.24), (0, 0, 4.50), "teal_roof", bevel=0.02)
    add_box(P, (5.85, 1.24, 0.26), (0, 0, 5.60), "sand_dark", bevel=0.03)
    add_ico(P, 1, 0.50, (0, 0, 5.15), "gold", scale=(1.0, 0.55, 1.0))
    return merge_parts(P, "StylizedGate_Desert", flat=True)

def build_stylized_gate_antique():
    """Greek marble triumphal arch with fluted piers, gold frieze & terracotta pediment crown."""
    P = []
    for sg in (-1, 1):
        px = sg * 2.40
        add_box(P, (1.35, 1.25, 0.48), (px, 0, 0.24), "stone_mid", bevel=0.03)
        add_box(P, (1.06, 1.00, 4.25), (px, 0, 2.58), "cream", bevel=0.04)
        add_cyl(P, 8, 0.22, 0.20, 4.10, (px - sg * 0.48, 0, 2.52), "stone_light")
        add_box(P, (1.26, 1.20, 0.28), (px, 0, 4.82), "gold", bevel=0.02)
    # Marble architrave + golden frieze + terracotta pediment
    add_box(P, (6.20, 1.18, 0.68), (0, 0, 5.26), "cream", bevel=0.04)
    add_box(P, (6.36, 1.24, 0.20), (0, 0, 5.66), "gold", bevel=0.02)
    for sg in (-1, 1):
        add_box(P, (3.35, 1.32, 0.24), (sg * 1.50, 0, 6.24), "terracotta", rot=(0, sg * math.radians(18), 0), bevel=0.03)
    add_cyl(P, 8, 0.44, 0.44, 0.34, (0, 0, 5.95), "gold", rot=(math.pi / 2, 0, 0))
    return merge_parts(P, "StylizedGate_Antique", flat=True)

def build_stylized_boss_gate():
    """Obsidian faceted Boss Battle Arch with glowing magenta energy crystals (clear frame at z=6.18 for boss face)."""
    P = []
    for sg in (-1, 1):
        px = sg * 2.85
        add_box(P, (1.50, 1.50, 0.56), (px, 0, 0.28), "charcoal", bevel=0.06)
        add_box(P, (1.12, 1.12, 5.25), (px, 0, 3.16), "obsidian", bevel=0.06)
        # Glowing vertical energy veins & shoulder crystal spikes
        add_box(P, (0.24, 1.18, 4.20), (px, 0, 3.10), "pink_glow")
        add_ico(P, 1, 0.48, (px, 0, 6.28), "violet_glow", scale=(0.85, 0.85, 1.45))
        add_ico(P, 1, 0.36, (px - sg * 0.62, 0, 4.85), "pink_glow", scale=(0.7, 0.7, 1.1))
    # Crown beam bridging pillars
    add_box(P, (6.65, 1.04, 0.78), (0, 0, 6.12), "obsidian", bevel=0.06)
    add_box(P, (6.85, 1.14, 0.20), (0, 0, 6.58), "pink_glow", bevel=0.02)
    add_box(P, (5.40, 1.12, 0.16), (0, 0, 5.66), "violet_glow")
    return merge_parts(P, "StylizedBossGate", flat=True)

# ---- All 14 Unified Surrounding World Props (replacing legacy mismatched iqaPut models) ----
def build_stylized_bench():
    """Park bench: warm timber slats + dark navy-iron armrests & faceted legs."""
    P = []
    for sx in (-0.70, 0.70):
        add_box(P, (0.12, 0.54, 0.44), (sx, 0, 0.22), "iron", bevel=0.01)
        add_box(P, (0.12, 0.10, 0.54), (sx, 0.24, 0.66), "iron", rot=(math.radians(-12), 0, 0), bevel=0.01)
        add_box(P, (0.12, 0.48, 0.08), (sx, 0.02, 0.62), "club_trim", bevel=0.01)
    for sy in (-0.18, 0.02, 0.20):
        add_box(P, (1.66, 0.15, 0.07), (0, sy, 0.46), "wood_warm", bevel=0.01)
    for sz, sy in ((0.68, 0.26), (0.86, 0.30)):
        add_box(P, (1.66, 0.07, 0.14), (0, sy, sz), "wood_light", rot=(math.radians(-12), 0, 0), bevel=0.01)
    return merge_parts(P, "StylizedBench", flat=True)

def build_stylized_school_lamp():
    """Stylized school courtyard street lamp: octagonal navy-iron post, golden collar & glowing amber hood."""
    P = []
    add_cyl(P, 6, 0.28, 0.22, 0.38, (0, 0, 0.19), "stone_mid")
    add_cyl(P, 6, 0.14, 0.09, 2.38, (0, 0, 1.56), "club_wall")
    add_cyl(P, 6, 0.18, 0.18, 0.14, (0, 0, 2.66), "school_yellow")
    add_cyl(P, 6, 0.22, 0.32, 0.52, (0, 0, 2.98), "amber_glow")
    add_cyl(P, 6, 0.42, 0.08, 0.26, (0, 0, 3.36), "club_wall")
    add_ico(P, 1, 0.10, (0, 0, 3.54), "school_yellow")
    return merge_parts(P, "StylizedSchoolLamp", flat=True)

def build_stylized_slide():
    """Vibrant school playground slide: navy frame, bright yellow deck & sleek cyan-blue chute."""
    P = []
    # Support tower & platform
    for sx in (-0.52, 0.52):
        for sy in (-1.15, -0.35):
            add_cyl(P, 6, 0.08, 0.08, 1.95, (sx, sy, 0.98), "club_wall")
    add_box(P, (1.20, 0.96, 0.16), (0, -0.75, 1.65), "school_yellow", bevel=0.02)
    # Ladder steps at back (-Y)
    for k in range(5):
        add_box(P, (0.96, 0.12, 0.08), (0, -1.25 - k * 0.16, 1.40 - k * 0.28), "fl_coral", bevel=0.01)
    # Side guard rails
    for sx in (-0.56, 0.56):
        add_box(P, (0.08, 0.96, 0.46), (sx, -0.75, 1.96), "fl_coral", bevel=0.01)
    # Sloped slide chute (+Y)
    add_box(P, (0.94, 2.35, 0.12), (0, 0.72, 0.92), "tent_blue", rot=(math.radians(-35), 0, 0), bevel=0.02)
    for sx in (-0.48, 0.48):
        add_box(P, (0.10, 2.38, 0.24), (sx, 0.72, 1.00), "school_yellow", rot=(math.radians(-35), 0, 0), bevel=0.02)
    return merge_parts(P, "StylizedSlide", flat=True)

def build_stylized_hoop():
    """Stylized basketball hoop: navy stanchion, crisp cream/blue backboard, coral rim & faceted net."""
    P = []
    add_box(P, (0.58, 0.58, 0.26), (0, 0, 0.13), "stone_mid", bevel=0.02)
    add_cyl(P, 6, 0.11, 0.09, 2.95, (0, 0, 1.68), "club_wall")
    add_box(P, (0.12, 0.52, 0.12), (0, -0.26, 2.98), "club_wall", bevel=0.01)
    add_box(P, (1.62, 0.10, 1.08), (0, -0.52, 3.16), "cream", bevel=0.02)
    add_box(P, (1.46, 0.12, 0.92), (0, -0.53, 3.16), "tent_blue")
    add_box(P, (0.58, 0.14, 0.44), (0, -0.54, 3.04), "cream")
    add_cyl(P, 8, 0.28, 0.28, 0.07, (0, -0.84, 2.78), "fl_coral")
    add_cyl(P, 8, 0.24, 0.15, 0.42, (0, -0.84, 2.54), "snow")
    return merge_parts(P, "StylizedHoop", flat=True)

def build_stylized_lighthouse():
    """Iconic striped coastal lighthouse: red & cream octagonal tiers, iron gallery & glowing beacon."""
    P = []
    add_cyl(P, 8, 1.85, 1.72, 0.55, (0, 0, 0.28), "stone_mid")
    bands = [(0.55, 1.70, 1.56, 1.38, "cream"), (1.70, 2.95, 1.38, 1.22, "lacquer_red"),
             (2.95, 4.20, 1.22, 1.08, "cream"), (4.20, 5.45, 1.08, 0.94, "lacquer_red")]
    for z0, z1, r1, r2, sw in bands:
        add_cyl(P, 8, r1, r2, z1 - z0, (0, 0, (z0 + z1) / 2), sw)
    # Balcony gallery, glowing glass beacon & domed red cap
    add_cyl(P, 8, 1.32, 1.22, 0.26, (0, 0, 5.58), "iron")
    add_cyl(P, 8, 0.84, 0.84, 1.08, (0, 0, 6.24), "amber_glow")
    add_cyl(P, 8, 1.18, 0.12, 0.95, (0, 0, 7.22), "lacquer_red")
    add_ico(P, 1, 0.18, (0, 0, 7.80), "gold")
    add_box(P, (0.76, 0.28, 1.35), (0, -1.52, 1.18), "wood_dark", bevel=0.02)
    return merge_parts(P, "StylizedLighthouse", flat=True)

def build_stylized_well_winter():
    """Nordic stone-and-log well with overhanging snow-draped gable roof."""
    P = []
    add_cyl(P, 8, 1.05, 0.98, 0.92, (0, 0, 0.46), "stone_mid")
    add_cyl(P, 8, 0.82, 0.82, 0.12, (0, 0, 0.82), "ice_crystal")
    for sg in (-1, 1):
        add_box(P, (0.16, 0.16, 1.65), (sg * 0.86, 0, 1.62), "wood_dark", bevel=0.01)
        add_box(P, (1.28, 1.62, 0.16), (sg * 0.52, 0, 2.52), "wood_warm", rot=(0, sg * math.radians(34), 0), bevel=0.02)
        add_box(P, (1.32, 1.72, 0.16), (sg * 0.52, 0, 2.68), "snow", rot=(0, sg * math.radians(34), 0), bevel=0.03)
    add_cyl(P, 6, 0.16, 0.14, 0.30, (0, 0, 1.48), "wood_warm")
    return merge_parts(P, "StylizedWell_Winter", flat=True)

def build_stylized_well_desert():
    """Sandstone & turquoise tiled desert well with brass canopy & glowing oasis water."""
    P = []
    add_cyl(P, 8, 1.12, 1.06, 0.88, (0, 0, 0.44), "sand_base")
    add_cyl(P, 8, 1.16, 1.16, 0.16, (0, 0, 0.92), "water_cyan")
    add_cyl(P, 8, 0.88, 0.88, 0.10, (0, 0, 0.84), "cyan_glow")
    for sg in (-1, 1):
        add_cyl(P, 6, 0.10, 0.10, 1.55, (sg * 0.92, 0, 1.68), "copper")
    add_box(P, (2.25, 1.45, 0.18), (0, 0, 2.48), "teal_roof", bevel=0.04)
    add_sphere(P, 8, 4, 0.65, (0, 0, 2.66), "gold", scale=(1.1, 0.8, 0.55))
    return merge_parts(P, "StylizedWell_Desert", flat=True)

def build_stylized_pagoda():
    """Three-tier vermilion & teal faceted Japanese pagoda with golden spire."""
    P = []
    add_box(P, (4.4, 4.4, 0.42), (0, 0, 0.21), "stone_mid", bevel=0.04)
    tiers = [(0.42, 1.85, 3.3, 4.4), (2.20, 1.55, 2.5, 3.6), (3.70, 1.30, 1.8, 2.8)]
    for z0, h, wb, wr in tiers:
        add_box(P, (wb, wb, h), (0, 0, z0 + h / 2), "cream", bevel=0.03)
        for sx in (-wb / 2, wb / 2):
            for sy in (-wb / 2, wb / 2):
                add_cyl(P, 6, 0.12, 0.12, h, (sx, sy, z0 + h / 2), "lacquer_red")
        add_box(P, (wr, wr, 0.28), (0, 0, z0 + h + 0.12), "teal_roof", bevel=0.05)
        add_box(P, (wr * 0.78, wr * 0.78, 0.26), (0, 0, z0 + h + 0.36), "teal_roof", bevel=0.05)
    # Golden spire finial + warm shoji door
    add_cyl(P, 6, 0.16, 0.04, 1.35, (0, 0, 6.08), "gold")
    add_box(P, (1.10, 0.16, 1.55), (0, -1.68, 1.22), "amber_glow")
    return merge_parts(P, "StylizedPagoda", flat=True)

def build_stylized_stone_lantern():
    """Sculpted Japanese Toro stone lantern with warm glowing amber core."""
    P = []
    add_cyl(P, 6, 0.46, 0.38, 0.26, (0, 0, 0.13), "stone_dark")
    add_cyl(P, 6, 0.20, 0.17, 0.92, (0, 0, 0.72), "stone_mid")
    add_cyl(P, 6, 0.44, 0.36, 0.20, (0, 0, 1.24), "stone_mid")
    add_cyl(P, 6, 0.28, 0.28, 0.42, (0, 0, 1.54), "amber_glow")
    add_cyl(P, 6, 0.62, 0.14, 0.34, (0, 0, 1.92), "stone_dark")
    add_ico(P, 1, 0.12, (0, 0, 2.14), "stone_mid")
    return merge_parts(P, "StylizedStoneLantern", flat=True)

def build_stylized_brazier():
    """Sculpted bronze & gold tripod brazier bowl (pairs with live 3D fire3)."""
    P = []
    add_cyl(P, 6, 0.52, 0.42, 0.20, (0, 0, 0.10), "stone_mid")
    for k in range(3):
        a = k * math.tau / 3
        add_cyl(P, 6, 0.08, 0.07, 1.05, (math.cos(a) * 0.30, math.sin(a) * 0.30, 0.68), "bronze_dark")
    add_cyl(P, 8, 0.34, 0.58, 0.46, (0, 0, 1.32), "bronze_dark")
    add_cyl(P, 8, 0.62, 0.62, 0.10, (0, 0, 1.56), "gold")
    add_cyl(P, 8, 0.48, 0.48, 0.10, (0, 0, 1.52), "ember_glow")
    return merge_parts(P, "StylizedBrazier", flat=True)

def build_stylized_snowman():
    """Cute faceted 3-tier snowman with carrot nose, blue scarf, coal buttons & top hat."""
    P = []
    add_ico(P, 1, 0.62, (0, 0, 0.56), "snow", scale=(1.05, 1.05, 0.92))
    add_ico(P, 1, 0.46, (0, 0, 1.24), "snow")
    add_ico(P, 1, 0.34, (0, 0, 1.78), "snow")
    # Blue scarf + carrot nose + top hat
    add_cyl(P, 8, 0.38, 0.38, 0.14, (0, 0, 1.54), "tent_blue")
    add_cyl(P, 6, 0.08, 0.01, 0.34, (0, -0.44, 1.78), "pumpkin", rot=(math.pi / 2, 0, 0))
    add_cyl(P, 8, 0.42, 0.42, 0.08, (0, 0, 2.08), "charcoal")
    add_cyl(P, 8, 0.26, 0.28, 0.38, (0, 0, 2.30), "charcoal")
    add_cyl(P, 8, 0.28, 0.28, 0.09, (0, 0, 2.15), "lacquer_red")
    for bz in (1.06, 1.26, 1.42):
        add_ico(P, 0, 0.06, (0, -0.45, bz), "charcoal")
    return merge_parts(P, "StylizedSnowman", flat=True)

def build_stylized_bit_statue():
    """Heroic golden faceted Bit statue on a 2-tier marble-and-gold honor pedestal."""
    P = []
    # Two-tier marble & gold honor pedestal
    add_cyl(P, 8, 1.35, 1.25, 0.38, (0, 0, 0.19), "stone_light")
    add_cyl(P, 8, 1.06, 0.98, 0.44, (0, 0, 0.60), "stone_mid")
    add_cyl(P, 8, 1.04, 1.04, 0.10, (0, 0, 0.85), "gold")
    # Legs & boots
    for sg in (-1, 1):
        add_box(P, (0.34, 0.46, 0.36), (sg * 0.32, 0, 1.08), "copper", bevel=0.04)
    # Torso + glowing chest emblem
    add_box(P, (1.08, 0.78, 1.05), (0, 0, 1.76), "gold", bevel=0.08)
    add_box(P, (0.48, 0.12, 0.44), (0, -0.40, 1.76), "cyan_glow", bevel=0.02)
    # Waving arms (left down, right raised!)
    add_box(P, (0.28, 0.28, 0.82), (-0.74, 0, 1.68), "copper", rot=(0, math.radians(14), 0), bevel=0.04)
    add_box(P, (0.28, 0.28, 0.88), (0.76, -0.08, 2.14), "copper", rot=(math.radians(-18), math.radians(-30), 0), bevel=0.04)
    # Iconic Bit monitor head + glowing cyan eyes + antenna orb
    add_box(P, (1.16, 0.92, 0.96), (0, 0, 2.82), "gold", bevel=0.09)
    add_box(P, (0.94, 0.12, 0.68), (0, -0.45, 2.82), "glass_dark", bevel=0.02)
    for sg in (-1, 1):
        add_box(P, (0.18, 0.14, 0.24), (sg * 0.22, -0.47, 2.86), "cyan_glow")
    add_cyl(P, 6, 0.05, 0.05, 0.48, (0, 0, 3.52), "stone_light")
    add_ico(P, 1, 0.19, (0, 0, 3.84), "amber_glow")
    return merge_parts(P, "StylizedBitStatue", flat=True)

def build_stylized_bamboo():
    """Faceted segmented emerald bamboo grove cluster."""
    P = []
    stalks = [(-0.48, -0.18, 3.4, 0.08, 0.06), (0.05, 0.12, 3.9, -0.05, 0.05),
              (0.52, -0.14, 3.1, -0.09, -0.06), (-0.18, 0.42, 2.8, 0.06, -0.08),
              (0.36, 0.34, 3.5, -0.06, 0.07)]
    for sx, sy, h, rx, ry in stalks:
        add_cyl(P, 6, 0.09, 0.07, h, (sx, sy, h / 2), "leaf_bright", rot=(rx, ry, 0))
        add_ico(P, 1, 0.42, (sx + ry * 1.4, sy - rx * 1.4, h - 0.15), "lime_bright", scale=(1.2, 0.9, 0.55))
    return merge_parts(P, "StylizedBamboo", flat=True)

def build_stylized_sakura_fountain():
    """Zen stone basin fountain with bamboo spout, glowing turquoise water & floating sakura petals."""
    P = []
    add_cyl(P, 8, 1.38, 1.32, 0.42, (0, 0, 0.21), "stone_mid")
    add_cyl(P, 8, 1.18, 1.18, 0.14, (0, 0, 0.42), "water_cyan")
    add_cyl(P, 6, 0.32, 0.26, 0.85, (0, 0.78, 0.66), "stone_dark")
    add_cyl(P, 6, 0.07, 0.06, 0.72, (0, 0.45, 0.98), "leaf_bright", rot=(math.radians(72), 0, 0))
    for px, py in ((-0.45, -0.35), (0.52, -0.18), (0.12, 0.22)):
        add_ico(P, 0, 0.16, (px, py, 0.52), "sakura_blm", scale=(1.1, 1.1, 0.25))
    return merge_parts(P, "StylizedSakuraFountain", flat=True)

def build_stylized_swing_frame():
    """Colorful A-frame school playground swing structure (open center for animated seats at x=+-0.6, z=2.55)."""
    P = []
    # Splayed A-frame legs on left & right (x = +-1.48, splayed along Y +-0.68 at base -> 0 at top z=2.66)
    for sx in (-1.48, 1.48):
        for sy in (-1, 1):
            add_cyl(P, 6, 0.16, 0.14, 0.14, (sx, sy * 0.68, 0.07), "stone_light")
            add_cyl(P, 6, 0.075, 0.068, 2.74, (sx, sy * 0.34, 1.34), "tent_blue", rot=(sy * math.radians(14.5), 0, 0))
        # Mid-height yellow horizontal A-frame brace bar
        add_cyl(P, 6, 0.052, 0.052, 0.96, (sx, 0, 0.92), "school_yellow", rot=(math.pi / 2, 0, 0))
        # Top joint cap & corner gusset
        add_box(P, (0.24, 0.24, 0.24), (sx, 0, 2.66), "school_yellow", bevel=0.03)
        add_cyl(P, 6, 0.05, 0.05, 0.56, (sx - (0.20 if sx > 0 else -0.20), 0, 2.44), "lacquer_red",
                rot=(0, math.radians(45 if sx > 0 else -45), 0))
    # Heavy top crossbar + decorative end finials
    add_cyl(P, 8, 0.088, 0.088, 3.34, (0, 0, 2.66), "tent_blue", rot=(0, math.pi / 2, 0))
    for sx in (-1.72, 1.72):
        add_ico(P, 1, 0.13, (sx, 0, 2.66), "lacquer_red")
    # 4 iron swing mounting brackets aligned to live seats at x = -0.6+-0.22 and +0.6+-0.22
    for hx in (-0.82, -0.38, 0.38, 0.82):
        add_box(P, (0.08, 0.14, 0.16), (hx, 0, 2.57), "iron", bevel=0.01)
    return merge_parts(P, "StylizedSwingFrame", flat=True)

def build_stylized_sandbox():
    """Timber-framed playground sandbox with corner seats, faceted sandcastle, red bucket & yellow shovel."""
    P = []
    # Warm sand base fill
    add_box(P, (3.44, 3.44, 0.16), (0, 0, 0.08), "sand_base")
    # 4 beveled timber walls
    for dy in (-1.72, 1.72):
        add_box(P, (3.66, 0.22, 0.34), (0, dy, 0.17), "wood_warm", bevel=0.025)
        add_box(P, (3.70, 0.26, 0.07), (0, dy, 0.35), "wood_light", bevel=0.015)
    for dx in (-1.72, 1.72):
        add_box(P, (0.22, 3.24, 0.34), (dx, 0, 0.17), "wood_warm", bevel=0.025)
        add_box(P, (0.26, 3.28, 0.07), (dx, 0, 0.35), "wood_light", bevel=0.015)
    # 4 triangular/diamond corner benches
    for sx in (-1.45, 1.45):
        for sy in (-1.45, 1.45):
            add_box(P, (0.58, 0.58, 0.09), (sx, sy, 0.36), "school_yellow", rot=(0, 0, math.pi / 4), bevel=0.02)
    # Sculpted soft sand dunes
    add_ico(P, 1, 0.62, (0.52, 0.42, 0.16), "sand_base", scale=(1.4, 1.2, 0.32))
    add_ico(P, 1, 0.48, (-0.68, -0.58, 0.14), "sand_dark", scale=(1.2, 1.1, 0.26))
    # Faceted Sandcastle keep + 4 corner turrets + red flag!
    cx, cy = 0.52, 0.36
    add_box(P, (0.72, 0.72, 0.44), (cx, cy, 0.38), "sand_base", bevel=0.03)
    add_box(P, (0.42, 0.42, 0.32), (cx, cy, 0.74), "sand_dark", bevel=0.02)
    add_cyl(P, 6, 0.28, 0.02, 0.32, (cx, cy, 1.04), "sand_base")
    for tx in (-0.34, 0.34):
        for ty in (-0.34, 0.34):
            add_cyl(P, 6, 0.14, 0.12, 0.56, (cx + tx, cy + ty, 0.44), "sand_dark")
            add_cyl(P, 6, 0.17, 0.02, 0.22, (cx + tx, cy + ty, 0.82), "sand_base")
    # Tiny flagpole on central keep
    add_cyl(P, 5, 0.018, 0.015, 0.34, (cx, cy, 1.28), "wood_dark")
    add_box(P, (0.24, 0.03, 0.14), (cx + 0.12, cy, 1.38), "lacquer_red")
    # Play bucket (red) + shovel (yellow) + beach ball (blue/cream)
    add_cyl(P, 8, 0.14, 0.19, 0.28, (-0.72, -0.55, 0.30), "picnic_red")
    add_cyl(P, 8, 0.20, 0.20, 0.04, (-0.72, -0.55, 0.44), "school_yellow")
    add_box(P, (0.06, 0.36, 0.04), (-0.32, -0.78, 0.24), "school_yellow", rot=(0.25, 0, 0.45))
    add_box(P, (0.14, 0.18, 0.03), (-0.23, -0.96, 0.20), "tent_blue", rot=(0.25, 0, 0.45))
    add_ico(P, 1, 0.22, (-0.88, 0.78, 0.34), "tent_blue")
    add_cyl(P, 8, 0.23, 0.23, 0.09, (-0.88, 0.78, 0.34), "cream", rot=(0.4, 0.5, 0))
    return merge_parts(P, "StylizedSandbox", flat=True)

def build_stylized_bus_stop():
    """Modern school bus stop shelter facing -X (towards bus) with glass wall, bench, schedule & sign pole."""
    P = []
    # Stone curb platform
    add_box(P, (1.85, 3.45, 0.12), (0.05, 0, 0.06), "stone_light", bevel=0.03)
    # 4 sleek dark iron columns with yellow base collars
    for dx in (-0.52, 0.54):
        for dy in (-1.28, 1.28):
            add_cyl(P, 6, 0.09, 0.08, 0.24, (dx, dy, 0.22), "school_yellow")
            add_cyl(P, 6, 0.058, 0.058, 2.38, (dx, dy, 1.38), "iron")
    # Curved/sloped modern blue roof canopy + yellow front fascia + warm LED strip
    add_box(P, (1.68, 3.16, 0.16), (0.0, 0, 2.58), "tent_blue", rot=(0, math.radians(-7), 0), bevel=0.04)
    add_box(P, (1.52, 2.98, 0.08), (0.02, 0, 2.68), "teal_roof", rot=(0, math.radians(-7), 0), bevel=0.02)
    add_box(P, (0.10, 3.18, 0.18), (-0.82, 0, 2.48), "school_yellow", bevel=0.02)
    add_box(P, (0.14, 2.40, 0.05), (-0.12, 0, 2.48), "amber_glow")
    # Back tinted glass wind-screen (+X side) + iron mullions + side half-pane
    add_box(P, (0.05, 2.52, 1.98), (0.56, 0, 1.44), "bus_glass")
    for my in (-0.42, 0.42):
        add_box(P, (0.08, 0.06, 2.02), (0.56, my, 1.44), "iron")
    add_box(P, (0.98, 0.05, 1.98), (0.04, 1.28, 1.44), "bus_glass")
    # Framed school route timetable display on back glass
    add_box(P, (0.09, 0.78, 0.96), (0.50, -0.78, 1.56), "iron", bevel=0.015)
    add_box(P, (0.10, 0.66, 0.84), (0.48, -0.78, 1.56), "cream")
    add_box(P, (0.11, 0.54, 0.14), (0.47, -0.78, 1.82), "tent_blue")
    for ry in (1.60, 1.46, 1.32):
        add_box(P, (0.11, 0.48, 0.06), (0.47, -0.78, ry), "tent_orange")
    # Slatted wooden waiting bench inside shelter
    for by in (-0.75, 0.75):
        add_box(P, (0.46, 0.08, 0.44), (0.18, by, 0.32), "iron")
    add_box(P, (0.48, 2.05, 0.09), (0.16, 0, 0.56), "wood_light", bevel=0.02)
    add_box(P, (0.08, 2.05, 0.28), (0.38, 0, 0.84), "wood_warm", rot=(0, math.radians(-10), 0), bevel=0.02)
    # Small green-teal litter bin beside south end
    add_cyl(P, 8, 0.22, 0.25, 0.62, (0.18, -1.52, 0.42), "teal_roof")
    add_cyl(P, 8, 0.26, 0.26, 0.08, (0.18, -1.52, 0.74), "iron")
    # Iconic bus-stop sign pole at (-0.40, +2.15) (Game dz = -2.15)
    px, py = -0.40, 2.15
    add_cyl(P, 6, 0.14, 0.12, 0.16, (px, py, 0.08), "stone_mid")
    add_cyl(P, 6, 0.055, 0.05, 2.75, (px, py, 1.42), "iron")
    add_box(P, (0.09, 0.72, 0.72), (px, py, 2.52), "school_yellow", bevel=0.03)
    add_box(P, (0.11, 0.54, 0.54), (px, py, 2.52), "club_wall")
    # Crisp miniature bus icon silhouette on both faces of sign
    add_box(P, (0.13, 0.34, 0.26), (px, py, 2.55), "school_yellow")
    add_box(P, (0.14, 0.26, 0.11), (px, py, 2.61), "bus_glass")
    for ly in (-0.10, 0.10):
        add_box(P, (0.14, 0.07, 0.06), (px, py + ly, 2.47), "cyan_glow")
    return merge_parts(P, "StylizedBusStop", flat=True)

def build_stylized_garden_well():
    """Charming cobblestone village garden well with tiled pitched roof, crank axle & hanging bucket."""
    P = []
    # Stepped cobblestone base + rim + recessed sparkling water
    add_cyl(P, 8, 1.06, 1.00, 0.22, (0, 0, 0.11), "stone_dark")
    add_cyl(P, 8, 0.94, 0.90, 0.68, (0, 0, 0.56), "stone_mid")
    add_cyl(P, 8, 1.00, 0.98, 0.14, (0, 0, 0.94), "stone_light")
    add_cyl(P, 8, 0.76, 0.76, 0.08, (0, 0, 0.88), "water_cyan")
    add_cyl(P, 8, 0.44, 0.44, 0.04, (0, 0, 0.92), "cyan_glow")
    # Accent protruding cobblestones + mossy flower tuft
    for k in range(6):
        a = k * math.tau / 6 + 0.3
        add_box(P, (0.28, 0.16, 0.22), (math.cos(a) * 0.92, math.sin(a) * 0.92, 0.48 + (k % 2) * 0.22),
                "stone_light" if k % 2 else "stone_dark", rot=(0, 0, a + math.pi / 2), bevel=0.02)
    add_ico(P, 1, 0.20, (0.78, -0.62, 0.18), "leaf_bright", scale=(1.2, 1.0, 0.7))
    add_ico(P, 0, 0.10, (0.86, -0.68, 0.30), "fl_gold")
    # Two timber roof posts + angled knee braces
    for sx in (-0.80, 0.80):
        add_box(P, (0.16, 0.16, 1.48), (sx, 0, 1.66), "wood_warm", bevel=0.015)
        add_box(P, (0.10, 0.10, 0.44), (sx - (0.14 if sx > 0 else -0.14), 0, 2.08), "wood_dark",
                rot=(0, math.radians(42 if sx > 0 else -42), 0))
    # Windlass roller axle + iron crank handle + hanging rope & wooden bucket
    add_cyl(P, 8, 0.09, 0.09, 1.54, (0, 0, 1.84), "wood_light", rot=(0, math.pi / 2, 0))
    add_box(P, (0.05, 0.06, 0.28), (0.94, 0, 1.94), "iron")
    add_cyl(P, 6, 0.04, 0.04, 0.22, (1.04, 0, 2.06), "wood_dark", rot=(0, math.pi / 2, 0))
    add_cyl(P, 5, 0.02, 0.02, 0.42, (0.16, 0, 1.60), "straw")
    add_cyl(P, 8, 0.14, 0.18, 0.28, (0.16, 0, 1.28), "wood_warm")
    add_cyl(P, 8, 0.185, 0.185, 0.04, (0.16, 0, 1.35), "iron")
    # Pitched terracotta gable roof + dark ridge beam
    for sy in (-1, 1):
        add_box(P, (2.18, 1.18, 0.14), (0, sy * 0.46, 2.52), "terracotta", rot=(sy * math.radians(34), 0, 0), bevel=0.03)
        add_box(P, (2.10, 0.56, 0.10), (0, sy * 0.64, 2.40), "roof_red", rot=(sy * math.radians(34), 0, 0), bevel=0.02)
    add_box(P, (2.26, 0.18, 0.18), (0, 0, 2.86), "wood_dark", bevel=0.02)
    return merge_parts(P, "StylizedGardenWell", flat=True)

def build_stylized_garden_bed():
    """Raised timber school garden bed (5.2x1.35m) brimming with cabbages, pumpkins & sunflowers."""
    P = []
    # Timber planter frame with corner posts & rich dark soil
    add_box(P, (5.10, 1.24, 0.26), (0, 0, 0.13), "soil")
    for dy in (-0.64, 0.64):
        add_box(P, (5.26, 0.12, 0.34), (0, dy, 0.17), "wood_warm", bevel=0.02)
    for dx in (-2.58, 2.58):
        add_box(P, (0.12, 1.36, 0.34), (dx, 0, 0.17), "wood_warm", bevel=0.02)
    for sx in (-2.58, 0.0, 2.58):
        for sy in (-0.64, 0.64):
            add_box(P, (0.16, 0.16, 0.40), (sx, sy, 0.20), "wood_dark", bevel=0.02)
    # Plump faceted pumpkins on left section
    for px, py, r in ((-2.05, 0.10, 0.28), (-1.38, -0.14, 0.24), (-0.82, 0.18, 0.22)):
        add_ico(P, 1, r, (px, py, 0.26 + r * 0.72), "pumpkin", scale=(1.15, 1.05, 0.82))
        add_cyl(P, 5, 0.04, 0.025, 0.14, (px, py, 0.26 + r * 1.48), "olive_leaf", rot=(0.2, 0.15, 0))
        add_ico(P, 0, 0.18, (px + 0.24, py - 0.14, 0.30), "leaf_deep", scale=(1.2, 0.9, 0.35))
    # Leafy cabbages in middle section
    for cx, cy, r in ((-0.15, -0.10, 0.25), (0.48, 0.16, 0.27), (1.06, -0.12, 0.24)):
        add_ico(P, 1, r, (cx, cy, 0.26 + r * 0.78), "lime_bright", scale=(1.05, 1.05, 0.88))
        for k in range(4):
            a = k * math.tau / 4 + 0.4
            add_ico(P, 0, r * 0.62, (cx + math.cos(a) * r * 0.72, cy + math.sin(a) * r * 0.72, 0.34),
                    "leaf_bright", scale=(1.1, 0.7, 0.48), rot=(0, 0, a))
    # Cheerful tall sunflowers on right section
    for fx, fy, h in ((1.68, 0.14, 1.05), (2.16, -0.12, 0.92)):
        add_cyl(P, 6, 0.042, 0.032, h, (fx, fy, 0.24 + h * 0.5), "olive_leaf")
        add_ico(P, 0, 0.18, (fx - 0.14, fy, 0.24 + h * 0.45), "leaf_bright", scale=(1.3, 0.7, 0.25))
        add_ico(P, 0, 0.16, (fx + 0.14, fy, 0.24 + h * 0.68), "leaf_bright", scale=(1.2, 0.65, 0.25))
        # Yellow petal disc + dark seed center tilted forward (-Y)
        add_cyl(P, 8, 0.26, 0.26, 0.08, (fx, fy - 0.04, 0.24 + h), "fl_gold", rot=(math.radians(68), 0, 0))
        add_cyl(P, 8, 0.14, 0.14, 0.10, (fx, fy - 0.07, 0.24 + h), "wood_dark", rot=(math.radians(68), 0, 0))
    return merge_parts(P, "StylizedGardenBed", flat=True)

def build_stylized_grill():
    """Kettle charcoal BBQ grill with splayed legs, wheels, glowing embers, metal grate & propped red lid."""
    P = []
    # 3 splayed iron legs + 2 wheels + bottom wire shelf
    for k in range(3):
        a = k * math.tau / 3 + math.radians(30)
        add_cyl(P, 6, 0.036, 0.032, 0.78, (math.cos(a) * 0.32, math.sin(a) * 0.32, 0.38), "iron",
                rot=(-math.sin(a) * 0.16, math.cos(a) * 0.16, 0))
        if k < 2:
            add_cyl(P, 8, 0.11, 0.11, 0.06, (math.cos(a) * 0.42, math.sin(a) * 0.42, 0.11), "charcoal",
                    rot=(0, math.pi / 2, a))
            add_cyl(P, 6, 0.055, 0.055, 0.07, (math.cos(a) * 0.42, math.sin(a) * 0.42, 0.11), "stone_light",
                    rot=(0, math.pi / 2, a))
    add_cyl(P, 6, 0.34, 0.34, 0.04, (0, 0, 0.26), "stone_dark")
    # Charcoal kettle hemisphere bowl
    add_cyl(P, 10, 0.26, 0.48, 0.24, (0, 0, 0.72), "charcoal")
    add_cyl(P, 10, 0.48, 0.50, 0.14, (0, 0, 0.90), "charcoal")
    # Glowing hot charcoal embers + metal cooking grate + sizzling skewers
    add_cyl(P, 8, 0.40, 0.40, 0.06, (0, 0, 0.92), "ember_glow")
    for gy in (-0.28, -0.14, 0.0, 0.14, 0.28):
        add_box(P, (0.76, 0.025, 0.025), (0, gy, 0.99), "stone_light")
    for sx, sy in ((-0.12, -0.10), (0.14, 0.12), (-0.16, 0.16)):
        add_cyl(P, 6, 0.09, 0.09, 0.05, (sx, sy, 1.03), "terracotta")
    # Propped-open glossy red kettle lid on back side (+Y) with wooden handle
    add_cyl(P, 10, 0.48, 0.22, 0.22, (0, 0.48, 1.18), "lacquer_red", rot=(math.radians(62), 0, 0))
    add_box(P, (0.24, 0.06, 0.06), (0, 0.64, 1.28), "wood_light", rot=(math.radians(62), 0, 0))
    # Wooden side prep tray on right (+X)
    add_box(P, (0.36, 0.44, 0.05), (0.64, 0, 0.92), "wood_light", bevel=0.015)
    return merge_parts(P, "StylizedGrill", flat=True)

def build_stylized_picnic_blanket():
    """Checkered red/cream picnic blanket with woven wicker basket, golden tart, apples & thermos."""
    P = []
    # Base cream blanket + 4x3 checkered red patchwork tiles
    add_box(P, (2.42, 1.72, 0.04), (0, 0, 0.02), "cream", bevel=0.01)
    for ix in range(6):
        for iy in range(4):
            if (ix + iy) % 2 == 0:
                add_box(P, (0.38, 0.40, 0.022), (-0.98 + ix * 0.39, -0.62 + iy * 0.41, 0.038), "picnic_red")
    # Woven wicker picnic basket with twin lid flaps & curved handle
    bx, by = -0.48, 0.06
    add_box(P, (0.58, 0.44, 0.32), (bx, by, 0.20), "wicker", rot=(0, 0, 0.18), bevel=0.03)
    add_box(P, (0.62, 0.48, 0.06), (bx, by, 0.37), "wood_light", rot=(0, 0, 0.18), bevel=0.015)
    add_box(P, (0.06, 0.50, 0.24), (bx, by, 0.48), "wood_warm", rot=(0, 0, 0.18), bevel=0.01)
    # Porcelain plate with golden fruit tart + two bright apples + cyan thermos
    add_cyl(P, 8, 0.24, 0.22, 0.04, (0.44, -0.14, 0.07), "cream")
    add_cyl(P, 8, 0.17, 0.16, 0.08, (0.44, -0.14, 0.12), "straw")
    add_cyl(P, 8, 0.13, 0.13, 0.04, (0.44, -0.14, 0.16), "fl_gold")
    for ax, ay in ((0.76, 0.24), (0.62, 0.36)):
        add_ico(P, 1, 0.09, (ax, ay, 0.13), "lacquer_red")
    add_cyl(P, 8, 0.075, 0.075, 0.30, (0.14, 0.36, 0.19), "water_cyan")
    add_cyl(P, 8, 0.08, 0.07, 0.08, (0.14, 0.36, 0.37), "cream")
    return merge_parts(P, "StylizedPicnicBlanket", flat=True)

def build_stylized_camp_log():
    """Sculpted campfire sitting log (length 1.9m along X) with faceted bark, pale cut ends & moss."""
    P = []
    # Main horizontal octagonal log body along X
    add_cyl(P, 8, 0.26, 0.24, 1.88, (0, 0, 0.26), "wood_warm", rot=(0, math.pi / 2, 0))
    # Pale cut heartwood end caps
    for sx in (-0.945, 0.945):
        add_cyl(P, 8, 0.21, 0.21, 0.03, (sx, 0, 0.26), "wood_light", rot=(0, math.pi / 2, 0))
        add_cyl(P, 6, 0.11, 0.11, 0.036, (sx, 0, 0.26), "cream", rot=(0, math.pi / 2, 0))
    # Two notched support chocks underneath
    for sx in (-0.58, 0.58):
        add_box(P, (0.18, 0.44, 0.14), (sx, 0, 0.07), "wood_dark", bevel=0.02)
    # Chopped side branch knot + tiny forest moss & red mushroom!
    add_cyl(P, 6, 0.09, 0.07, 0.22, (-0.34, 0.20, 0.34), "wood_dark", rot=(math.radians(-48), 0.2, 0))
    add_ico(P, 0, 0.14, (0.64, -0.22, 0.14), "leaf_bright", scale=(1.3, 0.9, 0.55))
    add_cyl(P, 6, 0.032, 0.028, 0.10, (0.74, -0.24, 0.12), "cream")
    add_ico(P, 0, 0.08, (0.74, -0.24, 0.20), "fl_coral", scale=(1.2, 1.2, 0.65))
    return merge_parts(P, "StylizedCampLog", flat=True)

def build_stylized_boss_pylon():
    """Cyber-obsidian armored arena obelisk (~3.8m) with cyan conduits & levitating purple energy crystal."""
    P = []
    # Tiered heavy armored obsidian plinth
    add_cyl(P, 8, 0.72, 0.62, 0.36, (0, 0, 0.18), "obsidian")
    add_cyl(P, 8, 0.54, 0.46, 0.24, (0, 0, 0.48), "club_trim")
    # Tapered dark cyber shaft + glowing cyan vertical power conduits
    add_box(P, (0.58, 0.58, 1.85), (0, 0, 1.48), "obsidian", bevel=0.05)
    for k in range(4):
        a = k * math.pi / 2
        add_box(P, (0.10, 0.12, 1.62), (math.cos(a) * 0.30, math.sin(a) * 0.30, 1.48), "cyan_glow", rot=(0, 0, a))
    # 4 splayed containment claw fins cradling the floating crystal
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        add_box(P, (0.16, 0.14, 1.05), (math.cos(a) * 0.42, math.sin(a) * 0.42, 2.72), "club_trim",
                rot=(-math.sin(a) * 0.22, math.cos(a) * 0.22, a), bevel=0.02)
    # Levitating faceted diamond energy crystal core + violet halo ring
    add_cyl(P, 6, 0.02, 0.34, 0.52, (0, 0, 2.74), "purple_crystal")
    add_cyl(P, 6, 0.34, 0.02, 0.58, (0, 0, 3.29), "purple_crystal")
    add_cyl(P, 8, 0.44, 0.44, 0.07, (0, 0, 3.00), "violet_glow")
    return merge_parts(P, "StylizedBossPylon", flat=True)

def build_stylized_boss_pedestal():
    """Massive octagonal cyber-tech boss throne platform (~10.5m wide) with glowing energy vents."""
    P = []
    # Main octagonal armored hull (bottom -> mid -> top deck)
    add_cyl(P, 8, 5.65, 5.10, 0.62, (0, 0, 0.31), "obsidian")
    add_cyl(P, 8, 5.20, 4.65, 0.72, (0, 0, 0.96), "club_wall")
    add_cyl(P, 8, 4.78, 4.55, 0.28, (0, 0, 1.46), "club_trim")
    # Glowing top energy ring & center core inlay
    add_cyl(P, 8, 4.10, 4.10, 0.08, (0, 0, 1.60), "purple_crystal")
    add_cyl(P, 8, 3.45, 3.45, 0.10, (0, 0, 1.62), "obsidian")
    add_cyl(P, 8, 1.85, 1.85, 0.12, (0, 0, 1.63), "cyan_glow")
    # 8 perimeter armored buttresses + glowing neon conduit vents
    for k in range(8):
        a = k * math.tau / 8
        add_box(P, (0.88, 0.56, 0.92), (math.cos(a) * 5.18, math.sin(a) * 5.18, 0.72), "obsidian",
                rot=(0, 0, a + math.pi / 2), bevel=0.05)
        add_box(P, (0.54, 0.16, 0.46), (math.cos(a) * 5.44, math.sin(a) * 5.44, 0.78),
                "cyan_glow" if k % 2 == 0 else "violet_glow", rot=(0, 0, a + math.pi / 2))
    return merge_parts(P, "StylizedBossPedestal", flat=True)

def build_stylized_trophy():
    """Gleaming faceted golden championship cup (~2.25m) with twin curved handles, tiered base & star crest."""
    P = []
    # Tiered obsidian & gold honor pedestal base + glowing plaque
    add_cyl(P, 8, 0.86, 0.78, 0.28, (0, 0, 0.14), "obsidian")
    add_cyl(P, 8, 0.70, 0.62, 0.24, (0, 0, 0.40), "club_trim")
    add_cyl(P, 8, 0.65, 0.65, 0.07, (0, 0, 0.54), "gold")
    add_box(P, (0.56, 0.10, 0.18), (0, -0.78, 0.16), "amber_glow", bevel=0.01)
    # Fluted golden stem & ornamental rings
    add_cyl(P, 8, 0.34, 0.18, 0.22, (0, 0, 0.68), "copper")
    add_cyl(P, 8, 0.17, 0.20, 0.46, (0, 0, 1.00), "gold")
    add_cyl(P, 8, 0.28, 0.28, 0.10, (0, 0, 1.24), "amber_glow")
    # Deep sculpted championship goblet bowl + bright glowing rim
    add_cyl(P, 10, 0.24, 0.56, 0.34, (0, 0, 1.44), "gold")
    add_cyl(P, 10, 0.56, 0.68, 0.46, (0, 0, 1.84), "gold")
    add_cyl(P, 10, 0.72, 0.72, 0.09, (0, 0, 2.08), "amber_glow")
    add_cyl(P, 10, 0.56, 0.56, 0.06, (0, 0, 2.04), "copper")
    # Twin sculpted C-curve golden handles on -X and +X
    for sx in (-1, 1):
        add_box(P, (0.36, 0.10, 0.10), (sx * 0.74, 0, 1.94), "gold", rot=(0, sx * math.radians(-12), 0), bevel=0.02)
        add_box(P, (0.12, 0.10, 0.44), (sx * 0.90, 0, 1.72), "gold", rot=(0, sx * math.radians(10), 0), bevel=0.02)
        add_box(P, (0.34, 0.10, 0.10), (sx * 0.70, 0, 1.48), "copper", rot=(0, sx * math.radians(24), 0), bevel=0.02)
    # Floating faceted golden star crest above the cup!
    for k in range(5):
        a = k * math.tau / 5 + math.pi / 2
        add_cyl(P, 4, 0.12, 0.02, 0.26, (math.cos(a) * 0.16, 0, 2.38 + math.sin(a) * 0.16), "amber_glow",
                rot=(0, math.atan2(math.cos(a), math.sin(a)), 0))
    add_ico(P, 0, 0.14, (0, 0, 2.38), "gold")
    return merge_parts(P, "StylizedTrophy", flat=True)

def transform_to_game_space(obj):
    # Apply modifiers first so Edge Split normals are baked cleanly!
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
    for v in me.vertices:
        bx, by, bz = v.co.x, v.co.y, v.co.z
        v.co = Vector((bx, bz, -by))
    me.update()
    obj.modifiers.clear()
    old = obj.data
    obj.data = me
    bpy.data.meshes.remove(old)

def encode_game_mesh(obj):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    me.calc_loop_triangles()
    uvl = me.uv_layers.active.data if me.uv_layers.active else None
    cn = me.corner_normals if hasattr(me, "corner_normals") else None
    verts, keymap, index = [], {}, []
    for lt in me.loop_triangles:
        for li in lt.loops:
            p = me.vertices[me.loops[li].vertex_index].co
            n = (cn[li].vector if cn else me.loops[li].normal).normalized()
            uv = tuple(uvl[li].uv) if uvl else (0.0, 0.0)
            P = (p.x, p.y, p.z)
            N = (n.x, n.y, n.z)
            key = tuple(round(c, 4) for c in P) + tuple(round(c, 2) for c in N) + tuple(round(c, 5) for c in uv)
            if key not in keymap:
                keymap[key] = len(verts)
                verts.append((P, N, uv))
            index.append(keymap[key])
    ev.to_mesh_clear()
    lo = [min(v[0][k] for v in verts) for k in range(3)]
    hi = [max(v[0][k] for v in verts) for k in range(3)]
    pos = b"".join(struct.pack("<3h", *[q16(v[0][k], lo[k], hi[k]) for k in range(3)]) for v in verts)
    nrm = b"".join(struct.pack("<3b", *[max(-127, min(127, int(round(v[1][k] * 127)))) for k in range(3)]) for v in verts)
    uvs = b"".join(struct.pack("<2f", *v[2]) for v in verts)
    big = len(verts) > 65535
    idx = b"".join(struct.pack("<I" if big else "<H", i) for i in index)
    return {
        "tris": len(index) // 3, "verts": len(verts), "box": [round(x, 4) for x in lo + hi],
        "pos": b64(pos), "nrm": b64(nrm), "uv": b64(uvs), "idx": b64(idx), "i32": big,
    }

def export_3lods(obj, ratios=(1.0, 0.60, 0.34)):
    out = []
    for ratio in ratios:
        if ratio >= 0.999:
            out.append(encode_game_mesh(obj))
        else:
            cp = bpy.data.objects.new(obj.name + "_lod", obj.data.copy())
            bpy.context.scene.collection.objects.link(cp)
            mod = cp.modifiers.new("dec", "DECIMATE")
            mod.decimate_type = 'COLLAPSE'
            mod.ratio = ratio
            out.append(encode_game_mesh(cp))
            me = cp.data
            bpy.data.objects.remove(cp, do_unlink=True)
            bpy.data.meshes.remove(me)
    return out

decor_c, decor_e = make_palette_textures()
tfd_im = bpy.data.images.load(spec["tfd_atlas"], check_existing=False)
tfd_c = save_webp_img(tfd_im, 512, 88)
bpy.data.images.remove(tfd_im)

models_out = {}

# 1. Build custom stylized models
CUSTOM_MODELS = [
    ("DesertLamp",        build_desert_lamp),
    ("WinterLamp",        build_winter_lamp),
    ("PortalPad",         build_portal_pad),
    ("FlowerPlanter",     build_flower_planter),
    ("BridgeArch",        build_bridge_arch),
    ("CampTent_Orange",   lambda: build_camp_tent("tent_orange", "CampTent_Orange")),
    ("CampTent_Blue",     lambda: build_camp_tent("tent_blue", "CampTent_Blue")),
    ("CampFireRing",      build_campfire_ring),
    ("PicnicSet",         build_picnic_set),
    ("PondDuck_Mallard",  lambda: build_pond_duck(True, "PondDuck_Mallard")),
    ("PondDuck_White",    lambda: build_pond_duck(False, "PondDuck_White")),
    ("WinterCrystal",     build_winter_crystal),
    ("SakuraLanternPost", build_sakura_lantern_post),
    ("GardenScarecrow",   build_garden_scarecrow),
    ("ClubBuilding",      build_club_building),
    ("SchoolGateArch",    build_school_gate_arch),
    ("SchoolFenceSeg",    build_school_fence_seg),
    ("SchoolBoard",       build_school_board),
    ("StylizedFountain",  build_stylized_fountain),
    ("StylizedSchoolBus", build_stylized_school_bus),
    ("StylizedBalloon",   build_stylized_balloon),
    ("StylizedSchool",    build_stylized_school),
    ("PinkPostbox",       build_pink_postbox),
    ("KoiFish",           build_koi_fish),
    ("DesertCrystal",     build_desert_crystal),
    ("FennecFox",         build_fennec_fox),
    ("WinterIceTower",    build_winter_ice_tower),
    ("TrojanHorse",       build_trojan_horse),
    ("StylizedTree_Lush",     build_stylized_tree_lush),
    ("StylizedTree_Sakura",   build_stylized_tree_sakura),
    ("StylizedTree_PineSnow", build_stylized_tree_pine_snow),
    ("StylizedTree_Palm",     build_stylized_tree_palm),
    ("StylizedTree_Cypress",  build_stylized_tree_cypress),
    ("StylizedHouse_Winter",  build_stylized_house_winter),
    ("StylizedHouse_Sakura",  build_stylized_house_sakura),
    ("StylizedHouse_Desert",  build_stylized_house_desert),
    ("StylizedHouse_Antique", build_stylized_house_antique),
    ("StylizedTree_LushB",    build_stylized_tree_lush_b),
    ("StylizedTree_SakuraB",  build_stylized_tree_sakura_b),
    ("StylizedTree_PineSnowB",build_stylized_tree_pine_snow_b),
    ("StylizedHouse_WinterB", build_stylized_house_winter_b),
    ("StylizedHouse_SakuraB", build_stylized_house_sakura_b),
    ("StylizedHouse_DesertB", build_stylized_house_desert_b),
    ("StylizedHouse_AntiqueB",build_stylized_house_antique_b),
    ("StylizedHouse_WinterC", build_stylized_house_winter_c),
    ("StylizedHouse_SakuraC", build_stylized_house_sakura_c),
    ("StylizedHouse_DesertC", build_stylized_house_desert_c),
    ("StylizedHouse_AntiqueC",build_stylized_house_antique_c),
    ("StylizedHouse_AntiqueD",build_stylized_house_antique_d),
    ("StylizedGate_Winter",   build_stylized_gate_winter),
    ("StylizedGate_Sakura",   build_stylized_gate_sakura),
    ("StylizedGate_Desert",   build_stylized_gate_desert),
    ("StylizedGate_Antique",  build_stylized_gate_antique),
    ("StylizedBossGate",      build_stylized_boss_gate),
    ("StylizedBench",         build_stylized_bench),
    ("StylizedSchoolLamp",    build_stylized_school_lamp),
    ("StylizedSlide",         build_stylized_slide),
    ("StylizedHoop",          build_stylized_hoop),
    ("StylizedLighthouse",    build_stylized_lighthouse),
    ("StylizedWell_Winter",   build_stylized_well_winter),
    ("StylizedWell_Desert",   build_stylized_well_desert),
    ("StylizedPagoda",        build_stylized_pagoda),
    ("StylizedStoneLantern",  build_stylized_stone_lantern),
    ("StylizedBrazier",       build_stylized_brazier),
    ("StylizedSnowman",       build_stylized_snowman),
    ("StylizedBitStatue",     build_stylized_bit_statue),
    ("StylizedBamboo",        build_stylized_bamboo),
    ("StylizedSakuraFountain",build_stylized_sakura_fountain),
    ("StylizedSwingFrame",    build_stylized_swing_frame),
    ("StylizedSandbox",       build_stylized_sandbox),
    ("StylizedBusStop",       build_stylized_bus_stop),
    ("StylizedGardenWell",    build_stylized_garden_well),
    ("StylizedGardenBed",     build_stylized_garden_bed),
    ("StylizedGrill",         build_stylized_grill),
    ("StylizedPicnicBlanket", build_stylized_picnic_blanket),
    ("StylizedCampLog",       build_stylized_camp_log),
    ("StylizedBossPylon",     build_stylized_boss_pylon),
    ("StylizedBossPedestal",  build_stylized_boss_pedestal),
    ("StylizedTrophy",        build_stylized_trophy),
]
for name, fn in CUSTOM_MODELS:
    clear_scene()
    obj = fn()
    transform_to_game_space(obj)
    # Snap minY = 0
    miny = min(v.co.y for v in obj.data.vertices)
    for v in obj.data.vertices:
        v.co.y -= miny
    obj.data.update()
    lods = export_3lods(obj, (1.0, 0.65, 0.38))
    models_out[name] = {"tex": "decor", "emis": "decorE", "lod": lods}
    print(f"DECOR {name:14s} LOD0/1/2 = {[l['tris'] for l in lods]} box={lods[0]['box']}")

# 2. Import Toon Deserted Temples decor models
for item in spec["tfd_items"]:
    clear_scene()
    bpy.ops.import_scene.fbx(filepath=item["fbx_path"])
    bpy.context.view_layer.update()
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    for ob in meshes:
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        me.transform(ob.matrix_world)
        for uv in list(me.uv_layers)[1:]: me.uv_layers.remove(uv)
        if me.uv_layers: me.uv_layers[0].name = "UVMap"
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    me_out = bpy.data.meshes.new(item["id"])
    bm.to_mesh(me_out)
    bm.free()
    obj = bpy.data.objects.new(item["id"], me_out)
    bpy.context.scene.collection.objects.link(obj)
    transform_to_game_space(obj)
    vs = obj.data.vertices
    lo = [min(v.co[k] for v in vs) for k in range(3)]
    hi = [max(v.co[k] for v in vs) for k in range(3)]
    cx, cz = (lo[0] + hi[0]) * 0.5, (lo[2] + hi[2]) * 0.5
    if "target_h" in item:
        sc = item["target_h"] / max(hi[1] - lo[1], 1e-4)
    else:
        sc = item["target_w"] / max(hi[0] - lo[0], hi[2] - lo[2], 1e-4)
    for v in vs:
        v.co = Vector(((v.co.x - cx) * sc, (v.co.y - lo[1]) * sc, (v.co.z - cz) * sc))
    obj.data.update()
    lods = export_3lods(obj, (0.75, 0.45, 0.25))
    models_out[item["id"]] = {"tex": "tfd", "lod": lods}
    print(f"TFD   {item['id']:14s} LOD0/1/2 = {[l['tris'] for l in lods]} box={lods[0]['box']}")

bundle = {"tex": {"decor": decor_c, "decorE": decor_e, "tfd": tfd_c}, "m": models_out}
with open(OUT_JSON, "w", encoding="utf-8") as fh:
    json.dump(bundle, fh, separators=(",", ":"))
'''

def main():
    wanted = {x["fbx"] for x in TFD_SPECS} | {"TFD_Atlas_1A.tga"}
    with tempfile.TemporaryDirectory(prefix="iq_decor_") as tmp:
        extracted = {}
        with tarfile.open(TEMPLES_PKG, "r:gz") as tf:
            guid_to_fn = {}
            for m in tf.getmembers():
                if m.name.endswith("/pathname"):
                    g = m.name.split("/")[0]
                    p = tf.extractfile(m).read().decode("utf-8", errors="ignore").strip().splitlines()[0]
                    fn = os.path.basename(p)
                    if fn in wanted:
                        guid_to_fn[g] = fn
            for m in tf.getmembers():
                if m.name.endswith("/asset"):
                    g = m.name.split("/")[0]
                    if g in guid_to_fn:
                        fn = guid_to_fn[g]
                        dst = os.path.join(tmp, fn)
                        with open(dst, "wb") as out:
                            out.write(tf.extractfile(m).read())
                        extracted[fn] = dst

        tfd_items = []
        for s in TFD_SPECS:
            s2 = dict(s)
            s2["fbx_path"] = extracted[s["fbx"]]
            tfd_items.append(s2)

        spec_path = os.path.join(tmp, "spec.json")
        out_json = os.path.join(tmp, "decor.json")
        py_path = os.path.join(tmp, "run_blender.py")
        with open(spec_path, "w", encoding="utf-8") as fh:
            json.dump({"tfd_atlas": extracted["TFD_Atlas_1A.tga"], "tfd_items": tfd_items}, fh)
        with open(py_path, "w", encoding="utf-8") as fh:
            fh.write(BLENDER_SCRIPT)

        cmd = [BLENDER, "--background", "--factory-startup", "--python", py_path, "--", tmp, spec_path, out_json]
        res = subprocess.run(cmd, text=True, capture_output=True)
        for ln in (res.stdout + "\n" + res.stderr).splitlines():
            if any(k in ln for k in ("DECOR ", "TFD ", "Error", "Exception", "Traceback")):
                print(ln)
        if res.returncode != 0:
            raise SystemExit(res.returncode)

        raw = open(out_json, encoding="utf-8").read()
        with open(OUT_JS, "w", encoding="utf-8") as fh:
            fh.write(f"/* ІнфоКвест HD · Декор двору (ліхтарі Пустелі й Зими, портальні пʼєдестали, декор Toon Deserted Temples) */\nwindow.DECOR_SRC='{raw}';\n")
        print(f"DONE iqa_decor.js: {os.path.getsize(OUT_JS) / 1024:.1f} KB")

if __name__ == "__main__":
    main()
