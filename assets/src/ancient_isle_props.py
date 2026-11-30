# ============================================================================
#  ІнфоКвест · набір AncientIsle — античний острів (Давня Греція: мармур, теракота, олива, бронза)
#  15 моделей у «пухкому» мультяшному стилі, три рівні деталізації (SM_AncientIsle_<Імʼя>_LOD0/1/2):
#    Temple (храм із колонами), Column, Column_Broken, OwlStatue (сова на постаменті), Amphora_A, Amphora_B,
#    OliveTree, Cypress, Brazier (жаровня), Fountain, Bench, MosaicFloor, Arch, Pergola (з виноградом), Signpost
#  Blender 4.5 LTS:  blender -b --factory-startup -P assets/src/ancient_isle_props.py [-- --preview]
#  Один матеріал MAT_AncientIsle_Atlas, атлас 1024 px: T_AncientIsle_BC, T_AncientIsle_E (світиться полумʼя жаровні).
#  Палітра — з docs/tz-modeli.md §1. Тексту в текстурах немає.
#  Імʼя набору AncientIsle: префікс «Ancient_» експортер зрізає. Мармуровий місток — у наборі Bridges.
#  Спільний каркас — assets/src/iqkit.py, має лежати поруч.
# ============================================================================
import bpy, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iqkit as K
from iqkit import noise, canvas, put, grid, rect, circ, line, shade, c3, box, cyl, sphere, blob, dome, tube, RX, RY, RZ, T3

SW = {"MARBLE": (0.95, 0.92, 0.86), "MARBLE_D": (0.80, 0.77, 0.70), "TERRA": (0.77, 0.40, 0.25), "OLIVE": (0.52, 0.72, 0.38),
      "OLIVE_D": (0.38, 0.55, 0.32), "CYPRESS": (0.20, 0.46, 0.28), "BRONZE": (0.69, 0.48, 0.23), "GOLD": (1.0, 0.76, 0.16),
      "BLUE": (0.18, 0.42, 0.70), "WATER": (0.35, 0.72, 0.90), "TRUNK": (0.52, 0.42, 0.32), "FLAME": (1.0, 0.58, 0.12),
      "YELLOW": (1.0, 0.82, 0.14), "PURPLE": (0.50, 0.28, 0.62), "DARK": (0.22, 0.20, 0.20), "GRASS": (0.56, 0.78, 0.40)}
TILES = {"MEANDER": (0, 64, 256, 64), "MOSAIC": (256, 64, 128, 128), "WATERF": (384, 64, 128, 128)}
S_SM = ((8, 5), (6, 4), (5, 3))


def paint_atlas():
    K.glow_swatch("FLAME"); K.glow_swatch("YELLOW", 0.7)
    T = canvas("MEANDER", SW["MARBLE"], 0.03)                    # фриз: синій меандр
    rect(T, 0, 4, 256, 9, SW["BLUE"]); rect(T, 0, 55, 256, 60, SW["BLUE"])
    for i in range(8):
        x = i * 32
        for (x0, y0, x1, y1) in ((2, 16, 28, 21), (23, 16, 28, 48), (8, 43, 28, 48), (8, 28, 13, 48), (8, 28, 18, 33)):
            rect(T, x + x0, y0, x + x1, y1, SW["BLUE"])
    put("MEANDER", T)

    T = canvas("MOSAIC", SW["MARBLE"], 0.03)                     # мозаїка підлоги
    for a in (8, 112):
        rect(T, 8, a, 120, a + 8, SW["BLUE"]); rect(T, a, 8, a + 8, 120, SW["BLUE"])
    Y, X = grid(T)
    d = np.abs(X - 63.5) + np.abs(Y - 63.5)
    T[d < 36] = c3(SW["TERRA"]); T[d < 26] = c3(SW["MARBLE"]); T[d < 14] = c3(SW["BLUE"])
    circ(T, 63.5, 63.5, 6, SW["GOLD"])
    T[(X % 8 < 1) | (Y % 8 < 1)] *= 0.90
    put("MOSAIC", T)

    T = canvas("WATERF", SW["WATER"], 0.08, 20)                  # вода фонтана
    Y, X = grid(T)
    T[(np.hypot(X - 64, Y - 64) % 18) < 1.6] *= 1.25
    put("WATERF", T)


# ----------------------------- МОДЕЛІ ---------------------------------------
def column(x, y, z0, h, r_=0.26):
    """Колона: база, стовбур, капітель. 12 граней дають вигляд канелюр."""
    cyl(r_ * 1.45, r_ * 1.25, 0.16, (x, y, z0 + 0.08), "MARBLE_D", sides=(12, 8, 6))
    cyl(r_ * 1.05, r_ * 0.9, h - 0.4, (x, y, z0 + 0.16 + (h - 0.4) / 2), "MARBLE", sides=(12, 8, 6))
    box((r_ * 2.9, r_ * 2.9, 0.24), (x, y, z0 + h - 0.12), "MARBLE_D", 0.06, taper=(1.0, 1.0))


def build_temple():                                             # храм 6,6 × 5,2 × 5,4
    for i in range(3):
        box((6.6 - i * 0.5, 5.2 - i * 0.5, 0.22), (0, 0, 0.11 + i * 0.22), ("MARBLE_D", "MARBLE", "MARBLE_D")[i], 0.04)
    n = (4, 4, 4)[K.LOD]
    for i in range(n):
        x = -2.4 + 4.8 * i / (n - 1)
        column(x, -1.75, 0.66, 2.7)
        if K.LOD < 2:
            column(x, 1.75, 0.66, 2.7)
    box((3.8, 2.6, 2.6), (0, 0.3, 1.96), "MARBLE", 0.05)
    box((1.0, 0.1, 1.8), (0, -1.02, 1.56), "DARK", 0.2)
    box((5.6, 4.2, 0.5), (0, 0, 3.61), "MARBLE", 0.05, "MEANDER", "sides")
    box((6.0, 4.6, 1.2), (0, 0, 4.44), "TERRA", 0.07, taper=(1, 0.06))
    for s in (-1, 1):                                           # фронтони
        box((0.12, 4.0, 1.0), (s * 2.9, 0, 4.36), "MARBLE", 0.02, taper=(1, 0.06))
    if K.LOD < 2:
        sphere(0.16, (0, 0, 5.1), "GOLD", seg=S_SM)


def build_column():                                             # колона, 3,2 м
    box((0.9, 0.9, 0.2), (0, 0, 0.1), "MARBLE_D", 0.04)
    column(0, 0, 0.2, 3.0, 0.3)


def build_column_broken():                                      # зламана колона з уламками, 1,7 м
    box((0.9, 0.9, 0.2), (0, 0, 0.1), "MARBLE_D", 0.04)
    cyl(0.435, 0.375, 0.16, (0, 0, 0.28), "MARBLE_D", sides=(12, 8, 6))
    cyl(0.31, 0.29, 1.1, (0, 0, 0.9), "MARBLE", sides=(12, 8, 6))
    cyl(0.29, 0.2, 0.26, (0, 0, 0), "MARBLE", T3(0.04, 0, 1.56) @ RY(14), sides=(12, 8, 6))
    cyl(0.28, 0.27, 0.8, (0, 0, 0), "MARBLE", T3(1.0, 0.3, 0.28) @ RZ(30) @ RY(90), sides=(12, 8, 6))
    if K.LOD < 2:
        blob(0.2, (0.6, -0.5, 0.23), "MARBLE_D", jitter=0.14, sub=(1, 1, 1)); blob(0.14, (-0.6, 0.5, 0.17), "MARBLE", jitter=0.14, sub=(1, 1, 1))
        sphere(0.2, (0.2, 0.25, 0.3), "OLIVE", (1.4, 1, 0.5), seg=S_SM)                     # плющ


def build_owl():                                                # сова Афіни на постаменті, 2,2 м
    box((1.0, 1.0, 0.2), (0, 0, 0.1), "MARBLE_D", 0.04)
    box((0.76, 0.76, 0.9), (0, 0, 0.65), "MARBLE", 0.05, "MEANDER", "sides")
    box((0.9, 0.9, 0.14), (0, 0, 1.17), "MARBLE_D", 0.04)
    sphere(0.38, (0, 0, 1.6), "BRONZE", (1, 0.9, 1.15))
    sphere(0.3, (0, -0.02, 2.02), "BRONZE", (1.1, 0.95, 0.9), seg=((12, 8), (10, 6), (6, 4)))
    for s in (-1, 1):
        cyl(0.07, 0.01, 0.2, (s * 0.2, 0, 2.3), "BRONZE", sides=(6, 5, 4))                  # вушка
        sphere(0.1, (s * 0.13, -0.26, 2.06), "GOLD", (1, 0.45, 1), seg=S_SM)
        sphere(0.045, (s * 0.13, -0.3, 2.06), "DARK", seg=S_SM)
        sphere(0.16, (s * 0.34, 0.02, 1.6), "BRONZE", (0.5, 1, 1.5), seg=S_SM)             # крила
    cyl(0.05, 0.01, 0.12, (0, -0.31, 1.96), "GOLD", RX(110), sides=(6, 5, 4))


def amphora(s, wide):
    k = 1.25 if wide else 1.0
    cyl(0.12 * s, 0.15 * s, 0.08 * s, (0, 0, 0.04 * s), "TERRA", sides=(10, 8, 6))
    sphere(0.3 * s * k, (0, 0, 0.5 * s), "TERRA", (1, 1, 1.4 / k), seg=((12, 6), (8, 4), (6, 3)))
    cyl(0.1 * s, 0.13 * s, 0.3 * s, (0, 0, 1.0 * s), "TERRA", sides=(10, 8, 6))
    cyl(0.17 * s, 0.17 * s, 0.05 * s, (0, 0, 1.16 * s), "TERRA", sides=(10, 8, 6))
    if K.LOD < 2:
        cyl(0.302 * s * k, 0.302 * s * k, 0.1 * s, (0, 0, 0.55 * s), "DARK", sides=(12, 8, 6))
        for sx in (-1, 1):
            pts = [(sx * 0.12 * s, 0, 1.08 * s), (sx * 0.3 * s, 0, 1.0 * s), (sx * 0.26 * s * k, 0, 0.74 * s)]
            for a, b in zip(pts, pts[1:]):
                tube(a, b, 0.03 * s, "TERRA", sides=(5, 4, 3))


def build_olive():                                              # олива, 3,0 м
    dome(0.9, (0, 0, 0), "GRASS", (1, 1, 0.14), seg=((10, 4), (8, 3), (6, 3)))
    tube((0, 0, 0.1), (0.15, 0, 0.9), 0.24, "TRUNK", sides=(8, 6, 5)); tube((0.15, 0, 0.9), (-0.1, 0.1, 1.6), 0.18, "TRUNK", sides=(8, 6, 5))
    top = (-0.1, 0.1, 1.6)
    tips = [(top[0], top[1], top[2] + 0.6)]
    for i in range(4):
        a = math.radians(i * 90 + 20)
        q = (top[0] + 0.95 * math.cos(a), top[1] + 0.95 * math.sin(a), top[2] + 0.3 + 0.2 * (i % 2))
        tube(top, q, 0.08, "TRUNK", sides=(5, 4, 3))
        tips.append(q)
    for i, q in enumerate(tips):
        blob(0.66 if i == 0 else 0.58, q, ("OLIVE", "OLIVE_D")[i % 2], (1.1, 1.1, 0.8), jitter=0.06, sub=(2, 1, 1))
        if K.LOD == 0:
            for j in range(3):
                a = j * 2.1 + i
                sphere(0.06, (q[0] + 0.5 * math.cos(a), q[1] + 0.5 * math.sin(a), q[2] - 0.2), "DARK", seg=S_SM)   # оливки


def build_cypress():                                            # кипарис, 4,4 м
    cyl(0.14, 0.12, 0.6, (0, 0, 0.3), "TRUNK", sides=(8, 6, 5))
    for i, (z, r_) in enumerate(((1.0, 0.66), (1.9, 0.6), (2.8, 0.48), (3.6, 0.32))):
        sphere(r_, (0, 0, z), "CYPRESS", (1, 1, 1.45), seg=((10, 6), (8, 4), (6, 3)))
    cyl(0.2, 0.02, 0.6, (0, 0, 4.1), "CYPRESS", sides=(8, 6, 5))


def build_brazier():                                            # жаровня на тринозі, 1,7 м
    for a in (90, 210, 330):
        x, y = math.cos(math.radians(a)), math.sin(math.radians(a))
        tube((0.5 * x, 0.5 * y, 0.03), (0.14 * x, 0.14 * y, 0.95), 0.045, "BRONZE", sides=(6, 5, 4))
    cyl(0.2, 0.5, 0.34, (0, 0, 1.08), "BRONZE", sides=(12, 8, 6))
    cyl(0.54, 0.54, 0.06, (0, 0, 1.26), "GOLD", sides=(12, 8, 6))
    cyl(0.34, 0.02, 0.6, (0, 0, 1.56), "FLAME", sides=(8, 6, 5)); cyl(0.2, 0.01, 0.44, (0.03, -0.03, 1.5), "YELLOW", sides=(8, 6, 5))
    if K.LOD < 2:
        cyl(0.15, 0.01, 0.36, (-0.2, 0.1, 1.44), "FLAME", sides=(6, 5, 4))


def build_fountain():                                           # фонтан у дві чаші Ø 3,6 × 2,4
    cyl(1.8, 1.7, 0.5, (0, 0, 0.25), "MARBLE", sides=(16, 12, 8))
    cyl(1.86, 1.86, 0.12, (0, 0, 0.52), "MARBLE_D", sides=(16, 12, 8))
    cyl(1.5, 1.5, 0.02, (0, 0, 0.585), "WATER", tile="WATERF", sides=(16, 12, 8))
    cyl(0.26, 0.22, 0.9, (0, 0, 1.0), "MARBLE", sides=(12, 8, 6))
    cyl(0.3, 0.9, 0.3, (0, 0, 1.56), "MARBLE", sides=(14, 10, 6))
    cyl(0.95, 0.95, 0.08, (0, 0, 1.73), "MARBLE_D", sides=(14, 10, 6))
    cyl(0.78, 0.78, 0.02, (0, 0, 1.775), "WATER", sides=(12, 8, 6))
    cyl(0.12, 0.1, 0.4, (0, 0, 1.96), "MARBLE", sides=(8, 6, 5))
    sphere(0.16, (0, 0, 2.22), "GOLD", seg=S_SM)
    if K.LOD < 2:
        for i in range(4):
            a = i * math.pi / 2 + 0.4
            tube((0.86 * math.cos(a), 0.86 * math.sin(a), 1.7), (1.1 * math.cos(a), 1.1 * math.sin(a), 0.6), 0.05, "WATER", sides=(5, 4, 3))


def build_bench():                                              # мармурова лава 2,0 × 0,6 × 0,55
    box((2.0, 0.6, 0.14), (0, 0, 0.46), "MARBLE", 0.05)
    for sx in (-1, 1):
        box((0.26, 0.54, 0.4), (sx * 0.74, 0, 0.2), "MARBLE_D", 0.08)
        if K.LOD < 2:
            cyl(0.1, 0.1, 0.62, (sx * 0.98, 0, 0.5), "MARBLE_D", RX(90), sides=(8, 6, 5))


def build_mosaic():                                             # мозаїчна підлога 3,0 × 3,0; стикується
    box((3.0, 3.0, 0.06), (0, 0, 0.03), "MARBLE_D", 0, "MOSAIC", (0, 0, 1))


def build_arch():                                               # арка 4,4 × 4,2; прохід 2,8 м
    for sx in (-1, 1):
        box((0.9, 0.9, 0.24), (sx * 1.7, 0, 0.12), "MARBLE_D", 0.05)
        column(sx * 1.7, 0, 0.24, 2.7, 0.3)
    box((4.4, 0.8, 0.5), (0, 0, 3.2), "MARBLE", 0.06, "MEANDER", "sides")
    box((4.7, 0.95, 0.22), (0, 0, 3.56), "MARBLE_D", 0.06)
    box((2.0, 0.7, 0.5), (0, 0, 3.92), "TERRA", 0.06, taper=(0.1, 1))
    if K.LOD < 2:
        sphere(0.13, (0, 0, 4.24), "GOLD", seg=S_SM)


def build_pergola():                                            # пергола з виноградом 4,0 × 3,0 × 3,1
    for sx in (-1, 1):
        for sy in (-1, 1):
            column(sx * 1.7, sy * 1.2, 0, 2.6, 0.2)
        box((0.16, 3.2, 0.2), (sx * 1.7, 0, 2.7), "TRUNK", 0.04)
    for i in range((5, 5, 3)[K.LOD]):
        n = (5, 5, 3)[K.LOD]
        box((4.0, 0.14, 0.16), (0, -1.3 + 2.6 * i / (n - 1), 2.88), "TRUNK", 0.035)
    for i, (x, y) in enumerate(((-1.0, -0.6), (0.6, 0.5), (1.2, -0.9), (-0.4, 0.9))[:(4, 3, 2)[K.LOD]]):
        blob(0.5, (x, y, 3.0), "OLIVE_D", (1.5, 1.2, 0.36), jitter=0.08, sub=(1, 1, 1))
        if K.LOD < 2:
            for j in range(4):
                sphere(0.08, (x + 0.07 * (j % 2), y + 0.05 * (j // 2), 2.66 - 0.09 * j), "PURPLE", seg=S_SM)   # гроно


def build_signpost():                                           # вказівник-стела 1,3 × 2,6
    box((0.6, 0.6, 0.2), (0, 0, 0.1), "MARBLE_D", 0.05)
    box((0.3, 0.3, 2.2), (0, 0, 1.3), "MARBLE", 0.05, taper=(0.8, 0.8))
    sphere(0.13, (0, 0, 2.5), "GOLD", seg=S_SM)
    box((1.0, 0.08, 0.3), (0.38, -0.15, 2.0), "BRONZE", 0.03, rot=RZ(8))
    box((1.0, 0.08, 0.3), (-0.38, -0.15, 1.55), "TERRA", 0.03, rot=RZ(-8))


MODELS = [("Temple", build_temple, 3), ("Column", build_column, 3), ("Column_Broken", build_column_broken, 3), ("OwlStatue", build_owl, 3),
          ("Amphora_A", lambda: amphora(1.0, False), 3), ("Amphora_B", lambda: amphora(0.8, True), 3), ("OliveTree", build_olive, 3),
          ("Cypress", build_cypress, 3), ("Brazier", build_brazier, 3), ("Fountain", build_fountain, 3), ("Bench", build_bench, 3),
          ("MosaicFloor", build_mosaic, 1), ("Arch", build_arch, 3), ("Pergola", build_pergola, 3), ("Signpost", build_signpost, 3)]



# ----------------------------- ДРУГІ ВАРІАНТИ (_B) -------------------------
def build_temple_b():                                           # круглий храм-толос із банею Ø 5,0 × 5,2
    for i in range(2):
        cyl(2.5 - i * 0.2, 2.5 - i * 0.2, 0.22, (0, 0, 0.11 + i * 0.22), ("MARBLE_D", "MARBLE")[i], sides=(16, 12, 8))
    n = (8, 6, 6)[K.LOD]
    for i in range(n):
        a = i * 2 * math.pi / n + math.pi / n
        column(1.9 * math.cos(a), 1.9 * math.sin(a), 0.44, 2.6, 0.22)
    cyl(1.2, 1.2, 2.6, (0, 0, 1.74), "MARBLE", sides=(12, 8, 6))
    box((0.8, 0.1, 1.7), (0, -1.2, 1.3), "DARK", 0.2)
    cyl(2.4, 2.4, 0.4, (0, 0, 3.24), "MARBLE", wrap="MEANDER", sides=(16, 12, 8))
    dome(2.2, (0, 0, 3.44), "TERRA", (1, 1, 0.7))
    if K.LOD < 2:
        sphere(0.16, (0, 0, 5.06), "GOLD", seg=S_SM)


def build_statue_b():                                           # бюст на колоні, 2,3 м
    box((0.8, 0.8, 0.2), (0, 0, 0.1), "MARBLE_D", 0.04)
    cyl(0.28, 0.24, 1.2, (0, 0, 0.8), "MARBLE", sides=(12, 8, 6))
    box((0.7, 0.7, 0.14), (0, 0, 1.47), "MARBLE_D", 0.04)
    sphere(0.3, (0, 0, 1.72), "MARBLE", (1.2, 0.8, 0.7), seg=((10, 6), (8, 4), (6, 3)))
    cyl(0.1, 0.12, 0.16, (0, 0, 1.92), "MARBLE", sides=(8, 6, 5))
    sphere(0.24, (0, 0, 2.14), "MARBLE", seg=((10, 6), (8, 4), (6, 3)))
    if K.LOD < 2:
        for i in range(7):                                      # лавровий вінок
            a = math.radians(-100 + i * 47)
            sphere(0.07, (0.24 * math.cos(a), 0.24 * math.sin(a), 2.24), "OLIVE_D", (1, 1, 0.6), seg=S_SM)


def build_brazier_b():                                          # чаша з вогнем на постаменті, 1,5 м
    box((0.7, 0.7, 0.9), (0, 0, 0.45), "MARBLE", 0.06, taper=(0.8, 0.8))
    cyl(0.26, 0.5, 0.26, (0, 0, 1.03), "BRONZE", sides=(12, 8, 6))
    cyl(0.3, 0.02, 0.56, (0, 0, 1.4), "FLAME", sides=(8, 6, 5)); cyl(0.18, 0.01, 0.4, (0.03, -0.03, 1.34), "YELLOW", sides=(8, 6, 5))


def build_bench_b():                                            # лава зі спинкою 2,2 × 0,8 × 1,1
    box((2.2, 0.6, 0.14), (0, -0.05, 0.46), "MARBLE", 0.05)
    box((2.2, 0.16, 0.7), (0, 0.28, 0.74), "MARBLE", 0.06, "MEANDER")
    for sx in (-1, 1):
        box((0.22, 0.74, 0.74), (sx * 1.0, 0, 0.37), "MARBLE_D", 0.07)
        if K.LOD < 2:
            sphere(0.13, (sx * 1.0, 0.28, 1.14), "GOLD", seg=S_SM)


def build_fountain_b():                                         # настінний фонтан із чашею 2,0 × 1,1 × 2,2
    box((2.0, 0.3, 2.0), (0, 0.4, 1.0), "MARBLE", 0.06)
    box((2.2, 0.4, 0.2), (0, 0.4, 2.1), "MARBLE_D", 0.06, "MEANDER")
    cyl(0.8, 0.7, 0.5, (0, -0.1, 0.25), "MARBLE_D", sides=(12, 8, 6))
    cyl(0.66, 0.66, 0.02, (0, -0.1, 0.51), "WATER", sides=(12, 8, 6))
    sphere(0.2, (0, 0.24, 1.3), "BRONZE", (1, 0.6, 1), seg=S_SM)
    if K.LOD < 2:
        tube((0, 0.14, 1.26), (0, -0.1, 0.52), 0.05, "WATER", sides=(5, 4, 3))


MODELS += [("Temple_B", build_temple_b, 3), ("Statue_B", build_statue_b, 3), ("Brazier_B", build_brazier_b, 3), ("Bench_B", build_bench_b, 3), ("Fountain_B", build_fountain_b, 3)]


# ----------------------------- ДОДАТКОВІ МОДЕЛІ ---------------------------
def build_sundial():                                            # сонячний годинник, 1,2 м
    cyl(0.5, 0.56, 0.2, (0, 0, 0.1), "MARBLE_D", sides=(12, 8, 6)); cyl(0.24, 0.2, 0.6, (0, 0, 0.5), "MARBLE", sides=(12, 8, 6))
    cyl(0.6, 0.6, 0.1, (0, 0, 0.85), "MARBLE", sides=(12, 8, 6)); cyl(0.5, 0.5, 0.02, (0, 0, 0.905), "BLUE", sides=(12, 8, 6))
    box((0.04, 0.5, 0.36), (0, 0.06, 1.06), "BRONZE", 0, taper=(1, 0.06))
    if K.LOD < 2:
        for i in range(6):
            a = math.radians(i * 60)
            sphere(0.04, (0.42 * math.cos(a), 0.42 * math.sin(a), 0.92), "GOLD", seg=S_SM)


def build_altar():                                              # вівтар із дарами 1,8 × 1,0 × 1,2
    box((1.8, 1.0, 0.2), (0, 0, 0.1), "MARBLE_D", 0.05); box((1.5, 0.8, 0.7), (0, 0, 0.55), "MARBLE", 0.05, "MEANDER", "sides"); box((1.7, 0.9, 0.14), (0, 0, 0.97), "MARBLE_D", 0.05)
    cyl(0.14, 0.26, 0.12, (-0.4, 0, 1.1), "BRONZE", sides=(10, 8, 6))
    for i in range((5, 4, 2)[K.LOD]):
        sphere(0.09, (0.3 + 0.12 * math.cos(i * 1.3), 0.1 * math.sin(i * 1.3), 1.1 + 0.04 * (i % 2)), ("PURPLE", "YELLOW", "TERRA")[i % 3], seg=S_SM)
    if K.LOD < 2:
        cyl(0.1, 0.01, 0.24, (-0.4, 0, 1.28), "FLAME", sides=(6, 5, 4))


def build_laurel():                                             # лавр у вазоні, 1,9 м
    cyl(0.3, 0.4, 0.5, (0, 0, 0.25), "TERRA", sides=(10, 8, 6)); cyl(0.42, 0.42, 0.08, (0, 0, 0.52), "TERRA", sides=(10, 8, 6))
    tube((0, 0, 0.5), (0, 0, 1.2), 0.05, "TRUNK", sides=(6, 5, 4))
    sphere(0.46, (0, 0, 1.5), "OLIVE_D", seg=((12, 8), (8, 6), (6, 4)))
    if K.LOD < 2:
        cyl(0.305, 0.365, 0.1, (0, 0, 0.3), "BLUE", sides=(10, 8, 6))


def build_shields():                                            # стійка зі щитами й списами 2,0 × 0,6 × 2,4
    for sx in (-1, 1):
        box((0.12, 0.4, 1.2), (sx * 0.9, 0, 0.6), "TRUNK", 0.03)
    box((2.0, 0.12, 0.12), (0, 0, 1.1), "TRUNK", 0.03)
    for i, k in enumerate(("BLUE", "TERRA")):
        cyl(0.4, 0.4, 0.08, (-0.45 + i * 0.9, -0.12, 0.6), k, RX(80), sides=(12, 8, 6)); sphere(0.12, (-0.45 + i * 0.9, -0.2, 0.6), "GOLD", (1, 0.5, 1), seg=S_SM)
    for i in range((3, 2, 1)[K.LOD]):
        x = -0.2 + i * 0.2
        tube((x, 0.1, 0.02), (x, 0.06, 2.2), 0.025, "TRUNK", sides=(5, 4, 3)); cyl(0.05, 0.005, 0.24, (x, 0.058, 2.3), "BRONZE", sides=(5, 4, 3))


def build_theater():                                            # лави амфітеатру, сектор 4,0 × 2,4 × 1,2
    for i in range(3):
        box((4.0, 0.8, 0.4 * (i + 1)), (0, -0.8 + i * 0.8, 0.2 * (i + 1)), ("MARBLE", "MARBLE_D", "MARBLE")[i], 0.05)


def build_torch():                                              # смолоскип на стійці, 2,2 м
    cyl(0.24, 0.2, 0.16, (0, 0, 0.08), "MARBLE_D", sides=(8, 6, 5)); tube((0, 0, 0.1), (0, 0, 1.7), 0.045, "BRONZE", sides=(6, 5, 4))
    cyl(0.08, 0.2, 0.26, (0, 0, 1.8), "BRONZE", sides=(8, 6, 5))
    cyl(0.18, 0.01, 0.4, (0, 0, 2.1), "FLAME", sides=(6, 5, 4)); cyl(0.1, 0.01, 0.28, (0.02, -0.02, 2.04), "YELLOW", sides=(6, 5, 4))


def build_market():                                             # ринковий стіл із фруктами 2,2 × 1,0 × 1,1
    box((2.2, 1.0, 0.1), (0, 0, 0.8), "TRUNK", 0.035)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box((0.12, 0.12, 0.76), (sx * 0.95, sy * 0.38, 0.38), "TRUNK", 0.03)
    for i, (x, k) in enumerate(((-0.7, "PURPLE"), (0, "OLIVE"), (0.7, "TERRA"))):
        cyl(0.2, 0.28, 0.12, (x, 0, 0.91), "TERRA", sides=(10, 8, 6))
        for j in range((4, 3, 1)[K.LOD]):
            n = (4, 3, 1)[K.LOD]
            sphere(0.1 if n > 1 else 0.22, (x + 0.1 * math.cos(j * 2.1) * (n > 1), 0.1 * math.sin(j * 2.1) * (n > 1), 1.0), k, seg=S_SM)


def build_krater():                                             # велика ваза-кратер із квітами, 1,5 м
    cyl(0.3, 0.34, 0.12, (0, 0, 0.06), "MARBLE_D", sides=(10, 8, 6)); cyl(0.12, 0.16, 0.3, (0, 0, 0.27), "MARBLE", sides=(10, 8, 6))
    cyl(0.24, 0.5, 0.6, (0, 0, 0.72), "MARBLE", sides=(12, 8, 6)); cyl(0.54, 0.54, 0.08, (0, 0, 1.04), "MARBLE_D", sides=(12, 8, 6))
    blob(0.4, (0, 0, 1.2), "OLIVE", (1.1, 1.1, 0.7), jitter=0.06, sub=(1, 1, 1))
    if K.LOD < 2:
        cyl(0.4, 0.44, 0.08, (0, 0, 0.84), "BLUE", sides=(12, 8, 6))
        for i in range(5):
            a = i * 1.257
            sphere(0.09, (0.26 * math.cos(a), 0.26 * math.sin(a), 1.4), ("PURPLE", "YELLOW", "TERRA")[i % 3], seg=S_SM)


MODELS += [("Sundial", build_sundial, 3), ("Altar", build_altar, 3), ("LaurelPot", build_laurel, 3), ("ShieldRack", build_shields, 3), ("TheaterSeats", build_theater, 3), ("TorchStand", build_torch, 3), ("MarketTable", build_market, 3), ("Krater", build_krater, 3)]

def scene(put, slab, flat):                                     # сценка: площа перед храмом
    slab("PV_Grass", (40, 30, 0.1), (0, 0, -0.05), flat("PV_GrassMat", (0.62, 0.78, 0.44)))
    slab("PV_Path", (3.0, 30, 0.1), (0, 0, -0.03), flat("PV_PathMat", (0.90, 0.86, 0.76)))
    put("Temple_LOD0", (-6.2, 6.0, 0), 15); put("Arch_LOD0", (0, 4.6, 0)); put("Pergola_LOD0", (6.4, 6.0, 0), -15); put("Fountain_LOD0", (5.6, -1.2, 0))
    for i in range(3):
        for j in range(2):
            put("MosaicFloor", (-7.2 + i * 3.0, -2.6 + j * 3.0, 0))
    put("OwlStatue_LOD0", (-4.2, -1.1, 0.06), 20); put("Bench_LOD0", (-7.2, -4.6, 0)); put("Bench_LOD0", (5.6, -4.4, 0), 180)
    for i, (x, y) in enumerate(((-11.0, 2.0), (10.4, 2.6), (-11.4, -5.0), (3.2, 9.4))):
        put("Cypress_LOD0", (x, y, 0), i * 50)
    put("OliveTree_LOD0", (10.6, -3.6, 0)); put("OliveTree_LOD0", (-2.6, 9.6, 0), 80); put("OliveTree_LOD0", (11.0, 8.0, 0), 160)
    put("Column_LOD0", (-1.9, -3.6, 0)); put("Column_LOD0", (1.9, -3.6, 0)); put("Column_Broken_LOD0", (2.6, 1.0, 0), 30)
    put("Brazier_LOD0", (-1.9, 1.6, 0)); put("Brazier_LOD0", (1.9, -0.6, 0), 60); put("Signpost_LOD0", (1.9, -1.9, 0), -20)
    put("Amphora_A_LOD0", (-9.6, -0.6, 0)); put("Amphora_B_LOD0", (-9.0, -1.2, 0)); put("Amphora_A_LOD0", (8.4, 3.2, 0), 60); put("Amphora_B_LOD0", (3.4, 3.6, 0))
    put("Temple_B_LOD0", (-12.6, -1.0, 0), 40); put("Statue_B_LOD0", (-1.9, -5.8, 0)); put("Brazier_B_LOD0", (3.6, -4.6, 0)); put("Bench_B_LOD0", (9.6, -6.0, 0), 200); put("Fountain_B_LOD0", (11.6, 4.6, 0), -60)
    put("TheaterSeats_LOD0", (9.6, 0.6, 0), -70); put("Altar_LOD0", (-6.2, 1.4, 0), 15); put("Sundial_LOD0", (3.6, 2.6, 0)); put("ShieldRack_LOD0", (-10.0, -4.6, 0), 30)
    put("LaurelPot_LOD0", (-1.9, 3.4, 0)); put("LaurelPot_LOD0", (1.9, 3.4, 0)); put("TorchStand_LOD0", (-1.9, -7.4, 0)); put("TorchStand_LOD0", (1.9, -7.4, 0)); put("MarketTable_LOD0", (7.6, -7.0, 0), 10); put("Krater_LOD0", (-3.6, -4.4, 0))
    return (3.0, -24.0, 13.0), (-1.0, 0.6, 1.0), 30


K.setup("AncientIsle", SW, TILES, seed=91)
paint_atlas()
K.build(MODELS)
K.preview(scene, __file__)
