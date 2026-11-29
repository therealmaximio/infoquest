#!/usr/bin/env python3
"""Rebuilds iqa_outfits.js at FULL 100% HD KayKit Adventurers v2.1.0 geometry (ZERO decimation on LOD0),
crisp 512x512 WebP textures, and improved fuller heroic proportions + seamless shoulders on Bit.
Also upgrades iqa_outfits_ext.js alt textures to 512x512 WebP q92.
"""

import json
import os
import subprocess
import sys
import tarfile
import tempfile

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(SCRIPT_DIR)))
PKG_PATH = os.environ.get(
    "KAYKIT_ADV_PKG",
    r"E:\3D\3D\KayKit - Adventurers Character Pack v2.1.0.unitypackage",
)
OUT_OUTFITS = os.path.join(ROOT, "iqa_outfits.js")
OUT_EXT = os.path.join(ROOT, "iqa_outfits_ext.js")

BLENDER_CANDIDATES = [
    os.environ.get("BLENDER_BIN", ""),
    r"C:\Program Files\Blender Foundation\Blender 4.5\blender.exe",
    os.path.expanduser("~/Applications/Blender.app/Contents/MacOS/Blender"),
    "/Applications/Blender.app/Contents/MacOS/Blender",
    "blender",
]
BLENDER = next((p for p in BLENDER_CANDIDATES if p and (os.path.exists(p) or p == "blender")), "blender")

OUTFITS = [
    {
        "id": "knight", "name": "Лицар", "fbx": "Knight.fbx", "tex": "knight_texture.png",
        "body": ["Knight_Body", "Knight_Cape"],
        "armL": ["Knight_ArmRight"], "armR": ["Knight_ArmLeft"],
        "legL": ["Knight_LegRight"], "legR": ["Knight_LegLeft"],
        "hat": {"id": "KnightHelmet", "name": "Шолом лицаря", "meshes": ["Knight_Helmet", "Knight_HelmetVisor"],
                "clip_y_min": 1.56, "width": 1.44, "height": 0.80, "depth": 1.12, "y_base": 0.24, "z_off": 0.03, "hideAnt": True},
    },
    {
        "id": "mage", "name": "Маг", "fbx": "Mage.fbx", "tex": "mage_texture.png",
        "body": ["Mage_Body", "Mage_Cape"],
        "armL": ["Mage_ArmRight"], "armR": ["Mage_ArmLeft"],
        "legL": ["Mage_LegRight"], "legR": ["Mage_LegLeft"],
        "hat": {"id": "MageHat", "name": "Капелюх мага", "meshes": ["Mage_Hat"],
                "width": 1.92, "height": 1.08, "depth": 1.54, "y_base": 0.28, "z_off": -0.02, "hideAnt": True},
    },
    {
        "id": "barbarian", "name": "Варвар", "fbx": "Barbarian.fbx", "tex": "barbarian_texture.png",
        "body": ["Barbarian_Body"],
        "armL": ["Barbarian_ArmRight"], "armR": ["Barbarian_ArmLeft"],
        "legL": ["Barbarian_LegRight"], "legR": ["Barbarian_LegLeft"],
        "hat": {"id": "BearHat", "name": "Ведмежа шапка", "meshes": ["Barbarian_BearHat"],
                "width": 1.44, "height": 0.78, "depth": 1.10, "y_base": 0.22, "z_off": 0.04, "hideAnt": True},
    },
    {
        "id": "rogue", "name": "Розбійник", "fbx": "Rogue_Hooded.fbx", "tex": "rogue_texture.png",
        "body": ["RogueHooded_Body", "RogueHooded_Cape"],
        "armL": ["RogueHooded_ArmRight"], "armR": ["RogueHooded_ArmLeft"],
        "legL": ["RogueHooded_LegRight"], "legR": ["RogueHooded_LegLeft"],
        "hat": {"id": "RogueMask", "name": "Маска розбійника", "meshes": ["RogueHooded_Mask"],
                "width": 1.46, "height": 0.34, "depth": 1.08, "y_base": -0.45, "z_off": 0.02, "hideAnt": False},
    },
    {
        "id": "ranger", "name": "Слідопит", "fbx": "Ranger.fbx", "tex": "ranger_texture.png",
        "body": ["Ranger_Body", "Ranger_Cape", "Ranger_Quiver"],
        "armL": ["Ranger_ArmRight"], "armR": ["Ranger_ArmLeft"],
        "legL": ["Ranger_LegRight"], "legR": ["Ranger_LegLeft"],
        "hat": None,
    },
    {
        "id": "druid", "name": "Друїд", "fbx": "Druid.fbx", "tex": "druid_texture.png",
        "body": ["Druid_Body", "Druid_Backpack"],
        "armL": ["Druid_ArmRight"], "armR": ["Druid_ArmLeft"],
        "legL": ["Druid_LegRight"], "legR": ["Druid_LegLeft"],
        "hat": None,
    },
    {
        "id": "engineer", "name": "Інженер", "fbx": "Engineer.fbx", "tex": "engineer_texture.png",
        "body": ["Engineer_Body", "Engineer_Backpack"],
        "armL": ["Engineer_ArmRight"], "armR": ["Engineer_ArmLeft"],
        "legL": ["Engineer_LegRight"], "legR": ["Engineer_LegLeft"],
        "hat": {"id": "EngineerGoggles", "name": "Окуляри інженера", "meshes": ["Engineer_Goggles"],
                "width": 1.46, "height": 0.36, "depth": 1.06, "y_base": 0.14, "z_off": 0.03, "hideAnt": False},
    },
]

ALTS = ["A", "B", "C"]
PROPS = [
    {"id": "wrench",    "fbx": "engineer_Wrench.fbx",    "tex": "engineer", "attach": "armR", "target_len": 0.78, "pos": [0.06, -0.34, 0.16], "rot": [0.75, 0.0, -0.12]},
    {"id": "spellbook", "fbx": "spellbook_open.fbx",     "tex": "mage",     "attach": "armR", "target_len": 0.56, "pos": [0.08, -0.30, 0.24], "rot": [0.38, -0.35, 0.15]},
    {"id": "wand",      "fbx": "wand.fbx",               "tex": "mage",     "attach": "armR", "target_len": 0.66, "pos": [0.06, -0.34, 0.16], "rot": [0.85, 0.0, -0.10]},
    {"id": "staff",     "fbx": "druid_staff.fbx",        "tex": "druid",    "attach": "armR", "target_len": 1.38, "pos": [0.08, -0.32, 0.16], "rot": [0.35, 0.0, -0.08]},
    {"id": "shield",    "fbx": "shield_badge_color.fbx", "tex": "knight",   "attach": "armL", "target_len": 0.72, "pos": [-0.16, -0.26, 0.16],"rot": [0.0, -0.55, 0.0]},
    {"id": "sword",     "fbx": "sword_1handed.fbx",      "tex": "knight",   "attach": "armR", "target_len": 0.96, "pos": [0.06, -0.34, 0.16], "rot": [0.85, 0.0, -0.10]},
    {"id": "quiver",    "fbx": "quiver.fbx",             "tex": "ranger",   "attach": "body", "target_len": 0.76, "pos": [0.05, 0.36, -0.36], "rot": [0.15, 0.0, 0.35]},
    {"id": "potion",    "fbx": "potion_large_blue.fbx",  "tex": "mage",     "attach": "armR", "target_len": 0.44, "pos": [0.06, -0.34, 0.20], "rot": [0.22, 0.0, 0.0]},
]

BLENDER_SCRIPT = r'''
import base64, json, math, os, struct, sys
import bpy, bmesh
from mathutils import Vector, Euler
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:]
EXTRACT_DIR, SPEC_JSON, OUT_MAIN_JSON, OUT_EXT_JSON, BIT_JS = argv[0], argv[1], argv[2], argv[3], argv[4]

spec = json.load(open(SPEC_JSON, encoding="utf-8"))
bit_txt = open(BIT_JS, encoding="utf-8").read()
bit_data = json.loads(bit_txt[bit_txt.index("='") + 2: bit_txt.rindex("';")])
piv = bit_data["piv"]

tmp_webp = os.path.join(EXTRACT_DIR, "_webp")
os.makedirs(tmp_webp, exist_ok=True)

b64 = lambda b: base64.b64encode(b).decode("ascii")
q16 = lambda x, a, b: int(round((x - a) / max(b - a, 1e-6) * 65534 - 32767))

def save_webp(img_path, size=512, qual=92):
    im = bpy.data.images.load(img_path, check_existing=False)
    if im.size[0] > size:
        im.scale(size, max(1, size * im.size[1] // im.size[0]))
    out_p = os.path.join(tmp_webp, f"t_{len(os.listdir(tmp_webp))}.webp")
    sc = bpy.context.scene
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    s = sc.render.image_settings
    s.file_format = 'WEBP'
    s.quality = qual
    s.color_mode = 'RGB'
    im.save_render(out_p, scene=sc)
    bpy.data.images.remove(im)
    with open(out_p, "rb") as fh:
        return "data:image/webp;base64," + b64(fh.read())

def clear_scene():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.meshes):
        if m.users == 0:
            bpy.data.meshes.remove(m)

def join_named(names, out_name):
    # Support case-insensitive / suffix matching if FBX appends .001
    by_name = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
    parts = []
    for n in names:
        if n in by_name:
            parts.append(by_name[n])
        else:
            cand = [o for k, o in by_name.items() if k.lower() == n.lower() or k.lower().startswith(n.lower() + ".")]
            parts.extend(cand)
    if not parts:
        raise RuntimeError(f"Meshes {names} not found! Available: {sorted(by_name.keys())}")
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    for ob in parts:
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        me.transform(ob.matrix_world)
        for uv in list(me.uv_layers)[1:]:
            me.uv_layers.remove(uv)
        if me.uv_layers:
            me.uv_layers[0].name = "UVMap"
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    me_out = bpy.data.meshes.new(out_name)
    bm.to_mesh(me_out)
    bm.free()
    obj = bpy.data.objects.new(out_name, me_out)
    bpy.context.scene.collection.objects.link(obj)
    return obj

def transform_to_game_space(obj):
    me = obj.data
    for v in me.vertices:
        bx, by, bz = v.co.x, v.co.y, v.co.z
        v.co = Vector((bx, bz, -by))
    me.update()

def bbox_of(obj):
    vs = obj.data.vertices
    lo = [min(v.co[i] for v in vs) for i in range(3)]
    hi = [max(v.co[i] for v in vs) for i in range(3)]
    return lo, hi

def fit_body(obj):
    # Fuller heroic KayKit torso proportioned seamlessly under Bit's TV head
    lo, hi = bbox_of(obj)
    sx, sy, sz = 0.90, 0.84, 0.90
    cx = (lo[0] + hi[0]) / 2.0
    y_hip = 0.38
    for v in obj.data.vertices:
        v.co = Vector(((v.co.x - cx) * sx, (v.co.y - y_hip) * sy - 0.03, v.co.z * sz))
    obj.data.update()

def fit_leg(obj, side):
    lo, hi = bbox_of(obj)
    cx = (lo[0] + hi[0]) / 2.0
    cz = (lo[2] + hi[2]) / 2.0
    h = max(hi[1] - lo[1], 0.1)
    sy = 0.47 / h
    sx, sz = 1.14, 1.06
    for v in obj.data.vertices:
        v.co = Vector(((v.co.x - cx) * sx, (v.co.y - lo[1]) * sy - 0.44, (v.co.z - cz) * sz + 0.03))
    obj.data.update()

def fit_arm(obj, side):
    # Seamless fuller sleeves & gauntlets tucked cleanly into shoulder pivot
    lo, hi = bbox_of(obj)
    cy = (lo[1] + hi[1]) / 2.0
    cz = (lo[2] + hi[2]) / 2.0
    sh_x = hi[0] - 0.08 if side == "L" else lo[0] + 0.08
    span_x = max(abs(lo[0] - sh_x) if side == "L" else abs(hi[0] - sh_x), 0.2)
    s = 0.65 / span_x
    ang = math.radians(66.0 if side == "L" else -66.0)
    ca, sa = math.cos(ang), math.sin(ang)
    for v in obj.data.vertices:
        lx = (v.co.x - sh_x) * s
        ly = (v.co.y - cy) * s * 0.96
        lz = (v.co.z - cz) * s * 0.96
        rx = lx * ca - ly * sa
        ry = lx * sa + ly * ca
        v.co = Vector((rx + (-0.02 if side == "L" else 0.02), ry + 0.03, lz))
    obj.data.update()

def build_bit_head_bvh():
    verts, tris = [], []
    for q in bit_data["lod"]["0"]:
        if q["p"] != "head":
            continue
        e = q["g"]
        n = e["verts"]
        B = e["box"]
        arr = struct.unpack(f"<{n * 3}h", base64.b64decode(e["pos"]))
        idx_raw = base64.b64decode(e["idx"])
        fmt = "I" if e.get("i32") else "H"
        idx = struct.unpack(f"<{len(idx_raw) // (4 if e.get('i32') else 2)}{fmt}", idx_raw)
        off = len(verts)
        for i in range(n):
            verts.append(Vector((
                B[0] + (arr[i * 3] + 32767) / 65534 * (B[3] - B[0]),
                B[1] + (arr[i * 3 + 1] + 32767) / 65534 * (B[4] - B[1]),
                B[2] + (arr[i * 3 + 2] + 32767) / 65534 * (B[5] - B[2]),
            )))
        for i in range(0, len(idx), 3):
            tris.append((idx[i] + off, idx[i + 1] + off, idx[i + 2] + off))
    return BVHTree.FromPolygons(verts, tris)

bit_head_bvh = build_bit_head_bvh()

def push_outside_head(obj, margin=0.038, ant_clear=False):
    ant_x0, ant_x1 = 0.16, 0.44
    ant_y0, ant_y1 = 0.36, 0.83
    ant_z0, ant_z1 = -0.13, 0.11
    for v in obj.data.vertices:
        p = v.co
        loc, nrm, _, _ = bit_head_bvh.find_nearest(p)
        if loc is not None:
            signed = (p - loc).dot(nrm)
            inside_box = (abs(p.x) < 0.66 + margin and abs(p.y) < 0.43 + margin and abs(p.z) < 0.463 + margin)
            if signed < margin and inside_box:
                out_dir = nrm if nrm.length > 1e-4 else p.normalized()
                v.co = loc + out_dir * margin
        if ant_clear:
            p = v.co
            if ant_x0 <= p.x <= ant_x1 and ant_y0 <= p.y <= ant_y1 and ant_z0 <= p.z <= ant_z1:
                v.co = Vector((p.x, min(p.y, ant_y0 - 0.025), p.z))
    obj.data.update()

def fit_hat(obj, hs):
    if "clip_y_min" in hs:
        y_cut = hs["clip_y_min"]
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        del_faces = [f for f in bm.faces if sum(v.co.y for v in f.verts) / len(f.verts) < y_cut]
        if del_faces:
            bmesh.ops.delete(bm, geom=del_faces, context='FACES')
        bm.to_mesh(obj.data)
        bm.free()
        obj.data.update()
    lo, hi = bbox_of(obj)
    w, h, d = max(hi[0] - lo[0], 0.1), max(hi[1] - lo[1], 0.1), max(hi[2] - lo[2], 0.1)
    cx, cz = (lo[0] + hi[0]) / 2.0, (lo[2] + hi[2]) / 2.0
    sx = hs["width"] / w
    sy = hs.get("height", h * sx) / h
    sz = hs.get("depth", d * sx) / d
    for v in obj.data.vertices:
        v.co = Vector(((v.co.x - cx) * sx, (v.co.y - lo[1]) * sy + hs["y_base"], (v.co.z - cz) * sz + hs["z_off"]))
    obj.data.update()
    push_outside_head(obj, margin=0.038, ant_clear=not hs.get("hideAnt", False))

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

def export_3lods(obj, ratios=(1.0, 0.72, 0.45)):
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

# 1. Build FULL-HD iqa_outfits.js
tex_map, tex_map_s, outfits_out, hats_out = {}, {}, {}, {}
for ospec in spec["outfits"]:
    clear_scene()
    bpy.ops.import_scene.fbx(filepath=ospec["fbx_path"])
    bpy.context.view_layer.update()

    oid = ospec["id"]
    tex_map[oid] = save_webp(ospec["tex_path"], size=512, qual=92)
    tex_map_s[oid] = save_webp(ospec["tex_path"], size=256, qual=84)

    parts_lods, part_tris = {}, {}
    for pname in ("body", "legL", "legR", "armL", "armR"):
        ob = join_named(ospec[pname], f"OF_{oid}_{pname}")
        transform_to_game_space(ob)
        if pname == "body": fit_body(ob)
        elif pname in ("legL", "legR"): fit_leg(ob, pname[-1])
        else: fit_arm(ob, pname[-1])
        lods = export_3lods(ob, (1.0, 0.72, 0.45))
        parts_lods[pname] = lods
        part_tris[pname] = [l["tris"] for l in lods]

    hat_id = None
    if ospec["hat"]:
        hs = ospec["hat"]
        hat_id = hs["id"]
        hob = join_named(hs["meshes"], f"OF_{oid}_{hat_id}")
        transform_to_game_space(hob)
        fit_hat(hob, hs)
        hlods = export_3lods(hob, (1.0, 0.72, 0.45))
        hats_out[hat_id] = {"n": hs["name"], "tex": oid, "hideAnt": bool(hs.get("hideAnt", False)), "lod": hlods}
        part_tris[hat_id] = [l["tris"] for l in hlods]

    outfits_out[oid] = {"n": ospec["name"], "tex": oid, "hat": hat_id, "parts": parts_lods}
    t0 = sum(v[0] for v in part_tris.values())
    t1 = sum(v[1] for v in part_tris.values())
    t2 = sum(v[2] for v in part_tris.values())
    print(f"HD OUTFIT {oid:10s} LOD0/1/2 = {t0}/{t1}/{t2} tris | hat={hat_id}")

main_bundle = {"piv": piv, "tex": tex_map, "texS": tex_map_s, "outfits": outfits_out, "hats": hats_out}
with open(OUT_MAIN_JSON, "w", encoding="utf-8") as fh:
    json.dump(main_bundle, fh, separators=(",", ":"))

# 2. Build crisp 512px iqa_outfits_ext.js (21 alts + 8 full-detail props)
ext_tex, ext_tex_s, ext_alts, ext_props = {}, {}, {}, {}
for item in spec["alt_textures"]:
    tid = item["id"]
    ext_tex[tid] = save_webp(item["path"], size=512, qual=92)
    ext_tex_s[tid] = save_webp(item["path"], size=256, qual=84)
    ext_alts[tid] = {"base": item["base"], "tex": tid}

for pr in spec["props"]:
    clear_scene()
    bpy.ops.import_scene.fbx(filepath=pr["fbx_path"])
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
    me_out = bpy.data.meshes.new("P_" + pr["id"])
    bm.to_mesh(me_out)
    bm.free()
    obj = bpy.data.objects.new("P_" + pr["id"], me_out)
    bpy.context.scene.collection.objects.link(obj)
    transform_to_game_space(obj)
    lo, hi = bbox_of(obj)
    span = max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2], 1e-4)
    sc = pr["target_len"] / span
    cx, cz = (lo[0] + hi[0]) / 2.0, (lo[2] + hi[2]) / 2.0
    cy = lo[1] + (hi[1] - lo[1]) * (0.22 if pr["attach"] != "body" else 0.5)
    for v in obj.data.vertices:
        v.co = Vector(((v.co.x - cx) * sc, (v.co.y - cy) * sc, (v.co.z - cz) * sc))
    obj.data.update()
    lods = export_3lods(obj, (1.0, 0.78, 0.52))
    ext_props[pr["id"]] = {"tex": pr["tex"], "attach": pr["attach"], "pos": pr["pos"], "rot": pr["rot"], "lod": lods}
    print(f"HD PROP {pr['id']:10s} LOD0/1/2 = {[l['tris'] for l in lods]}")

ext_bundle = {"tex": ext_tex, "texS": ext_tex_s, "alts": ext_alts, "props": ext_props}
with open(OUT_EXT_JSON, "w", encoding="utf-8") as fh:
    json.dump(ext_bundle, fh, separators=(",", ":"))
'''

def main():
    if not os.path.exists(PKG_PATH):
        raise SystemExit(f"Unity package not found: {PKG_PATH}")

    wanted_fbx = {o["fbx"] for o in OUTFITS} | {p["fbx"] for p in PROPS}
    wanted_tex = {o["tex"] for o in OUTFITS} | {f"{o['id']}_texture_alt_{a}.png" for o in OUTFITS for a in ALTS}

    with tempfile.TemporaryDirectory(prefix="iq_hd_outfits_") as tmp:
        extracted = {}
        with tarfile.open(PKG_PATH, "r:gz") as tf:
            guid_to_path = {}
            for m in tf.getmembers():
                if m.name.endswith("/pathname"):
                    g = m.name.split("/")[0]
                    p = tf.extractfile(m).read().decode("utf-8", errors="ignore").strip().splitlines()[0]
                    fn = os.path.basename(p)
                    if fn in wanted_fbx or fn in wanted_tex:
                        guid_to_path[g] = fn
            for m in tf.getmembers():
                if m.name.endswith("/asset"):
                    g = m.name.split("/")[0]
                    if g in guid_to_path:
                        fn = guid_to_path[g]
                        dst = os.path.join(tmp, fn)
                        with open(dst, "wb") as out:
                            out.write(tf.extractfile(m).read())
                        extracted[fn] = dst

        outfits_spec = []
        for o in OUTFITS:
            o2 = dict(o)
            o2["fbx_path"] = extracted[o["fbx"]]
            o2["tex_path"] = extracted[o["tex"]]
            outfits_spec.append(o2)

        alt_textures = []
        for o in OUTFITS:
            for a in ALTS:
                fn = f"{o['id']}_texture_alt_{a}.png"
                alt_textures.append({"id": f"{o['id']}_{a.lower()}", "base": o["id"], "path": extracted[fn]})

        props_spec = []
        for p in PROPS:
            p2 = dict(p)
            p2["fbx_path"] = extracted[p["fbx"]]
            props_spec.append(p2)

        spec_path = os.path.join(tmp, "spec.json")
        main_json = os.path.join(tmp, "main.json")
        ext_json = os.path.join(tmp, "ext.json")
        py_path = os.path.join(tmp, "run_blender.py")
        with open(spec_path, "w", encoding="utf-8") as fh:
            json.dump({"outfits": outfits_spec, "alt_textures": alt_textures, "props": props_spec}, fh)
        with open(py_path, "w", encoding="utf-8") as fh:
            fh.write(BLENDER_SCRIPT)

        cmd = [BLENDER, "--background", "--factory-startup", "--python", py_path, "--", tmp, spec_path, main_json, ext_json, os.path.join(ROOT, "iqa_bit.js")]
        res = subprocess.run(cmd, text=True, capture_output=True)
        for ln in (res.stdout + "\n" + res.stderr).splitlines():
            if any(k in ln for k in ("HD OUTFIT", "HD PROP", "Error", "Exception", "Traceback")):
                print(ln)
        if res.returncode != 0:
            raise SystemExit(res.returncode)

        with open(main_json, "r", encoding="utf-8") as fh:
            main_raw = fh.read()
        with open(OUT_OUTFITS, "w", encoding="utf-8") as fh:
            fh.write(f"/* ІнфоКвест HD · K-OUTFIT (OUTFITS_SRC) · 7 костюмів і 5 шапок KayKit Adventurers v2.1 (100% HD LOD0, 512px WebP) */\nwindow.OUTFITS_SRC='{main_raw}';\n")

        with open(ext_json, "r", encoding="utf-8") as fh:
            ext_raw = fh.read()
        with open(OUT_EXT, "w", encoding="utf-8") as fh:
            fh.write(f"/* ІнфоКвест HD · K-OUTFIT+ (OUTFITS_EXT_SRC) · 21 альт-розфарбовка (512px WebP) + 8 3D-аксесуарів KayKit v2.1 */\nwindow.OUTFITS_EXT_SRC='{ext_raw}';\n")

        print(f"DONE iqa_outfits.js: {os.path.getsize(OUT_OUTFITS) / 1024:.1f} KB")
        print(f"DONE iqa_outfits_ext.js: {os.path.getsize(OUT_EXT) / 1024:.1f} KB")

if __name__ == "__main__":
    main()
