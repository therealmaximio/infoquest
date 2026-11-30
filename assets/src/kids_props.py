# ============================================================================
#  ІнфоКвест · набір Kids — учні й учителі (чибі-персонажі)
#  6 персонажів × 6 частин тіла, три рівні деталізації (SM_Kids_<Персонаж>_<Частина>_LOD0/1/2):
#    Boy_A, Girl_A, Boy_B, Girl_B — учні; Teacher_W, Teacher_M — учителі
#    частини: Head, Body, ArmL, ArmR, LegL, LegR
#  Blender 4.5 LTS:  blender -b --factory-startup -P assets/src/kids_props.py [-- --preview]
#  Один матеріал MAT_Kids_Atlas, атлас 1024 px T_Kids_BC (лише плашки кольору), світіння немає.
#  Шарніри ТІ САМІ, що в Біта (iqa_bit.js -> piv), тому підходять його анімації з iqa_anim.js:
#    опорна точка кожної частини — її шарнір; у грі (Y вгору): legL (−0.155, 0.44, 0), legR (0.155, 0.44, 0),
#    body (0, 0.4, 0), armL (−0.29, 0.9, 0), armR (0.29, 0.9, 0), head (0, 1.52, 0).
#  Зріст ≈ 2,0 м у масштабі Біта (гра множить аватарів на свій коефіцієнт). Обличчя — геометрією, без текстури.
#  Спільний каркас — assets/src/iqkit.py, має лежати поруч.
# ============================================================================
import bpy, math, os, sys
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iqkit as K
from iqkit import box, cyl, sphere, blob, tube, RX, RY, RZ, T3

SW = {"SKIN_A": (0.99, 0.82, 0.68), "SKIN_B": (0.82, 0.60, 0.44), "HAIR_BROWN": (0.44, 0.27, 0.15), "HAIR_BLOND": (0.99, 0.82, 0.34),
      "HAIR_BLACK": (0.17, 0.15, 0.18), "HAIR_RED": (0.88, 0.42, 0.14), "HAIR_GREY": (0.74, 0.74, 0.78), "DARK": (0.14, 0.14, 0.18),
      "WHITE": (0.97, 0.97, 0.95), "PINK": (0.99, 0.62, 0.66), "MOUTH": (0.80, 0.24, 0.26), "RED": (0.94, 0.18, 0.14),
      "YELLOW": (1.0, 0.80, 0.08), "BLUE": (0.10, 0.46, 0.95), "GREEN": (0.20, 0.70, 0.22), "TEAL": (0.17, 0.72, 0.72),
      "PURPLE": (0.58, 0.36, 0.86), "ORANGE": (0.97, 0.50, 0.12), "NAVY": (0.16, 0.24, 0.50), "GREY": (0.68, 0.70, 0.74),
      "BROWN": (0.52, 0.35, 0.22)}
#  шарніри в осях Blender (Z вгору, лице на −Y, ліва рука персонажа — на +X)
PIV = {"Head": (0, 0, 1.52), "Body": (0, 0, 0.4), "ArmL": (0.29, 0, 0.9), "ArmR": (-0.29, 0, 0.9), "LegL": (0.155, 0, 0.44), "LegR": (-0.155, 0, 0.44)}
CH = {
    "Boy_A": dict(skin="SKIN_A", hair="HAIR_BROWN", style="short", top="BLUE", bottom="NAVY", shoe="RED", pack="ORANGE", girl=False),
    "Girl_A": dict(skin="SKIN_A", hair="HAIR_BLOND", style="pigtails", top="PINK", bottom="PURPLE", shoe="TEAL", pack="YELLOW", girl=True),
    "Boy_B": dict(skin="SKIN_B", hair="HAIR_BLACK", style="cap", top="GREEN", bottom="BROWN", shoe="BLUE", pack="RED", girl=False),
    "Girl_B": dict(skin="SKIN_B", hair="HAIR_RED", style="long", top="YELLOW", bottom="TEAL", shoe="PURPLE", pack="BLUE", girl=True),
    "Teacher_W": dict(skin="SKIN_A", hair="HAIR_RED", style="bun", top="TEAL", bottom="TEAL", shoe="NAVY", pack=None, girl=True),
    "Teacher_M": dict(skin="SKIN_B", hair="HAIR_GREY", style="side", top="NAVY", bottom="GREY", shoe="BROWN", pack=None, girl=False),
}
S_SM = ((8, 5), (6, 4), (5, 3))                                 # дрібні кульки


def head(c):
    z, sk, hr = 1.52, c["skin"], c["hair"]
    sphere(0.42, (0, 0, z), sk, (1.06, 0.96, 1.0))
    if K.LOD < 2:
        for s in (-1, 1):
            sphere(0.09, (s * 0.44, 0.03, z - 0.05), sk, (0.6, 1, 1.1), seg=S_SM)
            sphere(0.06, (s * 0.26, -0.33, z - 0.13), "PINK", (1, 0.4, 0.7), seg=S_SM)      # рум'янець
    glasses = c["style"] == "bun"
    for s in (-1, 1):
        if glasses:
            cyl(0.115, 0.115, 0.03, (s * 0.16, -0.4, z + 0.01), "DARK", RX(90), sides=(12, 8, 6))
            cyl(0.09, 0.09, 0.035, (s * 0.16, -0.402, z + 0.01), "WHITE", RX(90), sides=(12, 8, 6))
        sphere(0.058, (s * 0.16, -0.39 - 0.03 * glasses, z + 0.01), "DARK", (1, 0.45, 1.35), seg=S_SM)
        if K.LOD == 0:
            sphere(0.02, (s * 0.145, -0.42 - 0.03 * glasses, z + 0.05), "WHITE", seg=S_SM)
    if glasses:
        box((0.1, 0.03, 0.03), (0, -0.41, z + 0.02), "DARK", 0)
    sphere(0.045, (0, -0.395, z - 0.17), "MOUTH", (1.6, 0.4, 0.6), seg=S_SM)
    st = c["style"]
    if st == "cap":                                             # під кепкою волосся видно лише на потилиці
        sphere(0.43, (0, 0.14, z - 0.02), hr, (1.06, 0.95, 0.8))
    else:
        sphere(0.44, (0, 0.12, z + 0.12), hr, (1.07, 1.0, 0.9))    # «шапка» волосся: верх і потилиця
        blob(0.15, (0.1, -0.3, z + 0.36), hr, (1.7, 0.8, 0.6), jitter=0.06, sub=(1, 1, 1))     # чубчик
    if st == "side":                                            # учитель: вуса
        box((0.26, 0.06, 0.07), (0, -0.4, z - 0.09), hr, 0.03)
    if st == "short" and K.LOD < 2:
        blob(0.1, (-0.05, 0.05, z + 0.52), hr, (1.0, 1.2, 0.8), sub=(1, 1, 1))
    elif st == "pigtails":
        for s in (-1, 1):
            sphere(0.17, (s * 0.52, 0.12, z - 0.12), hr, (0.9, 0.9, 1.2), seg=((10, 6), (8, 4), (6, 3)))
            if K.LOD < 2:
                sphere(0.07, (s * 0.46, 0.1, z + 0.1), "RED", seg=S_SM)
    elif st == "cap":                                           # кепка
        sphere(0.46, (0, 0.04, z + 0.2), "RED", (1.05, 1.05, 0.56))
        box((0.5, 0.34, 0.06), (0, -0.5, z + 0.19), "RED", 0.025)
        if K.LOD < 2:
            sphere(0.05, (0, 0.04, z + 0.46), "WHITE", seg=S_SM)
    elif st == "long":
        sphere(0.36, (0, 0.24, z - 0.3), hr, (1.2, 0.55, 1.15), seg=((10, 6), (8, 4), (6, 3)))
        if K.LOD < 2:
            sphere(0.07, (0.3, -0.24, z + 0.3), "WHITE", seg=S_SM)                            # заколка-квітка
    elif st == "bun":
        sphere(0.2, (0, 0.14, z + 0.6), hr, seg=((10, 6), (8, 4), (6, 3)))


def body(c):
    top, bot, teacher = c["top"], c["bottom"], c["pack"] is None
    cyl(0.1, 0.1, 0.12, (0, 0, 1.1), c["skin"], sides=(8, 6, 5))                              # шия
    box((0.56, 0.4, 0.5), (0, 0, 0.84), top, 0.12, taper=(0.86, 0.9))
    if c["girl"]:
        cyl(0.42 if teacher else 0.38, 0.26, 0.34 if teacher else 0.26, (0, 0, 0.5 if teacher else 0.5), bot, sides=(12, 8, 6))   # спідниця / сукня
    else:
        box((0.52, 0.38, 0.26), (0, 0, 0.5), bot, 0.08)
    if teacher and not c["girl"]:                               # піджак: біла сорочка й краватка
        box((0.18, 0.04, 0.36), (0, -0.19, 0.88), "WHITE", 0.012)
        box((0.07, 0.03, 0.3), (0, -0.215, 0.86), "RED", 0.012)
    elif teacher:
        if K.LOD < 2:
            for i in range(5):                                  # намисто
                sphere(0.035, (-0.14 + i * 0.07, -0.2 - 0.01 * (2 - abs(i - 2)), 1.02 - 0.03 * (2 - abs(i - 2))), "YELLOW", seg=S_SM)
    else:
        box((0.42, 0.2, 0.46), (0, 0.27, 0.82), c["pack"], 0.08)                             # рюкзак
        if K.LOD < 2:
            box((0.26, 0.05, 0.18), (0, 0.375, 0.74), "WHITE", 0.02)
            sphere(0.07, (0, -0.2, 0.9), "YELLOW", (1, 0.4, 1), seg=S_SM)                   # значок на грудях


def arm(c, s):
    M = T3(0.29 * s, 0, 0.9) @ RY(-12 * s)
    long_sleeve = c["pack"] is None and not c["girl"]
    sphere(0.105, (0, 0, 0), c["top"], rot=M, seg=((8, 5), (6, 4), (5, 3)))
    cyl(0.085, 0.095, 0.26, (0, 0, 0), c["top"], M @ T3(0, 0, -0.13), sides=(8, 6, 5))
    cyl(0.07, 0.078, 0.2, (0, 0, 0), c["top"] if long_sleeve else c["skin"], M @ T3(0, 0, -0.35), sides=(8, 6, 5))
    sphere(0.095, (0, 0, 0), c["skin"], rot=M @ T3(0, 0, -0.48), seg=((8, 5), (6, 4), (5, 3)))     # кисть-«рукавичка»


def leg(c, s):
    M = T3(0.155 * s, 0, 0.44)
    cyl(0.08, 0.095, 0.34, (0, 0, 0), c["skin"] if c["girl"] else c["bottom"], M @ T3(0, 0, -0.16), sides=(8, 6, 5))
    if c["girl"] and K.LOD < 2:
        cyl(0.084, 0.088, 0.08, (0, 0, 0), "WHITE", M @ T3(0, 0, -0.29), sides=(8, 6, 5))    # шкарпетка
    box((0.19, 0.3, 0.12), (0, 0, 0), c["shoe"], 0.05, rot=M @ T3(0, -0.05, -0.36))
    box((0.2, 0.31, 0.04), (0, 0, 0), "WHITE", 0.015, rot=M @ T3(0, -0.05, -0.42))


def part(name, p):
    def f():
        c = CH[name]
        {"Head": lambda: head(c), "Body": lambda: body(c), "ArmL": lambda: arm(c, 1), "ArmR": lambda: arm(c, -1),
         "LegL": lambda: leg(c, 1), "LegR": lambda: leg(c, -1)}[p]()
        K.shift(-Vector(PIV[p]))                                # шарнір -> початок координат
    return f


MODELS = [("%s_%s" % (n, p), part(n, p), 3) for n in CH for p in PIV]


def scene(put, slab, flat):                                     # сценка: усі шестеро, зібрані з частин
    g1, g2 = flat("PV_Grass1", (0.30, 0.72, 0.22)), flat("PV_Grass2", (0.38, 0.80, 0.26))
    for i in range(-6, 6):
        for j in range(-4, 4):
            slab("PV_G", (2, 2, 0.1), (i * 2 + 1, j * 2 + 1, -0.05), (g1, g2)[(i + j) % 2])
    pose = {"Boy_A": {"ArmL": (0, -150, 0)}, "Girl_B": {"ArmR": (0, 150, 0)}, "Teacher_W": {"ArmR": (-70, 0, 0)}, "Boy_B": {"LegL": (-25, 0, 0), "ArmR": (-35, 0, 0), "LegR": (20, 0, 0), "ArmL": (30, 0, 0)}}
    for i, n in enumerate(CH):
        x, y = -3.75 + i * 1.5, (0.0, 0.5)[i % 2]
        for p, v in PIV.items():
            o = put("%s_%s_LOD0" % (n, p), (x + v[0], y + v[1], v[2]))
            if p in pose.get(n, {}):
                o.rotation_euler = [math.radians(a) for a in pose[n][p]]
    return (1.5, -11.5, 4.2), (0.0, 0.2, 1.0), 40


K.setup("Kids", SW, {}, seed=85)
K.build(MODELS)
K.preview(scene, __file__)
