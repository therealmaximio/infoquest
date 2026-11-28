# ІнфоКвест: Blender-скрипти ассетів -> один компактний JSON-пакет для index.html
# Запуск (без вікна):
#   Blender -b --factory-startup -P tools/iqa_export.py -- <out.json> <asset1.py> [asset2.py ...]
# Кожен меш сцени стає окремою моделлю (id = ім'я об'єкта без префікса SM_).
# Розташування об'єкта (location) ігнорується: опорна точка = початок координат меша.
# Кожен матеріал = своя група індексів. Текстури (Base Color і Emission з Image Texture
# вузлів) зберігаються один раз у WebP і вшиваються як data URL.
# Осі: Blender Z-вгору, фасад -Y  ->  гра Y-вгору, фасад -Z:  (x, y, z) -> (-x, z, y).
# Змінні оточення: IQA_TEX (розмір текстури, 1024), IQA_Q (якість WebP, 82), IQA_PFX (префікс id, щоб імена біомів не збігались).
#
# Рівні деталізації (docs/tz-modeli.md §2.6, §9):
#   SM_X_LOD0 / _LOD1 / _LOD2   — явні рівні; без суфікса = LOD0.
#   SM_X_Detail[_NN][_LODk]     — дрібниці: додаються до LOD0 і LOD1 (або лише до рівня k), у LOD2 їх немає.
#                                 Зсув деталі рахується від LOD0-обʼєкта моделі (у сцені вони стоять разом).
#   SM_X_COL                    — прохідні поверхні: кожен звʼязний шматок -> коробка-колізія [cx,cy,cz,w,h,d].
#   Нема LOD1/LOD2, а LOD0 >= AUTO_MIN трикутників -> рівні робить Decimate (40-50% / 15-25%).
#   LOD0 >= HQ_MIN трикутників і є LOD1 -> LOD0 іде в окремий HQ-пакет (гра вантажить його лише на потужних ПК).
# Текстури: tex (IQA_TEX, 1024) + texS (512, слабкі ПК) + texH (2048, HQ-пакет, якщо джерело більше 1024).
import bpy, bmesh, sys, os, runpy, json, base64, struct, tempfile, re

argv = sys.argv[sys.argv.index("--") + 1:]
OUT, SRCS = argv[0], argv[1:]
TEX = int(os.environ.get("IQA_TEX", 1024))
QUAL = int(os.environ.get("IQA_Q", 82))
AUTO_MIN, HQ_MIN = 2000, 2500

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for src in SRCS:
    runpy.run_path(src, run_name="__main__")

b64 = lambda b: base64.b64encode(b).decode()
tmp = tempfile.mkdtemp()
TEXS, TEXS_S, TEXS_H = {}, {}, {}


def save_webp(img, size):
    im = img.copy()
    if im.size[0] > size:
        im.scale(size, size * im.size[1] // im.size[0])
    path = os.path.join(tmp, "t%d.webp" % (len(TEXS) * 3 + len(TEXS_S) + len(TEXS_H)))
    sc = bpy.context.scene
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    s = sc.render.image_settings
    s.file_format = 'WEBP'
    s.quality = QUAL
    s.color_mode = 'RGB'
    im.save_render(path, scene=sc)
    bpy.data.images.remove(im)
    with open(path, "rb") as f:
        return "data:image/webp;base64," + b64(f.read())


def tex_name(img):
    if img is None:
        return None
    if img.name in TEXS:
        return img.name
    TEXS[img.name] = save_webp(img, TEX)
    TEXS_S[img.name] = save_webp(img, min(512, TEX))
    if img.size[0] > TEX:
        TEXS_H[img.name] = save_webp(img, 2048)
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


NAME_RE = re.compile(r"^(?P<base>.+?)(?P<det>_Detail(?:_\d+)?)?(?P<col>_COL)?(?:_LOD(?P<lod>\d))?$")


def tris_of(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def merged_obj(parts, anchor, name):
    """Склеює обʼєкти (з модифікаторами) в один тимчасовий меш у координатах відносно anchor."""
    dg = bpy.context.evaluated_depsgraph_get()
    bm, mats = bmesh.new(), []
    for ob in parts:
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        M = ob.matrix_world.copy()
        M.translation = M.translation - anchor
        me.transform(M)
        for uv in list(me.uv_layers)[1:]:
            me.uv_layers.remove(uv)
        if me.uv_layers:
            me.uv_layers[0].name = "UVMap"
        slots = list(me.materials) or [None]
        remap = []
        for m in slots:
            if m not in mats:
                mats.append(m)
            remap.append(mats.index(m))
        for p in me.polygons:
            p.material_index = remap[min(p.material_index, len(remap) - 1)]
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    out = bpy.data.meshes.new(name)
    bm.to_mesh(out)
    bm.free()
    for m in mats:
        out.materials.append(m)
    obj = bpy.data.objects.new(name, out)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def decimated(src, target, name):
    """Копія тимчасового меша, спрощена Decimate (Collapse) до ~target трикутників."""
    obj = bpy.data.objects.new(name, src.data.copy())
    bpy.context.scene.collection.objects.link(obj)
    mod = obj.modifiers.new("dec", "DECIMATE")
    mod.decimate_type = 'COLLAPSE'
    mod.ratio = max(0.02, min(1.0, target / max(1, tris_of(src))))
    return obj


def geo_only(e):
    return {k: e[k] for k in ("tris", "verts", "box", "pos", "nrm", "uv", "idx", "i32", "groups", "mats")}


def col_boxes(obs, anchor, dg):
    """Кожен звʼязний шматок _COL -> коробка в осях гри: [cx, cy, cz, w, h, d]."""
    out = []
    for ob in obs:
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        M = ob.matrix_world.copy()
        M.translation = M.translation - anchor
        me.transform(M)
        bm = bmesh.new()
        bm.from_mesh(me)
        seen = set()
        for v0 in bm.verts:
            if v0.index in seen:
                continue
            stack, isl = [v0], []
            seen.add(v0.index)
            while stack:
                v = stack.pop()
                isl.append(v.co.copy())
                for e in v.link_edges:
                    w = e.other_vert(v)
                    if w.index not in seen:
                        seen.add(w.index)
                        stack.append(w)
            P = [(-c.x, c.z, c.y) for c in isl]
            lo = [min(q[k] for q in P) for k in range(3)]
            hi = [max(q[k] for q in P) for k in range(3)]
            out.append([round((lo[k] + hi[k]) / 2, 3) for k in range(3)] + [round(hi[k] - lo[k], 3) for k in range(3)])
        bm.free()
        bpy.data.meshes.remove(me)
    return out


pfx = os.environ.get("IQA_PFX", "")
groups = {}
for ob in sorted([o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith("SM_")], key=lambda o: o.name):  # допоміжні меші (підлога превʼю тощо) пропускаємо
    raw = re.sub(r"^SM_(Nordic_|Japanese_|Japan_|Desert_|Ancient_|School_)?", "", ob.name)
    raw = re.sub(r"\.\d{3}$", "", raw)
    m = NAME_RE.match(raw)
    g = groups.setdefault(pfx + m.group("base"), {"lv": {}, "det": [], "col": []})
    if m.group("col"):
        g["col"].append(ob)
    elif m.group("det"):
        g["det"].append((ob, int(m.group("lod")) if m.group("lod") else None))
    else:
        g["lv"][int(m.group("lod") or 0)] = ob

models, hq = {}, {}
for mid, g in sorted(groups.items()):
    if 0 not in g["lv"]:
        print("IQA !! %s: немає LOD0 (лише %s) — пропущено" % (mid, sorted(g["lv"])))
        continue
    base0 = g["lv"][0]
    anchor = base0.matrix_world.translation.copy()
    dets = lambda k: [d for d, lk in g["det"] if (lk is None and k <= 1) or lk == k]
    tmp_obs, L = [], [None, None, None]
    # LOD0: без деталей — напряму (зберігає власні нормалі), з деталями — склейка
    if dets(0):
        o0 = merged_obj([base0] + dets(0), anchor, "IQA_TMP_" + mid + "_0")
        tmp_obs.append(o0)
    else:
        o0 = base0
    dg = bpy.context.evaluated_depsgraph_get()
    L[0] = export_mesh(o0, dg)
    t0 = L[0]["tris"]
    for k in (1, 2):
        ob = g["lv"].get(k)
        if ob is not None:
            if dets(k):  # явний рівень стоїть у сцені окремо: сам рівень зсуваємо від його центру, деталі — від LOD0
                ob_l = merged_obj([ob], ob.matrix_world.translation.copy(), "IQA_TMP_%s_%db" % (mid, k))
                od = merged_obj(dets(k), anchor, "IQA_TMP_%s_%dd" % (mid, k))
                o = merged_obj([ob_l, od], ob_l.matrix_world.translation * 0, "IQA_TMP_%s_%d" % (mid, k))
                tmp_obs += [ob_l, od, o]
            else:
                o = ob
            L[k] = export_mesh(o, bpy.context.evaluated_depsgraph_get())
        elif t0 >= AUTO_MIN:
            prev = L[k - 1] or L[0]
            if k == 1:
                src, target = o0, max(t0 * 0.45, 1500)
            else:
                src = merged_obj([base0], anchor, "IQA_TMP_%s_2s" % mid)
                tmp_obs.append(src)
                target = max(tris_of(src) * 0.2, 600)
            if target < prev["tris"] * 0.8:
                o = decimated(src, target, "IQA_TMP_%s_%d" % (mid, k))
                tmp_obs.append(o)
                L[k] = export_mesh(o, bpy.context.evaluated_depsgraph_get())
    dg = bpy.context.evaluated_depsgraph_get()
    col = col_boxes(g["col"], anchor, dg) if g["col"] else None
    for o in tmp_obs:
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if me.users == 0:
            bpy.data.meshes.remove(me)
    split = t0 >= HQ_MIN and L[1] is not None
    top = 1 if split else 0
    e = dict(L[top])
    if top:
        e["lv"] = 1
        hq[mid] = geo_only(L[0])
    lod = {str(k): geo_only(L[k]) for k in (1, 2) if k > top and L[k] is not None}
    if lod:
        e["lod"] = lod
    if col:
        e["col"] = col
    models[mid] = e
    print("IQA %-22s LOD %s tris%s%s box %s" % (mid, "/".join(str(x["tris"]) if x else "-" for x in L),
          "  HQ-окремо" if split else "", "  col %d" % len(col) if col else "", L[0]["box"]))

out = {"tex": TEXS, "texS": TEXS_S, "m": models}
if hq:
    out["hq"] = {"tex": {k: v for k, v in TEXS_H.items()}, "m": hq}
with open(OUT, "w") as f:
    json.dump(out, f, separators=(",", ":"))
print("IQA bundle %s: %d models (%d HQ), %d textures, %d KB" % (OUT, len(models), len(hq), len(TEXS), os.path.getsize(OUT) // 1024))
