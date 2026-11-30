# ============================================================================
#  ІнфоКвест · iqkit — спільний каркас процедурних наборів бібліотеки моделей
#  (classroom_props.py, yard_props.py, flora_props.py, track_props.py, bridges_props.py)
#  Набір описує лише свої кольори, малюнки атласу й моделі, решту робить каркас:
#    setup()    — атлас 1024 px: ряд плашок кольору + тайли з малюнком;
#    box / cyl / sphere / emit — частини моделі з розгорткою в атлас;
#    build()    — меші SM_<Набір>_<Імʼя>_LOD0/1/2, один матеріал MAT_<Набір>_Atlas, таблиця перевірки;
#    preview()  — рендер рядів LOD і сценки в assets/library/<набір>/ (лише з аргументом --preview).
#  Осі: Z вгору, «лице» дивиться на −Y, опорна точка — центр основи (Z = 0).
#  Експорт у гру: tools/iqa_export.py (бере меші SM_…, розташування обʼєкта ігнорує).
# ============================================================================
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector, Matrix

TEX = 1024
SEG = (2, 1, 0)                      # сегменти скосу для LOD0 / 1 / 2
SIDES = (16, 10, 6)                  # грані циліндра
SPH = ((14, 8), (10, 6), (6, 4))     # сегменти сфери
LOD = 0
SET, SW, SWX, SWY, TILES, R, A, E, MODEL, OBJ = None, {}, {}, {}, {}, None, None, None, None, {}
c3 = lambda c: np.array(c, np.float32)
RX = lambda deg: Matrix.Rotation(math.radians(deg), 4, 'X')
RY = lambda deg: Matrix.Rotation(math.radians(deg), 4, 'Y')
RZ = lambda deg: Matrix.Rotation(math.radians(deg), 4, 'Z')
T3 = lambda x, y, z: Matrix.Translation((x, y, z))


# ----------------------------- АТЛАС ----------------------------------------
def setup(name, swatches, tiles, seed):
    """swatches: {назва: (r, g, b)} — плашки 64 px, до 16 у ряду, щонайбільше два ряди; tiles: {назва: (x, y, w, h)} у px, y від верху, нижче плашок."""
    global SET, SW, SWX, SWY, TILES, R, A, E, OBJ
    rows = (len(swatches) + 15) // 16
    assert rows <= 2 and all(t[1] >= 64 * rows for t in tiles.values())
    SET, SW, TILES, OBJ = name, swatches, tiles, {}
    SWX = {k: (i % 16) * 64 for i, k in enumerate(SW)}
    SWY = {k: (i // 16) * 64 for i, k in enumerate(SW)}
    R = np.random.default_rng(seed)
    A = np.full((TEX, TEX, 3), 0.5, np.float32)
    E = np.zeros((TEX, TEX, 3), np.float32)
    for k, col in SW.items():                                    # плашки: світлий верх -> темний низ («запечена» тінь)
        T = np.ones((64, 64, 3), np.float32) * c3(col) * np.linspace(1.12, 0.78, 64, dtype=np.float32)[:, None, None]
        A[SWY[k]:SWY[k] + 64, SWX[k]:SWX[k] + 64] = np.clip(T * (0.97 + 0.06 * noise(64, 64, 8)), 0, 1)


def noise(h, w, cell):
    """Плавний шум 0..1, замкнений по горизонталі."""
    gh, gw = h // cell + 2, max(2, w // cell)
    g = R.random((gh, gw)).astype(np.float32)
    yy, xx = np.arange(h) / cell, np.arange(w) * gw / w
    y0, x0 = yy.astype(int), xx.astype(int)
    fy, fx = (yy - y0)[:, None], (xx - x0)[None, :]
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    x1, x0 = (x0 + 1) % gw, x0 % gw
    a = g[y0][:, x0] * (1 - fx) + g[y0][:, x1] * fx
    b = g[y0 + 1][:, x0] * (1 - fx) + g[y0 + 1][:, x1] * fx
    return (a * (1 - fy) + b * fy)[..., None]


def canvas(name, col, n=0.06, cell=16):
    x, y, w, h = TILES[name]
    return np.ones((h, w, 3), np.float32) * c3(col) * (1 - n / 2 + n * noise(h, w, cell))


def put(name, T, glow=0.0, glow_img=None):
    """Покласти малюнок у тайл; glow — частка світіння всього тайла, glow_img — окрема карта світіння."""
    x, y, w, h = TILES[name]
    A[y:y + h, x:x + w] = np.clip(T, 0, 1)
    if glow or glow_img is not None:
        E[y:y + h, x:x + w] = np.clip(T * glow if glow_img is None else glow_img, 0, 1)


def glow_swatch(kind, k=1.0):
    """Плашка кольору, що світиться (ліхтарі, вогники)."""
    E[SWY[kind]:SWY[kind] + 64, SWX[kind]:SWX[kind] + 64] = A[SWY[kind]:SWY[kind] + 64, SWX[kind]:SWX[kind] + 64] * k


def tube(p0, p1, rad, kind, sides=None):
    """Циліндр між двома точками — труби, поручні, канати."""
    p0, p1 = Vector(p0), Vector(p1)
    v = p1 - p0
    cyl(rad, rad, v.length, (p0 + p1) / 2, kind, v.to_track_quat('Z', 'Y').to_matrix().to_4x4(), sides=sides or (8, 6, 4))


def grid(T):
    g = np.mgrid[0:T.shape[0], 0:T.shape[1]].astype(np.float32)
    return g[0], g[1]


def rect(T, x0, y0, x1, y1, col):
    T[int(y0):int(y1), int(x0):int(x1)] = c3(col)


def circ(T, cx, cy, rad, col):
    Y, X = grid(T)
    T[np.hypot(X - cx, Y - cy) < rad] = c3(col)


def line(T, x0, y0, x1, y1, t, col):
    Y, X = grid(T)
    dx, dy = x1 - x0, y1 - y0
    k = np.clip(((X - x0) * dx + (Y - y0) * dy) / max(dx * dx + dy * dy, 1e-6), 0, 1)
    T[np.hypot(X - x0 - k * dx, Y - y0 - k * dy) < t] = c3(col)


def shade(T, top=1.08, bottom=0.86):
    """Вертикальний градієнт: світліше вгорі."""
    return T * np.linspace(top, bottom, T.shape[0], dtype=np.float32)[:, None, None]


def _image(name, arr):
    img = bpy.data.images.new(name, TEX, TEX, alpha=False)
    rgba = np.ones((TEX, TEX, 4), np.float32)
    rgba[..., :3] = arr[::-1]                                   # у Blender початок координат — знизу зліва
    img.pixels.foreach_set(rgba.ravel())
    img.pack()
    return img


def _material():
    mat = bpy.data.materials.new("MAT_%s_Atlas" % SET)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    maps = [(_image("T_%s_BC" % SET, A), "Base Color")] + ([(_image("T_%s_E" % SET, E), "Emission Color")] if E.max() > 0 else [])
    for img, inp in maps:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = img
        nt.links.new(t.outputs["Color"], bsdf.inputs[inp])
    bsdf.inputs["Emission Strength"].default_value = 1.8 if len(maps) > 1 else 0.0          # без карти світіння модель не світиться
    bsdf.inputs["Roughness"].default_value = 0.8
    return mat


# ----------------------------- ГЕОМЕТРІЯ ------------------------------------
def emit(bm, kind, tile=None, d=(0, -1, 0), mapped=False):
    """Розгортка частини й додавання до моделі. kind — плашка кольору; tile — малюнок на гранях, що дивляться в бік d."""
    uv = bm.loops.layers.uv.verify()
    bm.normal_update()
    if not mapped:
        co = [v.co for v in bm.verts]
        lo = Vector([min(c[i] for c in co) for i in range(3)])
        sz = Vector([max(max(c[i] for c in co) - lo[i], 1e-6) for i in range(3)])
        front = {}                                              # грань -> (rt, up, r0, r1, u0, u1)
        for dd in ([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)] if d == "sides" else [d]) if tile else []:
            dd = Vector(dd).normalized()                        # d="sides" — малюнок на всіх чотирьох бічних гранях
            up = Vector((0, 1, 0)) if abs(dd.z) > 0.9 else Vector((0, 0, 1))
            rt = Vector((1, 0, 0)) if abs(dd.z) > 0.9 else up.cross(dd)
            fs = [f for f in bm.faces if f.normal.dot(dd) > (0.72 if d == "sides" else 0.7)]
            if fs:
                pr = [(l.vert.co.dot(rt), l.vert.co.dot(up)) for f in fs for l in f.loops]
                q = (rt, up, min(p[0] for p in pr), max(p[0] for p in pr), min(p[1] for p in pr), max(p[1] for p in pr))
                front.update((f, q) for f in fs)
        if front:
            x, y, w, h = TILES[tile]
        for f in bm.faces:
            for l in f.loops:
                c = l.vert.co
                if f in front:
                    rt, up, r0, r1, u0, u1 = front[f]
                    px = x + 1 + (w - 2) * (c.dot(rt) - r0) / max(r1 - r0, 1e-6)
                    py = y + 1 + (h - 2) * (1 - (c.dot(up) - u0) / max(u1 - u0, 1e-6))
                else:                                           # плашка: висота точки -> світліше вгорі, темніше внизу
                    t = 1.0 if f.normal.z > 0.7 else 0.0 if f.normal.z < -0.7 else (c.z - lo.z) / sz.z
                    px = SWX[kind] + 8 + 48 * (c.x - lo.x) / sz.x
                    py = SWY[kind] + 58 - 52 * t
                l[uv].uv = (px / TEX, 1 - py / TEX)
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new("tmp")
    bm.to_mesh(me)
    bm.free()
    MODEL.from_mesh(me)
    bpy.data.meshes.remove(me)


def box(size, loc, kind, bevel=0.012, tile=None, d=(0, -1, 0), rot=None, taper=None):
    """Коробка зі скосами; taper=(kx, ky) звужує верх (стовпчики, клумби, дахи)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if taper:
        for v in bm.verts:
            if v.co.z > 0:
                v.co.x *= taper[0]; v.co.y *= taper[1]
    if bevel and SEG[LOD]:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, min(size) * 0.4), segments=SEG[LOD], affect='EDGES', profile=0.5, clamp_overlap=True)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(loc) @ (rot or Matrix()), verts=bm.verts)
    emit(bm, kind, tile, d)


def cyl(r0, r1, h, loc, kind, rot=None, tile=None, d=(0, 0, 1), sides=None, wrap=None):
    """Циліндр або зрізаний конус: r0 — низ, r1 — верх, loc — центр. wrap — тайл, обгорнутий довкола (кора)."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=(sides or SIDES)[LOD], radius1=r0, radius2=r1, depth=h)
    if wrap:
        uv = bm.loops.layers.uv.verify()
        bm.normal_update()
        x, y, w, hh = TILES[wrap]
        for f in bm.faces:
            cap = abs(f.normal.z) > 0.9
            ang = [math.atan2(l.vert.co.y, l.vert.co.x) for l in f.loops]
            seam = max(ang) - min(ang) > math.pi                # грань на шві: відʼємні кути -> правий край тайла
            for l, a in zip(f.loops, ang):
                if cap:
                    px, py = SWX[kind] + 32, SWY[kind] + (6 if f.normal.z > 0 else 58)
                else:
                    u = 1.0 if seam and a < 0 else (a + math.pi) / (2 * math.pi)
                    px, py = x + 1 + (w - 2) * u, y + 1 + (hh - 2) * (0.5 - l.vert.co.z / h)
                l[uv].uv = (px / TEX, 1 - py / TEX)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(loc) @ (rot or Matrix()), verts=bm.verts)
    emit(bm, kind, tile, d, mapped=bool(wrap))


def sphere(rad, loc, kind, scale=(1, 1, 1), rot=None, tile=None, seg=None, planar=None):
    """Сфера / еліпсоїд; tile — розгортка сфери в прямокутник тайла (глобус, мʼяч); planar — тайл згори (шапка гриба)."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    u, v = (seg or SPH)[LOD]
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=rad, calc_uvs=True)
    if tile:
        x, y, w, h = TILES[tile]
        for f in bm.faces:
            for l in f.loops:
                a, b = l[uv].uv
                l[uv].uv = ((x + 1 + (w - 2) * a) / TEX, 1 - (y + 1 + (h - 2) * (1 - b)) / TEX)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(loc) @ (rot or Matrix()) @ Matrix.Diagonal((*scale, 1)), verts=bm.verts)
    emit(bm, kind, planar, (0, 0, 1), mapped=bool(tile))


def dome(rad, loc, kind, scale=(1, 1, 1), rot=None, tile=None, seg=None):
    """Півсфера з пласким дном на Z = 0 (іглу, бані, кучугури); tile — розгортка сфери в тайл."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    u, v = (seg or SPH)[LOD]
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v * 2 - 2, radius=rad, calc_uvs=True)
    for vert in bm.verts:
        vert.co.z = max(vert.co.z, 0.0)
    if tile:
        x, y, w, h = TILES[tile]
        for f in bm.faces:
            for l in f.loops:
                a, b = l[uv].uv
                l[uv].uv = ((x + 1 + (w - 2) * a) / TEX, 1 - (y + 1 + (h - 2) * (1 - max(0.0, b * 2 - 1))) / TEX)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(loc) @ (rot or Matrix()) @ Matrix.Diagonal((*scale, 1)), verts=bm.verts)
    emit(bm, kind, mapped=bool(tile))


def blob(rad, loc, kind, scale=(1, 1, 1), rot=None, jitter=0.12, sub=None):
    """Мʼяка «хмарка» з ікосфери з нерівностями — крони, кущі, каміння. Форма залежить лише від SEED."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=(sub or (2, 2, 1))[LOD], radius=rad)
    for v in bm.verts:                                          # зсув за напрямком вершини: однаковий на всіх LOD
        n = v.co.normalized()
        v.co *= 1 + jitter * math.sin(n.x * 7.1 + n.y * 5.3 + n.z * 3.7 + rad * 40)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(loc) @ (rot or Matrix()) @ Matrix.Diagonal((*scale, 1)), verts=bm.verts)
    emit(bm, kind)


def plane(w, h, M, kind, tile=None, d=(0, -1, 0)):
    """Прямокутник w × h у площині XZ (лицем на −Y), далі матриця M."""
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    bmesh.ops.transform(bm, matrix=M @ RX(90) @ Matrix.Diagonal((w, h, 1, 1)), verts=bm.verts)
    emit(bm, kind, tile, d)


def shift(v):
    """Зсунути всю зібрану модель — для частин тіла: геометрія будується на місці, потім шарнір переноситься в (0, 0, 0)."""
    bmesh.ops.translate(MODEL, vec=v, verts=MODEL.verts)


# ----------------------------- ЗБИРАННЯ -------------------------------------
def build(models):
    """models: [(імʼя, функція, кількість LOD)] -> {повне імʼя: (обʼєкт, трикутники)}."""
    global MODEL, LOD
    col = bpy.data.collections.new("COL_" + SET)
    bpy.context.scene.collection.children.link(col)
    mat = _material()
    x, row = 0.0, 0
    print("name | tris | W(x) | D(y) | H(z) | minZ | відкриті ребра")
    for name, fn, nl in models:
        for LOD in range(nl):
            MODEL = bmesh.new()
            fn()
            MODEL.normal_update()
            co = [v.co for v in MODEL.verts]
            lo, hi = [min(c[i] for c in co) for i in range(3)], [max(c[i] for c in co) for i in range(3)]
            full = "SM_%s_%s%s" % (SET, name, "_LOD%d" % LOD if nl > 1 else "")
            tris = sum(len(f.verts) - 2 for f in MODEL.faces)
            print(" | ".join(map(str, [full, tris] + [round(hi[i] - lo[i], 2) for i in range(3)] + [round(lo[2], 3), sum(e.is_boundary for e in MODEL.edges)])))
            me = bpy.data.meshes.new(full)
            MODEL.to_mesh(me)
            MODEL.free()
            me.materials.append(mat)
            me.set_sharp_from_angle(angle=math.radians(65))     # скоси й циліндри згладжені, прямі кути — гострі
            ob = bpy.data.objects.new(full, me)
            col.objects.link(ob)
            wn = ob.modifiers.new("WN", "WEIGHTED_NORMAL")      # великі грані лишаються пласкими попри згладжені скоси
            wn.keep_sharp = True
            is_col = name.endswith("_COL")                       # колізії мають стояти ТАМ САМО, де модель: експортер рахує їх від її LOD0
            if is_col:
                base = OBJ.get("SM_%s_%s_LOD0" % (SET, name[:-4])) or OBJ.get("SM_%s_%s" % (SET, name[:-4]))
                assert base, "немає моделі для " + full
                ob.location = base[0].location
                OBJ[full] = (ob, tris)
                continue
            if LOD == 0:
                half = max(hi[0], -lo[0]) + 0.4
                if x + half > 17:
                    x, row = 0.0, row + 1
                x += half
            ob.location = (x, LOD * 4.0 - row * 14.0, 0)        # ряд моделей; за кожною — її LOD1 і LOD2
            OBJ[full] = (ob, tris)
        if not name.endswith("_COL"):
            x += half
    bpy.context.view_layer.update()                            # інакше експортер бачить matrix_world першої моделі ще нульовою й зсуває її колізії
    return OBJ


# ----------------------------- ПРЕВʼЮ (лише з --preview) ---------------------
def preview(scene_fn, src_file, lods=True):
    """Рендер preview_lods.jpg (ряди LOD0/1/2) і preview_scene.jpg (сценка з LOD0, її складає scene_fn(put, slab, flat))."""
    if "--preview" not in sys.argv:
        return
    S = bpy.context.scene
    out_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(src_file)))), "assets", "library", SET.lower())
    os.makedirs(out_dir, exist_ok=True)
    mine = set(o for o, _ in OBJ.values())
    for o in list(S.objects):                                   # стандартні куб, лампа й камера Blender
        if o not in mine:
            bpy.data.objects.remove(o, do_unlink=True)

    def flat(name, col, rough=0.9):
        m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*col, 1)
        b.inputs["Roughness"].default_value = rough
        return m

    def slab(name, size, loc, mat, rz=0.0):
        bpy.ops.mesh.primitive_cube_add(location=loc)
        o = bpy.context.object
        o.name, o.scale, o.rotation_euler = name, (size[0] / 2, size[1] / 2, size[2] / 2), (0, 0, math.radians(rz))
        o.data.materials.append(mat)
        return o

    def put(name, loc, rz=0.0, scale=1.0):
        o = OBJ["SM_%s_%s" % (SET, name)][0].copy()
        o.name, o.hide_render, o.location, o.rotation_euler, o.scale = "PV_" + name, False, loc, (0, 0, math.radians(rz)), (scale,) * 3
        S.collection.objects.link(o)
        return o

    def shot(file, loc, target, lens, res, ortho=None, engine="BLENDER_EEVEE_NEXT"):
        S.render.engine = engine
        cam = bpy.data.objects.new("PV_Cam", bpy.data.cameras.new("PV_Cam"))
        S.collection.objects.link(cam)
        cam.location = loc
        cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens, cam.data.clip_end = lens, 800
        if ortho:
            cam.data.type, cam.data.ortho_scale = "ORTHO", ortho
        S.camera = cam
        S.render.resolution_x, S.render.resolution_y = res
        S.render.filepath = os.path.join(out_dir, file)
        bpy.ops.render.render(write_still=True)
        print("PREVIEW", S.render.filepath)

    S.cycles.samples = 32
    S.view_settings.view_transform = "Standard"
    S.render.image_settings.file_format, S.render.image_settings.quality = "JPEG", 88
    W = bpy.data.worlds.new("PV_World")
    W.use_nodes = True
    W.node_tree.nodes["Background"].inputs[0].default_value = (0.78, 0.88, 1.0, 1)
    W.node_tree.nodes["Background"].inputs[1].default_value = 0.8
    S.world = W
    sun = bpy.data.objects.new("PV_Sun", bpy.data.lights.new("PV_Sun", "SUN"))
    S.collection.objects.link(sun)
    sun.data.energy, sun.data.color, sun.data.angle = 2.4, (1.0, 0.95, 0.85), math.radians(6)
    sun.rotation_euler = (math.radians(50), 0, math.radians(-30))

    # 1) ряди: спереду LOD0, за ним LOD1 і LOD2
    xs, ys = [o.location.x for o in mine], [o.location.y for o in mine]
    cx, cy, wd, dp = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, max(xs) - min(xs) + 5, max(ys) - min(ys) + 6
    floor = slab("PV_Floor", (wd + 6, dp + 10, 0.1), (cx, cy, -0.05), flat("PV_FloorMat", (0.80, 0.83, 0.88)))
    hgt = dp * 0.66 + 3
    if lods:                                                    # наборам без рівнів деталізації аркуш не потрібен
        shot("preview_lods.jpg", (cx, cy - 60, 52), (cx, cy, 1.0), 50, (2000, int(2000 * hgt / wd)), ortho=max(wd, hgt))    # технічний аркуш — швидкий EEVEE

    # 2) сценка з LOD0
    for o in mine:
        o.hide_render = True
    floor.hide_render = True
    loc, target, lens = scene_fn(put, slab, flat)
    shot("preview_scene.jpg", loc, target, lens, (1920, 1080), engine="BLENDER_EEVEE_NEXT" if os.environ.get("IQ_FAST") else "CYCLES")   # IQ_FAST=1 — чернетка
