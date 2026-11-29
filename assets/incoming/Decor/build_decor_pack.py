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
    "wood_warm":   (0, 1, (0.52, 0.33, 0.19), (0.0, 0.0, 0.0)),
    "wood_dark":   (1, 1, (0.34, 0.21, 0.12), (0.0, 0.0, 0.0)),
    "iron":        (2, 1, (0.24, 0.28, 0.36), (0.0, 0.0, 0.0)),
    "snow":        (3, 1, (0.94, 0.98, 1.00), (0.0, 0.0, 0.0)),
    "ice_trim":    (4, 1, (0.72, 0.89, 0.99), (0.0, 0.0, 0.0)),
    "stone_light": (0, 2, (0.84, 0.86, 0.90), (0.0, 0.0, 0.0)),
    "stone_mid":   (1, 2, (0.64, 0.68, 0.74), (0.0, 0.0, 0.0)),
    "stone_dark":  (2, 2, (0.42, 0.46, 0.54), (0.0, 0.0, 0.0)),
    "pad_tint":    (0, 7, (1.00, 1.00, 1.00), (0.0, 0.0, 0.0)),  # top row V in [0.875..1.0] for per-instance tinting!
    "pad_glow":    (1, 7, (0.96, 0.98, 1.00), (0.35, 0.35, 0.35)),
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

def merge_parts(parts, name):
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
    # Clean smooth/flat normals
    for poly in me_out.polygons:
        poly.use_smooth = True
    obj = bpy.data.objects.new(name, me_out)
    bpy.context.scene.collection.objects.link(obj)
    # Add weighted normal / edge split feel via auto-smooth angle equivalent in Blender 4.5 (Edge Split 38 deg)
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
for name, fn in [("DesertLamp", build_desert_lamp), ("WinterLamp", build_winter_lamp), ("PortalPad", build_portal_pad)]:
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
