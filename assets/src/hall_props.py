# ============================================================================
#  ІнфоКвест · набір Hall — шкільний коридор (школа всередині)
#  15 моделей у «пухкому» мультяшному стилі, три рівні деталізації (SM_Hall_<Імʼя>_LOD0/1/2):
#    Bench, StarsBoard (стенд «Зірки класу»), Cooler, PlantTub, Extinguisher, Door_Frame,
#    Door_Leaf (двері класу) і Door_Leaf_Map (фіолетові двері «мапи») — опорна точка на завісі, вісь Z,
#    Window, Runner (килим-доріжка, секція 4 м), Turnstile + Turnstile_Arms (вісь X), TrophyCase, CoatRack, Bell
#  Blender 4.5 LTS:  blender -b --factory-startup -P assets/src/hall_props.py [-- --preview]
#  Один матеріал MAT_Hall_Atlas, атлас 1024 px: T_Hall_BC, T_Hall_E (світяться вікно й лампа турнікета).
#  Настінні речі (StarsBoard, Extinguisher, Window, CoatRack, Bell): задня площина на Y = 0, низ на Z = 0.
#  Шафки, годинник і плакати для коридору — у наборі Classroom. Тексту в текстурах немає.
#  Спільний каркас — assets/src/iqkit.py, має лежати поруч.
# ============================================================================
import bpy, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iqkit as K
from iqkit import noise, canvas, put, grid, rect, circ, line, shade, c3, box, cyl, sphere, blob, tube, plane, RX, RY, RZ, T3

SW = {"WHITE": (0.96, 0.96, 0.94), "GREY": (0.68, 0.70, 0.74), "DARK": (0.24, 0.26, 0.32), "RED": (0.94, 0.18, 0.14),
      "YELLOW": (1.0, 0.80, 0.08), "BLUE": (0.10, 0.46, 0.95), "GREEN": (0.20, 0.70, 0.22), "LEAF": (0.46, 0.86, 0.26),
      "WOOD": (0.93, 0.76, 0.50), "WOOD_D": (0.62, 0.42, 0.25), "GOLD": (1.0, 0.76, 0.16), "WATER": (0.55, 0.85, 0.98),
      "PURPLE": (0.58, 0.36, 0.86), "GLOW": (0.45, 1.0, 0.5), "CREAM": (0.96, 0.90, 0.76), "TEAL": (0.17, 0.72, 0.72)}
TILES = {"DOOR": (0, 64, 128, 256), "DOOR_MAP": (128, 64, 128, 256), "STARS": (256, 64, 256, 128), "WINDOW": (512, 64, 128, 128),
         "RUNNER": (256, 192, 256, 64)}


def star(T, cx, cy, rad, col):
    Y, X = grid(T)
    th = np.arctan2(X - cx, -(Y - cy))
    ph = np.abs(((th + math.pi / 5) % (2 * math.pi / 5)) - math.pi / 5)
    T[np.hypot(X - cx, Y - cy) < rad * math.sin(math.pi / 10) / np.sin(math.pi / 10 + ph)] = c3(col)


def paint_atlas():
    K.glow_swatch("GLOW")
    for name, col, dark in (("DOOR", SW["WOOD"], SW["WOOD_D"]), ("DOOR_MAP", SW["PURPLE"], (0.36, 0.20, 0.60))):   # двері: філонки й віконце
        T = shade(canvas(name, col, 0.06), 1.06, 0.88)
        T[:3] *= 0.7; T[-3:] *= 0.7; T[:, :4] *= 0.75; T[:, -4:] *= 0.75
        rect(T, 22, 24, 106, 100, dark); rect(T, 27, 29, 101, 95, (0.62, 0.88, 0.98)); rect(T, 27, 29, 101, 45, (0.84, 0.96, 1.0))
        rect(T, 62, 29, 66, 95, dark)
        for y0 in (124, 190):
            rect(T, 22, y0, 106, y0 + 50, dark); rect(T, 26, y0 + 4, 102, y0 + 46, c3(col) * 0.92)
        if name == "DOOR_MAP":                                   # знак мапи: острівці й пунктир маршруту
            rect(T, 27, 29, 101, 95, (0.30, 0.66, 0.95))
            circ(T, 46, 50, 11, SW["LEAF"]); circ(T, 84, 76, 13, SW["LEAF"]); circ(T, 84, 76, 5, SW["YELLOW"])
            for i in range(5):
                circ(T, 52 + i * 6, 58 + i * 3.4, 1.8, SW["WHITE"])
        put(name, T)

    T = canvas("STARS", (0.20, 0.50, 0.92), 0.03)                # стенд «Зірки класу»: зірки й портрети-картки
    for i in range(5):
        x = 12 + i * 48
        rect(T, x, 44, x + 40, 112, SW["WHITE"]); rect(T, x + 4, 48, x + 36, 86, (SW["YELLOW"], SW["TEAL"], (0.98, 0.6, 0.72), SW["LEAF"], (0.98, 0.56, 0.2))[i])
        circ(T, x + 20, 62, 9, SW["CREAM"]); rect(T, x + 10, 72, x + 30, 86, SW["BLUE"])
        rect(T, x + 6, 92, x + 34, 96, SW["GREY"]); rect(T, x + 6, 101, x + 24, 105, SW["GREY"])
        star(T, x + 20, 22, 15, SW["GOLD"])
    put("STARS", T)

    T = canvas("WINDOW", (0.50, 0.80, 1.0), 0.02)                # вікно: небо, хмарка, острівець
    T = shade(T, 1.15, 0.9)
    for cx, cy, r_ in ((36, 34, 13), (52, 30, 16), (68, 36, 12)):
        circ(T, cx, cy, r_, SW["WHITE"])
    rect(T, 0, 104, 128, 128, SW["LEAF"]); circ(T, 96, 106, 20, SW["LEAF"])
    rect(T, 61, 0, 67, 128, SW["WHITE"]); rect(T, 0, 61, 128, 67, SW["WHITE"])
    put("WINDOW", T, 0.6)

    T = canvas("RUNNER", SW["RED"], 0.08, 4)                     # килим-доріжка
    rect(T, 0, 0, 256, 6, SW["YELLOW"]); rect(T, 0, 58, 256, 64, SW["YELLOW"])
    Y, X = grid(T)
    T[(np.abs((X % 64) - 32) + np.abs(Y - 32) * 1.6) < 20] = c3(SW["YELLOW"])
    T[(np.abs((X % 64) - 32) + np.abs(Y - 32) * 1.6) < 12] = c3(SW["BLUE"])
    put("RUNNER", T)


# ----------------------------- МОДЕЛІ ---------------------------------------
def build_bench():                                              # лава 1,8 × 0,5 × 0,5
    box((1.8, 0.5, 0.12), (0, 0, 0.44), "WOOD", 0.045)
    for sx in (-1, 1):
        box((0.16, 0.42, 0.4), (sx * 0.66, 0, 0.2), "BLUE", 0.05)
        if K.LOD < 2:
            sphere(0.09, (sx * 0.66, -0.22, 0.055), "YELLOW", (1, 1, 0.6), seg=((8, 4), (6, 3), (5, 3)))


def build_stars():                                              # стенд «Зірки класу» 2,1 × 1,2 на стіну
    box((2.1, 0.12, 1.2), (0, -0.06, 0.6), "YELLOW", 0.05)
    box((1.9, 0.02, 1.0), (0, -0.125, 0.6), "BLUE", 0, "STARS")
    if K.LOD < 2:
        for sx in (-1, 1):
            sphere(0.09, (sx * 1.0, -0.1, 1.16), "RED", seg=((8, 4), (6, 3), (5, 3)))


def build_cooler():                                             # кулер 0,45 × 0,45 × 1,5
    box((0.45, 0.45, 1.0), (0, 0, 0.5), "WHITE", 0.07)
    cyl(0.14, 0.17, 0.08, (0, 0, 1.04), "GREY", sides=(12, 8, 6))
    cyl(0.17, 0.17, 0.3, (0, 0, 1.23), "WATER", sides=(12, 8, 6))
    sphere(0.17, (0, 0, 1.38), "WATER", (1, 1, 0.7), seg=((12, 6), (8, 4), (6, 3)))
    box((0.3, 0.06, 0.16), (0, -0.23, 0.72), "DARK", 0.03)
    if K.LOD < 2:
        for sx, k in ((-1, "BLUE"), (1, "RED")):
            box((0.07, 0.08, 0.07), (sx * 0.08, -0.26, 0.86), k, 0.02)


def build_plant():                                              # кадка з кущем 0,9 × 1,5
    box((0.66, 0.66, 0.5), (0, 0, 0.25), "WOOD_D", 0.06, taper=(1.15, 1.15))
    box((0.8, 0.8, 0.1), (0, 0, 0.5), "WOOD", 0.04)
    for i, (x, y, z, r_) in enumerate(((0, 0, 0.92, 0.42), (-0.22, 0.1, 1.18, 0.3), (0.22, -0.08, 1.22, 0.28))):
        blob(r_, (x, y, z), ("LEAF", "GREEN", "LEAF")[i], jitter=0.06, sub=(2, 1, 1))
    if K.LOD < 2:
        for i in range(4):
            a = i * 1.7 + 0.4
            sphere(0.07, (0.36 * math.cos(a), 0.36 * math.sin(a) - 0.05, 0.95 + 0.12 * (i % 2)), "RED", seg=((6, 4), (5, 3), (5, 3)))


def build_extinguisher():                                       # вогнегасник на стіні, 0,6 м
    box((0.26, 0.04, 0.5), (0, -0.02, 0.3), "WHITE", 0.015)
    cyl(0.1, 0.1, 0.42, (0, -0.15, 0.21), "RED", sides=(12, 8, 6))
    sphere(0.1, (0, -0.15, 0.42), "RED", (1, 1, 0.7), seg=((12, 6), (8, 4), (6, 3)))
    cyl(0.035, 0.035, 0.1, (0, -0.15, 0.52), "DARK", sides=(8, 6, 4))
    if K.LOD < 2:
        tube((0, -0.15, 0.55), (0.14, -0.15, 0.5), 0.022, "DARK")
        box((0.12, 0.02, 0.1), (0, -0.255, 0.24), "YELLOW", 0.008)


def build_door_frame():                                         # одвірок: проріз 1,2 × 2,2
    for sx in (-1, 1):
        box((0.16, 0.24, 2.28), (sx * 0.68, 0, 1.14), "WHITE", 0.04)
    box((1.6, 0.26, 0.16), (0, 0, 2.3), "WHITE", 0.05)
    if K.LOD < 2:
        box((0.5, 0.06, 0.2), (0, -0.14, 2.3), "BLUE", 0.04)   # місце для номера кабінету


def build_door_leaf(tile, kind):
    def f():                                                    # стулка 1,2 × 2,2: завіса на X = 0, двері відчиняються довкола Z
        box((1.18, 0.08, 2.18), (0.6, 0, 1.1), kind, 0.025, tile, "sides")
        for sy in (-1, 1):
            sphere(0.06, (1.04, sy * 0.08, 1.05), "YELLOW", seg=((8, 4), (6, 3), (5, 3)))
    return f


def build_window():                                             # вікно 1,9 × 1,7 на стіну
    box((1.9, 0.14, 1.6), (0, -0.07, 0.9), "WHITE", 0.05)
    box((1.66, 0.02, 1.36), (0, -0.145, 0.9), "WATER", 0, "WINDOW")
    box((2.1, 0.3, 0.1), (0, -0.15, 0.05), "WOOD", 0.035)
    if K.LOD == 0:
        cyl(0.07, 0.09, 0.14, (0.7, -0.18, 0.17), "RED", sides=(8, 6, 4))
        blob(0.12, (0.7, -0.18, 0.32), "LEAF", sub=(1, 1, 1))


def build_runner():                                             # килим-доріжка 4,0 × 1,4; стикується по X
    box((4.0, 1.4, 0.03), (0, 0, 0.015), "RED", 0, "RUNNER", (0, 0, 1))


def build_turnstile():                                          # турнікет: тумба 0,4 × 1,1 × 1,0; планки — окрема модель
    box((0.4, 1.1, 1.0), (0, 0, 0.5), "GREY", 0.09)
    box((0.42, 0.5, 0.06), (0, 0, 1.0), "BLUE", 0.025)
    sphere(0.09, (0, -0.3, 1.02), "GLOW", seg=((8, 5), (6, 4), (5, 3)))
    cyl(0.12, 0.12, 0.08, (0.22, 0, 0.72), "DARK", RY(90), sides=(10, 8, 6))


def build_turnstile_arms():                                     # три планки: опорна точка — вісь на тумбі (ставити на X = 0,26, Z = 0,72), обертання довкола X
    sphere(0.11, (0.05, 0, 0), "DARK", seg=((8, 5), (6, 4), (5, 3)))
    for i in range(3):
        a = math.radians(90 + i * 120)
        tube((0.05, 0, 0), (0.55, 0.42 * math.cos(a), 0.42 * math.sin(a)), 0.04, "YELLOW")
        if K.LOD < 2:
            sphere(0.055, (0.55, 0.42 * math.cos(a), 0.42 * math.sin(a)), "RED", seg=((8, 4), (6, 3), (5, 3)))


def build_trophy_case():                                        # вітрина з кубками 1,5 × 0,55 × 2,0
    box((1.5, 0.55, 0.7), (0, 0, 0.35), "WOOD_D", 0.05)
    box((1.4, 0.04, 1.2), (0, 0.24, 1.3), "CREAM", 0)
    for sx in (-1, 1):
        box((0.08, 0.5, 1.2), (sx * 0.68, 0, 1.3), "WOOD_D", 0.025)
    box((1.36, 0.46, 0.05), (0, 0, 1.3), "WOOD", 0.015)
    box((1.56, 0.6, 0.12), (0, 0, 1.94), "WOOD_D", 0.045)
    for i, (x, z, s) in enumerate(((-0.4, 0.7, 1.0), (0.05, 0.7, 1.25), (0.45, 0.7, 0.9), (-0.25, 1.33, 0.9), (0.3, 1.33, 1.1))[:(5, 5, 3)[K.LOD]]):
        cyl(0.07 * s, 0.09 * s, 0.05 * s, (x, 0, z + 0.025 * s), "DARK", sides=(8, 6, 4))
        cyl(0.03 * s, 0.03 * s, 0.1 * s, (x, 0, z + 0.1 * s), "GOLD", sides=(8, 6, 4))
        cyl(0.05 * s, 0.12 * s, 0.2 * s, (x, 0, z + 0.25 * s), "GOLD", sides=(10, 8, 5))


def build_coatrack():                                           # вішалка на стіну 1,7 × 0,7
    box((1.7, 0.08, 0.2), (0, -0.04, 0.6), "WOOD", 0.035)
    for i in range(5):
        tube((-0.68 + i * 0.34, -0.06, 0.6), (-0.68 + i * 0.34, -0.2, 0.66), 0.03, "YELLOW", sides=(6, 5, 4))
    if K.LOD < 2:
        box((0.3, 0.16, 0.42), (-0.34, -0.16, 0.34), "RED", 0.07)          # рюкзак
        box((0.2, 0.04, 0.16), (-0.34, -0.25, 0.26), "YELLOW", 0.02)
        box((0.28, 0.14, 0.4), (0.34, -0.15, 0.33), "TEAL", 0.07)
    else:
        box((0.3, 0.16, 0.42), (-0.34, -0.16, 0.34), "RED", 0); box((0.28, 0.14, 0.4), (0.34, -0.15, 0.33), "TEAL", 0)


def build_bell():                                               # шкільний дзвінок на стіну Ø 0,36
    cyl(0.18, 0.18, 0.05, (0, -0.025, 0.18), "DARK", RX(90), sides=(12, 8, 6))
    sphere(0.16, (0, -0.07, 0.18), "RED", (1, 0.7, 1), seg=((12, 6), (8, 4), (6, 3)))
    sphere(0.045, (0, -0.19, 0.18), "YELLOW", seg=((8, 4), (6, 3), (5, 3)))


MODELS = [("Bench", build_bench, 3), ("StarsBoard", build_stars, 3), ("Cooler", build_cooler, 3), ("PlantTub", build_plant, 3),
          ("Extinguisher", build_extinguisher, 3), ("Door_Frame", build_door_frame, 3), ("Door_Leaf", build_door_leaf("DOOR", "WOOD"), 3),
          ("Door_Leaf_Map", build_door_leaf("DOOR_MAP", "PURPLE"), 3), ("Window", build_window, 3), ("Runner", build_runner, 1),
          ("Turnstile", build_turnstile, 3), ("Turnstile_Arms", build_turnstile_arms, 3), ("TrophyCase", build_trophy_case, 3),
          ("CoatRack", build_coatrack, 3), ("Bell", build_bell, 3)]


def scene(put, slab, flat):                                     # сценка: відтинок коридору
    wall = flat("PV_Wall", (0.90, 0.86, 0.74))
    slab("PV_Floor2", (16, 6, 0.1), (0, 0, -0.05), flat("PV_Lino", (0.42, 0.50, 0.62)))
    slab("PV_WallN", (16, 0.2, 3.4), (0, 3.1, 1.7), wall)
    for i in range(3):
        put("Runner", (-4 + i * 4, 0.2, 0))
    for i, leaf in enumerate(("Door_Leaf_LOD0", "Door_Leaf_Map_LOD0")):
        x = -5.2 + i * 6.6
        put("Door_Frame_LOD0", (x, 2.95, 0)); put(leaf, (x - 0.6, 2.9, 0), -35 * i)
    put("StarsBoard_LOD0", (-2.0, 3.0, 1.1)); put("Window_LOD0", (4.2, 3.0, 1.0)); put("Bell_LOD0", (-5.2, 3.0, 2.7))
    put("Extinguisher_LOD0", (0.0, 3.0, 0.9)); put("CoatRack_LOD0", (6.6, 3.0, 1.1))
    put("Bench_LOD0", (-2.0, 2.4, 0)); put("Cooler_LOD0", (-3.6, 2.6, 0)); put("PlantTub_LOD0", (2.7, 2.4, 0))
    put("TrophyCase_LOD0", (-7.0, 2.6, 0)); put("Turnstile_LOD0", (4.6, -1.6, 0)); put("Turnstile_Arms_LOD0", (4.86, -1.6, 0.72))
    return (4.0, -12.5, 6.5), (0.4, 1.4, 1.0), 34


K.setup("Hall", SW, TILES, seed=82)
paint_atlas()
K.build(MODELS)
K.preview(scene, __file__)
