#!/usr/bin/env python3
"""
K-KART-M Build, QA Validation, Export (iqa_kart.js) & Cycles Preview Renderer.
Runs Blender 4.5 LTS headless (--factory-startup) with zero internet access.

Usage:
  python assets/incoming/Kart/build_kart_pack.py
"""

import json
import os
import subprocess
import sys
import tempfile

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(SCRIPT_DIR)))
KART_PY = os.path.join(SCRIPT_DIR, "kart_models.py")
EXPORTER = os.path.join(ROOT, "tools", "iqa_export.py")
OUT_JS = os.path.join(ROOT, "iqa_kart.js")
BUILD_DIR = os.path.join(ROOT, "assets", "build", "kart")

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
KART_PY, OUT_DIR, BIT_JS_PATH, QA_OUT_JSON = argv[0], argv[1], argv[2], argv[3]

mod = runpy.run_path(KART_PY)
created, mat = mod["build_all"](tint_rgb=mod["TINT_PRESETS"]["tint"])

# ---- 1) Run exact §5 validation check from docs/tz-modeli.md ----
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
        "name": o.name,
        "tris": tris,
        "w": round(hi[0] - lo[0], 2),
        "d": round(hi[1] - lo[1], 2),
        "h": round(hi[2] - lo[2], 2),
        "minZ": round(lo[2], 3),
        "boundary": boundary,
        "mats": ",".join(mats),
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

# ---- 2) Setup Cycles CPU 32-sample 1024px Stylized Lighting (tz-modeli.md §4 & §7) ----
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
sc.view_settings.exposure = 0.0

# Bright stylized sky world (warm sun + soft blue sky fill)
world = bpy.data.worlds.new("PV_World")
sc.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wn.clear()
bg = wn.new("ShaderNodeBackground")
bg.inputs["Color"].default_value = (0.58, 0.78, 0.98, 1.0)
bg.inputs["Strength"].default_value = 0.85
wout = wn.new("ShaderNodeOutputWorld")
world.node_tree.links.new(bg.outputs["Background"], wout.inputs["Surface"])

# Warm sun key + cool blue fill
def add_light(name, kind, energy, col, loc, rot_deg, size=2.0):
    ld = bpy.data.lights.new(name, type=kind)
    ld.energy = energy
    ld.color = col
    if kind == 'AREA':
        ld.size = size
    elif kind == 'SUN':
        ld.angle = math.radians(4.0)
    lo = bpy.data.objects.new(name, ld)
    lo.location = Vector(loc)
    lo.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), 'XYZ')
    sc.collection.objects.link(lo)
    return lo

add_light("PV_Sun", 'SUN', 3.4, (1.0, 0.96, 0.88), (8, -10, 14), (42, 18, -32))
add_light("PV_Fill", 'SUN', 0.9, (0.72, 0.86, 1.0), (-8, 8, 8), (55, -20, 135))

# Clean matte light studio floor (non-SM_ so exporter ignores it)
def make_floor_mat(name, rgba):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = 0.85
    return m

floor_mat = make_floor_mat("PV_FloorMat", (0.28, 0.31, 0.38, 1.0))

cam_data = bpy.data.cameras.new("PV_Cam")
cam_data.lens = 42.0
cam_obj = bpy.data.objects.new("PV_Cam", cam_data)
sc.collection.objects.link(cam_obj)
sc.camera = cam_obj

def aim_cam(loc, target, lens=42.0):
    cam_data.lens = lens
    cam_obj.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

def make_stage_floor(center, size_xy):
    for o in list(bpy.data.objects):
        if o.name.startswith("PV_Stage"):
            bpy.data.objects.remove(o, do_unlink=True)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    bmesh.ops.scale(bm, vec=Vector((size_xy[0], size_xy[1], 1.0)), verts=bm.verts)
    me = bpy.data.meshes.new("PV_StageFloor")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(floor_mat)
    ob = bpy.data.objects.new("PV_StageFloor", me)
    ob.location = Vector((center[0], center[1], -0.002))
    sc.collection.objects.link(ob)
    return ob

def clone_obj(src_obj, name, loc, rot=(0, 0, 0), mat_override=None):
    ob = src_obj.copy()
    ob.data = src_obj.data.copy()
    ob.name = name
    ob.hide_render = False
    ob.hide_viewport = False
    if mat_override is not None:
        ob.data.materials.clear()
        ob.data.materials.append(mat_override)
    ob.location = Vector(loc)
    ob.rotation_euler = Euler(rot, 'XYZ')
    sc.collection.objects.link(ob)
    return ob

def clear_temp_clones():
    for o in list(bpy.data.objects):
        if o.name.startswith("PV_Clone_") or o.name.startswith("PV_Bit_"):
            bpy.data.objects.remove(o, do_unlink=True)

def hide_all_sm(hide=True):
    for o in bpy.data.objects:
        if o.name.startswith("SM_"):
            o.hide_render = hide
            o.hide_viewport = hide

# ---- Helper: decode real HD Bit from iqa_bit.js in seated kart pose! ----
def spawn_seated_bit(kart_origin, kart_rot_z=0.0):
    if not os.path.exists(BIT_JS_PATH):
        return []
    raw = open(BIT_JS_PATH, encoding="utf-8").read().split("window.BIT_SRC=", 1)[1].strip().rstrip(";")
    if raw.startswith("'") and raw.endswith("'"):
        inner = raw[1:-1].replace("\\'", "'").replace("\\\\", "\\")
    else:
        inner = json.loads(raw)
    bit = json.loads(inner)
    piv = bit["piv"]

    # Create simple stylized materials matching Bit's white/blue/screen palette
    bit_mats = []
    for i, rgba in enumerate([
        (0.14, 0.78, 0.96, 1.0),  # 0: cyan screen / badge
        (0.94, 0.96, 0.99, 1.0),  # 1: white robot body
        (0.18, 0.48, 0.92, 1.0),  # 2: cyber blue joints/ears/boots
        (0.14, 0.17, 0.24, 1.0),  # 3: dark frame/screen bezel
    ]):
        m = bpy.data.materials.new(f"PV_BitMat_{i}")
        m.use_nodes = True
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = 0.38
        if i == 0:
            bsdf.inputs["Emission Color"].default_value = (0.14, 0.82, 1.0, 1.0)
            bsdf.inputs["Emission Strength"].default_value = 1.4
        bit_mats.append(m)

    # Pose angles in game coords (from mg_kart.js line 141):
    #   legL/legR rotX = -1.45, armL/armR rotX = -1.05, Bit placed at (0, 0.28, -0.45) in +Z-front game space
    # Converting game (+Z front, Y up) -> Blender (-Y front, Z up):
    #   (gx, gy, gz) -> (gx, -gz, gy)
    def g2b(gx, gy, gz):
        return Vector((gx, -gz, gy))

    def rot_x_game(v, ang):
        c, s = math.cos(ang), math.sin(ang)
        return (v[0], v[1] * c - v[2] * s, v[1] * s + v[2] * c)

    rot_map = {"legL": -1.45, "legR": -1.45, "armL": -1.05, "armR": -1.05}
    M_kart = Matrix.Translation(Vector(kart_origin)) @ Euler((0, 0, kart_rot_z), 'XYZ').to_matrix().to_4x4()
    spawned = []
    for idx_p, part in enumerate(bit["lod"]["0"]):
        pname = part["p"]
        g = part["g"]
        box = g["box"]
        # Decode quantized signed Int16 positions (q16: -32767..+32767)
        pb = base64.b64decode(g["pos"])
        nverts = g["verts"]
        i16 = struct.unpack(f"<{nverts * 3}h", pb)
        ib = base64.b64decode(g["idx"])
        ntris = g["tris"]
        fmt = f"<{ntris * 3}I" if g.get("i32") else f"<{ntris * 3}H"
        inds = struct.unpack(fmt, ib)

        px, py, pz = piv.get(pname, [0.0, 0.0, 0.0])
        ang = rot_map.get(pname, 0.0)
        verts_b = []
        for vi in range(nverts):
            ux = (i16[vi * 3] + 32767.0) / 65534.0
            uy = (i16[vi * 3 + 1] + 32767.0) / 65534.0
            uz = (i16[vi * 3 + 2] + 32767.0) / 65534.0
            lx = box[0] + ux * (box[3] - box[0])
            ly = box[1] + uy * (box[4] - box[1])
            lz = box[2] + uz * (box[5] - box[2])
            if ang != 0.0:
                lx, ly, lz = rot_x_game((lx, ly, lz), ang)
            # Add pivot + seated driver offset (0, 0.28, -0.45) in game coords
            gx = lx + px
            gy = ly + py + 0.28
            gz = lz + pz - 0.45
            verts_b.append(M_kart @ g2b(gx, gy, gz))

        faces = [(inds[t * 3], inds[t * 3 + 1], inds[t * 3 + 2]) for t in range(ntris)]
        me = bpy.data.meshes.new(f"PV_Bit_{pname}_{idx_p}")
        me.from_pydata(verts_b, [], faces)
        me.update()
        me.materials.append(bit_mats[part.get("s", 1) % len(bit_mats)])
        ob = bpy.data.objects.new(f"PV_Bit_{pname}_{idx_p}", me)
        sc.collection.objects.link(ob)
        spawned.append(ob)
    return spawned

# Create 4 tinted preview materials with unique names (Red, Blue, Yellow, Orange)
mat_red    = mod["make_material"](tint_rgb=mod["TINT_PRESETS"]["red"],    mat_name="PV_Mat_Red",    bc_name="PV_BC_Red",    e_name="PV_E_Red")
mat_blue   = mod["make_material"](tint_rgb=mod["TINT_PRESETS"]["blue"],   mat_name="PV_Mat_Blue",   bc_name="PV_BC_Blue",   e_name="PV_E_Blue")
mat_yellow = mod["make_material"](tint_rgb=mod["TINT_PRESETS"]["yellow"], mat_name="PV_Mat_Yellow", bc_name="PV_BC_Yellow", e_name="PV_E_Yellow")
mat_orange = mod["make_material"](tint_rgb=mod["TINT_PRESETS"]["orange"], mat_name="PV_Mat_Orange", bc_name="PV_BC_Orange", e_name="PV_E_Orange")

def assemble_kart(prefix, origin, rot_z, chassis_mat, with_bit=False, bot_helmet_mat=None):
    M = Matrix.Translation(Vector(origin)) @ Euler((0, 0, rot_z), 'XYZ').to_matrix().to_4x4()
    def put(src_name, sub, rel_pos, rel_rot=(0, 0, 0), m_ov=None):
        p = M @ Vector(rel_pos)
        r = (rel_rot[0], rel_rot[1], rel_rot[2] + rot_z)
        return clone_obj(bpy.data.objects[src_name], f"PV_Clone_{prefix}_{sub}", p, r, m_ov)
    put("SM_Kart_Chassis_LOD0", "Chassis", (0, 0, 0), (0, 0, 0), chassis_mat)
    for wn, wp, wr in [
        ("FL", ( 0.85, -0.78, 0.34), (0, 0, 0.14)),
        ("FR", (-0.85, -0.78, 0.34), (0, 0, 0.14)),
        ("RL", ( 0.85,  0.80, 0.34), (0, 0, 0.0)),
        ("RR", (-0.85,  0.80, 0.34), (0, 0, 0.0)),
    ]:
        put("SM_Kart_Wheel_LOD0", wn, wp, wr, chassis_mat)
    put("SM_Kart_SteeringWheel_LOD0", "Steer", (0, -0.04, 0.94), (0, 0, 0), chassis_mat)
    if with_bit:
        spawn_seated_bit(origin, rot_z)
    elif bot_helmet_mat is not None:
        put("SM_Kart_BotHelmet_LOD0", "Helmet", (0, 0.45, 0.96), (0, 0, 0), bot_helmet_mat)

# ---- RENDER 1: Hero Kart with Real HD Bit + 3 Color Variants ----
hide_all_sm(True)
clear_temp_clones()
make_stage_floor((0, 0), (30, 30))
assemble_kart("HeroRed", (0.0, 0.0, 0.0), math.radians(-22), mat_red, with_bit=True)
assemble_kart("BotBlue", (-2.6, 1.3, 0.0), math.radians(-12), mat_blue, bot_helmet_mat=mat_blue)
assemble_kart("BotYel",  ( 2.7, 1.4, 0.0), math.radians(-30), mat_yellow, bot_helmet_mat=mat_orange)
# Add BoostPad & HazardPad & Cones in foreground
clone_obj(bpy.data.objects["SM_Kart_BoostPad_LOD0"], "PV_Clone_BP", (-2.2, -2.5, 0.0), (0, 0, math.radians(-18)), mat_red)
clone_obj(bpy.data.objects["SM_Kart_HazardPad_LOD0"], "PV_Clone_HP", (2.3, -2.3, 0.0), (0, 0, math.radians(15)), mat_red)
clone_obj(bpy.data.objects["SM_Kart_Cone_LOD0"], "PV_Clone_C1", (-3.8, -1.6, 0.0), (0, 0, 0), mat_red)
clone_obj(bpy.data.objects["SM_Kart_TireBarrier_LOD0"], "PV_Clone_TB", (4.0, -0.5, 0.0), (0, 0, 0), mat_red)
aim_cam((0.4, -7.8, 4.4), (0.0, 0.2, 0.85), lens=44.0)
sc.render.filepath = os.path.join(OUT_DIR, "preview_Kart_Hero.png")
bpy.ops.render.render(write_still=True)

# ---- RENDER 2: Close-up of Hero Kart + Bit (3/4 front-side to inspect cockpit fit!) ----
clear_temp_clones()
assemble_kart("CloseRed", (0.0, 0.0, 0.0), math.radians(-35), mat_red, with_bit=True)
aim_cam((0.0, -4.6, 2.35), (0.0, 0.0, 0.95), lens=48.0)
sc.render.filepath = os.path.join(OUT_DIR, "preview_Kart_BitFit.png")
bpy.ops.render.render(write_still=True)

# ---- RENDER 3: Gates & Track Props (StartGate, AnswerGate, 4 tinted AnswerArches, BoostPad, HazardPad) ----
clear_temp_clones()
make_stage_floor((0, 4), (45, 45))
clone_obj(bpy.data.objects["SM_Kart_StartGate_LOD0"],  "PV_Clone_SG", (0.0, 12.0, 0.0), (0, 0, 0), mat_red)
clone_obj(bpy.data.objects["SM_Kart_AnswerGate_LOD0"], "PV_Clone_AG", (0.0,  3.5, 0.0), (0, 0, 0), mat_blue)
for i, (ax, am) in enumerate([(-4.6, mat_blue), (-1.55, mat_orange), (1.55, mat_red), (4.6, mat_yellow)]):
    clone_obj(bpy.data.objects["SM_Kart_AnswerArch_LOD0"], f"PV_Clone_AA{i}", (ax, -3.5, 0.0), (0, 0, 0), am)
clone_obj(bpy.data.objects["SM_Kart_BoostPad_LOD0"],  "PV_Clone_BP2", (-2.6, -7.2, 0.0), (0, 0, 0), mat_red)
clone_obj(bpy.data.objects["SM_Kart_HazardPad_LOD0"], "PV_Clone_HP2", ( 2.6, -7.2, 0.0), (0, 0, 0), mat_red)
clone_obj(bpy.data.objects["SM_Kart_TireBarrier_LOD0"], "PV_Clone_TB1", (-6.8, -1.5, 0.0), (0, 0, 0), mat_red)
clone_obj(bpy.data.objects["SM_Kart_TireBarrier_LOD0"], "PV_Clone_TB2", ( 6.8, -1.5, 0.0), (0, 0, 0), mat_red)
clone_obj(bpy.data.objects["SM_Kart_Cone_LOD0"], "PV_Clone_CN1", (-5.4, -7.0, 0.0), (0, 0, 0), mat_red)
clone_obj(bpy.data.objects["SM_Kart_Cone_LOD0"], "PV_Clone_CN2", ( 5.4, -7.0, 0.0), (0, 0, 0), mat_red)
aim_cam((0.0, -19.5, 9.2), (0.0, 2.0, 2.4), lens=36.0)
sc.render.filepath = os.path.join(OUT_DIR, "preview_Gates_Props.png")
bpy.ops.render.render(write_still=True)

# ---- RENDER 4: LOD0 / LOD1 / LOD2 Side-by-Side Row (tz-modeli.md §7) ----
clear_temp_clones()
make_stage_floor((0, 0), (35, 35))
lod_showcase = [
    ("Chassis",    -5.4, 0.0, 1.0),
    ("Wheel",      -2.6, 0.34, 1.5),
    ("BoostPad",    0.0, 0.0, 0.85),
    ("HazardPad",   2.8, 0.0, 0.85),
    ("AnswerArch",  5.8, 0.0, 0.55),
]
for mname, x0, z0, scf in lod_showcase:
    for lv in (0, 1, 2):
        ob = clone_obj(bpy.data.objects[f"SM_Kart_{mname}_LOD{lv}"], f"PV_Clone_LOD_{mname}_{lv}",
                       (x0, lv * 3.6 - 3.6, z0), (0, 0, math.radians(-20)), mat_red)
        ob.scale = Vector((scf, scf, scf))
aim_cam((0.2, -16.8, 9.2), (0.2, 0.0, 0.65), lens=38.0)
sc.render.filepath = os.path.join(OUT_DIR, "preview_lods.png")
bpy.ops.render.render(write_still=True)

print("PREVIEWS_DONE")
'''


def run_cmd(cmd, env=None):
    print(">>>", " ".join(cmd))
    res = subprocess.run(cmd, env=env, capture_output=True, text=True)
    if res.stdout:
        print(res.stdout[-3000:])
    if res.returncode != 0:
        print("STDERR:", res.stderr[-3000:])
        raise RuntimeError(f"Command failed ({res.returncode}): {cmd[0]}")
    return res.stdout


def main():
    os.makedirs(BUILD_DIR, exist_ok=True)
    qa_json = os.path.join(BUILD_DIR, "qa_table.json")
    preview_only = "--preview-only" in sys.argv

    if not preview_only:
        # 1) Export geometry + neutral tint atlas via official tools/iqa_export.py
        base_json = os.path.join(BUILD_DIR, "kart_tint.json")
        env_base = os.environ.copy()
        env_base["KART_TINT_COLOR"] = "tint"
        env_base["IQA_TEX"] = "1024"
        env_base["IQA_Q"] = "84"
        run_cmd([BLENDER, "-b", "--factory-startup", "-P", EXPORTER, "--", base_json, KART_PY], env=env_base)

        # 2) Export 3 ready racing color atlases (red, blue, yellow) to embed alongside neutral tint
        extra_tex = {}
        extra_texS = {}
        for preset in ("red", "blue", "yellow"):
            p_json = os.path.join(BUILD_DIR, f"kart_{preset}.json")
            env_p = os.environ.copy()
            env_p["KART_TINT_COLOR"] = preset
            env_p["IQA_TEX"] = "1024"
            env_p["IQA_Q"] = "84"
            run_cmd([BLENDER, "-b", "--factory-startup", "-P", EXPORTER, "--", p_json, KART_PY], env=env_p)
            d_p = json.load(open(p_json, encoding="utf-8"))
            for k, v in d_p["tex"].items():
                if "BC" in k or k == next(iter(d_p["tex"])):
                    extra_tex[f"kart_{preset}"] = v
                    if k in d_p.get("texS", {}):
                        extra_texS[f"kart_{preset}"] = d_p["texS"][k]
                    break

        # 3) Package window.KART_SRC into iqa_kart.js (standard iqa_*.js format)
        bundle = json.load(open(base_json, encoding="utf-8"))
        bundle["tex"].update(extra_tex)
        bundle["texS"].update(extra_texS)
        bundle["meta"] = {
            "tintBandV": [0.875, 1.0],
            "colors": {"tint": "T_Kart_BC", "red": "kart_red", "blue": "kart_blue", "yellow": "kart_yellow"},
            "mounts": {
                "wheel_FL": [-0.85, 0.34, 0.78],
                "wheel_FR": [ 0.85, 0.34, 0.78],
                "wheel_RL": [-0.85, 0.34, -0.80],
                "wheel_RR": [ 0.85, 0.34, -0.80],
                "steeringWheel": [0.0, 0.94, 0.04],
                "bitDriver": [0.0, 0.28, -0.45],
                "botHelmet": [0.0, 0.96, -0.45],
            },
            "note": "Coordinates in game space (+Y up, +Z forward matching mg_kart.js; rotate kart root +PI if matching iqa_export -Z facade)."
        }
        js_payload = json.dumps(bundle, separators=(",", ":"))
        with open(OUT_JS, "w", encoding="utf-8") as fh:
            fh.write("/* ІнфоКвест HD · K-KART-M (KART_SRC) · Карт із Бітом (3 кольори + tint), ворота-відповіді, турбо й занос (3 LOD) */\n")
            fh.write(f"window.KART_SRC='{js_payload}';\n")
        sz_kb = os.path.getsize(OUT_JS) // 1024
        print(f"FINAL iqa_kart.js: {len(bundle['m'])} models, {len(bundle['tex'])} textures, {sz_kb} KB (limit 1536 KB)")
        assert sz_kb <= 1500, f"iqa_kart.js exceeds 1.5 MB limit: {sz_kb} KB"

    # 4) Run §5 QA validation + render 4 Cycles CPU 32-sample previews
    tmp_py = os.path.join(BUILD_DIR, "_qa_preview.py")
    with open(tmp_py, "w", encoding="utf-8") as fh:
        fh.write(BLENDER_QA_AND_PREVIEW)
    run_cmd([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "-P", tmp_py, "--", KART_PY, SCRIPT_DIR, os.path.join(ROOT, "iqa_bit.js"), qa_json])


if __name__ == "__main__":
    main()
