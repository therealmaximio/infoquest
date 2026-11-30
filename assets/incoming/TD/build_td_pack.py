#!/usr/bin/env python3
"""
K-TD-M Build, QA Validation, Export (iqa_td.js) & Cycles Preview Renderer.
Runs Blender 4.5 LTS headless (--factory-startup) with zero internet access.

Usage:
  python assets/incoming/TD/build_td_pack.py
"""

import json
import os
import subprocess
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(SCRIPT_DIR)))
TD_PY = os.path.join(SCRIPT_DIR, "td_models.py")
EXPORTER = os.path.join(ROOT, "tools", "iqa_export.py")
OUT_JS = os.path.join(ROOT, "iqa_td.js")
BUILD_DIR = os.path.join(ROOT, "assets", "build", "td")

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
TD_PY, OUT_DIR, QA_OUT_JSON = argv[0], argv[1], argv[2]

mod = runpy.run_path(TD_PY)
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

# ---- 2) Cycles CPU 32-sample 1024px Studio Lighting ----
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
bg.inputs["Color"].default_value = (0.56, 0.76, 0.96, 1.0)
bg.inputs["Strength"].default_value = 0.85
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
floor_mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (0.26, 0.30, 0.38, 1.0)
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
        if o.name.startswith("PV_C_"):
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

hide_all_sm()
make_floor(40.0)

# ---- RENDER 1: 3 Antivirus Towers x 3 Levels + School Server Core ----
clear_clones()
# Back row: ServerCore centered well behind + 3 towers x 3 levels (L1 front -> L3 back)
put("SM_TD_ServerCore_LOD0", "Core", (0.0, 4.0, 0.0), (0, 0, math.radians(-16)))
for r_idx, (tname, x0) in enumerate([("Firewall", -3.6), ("Scanner", 0.0), ("Patch", 3.6)]):
    for lv in (1, 2, 3):
        y = (lv - 2) * 2.1 - 1.6
        put("SM_TD_Pad_LOD0", f"Pad_{tname}_{lv}", (x0, y, 0.0))
        put(f"SM_TD_{tname}_L{lv}_LOD0", f"T_{tname}_{lv}", (x0, y, 0.22), (0, 0, math.radians(-18)))
aim_cam((0.5, -12.8, 8.2), (0.0, 0.2, 0.9), lens=38.0)
sc.render.filepath = os.path.join(OUT_DIR, "preview_TD_Towers_Core.png")
bpy.ops.render.render(write_still=True)

# ---- RENDER 2: All 4 Virus Enemies Assembled with Movable Parts ----
clear_clones()
# 0: Glitch Bug + Legs
put("SM_TD_VirusGlitch_LOD0",      "V0",   (-2.9, 0.0, 0.0), (0, 0, math.radians(-22)))
put("SM_TD_VirusGlitch_Legs_LOD0", "V0L",  (-2.9, 0.0, 0.34), (0, 0, math.radians(-22)))
# 1: Spam Envelope + WingL & WingR
put("SM_TD_VirusSpam_LOD0",        "V1",   (-0.95, 0.0, 0.20), (0, 0, math.radians(-18)))
put("SM_TD_VirusSpam_WingL_LOD0",  "V1WL", (-0.95 - 0.42 * math.cos(math.radians(18)), 0.0 + 0.42 * math.sin(math.radians(18)), 0.64), (0, 0, math.radians(-18)))
put("SM_TD_VirusSpam_WingR_LOD0",  "V1WR", (-0.95 + 0.42 * math.cos(math.radians(18)), 0.0 - 0.42 * math.sin(math.radians(18)), 0.64), (0, 0, math.radians(-18)))
# 2: Trojan Horse + 4 Wheels
tx, ty, trot = 1.05, 0.0, math.radians(-28)
put("SM_TD_VirusTrojan_LOD0", "V2", (tx, ty, 0.06), (0, 0, trot))
c, s = math.cos(trot), math.sin(trot)
for wi, (wx, wy) in enumerate([(-0.42, -0.32), (0.42, -0.32), (-0.42, 0.34), (0.42, 0.34)]):
    put("SM_TD_VirusTrojan_Wheel_LOD0", f"V2W{wi}", (tx + wx * c - wy * s, ty + wx * s + wy * c, 0.16), (0, 0, trot))
# 3: Virus-X Crystal + Orbiting Ring
put("SM_TD_VirusX_LOD0",      "V3",  (3.0, 0.0, 0.0),  (0, 0, math.radians(-20)))
put("SM_TD_VirusX_Ring_LOD0", "V3R", (3.0, 0.0, 0.62), (0.18, 0.12, math.radians(15)))

aim_cam((0.05, -9.8, 3.1), (0.05, 0.0, 0.58), lens=38.0)
sc.render.filepath = os.path.join(OUT_DIR, "preview_TD_Viruses.png")
bpy.ops.render.render(write_still=True)

# ---- RENDER 3: LOD0 / LOD1 / LOD2 Side-by-Side Comparison ----
clear_clones()
lod_items = [
    ("ServerCore",  -4.2),
    ("Firewall_L3", -2.1),
    ("Scanner_L3",   0.0),
    ("Patch_L3",     2.1),
    ("VirusTrojan",  4.2),
]
for mname, x0 in lod_items:
    for lv in (0, 1, 2):
        put(f"SM_TD_{mname}_LOD{lv}", f"L_{mname}_{lv}", (x0, lv * 2.6 - 2.6, 0.0), (0, 0, math.radians(-20)))
aim_cam((0.0, -11.8, 6.2), (0.0, 0.0, 0.85), lens=40.0)
sc.render.filepath = os.path.join(OUT_DIR, "preview_lods.png")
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
        out_json = os.path.join(BUILD_DIR, "td_pack.json")
        env = os.environ.copy()
        env["IQA_TEX"] = "1024"
        env["IQA_Q"] = "84"
        run_cmd([BLENDER, "-b", "--factory-startup", "-P", EXPORTER, "--", out_json, TD_PY], env=env)

        bundle = json.load(open(out_json, encoding="utf-8"))
        bundle["meta"] = {
            "tintBandV": [0.875, 1.0],
            "cellSize": 1.35,
            "towers": {
                "wall":    ["TD_Firewall_L1", "TD_Firewall_L2", "TD_Firewall_L3"],
                "scanner": ["TD_Scanner_L1",  "TD_Scanner_L2",  "TD_Scanner_L3"],
                "patch":   ["TD_Patch_L1",    "TD_Patch_L2",    "TD_Patch_L3"],
            },
            "viruses": [
                {"kind": 0, "id": "TD_VirusGlitch", "parts": [{"id": "TD_VirusGlitch_Legs", "pos": [0, 0.34, 0], "anim": "wiggle"}]},
                {"kind": 1, "id": "TD_VirusSpam",   "parts": [{"id": "TD_VirusSpam_WingL", "pos": [-0.42, 0.44, 0], "anim": "flapL"}, {"id": "TD_VirusSpam_WingR", "pos": [0.42, 0.44, 0], "anim": "flapR"}]},
                {"kind": 2, "id": "TD_VirusTrojan", "parts": [{"id": "TD_VirusTrojan_Wheel", "pos": [-0.42, 0.16, 0.32], "anim": "spin"}, {"id": "TD_VirusTrojan_Wheel", "pos": [0.42, 0.16, 0.32], "anim": "spin"}, {"id": "TD_VirusTrojan_Wheel", "pos": [-0.42, 0.16, -0.34], "anim": "spin"}, {"id": "TD_VirusTrojan_Wheel", "pos": [0.42, 0.16, -0.34], "anim": "spin"}]},
                {"kind": 3, "id": "TD_VirusX",      "parts": [{"id": "TD_VirusX_Ring", "pos": [0, 0.62, 0], "anim": "orbit"}]},
            ],
            "core": "TD_ServerCore",
            "pad": "TD_Pad",
        }
        js_payload = json.dumps(bundle, separators=(",", ":"))
        with open(OUT_JS, "w", encoding="utf-8") as fh:
            fh.write("/* ІнфоКвест HD · K-TD-M (TD_SRC) · 4 віруси, Сервер школи, 3 антивірусні башти × 3 рівні (3 LOD) */\n")
            fh.write(f"window.TD_SRC='{js_payload}';\n")
        sz_kb = os.path.getsize(OUT_JS) // 1024
        print(f"FINAL iqa_td.js: {len(bundle['m'])} models, {len(bundle['tex'])} textures, {sz_kb} KB (limit 1536 KB)")
        assert sz_kb <= 1500, f"iqa_td.js exceeds 1.5 MB limit: {sz_kb} KB"

    tmp_py = os.path.join(BUILD_DIR, "_qa_preview.py")
    with open(tmp_py, "w", encoding="utf-8") as fh:
        fh.write(BLENDER_QA_AND_PREVIEW)
    run_cmd([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "-P", tmp_py, "--", TD_PY, SCRIPT_DIR, qa_json])


if __name__ == "__main__":
    main()
