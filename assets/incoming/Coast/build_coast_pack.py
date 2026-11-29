#!/usr/bin/env python3
"""
M-H Coast Pack: Build, §5 QA Validation, iqa_coast.js Export & 4 Cycles Previews.
Runs Blender 4.5 LTS headless (--factory-startup) completely offline.

Usage:
  python assets/incoming/Coast/build_coast_pack.py
"""

import json
import os
import subprocess
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(SCRIPT_DIR)))
COAST_PY = os.path.join(SCRIPT_DIR, "coast_models.py")
EXPORTER = os.path.join(ROOT, "tools", "iqa_export.py")
OUT_JS = os.path.join(ROOT, "iqa_coast.js")
BUILD_DIR = os.path.join(ROOT, "assets", "build", "coast")

BLENDER_CANDIDATES = [
    os.environ.get("BLENDER_BIN", ""),
    r"C:\Program Files\Blender Foundation\Blender 4.5\blender.exe",
    os.path.expanduser("~/Applications/Blender.app/Contents/MacOS/Blender"),
    "/Applications/Blender.app/Contents/MacOS/Blender",
    "blender",
]
BLENDER = next((p for p in BLENDER_CANDIDATES if p and (os.path.exists(p) or p == "blender")), "blender")


BLENDER_QA_AND_PREVIEW = r'''
import json, math, os, runpy, sys
import bpy, bmesh
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index("--") + 1:]
COAST_PY, OUT_DIR, QA_OUT_JSON = argv[0], argv[1], argv[2]

mod = runpy.run_path(COAST_PY)
created, mat = mod["build_all"]()

# ---- 1) §5 Validation Table ----
rows = []
for o in sorted([o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith("SM_")], key=lambda o: o.name):
    dg = bpy.context.evaluated_depsgraph_get()
    me = o.evaluated_get(dg).to_mesh()
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.transform(o.matrix_world.to_3x3().to_4x4())
    tris = sum(len(f.verts) - 2 for f in bm.faces)
    xs = [v.co for v in bm.verts]
    lo = [min(c[i] for c in xs) for i in range(3)]
    hi = [max(c[i] for c in xs) for i in range(3)]
    boundary = sum(1 for e in bm.edges if e.is_boundary)
    mats = [m.name for m in o.data.materials if m]
    rows.append({
        "name": o.name, "tris": tris,
        "w": round(hi[0] - lo[0], 2), "d": round(hi[1] - lo[1], 2), "h": round(hi[2] - lo[2], 2),
        "minZ": round(lo[2], 3), "boundary": boundary, "mats": ",".join(mats),
    })
    bm.free()
    o.evaluated_get(dg).to_mesh_clear()

with open(QA_OUT_JSON, "w", encoding="utf-8") as fh:
    json.dump(rows, fh, indent=2)

print("QA_TABLE_START")
print("name | tris | W(x) | D(y) | H(z) | minZ | boundary | mats")
for r in rows:
    print(f"{r['name']} | {r['tris']} | {r['w']} | {r['d']} | {r['h']} | {r['minZ']} | {r['boundary']} | {r['mats']}")
print("QA_TABLE_END")

# ---- 2) Cycles CPU 32-sample 1024x768 Stylized Coastal Lighting ----
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 32
sc.cycles.use_denoising = True
sc.render.resolution_x = 1024
sc.render.resolution_y = 768
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'

world = bpy.data.worlds.new("PV_World")
sc.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wn.clear()
bg = wn.new("ShaderNodeBackground")
bg.inputs["Color"].default_value = (0.56, 0.82, 0.99, 1.0)
bg.inputs["Strength"].default_value = 0.85
wout = wn.new("ShaderNodeOutputWorld")
world.node_tree.links.new(bg.outputs["Background"], wout.inputs["Surface"])

def add_sun(name, energy, col, loc, rot_deg):
    ld = bpy.data.lights.new(name, type='SUN')
    ld.energy = energy
    ld.color = col
    ld.angle = math.radians(3.5)
    lo = bpy.data.objects.new(name, ld)
    lo.location = Vector(loc)
    lo.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), 'XYZ')
    sc.collection.objects.link(lo)

add_sun("PV_Sun",  3.1, (1.0, 0.96, 0.88), (10, -12, 16), (44, 18, -32))
add_sun("PV_Fill", 0.9, (0.70, 0.88, 1.0), (-8, 10, 10),  (58, -22, 140))

def make_flat_mat(name, rgba):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = 0.88
    return m

mat_sand = make_flat_mat("PV_SandMat", (0.58, 0.49, 0.34, 1.0))
mat_turf = make_flat_mat("PV_TurfMat", (0.24, 0.46, 0.28, 1.0))
mat_slate = make_flat_mat("PV_SlateMat", (0.24, 0.30, 0.42, 1.0))

cam_data = bpy.data.cameras.new("PV_Cam")
cam_obj = bpy.data.objects.new("PV_Cam", cam_data)
sc.collection.objects.link(cam_obj)
sc.camera = cam_obj

def aim_cam(loc, target, lens=42.0):
    cam_data.lens = lens
    cam_obj.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

pv_objs = []
def clear_pv():
    for o in pv_objs:
        if o.name in bpy.data.objects:
            bpy.data.objects.remove(o, do_unlink=True)
    pv_objs.clear()

def hide_all_sm():
    for o in bpy.data.objects:
        if o.name.startswith("SM_"):
            o.hide_render = True
            o.hide_viewport = True

def add_floor(mat_f, size=80.0):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, -0.002))
    fl = bpy.context.active_object
    fl.name = "PV_Floor"
    fl.data.materials.append(mat_f)
    pv_objs.append(fl)
    return fl

def clone_obj(src_name, loc=(0, 0, 0), rot_deg=(0, 0, 0), scale=1.0):
    src = bpy.data.objects[src_name]
    ob = src.copy()
    ob.name = "PV_" + src_name + f"_{len(pv_objs)}"
    ob.location = Vector(loc)
    ob.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), 'XYZ')
    ob.scale = Vector((scale, scale, scale))
    ob.hide_render = False
    ob.hide_viewport = False
    sc.collection.objects.link(ob)
    pv_objs.append(ob)
    return ob

# ---- Render 1: Boats, Pier & Beach Props ----
hide_all_sm()
clear_pv()
add_floor(mat_sand)
clone_obj("SM_Coast_Sailboat_LOD0",      loc=(-4.6,  1.8, 0.0), rot_deg=(0, 0, -28))
clone_obj("SM_Coast_Pier_LOD0",          loc=( 0.4,  2.4, 0.0), rot_deg=(0, 0,   0))
clone_obj("SM_Coast_Kiosk_LOD0",         loc=( 5.0,  1.4, 0.0), rot_deg=(0, 0,  18))
clone_obj("SM_Coast_Rowboat_LOD0",       loc=(-3.6, -2.5, 0.0), rot_deg=(0, 0,  34))
clone_obj("SM_Coast_Rowboat_Oar_L_LOD0", loc=(-4.1, -2.2, 0.56), rot_deg=(0, 12, 34))
clone_obj("SM_Coast_Rowboat_Oar_R_LOD0", loc=(-3.1, -2.8, 0.56), rot_deg=(0, -12, 34))
clone_obj("SM_Coast_BeachUmbrella_LOD0", loc=( 0.2, -1.8, 0.0), rot_deg=(0, 0,  10))
clone_obj("SM_Coast_Lounger_LOD0",       loc=( 1.8, -2.2, 0.0), rot_deg=(0, 0, -20))
clone_obj("SM_Coast_Flag_LOD0",          loc=( 3.2, -3.2, 0.0), rot_deg=(0, 0, -18))
aim_cam((1.0, -13.2, 6.2), (0.3, 0.0, 1.8), lens=38.0)
sc.render.filepath = os.path.join(OUT_DIR, "preview_Coast_Boats_Beach.png")
bpy.ops.render.render(write_still=True)

# ---- Render 2: Interactive & Glowing Points (Aquarium, Chest+Lid, Coin, Crystal, BasketBall) ----
hide_all_sm()
clear_pv()
add_floor(mat_slate)
clone_obj("SM_Coast_Aquarium_LOD0",     loc=(-1.7,  1.2, 0.0), rot_deg=(0, 0,  14))
clone_obj("SM_Coast_Aquarium_Detail",   loc=(-1.7,  1.2, 0.0), rot_deg=(0, 0,  14))
clone_obj("SM_Coast_Chest_LOD0",        loc=( 1.8,  0.4, 0.0), rot_deg=(0, 0, -22))
# Open lid -54 deg around X at rear hinge so glowing treasure shines out!
ang_z = math.radians(-22)
hx = 1.8 - math.sin(ang_z) * 0.38
hy = 0.4 + math.cos(ang_z) * 0.38
clone_obj("SM_Coast_Chest_Lid_LOD0",    loc=(hx, hy, 0.46),    rot_deg=(-54, 0, -22))
clone_obj("SM_Coast_Crystal_LOD0",      loc=( 3.4,  0.6, 0.0), rot_deg=(0, 0,  15))
clone_obj("SM_Coast_Coin_LOD0",         loc=( 0.4, -1.4, 0.0), rot_deg=(0, 0,  22))
clone_obj("SM_Coast_BasketBall_LOD0",   loc=( 1.6, -1.6, 0.0), rot_deg=(0, 0,  10))
aim_cam((0.8, -7.2, 3.1), (0.3, 0.2, 0.9), lens=42.0)
sc.render.filepath = os.path.join(OUT_DIR, "preview_Coast_Interactive.png")
bpy.ops.render.render(write_still=True)

# ---- Render 3: 4 Island Thematic Landmarks (SledHill, TempleBell, OasisWell, WishFountain) ----
hide_all_sm()
clear_pv()
add_floor(mat_turf)
clone_obj("SM_Coast_SledHill_LOD0",        loc=(-5.2,  2.2, 0.0), rot_deg=(0, 0, -22))
clone_obj("SM_Coast_TempleBell_LOD0",      loc=( 0.2,  1.6, 0.0), rot_deg=(0, 0,  12))
clone_obj("SM_Coast_TempleBell_Bell_LOD0", loc=( 0.2,  1.6, 2.48), rot_deg=(8, 0, 12))
clone_obj("SM_Coast_OasisWell_LOD0",       loc=( 4.0,  1.4, 0.0), rot_deg=(0, 0, -15))
clone_obj("SM_Coast_OasisWell_Bucket_LOD0",loc=( 4.0,  1.4, 1.18), rot_deg=(0, 0, -15))
clone_obj("SM_Coast_OasisWell_Crank_LOD0", loc=( 4.0,  1.4, 1.80), rot_deg=(0, 0, -15))
clone_obj("SM_Coast_WishFountain_LOD0",    loc=( 2.2, -2.6, 0.0), rot_deg=(0, 0,   0))
aim_cam((1.0, -15.6, 7.2), (-0.8, 0.6, 1.7), lens=36.0)
sc.render.filepath = os.path.join(OUT_DIR, "preview_Coast_Islands.png")
bpy.ops.render.render(write_still=True)

# ---- Render 4: LOD0 / LOD1 / LOD2 Comparison Row ----
hide_all_sm()
clear_pv()
add_floor(mat_slate)
lod_samples = [
    ("SM_Coast_Sailboat",     -6.0, 0.72),
    ("SM_Coast_Kiosk",        -2.2, 0.90),
    ("SM_Coast_TempleBell",    1.6, 0.85),
    ("SM_Coast_WishFountain",  5.4, 0.85),
]
for base, x, sc_v in lod_samples:
    for lod_i, y in [(0, -3.2), (1, 0.0), (2, 3.2)]:
        clone_obj(f"{base}_LOD{lod_i}", loc=(x, y, 0.0), rot_deg=(0, 0, -24), scale=sc_v)
aim_cam((0.0, -14.2, 7.6), (-0.3, 0.0, 1.4), lens=38.0)
sc.render.filepath = os.path.join(OUT_DIR, "preview_Coast_LODs.png")
bpy.ops.render.render(write_still=True)

print("PREVIEWS_DONE")
'''


def main():
    os.makedirs(BUILD_DIR, exist_ok=True)
    qa_json = os.path.join(BUILD_DIR, "qa_coast.json")
    tmp_script = os.path.join(BUILD_DIR, "_qa_preview_coast.py")
    with open(tmp_script, "w", encoding="utf-8") as fh:
        fh.write(BLENDER_QA_AND_PREVIEW)

    print(f"[1/2] Running Blender QA + 4 Cycles Previews ({BLENDER})...")
    cmd1 = [BLENDER, "-b", "--factory-startup", "-P", tmp_script, "--", COAST_PY, SCRIPT_DIR, qa_json]
    r1 = subprocess.run(cmd1, capture_output=True, text=True)
    if r1.returncode != 0:
        print(r1.stdout[-2000:])
        print(r1.stderr[-2000:])
        sys.exit(r1.returncode)

    # Print QA summary
    in_tbl = False
    for line in r1.stdout.splitlines():
        if line.strip() == "QA_TABLE_START":
            in_tbl = True
            continue
        if line.strip() == "QA_TABLE_END":
            in_tbl = False
            continue
        if in_tbl:
            print(" ", line)

    print("[2/2] Exporting iqa_coast.js via tools/iqa_export.py...")
    out_json = os.path.join(BUILD_DIR, "coast.json")
    env = os.environ.copy()
    env["IQA_TEX"] = "1024"
    env["IQA_Q"] = "82"
    cmd2 = [BLENDER, "-b", "--factory-startup", "-P", EXPORTER, "--", out_json, COAST_PY]
    r2 = subprocess.run(cmd2, capture_output=True, text=True, env=env)
    if r2.returncode != 0:
        print(r2.stdout[-2000:])
        print(r2.stderr[-2000:])
        sys.exit(r2.returncode)
    for line in r2.stdout.splitlines():
        if line.strip():
            print(" ", line)

    with open(out_json, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    # Remove any accidental PV_* entries (exporter already filters to SM_*)
    js_src = "window.IQA_COAST = " + json.dumps(data, separators=(",", ":"), ensure_ascii=False) + ";\n"
    with open(OUT_JS, "w", encoding="utf-8") as fh:
        fh.write(js_src)
    kb = os.path.getsize(OUT_JS) / 1024.0
    print(f"DONE: {OUT_JS} ({kb:.1f} KB, {len(data.get('m', {}))} models)")
    if kb > 1536:
        print("WARNING: iqa_coast.js exceeds 1.5 MB budget!")


if __name__ == "__main__":
    main()
