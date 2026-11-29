#!/usr/bin/env python3
"""
Builds iqa_outfits_ext.js from KayKit - Adventurers Character Pack v2.1.0.unitypackage (CC0):
  - 21 official alternative color textures (_alt_A, _alt_B, _alt_C for all 7 outfits)
    -> expands Wardrobe from 7 to 28 outfit skins with ZERO extra body geometry!
  - 8 official 3D KayKit accessories (LOD0/1/2 in iqaDec format) fitted to Bit's hands/back:
      wrench (Engineer), spellbook (Mage), wand (Mage), staff (Druid),
      shield (Knight -> armL), sword (Knight -> armR), quiver (Ranger -> body back),
      potion (Blue Elixir -> armR)

Usage:
  python assets/incoming/OutfitsExt/build_outfits_ext.py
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
OUT_JS = os.path.join(ROOT, "iqa_outfits_ext.js")

BLENDER_CANDIDATES = [
    os.environ.get("BLENDER_BIN", ""),
    r"C:\Program Files\Blender Foundation\Blender 4.5\blender.exe",
    os.path.expanduser("~/Applications/Blender.app/Contents/MacOS/Blender"),
    "/Applications/Blender.app/Contents/MacOS/Blender",
    "blender",
]
BLENDER = next((p for p in BLENDER_CANDIDATES if p and (os.path.exists(p) or p == "blender")), "blender")

OUTFIT_BASES = ["knight", "mage", "barbarian", "rogue", "ranger", "druid", "engineer"]
ALTS = ["A", "B", "C"]

# 8 hand/back accessories with exact attachment bone and target dimensions in Bit local space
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

argv = sys.argv[sys.argv.index("--") + 1:]
EXTRACT_DIR, SPEC_JSON, OUT_JSON = argv[0], argv[1], argv[2]

spec = json.load(open(SPEC_JSON, encoding="utf-8"))
tmp_webp = os.path.join(EXTRACT_DIR, "_webp")
os.makedirs(tmp_webp, exist_ok=True)

b64 = lambda b: base64.b64encode(b).decode("ascii")
q16 = lambda x, a, b: int(round((x - a) / max(b - a, 1e-6) * 65534 - 32767))

def save_webp(img_path, size=256, qual=82):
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
        "tris": len(index) // 3,
        "verts": len(verts),
        "box": [round(x, 4) for x in lo + hi],
        "pos": b64(pos),
        "nrm": b64(nrm),
        "uv": b64(uvs),
        "idx": b64(idx),
        "i32": big,
    }

def export_3lods(obj):
    out = []
    for ratio in (1.0, 0.75, 0.50):
        cp = bpy.data.objects.new(obj.name + "_lod", obj.data.copy())
        bpy.context.scene.collection.objects.link(cp)
        if ratio < 0.99:
            mod = cp.modifiers.new("dec", "DECIMATE")
            mod.decimate_type = 'COLLAPSE'
            mod.ratio = ratio
        out.append(encode_game_mesh(cp))
        me = cp.data
        bpy.data.objects.remove(cp, do_unlink=True)
        bpy.data.meshes.remove(me)
    return out

# 1) Encode all 21 alt textures (256px + 128px WebP)
tex_map = {}
tex_map_s = {}
alts_out = {}
for base in spec["bases"]:
    for alt in spec["alts"]:
        tid = f"{base}_alt_{alt}"
        p = os.path.join(EXTRACT_DIR, f"{tid}.png")
        tex_map[tid] = save_webp(p, size=256, qual=82)
        tex_map_s[tid] = save_webp(p, size=128, qual=76)
        alts_out[f"{base}_{alt.lower()}"] = {"base": base, "tex": tid}

# 2) Import & fit 8 KayKit 3D props
props_out = {}
for pr in spec["props"]:
    clear_scene()
    fbx_path = os.path.join(EXTRACT_DIR, pr["fbx"])
    bpy.ops.import_scene.fbx(filepath=fbx_path)
    bpy.context.view_layer.update()

    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    if not meshes:
        raise RuntimeError(f"No mesh in {pr['fbx']}")
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    for ob in meshes:
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        me.transform(ob.matrix_world)
        for uv in list(me.uv_layers)[1:]:
            me.uv_layers.remove(uv)
        if me.uv_layers:
            me.uv_layers[0].name = "UVMap"
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    me_j = bpy.data.meshes.new(pr["id"])
    bm.to_mesh(me_j)
    bm.free()
    obj = bpy.data.objects.new(pr["id"], me_j)
    bpy.context.scene.collection.objects.link(obj)

    # Convert Blender Z-up -> Game Y-up: (bx, by, bz) -> (bx, bz, -by)
    for v in obj.data.vertices:
        bx, by, bz = v.co.x, v.co.y, v.co.z
        v.co = Vector((bx, bz, -by))
    obj.data.update()

    # Uniform scale to target_len and center cleanly on grip/body
    vs = obj.data.vertices
    lo = [min(v.co[k] for v in vs) for k in range(3)]
    hi = [max(v.co[k] for v in vs) for k in range(3)]
    span = max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2], 1e-4)
    sc = pr["target_len"] / span
    cx, cz = (lo[0] + hi[0]) * 0.5, (lo[2] + hi[2]) * 0.5
    # For long tools/weapons, put grip near lower 28% of Y; for shield/quiver/book/potion center Y
    cy = lo[1] + (hi[1] - lo[1]) * (0.28 if pr["id"] in ("wrench", "wand", "staff", "sword") else 0.5)
    for v in vs:
        v.co = Vector(((v.co.x - cx) * sc, (v.co.y - cy) * sc, (v.co.z - cz) * sc))
    obj.data.update()

    lods = export_3lods(obj)
    props_out[pr["id"]] = {
        "attach": pr["attach"],
        "tex": pr["tex"],
        "pos": pr["pos"],
        "rot": pr["rot"],
        "lod": lods,
    }
    print(f"  PROP {pr['id']:10s} ({pr['attach']:4s}, tex={pr['tex']:8s}): LOD tris = {[l['tris'] for l in lods]}")

bundle = {"tex": tex_map, "texS": tex_map_s, "alts": alts_out, "props": props_out}
with open(OUT_JSON, "w", encoding="utf-8") as fh:
    json.dump(bundle, fh, separators=(",", ":"))
print(f"EXPORTED: {len(tex_map)} alt textures + {len(props_out)} props")
'''


def main():
    assert os.path.exists(PKG_PATH), f"Package not found: {PKG_PATH}"
    wanted = {}
    for base in OUTFIT_BASES:
        for alt in ALTS:
            wanted[f"{base}_texture_alt_{alt}.png"] = f"{base}_alt_{alt}.png"
    for pr in PROPS:
        wanted[pr["fbx"]] = pr["fbx"]

    with tempfile.TemporaryDirectory(prefix="kaykit_ext_") as tmp_dir:
        print(f"[1/2] Extracting {len(wanted)} files from KayKit Adventurers v2.1...")
        guid_to_name = {}
        with tarfile.open(PKG_PATH, "r:gz") as tf:
            members = tf.getmembers()
            for m in members:
                if m.name.endswith("/pathname"):
                    guid = m.name.split("/")[0]
                    p = tf.extractfile(m).read().decode("utf-8", errors="ignore").splitlines()[0].strip()
                    bn = os.path.basename(p)
                    if bn in wanted:
                        guid_to_name[guid] = wanted[bn]
            for m in members:
                if m.name.endswith("/asset"):
                    guid = m.name.split("/")[0]
                    if guid in guid_to_name:
                        out_f = os.path.join(tmp_dir, guid_to_name[guid])
                        with open(out_f, "wb") as fh:
                            fh.write(tf.extractfile(m).read())

        missing = [v for v in wanted.values() if not os.path.exists(os.path.join(tmp_dir, v))]
        assert not missing, f"Missing extracted files: {missing}"
        print(f"  Extracted all {len(wanted)} files cleanly.")

        spec_json = os.path.join(tmp_dir, "_spec.json")
        out_json = os.path.join(tmp_dir, "_out.json")
        b_script = os.path.join(tmp_dir, "_run.py")
        with open(spec_json, "w", encoding="utf-8") as fh:
            json.dump({"bases": OUTFIT_BASES, "alts": ALTS, "props": PROPS}, fh)
        with open(b_script, "w", encoding="utf-8") as fh:
            fh.write(BLENDER_SCRIPT)

        print(f"[2/2] Running Blender 4.5 LTS to encode WebP textures & 3-LOD props...")
        r = subprocess.run(
            [BLENDER, "-b", "--factory-startup", "-P", b_script, "--", tmp_dir, spec_json, out_json],
            capture_output=True, text=True
        )
        if r.returncode != 0:
            print(r.stdout[-2500:])
            print(r.stderr[-2500:])
            sys.exit(r.returncode)
        for line in r.stdout.splitlines():
            if line.startswith("  PROP") or line.startswith("EXPORTED:"):
                print(line)

        raw = open(out_json, encoding="utf-8").read()
        with open(OUT_JS, "w", encoding="utf-8") as fh:
            fh.write("window.OUTFITS_EXT_SRC = " + json.dumps(raw) + ";\n")
        print(f"DONE: {OUT_JS} ({os.path.getsize(OUT_JS)/1024:.1f} KB)")


if __name__ == "__main__":
    main()
