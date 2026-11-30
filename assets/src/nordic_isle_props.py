# ============================================================================
#  ІнфоКвест · набір NordicIsle — зимовий острів (нордичний: сніг, лід, дерево, червоний акцент)
#  15 моделей у «пухкому» мультяшному стилі, три рівні деталізації (SM_NordicIsle_<Імʼя>_LOD0/1/2):
#    Cabin (хатинка зі сніговим дахом), FirTree_A, FirTree_B, Snowman, Igloo, Sled, SnowPile, IceRock,
#    Lantern, Fence (секція 3 м), Woodpile, Campfire, CocoaStall (ятка з какао), Signpost, IceHole (ополонка з вудкою)
#  Blender 4.5 LTS:  blender -b --factory-startup -P assets/src/nordic_isle_props.py [-- --preview]
#  Один матеріал MAT_NordicIsle_Atlas, атлас 1024 px: T_NordicIsle_BC, T_NordicIsle_E (світяться вікна хатинки,
#  ліхтар, вогнище, гірлянда ятки). Палітра — з docs/tz-modeli.md §1. Тексту в текстурах немає.
#  Імʼя набору NordicIsle, а не Nordic: префікс «Nordic_» експортер зрізає, а id у грі мають бути унікальні.
#  Спільний каркас — assets/src/iqkit.py, має лежати поруч.
# ============================================================================
import bpy, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iqkit as K
from iqkit import noise, canvas, put, grid, rect, circ, line, shade, c3, box, cyl, sphere, blob, dome, tube, RX, RY, RZ, T3

SW = {"SNOW": (0.96, 0.98, 1.0), "ICE": (0.60, 0.85, 0.96), "ICE_D": (0.38, 0.68, 0.92), "FIR": (0.30, 0.62, 0.66),
      "FIR_D": (0.20, 0.48, 0.54), "WOOD": (0.55, 0.37, 0.24), "WOOD_L": (0.82, 0.62, 0.40), "RED": (0.90, 0.20, 0.16),
      "YELLOW": (1.0, 0.80, 0.08), "GLOW": (1.0, 0.86, 0.46), "DARK": (0.22, 0.24, 0.30), "ORANGE": (0.97, 0.50, 0.12),
      "STONE": (0.62, 0.66, 0.72), "BLUE": (0.10, 0.46, 0.95), "FLAME": (1.0, 0.58, 0.12), "WHITE": (0.95, 0.95, 0.93)}
TILES = {"LOGS": (0, 64, 256, 128), "WINDOW": (256, 64, 128, 128), "DOOR": (384, 64, 128, 128), "ICEBLOCK": (512, 64, 256, 128)}
S_SM = ((8, 5), (6, 4), (5, 3))


def paint_atlas():
    K.glow_swatch("GLOW"); K.glow_swatch("FLAME"); K.glow_swatch("YELLOW", 0.6)
    T = canvas("LOGS", SW["WOOD"], 0.10, 4)                      # зруб: колоди
    for r_ in range(4):
        y = r_ * 32
        T[y:y + 32] *= np.concatenate([np.linspace(0.78, 1.16, 12), np.linspace(1.16, 0.74, 20)]).astype(np.float32)[:, None, None]
        T[y:y + 2] *= 0.6
    put("LOGS", T * (0.95 + 0.08 * noise(128, 256, 3)))

    T = canvas("WINDOW", SW["WOOD_L"], 0.04)                     # тепле вікно
    G = np.zeros_like(T)
    for U in (T, G):
        rect(U, 16, 16, 112, 112, (1.0, 0.86, 0.46)); rect(U, 16, 16, 112, 40, (1.0, 0.94, 0.66))
    rect(T, 60, 16, 68, 112, SW["WOOD_L"]); rect(T, 16, 60, 112, 68, SW["WOOD_L"]); rect(G, 60, 16, 68, 112, (0, 0, 0)); rect(G, 16, 60, 112, 68, (0, 0, 0))
    rect(T, 8, 108, 120, 122, SW["SNOW"])
    put("WINDOW", T, glow_img=G)

    T = canvas("DOOR", SW["RED"], 0.05)                          # червоні двері
    T[:, (np.arange(128) % 32) < 2] *= 0.7
    T[:4] *= 0.7; T[-4:] *= 0.7; T[:, :4] *= 0.7; T[:, -4:] *= 0.7
    circ(T, 100, 68, 7, SW["YELLOW"]); rect(T, 44, 20, 84, 50, SW["YELLOW"]); rect(T, 48, 24, 80, 46, (1.0, 0.92, 0.6))
    put("DOOR", shade(T))

    T = canvas("ICEBLOCK", SW["SNOW"], 0.03)                     # снігові блоки іглу
    for r_ in range(4):
        for c_ in range(-1, 5):
            x0 = c_ * 64 + (32 if r_ % 2 else 0)
            xa, xb = max(x0 + 2, 0), min(x0 + 62, 256)
            if xb > xa:
                T[r_ * 32 + 2:r_ * 32 + 30, xa:xb] = c3(SW["SNOW"]) * (0.93, 0.97, 1.0)
                T[r_ * 32 + 26:r_ * 32 + 30, xa:xb] = c3(SW["ICE"])
    Y, X = grid(T)
    T[(Y % 32 < 2)] = c3(SW["ICE"])
    put("ICEBLOCK", T)


# ----------------------------- МОДЕЛІ ---------------------------------------
def snowcap(x, y, z, r_, k=0.45):
    sphere(r_, (x, y, z), "SNOW", (1, 1, k), seg=((10, 6), (8, 4), (6, 3)))


def build_cabin():                                              # хатинка 5,6 × 4,8 × 4,6
    box((5.0, 4.0, 2.6), (0, 0, 1.3), "WOOD", 0.1, "LOGS", "sides")
    box((5.7, 4.9, 1.9), (0, 0, 3.5), "RED", 0.1, taper=(1, 0.06))
    box((5.5, 4.0, 1.75), (0, 0, 3.72), "SNOW", 0.16, taper=(1, 0.08))                       # сніг на даху, з-під нього видно червоний край
    box((0.7, 0.7, 1.5), (1.5, 0.6, 4.2), "STONE", 0.08); snowcap(1.5, 0.6, 4.96, 0.52)
    box((1.15, 0.14, 1.95), (-1.0, -2.02, 0.98), "RED", 0.04, "DOOR")
    box((1.5, 0.7, 0.2), (-1.0, -2.3, 0.1), "WOOD_L", 0.05)
    box((1.1, 0.12, 1.1), (1.3, -2.02, 1.5), "WOOD_L", 0.03, "WINDOW")
    for sx in (-1, 1):
        box((0.12, 1.1, 1.1), (sx * 2.52, 0, 1.5), "WOOD_L", 0.03, "WINDOW", (sx, 0, 0))
    if K.LOD < 2:
        for x, y, r_ in ((2.4, -2.1, 0.7), (-2.6, -1.6, 0.6), (2.7, 1.9, 0.8), (-2.5, 2.0, 0.7)):
            dome(r_, (x, y, 0), "SNOW", (1.2, 1.0, 0.6), seg=((10, 4), (8, 3), (6, 3)))


def build_fir(tiers, h, r0):
    def f():                                                    # ялинка зі снігом
        cyl(r0 * 0.22, r0 * 0.16, h * 0.2, (0, 0, h * 0.1), "WOOD", sides=(8, 6, 5))
        for i in range(tiers):
            t = i / tiers
            z0, r_ = h * (0.16 + 0.78 * t), r0 * (1 - 0.62 * t)
            hh = h * (0.9 / tiers) * 1.25
            cyl(r_, r_ * 0.12, hh, (0, 0, z0 + hh / 2), ("FIR", "FIR_D")[i % 2], sides=(10, 8, 6))
            cyl(r_ * 0.74, r_ * 0.1, hh * 0.72, (0, 0, z0 + hh * 0.3 + hh * 0.36), "SNOW", sides=(10, 8, 6))   # снігова шапка ярусу
        dome(r0 * 0.9, (0, 0, 0), "SNOW", (1, 1, 0.22), seg=((10, 4), (8, 3), (6, 3)))
    return f


def build_snowman():                                            # сніговик 1,3 × 2,1
    sphere(0.6, (0, 0, 0.54), "SNOW", (1, 1, 0.9)); sphere(0.44, (0, 0, 1.2), "SNOW"); sphere(0.33, (0, 0, 1.74), "SNOW")
    cyl(0.07, 0.01, 0.34, (0, -0.44, 1.72), "ORANGE", RX(90), sides=(8, 6, 4))
    for s in (-1, 1):
        sphere(0.045, (s * 0.12, -0.3, 1.84), "DARK", seg=S_SM)
        tube((s * 0.36, 0, 1.3), (s * 0.85, -0.05, 1.6), 0.03, "WOOD", sides=(5, 4, 3))
    cyl(0.36, 0.36, 0.1, (0, 0, 1.48), "RED", sides=(12, 8, 6))
    cyl(0.26, 0.3, 0.3, (0, 0, 2.12), "RED", sides=(12, 8, 6)); cyl(0.36, 0.36, 0.05, (0, 0, 1.98), "RED", sides=(12, 8, 6))
    if K.LOD < 2:
        box((0.14, 0.06, 0.4), (0.22, -0.34, 1.3), "RED", 0.02)
        for z in (1.02, 1.22, 1.4):
            sphere(0.045, (0, -0.45 + (z - 1.02) * 0.08, z), "DARK", seg=S_SM)


def build_igloo():                                              # іглу Ø 3,4 × 1,7
    dome(1.7, (0, 0, 0), "SNOW", (1, 1, 0.95), tile="ICEBLOCK")
    box((1.3, 1.2, 1.1), (0, -1.6, 0.55), "SNOW", 0.32)
    box((0.8, 0.06, 0.8), (0, -2.21, 0.4), "DARK", 0)
    if K.LOD < 2:
        dome(0.5, (1.5, -1.3, 0), "SNOW", (1.2, 1, 0.5), seg=((10, 4), (8, 3), (6, 3)))


def build_sled():                                               # санки 0,7 × 1,5 × 0,5
    for s in (-1, 1):
        box((0.07, 1.4, 0.08), (s * 0.28, 0, 0.04), "RED", 0.025)
        tube((s * 0.28, -0.68, 0.05), (s * 0.28, -0.86, 0.34), 0.04, "RED", sides=(6, 5, 4))
        for y in (-0.4, 0.4):
            box((0.06, 0.08, 0.26), (s * 0.28, y, 0.2), "RED", 0.02)
    for i in range((4, 4, 1)[K.LOD]):
        n = (4, 4, 1)[K.LOD]
        box((0.14 if n > 1 else 0.6, 1.2, 0.05), (-0.225 + i * 0.15 if n > 1 else 0, 0.05, 0.345), "WOOD_L", 0.015)
    tube((-0.28, -0.86, 0.34), (0.28, -0.86, 0.34), 0.035, "RED", sides=(6, 5, 4))


def build_snowpile():                                           # кучугура 2,2 × 1,6 × 0,8
    dome(0.9, (0, 0, 0), "SNOW", (1.2, 0.9, 0.8)); dome(0.6, (0.8, 0.25, 0), "SNOW", (1.1, 1, 0.75), seg=((10, 4), (8, 3), (6, 3)))
    if K.LOD < 2:
        dome(0.45, (-0.75, -0.3, 0), "SNOW", (1.1, 1, 0.7), seg=((10, 4), (8, 3), (6, 3)))


def build_icerock():                                            # крижана брила, 1,8 м
    for i, (x, y, h, r_, tx, tz) in enumerate(((0, 0, 1.8, 0.42, 4, 0), (0.5, 0.1, 1.1, 0.3, 20, 100), (-0.45, 0.1, 0.9, 0.26, 22, -80), (0.05, -0.45, 0.7, 0.22, 26, 190))[:(4, 4, 3)[K.LOD]]):
        M = T3(x, y, r_ * math.sin(math.radians(tx))) @ RZ(tz) @ RX(tx)
        cyl(r_, r_ * 0.86, h * 0.62, (0, 0, 0), ("ICE", "ICE_D")[i % 2], M @ T3(0, 0, h * 0.31), sides=(6, 6, 5))
        cyl(r_ * 0.86, r_ * 0.2, h * 0.38, (0, 0, 0), ("ICE_D", "ICE")[i % 2], M @ T3(0, 0, h * 0.81), sides=(6, 6, 5))
    dome(0.8, (0, 0, 0), "SNOW", (1.3, 1.2, 0.3), seg=((10, 4), (8, 3), (6, 3)))


def build_lantern():                                            # ліхтар 0,7 × 2,6
    cyl(0.26, 0.2, 0.2, (0, 0, 0.1), "STONE", sides=(10, 8, 6))
    box((0.18, 0.18, 1.7), (0, 0, 1.0), "WOOD", 0.04)
    box((0.5, 0.5, 0.08), (0, 0, 1.86), "DARK", 0.03)
    box((0.38, 0.38, 0.46), (0, 0, 2.12), "GLOW", 0.05)
    if K.LOD < 2:
        for sx in (-1, 1):
            for sy in (-1, 1):
                box((0.05, 0.05, 0.5), (sx * 0.2, sy * 0.2, 2.12), "DARK", 0)
    box((0.62, 0.62, 0.22), (0, 0, 2.44), "RED", 0.04, taper=(0.3, 0.3)); snowcap(0, 0, 2.52, 0.26)


def build_fence():                                              # засніжений паркан, секція 3,0 × 1,2; стикується по X
    for sx in (-1, 1):
        box((0.22, 0.22, 1.05), (sx * 1.39, 0, 0.525), "WOOD", 0.045); snowcap(sx * 1.39, 0, 1.07, 0.19, 0.6)
    for z in (0.34, 0.74):
        tube((-1.3, 0, z), (1.3, 0, z), 0.08, "WOOD_L", sides=(8, 6, 4))
    if K.LOD < 2:
        box((2.3, 0.2, 0.08), (0, 0, 0.84), "SNOW", 0.035)


def build_woodpile():                                           # стос дров 1,8 × 0,9 × 1,2
    k = 0
    for row, n in enumerate((4, 3, 2)):
        for i in range(n):
            x = (i - (n - 1) / 2) * 0.42
            cyl(0.2, 0.2, 0.9, (x, 0, 0.2 + row * 0.35), ("WOOD", "WOOD_L")[k % 2], RX(90), sides=(8, 6, 5))
            if K.LOD < 2:
                cyl(0.14, 0.14, 0.92, (x, 0, 0.2 + row * 0.35), "WOOD_L", RX(90), sides=(8, 6, 5))
            k += 1
    box((1.0, 0.8, 0.14), (0, 0, 1.12), "SNOW", 0.06)


def build_campfire():                                           # вогнище Ø 1,5 × 1,0
    n = (8, 6, 5)[K.LOD]
    for i in range(n):
        a = i * 2 * math.pi / n
        blob(0.2, (0.58 * math.cos(a), 0.58 * math.sin(a), 0.16), "STONE", (1, 1, 0.8), RZ(math.degrees(a)), 0.08, sub=(1, 1, 1))
    for a in (20, 140, 260):
        cyl(0.08, 0.08, 0.8, (0, 0, 0), "WOOD", RZ(a) @ T3(0.12, 0, 0.26) @ RY(62), sides=(6, 5, 4))
    cyl(0.3, 0.02, 0.7, (0, 0, 0.5), "FLAME", sides=(8, 6, 5))
    cyl(0.17, 0.01, 0.5, (0.02, -0.02, 0.5), "YELLOW", sides=(8, 6, 5))
    if K.LOD < 2:
        cyl(0.14, 0.01, 0.4, (-0.16, 0.1, 0.36), "FLAME", sides=(6, 5, 4))


def build_stall():                                              # ятка з какао 3,0 × 2,2 × 3,2
    box((2.6, 1.0, 1.0), (0, -0.3, 0.5), "WOOD", 0.06, "LOGS", "sides")
    box((2.8, 1.2, 0.1), (0, -0.3, 1.04), "WOOD_L", 0.035)
    for sx in (-1, 1):
        for sy in (-0.8, 0.7):
            box((0.16, 0.16, 2.4), (sx * 1.25, sy, 1.2), "WOOD", 0.04)
    box((3.1, 2.3, 0.9), (0, -0.05, 2.78), "RED", 0.08, taper=(1, 0.1))
    box((2.9, 1.8, 0.8), (0, -0.05, 2.92), "SNOW", 0.14, taper=(1, 0.12))
    for i in range((3, 3, 2)[K.LOD]):
        cyl(0.11, 0.13, 0.2, (-0.7 + i * 0.7, -0.5, 1.19), "WHITE", sides=(8, 6, 5))
        if K.LOD < 2:
            sphere(0.1, (-0.7 + i * 0.7, -0.5, 1.3), "WOOD", (1, 1, 0.35), seg=S_SM)
    for i in range((7, 5, 0)[K.LOD]):                           # гірлянда вогників
        n = (7, 5, 1)[K.LOD]
        sphere(0.07, (-1.1 + 2.2 * i / (n - 1), -0.86, 2.26 - 0.1 * math.sin(math.pi * i / (n - 1))), ("GLOW", "YELLOW")[i % 2], seg=S_SM)


def build_signpost():                                           # вказівник 1,3 × 2,6
    cyl(0.24, 0.18, 0.16, (0, 0, 0.08), "STONE", sides=(10, 8, 6))
    box((0.16, 0.16, 2.4), (0, 0, 1.3), "WOOD", 0.04); snowcap(0, 0, 2.52, 0.16, 0.7)
    box((1.0, 0.08, 0.3), (0.36, -0.1, 2.0), "WOOD_L", 0.03, rot=RZ(8))
    box((1.0, 0.08, 0.3), (-0.36, -0.1, 1.55), "RED", 0.03, rot=RZ(-8))
    if K.LOD < 2:
        box((0.9, 0.12, 0.06), (0.36, -0.1, 2.17), "SNOW", 0.025, rot=RZ(8))


def build_icehole():                                            # ополонка з вудкою Ø 1,6
    cyl(0.8, 0.8, 0.06, (0, 0, 0.03), "ICE", sides=(14, 10, 6))
    cyl(0.42, 0.42, 0.065, (0, 0, 0.033), "BLUE", sides=(12, 8, 6))
    box((0.4, 0.4, 0.4), (0.5, 0.45, 0.2), "WOOD_L", 0.05)
    tube((0.5, 0.3, 0.42), (0.05, -0.05, 1.0), 0.025, "WOOD", sides=(5, 4, 3))
    tube((0.05, -0.05, 1.0), (0.02, -0.02, 0.08), 0.01, "DARK", sides=(4, 4, 3))
    if K.LOD < 2:
        sphere(0.06, (0.02, -0.02, 0.1), "RED", seg=S_SM)
        box((0.3, 0.2, 0.22), (-0.55, 0.4, 0.11), "RED", 0.04)


MODELS = [("Cabin", build_cabin, 3), ("FirTree_A", build_fir(4, 4.0, 1.3), 3), ("FirTree_B", build_fir(3, 2.6, 1.2), 3), ("Snowman", build_snowman, 3),
          ("Igloo", build_igloo, 3), ("Sled", build_sled, 3), ("SnowPile", build_snowpile, 3), ("IceRock", build_icerock, 3),
          ("Lantern", build_lantern, 3), ("Fence", build_fence, 3), ("Woodpile", build_woodpile, 3), ("Campfire", build_campfire, 3),
          ("CocoaStall", build_stall, 3), ("Signpost", build_signpost, 3), ("IceHole", build_icehole, 3)]



# ----------------------------- ДРУГІ ВАРІАНТИ (_B) -------------------------
def build_cabin_b():                                            # менша хатинка: синій дах, світлий зруб, дровітня збоку
    box((3.8, 3.4, 2.3), (0, 0, 1.15), "WOOD_L", 0.1, "LOGS", "sides")
    box((4.5, 4.2, 1.7), (0, 0, 3.1), "BLUE", 0.1, taper=(1, 0.06))
    box((4.3, 3.4, 1.55), (0, 0, 3.3), "SNOW", 0.16, taper=(1, 0.08))
    box((0.6, 0.6, 1.3), (-1.1, -0.5, 3.6), "STONE", 0.08); snowcap(-1.1, -0.5, 4.28, 0.46)
    box((1.05, 0.14, 1.8), (0.7, -1.72, 0.9), "BLUE", 0.05)
    box((1.0, 0.12, 1.0), (-0.8, -1.72, 1.4), "WOOD_L", 0.03, "WINDOW")
    box((1.5, 1.0, 1.3), (2.6, 0.4, 0.65), "WOOD", 0.06); box((1.8, 1.3, 0.3), (2.6, 0.4, 1.42), "SNOW", 0.1)
    if K.LOD < 2:
        sphere(0.06, (0.34, -1.82, 0.9), "YELLOW", seg=S_SM)


def build_snowman_b():                                          # малий сніговик із мітлою й синім ковпаком, 1,6 м
    sphere(0.5, (0, 0, 0.45), "SNOW", (1, 1, 0.9)); sphere(0.36, (0, 0, 1.05), "SNOW")
    cyl(0.06, 0.01, 0.28, (0, -0.4, 1.04), "ORANGE", RX(90), sides=(8, 6, 4))
    for s in (-1, 1):
        sphere(0.045, (s * 0.13, -0.31, 1.16), "DARK", seg=S_SM)
    cyl(0.3, 0.02, 0.5, (0, 0, 1.56), "BLUE", sides=(10, 8, 6)); sphere(0.08, (0, 0, 1.82), "SNOW", seg=S_SM)
    tube((0.4, 0, 0.6), (0.75, -0.05, 1.5), 0.03, "WOOD", sides=(5, 4, 3))
    cyl(0.16, 0.06, 0.34, (0.78, -0.06, 1.64), "WOOD_L", sides=(6, 5, 4))
    if K.LOD < 2:
        cyl(0.4, 0.4, 0.09, (0, 0, 0.82), "BLUE", sides=(12, 8, 6))


def build_lantern_b():                                          # низький камʼяний ліхтар зі сніговою шапкою, 1,2 м
    cyl(0.34, 0.3, 0.3, (0, 0, 0.15), "STONE", sides=(8, 8, 6))
    box((0.42, 0.42, 0.4), (0, 0, 0.5), "GLOW", 0.04)
    if K.LOD < 2:
        for sx in (-1, 1):
            for sy in (-1, 1):
                box((0.09, 0.09, 0.42), (sx * 0.2, sy * 0.2, 0.5), "STONE", 0)
    box((0.8, 0.8, 0.26), (0, 0, 0.83), "STONE", 0.06, taper=(0.4, 0.4)); snowcap(0, 0, 0.94, 0.34)


def build_fence_b():                                            # паркан із дощок, секція 3,0 × 1,2; стикується по X
    for sx in (-1, 1):
        box((0.2, 0.2, 1.1), (sx * 1.4, 0, 0.55), "WOOD", 0.045)
    n = (8, 8, 5)[K.LOD]
    for i in range(n):
        x = -1.14 + 2.28 * i / (n - 1)
        box((0.26 * (8 / n), 0.07, 0.9 + 0.08 * (i % 2)), (x, -0.03, 0.5 + 0.04 * (i % 2)), ("WOOD_L", "RED")[i % 4 == 3], 0.035)
    box((2.7, 0.24, 0.1), (0, 0, 1.0), "SNOW", 0.045)


def build_icerock_b():                                          # низька крижана гряда, 1,0 м
    for i, (x, y, h, r_) in enumerate(((-0.6, 0, 0.7, 0.4), (0.1, 0.1, 1.0, 0.46), (0.75, -0.05, 0.6, 0.36))):
        cyl(r_, r_ * 0.5, h, (x, y, h / 2), ("ICE", "ICE_D")[i % 2], sides=(6, 6, 5))
    dome(0.9, (0, 0, 0), "SNOW", (1.5, 1.0, 0.22), seg=((10, 4), (8, 3), (6, 3)))


MODELS += [("Cabin_B", build_cabin_b, 3), ("Snowman_B", build_snowman_b, 3), ("Lantern_B", build_lantern_b, 3), ("Fence_B", build_fence_b, 3), ("IceRock_B", build_icerock_b, 3)]


# ----------------------------- ДОДАТКОВІ МОДЕЛІ ---------------------------
def build_bench():                                              # засніжена лава 1,9 × 0,7 × 1,0
    box((1.9, 0.5, 0.1), (0, -0.05, 0.45), "WOOD_L", 0.035); box((1.9, 0.1, 0.5), (0, 0.24, 0.8), "WOOD_L", 0.035)
    for sx in (-1, 1):
        box((0.14, 0.6, 0.44), (sx * 0.78, 0, 0.22), "WOOD", 0.04); box((0.12, 0.12, 0.6), (sx * 0.78, 0.24, 0.72), "WOOD", 0.03)
    box((1.3, 0.3, 0.1), (0.2, -0.05, 0.53), "SNOW", 0.045)


def build_mailbox():                                            # поштова скринька на стовпчику, 1,4 м
    box((0.16, 0.16, 1.0), (0, 0, 0.5), "WOOD", 0.04)
    box((0.5, 0.7, 0.4), (0, 0, 1.16), "RED", 0.14); box((0.4, 0.04, 0.3), (0, -0.36, 1.14), "DARK", 0.03)
    box((0.04, 0.16, 0.3), (0.27, 0.1, 1.36), "YELLOW", 0.012); snowcap(0, 0, 1.36, 0.3, 0.4)


def build_skirack():                                            # лижі й палиці біля стійки 1,6 × 0,5 × 2,0
    for sx in (-1, 1):
        box((0.12, 0.12, 1.1), (sx * 0.7, 0.1, 0.55), "WOOD", 0.03)
    box((1.6, 0.1, 0.12), (0, 0.1, 1.0), "WOOD_L", 0.03)
    for i, k in enumerate(("RED", "BLUE", "YELLOW", "RED")[:(4, 4, 2)[K.LOD]]):
        box((0.11, 0.03, 1.9), (0, 0, 0), k, 0.012, rot=T3(-0.5 + i * 0.3, -0.08, 0.96) @ RX(-6))
    if K.LOD < 2:
        for x in (0.52, 0.62):
            tube((x, -0.06, 0.02), (x, 0.06, 1.3), 0.018, "DARK", sides=(4, 4, 3))


def build_barrels():                                            # дві бочки й ящик із рибою 1,8 × 1,0 × 1,0
    for x, y, s in ((-0.5, 0.1, 1.0), (0.15, -0.2, 0.8)):
        cyl(0.3 * s, 0.3 * s, 0.9 * s, (x, y, 0.45 * s), "WOOD", sides=(10, 8, 6))
        cyl(0.33 * s, 0.33 * s, 0.4 * s, (x, y, 0.45 * s), "WOOD_L", sides=(10, 8, 6))
        if K.LOD < 2:
            for z in (0.2, 0.7):
                cyl(0.335 * s, 0.335 * s, 0.05 * s, (x, y, z * s), "DARK", sides=(10, 8, 6))
        snowcap(x, y, 0.9 * s, 0.26 * s, 0.4)
    box((0.6, 0.45, 0.34), (0.75, 0.2, 0.17), "WOOD_L", 0.03)
    for i in range((3, 2, 1)[K.LOD]):
        sphere(1.0, (0.62 + i * 0.13, 0.2, 0.37), "ICE_D", (0.07, 0.2, 0.06), seg=S_SM)


def build_stump():                                              # пень із сокирою, 0,9 м
    cyl(0.42, 0.36, 0.5, (0, 0, 0.25), "WOOD", sides=(10, 8, 6)); cyl(0.33, 0.33, 0.02, (0, 0, 0.505), "WOOD_L", sides=(10, 8, 6))
    tube((0.05, 0, 0.5), (0.4, 0, 0.92), 0.03, "WOOD_L", sides=(5, 4, 3))
    box((0.26, 0.05, 0.2), (0, 0, 0), "STONE", 0.015, rot=T3(0.08, 0, 0.56) @ RY(40))
    dome(0.6, (0, 0, 0), "SNOW", (1.1, 1.1, 0.2), seg=((10, 4), (8, 3), (6, 3)))


def build_snowfort():                                           # снігова фортеця-стінка 3,0 × 0,9 × 1,3; стикується по X
    box((3.0, 0.8, 0.9), (0, 0, 0.45), "SNOW", 0.14, "ICEBLOCK", "sides")
    for i in range(4):
        box((0.5, 0.8, 0.36), (-1.125 + i * 0.75, 0, 1.06), "SNOW", 0.1)
    if K.LOD < 2:
        tube((1.3, 0, 1.2), (1.3, 0, 1.9), 0.025, "WOOD", sides=(4, 4, 3)); box((0.4, 0.02, 0.26), (1.1, 0, 1.76), "RED", 0)


def build_well():                                               # криниця з дашком 2,0 × 2,0 × 3,0
    cyl(0.9, 0.84, 0.8, (0, 0, 0.4), "STONE", sides=(12, 8, 6)); cyl(0.6, 0.6, 0.02, (0, 0, 0.81), "ICE_D", sides=(10, 8, 6))
    for sx in (-1, 1):
        box((0.18, 0.18, 2.3), (sx * 0.86, 0, 1.15), "WOOD", 0.045)
    box((2.4, 1.6, 0.7), (0, 0, 2.6), "RED", 0.08, taper=(1, 0.08)); box((2.2, 1.2, 0.6), (0, 0, 2.74), "SNOW", 0.12, taper=(1, 0.1))
    tube((-0.86, 0, 1.9), (0.86, 0, 1.9), 0.06, "WOOD_L", sides=(6, 5, 4))
    if K.LOD < 2:
        cyl(0.14, 0.17, 0.26, (0, 0, 1.2), "WOOD_L", sides=(8, 6, 5)); tube((0, 0, 1.9), (0, 0, 1.3), 0.015, "DARK", sides=(4, 4, 3))


def build_gate():                                               # деревʼяна брама 4,6 × 4,0; прохід 3,2 м
    for sx in (-1, 1):
        box((0.5, 0.5, 3.4), (sx * 1.9, 0, 1.7), "WOOD", 0.08, "LOGS", "sides"); snowcap(sx * 1.9, 0, 3.4, 0.4, 0.5)
    box((4.9, 0.6, 0.5), (0, 0, 3.1), "WOOD_L", 0.08)
    box((5.2, 1.0, 0.5), (0, 0, 3.6), "RED", 0.08, taper=(1, 0.1)); box((5.0, 0.7, 0.44), (0, 0, 3.72), "SNOW", 0.12, taper=(1, 0.12))
    if K.LOD < 2:
        box((0.36, 0.36, 0.4), (0, -0.2, 2.62), "GLOW", 0.05)


def build_lighthouse():                                         # маяк Ø 3,2 × 9,2: смугаста вежа, ліхтарна кімната на 7,5 м (гра ставить туди промінь)
    cyl(1.6, 1.5, 0.6, (0, 0, 0.3), "STONE", sides=(16, 10, 8))
    for i in range(4):
        r0, r1 = 1.3 - i * 0.09, 1.3 - (i + 1) * 0.09
        cyl(r0, r1, 1.5, (0, 0, 1.35 + i * 1.5), ("RED", "WHITE")[i % 2], sides=(16, 10, 8))
    cyl(1.35, 1.35, 0.2, (0, 0, 6.7), "DARK", sides=(16, 10, 8))
    cyl(0.72, 0.72, 1.3, (0, 0, 7.45), "GLOW", sides=(12, 8, 6))
    cyl(1.0, 0.06, 0.9, (0, 0, 8.55), "RED", sides=(12, 8, 6)); sphere(0.16, (0, 0, 9.04), "YELLOW", seg=S_SM)
    box((0.8, 0.16, 1.4), (0, -1.3, 1.3), "DARK", 0.06)
    if K.LOD < 2:
        cyl(1.12, 0.9, 0.22, (0, 0, 8.14), "SNOW", sides=(12, 8, 6))
        for i in range(6):                                      # стійки ліхтарної кімнати й перила
            a = math.radians(i * 60)
            box((0.1, 0.1, 1.3), (0.72 * math.cos(a), 0.72 * math.sin(a), 7.45), "DARK", 0)
            box((0.08, 0.08, 0.5), (1.28 * math.cos(a), 1.28 * math.sin(a), 7.05), "WHITE", 0)
        for z, r_ in ((2.3, 1.24), (3.9, 1.14)):                # віконця
            box((0.36, 0.1, 0.5), (0, -r_ + 0.02, z), "GLOW", 0.04)
    for a in (40, 170, 290):                                    # кучугури біля підніжжя
        dome(0.7, (1.5 * math.cos(math.radians(a)), 1.5 * math.sin(math.radians(a)), 0), "SNOW", (1.2, 1.0, 0.5), seg=((10, 4), (8, 3), (6, 3)))


MODELS += [("Bench", build_bench, 3), ("Mailbox", build_mailbox, 3), ("SkiRack", build_skirack, 3), ("Barrels", build_barrels, 3), ("Stump", build_stump, 3), ("SnowFort", build_snowfort, 3), ("Well", build_well, 3), ("Gate", build_gate, 3), ("Lighthouse", build_lighthouse, 3)]

def scene(put, slab, flat):                                     # сценка: зимове селище
    slab("PV_Snow", (40, 30, 0.1), (0, 0, -0.05), flat("PV_SnowMat", (0.86, 0.92, 0.98)))
    slab("PV_Path", (3.0, 30, 0.1), (0, 0, -0.03), flat("PV_PathMat", (0.72, 0.82, 0.92)))
    put("Cabin_LOD0", (-5.6, 5.0, 0), 15); put("CocoaStall_LOD0", (5.0, 5.4, 0), -15); put("Igloo_LOD0", (7.6, -1.4, 0), -40)
    for i, (x, y, n) in enumerate(((-10, 7.5, "A"), (-9.4, 2.6, "B"), (-1.8, 8.6, "A"), (1.8, 8.8, "B"), (9.6, 8.0, "A"), (11.0, 3.6, "B"), (-11.0, -2.4, "A"))):
        put("FirTree_%s_LOD0" % n, (x, y, 0), i * 40)
    for i in range(3):
        put("Fence_LOD0", (-9.2 + i * 3, -6.6, 0)); put("Fence_LOD0", (3.2 + i * 3, -6.6, 0))
    put("Lantern_LOD0", (-1.9, 3.4, 0)); put("Lantern_LOD0", (1.9, -2.6, 0)); put("Signpost_LOD0", (1.9, 1.4, 0), -20)
    put("Snowman_LOD0", (-3.0, -0.6, 0), 15); put("Sled_LOD0", (-4.6, -2.6, 0), 40); put("SnowPile_LOD0", (-7.4, -3.4, 0)); put("SnowPile_LOD0", (4.2, -4.6, 0), 80)
    put("Woodpile_LOD0", (-8.6, 4.0, 0), 80); put("Campfire_LOD0", (3.2, 1.6, 0)); put("IceRock_LOD0", (10.4, -4.6, 0)); put("IceHole_LOD0", (5.0, -3.2, 0))
    put("Cabin_B_LOD0", (-12.4, -1.0, 0), 60); put("Snowman_B_LOD0", (0.6, -4.6, 0), -15); put("Lantern_B_LOD0", (-1.9, -5.6, 0)); put("IceRock_B_LOD0", (8.6, -5.2, 0))
    for i in range(2):
        put("Fence_B_LOD0", (-13.4, -5.2 + i * 3, 0), 90)
    put("Gate_LOD0", (0, -8.2, 0)); put("Well_LOD0", (-9.4, -4.4, 0), 20); put("SnowFort_LOD0", (10.8, 0.6, 0), 80); put("Bench_LOD0", (3.4, 3.6, 0), 180)
    put("Mailbox_LOD0", (-3.4, 2.2, 0)); put("SkiRack_LOD0", (-8.4, 1.6, 0), 15); put("Barrels_LOD0", (7.6, 3.2, 0)); put("Stump_LOD0", (-10.8, 4.6, 0))
    return (3.0, -24.0, 13.0), (-1.0, 0.6, 1.0), 30


K.setup("NordicIsle", SW, TILES, seed=88)
paint_atlas()
K.build(MODELS)
K.preview(scene, __file__)
