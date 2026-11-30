# ============================================================================
#  ІнфоКвест · набір ObbyKids — «кубикові» персонажі в дусі обі (головний герой та інші бігуни)
#  6 персонажів × 6 частин тіла, три рівні деталізації (SM_ObbyKids_<Персонаж>_<Частина>_LOD0/1/2):
#    Hero — головний герой (худі, навушники); Mia (хвостики), Max (кепка), Zoe (шапка з помпоном),
#    Rob (шолом із візором, що світиться), Leo (корона чемпіона)
#    частини: Head, Body, ArmL, ArmR, LegL, LegR
#  Blender 4.5 LTS:  blender -b --factory-startup -P assets/src/obbykids_props.py [-- --preview]
#  Один матеріал MAT_ObbyKids_Atlas, атлас 1024 px: T_ObbyKids_BC, T_ObbyKids_E (світяться візор і значок Rob).
#  Шарніри ТІ САМІ, що в Біта (iqa_bit.js -> piv) і в наборі Kids, тому підходять анімації з iqa_anim.js:
#    у грі (Y вгору): legL (−0.155, 0.44, 0), legR (0.155, 0.44, 0), body (0, 0.4, 0), armL (−0.29, 0.9, 0),
#    armR (0.29, 0.9, 0), head (0, 1.52, 0). Зріст ≈ 1,9 м у масштабі Біта.
#  Усе власне: загальна «кубикова» форма іграшкових фігурок, без чужих облич, кольорів і впізнаваних образів інших ігор.
#  Спільний каркас — assets/src/iqkit.py, має лежати поруч.
# ============================================================================
import bpy, math, os, sys
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iqkit as K
from iqkit import box, cyl, sphere, tube, RX, RY, RZ, T3

SW = {"SKIN_A": (0.99, 0.82, 0.68), "SKIN_B": (0.82, 0.60, 0.44), "SKIN_C": (0.60, 0.40, 0.28), "HAIR_BROWN": (0.44, 0.27, 0.15),
      "HAIR_BLOND": (0.99, 0.82, 0.34), "HAIR_BLACK": (0.17, 0.15, 0.18), "HAIR_RED": (0.88, 0.42, 0.14), "DARK": (0.14, 0.14, 0.18),
      "WHITE": (0.97, 0.97, 0.95), "PINK": (0.99, 0.55, 0.66), "MOUTH": (0.80, 0.24, 0.26), "RED": (0.94, 0.18, 0.14),
      "YELLOW": (1.0, 0.80, 0.08), "BLUE": (0.10, 0.46, 0.95), "GREEN": (0.20, 0.70, 0.22), "TEAL": (0.17, 0.72, 0.72),
      "PURPLE": (0.58, 0.36, 0.86), "ORANGE": (0.97, 0.50, 0.12), "NAVY": (0.16, 0.24, 0.50), "GREY": (0.68, 0.70, 0.74),
      "METAL": (0.80, 0.83, 0.87), "GOLD": (1.0, 0.76, 0.16), "CYAN": (0.30, 0.92, 1.0)}
#  шарніри в осях Blender (Z вгору, лице на −Y, ліва рука персонажа — на +X)
PIV = {"Head": (0, 0, 1.52), "Body": (0, 0, 0.4), "ArmL": (0.29, 0, 0.9), "ArmR": (-0.29, 0, 0.9), "LegL": (0.155, 0, 0.44), "LegR": (-0.155, 0, 0.44)}
CH = {
    "Hero": dict(skin="SKIN_A", hair="HAIR_BROWN", style="phones", top="BLUE", sleeve="BLUE", bottom="NAVY", shoe="RED", mark="YELLOW"),
    "Mia": dict(skin="SKIN_B", hair="HAIR_BLACK", style="pigtails", top="PINK", sleeve="SKIN_B", bottom="PURPLE", shoe="TEAL", mark="WHITE"),
    "Max": dict(skin="SKIN_A", hair="HAIR_BLOND", style="cap", top="GREEN", sleeve="SKIN_A", bottom="GREY", shoe="ORANGE", mark="WHITE"),
    "Zoe": dict(skin="SKIN_C", hair="HAIR_BLACK", style="beanie", top="YELLOW", sleeve="YELLOW", bottom="TEAL", shoe="PURPLE", mark="RED"),
    "Rob": dict(skin="METAL", hair="GREY", style="visor", top="GREY", sleeve="METAL", bottom="DARK", shoe="CYAN", mark="CYAN"),
    "Leo": dict(skin="SKIN_B", hair="HAIR_RED", style="crown", top="RED", sleeve="RED", bottom="NAVY", shoe="YELLOW", mark="GOLD"),
}
S_SM = ((8, 5), (6, 4), (5, 3))


def head(c):                                                    # голова — заокруглений куб 0,74 × 0,66 × 0,68
    z, sk, hr, st = 1.52, c["skin"], c["hair"], c["style"]
    box((0.74, 0.66, 0.68), (0, 0, z), sk, 0.16)
    if st == "visor":                                           # робот: смуга-візор замість очей
        box((0.6, 0.06, 0.2), (0, -0.32, z + 0.04), "CYAN", 0.04)
        if K.LOD < 2:
            tube((0, 0, z + 0.34), (0, 0, z + 0.56), 0.03, "DARK", sides=(6, 5, 4)); sphere(0.07, (0, 0, z + 0.6), "CYAN", seg=S_SM)
            for s in (-1, 1):
                cyl(0.12, 0.12, 0.08, (s * 0.39, 0, z), "DARK", RY(90), sides=(10, 8, 6))
        return
    for s in (-1, 1):                                           # очі-«стовпчики» й усмішка
        box((0.09, 0.04, 0.18), (s * 0.16, -0.325, z + 0.03), "DARK", 0.03)
        if K.LOD == 0:
            box((0.035, 0.02, 0.05), (s * 0.15, -0.345, z + 0.08), "WHITE", 0)
        if K.LOD < 2:
            box((0.1, 0.02, 0.05), (s * 0.27, -0.325, z - 0.12), "PINK", 0.015)
    box((0.22, 0.03, 0.05), (0, -0.325, z - 0.17), "MOUTH", 0.018)
    if K.LOD < 2:
        for s in (-1, 1):
            box((0.05, 0.03, 0.05), (s * 0.12, -0.325, z - 0.14), "MOUTH", 0.015)
    if st in ("cap", "beanie"):                                 # під головним убором волосся видно лише ззаду
        box((0.78, 0.3, 0.4), (0, 0.22, z + 0.06), hr, 0.1)
    else:
        box((0.8, 0.72, 0.26), (0, 0.02, z + 0.3), hr, 0.1)      # «шапка» волосся
        box((0.8, 0.3, 0.5), (0, 0.24, z + 0.08), hr, 0.1)       # потилиця
        box((0.5, 0.12, 0.12), (0.1, -0.33, z + 0.3), hr, 0.05)  # чубчик
    if st == "phones":                                          # навушники
        for s in (-1, 1):
            cyl(0.15, 0.15, 0.1, (s * 0.41, 0.02, z), "YELLOW", RY(90), sides=(12, 8, 6))
        if K.LOD < 2:
            box((0.9, 0.1, 0.08), (0, 0.02, z + 0.45), "YELLOW", 0.03)
            for s in (-1, 1):
                box((0.08, 0.1, 0.4), (s * 0.43, 0.02, z + 0.24), "YELLOW", 0.03)
    elif st == "pigtails":
        for s in (-1, 1):
            box((0.22, 0.22, 0.4), (s * 0.5, 0.14, z - 0.06), hr, 0.09)
            if K.LOD < 2:
                box((0.12, 0.24, 0.1), (s * 0.44, 0.14, z + 0.14), "YELLOW", 0.03)
    elif st == "cap":
        box((0.8, 0.72, 0.26), (0, 0.0, z + 0.3), "ORANGE", 0.1)
        box((0.56, 0.3, 0.07), (0, -0.46, z + 0.2), "ORANGE", 0.03)
        if K.LOD < 2:
            box((0.2, 0.04, 0.12), (0, -0.36, z + 0.32), "WHITE", 0.02)
    elif st == "beanie":
        box((0.8, 0.72, 0.3), (0, 0.0, z + 0.3), "RED", 0.12)
        box((0.84, 0.76, 0.12), (0, 0.0, z + 0.2), "WHITE", 0.04)
        sphere(0.12, (0, 0, z + 0.5), "WHITE", seg=S_SM)
    elif st == "crown":
        cyl(0.3, 0.3, 0.12, (0, 0, z + 0.48), "GOLD", sides=(10, 8, 6))
        for i in range((5, 5, 0)[K.LOD]):
            a = math.radians(i * 72 + 90)
            cyl(0.07, 0.01, 0.16, (0.27 * math.cos(a), -0.27 * math.sin(a), z + 0.6), "GOLD", sides=(5, 4, 4))


def body(c):                                                    # тулуб — куб із легким звуженням донизу, шорти окремим кольором
    box((0.6, 0.38, 0.5), (0, 0, 0.9), c["top"], 0.09, taper=(1.0, 1.0))
    box((0.56, 0.36, 0.26), (0, 0, 0.55), c["bottom"], 0.07)
    box((0.3, 0.26, 0.2), (0, 0, 1.17), c["skin"], 0.04)        # шия заходить у голову, щоб не було щілини
    if K.LOD < 2:
        box((0.6, 0.39, 0.06), (0, 0, 0.68), "DARK", 0.02)     # пояс
        m = c["mark"]
        if c["style"] == "visor":                               # робот: індикатор на грудях
            box((0.26, 0.03, 0.16), (0, -0.195, 0.94), "DARK", 0.02); box((0.18, 0.03, 0.05), (0, -0.205, 0.94), "CYAN", 0)
        else:                                                   # значок-ромб
            box((0.16, 0.03, 0.16), (0, 0, 0), m, 0.02, rot=T3(0, -0.195, 0.95) @ RY(45))
    if c["style"] == "phones":                                  # каптур худі
        box((0.5, 0.16, 0.22), (0, 0.22, 1.08), c["top"], 0.07)


def arm(c, s):                                                  # рука — брусок: рукав і кисть
    x = s * 0.39
    box((0.22, 0.24, 0.34), (x, 0, 0.87), c["sleeve"] if c["sleeve"] != c["skin"] else c["top"], 0.07)
    box((0.2, 0.22, 0.26), (x, 0, 0.6), c["sleeve"], 0.06)
    box((0.21, 0.23, 0.14), (x, 0, 0.43), c["skin"], 0.06)


def leg(c, s):                                                  # нога — брусок зі взуттям
    x = s * 0.155
    box((0.25, 0.3, 0.36), (x, 0, 0.3), c["bottom"], 0.06)
    box((0.27, 0.38, 0.16), (x, -0.04, 0.08), c["shoe"], 0.06)
    if K.LOD < 2:
        box((0.28, 0.39, 0.04), (x, -0.04, 0.02), "WHITE", 0.012)


def part(name, p):
    def f():
        c = CH[name]
        {"Head": lambda: head(c), "Body": lambda: body(c), "ArmL": lambda: arm(c, 1), "ArmR": lambda: arm(c, -1),
         "LegL": lambda: leg(c, 1), "LegR": lambda: leg(c, -1)}[p]()
        K.shift(-Vector(PIV[p]))                                # шарнір -> початок координат
    return f


MODELS = [("%s_%s" % (n, p), part(n, p), 3) for n in CH for p in PIV]


def scene(put, slab, flat):                                     # сценка: усі шестеро на платформах обі, зібрані з частин
    g1, g2 = flat("PV_Grass1", (0.30, 0.72, 0.22)), flat("PV_Grass2", (0.38, 0.80, 0.26))
    for i in range(-6, 6):
        for j in range(-4, 4):
            slab("PV_G", (2, 2, 0.1), (i * 2 + 1, j * 2 + 1, -0.05), (g1, g2)[(i + j) % 2])
    cols = ((0.94, 0.18, 0.14), (1.0, 0.80, 0.08), (0.10, 0.46, 0.95), (0.20, 0.70, 0.22), (0.58, 0.36, 0.86), (0.97, 0.50, 0.12))
    pose = {"Hero": {"ArmL": (0, -150, 0), "ArmR": (0, 150, 0)}, "Mia": {"ArmR": (-60, 0, 0)}, "Leo": {"ArmL": (0, -150, 0)},
            "Max": {"LegL": (-30, 0, 0), "ArmR": (-40, 0, 0), "LegR": (25, 0, 0), "ArmL": (35, 0, 0)}}
    for i, n in enumerate(CH):
        x, y, h = -4.0 + i * 1.6, (0.0, 0.6)[i % 2], (0.3, 0.6, 0.3, 0.9, 0.3, 0.6)[i]
        slab("PV_P%d" % i, (1.3, 1.3, h), (x, y, h / 2), flat("PV_PM%d" % i, cols[i]))
        for p, v in PIV.items():
            o = put("%s_%s_LOD0" % (n, p), (x + v[0], y + v[1], h + v[2]))
            if p in pose.get(n, {}):
                o.rotation_euler = [math.radians(a) for a in pose[n][p]]
    return (1.2, -11.5, 4.4), (0.0, 0.3, 1.3), 40


K.setup("ObbyKids", SW, {}, seed=96)
K.glow_swatch("CYAN", 0.9)
K.build(MODELS)
K.preview(scene, __file__)
