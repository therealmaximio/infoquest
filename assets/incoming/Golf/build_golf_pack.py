#!/usr/bin/env python3
"""
K-GOLF-M Build, QA Validation, Export (iqa_golf.js) & Cycles Preview Renderer.
Runs Blender 4.5 LTS headless (--factory-startup) with zero internet access.

Usage:
  python assets/incoming/Golf/build_golf_pack.py
"""

import json
import os
import subprocess
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(SCRIPT_DIR)))
GOLF_PY = os.path.join(SCRIPT_DIR, "golf_models.py")
EXPORTER = os.path.join(ROOT, "tools", "iqa_export.py")
OUT_JS = os.path.join(ROOT, "iqa_golf.js")
BUILD_DIR = os.path.join(ROOT, "assets", "build", "golf")

BLENDER_CANDIDATES = [
    os.environ.get("BLENDER_BIN", ""),
    r"C:\Program Files\Blender Foundation\Blender 4.5\blender.exe",
    os.path.expanduser("~/Applications/Blender.app/Contents/MacOS/Blender"),
    "/Applications/Blender.app/Contents/MacOS/Blender",
    "blender",
]
BLENDER = next((p for p in BLENDER_CANDIDATES if p and (os.path.exists(p) or p == "blender")), "blender")


BLENDER_QA_AND_PREVIEW = r'''
import base64, json, math, os, runpy, struct, sys
import bpy, bmesh
from mathutils import Vector, Euler, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
GOLF_PY, OUT_DIR, BIT_JS_PATH, QA_OUT_JSON = argv[0], argv[1], argv[2], argv[3]

mod = runpy.run_path(GOLF_PY)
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

# ---- 2) Cycles CPU 32-sample 1024px Stylized Lighting ----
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
bg.inputs["Color"].default_value = (0.58, 0.80, 0.98, 1.0)
bg.inputs["Strength"].default_value = 0.88
wout = wn.new("ShaderNodeOutputWorld")
world.node_tree.links.new(bg.outputs["Background"], wout.inputs["Surface"])

def add_light(name, energy, col, loc, rot_deg):
    ld = bpy.data.lights.new(name, type='SUN')
    ld.energy = energy
    ld.color = col
    ld.angle = math.radians(4.0)
    lo = bpy.data.objects.new(name, ld)
    lo.location = Vector(loc)
    lo.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), 'XYZ')
    sc.collection.objects.link(lo)

add_light("PV_Sun",  3.2, (1.0, 0.96, 0.88), (6, -8, 12), (42, 18, -32))
add_light("PV_Fill", 0.9, (0.72, 0.86, 1.0), (-6, 6, 8),  (55, -20, 135))

floor_mat = bpy.data.materials.new("PV_FloorMat")
floor_mat.use_nodes = True
floor_mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (0.30, 0.62, 0.34, 1.0)
floor_mat.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.85

cam_data = bpy.data.cameras.new("PV_Cam")
cam_obj = bpy.data.objects.new("PV_Cam", cam_data)
sc.collection.objects.link(cam_obj)
sc.camera = cam_obj

def aim_cam(loc, target, lens=42.0):
    cam_data.lens = lens
    cam_obj.location = Vector(loc)
    cam_obj.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

def make_floor(size=35.0):
    for o in list(bpy.data.objects):
        if o.name.startswith("PV_Stage"):
            bpy.data.objects.remove(o, do_unlink=True)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size)
    me = bpy.data.meshes.new("PV_StageFloor")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(floor_mat)
    ob = bpy.data.objects.new("PV_StageFloor", me)
    ob.location = Vector((0, 0, -0.002))
    sc.collection.objects.link(ob)

def hide_all_sm():
    for o in bpy.data.objects:
        if o.name.startswith("SM_"):
            o.hide_render = True
            o.hide_viewport = True

def clear_clones():
    for o in list(bpy.data.objects):
        if o.name.startswith("PV_C_") or o.name.startswith("PV_Bit_"):
            bpy.data.objects.remove(o, do_unlink=True)

def put(src_name, tag, loc, rot=(0, 0, 0)):
    src = bpy.data.objects[src_name]
    ob = src.copy()
    ob.data = src.data.copy()
    ob.name = f"PV_C_{tag}"
    ob.hide_render = False
    ob.hide_viewport = False
    ob.location = Vector(loc)
    ob.rotation_euler = Euler(rot, 'XYZ')
    sc.collection.objects.link(ob)
    return ob

def spawn_golfer_bit(origin, rot_z=0.0):
    if not os.path.exists(BIT_JS_PATH):
        return
    raw = open(BIT_JS_PATH, encoding="utf-8").read().split("window.BIT_SRC=", 1)[1].strip().rstrip(";")
    inner = raw[1:-1].replace("\\'", "'").replace("\\\\", "\\") if raw.startswith("'") else json.loads(raw)
    bit = json.loads(inner)
    piv = bit["piv"]
    bmats = []
    for i, rgba in enumerate([
        (0.14, 0.80, 0.96, 1.0), (0.95, 0.96, 0.99, 1.0), (0.18, 0.48, 0.92, 1.0), (0.14, 0.17, 0.24, 1.0)
    ]):
        m = bpy.data.materials.new(f"PV_BitM_{i}")
        m.use_nodes = True
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = 0.38
        if i == 0:
            bsdf.inputs["Emission Color"].default_value = (0.14, 0.84, 1.0, 1.0)
            bsdf.inputs["Emission Strength"].default_value = 1.4
        bmats.append(m)

    def g2b(gx, gy, gz):
        return Vector((gx, -gz, gy))

    def rot_x_g(v, a):
        c, s = math.cos(a), math.sin(a)
        return (v[0], v[1] * c - v[2] * s, v[1] * s + v[2] * c)

    rot_map = {"armR": -0.65, "armL": -0.35}
    M = Matrix.Translation(Vector(origin)) @ Euler((0, 0, rot_z), 'XYZ').to_matrix().to_4x4()
    for idx_p, part in enumerate(bit["lod"]["0"]):
        pname = part["p"]
        g = part["g"]
        box = g["box"]
        i16 = struct.unpack(f"<{g['verts'] * 3}h", base64.b64decode(g["pos"]))
        fmt = f"<{g['tris'] * 3}I" if g.get("i32") else f"<{g['tris'] * 3}H"
        inds = struct.unpack(fmt, base64.b64decode(g["idx"]))
        px, py, pz = piv.get(pname, [0.0, 0.0, 0.0])
        ang = rot_map.get(pname, 0.0)
        vb = []
        for vi in range(g["verts"]):
            lx = box[0] + ((i16[vi * 3] + 32767.0) / 65534.0) * (box[3] - box[0])
            ly = box[1] + ((i16[vi * 3 + 1] + 32767.0) / 65534.0) * (box[4] - box[1])
            lz = box[2] + ((i16[vi * 3 + 2] + 32767.0) / 65534.0) * (box[5] - box[2])
            if ang != 0.0:
                lx, ly, lz = rot_x_g((lx, ly, lz), ang)
            vb.append(M @ g2b(lx + px, ly + py, lz + pz))
        faces = [(inds[t * 3], inds[t * 3 + 1], inds[t * 3 + 2]) for t in range(g["tris"])]
        me = bpy.data.meshes.new(f"PV_Bit_{pname}_{idx_p}")
        me.from_pydata(vb, [], faces)
        me.update()
        me.materials.append(bmats[part.get("s", 1) % len(bmats)])
        ob = bpy.data.objects.new(f"PV_Bit_{pname}_{idx_p}", me)
        sc.collection.objects.link(ob)

hide_all_sm()
make_floor(40.0)

# ---- RENDER 1: Hero Golf Showcase (Bit Golfer + Putter + BitBall + Arrow + Cup + 3 Flags + Windmill + Wall) ----
clear_clones()
spawn_golfer_bit((-2.1, -0.4, 0.0), math.radians(-20))
put("SM_Golf_Putter_LOD0", "Putter", (-1.52, -0.82, 0.96), (0.20, 0.12, math.radians(-20)))
put("SM_Golf_BitBall_LOD0", "Ball", (-0.85, -1.15, 0.22), (0, 0, math.radians(-28)))
put("SM_Golf_AimArrow_LOD0", "Arrow", (-0.20, -1.35, 0.0), (0, 0, math.radians(-70)))
put("SM_Golf_HoleCup_LOD0", "Cup", (1.25, -1.05, 0.0))
put("SM_Golf_Flag_1_LOD0", "F1", (1.58, -1.05, 0.0), (0, 0, math.radians(-18)))
put("SM_Golf_Flag_2_LOD0", "F2", (2.55, -0.30, 0.0), (0, 0, math.radians(-18)))
put("SM_Golf_Flag_3_LOD0", "F3", (3.35,  0.45, 0.0), (0, 0, math.radians(-18)))
put("SM_Golf_Windmill_LOD0", "WM", (0.25, 1.35, 0.0), (0, 0, math.radians(-16)))
put("SM_Golf_Windmill_Blades_LOD0", "WMB", (0.25 - 0.66 * math.sin(math.radians(16)), 1.35 - 0.66 * math.cos(math.radians(16)), 1.50), (0, 0, math.radians(-16)))
put("SM_Golf_Wall_LOD0", "W1", (-1.85, 1.55, 0.0))
put("SM_Golf_MarbleStart_LOD0", "MS", (2.15, 2.35, 0.0), (0, 0, math.radians(-18)))
put("SM_Golf_MarbleCup_LOD0", "MC", (3.65, 2.15, 0.0), (0, 0, math.radians(-18)))

aim_cam((0.5, -7.8, 3.8), (0.6, 0.3, 0.85), lens=38.0)
sc.render.filepath = os.path.join(OUT_DIR, "preview_Golf_Hero.png")
bpy.ops.render.render(write_still=True)

# ---- RENDER 2: LOD0 / LOD1 / LOD2 Comparison ----
clear_clones()
lod_items = [
    ("BitBall",    -3.8, 0.22),
    ("Flag_1",     -1.9, 0.0),
    ("Windmill",    0.0, 0.0),
    ("Wall",        2.1, 0.0),
    ("MarbleCup",   4.1, 0.0),
]
for mname, x0, z0 in lod_items:
    for lv in (0, 1, 2):
        put(f"SM_Golf_{mname}_LOD{lv}", f"L_{mname}_{lv}", (x0, lv * 2.5 - 2.5, z0), (0, 0, math.radians(-20)))
aim_cam((0.1, -10.8, 5.4), (0.1, 0.0, 0.7), lens=40.0)
sc.render.filepath = os.path.join(OUT_DIR, "preview_Golf_lods.png")
bpy.ops.render.render(write_still=True)

print("PREVIEWS_DONE")
'''


def run_cmd(cmd, env=None):
    print(">>>", " ".join(cmd))
    res = subprocess.run(cmd, env=env, capture_output=True, text=True)
    if res.stdout:
        print(res.stdout[-3500:])
    if res.returncode != 0:
        print("STDERR:", res.stderr[-3000:])
        raise RuntimeError(f"Command failed ({res.returncode}): {cmd[0]}")
    return res.stdout


def main():
    os.makedirs(BUILD_DIR, exist_ok=True)
    qa_json = os.path.join(BUILD_DIR, "qa_table.json")
    preview_only = "--preview-only" in sys.argv

    if not preview_only:
        out_json = os.path.join(BUILD_DIR, "golf_pack.json")
        env = os.environ.copy()
        env["IQA_TEX"] = "1024"
        env["IQA_Q"] = "84"
        run_cmd([BLENDER, "-b", "--factory-startup", "-P", EXPORTER, "--", out_json, GOLF_PY], env=env)

        bundle = json.load(open(out_json, encoding="utf-8"))
        bundle["meta"] = {
            "tintBandV": [0.875, 1.0],
            "golfCellSize": 1.45,
            "marbleLength": 1.65,
            "ballRadius": 0.22,
            "flags": ["Golf_Flag_1", "Golf_Flag_2", "Golf_Flag_3"],
            "windmill": {"body": "Golf_Windmill", "blades": "Golf_Windmill_Blades", "bladesPos": [0, 1.50, 0.66], "spinAxis": "z"},
            "putter": {"id": "Golf_Putter", "attachTo": "armR"},
            "marble": {"ball": "Golf_BitBall", "start": "Golf_MarbleStart", "cup": "Golf_MarbleCup"},
        }
        js_payload = json.dumps(bundle, separators=(",", ":"))
        with open(OUT_JS, "w", encoding="utf-8") as fh:
            fh.write("/* ІнфоКвест HD · K-GOLF-M (GOLF_SRC) · Мінігольф і Мармурова траса (мʼяч-Біт, прапорці 1-3, ключка, млин, фінішна чаша, 3 LOD) */\n")
            fh.write(f"window.GOLF_SRC='{js_payload}';\n")
        sz_kb = os.path.getsize(OUT_JS) // 1024
        print(f"FINAL iqa_golf.js: {len(bundle['m'])} models, {len(bundle['tex'])} textures, {sz_kb} KB (limit 1536 KB)")
        assert sz_kb <= 1500, f"iqa_golf.js exceeds 1.5 MB limit: {sz_kb} KB"

    tmp_py = os.path.join(BUILD_DIR, "_qa_preview.py")
    with open(tmp_py, "w", encoding="utf-8") as fh:
        fh.write(BLENDER_QA_AND_PREVIEW)
    run_cmd([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "-P", tmp_py, "--", GOLF_PY, SCRIPT_DIR, os.path.join(ROOT, "iqa_bit.js"), qa_json])


if __name__ == "__main__":
    main()
