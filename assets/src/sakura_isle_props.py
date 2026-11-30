# ============================================================================
#  ІнфоКвест · набір SakuraIsle — острів сакури (японський: сакура, торії, темне дерево, камінь)
#  15 моделей у «пухкому» мультяшному стилі, три рівні деталізації (SM_SakuraIsle_<Імʼя>_LOD0/1/2):
#    TeaHouse (чайний будиночок), Torii, SakuraTree_A, SakuraTree_B, StoneLantern, Bamboo, KoiPond, RockGarden,
#    Bench, BambooFence (секція 3 м), PaperLantern, Bonsai, Shrine (маленька капличка), Signpost, TeaTable
#  Blender 4.5 LTS:  blender -b --factory-startup -P assets/src/sakura_isle_props.py [-- --preview]
#  Один матеріал MAT_SakuraIsle_Atlas, атлас 1024 px: T_SakuraIsle_BC, T_SakuraIsle_E (світяться паперові стіни
#  будиночка, камʼяний і паперовий ліхтарі). Палітра — з docs/tz-modeli.md §1. Тексту в текстурах немає.
#  Імʼя набору SakuraIsle: префікси «Japanese_» / «Japan_» експортер зрізає. Місток — у наборі Bridges.
#  Спільний каркас — assets/src/iqkit.py, має лежати поруч.
# ============================================================================
import bpy, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iqkit as K
from iqkit import noise, canvas, put, grid, rect, circ, line, shade, c3, box, cyl, sphere, blob, dome, tube, RX, RY, RZ, T3

SW = {"TORII": (0.85, 0.28, 0.17), "DARKWOOD": (0.36, 0.23, 0.12), "WOOD": (0.78, 0.58, 0.36), "CREAM": (0.97, 0.93, 0.82),
      "ROOF": (0.28, 0.33, 0.42), "PINK": (0.97, 0.65, 0.78), "PINK_L": (0.99, 0.82, 0.88), "STONE": (0.63, 0.64, 0.66),
      "STONE_D": (0.45, 0.46, 0.50), "GREEN": (0.30, 0.66, 0.30), "LEAF": (0.65, 0.89, 0.61), "GOLD": (1.0, 0.76, 0.16),
      "GLOW": (1.0, 0.88, 0.50), "LANT": (0.95, 0.25, 0.20), "WATER": (0.25, 0.62, 0.85), "DARK": (0.20, 0.20, 0.24),
      "WHITE": (0.96, 0.96, 0.94), "SAND": (0.93, 0.88, 0.74), "ORANGE": (0.97, 0.50, 0.12)}
TILES = {"SHOJI": (0, 128, 128, 128), "WATERK": (128, 128, 128, 128), "RAKE": (256, 128, 256, 128), "ROOFT": (512, 128, 256, 64)}
S_SM = ((8, 5), (6, 4), (5, 3))


def paint_atlas():
    K.glow_swatch("GLOW"); K.glow_swatch("LANT", 0.8)
    T = canvas("SHOJI", (1.0, 0.95, 0.80), 0.02)                 # паперова стіна сьодзі: тепле світло й решітка
    G = T * 0.55
    for U, col in ((T, SW["DARKWOOD"]), (G, (0, 0, 0))):
        for a in (0, 42, 84, 124):
            rect(U, a, 0, a + 4, 128, col); rect(U, 0, a, 128, a + 4, col)
    put("SHOJI", T, glow_img=G)

    T = canvas("WATERK", SW["WATER"], 0.08, 20)                  # ставок: кола на воді й коропи
    Y, X = grid(T)
    d = np.hypot(X - 64, Y - 64)
    T[(d % 22) < 1.6] *= 1.25
    for cx, cy, a, col in ((44, 50, 0.5, SW["ORANGE"]), (84, 78, 2.4, SW["WHITE"]), (70, 34, 3.6, SW["ORANGE"])):
        u, v = (X - cx) * math.cos(a) + (Y - cy) * math.sin(a), -(X - cx) * math.sin(a) + (Y - cy) * math.cos(a)
        T[(u / 11) ** 2 + (v / 4.5) ** 2 < 1] = c3(col)
        T[(np.abs(v) < (u + 16) * 0.5) & (u < -9) & (u > -17)] = c3(col)
        T[((u - 3) / 4) ** 2 + (v / 3) ** 2 < 1] = c3(SW["WHITE"] if col == SW["ORANGE"] else SW["ORANGE"])
    put("WATERK", T)

    T = canvas("RAKE", SW["SAND"], 0.04)                         # сад каміння: борозни граблями
    Y, X = grid(T)
    T *= (0.93 + 0.09 * np.sin(Y * 0.8))[..., None]
    for cx, cy in ((70, 60), (190, 76)):
        d = np.hypot(X - cx, Y - cy)
        m = d < 44
        T[m] = (c3(SW["SAND"]) * (0.93 + 0.09 * np.sin(d * 0.8))[..., None])[m]
    put("RAKE", T)

    T = canvas("ROOFT", SW["ROOF"], 0.05)                        # черепиця
    Y, X = grid(T)
    T[(Y % 16) < 2] *= 0.7
    T[((X + (Y // 16) * 16) % 32) < 2] *= 0.75
    put("ROOFT", shade(T, 1.12, 0.84))


# ----------------------------- МОДЕЛІ ---------------------------------------
def roof(w, d, z, h=1.5, eave=0.5):
    """Японський дах: широкий звис + крутий верх із позолоченими кульками на гребені."""
    box((w + 1.4, d + 1.4, eave), (0, 0, z + eave / 2), "ROOF", 0.1, "ROOFT", "sides", taper=(0.78, 0.78))
    box((w * 0.86, d * 0.9, h), (0, 0, z + eave + h / 2 - 0.05), "ROOF", 0.1, taper=(0.55, 0.06))
    tube((-w * 0.24, 0, z + eave + h - 0.04), (w * 0.24, 0, z + eave + h - 0.04), 0.12, "DARKWOOD", sides=(8, 6, 4))
    if K.LOD < 2:
        for s in (-1, 1):
            sphere(0.16, (s * w * 0.26, 0, z + eave + h + 0.02), "GOLD", seg=S_SM)


def build_teahouse():                                           # чайний будиночок 6,4 × 5,4 × 5,0
    box((5.2, 4.2, 0.5), (0, 0, 0.25), "DARKWOOD", 0.06)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box((0.26, 0.26, 2.4), (sx * 2.3, sy * 1.8, 1.7), "TORII", 0.05)
    box((4.5, 3.5, 2.3), (0, 0, 1.65), "CREAM", 0.03, "SHOJI", "sides")
    box((1.2, 0.1, 1.9), (0, -1.78, 1.45), "DARKWOOD", 0.03)
    box((1.6, 0.9, 0.24), (0, -2.5, 0.12), "WOOD", 0.05)
    roof(5.0, 4.0, 2.86)
    if K.LOD < 2:
        tube((2.3, -2.3, 2.9), (2.3, -2.3, 2.5), 0.015, "DARK", sides=(4, 4, 3))
        sphere(0.2, (2.3, -2.3, 2.34), "LANT", (1, 1, 1.25), seg=S_SM)


def build_torii():                                              # торії 5,6 × 4,6
    for sx in (-1, 1):
        cyl(0.36, 0.3, 0.3, (sx * 1.9, 0, 0.15), "STONE_D", sides=(12, 8, 6))
        cyl(0.24, 0.2, 3.7, (0, 0, 0), "TORII", T3(sx * 1.84, 0, 2.1) @ RY(-sx * 3), sides=(12, 8, 6))
    box((4.6, 0.3, 0.3), (0, 0, 3.15), "TORII", 0.06)
    box((5.4, 0.46, 0.34), (0, 0, 4.02), "TORII", 0.08)
    box((5.7, 0.56, 0.2), (0, 0, 4.3), "DARK", 0.07)
    for sx in (-1, 1):                                          # загнуті кінці верхньої балки
        box((0.7, 0.56, 0.2), (0, 0, 0), "DARK", 0.07, rot=T3(sx * 2.95, 0, 4.4) @ RY(-sx * 20))
    if K.LOD < 2:
        box((0.5, 0.34, 0.6), (0, 0, 3.58), "TORII", 0.05); box((0.36, 0.36, 0.44), (0, 0, 3.58), "GOLD", 0.03)


def build_sakura(lean, n, h):
    def f():                                                    # сакура
        dome(0.9, (0, 0, 0), "LEAF", (1, 1, 0.14), seg=((10, 4), (8, 3), (6, 3)))
        p0, p1, p2 = (0, 0, 0.16), (lean * 0.5, 0, h * 0.5), (lean * 0.3, 0.1, h)
        tube(p0, p1, 0.2, "DARKWOOD", sides=(8, 6, 5)); tube(p1, p2, 0.15, "DARKWOOD", sides=(8, 6, 5))
        tips = [(p2[0], p2[1], p2[2] + 0.35)]
        for i in range(n):
            a = math.radians(i * 360 / n + 30)
            q = (p2[0] + 1.0 * math.cos(a), p2[1] + 1.0 * math.sin(a), p2[2] + 0.1 + 0.25 * (i % 2))
            tube(p2, q, 0.07, "DARKWOOD", sides=(5, 4, 3))
            tips.append(q)
        for i, q in enumerate(tips):
            blob(0.72 if i == 0 else 0.62, q, ("PINK", "PINK_L")[i % 2], jitter=0.06, sub=(2, 1, 1))
        if K.LOD == 0:
            for i in range(6):
                a = i * 2.39996
                sphere(0.07, (0.6 * math.cos(a) * (0.5 + i / 8), 0.6 * math.sin(a) * (0.5 + i / 8), 0.13), "PINK", (1, 1, 0.3), seg=S_SM)   # пелюстки на траві
    return f


def build_stone_lantern():                                      # камʼяний ліхтар 0,9 × 2,0
    cyl(0.4, 0.34, 0.2, (0, 0, 0.1), "STONE_D", sides=(8, 8, 6))
    cyl(0.16, 0.14, 0.8, (0, 0, 0.6), "STONE", sides=(8, 6, 5))
    box((0.6, 0.6, 0.12), (0, 0, 1.06), "STONE_D", 0.04)
    box((0.42, 0.42, 0.4), (0, 0, 1.32), "GLOW", 0.03)
    if K.LOD < 2:
        for sx in (-1, 1):
            for sy in (-1, 1):
                box((0.08, 0.08, 0.42), (sx * 0.2, sy * 0.2, 1.32), "STONE", 0)
    box((0.9, 0.9, 0.3), (0, 0, 1.67), "STONE_D", 0.06, taper=(0.3, 0.3))
    sphere(0.1, (0, 0, 1.88), "STONE", seg=S_SM)


def build_bamboo():                                             # бамбук, 3,6 м
    for i, (x, y, h) in enumerate(((0, 0, 3.6), (0.3, 0.15, 3.0), (-0.28, 0.1, 3.2), (0.1, -0.3, 2.5), (-0.15, -0.25, 2.8))[:(5, 4, 3)[K.LOD]]):
        tube((x, y, 0.01), (x * 1.3, y * 1.3, h), 0.07, ("GREEN", "LEAF")[i % 2], sides=(6, 5, 4))
        if K.LOD < 2:
            for z in (0.9, 1.8, 2.6):
                if z < h:
                    cyl(0.085, 0.085, 0.05, (x * (1 + 0.3 * z / h), y * (1 + 0.3 * z / h), z), "GREEN", sides=(6, 5, 4))
        for j in range((3, 2, 1)[K.LOD]):
            sphere(0.12, (0, 0, 0), "LEAF", (2.6, 0.6, 0.25), T3(x * 1.3, y * 1.3, h - 0.2 - j * 0.3) @ RZ(j * 130 + i * 50) @ RY(25) @ T3(0.3, 0, 0), seg=S_SM)


def build_pond():                                               # ставок із коропами Ø 3,4
    cyl(1.5, 1.5, 0.08, (0, 0, 0.04), "WATER", tile="WATERK", sides=(16, 12, 8))
    n = (11, 8, 6)[K.LOD]
    for i in range(n):
        a = i * 2 * math.pi / n
        blob(0.3 * (11 / n) ** 0.5, (1.5 * math.cos(a), 1.5 * math.sin(a), 0.29 * (11 / n) ** 0.5), ("STONE", "STONE_D")[i % 2], (1.1, 1.1, 0.75), RZ(math.degrees(a) + i * 20), 0.1, sub=(1, 1, 1))
    if K.LOD < 2:
        for x, y in ((0.6, 0.5), (-0.7, -0.3), (0.1, -0.8)):
            cyl(0.2, 0.2, 0.02, (x, y, 0.09), "GREEN", sides=(8, 6, 5))
        sphere(0.08, (0.6, 0.5, 0.14), "PINK", (1, 1, 0.7), seg=S_SM)


def build_rockgarden():                                         # сад каміння 3,4 × 2,4
    box((3.4, 2.4, 0.16), (0, 0, 0.08), "DARKWOOD", 0.04)
    box((3.1, 2.1, 0.04), (0, 0, 0.17), "SAND", 0, "RAKE", (0, 0, 1))
    for x, y, r_, k in ((-0.85, 0.15, 0.36, "STONE_D"), (0.95, -0.15, 0.3, "STONE"), (1.2, 0.2, 0.18, "STONE_D")):
        blob(r_, (x, y, 0.17 + r_ * 0.7), k, (1, 0.9, 1.0), jitter=0.12, sub=(1, 1, 1))
    if K.LOD < 2:
        sphere(0.14, (-0.6, -0.1, 0.24), "GREEN", (1.6, 1.3, 0.5), seg=S_SM)                 # мох


def build_bench():                                              # лава з подушкою 1,9 × 0,6 × 0,55
    box((1.9, 0.6, 0.1), (0, 0, 0.42), "DARKWOOD", 0.035)
    for sx in (-1, 1):
        box((0.14, 0.5, 0.38), (sx * 0.72, 0, 0.19), "DARKWOOD", 0.04)
    box((1.3, 0.46, 0.1), (0, 0, 0.5), "TORII", 0.045)


def build_fence():                                              # бамбуковий паркан, секція 3,0 × 1,3; стикується по X
    for sx in (-1, 1):
        tube((sx * 1.42, 0, 0), (sx * 1.42, 0, 1.3), 0.08, "DARKWOOD", sides=(8, 6, 4))
    for z in (0.3, 1.0):
        tube((-1.42, 0, z), (1.42, 0, z), 0.05, "GREEN", sides=(6, 5, 4))
    n = (9, 7, 5)[K.LOD]
    for i in range(n):
        x = -1.2 + 2.4 * i / (n - 1)
        tube((x, -0.05, 0.02), (x, -0.05, 1.15 + 0.06 * (i % 2)), 0.055 * (9 / n) ** 0.5, ("LEAF", "GREEN")[i % 2], sides=(6, 5, 4))


def build_paper_lantern():                                      # паперовий ліхтар на стовпі, 3,0 м
    cyl(0.26, 0.2, 0.18, (0, 0, 0.09), "STONE_D", sides=(10, 8, 6))
    box((0.16, 0.16, 2.8), (0, 0, 1.5), "DARKWOOD", 0.04)
    box((1.0, 0.12, 0.12), (0.36, 0, 2.8), "DARKWOOD", 0.03)
    tube((0.74, 0, 2.76), (0.74, 0, 2.5), 0.015, "DARK", sides=(4, 4, 3))
    cyl(0.14, 0.14, 0.06, (0.74, 0, 2.48), "DARK", sides=(10, 8, 6))
    sphere(0.3, (0.74, 0, 2.14), "LANT", (1, 1, 1.15), seg=((12, 8), (10, 6), (6, 4)))
    cyl(0.14, 0.14, 0.06, (0.74, 0, 1.8), "DARK", sides=(10, 8, 6))
    if K.LOD < 2:
        tube((0.74, 0, 1.78), (0.74, 0, 1.56), 0.03, "GOLD", sides=(5, 4, 3))


def build_bonsai():                                             # бонсай на столику, 1,3 м
    box((0.7, 0.5, 0.08), (0, 0, 0.46), "DARKWOOD", 0.03)
    for sx in (-1, 1):
        box((0.08, 0.42, 0.42), (sx * 0.28, 0, 0.21), "DARKWOOD", 0.02)
    box((0.5, 0.34, 0.16), (0, 0, 0.58), "TORII", 0.05, taper=(1.15, 1.15))
    tube((0, 0, 0.64), (0.14, 0, 0.9), 0.05, "DARKWOOD", sides=(6, 5, 4)); tube((0.14, 0, 0.9), (-0.08, 0, 1.1), 0.04, "DARKWOOD", sides=(6, 5, 4))
    for x, z, r_ in ((-0.12, 1.18, 0.2), (0.26, 0.98, 0.16), (-0.24, 0.92, 0.13)):
        sphere(r_, (x, 0, z), "GREEN", (1.3, 1.1, 0.6), seg=((8, 5), (6, 4), (5, 3)))


def build_shrine():                                             # маленька капличка 1,8 × 1,6 × 2,5
    box((1.4, 1.2, 0.5), (0, 0, 0.25), "STONE_D", 0.08)
    box((1.0, 0.8, 0.14), (0, 0, 0.57), "STONE", 0.04)
    box((0.8, 0.6, 0.9), (0, 0, 1.09), "TORII", 0.04)
    box((0.44, 0.06, 0.6), (0, -0.31, 1.04), "DARK", 0.02)
    box((1.5, 1.3, 0.2), (0, 0, 1.62), "ROOF", 0.06, "ROOFT", "sides", taper=(0.8, 0.8))
    box((1.0, 0.9, 0.6), (0, 0, 2.0), "ROOF", 0.06, taper=(0.5, 0.08))
    if K.LOD < 2:
        sphere(0.09, (0, 0, 2.34), "GOLD", seg=S_SM)
        cyl(0.08, 0.1, 0.12, (0.3, -0.5, 0.7), "WHITE", sides=(8, 6, 5))


def build_signpost():                                           # вказівник 1,3 × 2,6
    cyl(0.24, 0.18, 0.16, (0, 0, 0.08), "STONE_D", sides=(10, 8, 6))
    box((0.16, 0.16, 2.4), (0, 0, 1.3), "DARKWOOD", 0.04)
    box((0.3, 0.3, 0.1), (0, 0, 2.52), "ROOF", 0.03, taper=(0.3, 0.3))
    box((1.0, 0.08, 0.3), (0.36, -0.1, 2.0), "WOOD", 0.03, rot=RZ(8))
    box((1.0, 0.08, 0.3), (-0.36, -0.1, 1.55), "TORII", 0.03, rot=RZ(-8))


def build_teatable():                                           # чайний столик із подушками 2,2 × 1,4
    box((1.2, 0.8, 0.08), (0, 0, 0.36), "DARKWOOD", 0.03)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box((0.1, 0.1, 0.32), (sx * 0.5, sy * 0.3, 0.16), "DARKWOOD", 0.02)
    for sx, k in ((-1, "TORII"), (1, "PINK")):
        box((0.5, 0.5, 0.12), (sx * 0.95, 0, 0.06), k, 0.05)
    sphere(0.14, (0, 0, 0.5), "ROOF", (1, 1, 0.8), seg=((10, 6), (8, 4), (6, 3)))
    if K.LOD < 2:
        tube((0.12, 0, 0.5), (0.26, 0, 0.56), 0.025, "ROOF", sides=(5, 4, 3))
        for sx in (-1, 1):
            cyl(0.045, 0.055, 0.07, (sx * 0.34, 0.14, 0.435), "WHITE", sides=(8, 6, 5))


MODELS = [("TeaHouse", build_teahouse, 3), ("Torii", build_torii, 3), ("SakuraTree_A", build_sakura(1.0, 4, 2.0), 3), ("SakuraTree_B", build_sakura(-0.7, 3, 1.5), 3),
          ("StoneLantern", build_stone_lantern, 3), ("Bamboo", build_bamboo, 3), ("KoiPond", build_pond, 3), ("RockGarden", build_rockgarden, 3),
          ("Bench", build_bench, 3), ("BambooFence", build_fence, 3), ("PaperLantern", build_paper_lantern, 3), ("Bonsai", build_bonsai, 3),
          ("Shrine", build_shrine, 3), ("Signpost", build_signpost, 3), ("TeaTable", build_teatable, 3)]



# ----------------------------- ДРУГІ ВАРІАНТИ (_B) -------------------------
def build_teahouse_b():                                         # двоярусна альтанка-пагода 4,6 × 4,6 × 6,0
    box((3.8, 3.8, 0.4), (0, 0, 0.2), "STONE_D", 0.06)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box((0.24, 0.24, 2.2), (sx * 1.5, sy * 1.5, 1.5), "TORII", 0.05)
    box((2.6, 2.6, 2.0), (0, 0, 1.4), "CREAM", 0.03, "SHOJI", "sides")
    box((4.8, 4.8, 0.4), (0, 0, 2.8), "TORII", 0.1, taper=(0.74, 0.74))
    box((2.0, 2.0, 1.2), (0, 0, 3.6), "CREAM", 0.03, "SHOJI", "sides")
    box((3.6, 3.6, 0.4), (0, 0, 4.4), "TORII", 0.1, taper=(0.72, 0.72))
    box((2.2, 2.2, 1.0), (0, 0, 5.05), "ROOF", 0.08, taper=(0.1, 0.1))
    if K.LOD < 2:
        sphere(0.14, (0, 0, 5.64), "GOLD", seg=S_SM)


def build_stone_lantern_b():                                    # низький широкий ліхтар на трьох ніжках, 1,1 м
    for a in (90, 210, 330):
        cyl(0.09, 0.07, 0.4, (0.26 * math.cos(math.radians(a)), 0.26 * math.sin(math.radians(a)), 0.2), "STONE_D", sides=(6, 5, 4))
    cyl(0.44, 0.44, 0.1, (0, 0, 0.45), "STONE", sides=(8, 8, 6))
    box((0.4, 0.4, 0.3), (0, 0, 0.65), "GLOW", 0.03)
    box((1.2, 1.2, 0.26), (0, 0, 0.93), "STONE_D", 0.07, taper=(0.3, 0.3))
    sphere(0.09, (0, 0, 1.1), "STONE", seg=S_SM)


def build_fence_b():                                            # червоні поручні, секція 3,0 × 1,0; стикується по X
    for sx in (-1, 0, 1):
        box((0.18, 0.18, 1.0), (sx * 1.41, 0, 0.5), "TORII", 0.04)
        box((0.26, 0.26, 0.1), (sx * 1.41, 0, 1.02), "DARK", 0.03)
    for z in (0.4, 0.8):
        box((2.8, 0.1, 0.12), (0, 0, z), "TORII", 0.035)


def build_paper_lantern_b():                                    # гірлянда з трьох білих ліхтариків між стовпчиками 3,0 × 2,4
    for sx in (-1, 1):
        box((0.14, 0.14, 2.3), (sx * 1.4, 0, 1.15), "DARKWOOD", 0.035)
    tube((-1.4, 0, 2.2), (0, 0, 2.0), 0.02, "DARK", sides=(4, 4, 3)); tube((0, 0, 2.0), (1.4, 0, 2.2), 0.02, "DARK", sides=(4, 4, 3))
    for i, x in enumerate((-0.8, 0, 0.8)):
        z = 1.72 + 0.1 * abs(x)
        sphere(0.22, (x, 0, z), ("GLOW", "LANT", "GLOW")[i], (1, 1, 1.15), seg=((10, 6), (8, 4), (6, 3)))
        if K.LOD < 2:
            cyl(0.1, 0.1, 0.05, (x, 0, z + 0.25), "DARK", sides=(8, 6, 5))


def build_bonsai_b():                                           # сосна-бонсай у круглому горщику, 1,0 м
    cyl(0.3, 0.36, 0.2, (0, 0, 0.1), "STONE_D", sides=(10, 8, 6))
    tube((0, 0, 0.18), (-0.12, 0, 0.5), 0.06, "DARKWOOD", sides=(6, 5, 4)); tube((-0.12, 0, 0.5), (0.16, 0, 0.78), 0.045, "DARKWOOD", sides=(6, 5, 4))
    for x, z, r_ in ((0.2, 0.9, 0.24), (-0.3, 0.6, 0.18), (0.42, 0.62, 0.14)):
        sphere(r_, (x, 0, z), "GREEN", (1.3, 1.1, 0.55), seg=((8, 5), (6, 4), (5, 3)))


MODELS += [("TeaHouse_B", build_teahouse_b, 3), ("StoneLantern_B", build_stone_lantern_b, 3), ("BambooFence_B", build_fence_b, 3), ("PaperLantern_B", build_paper_lantern_b, 3), ("Bonsai_B", build_bonsai_b, 3)]


# ----------------------------- ДОДАТКОВІ МОДЕЛІ ---------------------------
def build_yatai():                                              # ятка з їжею 3,0 × 2,0 × 3,0
    box((2.6, 1.0, 0.9), (0, 0, 0.45), "DARKWOOD", 0.06); box((2.8, 1.2, 0.1), (0, 0, 0.94), "WOOD", 0.035)
    for sx in (-1, 1):
        for sy in (-0.5, 0.5):
            box((0.14, 0.14, 2.3), (sx * 1.25, sy, 1.15), "TORII", 0.035)
    box((3.2, 2.0, 0.3), (0, 0, 2.4), "ROOF", 0.08, "ROOFT", "sides", taper=(0.8, 0.8)); box((2.2, 1.2, 0.5), (0, 0, 2.76), "ROOF", 0.08, taper=(0.5, 0.1))
    for i in range((3, 3, 2)[K.LOD]):
        box((0.5, 0.03, 0.5), (-0.8 + i * 0.8, -0.56, 1.98), ("TORII", "WHITE", "TORII")[i], 0)               # шторки-норен
    if K.LOD < 2:
        for i in range(3):
            cyl(0.1, 0.13, 0.12, (-0.7 + i * 0.7, -0.2, 1.05), "WHITE", sides=(8, 6, 5)); sphere(0.09, (-0.7 + i * 0.7, -0.2, 1.12), ("PINK", "LEAF", "WHITE")[i], (1, 1, 0.5), seg=S_SM)
        sphere(0.2, (1.25, -0.72, 2.0), "LANT", (1, 1, 1.2), seg=S_SM)


def build_parasol():                                            # червона парасоля з лавою 2,6 × 2,6 × 2,8
    cyl(0.2, 0.16, 0.14, (0, 0, 0.07), "STONE_D", sides=(8, 6, 5)); tube((0, 0, 0.1), (0, 0, 2.6), 0.04, "DARKWOOD", sides=(6, 5, 4))
    cyl(1.3, 0.06, 0.5, (0, 0, 2.5), "TORII", sides=(12, 8, 6))
    sphere(0.07, (0, 0, 2.78), "GOLD", seg=S_SM)
    box((1.4, 0.5, 0.1), (0, -0.7, 0.42), "TORII", 0.04)
    for sx in (-1, 1):
        box((0.12, 0.44, 0.38), (sx * 0.55, -0.7, 0.19), "DARKWOOD", 0.03)


def build_basin():                                              # камʼяна чаша з бамбуковим жолобом 1,4 × 1,2 × 1,1
    blob(0.5, (0, 0, 0.36), "STONE_D", (1.1, 1.0, 0.7), jitter=0.08, sub=(2, 1, 1))
    cyl(0.3, 0.3, 0.03, (0, 0, 0.68), "WATER", sides=(10, 8, 6))
    tube((0.6, 0, 0), (0.6, 0, 1.0), 0.05, "GREEN", sides=(6, 5, 4)); tube((0.66, 0, 0.9), (0.12, 0, 0.8), 0.04, "LEAF", sides=(6, 5, 4))
    if K.LOD < 2:
        tube((-0.3, -0.3, 0.7), (0.1, -0.36, 0.74), 0.02, "WOOD", sides=(4, 4, 3)); cyl(0.05, 0.06, 0.08, (0.14, -0.36, 0.74), "WOOD", sides=(6, 5, 4))


def build_koinobori():                                          # щогла з коропами-вітровказами, 4,6 м
    cyl(0.26, 0.2, 0.18, (0, 0, 0.09), "STONE_D", sides=(10, 8, 6)); tube((0, 0, 0.1), (0, 0, 4.5), 0.05, "DARKWOOD", sides=(6, 5, 4))
    sphere(0.1, (0, 0, 4.56), "GOLD", seg=S_SM)
    for i, k in enumerate(("TORII", "WATER", "PINK")):
        z = 4.0 - i * 0.8
        sphere(1.0, (0, 0, 0), k, (0.6 - i * 0.06, 0.16, 0.2 - i * 0.02), T3(0.66 - i * 0.06, 0, z) @ RY(-6), seg=((10, 6), (8, 4), (6, 3)))
        if K.LOD < 2:
            sphere(0.05, (0.2, -0.13, z + 0.04), "WHITE", seg=S_SM); sphere(0.02, (0.2, -0.17, z + 0.04), "DARK", seg=S_SM)
            box((0.2, 0.02, 0.3), (1.26 - i * 0.12, 0, z - 0.02), k, 0, taper=(1, 1))


def build_stones():                                             # доріжка з каменів 3,0 × 1,0
    n = (5, 5, 3)[K.LOD]
    for i in range(n):
        sphere(0.34 * (5 / n) ** 0.5, (-1.2 + 2.4 * i / (n - 1), (0.14, -0.14)[i % 2], 0.08 * (5 / n) ** 0.5), ("STONE", "STONE_D")[i % 2], (1, 0.85, 0.22), RZ(i * 37), seg=((10, 4), (8, 3), (6, 3)))


def build_cat():                                                # статуя кота-талісмана, 1,4 м
    cyl(0.4, 0.44, 0.16, (0, 0, 0.08), "TORII", sides=(10, 8, 6))
    sphere(0.4, (0, 0, 0.56), "WHITE", (1, 0.9, 1.05)); sphere(0.33, (0, -0.02, 1.08), "WHITE", (1.1, 0.95, 0.9), seg=((12, 8), (10, 6), (6, 4)))
    for s in (-1, 1):
        cyl(0.11, 0.01, 0.2, (s * 0.2, 0, 1.4), "WHITE", sides=(6, 5, 4)); sphere(0.05, (s * 0.13, -0.3, 1.14), "DARK", (1, 0.5, 1.2), seg=S_SM)
    sphere(0.04, (0, -0.33, 1.04), "PINK", seg=S_SM)
    tube((0.34, -0.1, 0.8), (0.42, -0.16, 1.3), 0.08, "WHITE", sides=(6, 5, 4)); sphere(0.1, (0.42, -0.16, 1.34), "WHITE", seg=S_SM)   # піднята лапа
    cyl(0.34, 0.34, 0.07, (0, -0.01, 0.84), "TORII", sides=(10, 8, 6))
    if K.LOD < 2:
        sphere(0.08, (0, -0.33, 0.8), "GOLD", seg=S_SM)


def build_belltower():                                          # дзвіниця 2,6 × 2,6 × 4,2
    box((2.4, 2.4, 0.4), (0, 0, 0.2), "STONE_D", 0.06)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box((0.24, 0.24, 2.4), (sx * 0.9, sy * 0.9, 1.6), "TORII", 0.05)
    box((3.2, 3.2, 0.36), (0, 0, 2.98), "ROOF", 0.1, "ROOFT", "sides", taper=(0.76, 0.76)); box((1.8, 1.8, 0.9), (0, 0, 3.6), "ROOF", 0.08, taper=(0.1, 0.1))
    cyl(0.36, 0.5, 0.8, (0, 0, 1.9), "GOLD", sides=(12, 8, 6)); sphere(0.36, (0, 0, 2.3), "GOLD", (1, 1, 0.6), seg=((10, 6), (8, 4), (6, 3)))
    if K.LOD < 2:
        tube((-0.9, -0.5, 1.9), (-0.2, -0.5, 1.9), 0.07, "DARKWOOD", sides=(6, 5, 4))


def build_planter():                                            # грядка чайних кущів 3,0 × 1,2 × 0,8; стикується по X
    box((3.0, 1.2, 0.2), (0, 0, 0.1), "DARKWOOD", 0.04)
    n = (4, 4, 2)[K.LOD]
    for i in range(n):
        blob(0.42 * (4 / n) ** 0.5, (-1.1 + 2.2 * i / (n - 1), 0, 0.2 + 0.3 * (4 / n) ** 0.5), ("GREEN", "LEAF")[i % 2], (1, 1.1, 0.8), jitter=0.06, sub=(1, 1, 1))


MODELS += [("Yatai", build_yatai, 3), ("Parasol", build_parasol, 3), ("WaterBasin", build_basin, 3), ("Koinobori", build_koinobori, 3), ("SteppingStones", build_stones, 3), ("CatStatue", build_cat, 3), ("BellTower", build_belltower, 3), ("TeaPlanter", build_planter, 3)]

def scene(put, slab, flat):                                     # сценка: сад біля чайного будиночка
    slab("PV_Grass", (40, 30, 0.1), (0, 0, -0.05), flat("PV_GrassMat", (0.58, 0.84, 0.54)))
    slab("PV_Path", (3.0, 30, 0.1), (0, 0, -0.03), flat("PV_PathMat", (0.80, 0.78, 0.72)))
    put("TeaHouse_LOD0", (-6.0, 5.4, 0), 15); put("Torii_LOD0", (0, 3.4, 0)); put("Shrine_LOD0", (5.4, 6.6, 0), -15)
    for i, (x, y, n) in enumerate(((-10.6, 1.4, "A"), (3.6, 9.0, "B"), (9.2, 4.6, "A"), (-3.0, 9.4, "B"), (10.6, -2.0, "B"), (-11.0, -4.6, "A"))):
        put("SakuraTree_%s_LOD0" % n, (x, y, 0), i * 60)
    for i in range(3):
        put("BambooFence_LOD0", (-9.2 + i * 3, -6.8, 0)); put("BambooFence_LOD0", (3.2 + i * 3, -6.8, 0))
    put("StoneLantern_LOD0", (-1.9, 0.6, 0)); put("StoneLantern_LOD0", (1.9, 0.6, 0)); put("PaperLantern_LOD0", (-1.9, -3.6, 0)); put("PaperLantern_LOD0", (1.9, -3.6, 0), 180)
    put("KoiPond_LOD0", (5.6, -0.6, 0)); put("RockGarden_LOD0", (-5.6, -1.2, 0), 10); put("Bench_LOD0", (5.4, -3.6, 0), 180); put("TeaTable_LOD0", (-6.4, -4.4, 0), 20)
    put("Bamboo_LOD0", (8.8, 8.4, 0)); put("Bamboo_LOD0", (10.0, 7.4, 0), 70); put("Bamboo_LOD0", (-11.4, 7.0, 0), 30); put("Bonsai_LOD0", (-3.0, 3.0, 0), 20); put("Signpost_LOD0", (1.9, -1.4, 0), -20)
    put("TeaHouse_B_LOD0", (-12.6, -0.6, 0), 30); put("StoneLantern_B_LOD0", (4.2, 2.2, 0)); put("PaperLantern_B_LOD0", (0, -5.6, 0)); put("Bonsai_B_LOD0", (7.6, -3.4, 0))
    for i in range(2):
        put("BambooFence_B_LOD0", (-13.6, -5.4 + i * 3, 0), 90)
    put("Yatai_LOD0", (9.8, 0.8, 0), -70); put("BellTower_LOD0", (-9.6, 6.6, 0)); put("Parasol_LOD0", (-9.0, -4.6, 0), 20); put("Koinobori_LOD0", (3.2, 3.6, 0))
    put("WaterBasin_LOD0", (-3.4, 0.4, 0)); put("CatStatue_LOD0", (3.6, -5.4, 0)); put("SteppingStones_LOD0", (5.6, 2.6, 0), 30); put("TeaPlanter_LOD0", (8.6, -6.0, 0)); put("TeaPlanter_LOD0", (11.6, -6.0, 0))
    return (3.0, -24.0, 13.0), (-1.0, 0.6, 1.0), 30


K.setup("SakuraIsle", SW, TILES, seed=89)
paint_atlas()
K.build(MODELS)
K.preview(scene, __file__)
