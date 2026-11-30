#!/usr/bin/env python3
"""
M-D Interior Pack: Build, §5 QA Validation, 4 Staged School Room Cycles Previews & iqa_interior.js Export.
Runs Blender 4.5 LTS headless (--factory-startup) completely offline.

Usage:
  python assets/incoming/Interior/build_interior_pack.py
"""

import json
import os
import subprocess
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(SCRIPT_DIR)))
INTERIOR_PY = os.path.join(SCRIPT_DIR, "interior_models.py")
EXPORTER = os.path.join(ROOT, "tools", "iqa_export.py")
OUT_JS = os.path.join(ROOT, "iqa_interior.js")
BUILD_DIR = os.path.join(ROOT, "assets", "build", "interior")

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
INTERIOR_PY, OUT_DIR, QA_OUT_JSON = argv[0], argv[1], argv[2]

mod = runpy.run_path(INTERIOR_PY)
created, mat_atlas, mat_scr = mod["build_all"]()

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

bad_b = [r for r in rows if r["boundary"] > 0]
print(f"QA_SUMMARY: {len(rows)} meshes, boundary_errors={len(bad_b)}, max_lod0={max(r['tris'] for r in rows)}")
for r in rows:
    if r["name"].endswith("_LOD0") or r["name"].endswith("_COL"):
        print(f"  {r['name']:40s} tris={r['tris']:4d}  box={r['w']}x{r['d']}x{r['h']}  minZ={r['minZ']}  b={r['boundary']}  {r['mats']}")

# ---- 2) Cycles CPU 32-sample 1024x768 Cutaway Room Dioramas ----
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
bg.inputs["Color"].default_value = (0.76, 0.85, 0.96, 1.0)
bg.inputs["Strength"].default_value = 0.72
wout = wn.new("ShaderNodeOutputWorld")
world.node_tree.links.new(bg.outputs["Background"], wout.inputs["Surface"])

def add_sun(name, energy, col, rot_deg):
    ld = bpy.data.lights.new(name, type='SUN')
    ld.energy = energy
    ld.color = col
    ld.angle = math.radians(5.0)
    lo = bpy.data.objects.new(name, ld)
    lo.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), 'XYZ')
    sc.collection.objects.link(lo)
    return lo

sun_main = add_sun("PV_Sun",  2.6, (1.0, 0.97, 0.90), (45, 22, -36))
sun_fill = add_sun("PV_Fill", 0.8, (0.76, 0.88, 1.0), (60, -18, 130))

def flat_mat(name, rgba, rough=0.82):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = rough
    return m

mat_floor_hall  = flat_mat("PV_FloorHall",  (0.84, 0.82, 0.78, 1.0))
mat_wall_cream  = flat_mat("PV_WallCream",  (0.92, 0.90, 0.84, 1.0))
mat_floor_class = flat_mat("PV_FloorClass", (0.78, 0.64, 0.45, 1.0))
mat_wall_mint   = flat_mat("PV_WallMint",   (0.84, 0.92, 0.90, 1.0))
mat_floor_gym   = flat_mat("PV_FloorGym",   (0.80, 0.58, 0.32, 1.0))
mat_wall_gym    = flat_mat("PV_WallGym",    (0.86, 0.89, 0.94, 1.0))
mat_floor_srv   = flat_mat("PV_FloorSrv",   (0.14, 0.17, 0.24, 1.0))
mat_wall_srv    = flat_mat("PV_WallSrv",    (0.18, 0.22, 0.30, 1.0))

cam_data = bpy.data.cameras.new("PV_Cam")
cam_obj = bpy.data.objects.new("PV_Cam", cam_data)
sc.collection.objects.link(cam_obj)
sc.camera = cam_obj

def aim_cam(loc, target, lens=36.0):
    cam_data.lens = lens
    cam_obj.location = Vector(loc)
    cam_obj.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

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

def add_box_pv(size, loc, mat_f):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    ob = bpy.context.active_object
    ob.name = f"PV_Shell_{len(pv_objs)}"
    ob.scale = Vector(size)
    ob.data.materials.append(mat_f)
    pv_objs.append(ob)
    return ob

def build_cutaway_room(w, d, h, m_floor, m_wall):
    # Floor + Back Wall (+Y) + Left Wall (-X) for classic isometric cutaway view
    add_box_pv((w, d, 0.14), (0, 0, -0.07), m_floor)
    add_box_pv((w, 0.18, h), (0, d * 0.5 + 0.09, h * 0.5), m_wall)
    add_box_pv((0.18, d, h), (-w * 0.5 - 0.09, 0, h * 0.5), m_wall)

def put(src_name, loc=(0, 0, 0), rot_deg=(0, 0, 0), scale=1.0):
    src = bpy.data.objects[src_name]
    ob = src.copy()
    ob.name = f"PV_{src_name}_{len(pv_objs)}"
    ob.location = Vector(loc)
    ob.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), 'XYZ')
    ob.scale = Vector((scale, scale, scale))
    ob.hide_render = False
    ob.hide_viewport = False
    sc.collection.objects.link(ob)
    pv_objs.append(ob)
    return ob

# ---- Render 1: HALL (Коридор школы) ----
hide_all_sm(); clear_pv()
build_cutaway_room(11.5, 6.2, 3.8, mat_floor_hall, mat_wall_cream)
put("SM_Interior_Hall_Runner_LOD0",      loc=(-1.8, -0.4, 0.0))
put("SM_Interior_Hall_Runner_LOD0",      loc=( 2.2, -0.4, 0.0))
put("SM_Interior_Hall_Lockers_LOD0",     loc=(-3.6,  2.75, 0.0))
put("SM_Interior_Hall_StarStand_LOD0",   loc=(-0.8,  2.85, 0.0))
put("SM_Interior_Door_Class_LOD0",       loc=( 0.9,  3.00, 0.0), rot_deg=(0, 0, -25))
put("SM_Interior_Door_Map_LOD0",         loc=( 2.9,  3.00, 0.0), rot_deg=(0, 0, -18))
put("SM_Interior_WallClock_LOD0",        loc=( 2.4,  2.98, 2.75))
put("SM_Interior_Hall_NoticeBoard_LOD0", loc=(-5.60, 0.4, 1.25), rot_deg=(0, 0,  90))
put("SM_Interior_Hall_Bench_LOD0",       loc=(-5.30, 0.4, 0.0),  rot_deg=(0, 0,  90))
put("SM_Interior_Hall_Cooler_LOD0",      loc=(-5.30, 2.1, 0.0),  rot_deg=(0, 0,  90))
put("SM_Interior_Hall_Planter_LOD0",     loc=( 4.8,  2.5, 0.0))
put("SM_Interior_Hall_Extinguisher_LOD0",loc=( 4.8,  1.2, 0.0))
put("SM_Interior_Hall_TrashBin_LOD0",    loc=(-5.30,-1.4, 0.0))
put("SM_Interior_Hall_Turnstile_LOD0",   loc=( 3.2, -1.6, 0.0),  rot_deg=(0, 0, 90))
aim_cam((8.6, -8.8, 6.4), (-0.4, 0.5, 1.2), lens=36.0)
sc.render.filepath = os.path.join(OUT_DIR, "preview_Interior_Hall.png")
bpy.ops.render.render(write_still=True)

# ---- Render 2: CLASS (Класс информатики) ----
hide_all_sm(); clear_pv()
build_cutaway_room(9.5, 8.0, 3.8, mat_floor_class, mat_wall_mint)
put("SM_Interior_Class_Board_LOD0",        loc=( 0.0, 3.88, 1.15))
put("SM_Interior_Class_Board_Screen_LOD0", loc=( 0.0, 3.88, 1.15))
put("SM_Interior_WallClock_LOD0",          loc=( 2.6, 3.92, 2.75))
put("SM_Interior_Class_TeacherDesk_LOD0",  loc=(-2.4, 2.4, 0.0), rot_deg=(0, 0, 180))
put("SM_Interior_Class_Decor_LOD0",        loc=(-1.7, 2.4, 0.80))
put("SM_Interior_Class_Bookshelf_LOD0",    loc=( 3.4, 3.65, 0.0))
put("SM_Interior_Class_MiniRack_LOD0",     loc=(-4.1, 3.45, 0.0))
put("SM_Interior_Class_Printer_LOD0",      loc=(-4.1, 3.45, 1.45))
put("SM_Interior_Window_LOD0",             loc=(-4.65, 0.5, 1.25), rot_deg=(0, 0, -90))
put("SM_Interior_Window_LOD0",             loc=(-4.65,-2.2, 1.25), rot_deg=(0, 0, -90))
for rx in (-1.6, 1.6):
    for ry in (0.1, -2.0):
        put("SM_Interior_Class_PCDesk_LOD0", loc=(rx, ry, 0.0))
        put("SM_Interior_Class_Chair_LOD0",  loc=(rx - 0.1, ry - 0.58, 0.0))
aim_cam((7.6, -8.0, 6.2), (-0.4, 0.4, 1.1), lens=36.0)
sc.render.filepath = os.path.join(OUT_DIR, "preview_Interior_Class.png")
bpy.ops.render.render(write_still=True)

# ---- Render 3: GYM (Спортзал) ----
hide_all_sm(); clear_pv()
build_cutaway_room(11.5, 8.5, 5.2, mat_floor_gym, mat_wall_gym)
put("SM_Interior_Gym_Hoop_LOD0",              loc=( 0.0, 3.65, 2.55))
put("SM_Interior_Gym_Scoreboard_LOD0",        loc=( 3.2, 4.05, 3.10))
put("SM_Interior_Gym_Scoreboard_Screen_LOD0", loc=( 3.2, 4.05, 3.10))
put("SM_Interior_Gym_Goal_LOD0",              loc=(-0.2, 3.45, 0.0))
put("SM_Interior_Gym_WallBars_LOD0",          loc=(-3.8, 4.00, 0.0))
put("SM_Interior_Gym_WallBars_LOD0",          loc=(-2.4, 4.00, 0.0))
put("SM_Interior_Gym_Mat_LOD0",               loc=(-3.1, 2.55, 0.0))
put("SM_Interior_Gym_Mat_LOD0",               loc=(-3.1, 1.15, 0.0))
put("SM_Interior_Gym_Bleachers_LOD0",         loc=(-4.6, -1.2, 0.0), rot_deg=(0, 0,  90))
put("SM_Interior_Gym_BallCart_LOD0",          loc=( 3.4,  1.6, 0.0), rot_deg=(0, 0, -25))
aim_cam((9.2, -9.2, 7.2), (-0.3, 0.6, 1.5), lens=34.0)
sc.render.filepath = os.path.join(OUT_DIR, "preview_Interior_Gym.png")
bpy.ops.render.render(write_still=True)

# ---- Render 4: SERVER ROOM (Финал сюжета — Серверная с кристаллами вируса!) ----
hide_all_sm(); clear_pv()
bg.inputs["Color"].default_value = (0.14, 0.16, 0.28, 1.0)
bg.inputs["Strength"].default_value = 0.55
sun_main.data.energy = 1.6
build_cutaway_room(10.0, 7.6, 4.2, mat_floor_srv, mat_wall_srv)
put("SM_Interior_Server_Console_LOD0",        loc=( 0.0, 2.8, 0.0))
put("SM_Interior_Server_Console_Screen_LOD0", loc=( 0.0, 2.8, 0.0))
put("SM_Interior_Server_Vent_LOD0",           loc=(-3.2, 3.55, 2.30))
put("SM_Interior_Server_Vent_LOD0",           loc=( 3.2, 3.55, 2.30))
# Rows of glowing LED server racks
for sy in (0.6, -1.0, -2.4):
    put("SM_Interior_Server_Rack_LOD0", loc=(-3.4, sy, 0.0), rot_deg=(0, 0, -90))
    put("SM_Interior_Server_Rack_LOD0", loc=( 3.4, sy, 0.0), rot_deg=(0, 0,  90))
# Overhead glowing cable trays
put("SM_Interior_Server_CableTray_LOD0", loc=( 0.0,  0.4, 3.55))
put("SM_Interior_Server_CableTray_LOD0", loc=( 0.0, -1.6, 3.55))
# Dramatic glowing purple Virus-X crystals bursting out of server room wall & corner!
put("SM_Interior_Server_Crystal_A_LOD0", loc=(-4.2,  2.8, 0.0), rot_deg=(0, 14, -20))
put("SM_Interior_Server_Crystal_B_LOD0", loc=(-4.3,  1.2, 0.8), rot_deg=(0, 48, -10))
put("SM_Interior_Server_Crystal_B_LOD0", loc=( 2.8,  2.9, 0.0), rot_deg=(0, -10, 30))
aim_cam((7.6, -7.8, 5.8), (-0.3, 0.5, 1.3), lens=36.0)
sc.render.filepath = os.path.join(OUT_DIR, "preview_Interior_Server.png")
bpy.ops.render.render(write_still=True)

print("INTERIOR_PREVIEWS_DONE")
'''


def main():
    os.makedirs(BUILD_DIR, exist_ok=True)
    qa_json = os.path.join(BUILD_DIR, "qa_interior.json")
    tmp_script = os.path.join(BUILD_DIR, "_qa_preview_interior.py")
    with open(tmp_script, "w", encoding="utf-8") as fh:
        fh.write(BLENDER_QA_AND_PREVIEW)

    print(f"[1/2] Running Blender QA + 4 Room Diorama Cycles Previews ({BLENDER})...")
    cmd1 = [BLENDER, "-b", "--factory-startup", "-P", tmp_script, "--", INTERIOR_PY, SCRIPT_DIR, qa_json]
    r1 = subprocess.run(cmd1, capture_output=True, text=True)
    if r1.returncode != 0:
        print(r1.stdout[-2500:])
        print(r1.stderr[-2500:])
        sys.exit(r1.returncode)
    for line in r1.stdout.splitlines():
        if line.startswith("QA_") or line.startswith("  SM_") or line.startswith("INTERIOR_"):
            print(line)

    print("[2/2] Exporting iqa_interior.js via tools/iqa_export.py...")
    out_json = os.path.join(BUILD_DIR, "interior.json")
    env = os.environ.copy()
    env["IQA_TEX"] = "1024"
    env["IQA_Q"] = "82"
    cmd2 = [BLENDER, "-b", "--factory-startup", "-P", EXPORTER, "--", out_json, INTERIOR_PY]
    r2 = subprocess.run(cmd2, capture_output=True, text=True, env=env)
    if r2.returncode != 0:
        print(r2.stdout[-2500:])
        print(r2.stderr[-2500:])
        sys.exit(r2.returncode)
    for line in r2.stdout.splitlines():
        if line.strip().startswith("IQA "):
            print(" ", line.strip())

    with open(out_json, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    js_src = "window.IQA_INTERIOR = " + json.dumps(data, separators=(",", ":"), ensure_ascii=False) + ";\n"
    with open(OUT_JS, "w", encoding="utf-8") as fh:
        fh.write(js_src)
    kb = os.path.getsize(OUT_JS) / 1024.0
    print(f"DONE: {OUT_JS} ({kb:.1f} KB, {len(data.get('m', {}))} models)")
    if kb > 1536:
        print("WARNING: iqa_interior.js exceeds 1.5 MB budget!")


if __name__ == "__main__":
    main()
