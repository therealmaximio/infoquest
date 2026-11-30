# ============================================================================
#  ІнфоКвест · набір Zoo — тварини островів (чибі), по дві на біом
#  10 тварин × 7 частин тіла, три рівні деталізації (SM_Zoo_<Тварина>_<Частина>_LOD0/1/2):
#    зимовий:  PolarBear (білий ведмідь), Seal (тюлень)        сакура:   Tanuki (єнотовидний собака), Deer (олень)
#    піщаний:  Meerkat (сурикат), Tortoise (черепаха)          античний: Sheep (вівця), Donkey (віслюк)
#    центр:    Squirrel (білка), Hedgehog (їжак)
#    частини: Body, Head, Tail, LegFL, LegFR, LegBL, LegBR — як у тварин гри (iqa_animals.js)
#  Blender 4.5 LTS:  blender -b --factory-startup -P assets/src/zoo_props.py [-- --preview]
#  Один матеріал MAT_Zoo_Atlas, атлас 1024 px T_Zoo_BC (лише плашки кольору), світіння немає.
#  Опорна точка кожної частини — її шарнір (таблиця PIVOTS друкується під час збирання); морда дивиться на −Y.
#  Тюлень лежить: «лапи» — ласти. Види навмисно інші, ніж у iqa_animals.js, щоб доповнювати, а не дублювати.
#  Спільний каркас — assets/src/iqkit.py, має лежати поруч.
# ============================================================================
import bpy, math, os, sys
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iqkit as K
from iqkit import box, cyl, sphere, blob, dome, tube, RX, RY, RZ, T3

SW = {"WHITE": (0.97, 0.97, 0.95), "GREY": (0.66, 0.68, 0.72), "GREY_D": (0.42, 0.44, 0.50), "BROWN": (0.60, 0.42, 0.26),
      "BROWN_D": (0.34, 0.24, 0.18), "TAN": (0.84, 0.62, 0.38), "SAND": (0.92, 0.78, 0.52), "GREEN": (0.42, 0.66, 0.34),
      "SHELL": (0.56, 0.40, 0.22), "SHELL_L": (0.80, 0.64, 0.34), "WOOL": (0.98, 0.96, 0.90), "DARK": (0.20, 0.18, 0.20),
      "ORANGE": (0.93, 0.50, 0.16), "CREAM": (0.98, 0.92, 0.78), "PINK": (0.98, 0.62, 0.66), "BLACK": (0.10, 0.10, 0.12)}
S_SM = ((8, 5), (6, 4), (5, 3))
S_MD = ((12, 8), (8, 6), (6, 4))
#  L, W, H — довжина, ширина й товщина тулуба; leg — висота лап; lr — їх радіус; hr — радіус голови;
#  hy, hz — винос голови вперед і вгору; body/legc/snoutc — кольори; ears, tail — тип; biome — острів
SPEC = {
    "PolarBear": dict(L=1.7, W=0.95, H=0.9, leg=0.5, lr=0.17, hr=0.38, hy=0.22, hz=0.08, body="WHITE", legc="WHITE", snoutc="CREAM", ears="round", tail="stub", biome="зимовий"),
    "Seal": dict(L=1.5, W=0.7, H=0.6, leg=0.06, lr=0.1, hr=0.3, hy=0.16, hz=0.2, body="GREY", legc="GREY_D", snoutc="WHITE", ears="none", tail="fin", biome="зимовий"),
    "Tanuki": dict(L=0.9, W=0.52, H=0.5, leg=0.22, lr=0.085, hr=0.28, hy=0.12, hz=0.08, body="BROWN", legc="BROWN_D", snoutc="CREAM", ears="round", tail="fluffy", biome="сакура"),
    "Deer": dict(L=1.2, W=0.46, H=0.5, leg=0.75, lr=0.06, hr=0.2, hy=0.18, hz=0.5, body="TAN", legc="TAN", snoutc="CREAM", ears="point", tail="stub", biome="сакура"),
    "Meerkat": dict(L=0.62, W=0.28, H=0.28, leg=0.16, lr=0.045, hr=0.16, hy=0.08, hz=0.1, body="SAND", legc="TAN", snoutc="CREAM", ears="round", tail="long", biome="піщаний"),
    "Tortoise": dict(L=0.9, W=0.72, H=0.22, leg=0.16, lr=0.1, hr=0.16, hy=0.16, hz=0.02, body="GREEN", legc="GREEN", snoutc="GREEN", ears="none", tail="stub", biome="піщаний"),
    "Sheep": dict(L=1.0, W=0.68, H=0.64, leg=0.34, lr=0.065, hr=0.2, hy=0.14, hz=0.1, body="WOOL", legc="DARK", snoutc="DARK", ears="side", tail="stub", biome="античний"),
    "Donkey": dict(L=1.3, W=0.5, H=0.56, leg=0.7, lr=0.07, hr=0.22, hy=0.2, hz=0.36, body="GREY", legc="GREY_D", snoutc="CREAM", ears="long", tail="tuft", biome="античний"),
    "Squirrel": dict(L=0.5, W=0.28, H=0.3, leg=0.12, lr=0.045, hr=0.16, hy=0.07, hz=0.1, body="ORANGE", legc="ORANGE", snoutc="CREAM", ears="point", tail="up", biome="центр"),
    "Hedgehog": dict(L=0.56, W=0.42, H=0.36, leg=0.07, lr=0.05, hr=0.14, hy=0.1, hz=-0.04, body="BROWN_D", legc="CREAM", snoutc="CREAM", ears="round", tail="none", biome="центр"),
}


def pivots(s):
    L, W, H, g = s["L"], s["W"], s["H"], s["leg"]
    return {"Body": (0, 0, 0), "Head": (0, -L * 0.4, g + H * 0.62), "Tail": (0, L * 0.46, g + H * 0.55),
            "LegFL": (W * 0.3, -L * 0.28, g), "LegFR": (-W * 0.3, -L * 0.28, g), "LegBL": (W * 0.3, L * 0.28, g), "LegBR": (-W * 0.3, L * 0.28, g)}


def body(n, s):
    L, W, H, g, c = s["L"], s["W"], s["H"], s["leg"], s["body"]
    cz = g + H / 2
    sphere(1.0, (0, 0, cz), c, (W / 2, L / 2, H / 2), seg=S_MD)
    if n == "Tortoise":                                         # панцир із пластинами
        sphere(1.0, (0, 0.02, g + H * 0.6 + 0.07), "SHELL", (W * 0.56, L * 0.5, 0.3), seg=S_MD)
        for i in range((7, 5, 0)[K.LOD]):
            a = i * 2 * math.pi / 6
            r_ = 0 if i == 6 else 0.22
            sphere(0.12, (r_ * math.cos(a), 0.02 + r_ * math.sin(a) * 1.2, g + H * 0.6 + (0.3 if i == 6 else 0.22)), "SHELL_L", (1, 1, 0.35), seg=S_SM)
    elif n == "Sheep":                                          # кучері
        for i in range((9, 6, 0)[K.LOD]):
            a = i * 2.39996
            sphere(0.2, (W * 0.34 * math.cos(a), L * 0.3 * math.sin(a), cz + H * 0.28 * math.sin(i * 1.3 + 1)), "WOOL", seg=S_SM)
    elif n == "Hedgehog":                                       # голки
        for i in range((16, 9, 0)[K.LOD]):
            a, t = i * 2.39996, 0.25 + 0.7 * ((i * 0.618) % 1)
            d = Vector((math.cos(a) * math.sin(t * 1.4), 0.25 + math.sin(a) * math.sin(t * 1.4) * 0.9, math.cos(t * 1.4))).normalized()
            p = Vector((d.x * W / 2, d.y * L / 2, cz + d.z * H / 2))
            cyl(0.045, 0.004, 0.14, (0, 0, 0), "BROWN", T3(*p) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ T3(0, 0, 0.05), sides=(5, 4, 3))
        sphere(1.0, (0, -L * 0.1, g + H * 0.34), "CREAM", (W * 0.42, L * 0.36, H * 0.3), seg=S_SM)
    elif n in ("Tanuki", "Squirrel", "Meerkat", "PolarBear", "Donkey", "Deer", "Seal") and K.LOD < 2:
        sphere(1.0, (0, -L * 0.04, g + H * 0.3), "CREAM" if n != "Seal" else "WHITE", (W * 0.36, L * 0.36, H * 0.3), seg=S_SM)   # світле черевце
    if n == "Deer" and K.LOD == 0:
        for i in range(6):
            sphere(0.05, ((-1, 1)[i % 2] * W * 0.36, -0.3 + i * 0.13, cz + H * 0.3), "WHITE", (0.5, 1, 1), seg=S_SM)             # цятки
    if n == "Donkey" and K.LOD < 2:
        box((0.08, L * 0.5, 0.1), (0, -L * 0.1, cz + H * 0.5), "GREY_D", 0.03)                                                   # темна смуга на спині


def head(n, s, P):
    L, W, H, g, hr = s["L"], s["W"], s["H"], s["leg"], s["hr"]
    pv = Vector(P["Head"])
    c = pv + Vector((0, -s["hy"], s["hz"]))
    hc = "DARK" if n == "Sheep" else s["body"] if n != "Hedgehog" else "CREAM"
    if s["hz"] > 0.3:                                           # шия
        tube(pv + Vector((0, 0.06, -0.08)), c, hr * 0.62, s["body"], sides=(8, 6, 5))
    sphere(hr, c, hc, (1, 1.05, 0.95), seg=S_MD)
    long_snout = n in ("Donkey", "Deer", "Hedgehog", "Meerkat")
    sn = c + Vector((0, -hr * (0.95 if long_snout else 0.8), -hr * 0.22))
    sphere(hr * 0.5, sn, s["snoutc"], (1, 1.25 if long_snout else 0.9, 0.8), seg=((10, 6), (8, 4), (6, 3)))
    sphere(hr * 0.16, sn + Vector((0, -hr * (0.6 if long_snout else 0.42), hr * 0.12)), "BLACK" if n != "Sheep" else "PINK", seg=S_SM)   # ніс
    for sx in (-1, 1):
        e = c + Vector((sx * hr * 0.42, -hr * 0.8, hr * 0.22))
        if n in ("Tanuki", "Meerkat") and K.LOD < 2:            # темні «окуляри»
            sphere(hr * 0.34, e + Vector((0, 0.04, -0.02)), "BROWN_D", (1.2, 0.4, 1.1), seg=S_SM)
        sphere(hr * 0.13, e + Vector((0, -0.02, 0)), "BLACK" if n != "Sheep" else "WHITE", (1, 0.5, 1.3), seg=S_SM)
        if K.LOD == 0:
            sphere(hr * 0.045, e + Vector((-0.01, -0.05, hr * 0.07)), "WHITE" if n != "Sheep" else "BLACK", seg=S_SM)
        t = s["ears"]
        if t == "round":
            sphere(hr * 0.3, c + Vector((sx * hr * 0.66, 0.02, hr * 0.74)), hc, (1, 0.5, 1), seg=S_SM)
        elif t == "point":
            cyl(hr * 0.26, hr * 0.02, hr * 0.7, (0, 0, 0), hc, T3(*(c + Vector((sx * hr * 0.55, 0.02, hr * 0.95)))) @ RY(sx * 16), sides=(6, 5, 4))
        elif t == "long":
            sphere(1.0, (0, 0, 0), hc, (hr * 0.2, hr * 0.12, hr * 0.8), T3(*(c + Vector((sx * hr * 0.46, 0.04, hr * 1.4)))) @ RY(sx * 14), seg=S_SM)
        elif t == "side":
            sphere(1.0, (0, 0, 0), hc, (hr * 0.5, hr * 0.16, hr * 0.22), T3(*(c + Vector((sx * hr * 1.1, 0.02, hr * 0.2)))) @ RY(sx * 20), seg=S_SM)
        if n == "Deer":                                         # ріжки
            a0 = c + Vector((sx * hr * 0.3, 0.02, hr * 0.8))
            tube(a0, a0 + Vector((sx * 0.12, 0, 0.3)), 0.03, "BROWN_D", sides=(5, 4, 3))
            if K.LOD < 2:
                tube(a0 + Vector((sx * 0.07, 0, 0.17)), a0 + Vector((sx * 0.24, -0.04, 0.26)), 0.022, "BROWN_D", sides=(5, 4, 3))
        if n == "Seal" and K.LOD == 0:                          # вуса
            tube(sn + Vector((sx * 0.05, -0.06, 0)), sn + Vector((sx * 0.3, -0.1, -0.03)), 0.008, "WHITE", sides=(4, 4, 3))
    if n == "Sheep":
        sphere(hr * 0.7, c + Vector((0, 0.04, hr * 0.62)), "WOOL", (1.1, 0.9, 0.7), seg=S_SM)
    if n == "Donkey" and K.LOD < 2:                             # грива
        box((0.07, 0.3, 0.24), c + Vector((0, hr * 0.7, hr * 0.5)), "GREY_D", 0.03)


def tail(n, s, P):
    p, t, c, W = Vector(P["Tail"]), s["tail"], s["body"], s["W"]
    if t == "stub":
        sphere(W * 0.14, p + Vector((0, 0.04, 0)), "WHITE" if n == "Deer" else c, seg=S_SM)
    elif t == "fin":                                            # задні ласти тюленя
        for sx in (-1, 1):
            sphere(1.0, (0, 0, 0), "GREY_D", (0.16, 0.34, 0.05), T3(*(p + Vector((sx * 0.12, -0.02, -0.12)))) @ RZ(sx * 25), seg=S_SM)
    elif t == "fluffy":                                         # смугастий хвіст танукі
        for i in range(3):
            sphere(0.17 - i * 0.02, p + Vector((0, 0.1 + i * 0.16, -0.02 - i * 0.03)), ("BROWN", "BROWN_D", "BROWN")[i], seg=((10, 6), (8, 4), (6, 3)))
    elif t == "long":
        tube(p, p + Vector((0, 0.5, -0.06)), 0.035, c, sides=(6, 5, 4)); sphere(0.05, p + Vector((0, 0.52, -0.06)), "BROWN_D", seg=S_SM)
    elif t == "tuft":
        tube(p, p + Vector((0, 0.12, -0.5)), 0.03, "GREY_D", sides=(6, 5, 4)); sphere(0.08, p + Vector((0, 0.13, -0.56)), "DARK", (1, 1, 1.4), seg=S_SM)
    elif t == "up":                                             # пухнастий хвіст білки дугою над спиною
        for i, (dy, dz, r_) in enumerate(((0.08, 0.06, 0.13), (0.14, 0.26, 0.17), (0.06, 0.46, 0.16), (-0.08, 0.56, 0.12))[:(4, 4, 3)[K.LOD]]):
            sphere(r_, p + Vector((0, dy, dz)), "ORANGE", seg=((10, 6), (8, 4), (6, 3)))
    else:
        sphere(0.03, p, c, seg=S_SM)                            # у їжака хвостика майже не видно


def leg(n, s, P, k):
    x, y, g = P[k]
    if n == "Seal":                                             # ласт
        sx = 1 if x > 0 else -1
        if k.startswith("LegF"):
            sphere(1.0, (0, 0, 0), s["legc"], (0.3, 0.16, 0.05), T3(sx * s["W"] * 0.44, y, 0.14) @ RZ(-sx * 25), seg=S_SM)
        else:
            sphere(0.1, (x, y, 0.2), s["body"], seg=S_SM)    # задніх лап у тюленя немає — заглушка для шарніра
        return
    up = s["H"] * 0.45                                         # лапа заходить у тулуб, щоб не було щілини на жодному LOD
    cyl(s["lr"], s["lr"] * 1.15, g + up, (x, y, (g + up) / 2), s["legc"], sides=(8, 6, 5))
    if K.LOD < 2:
        sphere(s["lr"] * 1.3, (x, y - s["lr"] * 0.3, s["lr"] * 0.6), "DARK" if n in ("Deer", "Donkey", "Sheep") else s["legc"], (1, 1.2, 0.6), seg=S_SM)


def part(n, p):
    def f():
        s = SPEC[n]
        P = pivots(s)
        if p == "Body":
            body(n, s)
        elif p == "Head":
            head(n, s, P)
        elif p == "Tail":
            tail(n, s, P)
        else:
            leg(n, s, P, p)
        K.shift(-Vector(P[p]))                                  # шарнір -> початок координат
    return f


PARTS = ("Body", "Head", "Tail", "LegFL", "LegFR", "LegBL", "LegBR")
MODELS = [("%s_%s" % (n, p), part(n, p), 3) for n in SPEC for p in PARTS]
PIVOTS = {n: {p: tuple(round(v, 3) for v in pivots(SPEC[n])[p]) for p in PARTS} for n in SPEC}


def scene(put, slab, flat):                                     # сценка: усі десятеро, зібрані з частин
    g1, g2 = flat("PV_Grass1", (0.30, 0.72, 0.22)), flat("PV_Grass2", (0.38, 0.80, 0.26))
    for i in range(-8, 8):
        for j in range(-6, 5):
            slab("PV_G", (2, 2, 0.1), (i * 2 + 1, j * 2 + 1, -0.05), (g1, g2)[(i + j) % 2])
    for i, n in enumerate(SPEC):
        x, y, rz = -5.6 + (i % 5) * 2.8, 2.0 - (i // 5) * 3.4, math.radians(-25 + (i % 3) * 20)
        for p, v in PIVOTS[n].items():
            dx, dy = v[0] * math.cos(rz) - v[1] * math.sin(rz), v[0] * math.sin(rz) + v[1] * math.cos(rz)
            put("%s_%s_LOD0" % (n, p), (x + dx, y + dy, v[2]), math.degrees(rz))
    return (1.5, -13.5, 7.0), (0.0, 0.0, 0.5), 40


K.setup("Zoo", SW, {}, seed=92)
K.build(MODELS)
print("PIVOTS (осі Blender: Z вгору, морда на −Y) " + repr(PIVOTS))
K.preview(scene, __file__)
