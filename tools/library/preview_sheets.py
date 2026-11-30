"""ІнфоКвест: аркуші превʼю всіх моделей гри за категоріями -> assets/library/preview/<категорія>.jpg
Спершу: node tools/library/inventory.js  (дає assets/library/inventory.json)
Запуск: blender -b --factory-startup -P tools/library/preview_sheets.py [-- категорія ...]
Кожна модель підігнана під клітинку (масштаб між моделями НЕ зберігається), підпис: id і трикутники LOD0/1/2."""
import bpy, json, os, sys, math
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
exec(open(os.path.join(ROOT, "tools", "intro", "iq_blender.py"), encoding="utf-8").read())   # dec_mesh, js_json, mat_tex, load_bit…
OUT = os.path.join(ROOT, "assets", "library", "preview")
INV = json.load(open(os.path.join(ROOT, "assets", "library", "inventory.json"), encoding="utf-8"))
VAR = {"iqa_animals.js": "ANI_SRC", "iqa_bit.js": "BIT_SRC", "iqa_bosses.js": "BOSS_SRC", "iqa_club.js": "CLUB_SRC", "iqa_forest.js": "FOREST_SRC",
       "iqa_kart.js": "KART_SRC", "iqa_newyear.js": "NY_SRC", "iqa_obby.js": "OBBY_SRC", "iqa_outfits.js": "OUTFITS_SRC", "iqa_world.js": "WLD_SRC", "iqa_xmas.js": "XMAS_SRC"}
COLS, DX, DY = 8, 2.1, 5.6


def tex_mat(url, key):
    img = data_image(url, "T_" + key.replace(".", "_"))
    return mat_tex("M_" + key, img, closest=img.size[0] <= 64, rough=.7)


def build(g, name, texdict, onetex, parent, off=(0, 0, 0)):
    """Один меш формату гри; матеріали — з g.mats (пакети IQA) або одна палітра пакета."""
    me = dec_mesh(g, name)
    mats = g.get("mats")
    if mats:
        for m in mats:
            me.materials.append(tex_mat(texdict[m["map"]], m["map"]) if m.get("map") in texdict else mat_col("#B0B0B0"))
        for st, cnt, mi in g.get("groups", []):
            for p in me.polygons[st // 3:(st + cnt) // 3]:
                p.material_index = mi
    else:
        me.materials.append(tex_mat(onetex[1], onetex[0]) if onetex else mat_col("#B0B0B0"))
    return new_obj(name, me, parent, v3(*off))


def make(m):
    """Модель з інвентаря -> порожній обʼєкт-корінь із мешами найдетальнішого рівня."""
    pack, mid = m["pack"], m["id"]
    leaf = mid.split("/")[-1]
    if mid == "BIT":
        return load_bit("PV_Bit", hands="#F2F2F2")["root"]
    root = new_obj("PV_" + mid.replace("/", "_"), None)
    if pack.startswith("index.html"):
        I = _iqa()
        g = js_json("iqa_lod0.js", "IQA_SRC0")["m"].get(mid) or I["m"][mid]
        build(g, leaf, I["tex"], None, root)
        return root
    D = js_json(pack, VAR[pack])
    T = D.get("tex")
    one = (pack[4:-3], T) if isinstance(T, str) else None
    if pack == "iqa_bit.js":                                   # шапки Біта
        build(D["hats"][leaf]["0"], leaf, {}, ("bit_map", T["map"]), root)
    elif pack == "iqa_outfits.js":
        if mid.startswith("hats/"):
            h = D["hats"][leaf]
            build(h["lod"][0], leaf, {}, ("outfit_" + h["tex"], T[h["tex"]]), root)
        else:
            o = D["outfits"][leaf]
            for p, lv in o["parts"].items():
                build(lv[0], leaf + "_" + p, {}, ("outfit_" + o["tex"], T[o["tex"]]), root, D["piv"][p])
    elif pack == "iqa_animals.js":
        if mid.startswith("props/"):
            build(D["props"][leaf], leaf, {}, one, root)
        else:
            A = D["list"][leaf]
            for q in A["lod"]["0"]:
                build(q["g"], leaf + "_" + q["p"], {}, one, root, A["piv"][q["p"]])
    else:
        e = D["m"][leaf]
        if "tris" in e:                                        # плоский формат IQA.m (kart, obby, forest, xmas)
            build(e, leaf, T, None, root)
        else:                                                  # частини {p, g} (боси, клуб, Новий рік, світ)
            for i, q in enumerate(e["0"]):
                build(q["g"], "%s_%d" % (leaf, i), {}, one, root)
    return root


def bounds(root):
    pts = [o.matrix_world @ Vector(c) for o in [root] + list(root.children_recursive) if o.type == "MESH" for c in o.bound_box]
    return Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)])


def sheet(cat, items):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _cache.pop("iqa", None)
    S = bpy.context.scene
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    S.collection.objects.link(cam)
    S.camera = cam
    cam.data.type = "ORTHO"
    cam.rotation_euler = (math.radians(66), 0, 0)
    R = cam.rotation_euler.to_matrix()
    ink = mat_emit("PV_Ink", "#1B2A4A", 1.0)
    pts = []
    for i, m in enumerate(items):
        x, y = (i % COLS) * DX, -(i // COLS) * DY
        try:
            root = make(m)
        except Exception as e:
            print("PREVIEW !!", m["pack"], m["id"], repr(e))
            continue
        root.rotation_mode = "XYZ"
        root.rotation_euler = (0, 0, math.radians(-28))            # півоберта до камери — видно фасад і бік
        bpy.context.view_layer.update()
        lo, hi = bounds(root)
        k = 1.5 / max(max(hi - lo), 1e-3)
        root.scale = root.scale * k
        root.location = Vector((x, y, 0)) - Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)) * k
        cu = bpy.data.curves.new("L", "FONT")
        cu.body = m["id"].split("/")[-1] + "\n" + " / ".join(str(t) if t else "-" for t in m["tris"]) + ("" if m["refs"] else "  (not used)")
        cu.size, cu.align_x = 0.13, "CENTER"
        cu.materials.append(ink)
        t = bpy.data.objects.new("L", cu)
        S.collection.objects.link(t)
        t.rotation_euler = cam.rotation_euler
        t.location = (x, y - 1.5, 0)
        pts += [Vector((x - DX / 2, y - 2.6, 0)), Vector((x + DX / 2, y, 0)), Vector((x, y, 1.6))]
    P = [R.inverted() @ p for p in pts]                         # у координатах камери: x вправо, y вгору
    x0, x1, y0, y1 = min(p.x for p in P), max(p.x for p in P), min(p.y for p in P), max(p.y for p in P)
    w, h = x1 - x0 + 0.6, y1 - y0 + 0.6
    cam.location = R @ Vector(((x0 + x1) / 2, (y0 + y1) / 2, 80))
    cam.data.ortho_scale, cam.data.clip_end = max(w, h), 300
    S.render.resolution_x, S.render.resolution_y = 2400, max(4, int(2400 * h / w))
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    S.collection.objects.link(sun)
    sun.data.energy, sun.data.color, sun.rotation_euler = 3.2, (1, .96, .88), (math.radians(48), 0, math.radians(-35))
    W = bpy.data.worlds.new("W")
    W.use_nodes = True
    W.node_tree.nodes["Background"].inputs[0].default_value = (.82, .9, 1, 1)
    W.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    S.world = W
    try:
        S.render.engine = "BLENDER_EEVEE_NEXT"
    except TypeError:
        S.render.engine = "BLENDER_EEVEE"
    S.view_settings.view_transform = "Standard"
    S.render.image_settings.file_format, S.render.image_settings.quality = "JPEG", 88   # PNG виходили по 2–10 МБ
    S.render.filepath = os.path.join(OUT, cat + ".jpg")
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", cat, len(items), "->", S.render.filepath)


os.makedirs(OUT, exist_ok=True)
want = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
cats = {}
for m in INV:
    if m["pack"] != "iqa_td_field.js":
        cats.setdefault(m["cat"], []).append(m)
for cat, items in cats.items():
    if not want or cat in want:
        sheet(cat, sorted(items, key=lambda m: (m.get("where") or "", m["pack"], m["id"])))
