# ІнфоКвест: Blender-скрипти ассетів -> один компактний JSON-пакет для index.html
# Запуск (без вікна):
#   Blender -b --factory-startup -P tools/iqa_export.py -- <out.json> <asset1.py> [asset2.py ...]
# Кожен меш сцени стає окремою моделлю (id = ім'я об'єкта без префікса SM_).
# Розташування об'єкта (location) ігнорується: опорна точка = початок координат меша.
# Кожен матеріал = своя група індексів. Текстури (Base Color і Emission з Image Texture
# вузлів) зберігаються один раз у WebP і вшиваються як data URL.
# Осі: Blender Z-вгору, фасад -Y  ->  гра Y-вгору, фасад -Z:  (x, y, z) -> (-x, z, y).
# Змінні оточення: IQA_TEX (розмір текстури, 1024), IQA_Q (якість WebP, 82), IQA_PFX (префікс id, щоб імена біомів не збігались).
import bpy, sys, os, runpy, json, base64, struct, tempfile, re

argv = sys.argv[sys.argv.index("--") + 1:]
OUT, SRCS = argv[0], argv[1:]
TEX = int(os.environ.get("IQA_TEX", 1024))
QUAL = int(os.environ.get("IQA_Q", 82))

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for src in SRCS:
    runpy.run_path(src, run_name="__main__")

b64 = lambda b: base64.b64encode(b).decode()
tmp = tempfile.mkdtemp()
TEXS = {}


def tex_name(img):
    if img is None:
        return None
    if img.name in TEXS:
        return img.name
    im = img.copy()
    if im.size[0] > TEX:
        im.scale(TEX, TEX * im.size[1] // im.size[0])
    path = os.path.join(tmp, "t%d.webp" % len(TEXS))
    sc = bpy.context.scene
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    s = sc.render.image_settings
    s.file_format = 'WEBP'
    s.quality = QUAL
    s.color_mode = 'RGB'
    im.save_render(path, scene=sc)
    with open(path, "rb") as f:
        TEXS[img.name] = "data:image/webp;base64," + b64(f.read())
    return img.name


def linked_image(mat, names):
    if not mat or not mat.use_nodes:
        return None
    for nd in mat.node_tree.nodes:
        if nd.type == 'BSDF_PRINCIPLED':
            for n in names:
                if n in nd.inputs and nd.inputs[n].is_linked:
                    src = nd.inputs[n].links[0].from_node
                    if src.type == 'TEX_IMAGE':
                        return src.image
    return None


def mat_desc(m):
    em = linked_image(m, ("Emission Color", "Emission"))
    st = 1.0
    if m and m.use_nodes:
        for nd in m.node_tree.nodes:
            if nd.type == 'BSDF_PRINCIPLED' and "Emission Strength" in nd.inputs:
                st = nd.inputs["Emission Strength"].default_value
    return {"map": tex_name(linked_image(m, ("Base Color",))), "emis": tex_name(em),
            "emisK": round(st, 2) if em else 0}


def q16(x, a, b):
    return int(round((x - a) / max(b - a, 1e-6) * 65534 - 32767))


def export_mesh(ob, dg):
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    me.calc_loop_triangles()
    rs = ob.matrix_world.to_3x3()               # обертання й масштаб, без зсуву
    nm = rs.inverted().transposed()
    uvl = me.uv_layers.active.data if me.uv_layers.active else None
    cn = me.corner_normals if hasattr(me, "corner_normals") else None
    verts, keymap, mats, by_mat = [], {}, [], {}
    for lt in me.loop_triangles:
        mat = me.materials[lt.material_index] if me.materials else None
        if mat not in mats:
            mats.append(mat)
        tri = []
        for li in lt.loops:
            p = rs @ me.vertices[me.loops[li].vertex_index].co
            n = (nm @ (cn[li].vector if cn else me.loops[li].normal)).normalized()
            uv = tuple(uvl[li].uv) if uvl else (0.0, 0.0)
            P, N = (-p.x, p.z, p.y), (-n.x, n.z, n.y)
            key = tuple(round(c, 4) for c in P) + tuple(round(c, 2) for c in N) + tuple(round(c, 5) for c in uv)
            if key not in keymap:
                keymap[key] = len(verts)
                verts.append((P, N, uv))
            tri.append(keymap[key])
        by_mat.setdefault(mats.index(mat), []).append(tri)
    ev.to_mesh_clear()
    index, groups = [], []
    for mi in range(len(mats)):
        st = len(index)
        for t in by_mat.get(mi, []):
            index.extend(t)
        groups.append([st, len(index) - st, mi])
    lo = [min(v[0][k] for v in verts) for k in range(3)]
    hi = [max(v[0][k] for v in verts) for k in range(3)]
    pos = b"".join(struct.pack("<3h", *[q16(v[0][k], lo[k], hi[k]) for k in range(3)]) for v in verts)
    nrm = b"".join(struct.pack("<3b", *[max(-127, min(127, int(round(v[1][k] * 127)))) for k in range(3)]) for v in verts)
    uvs = b"".join(struct.pack("<2f", *v[2]) for v in verts)
    big = len(verts) > 65535
    idx = b"".join(struct.pack("<I" if big else "<H", i) for i in index)
    return {"tris": len(index) // 3, "verts": len(verts), "box": [round(x, 4) for x in lo + hi],
            "pos": b64(pos), "nrm": b64(nrm), "uv": b64(uvs), "idx": b64(idx), "i32": big,
            "groups": groups, "mats": [mat_desc(m) for m in mats]}


dg = bpy.context.evaluated_depsgraph_get()
models = {}
for ob in sorted([o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith("SM_")], key=lambda o: o.name):  # допоміжні меші (підлога превʼю тощо) пропускаємо
    mid = os.environ.get("IQA_PFX", "") + re.sub(r"^SM_(Nordic_|Japanese_|Japan_|Desert_|Ancient_|School_)?", "", ob.name)
    models[mid] = m = export_mesh(ob, dg)
    print("IQA %-16s %5d tris %5d verts box %s" % (mid, m["tris"], m["verts"], m["box"]))

with open(OUT, "w") as f:
    json.dump({"tex": TEXS, "m": models}, f, separators=(",", ":"))
print("IQA bundle %s: %d models, %d textures, %d KB" % (OUT, len(models), len(TEXS), os.path.getsize(OUT) // 1024))
