#!/usr/bin/env python3
"""ІнфоКвест HD · K-OUTFIT: підгонка 7 костюмів персонажів KayKit Adventurers + EXTRA під шарніри Біта (iqa_bit.js).
Персонажі: knight (Лицар), mage (Маг), barbarian (Варвар), rogue (Розбійник), ranger (Слідопит), druid (Друїд), engineer (Інженер).
Голова й обличчя лишаються Біта; частини тіла (body + плащ/рюкзак/колчан, legL, legR, armL, armR) і 5 нових шапок
(KnightHelmet, MageHat, BearHat, RogueMask, EngineerGoggles) точно припасовані до piv з iqa_bit.js з 3 рівнями LOD (0/1/2).

Запуск:
  python3 tools/build_outfits_pack.py
"""
import base64
import json
import math
import os
import struct
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADV_FREE = os.path.expanduser("~/Work/Ассети ІнфоКвест/KayKit/Adventurers/KayKit_Adventurers_2.0_FREE/Characters/gltf")
ADV_EXTRA_CH = os.path.expanduser("~/Work/Ассети ІнфоКвест/KayKit/Adventurers_EXTRA (з Unity)/KayKit/Characters/KayKit - Adventurers (for Unity)/Models/Characters")
ADV_EXTRA_TX = os.path.expanduser("~/Work/Ассети ІнфоКвест/KayKit/Adventurers_EXTRA (з Unity)/KayKit/Characters/KayKit - Adventurers (for Unity)/Textures")
PREV_DIR = os.path.join(ROOT, "assets", "kenney", "preview")
OUT_JS = os.path.join(ROOT, "iqa_outfits.js")

DEFAULT_BLENDER = (
    os.environ.get("BLENDER_BIN")
    or next(
        (p for p in [
            os.path.expanduser("~/Applications/Blender.app/Contents/MacOS/Blender"),
            "/Applications/Blender.app/Contents/MacOS/Blender",
            "/usr/local/bin/blender",
            "/usr/bin/blender",
        ] if os.path.exists(p)),
        "blender",
    )
)

# Специфікація 7 костюмів і 5 нових шапок для Біта
OUTFITS = [
    {
        "id": "knight",
        "name": "Лицар",
        "src": os.path.join(ADV_FREE, "Knight.glb"),
        "tex_hint": os.path.join(ADV_FREE, "knight_texture.png"),
        "body": ["Knight_Body", "Knight_Cape"],
        "armL": ["Knight_ArmRight"],   # у Біта armL = -X (ліворуч від глядача ззаду)
        "armR": ["Knight_ArmLeft"],    # у Біта armR = +X
        "legL": ["Knight_LegRight"],
        "legR": ["Knight_LegLeft"],
        "hat": {
            "id": "KnightHelmet",
            "name": "Шолом лицаря",
            "meshes": ["Knight_Helmet", "Knight_HelmetVisor"],
            "clip_y_min": 1.56,  # прибираємо нижній комір шолома, щоб не перекривав екран Біта
            "width": 1.44,
            "height": 0.80,
            "depth": 1.12,
            "y_base": 0.24,
            "z_off": 0.03,
            "hideAnt": True,
        },
    },
    {
        "id": "mage",
        "name": "Маг",
        "src": os.path.join(ADV_FREE, "Mage.glb"),
        "tex_hint": os.path.join(ADV_FREE, "mage_texture.png"),
        "body": ["Mage_Body", "Mage_Cape"],
        "armL": ["Mage_ArmRight"],
        "armR": ["Mage_ArmLeft"],
        "legL": ["Mage_LegRight"],
        "legR": ["Mage_LegLeft"],
        "hat": {
            "id": "MageHat",
            "name": "Капелюх мага",
            "meshes": ["Mage_Hat"],
            "width": 1.92,
            "height": 1.08,
            "depth": 1.54,
            "y_base": 0.28,
            "z_off": -0.02,
            "hideAnt": True,
        },
    },
    {
        "id": "barbarian",
        "name": "Варвар",
        "src": os.path.join(ADV_FREE, "Barbarian.glb"),
        "tex_hint": os.path.join(ADV_FREE, "barbarian_texture.png"),
        "body": ["Barbarian_Body"],
        "armL": ["Barbarian_ArmRight"],
        "armR": ["Barbarian_ArmLeft"],
        "legL": ["Barbarian_LegRight"],
        "legR": ["Barbarian_LegLeft"],
        "hat": {
            "id": "BearHat",
            "name": "Ведмежа шапка",
            "meshes": ["Barbarian_BearHat"],
            "width": 1.44,
            "height": 0.78,
            "depth": 1.10,
            "y_base": 0.22,
            "z_off": 0.04,
            "hideAnt": True,
        },
    },
    {
        "id": "rogue",
        "name": "Розбійник",
        "src": os.path.join(ADV_FREE, "Rogue_Hooded.glb"),
        "tex_hint": os.path.join(ADV_FREE, "rogue_texture.png"),
        "body": ["RogueHooded_Body", "RogueHooded_Cape"],
        "armL": ["RogueHooded_ArmRight"],
        "armR": ["RogueHooded_ArmLeft"],
        "legL": ["RogueHooded_LegRight"],
        "legR": ["RogueHooded_LegLeft"],
        "hat": {
            "id": "RogueMask",
            "name": "Маска розбійника",
            "meshes": ["RogueHooded_Mask"],
            "width": 1.46,
            "height": 0.34,
            "depth": 1.08,
            "y_base": -0.45,
            "z_off": 0.02,
            "hideAnt": False,
        },
    },
    {
        "id": "ranger",
        "name": "Слідопит",
        "src": os.path.join(ADV_FREE, "Ranger.glb"),
        "tex_hint": os.path.join(ADV_FREE, "ranger_texture.png"),
        "body": ["Ranger_Body", "Ranger_Cape", "Ranger_Quiver"],
        "armL": ["Ranger_ArmRight"],
        "armR": ["Ranger_ArmLeft"],
        "legL": ["Ranger_LegRight"],
        "legR": ["Ranger_LegLeft"],
        "hat": None,
    },
    {
        "id": "druid",
        "name": "Друїд",
        "src": os.path.join(ADV_EXTRA_CH, "Druid.fbx"),
        "tex_hint": os.path.join(ADV_EXTRA_TX, "Druid", "druid_texture.png"),
        "body": ["Druid_Body", "Druid_Backpack"],
        "armL": ["Druid_ArmRight"],
        "armR": ["Druid_ArmLeft"],
        "legL": ["Druid_LegRight"],
        "legR": ["Druid_LegLeft"],
        "hat": None,
    },
    {
        "id": "engineer",
        "name": "Інженер",
        "src": os.path.join(ADV_EXTRA_CH, "Engineer.fbx"),
        "tex_hint": os.path.join(ADV_EXTRA_TX, "Engineer", "engineer_texture.png"),
        "body": ["Engineer_Body", "Engineer_Backpack"],
        "armL": ["Engineer_ArmRight"],
        "armR": ["Engineer_ArmLeft"],
        "legL": ["Engineer_LegRight"],
        "legR": ["Engineer_LegLeft"],
        "hat": {
            "id": "EngineerGoggles",
            "name": "Окуляри інженера",
            "meshes": ["Engineer_Goggles"],
            "width": 1.46,
            "height": 0.36,
            "depth": 1.06,
            "y_base": 0.14,
            "z_off": 0.03,
            "hideAnt": False,
        },
    },
]


def run_in_blender():
    import bpy
    import bmesh
    from mathutils import Matrix, Vector, Euler

    # Читаємо реальні шарніри й голову Біта з iqa_bit.js (для точної підгонки й рендера превʼю)
    bit_txt = open(os.path.join(ROOT, "iqa_bit.js"), encoding="utf-8").read()
    bit_data = json.loads(bit_txt[bit_txt.index("='") + 2: bit_txt.rindex("';")])
    piv = bit_data["piv"]

    tmp_dir = tempfile.mkdtemp()
    b64 = lambda b: base64.b64encode(b).decode()

    def q16(x, a, b):
        return int(round((x - a) / max(b - a, 1e-6) * 65534 - 32767))

    def save_webp(img_path, size=256, qual=82):
        im = bpy.data.images.load(img_path, check_existing=False)
        if im.size[0] > size:
            im.scale(size, size * im.size[1] // im.size[0])
        out_p = os.path.join(tmp_dir, f"t_{len(os.listdir(tmp_dir))}.webp")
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
        parts = [bpy.data.objects[n] for n in names if n in bpy.data.objects]
        if not parts:
            raise RuntimeError(f"Не знайдено меші {names}")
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
        """Blender Z-up (фасад -Y) -> Game Y-up (фасад +Z): (bx, by, bz) -> (bx, bz, -by), det=+1."""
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
        # У Game space (Y-up, front +Z): KayKit body ~ y 0.36..1.31 (h~0.95), w~0.84
        # Біт body local (piv=[0, 0.4, 0]): x [-0.32..0.32], y [-0.04..0.73], z [-0.33..0.33]
        lo, hi = bbox_of(obj)
        # Масштабуємо за тулубом (без урахування довгого плаща, що тягнеться до y=0.05)
        sx, sy, sz = 0.84, 0.80, 0.86
        cx = (lo[0] + hi[0]) / 2.0
        y_hip = 0.38  # висота поясу в KayKit
        for v in obj.data.vertices:
            v.co = Vector(((v.co.x - cx) * sx, (v.co.y - y_hip) * sy - 0.02, v.co.z * sz))
        obj.data.update()

    def fit_leg(obj, side):
        # KayKit leg: y 0..0.53 (h=0.53), x ~ [0.05..0.29] або [-0.29..-0.05]
        # Біт leg local (piv=[±0.155, 0.44, 0]): y [-0.44..+0.02], центр по X = 0
        lo, hi = bbox_of(obj)
        cx = (lo[0] + hi[0]) / 2.0
        cz = (lo[2] + hi[2]) / 2.0
        h = max(hi[1] - lo[1], 0.1)
        sy = 0.46 / h
        sx, sz = 1.08, 0.96
        for v in obj.data.vertices:
            v.co = Vector(((v.co.x - cx) * sx, (v.co.y - lo[1]) * sy - 0.44, (v.co.z - cz) * sz + 0.03))
        obj.data.update()

    def fit_arm(obj, side):
        # KayKit arm у T-позі вздовж -X (side='L') або +X (side='R'), y ~ 0.96..1.26
        # Переводимо плече в (0,0,0), повертаємо на ±64° навколо Z донизу (як у Біта), підганяємо довжину ~0.58 м
        lo, hi = bbox_of(obj)
        cy = (lo[1] + hi[1]) / 2.0
        cz = (lo[2] + hi[2]) / 2.0
        # Точка плеча — ближчий до тіла край руки (~±0.24 від центру)
        sh_x = hi[0] - 0.10 if side == "L" else lo[0] + 0.10
        span_x = max(abs(lo[0] - sh_x) if side == "L" else abs(hi[0] - sh_x), 0.2)
        s = 0.62 / span_x
        ang = math.radians(64.0 if side == "L" else -64.0)
        ca, sa = math.cos(ang), math.sin(ang)
        for v in obj.data.vertices:
            lx = (v.co.x - sh_x) * s
            ly = (v.co.y - cy) * s * 0.92
            lz = (v.co.z - cz) * s * 0.92
            rx = lx * ca - ly * sa
            ry = lx * sa + ly * ca
            v.co = Vector((rx + (-0.04 if side == "L" else 0.04), ry + 0.02, lz))
        obj.data.update()

    def build_bit_head_bvh():
        """Будує точне BVH-дерево реальної HD-голови Біта в локальному просторі head (Game Y-up) для контролю колізій."""
        from mathutils.bvhtree import BVHTree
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

    def push_outside_head(obj, margin=0.036, ant_clear=False):
        """Виштовхує всі вершини шапки, що потрапили всередину голови Біта (або ближче ніж margin), плавно назовні."""
        pushed = 0
        # Коробка антени Біта в локальному просторі head
        ant_x0, ant_x1 = 0.16, 0.44
        ant_y0, ant_y1 = 0.36, 0.83
        ant_z0, ant_z1 = -0.13, 0.11
        for v in obj.data.vertices:
            p = v.co
            loc, nrm, _, dist = bit_head_bvh.find_nearest(p)
            if loc is not None:
                # Перевіряємо бік поверхні (нормаль голови спрямована назовні)
                rel = p - loc
                signed = rel.dot(nrm)
                # Додатково перевіряємо еліпсоїд-оболонку TV-голови Біта (x±0.66, y±0.43, z±0.463)
                inside_box = (abs(p.x) < 0.66 + margin and abs(p.y) < 0.43 + margin and abs(p.z) < 0.463 + margin)
                if signed < margin and inside_box:
                    out_dir = nrm if nrm.length > 1e-4 else p.normalized()
                    v.co = loc + out_dir * margin
                    pushed += 1
            if ant_clear:
                p = v.co
                if ant_x0 <= p.x <= ant_x1 and ant_y0 <= p.y <= ant_y1 and ant_z0 <= p.z <= ant_z1:
                    # Опускаємо ремінець окулярів трохи нижче кореня антени
                    v.co = Vector((p.x, min(p.y, ant_y0 - 0.025), p.z))
                    pushed += 1
        obj.data.update()
        return pushed

    def fit_hat(obj, spec):
        # Якщо потрібно, обрізаємо нижній комір шолома, щоб відкрити обличчя Біта
        if "clip_y_min" in spec:
            y_cut = spec["clip_y_min"]
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            del_faces = [f for f in bm.faces if sum(v.co.y for v in f.verts) / len(f.verts) < y_cut]
            if del_faces:
                bmesh.ops.delete(bm, geom=del_faces, context='FACES')
            bm.to_mesh(obj.data)
            bm.free()
            obj.data.update()
        # Непропорційна підгонка під широку й неглибоку TV-голову Біта (1.32 × 0.86 × 0.925)
        lo, hi = bbox_of(obj)
        w = max(hi[0] - lo[0], 0.1)
        h = max(hi[1] - lo[1], 0.1)
        d = max(hi[2] - lo[2], 0.1)
        cx = (lo[0] + hi[0]) / 2.0
        cz = (lo[2] + hi[2]) / 2.0
        sx = spec["width"] / w
        sy = spec.get("height", h * sx) / h
        sz = spec.get("depth", d * sx) / d
        for v in obj.data.vertices:
            nx = (v.co.x - cx) * sx
            ny = (v.co.y - lo[1]) * sy + spec["y_base"]
            nz = (v.co.z - cz) * sz + spec["z_off"]
            v.co = Vector((nx, ny, nz))
        obj.data.update()
        pushed = push_outside_head(obj, margin=0.038, ant_clear=not spec.get("hideAnt", False))
        # Перевіряємо залишкові проникнення після корекції
        rem = 0
        for v in obj.data.vertices:
            loc, nrm, _, _ = bit_head_bvh.find_nearest(v.co)
            if loc is not None and (v.co - loc).dot(nrm) < 0.005 and abs(v.co.x) < 0.66 and abs(v.co.y) < 0.43 and abs(v.co.z) < 0.463:
                rem += 1
        print(f"  HAT {spec['id']:16s}: pushed={pushed:3d} verts, remaining_inside={rem}, hideAnt={spec.get('hideAnt', False)}")

    def encode_game_mesh(obj):
        """Кодує меш, що вже у Game space (Y-up, front +Z), у формат iqaDec() з iqa_bit.js."""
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
        """Повертає [LOD0 (~62%), LOD1 (~34%), LOD2 (~18%)] у форматі iqaDec(), щоб пакет тримався ≤ 1,5 МБ."""
        out = []
        for ratio in (0.54, 0.30, 0.16):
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

    tex_map = {}
    tex_map_s = {}
    outfits_out = {}
    hats_out = {}
    # Для превʼю зберігаємо готові геометрії частин усіх 7 костюмів
    preview_pack = []

    for spec in OUTFITS:
        clear_scene()
        src = spec["src"]
        if src.endswith(".glb") or src.endswith(".gltf"):
            bpy.ops.import_scene.gltf(filepath=src)
        else:
            bpy.ops.import_scene.fbx(filepath=src)
        bpy.context.view_layer.update()

        oid = spec["id"]
        tex_map[oid] = save_webp(spec["tex_hint"], size=256, qual=82)
        tex_map_s[oid] = save_webp(spec["tex_hint"], size=128, qual=76)

        parts_lods = {}
        part_tris = {}
        pv_parts = {}

        for pname in ("body", "legL", "legR", "armL", "armR"):
            ob = join_named(spec[pname], f"OF_{oid}_{pname}")
            transform_to_game_space(ob)
            if pname == "body":
                fit_body(ob)
            elif pname in ("legL", "legR"):
                fit_leg(ob, pname[-1])
            else:
                fit_arm(ob, pname[-1])
            lods = export_3lods(ob)
            parts_lods[pname] = lods
            part_tris[pname] = [l["tris"] for l in lods]
            pv_parts[pname] = lods[0]

        hat_id = None
        if spec["hat"]:
            hs = spec["hat"]
            hat_id = hs["id"]
            hob = join_named(hs["meshes"], f"OF_{oid}_{hat_id}")
            transform_to_game_space(hob)
            fit_hat(hob, hs)
            hlods = export_3lods(hob)
            hats_out[hat_id] = {"n": hs["name"], "tex": oid, "hideAnt": bool(hs.get("hideAnt", False)), "lod": hlods}
            part_tris[hat_id] = [l["tris"] for l in hlods]
            pv_parts["hat"] = hlods[0]
            pv_parts["hideAnt"] = bool(hs.get("hideAnt", False))

        outfits_out[oid] = {"n": spec["name"], "tex": oid, "hat": hat_id, "parts": parts_lods}
        preview_pack.append((oid, spec["tex_hint"], pv_parts))
        t0 = sum(v[0] for v in part_tris.values())
        t1 = sum(v[1] for v in part_tris.values())
        t2 = sum(v[2] for v in part_tris.values())
        print(f"OUTFIT {oid:10s} ({spec['name']:10s}) LOD0/1/2 = {t0}/{t1}/{t2} tris | hat={hat_id}")

    bundle = {
        "piv": piv,
        "tex": tex_map,
        "texS": tex_map_s,
        "outfits": outfits_out,
        "hats": hats_out,
    }
    js = f"/* ІнфоКвест HD · K-OUTFIT (OUTFITS_SRC) · 7 костюмів і 5 шапок KayKit Adventurers під шарніри Біта */\nwindow.OUTFITS_SRC='{json.dumps(bundle, separators=(',', ':'))}';\n"
    with open(OUT_JS, "w", encoding="utf-8") as fh:
        fh.write(js)
    sz = os.path.getsize(OUT_JS)
    print(f"FINAL iqa_outfits.js: {len(outfits_out)} outfits, {len(hats_out)} hats, {len(tex_map)} textures, {sz // 1024} KB")

    # ---------------- Рендер превʼю всіх 7 костюмів на реальній голові Біта (спереду й ззаду) ----------------
    def decode_to_blender(entry, name, offset_game, mat):
        """Декодує iqaDec() меш (Game Y-up, front +Z) назад у Blender (Z-up, front -Y) для превʼю."""
        n = entry["verts"]
        B = entry["box"]
        q = struct.unpack(f"<{n * 3}h", base64.b64decode(entry["pos"]))
        uvs = struct.unpack(f"<{n * 2}f", base64.b64decode(entry["uv"]))
        idx_raw = base64.b64decode(entry["idx"])
        fmt = "I" if entry.get("i32") else "H"
        idx = struct.unpack(f"<{len(idx_raw) // (4 if entry.get('i32') else 2)}{fmt}", idx_raw)
        ox, oy, oz = offset_game
        verts = []
        for i in range(n):
            gx = B[0] + (q[i * 3] + 32767) / 65534 * (B[3] - B[0]) + ox
            gy = B[1] + (q[i * 3 + 1] + 32767) / 65534 * (B[4] - B[1]) + oy
            gz = B[2] + (q[i * 3 + 2] + 32767) / 65534 * (B[5] - B[2]) + oz
            # Game (gx, gy, gz) -> Blender (gx, -gz, gy)
            verts.append((gx, -gz, gy))
        faces = [(idx[i], idx[i + 1], idx[i + 2]) for i in range(0, len(idx), 3)]
        me = bpy.data.meshes.new(name)
        me.from_pydata(verts, [], faces)
        uvl = me.uv_layers.new(name="UVMap")
        for poly in me.polygons:
            for li in poly.loop_indices:
                vi = me.loops[li].vertex_index
                uvl.data[li].uv = (uvs[vi * 2], uvs[vi * 2 + 1])
        if mat:
            me.materials.append(mat)
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob

    def make_tex_mat(name, img_path):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        bsdf = next(nd for nd in m.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')
        tx = m.node_tree.nodes.new('ShaderNodeTexImage')
        tx.image = bpy.data.images.load(img_path, check_existing=True)
        m.node_tree.links.new(tx.outputs['Color'], bsdf.inputs['Base Color'])
        return m

    def make_flat_mat(name, col):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        bsdf = next(nd for nd in m.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')
        bsdf.inputs['Base Color'].default_value = col
        return m

    # Витягаємо текстуру голови Біта з iqa_bit.js у тимчасовий файл
    bit_tex_b64 = bit_data["tex"]["map"].split(",", 1)[1]
    bit_tex_p = os.path.join(tmp_dir, "bit_map.webp")
    open(bit_tex_p, "wb").write(base64.b64decode(bit_tex_b64))

    clear_scene()
    m_bit_atlas = make_tex_mat("PV_BitAtlas", bit_tex_p)
    m_bit_head = make_flat_mat("PV_BitHead", (0.28, 0.72, 0.52, 1.0))
    m_bit_dark = make_flat_mat("PV_BitDark", (0.12, 0.36, 0.28, 1.0))
    bit_head_entries = [q for q in bit_data["lod"]["0"] if q["p"] in ("head", "ant")]

    for idx_c, (oid, tex_p, pv_parts) in enumerate(preview_pack):
        x0 = (idx_c - (len(preview_pack) - 1) / 2.0) * 2.25
        m_char = make_tex_mat(f"PV_{oid}", tex_p)
        # 1) Голова + антена Біта (як у makeAvatar: повні шапки/шоломи з hideAnt ховають антену)
        for qi, q in enumerate(bit_head_entries):
            if q["p"] == "ant" and pv_parts.get("hideAnt"):
                continue
            p = piv[q["p"]]
            mat = m_bit_head if q["s"] == 1 else (m_bit_dark if q["s"] == 2 else m_bit_atlas)
            decode_to_blender(q["g"], f"PV_{oid}_bit_{qi}", (x0 + p[0], p[1], p[2]), mat)
        # 2) Частини костюма на шарнірах Біта
        for pname in ("body", "legL", "legR", "armL", "armR"):
            p = piv[pname]
            decode_to_blender(pv_parts[pname], f"PV_{oid}_{pname}", (x0 + p[0], p[1], p[2]), m_char)
        if "hat" in pv_parts:
            p = piv["head"]
            decode_to_blender(pv_parts["hat"], f"PV_{oid}_hat", (x0 + p[0], p[1], p[2]), m_char)

    os.makedirs(PREV_DIR, exist_ok=True)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.display.shading.light = 'STUDIO'
    sc.display.shading.color_type = 'TEXTURE'
    sc.render.resolution_x = 1400
    sc.render.resolution_y = 520
    sc.world.use_nodes = False
    sc.world.color = (0.85, 0.91, 0.96)

    cam_d = bpy.data.cameras.new("PV_Cam")
    cam_d.type = 'ORTHO'
    cam_d.ortho_scale = 17.5
    cam = bpy.data.objects.new("PV_Cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    for tag, cx_cam, cy_cam, cz_cam in (
        ("front", 0.0, -12.0, 2.2),
        ("back", 0.0, 12.0, 2.8),
        ("side", -6.5, -10.5, 2.4),
    ):
        cam.location = (cx_cam, cy_cam, cz_cam)
        cam.rotation_euler = (Vector((0.0, 0.0, 1.15)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        out_png = os.path.join(PREV_DIR, f"outfits_bit_{tag}.png")
        sc.render.filepath = out_png
        bpy.ops.render.render(write_still=True)
        print(f"PREVIEW saved: {out_png}")


def _in_blender():
    try:
        import bpy  # noqa: F401
        return True
    except ImportError:
        return False


if __name__ == "__main__":
    if _in_blender():
        run_in_blender()
    else:
        cmd = [DEFAULT_BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "-P", os.path.abspath(__file__)]
        sys.exit(subprocess.run(cmd, cwd=ROOT).returncode)
