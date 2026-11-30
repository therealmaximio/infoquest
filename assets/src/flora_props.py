# ============================================================================
#  ІнфоКвест · набір Flora — дерева, кущі й квіти центрального острова
#  21 модель, кожна у трьох рівнях деталізації (SM_Flora_<Імʼя>_LOD0/1/2):
#    Birch_Spring / _Summer / _Autumn / _Winter   — береза (біла кора)
#    Oak_Spring / _Summer / _Autumn / _Winter     — дуб (широка крона)
#    Chestnut_Spring / _Summer / _Autumn / _Winter — каштан (навесні «свічки»)
#    Bush_A (з ягодами), Bush_B (квітучий), Hedge (секція живоплоту 2 м),
#    Flowers_A (ромашки), Flowers_B (тюльпани), TallGrass, Stump, Log, Mushrooms
#  Blender 4.5 LTS:  blender -b --factory-startup -P assets/src/flora_props.py [-- --preview]
#  Один матеріал MAT_Flora_Atlas, атлас 1024 px T_Flora_BC, світіння немає.
#  Пори року одного дерева мають спільний стовбур і гілки — у грі їх можна міняти на місці.
#  Листя й квіти — суцільна геометрія, прозорості немає. Опорна точка — центр основи (Z = 0).
#  Спільний каркас — assets/src/iqkit.py, має лежати поруч.
# ============================================================================
import bpy, math, os, sys
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iqkit as K
from iqkit import noise, canvas, put, grid, rect, circ, line, shade, c3, box, cyl, sphere, blob, tube, RX, RY, RZ, T3

SW = {"TRUNK": (0.52, 0.34, 0.22), "BIRCH": (0.94, 0.94, 0.91), "LEAF": (0.45, 0.80, 0.28), "GREEN": (0.24, 0.62, 0.22),
      "LIME": (0.68, 0.90, 0.40), "PINK": (0.99, 0.68, 0.82), "WHITE": (0.97, 0.98, 1.0), "YELLOW": (0.99, 0.80, 0.16),
      "ORANGE": (0.96, 0.52, 0.14), "RED": (0.88, 0.24, 0.16), "GRASS": (0.52, 0.82, 0.32), "SOIL": (0.42, 0.30, 0.20),
      "STONE": (0.72, 0.72, 0.72), "BROWN": (0.74, 0.46, 0.20), "CREAM": (0.96, 0.90, 0.76), "PURPLE": (0.64, 0.42, 0.88)}
TILES = {"BARK": (0, 64, 128, 128), "BARK_BIRCH": (128, 64, 128, 128), "RINGS": (256, 64, 128, 128),
         "HEDGE": (384, 64, 256, 128), "DOTS": (640, 64, 128, 128)}


def paint_atlas():
    R = K.R
    T = canvas("BARK", SW["TRUNK"], 0.10, 6)                     # кора: вертикальні борозни
    for _ in range(26):
        x, y0, ln = int(R.integers(0, 128)), int(R.integers(0, 110)), int(R.integers(14, 50))
        T[y0:y0 + ln, x:x + 2] *= 0.72
        T[y0:y0 + ln, (x + 2) % 128:(x + 3) % 128 or None] *= 1.12
    put("BARK", shade(T, 1.06, 0.84))

    T = canvas("BARK_BIRCH", SW["BIRCH"], 0.04)                  # кора берези: темні риски
    for _ in range(22):
        x, y, w = int(R.integers(0, 110)), int(R.integers(4, 122)), int(R.integers(8, 26))
        rect(T, x, y, x + w, y + int(R.integers(2, 5)), (0.22, 0.22, 0.24))
    put("BARK_BIRCH", shade(T, 1.04, 0.86))

    T = canvas("RINGS", (0.90, 0.74, 0.50), 0.05)                # річні кільця на зрізі
    Y, X = grid(T)
    d = np.hypot(X - 63.5, Y - 63.5)
    T[(d % 11) < 1.6] *= 0.80
    T[d > 56] = c3(SW["TRUNK"]) * 0.9
    put("RINGS", T)

    T = canvas("HEDGE", SW["GREEN"], 0.18, 10)                   # живопліт: листочки
    Y, X = grid(T)
    for _ in range(140):
        cx, cy, a = float(R.uniform(0, 256)), float(R.uniform(0, 128)), float(R.uniform(0, 3.14))
        m = (((X - cx) * math.cos(a) + (Y - cy) * math.sin(a)) / 7) ** 2 + ((-(X - cx) * math.sin(a) + (Y - cy) * math.cos(a)) / 3.5) ** 2 < 1
        T[m] = c3((SW["LEAF"], SW["LIME"], SW["GREEN"])[int(R.integers(3))]) * float(R.uniform(0.9, 1.1))
    put("HEDGE", shade(T, 1.12, 0.78))

    T = canvas("DOTS", SW["RED"], 0.04)                          # шапка мухомора згори
    for i in range(11):
        r_, a = 54 * math.sqrt((i + 0.5) / 11), i * 2.39996
        circ(T, 64 + r_ * math.cos(a), 64 + r_ * math.sin(a), 7 if i % 2 else 9, SW["WHITE"])
    put("DOTS", T)


# ----------------------------- ДЕРЕВА ---------------------------------------
#  вид: висота й радіус стовбура, плашка й тайл кори, гілки (азимут°, підйом°, довжина, частка висоти), радіус і форма крони, кольори осені
TREES = {
    "Birch": dict(h=2.3, r=0.17, kind="BIRCH", bark="BARK_BIRCH", cr=0.62, cs=(1.0, 1.0, 1.2), autumn=("YELLOW", "LIME"),
                  br=[(20, 55, 0.95, 0.60), (140, 50, 0.90, 0.70), (260, 58, 0.95, 0.80), (80, 72, 0.80, 0.92)]),
    "Oak": dict(h=1.5, r=0.32, kind="TRUNK", bark="BARK", cr=0.78, cs=(1.15, 1.15, 0.85), autumn=("ORANGE", "BROWN"),
                br=[(30, 32, 1.10, 0.75), (150, 28, 1.15, 0.80), (270, 35, 1.10, 0.86), (210, 60, 0.90, 0.96), (90, 55, 0.90, 0.96)]),
    "Chestnut": dict(h=1.7, r=0.24, kind="TRUNK", bark="BARK", cr=0.74, cs=(1.0, 1.0, 1.0), autumn=("RED", "ORANGE"),
                     br=[(0, 45, 0.90, 0.70), (120, 45, 0.90, 0.76), (240, 45, 0.90, 0.82), (60, 72, 0.70, 0.95)]),
}
BLOOM = [Vector(v).normalized() for v in ((0.6, 0, 0.8), (-0.5, 0.5, 0.7), (0, -0.8, 0.6), (0.7, 0.6, 0.3), (-0.7, -0.5, 0.5))]


def build_tree(species, season):
    def f():
        t, L = TREES[species], K.LOD
        ground = "WHITE" if season == "Winter" else "GRASS"
        cyl(0.80, 0.62, 0.10, (0, 0, 0.05), ground, sides=(12, 8, 6))                       # клаптик землі під деревом
        cyl(t["r"] * 1.25, t["r"] * 0.6, t["h"], (0, 0, t["h"] / 2 + 0.04), t["kind"], wrap=t["bark"], sides=(10, 8, 5))
        tips = [Vector((0, 0, t["h"] + t["cr"] * 0.45))]
        for az, el, ln, fr in t["br"]:
            a, e = math.radians(az), math.radians(el)
            p0 = Vector((0, 0, t["h"] * fr))
            p1 = p0 + Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * ln
            tube(p0, p1, t["r"] * 0.34, t["kind"], sides=(6, 5, 4))
            tips.append(p1)
        for i, p in enumerate(tips):
            rad = t["cr"] * (1.0 if i == 0 else 0.86)
            if season == "Winter":                                                          # голі гілки зі снігом
                blob(rad * 0.55, p + Vector((0, 0, 0.02)), "WHITE", (1.1, 1.1, 0.34), sub=(2, 1, 1))
                continue
            kind = {"Summer": ("LEAF", "GREEN"), "Autumn": t["autumn"], "Spring": ("LIME", "PINK" if L == 2 and species != "Chestnut" else "LEAF")}[season][i % 2]
            blob(rad, p, kind, t["cs"], jitter=0.06, sub=(2, 1, 1))
            if season == "Spring":
                for d in BLOOM[:(5, 3, 0)[L]]:
                    q = p + Vector((d.x * t["cs"][0], d.y * t["cs"][1], d.z * t["cs"][2])) * rad * 0.97
                    if species == "Chestnut":                                               # «свічки» каштана
                        cyl(0.07, 0.01, 0.26, q + Vector((0, 0, 0.1)), "WHITE", sides=(6, 5, 4))
                    else:
                        sphere(0.10, q, ("PINK", "WHITE")[species == "Oak"], seg=((6, 4), (5, 3), (5, 3)))
            if season == "Autumn" and L == 0 and i % 2:
                sphere(0.07, (p.x * 0.5, p.y * 0.5, 0.11), t["autumn"][1], (1, 1, 0.3), seg=((6, 4), (5, 3), (5, 3)))   # опале листя
    return f


# ----------------------------- КУЩІ Й ДРІБНИЦІ -------------------------------
def build_bush_a():                                             # кущ із ягодами 1,4 × 0,9
    for i, (x, y, z, r_) in enumerate(((-0.35, 0, 0.40, 0.42), (0.3, 0.1, 0.46, 0.46), (0, -0.2, 0.36, 0.36))):
        blob(r_, (x, y, z), ("LEAF", "GREEN", "LEAF")[i], (1.1, 1, 0.85), sub=(2, 1, 1))
    if K.LOD < 2:
        for i in range(7):
            a = i * 2.39996
            sphere(0.09, (0.5 * math.cos(a), 0.42 * math.sin(a) - 0.05, 0.46 + 0.18 * math.sin(i * 1.7)), "RED", seg=((6, 4), (5, 3), (5, 3)))


def build_bush_b():                                             # квітучий кущ 1,5 × 1,1
    pts = ((-0.4, 0.05, 0.50, 0.44), (0.35, 0, 0.57, 0.5), (0, 0.28, 0.66, 0.42), (0.05, -0.3, 0.44, 0.38))
    for i, (x, y, z, r_) in enumerate(pts):
        blob(r_, (x, y, z), ("LIME", "PINK")[i % 2] if K.LOD == 2 else "LIME", sub=(2, 1, 1))
        for d in BLOOM[:(4, 2, 0)[K.LOD]]:
            sphere(0.085, Vector((x, y, z)) + d * r_ * 0.98, ("PINK", "WHITE")[i % 2], seg=((6, 4), (5, 3), (5, 3)))


def build_hedge():                                              # секція живоплоту 2,0 × 0,7 × 1,0; стикується по X
    box((2.0, 0.7, 1.0), (0, 0, 0.5), "GREEN", 0.12, "HEDGE", "sides")
    if K.LOD == 0:
        for x in (-0.6, 0.05, 0.65):
            blob(0.3, (x, 0, 0.95), "LEAF", (1.3, 0.9, 0.4), sub=(1, 1, 1))


def blades(n, rad, h, kinds):
    """Травинки-клинці довкола центру."""
    for i in range(n):
        a = i * 360 / n + 20
        box((0.07, 0.02, h * (0.8 + 0.3 * (i % 3) / 2)), (0, 0, 0), kinds[i % len(kinds)], 0, taper=(0.1, 1),
            rot=RZ(a) @ T3(rad, 0, 0.04) @ RY(22) @ T3(0, 0, h * 0.5))


def build_flowers_a():                                          # ромашки на траві Ø 0,8
    blades((8, 6, 4)[K.LOD], 0.2, 0.32, ("GRASS", "LEAF"))
    for i in range((6, 5, 3)[K.LOD]):
        a, r_ = i * 2.39996, 0.1 + 0.05 * i
        p = Vector((r_ * math.cos(a), r_ * math.sin(a), 0.3 + 0.04 * (i % 3)))
        tube((p.x, p.y, 0), p, 0.012, "GREEN", sides=(5, 4, 3))
        sphere(0.085, p, ("WHITE", "YELLOW", "PINK")[i % 3], (1, 1, 0.4), seg=((8, 4), (6, 3), (5, 3)))
        if K.LOD < 2:
            sphere(0.035, p + Vector((0, 0, 0.03)), "YELLOW" if i % 3 != 1 else "ORANGE", seg=((6, 4), (5, 3), (5, 3)))


def build_flowers_b():                                          # тюльпани Ø 0,7
    for i in range((6, 5, 3)[K.LOD]):
        a, r_ = i * 2.39996, 0.08 + 0.045 * i
        p = Vector((r_ * math.cos(a), r_ * math.sin(a), 0.36 + 0.05 * (i % 2)))
        tube((p.x, p.y, 0), p, 0.014, "GREEN", sides=(5, 4, 3))
        sphere(0.07, p + Vector((0, 0, 0.05)), ("RED", "YELLOW", "PURPLE")[i % 3], (0.85, 0.85, 1.35), seg=((8, 5), (6, 4), (5, 3)))
        if K.LOD < 2:
            box((0.07, 0.015, 0.26), (0, 0, 0), "LEAF", 0, taper=(0.1, 1), rot=T3(p.x, p.y, 0.02) @ RZ(i * 70) @ RY(28) @ T3(0, 0, 0.14))


def build_grass():                                              # висока трава Ø 0,6
    blades((10, 7, 5)[K.LOD], 0.1, 0.5, ("GRASS", "LEAF", "GREEN"))


def build_stump():                                              # пеньок Ø 0,9 × 0,5
    cyl(0.44, 0.36, 0.46, (0, 0, 0.23), "TRUNK", wrap="BARK", sides=(12, 8, 6))
    cyl(0.33, 0.33, 0.012, (0, 0, 0.464), "CREAM", tile="RINGS", sides=(12, 8, 6))
    if K.LOD < 2:
        for a in (20, 140, 260):
            box((0.42, 0.16, 0.14), (0, 0, 0), "TRUNK", 0.03, taper=(0.4, 0.6), rot=RZ(a) @ T3(0.42, 0, 0.21) @ RY(60))
    if K.LOD == 0:
        cyl(0.02, 0.02, 0.1, (0.3, 0.3, 0.5), "CREAM", sides=(6, 5, 4))
        sphere(0.07, (0.3, 0.3, 0.55), "ORANGE", (1, 1, 0.55), seg=((8, 4), (6, 3), (5, 3)))


def build_log():                                                # колода 1,8 × 0,6
    cyl(0.28, 0.26, 1.8, (0, 0, 0.28), "TRUNK", RY(90), wrap="BARK", sides=(12, 8, 6))
    for sx in (-1, 1):
        cyl(0.22, 0.22, 0.012, (sx * 0.9, 0, 0.28), "CREAM", RY(90), tile="RINGS", d=(sx, 0, 0), sides=(12, 8, 6))
    if K.LOD < 2:
        blob(0.2, (0.3, 0, 0.5), "GREEN", (1.6, 1.0, 0.35), sub=(1, 1, 1))
        tube((-0.4, 0.1, 0.45), (-0.5, 0.25, 0.75), 0.04, "TRUNK", sides=(6, 5, 4))


def build_mushrooms():                                          # три мухомори
    for x, y, s in ((0, 0, 1.0), (0.26, 0.12, 0.65), (-0.2, 0.2, 0.5)):
        cyl(0.05 * s, 0.04 * s, 0.26 * s, (x, y, 0.13 * s), "CREAM", sides=(8, 6, 4))
        sphere(0.17 * s, (x, y, 0.26 * s), "RED", (1, 1, 0.6), seg=((10, 6), (8, 4), (6, 3)), planar="DOTS")


MODELS = [("%s_%s" % (sp, se), build_tree(sp, se), 3) for sp in TREES for se in ("Spring", "Summer", "Autumn", "Winter")] + \
         [("Bush_A", build_bush_a, 3), ("Bush_B", build_bush_b, 3), ("Hedge", build_hedge, 3), ("Flowers_A", build_flowers_a, 3),
          ("Flowers_B", build_flowers_b, 3), ("TallGrass", build_grass, 3), ("Stump", build_stump, 3), ("Log", build_log, 3),
          ("Mushrooms", build_mushrooms, 3)]


def scene(put, slab, flat):                                     # сценка для превʼю: ряди дерев за порами року
    slab("PV_Grass", (34, 30, 0.1), (0, 0, -0.05), flat("PV_GrassMat", (0.40, 0.68, 0.26)))
    for r_, sp in enumerate(TREES):
        for c_, se in enumerate(("Spring", "Summer", "Autumn", "Winter")):
            put("%s_%s_LOD0" % (sp, se), (-7.5 + c_ * 5.0, 7.0 - r_ * 4.6, 0), 25 * (r_ + c_))
    for i in range(3):
        put("Hedge_LOD0", (-7.6 + i * 2.0, -5.0, 0))
    put("Bush_A_LOD0", (-0.4, -4.8, 0)); put("Bush_B_LOD0", (1.6, -4.9, 0)); put("Stump_LOD0", (3.6, -4.6, 0)); put("Log_LOD0", (5.8, -4.7, 0), 20)
    for i, n in enumerate(("Flowers_A", "Flowers_B", "TallGrass", "Mushrooms", "Flowers_A", "Flowers_B", "TallGrass")):
        put(n + "_LOD0", (-3.0 + i * 1.1, -6.3 + 0.3 * (i % 2), 0), i * 50)
    return (3.0, -21.0, 13.0), (0.0, 0.4, 1.0), 36


K.setup("Flora", SW, TILES, seed=79)
paint_atlas()
K.build(MODELS)
K.preview(scene, __file__)
