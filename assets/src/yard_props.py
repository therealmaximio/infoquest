# ============================================================================
#  ІнфоКвест · набір Yard — шкільне подвірʼя й спортмайданчик (центральний острів)
#  20 моделей у «пухкому» мультяшному стилі, три рівні деталізації (SM_Yard_<Імʼя>_LOD0/1/2):
#    Fence (секція 3 м), Gate (брама з ліхтарями), Flowerbed, FlowerBox, Bin, NoticeBoard,
#    Flagpole, BikeRack, DrinkingFountain, SoccerGoal, PullUpBar, TeamBench,
#    Swing + Swing_Seat (вісь X на перекладині), Seesaw + Seesaw_Plank (вісь Y), Sandbox,
#    RunningTrack (секція 4 м), Hopscotch, Ball
#  Blender 4.5 LTS:  blender -b --factory-startup -P assets/src/yard_props.py [-- --preview]
#  Один матеріал MAT_Yard_Atlas, атлас 1024 px: T_Yard_BC (колір), T_Yard_E (світяться кулі-ліхтарі брами).
#  Осі: Z вгору, «лице» дивиться на −Y, опорна точка — центр основи (Z = 0).
#  Fence і RunningTrack стикуються по X (крок 3 м і 4 м). Тексту в текстурах немає.
#  Спільний каркас — assets/src/iqkit.py, має лежати поруч.
# ============================================================================
import bpy, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iqkit as K
from iqkit import noise, canvas, put, grid, rect, circ, line, shade, c3, box, cyl, sphere, blob, tube, RX, RY, RZ, T3

SW = {"WHITE": (0.95, 0.95, 0.93), "GREY": (0.68, 0.70, 0.74), "DARK": (0.24, 0.26, 0.32), "RED": (0.94, 0.18, 0.14),
      "YELLOW": (1.0, 0.80, 0.08), "BLUE": (0.10, 0.46, 0.95), "GREEN": (0.20, 0.70, 0.22), "LEAF": (0.46, 0.86, 0.26),
      "WOOD": (0.90, 0.70, 0.42), "WOOD_D": (0.60, 0.40, 0.24), "STONE": (0.80, 0.80, 0.78), "SOIL": (0.38, 0.26, 0.18),
      "SAND": (0.97, 0.86, 0.56), "PINK": (0.97, 0.48, 0.68), "ORANGE": (0.96, 0.50, 0.14), "GLOW": (1.0, 0.93, 0.70)}
TILES = {"BRICK": (0, 64, 256, 128), "NOTICE": (256, 64, 256, 128), "FLAG": (512, 64, 192, 128), "NET": (704, 64, 128, 128),
         "SIGN": (832, 64, 192, 64), "BALL": (832, 128, 128, 64), "LANES": (0, 192, 256, 160), "HOP": (256, 192, 128, 320)}


def paint_atlas():
    R = K.R
    K.glow_swatch("GLOW")
    T = canvas("BRICK", (0.86, 0.83, 0.76), 0.04)                # цегла стовпів брами
    for r_ in range(8):
        for c_ in range(-1, 9):
            x0 = c_ * 32 + (16 if r_ % 2 else 0)
            col = c3((0.84, 0.38, 0.26)) * float(R.uniform(0.86, 1.08))
            xa, xb = max(x0 + 1, 0), min(x0 + 31, 256)
            if xb > xa:
                T[r_ * 16 + 1:r_ * 16 + 15, xa:xb] = col
                T[r_ * 16 + 1:r_ * 16 + 3, xa:xb] = col * 1.12
                T[r_ * 16 + 13:r_ * 16 + 15, xa:xb] = col * 0.82
    put("BRICK", shade(T))

    T = canvas("NOTICE", (0.82, 0.64, 0.42), 0.14, 3)            # стенд оголошень: корок, аркуші, кнопки
    T[:5] = c3(SW["WOOD_D"]); T[-5:] = c3(SW["WOOD_D"]); T[:, :5] = c3(SW["WOOD_D"]); T[:, -5:] = c3(SW["WOOD_D"])
    papers = [(16, 14, 70, 60, SW["WHITE"]), (80, 12, 60, 44, (1.0, 0.92, 0.55)), (150, 16, 86, 56, SW["WHITE"]),
              (20, 80, 50, 38, (0.72, 0.88, 1.0)), (80, 64, 60, 54, SW["WHITE"]), (150, 78, 40, 40, (1.0, 0.75, 0.82)), (196, 78, 44, 40, (0.76, 0.94, 0.74))]
    for i, (x, y, w, h, col) in enumerate(papers):
        rect(T, x + 2, y + 2, x + w + 2, y + h + 2, (0.60, 0.46, 0.30))
        rect(T, x, y, x + w, y + h, col)
        for j in range(3):
            rect(T, x + 6, y + 12 + j * 9, x + w - 8 - j * 8, y + 15 + j * 9, (0.62, 0.66, 0.72))
        if i in (0, 2):
            rect(T, x + w - 26, y + h - 24, x + w - 6, y + h - 6, (SW["BLUE"], SW["GREEN"])[i // 2])
        circ(T, x + w / 2, y + 4, 3.2, (SW["RED"], SW["BLUE"], SW["YELLOW"])[i % 3])
    put("NOTICE", T)

    T = canvas("FLAG", (0.0, 0.36, 0.74), 0.02)                  # прапор України
    T[64:] = c3((1.0, 0.84, 0.0))
    Y, X = grid(T)
    put("FLAG", T * (0.92 + 0.12 * np.sin(X / 192 * 4 * math.pi))[..., None])

    T = canvas("NET", (0.80, 0.86, 0.94), 0.02)                  # сітка воріт
    Y, X = grid(T)
    T[(((X + Y) % 16) < 2.2) | (((X - Y) % 16) < 2.2)] = c3((0.99, 0.99, 0.97))
    put("NET", T)

    T = canvas("SIGN", SW["BLUE"], 0.03)                         # табличка брами: книжка й зірка (без тексту)
    T[:4] = c3(SW["YELLOW"]); T[-4:] = c3(SW["YELLOW"]); T[:, :4] = c3(SW["YELLOW"]); T[:, -4:] = c3(SW["YELLOW"])
    rect(T, 70, 20, 94, 46, SW["WHITE"]); rect(T, 98, 20, 122, 46, SW["WHITE"]); rect(T, 94, 18, 98, 48, SW["YELLOW"])
    for j in range(3):
        rect(T, 74, 26 + j * 6, 90, 28 + j * 6, SW["GREY"]); rect(T, 102, 26 + j * 6, 118, 28 + j * 6, SW["GREY"])
    for cx in (36, 156):
        circ(T, cx, 32, 13, SW["YELLOW"]); circ(T, cx, 32, 7, SW["RED"])
    put("SIGN", T)

    T = canvas("BALL", (0.97, 0.97, 0.95), 0.02)                 # футбольний мʼяч
    for cy in (16, 48):
        for i in range(5):
            circ(T, 13 + i * 25.6 + (12.8 if cy > 32 else 0), cy, 7.5, SW["DARK"])
    put("BALL", T)

    T = canvas("LANES", (0.84, 0.36, 0.24), 0.10, 3)             # бігова доріжка: 4 смуги
    for y in (2, 41, 80, 119, 156):
        rect(T, 0, y, 256, y + 3, (0.97, 0.97, 0.95))
    put("LANES", T)

    T = canvas("HOP", (0.44, 0.46, 0.50), 0.10, 3)               # класики крейдою (без цифр)
    cols = [(1.0, 0.80, 0.82), (1.0, 0.93, 0.62), (0.74, 0.90, 1.0), (0.78, 0.95, 0.76)]
    for r_, n in enumerate((1, 1, 2, 1, 2, 1, 2, 1)):
        y = 300 - r_ * 38
        for k in range(n):
            x = 44 if n == 1 else 22 + k * 44
            rect(T, x - 2, y - 36, x + 42, y + 2, (0.97, 0.97, 0.95))
            rect(T, x + 1, y - 33, x + 39, y - 1, c3(cols[(r_ + k) % 4]) * 0.62 + c3((0.44, 0.46, 0.50)) * 0.38)
    put("HOP", T)


# ----------------------------- МОДЕЛІ ---------------------------------------
#  Стиль: «пухкий» мультяшний лоу-полі — товсті округлі форми, великі скоси, кулі на стовпчиках, великі квіти.
def flower(x, y, h, col, s=1.0, face=-35):
    """Велика квітка: стебло, пʼять пелюсток і серединка; на LOD2 пелюстки зливаються в один диск."""
    tube((x, y, 0), (x, y, h), 0.035 * s, "GREEN", sides=(6, 5, 4))
    M = T3(x, y, h) @ RX(face)
    if K.LOD < 2:
        for i in range(5):
            a = math.radians(i * 72 + 18)
            sphere(0.12 * s, (0, 0, 0), col, (1, 1, 0.5), M @ T3(0.15 * s * math.cos(a), 0.15 * s * math.sin(a), 0), seg=((8, 4), (6, 3), (5, 3)))
        sphere(0.07 * s, (0, 0, 0), "LEAF", (2.0, 0.8, 0.35), T3(x, y, h * 0.4) @ RZ(40 + x * 90), seg=((6, 4), (5, 3), (5, 3)))
    else:
        sphere(0.25 * s, (0, 0, 0), col, (1, 1, 0.3), M, seg=((8, 4), (6, 3), (6, 3)))
    sphere(0.10 * s, (0, 0, 0), "YELLOW" if col != "YELLOW" else "ORANGE", (1, 1, 0.7), M @ T3(0, 0, 0.04 * s), seg=((8, 5), (6, 4), (5, 3)))


def build_fence():                                              # секція паркану 3,0 × 1,2; стикується по X
    for sx in (-1, 1):
        box((0.2, 0.2, 1.0), (sx * 1.4, 0, 0.5), "BLUE", 0.04)
        sphere(0.15, (sx * 1.4, 0, 1.08), "YELLOW", seg=((10, 6), (8, 4), (6, 3)))
    for z in (0.30, 0.68):
        box((2.6, 0.08, 0.13), (0, 0.03, z), "BLUE", 0.03)
    for i in range(7):
        box((0.26, 0.09, 0.92), (-1.02 + i * 0.34, -0.04, 0.48), "WHITE", 0.045, taper=(0.72, 1))


def build_gate():                                               # брама школи 5,0 × 3,6; проїзд 3,2 м
    for sx in (-1, 1):
        box((0.9, 0.9, 0.3), (sx * 2.05, 0, 0.15), "STONE", 0.07)
        box((0.74, 0.74, 2.3), (sx * 2.05, 0, 1.45), "STONE", 0.06, "BRICK", "sides")
        box((0.96, 0.96, 0.26), (sx * 2.05, 0, 2.72), "WHITE", 0.09)
        sphere(0.32, (sx * 2.05, 0, 3.12), "GLOW")
    box((3.5, 0.3, 0.7), (0, 0, 2.25), "BLUE", 0.1, "SIGN", "sides")
    box((3.7, 0.4, 0.14), (0, 0, 2.66), "YELLOW", 0.05)
    if K.LOD < 2:
        for sx in (-1, 1):
            sphere(0.13, (sx * 1.3, 0, 2.82), "RED", seg=((8, 5), (6, 4), (6, 3)))


def build_flowerbed():                                          # кругла клумба Ø 2,1 з камінцями
    cyl(0.9, 0.84, 0.26, (0, 0, 0.13), "SOIL", sides=(14, 10, 7))
    n = (10, 8, 6)[K.LOD]
    for i in range(n):
        a = i * 2 * math.pi / n
        blob(0.24, (0.9 * math.cos(a), 0.9 * math.sin(a), 0.21), ("WHITE", "STONE")[i % 2], (1.1, 1.1, 0.8), RZ(math.degrees(a)), 0.08, sub=(1, 1, 1))
    blob(0.6, (0, 0, 0.26), "LEAF", (1.2, 1.2, 0.4), jitter=0.05, sub=(2, 1, 1))
    for i, (x, y, h, col) in enumerate(((0, 0.05, 0.95, "RED"), (-0.45, -0.2, 0.7, "PINK"), (0.45, -0.25, 0.75, "YELLOW"), (-0.3, 0.42, 0.8, "WHITE"), (0.35, 0.4, 0.85, "PINK"))):
        flower(x, y, h, col, 1.15)


def build_flowerbox():                                          # клумба-ящик 2,0 × 0,7 × 1,1
    box((2.0, 0.7, 0.46), (0, 0, 0.23), "WOOD", 0.07)
    if K.LOD < 2:
        for sx in (-1, 1):
            box((0.14, 0.76, 0.5), (sx * 0.72, 0, 0.25), "WOOD_D", 0.04)
    box((1.8, 0.5, 0.04), (0, 0, 0.47), "SOIL", 0)
    blob(0.3, (0, 0, 0.5), "LEAF", (2.6, 0.75, 0.45), jitter=0.05, sub=(2, 1, 1))
    for i, col in enumerate(("RED", "YELLOW", "PINK")):
        flower(-0.62 + i * 0.62, 0, 0.92 + 0.08 * (i % 2), col, 1.05)


def build_bin():                                                # урна-бочечка 0,6 × 0,95
    cyl(0.22, 0.26, 0.12, (0, 0, 0.06), "DARK", sides=(12, 8, 6))
    sphere(0.3, (0, 0, 0.46), "GREEN", (1, 1, 1.25), seg=((12, 6), (8, 4), (6, 3)))
    cyl(0.27, 0.22, 0.14, (0, 0, 0.84), "YELLOW", sides=(12, 8, 6))
    cyl(0.17, 0.17, 0.02, (0, 0, 0.905), "DARK", sides=(12, 8, 6))
    if K.LOD < 2:
        box((0.2, 0.03, 0.2), (0, -0.295, 0.5), "WHITE", 0.03)


def build_notice():                                             # стенд оголошень 2,3 × 2,5 з дашком
    for sx in (-1, 1):
        box((0.18, 0.18, 2.1), (sx * 0.95, 0, 1.05), "WOOD_D", 0.04)
        if K.LOD < 2:
            sphere(0.13, (sx * 0.95, 0, 0.11), "STONE", (1.4, 1.4, 0.8), seg=((8, 4), (6, 3), (6, 3)))
    box((1.9, 0.14, 1.2), (0, 0, 1.4), "WOOD", 0.04, "NOTICE")
    box((2.3, 0.75, 0.16), (0, -0.05, 2.25), "RED", 0.06, rot=RX(12))
    if K.LOD < 2:
        box((2.36, 0.12, 0.2), (0, -0.4, 2.14), "WHITE", 0.05, rot=RX(12))


def build_flagpole():                                           # флагшток 6,3 м із прапором
    cyl(0.5, 0.44, 0.2, (0, 0, 0.1), "STONE", sides=(12, 8, 6))
    cyl(0.32, 0.26, 0.2, (0, 0, 0.3), "WHITE", sides=(12, 8, 6))
    cyl(0.08, 0.06, 5.7, (0, 0, 3.25), "GREY", sides=(10, 8, 5))
    sphere(0.16, (0, 0, 6.15), "YELLOW", seg=((10, 6), (8, 4), (6, 4)))
    box((1.6, 0.04, 1.06), (0.87, 0, 5.4), "BLUE", 0, "FLAG", "sides")


def build_bikerack():                                           # велопарковка 2,6 × 0,7 × 0,9, чотири дуги
    for sy in (-1, 1):
        box((2.6, 0.14, 0.08), (0, sy * 0.26, 0.04), "DARK", 0.03)
    for i in range(4):
        x, k = -0.96 + i * 0.64, ("BLUE", "RED", "YELLOW", "GREEN")[i]
        pts = [(x, -0.26, 0.04), (x, -0.26, 0.62), (x, -0.14, 0.84), (x, 0.14, 0.84), (x, 0.26, 0.62), (x, 0.26, 0.04)]
        if K.LOD == 2:
            pts = [pts[0], (x, -0.26, 0.84), (x, 0.26, 0.84), pts[5]]
        for a, b in zip(pts, pts[1:]):
            tube(a, b, 0.05, k)
            if K.LOD == 0 and b[2] > 0.1:
                sphere(0.052, b, k, seg=((8, 4), (6, 3), (5, 3)))


def build_fountain():                                           # питний фонтанчик 0,7 × 1,05
    cyl(0.3, 0.26, 0.14, (0, 0, 0.07), "STONE", sides=(12, 8, 6))
    cyl(0.2, 0.16, 0.66, (0, 0, 0.47), "RED", sides=(12, 8, 6))
    sphere(0.34, (0, 0, 0.86), "WHITE", (1, 1, 0.5), seg=((12, 6), (8, 4), (6, 3)))
    cyl(0.25, 0.25, 0.02, (0, 0, 0.99), "BLUE", sides=(12, 8, 6))
    if K.LOD < 2:
        tube((0, 0.2, 0.95), (0, 0.2, 1.12), 0.035, "GREY")
        tube((0, 0.2, 1.12), (0, 0.06, 1.14), 0.035, "GREY")
        sphere(0.06, (0, -0.2, 0.55), "YELLOW", seg=((8, 4), (6, 3), (5, 3)))


def build_goal():                                               # футбольні ворота 3,3 × 1,2 × 2,2
    for sx in (-1, 1):
        tube((sx * 1.5, 0, 0), (sx * 1.5, 0, 2.0), 0.09, "WHITE")
        tube((sx * 1.5, 0, 2.0), (sx * 1.5, 1.0, 0.09), 0.05, "RED")
        if K.LOD < 2:
            tube((sx * 1.5, 0, 0.06), (sx * 1.5, 1.0, 0.06), 0.05, "RED")
            sphere(0.095, (sx * 1.5, 0, 2.0), "WHITE", seg=((8, 4), (6, 3), (5, 3)))
    tube((-1.5, 0, 2.0), (1.5, 0, 2.0), 0.09, "WHITE")
    tube((-1.5, 1.0, 0.06), (1.5, 1.0, 0.06), 0.05, "RED")
    box((3.0, 0.02, 2.236), (0, 0.5, 1.03), "WHITE", 0, "NET", "sides", rot=RX(26.565))


def build_pullup():                                             # турніки двох висот 2,7 × 2,5
    for x, h in ((-1.2, 2.3), (0, 2.3), (1.2, 1.8)):
        cyl(0.16, 0.13, 0.14, (x, 0, 0.07), "STONE", sides=(10, 8, 5))
        tube((x, 0, 0.1), (x, 0, h), 0.08, "BLUE")
        sphere(0.13, (x, 0, h + 0.04), "YELLOW", seg=((10, 6), (8, 4), (6, 3)))
    tube((-1.2, 0, 2.1), (0, 0, 2.1), 0.045, "RED")
    tube((0, 0, 1.6), (1.2, 0, 1.6), 0.045, "RED")


def build_teambench():                                          # лава запасних під дашком 3,4 × 1,5 × 2,3
    box((2.8, 0.5, 0.12), (0, 0.15, 0.46), "WOOD", 0.04)
    for sx in (-1, 1):
        box((0.16, 0.44, 0.42), (sx * 1.1, 0.15, 0.21), "DARK", 0.04)
        tube((sx * 1.5, -0.5, 0), (sx * 1.5, -0.5, 2.0), 0.07, "YELLOW")
    box((3.2, 0.14, 2.0), (0, 0.62, 1.0), "BLUE", 0.05)
    box((3.4, 1.5, 0.2), (0, 0.02, 2.14), "RED", 0.08, rot=RX(-7))
    if K.LOD < 2:
        box((2.8, 0.1, 0.34), (0, 0.52, 0.92), "WOOD", 0.04)


def build_swing():                                              # гойдалка: рама 3,2 × 1,7 × 2,5; сидіння — окрема модель
    for sx in (-1, 1):
        for sy in (-1, 1):
            tube((sx * 1.45, sy * 0.8, 0.04), (sx * 1.45, 0, 2.4), 0.075, ("BLUE", "RED")[sx > 0])
        sphere(0.14, (sx * 1.45, 0, 2.42), "YELLOW", seg=((10, 6), (8, 4), (6, 3)))
    tube((-1.45, 0, 2.4), (1.45, 0, 2.4), 0.075, "YELLOW")


def build_swing_seat():                                         # сидіння гойдалки: опорна точка — вісь на перекладині (Z = 0), гойдається довкола X
    for sx in (-1, 1):
        tube((sx * 0.26, 0, 0), (sx * 0.26, 0, -1.85), 0.022, "DARK", sides=(5, 4, 3))
    box((0.66, 0.3, 0.09), (0, 0, -1.88), "RED", 0.035)


def build_seesaw():                                             # опора гойдалки-балансира 0,6 × 0,6 × 0,7; дошка — окрема модель
    box((0.6, 0.5, 0.62), (0, 0, 0.31), "BLUE", 0.06, taper=(0.45, 0.8))
    tube((0, -0.3, 0.64), (0, 0.3, 0.64), 0.07, "YELLOW")


def build_seesaw_plank():                                       # дошка балансира 3,2 × 0,36: опорна точка — вісь (Z = 0), хитається довкола Y
    box((3.2, 0.36, 0.1), (0, 0, 0.1), "RED", 0.04)
    for sx in (-1, 1):
        box((0.36, 0.36, 0.06), (sx * 1.3, 0, 0.17), "YELLOW", 0.025)
        tube((sx * 0.98, -0.12, 0.14), (sx * 0.98, -0.12, 0.42), 0.03, "DARK", sides=(6, 5, 4))
        tube((sx * 0.98, 0.12, 0.14), (sx * 0.98, 0.12, 0.42), 0.03, "DARK", sides=(6, 5, 4))
        tube((sx * 0.98, -0.16, 0.42), (sx * 0.98, 0.16, 0.42), 0.035, "DARK", sides=(6, 5, 4))


def build_sandbox():                                            # пісочниця 2,6 × 2,6 × 0,5
    for i in range(4):
        box((2.1, 0.3, 0.34), (0, 0, 0), ("RED", "YELLOW", "BLUE", "GREEN")[i], 0.09, rot=RZ(i * 90) @ T3(0, -1.15, 0.17))
        sphere(0.24, (0, 0, 0), "WHITE", (1, 1, 1.1), RZ(i * 90) @ T3(1.15, -1.15, 0.27), seg=((10, 6), (8, 4), (6, 3)))
    box((2.1, 2.1, 0.2), (0, 0, 0.1), "SAND", 0)
    blob(0.5, (0.35, 0.3, 0.3), "SAND", (1.2, 1.0, 0.5), jitter=0.05, sub=(2, 1, 1))
    if K.LOD < 2:
        cyl(0.13, 0.17, 0.24, (-0.5, -0.4, 0.32), "BLUE", sides=(10, 8, 6))
        box((0.06, 0.34, 0.03), (-0.15, -0.6, 0.22), "RED", 0.012, rot=RZ(35))


def build_track():                                              # секція бігової доріжки 4,0 × 2,5; стикується по X
    box((4.0, 2.5, 0.04), (0, 0, 0.02), "ORANGE", 0, "LANES", (0, 0, 1))


def build_hopscotch():                                          # класики на асфальті 1,2 × 3,0
    box((1.2, 3.0, 0.02), (0, 0, 0.01), "GREY", 0, "HOP", (0, 0, 1))


def build_ball():                                               # футбольний мʼяч Ø 0,4 (трохи більший за справжній — краще видно)
    sphere(0.2, (0, 0, 0.2), "WHITE", tile="BALL", seg=((14, 8), (10, 6), (8, 5)))


MODELS = [("Fence", build_fence, 3), ("Gate", build_gate, 3), ("Flowerbed", build_flowerbed, 3), ("FlowerBox", build_flowerbox, 3),
          ("Bin", build_bin, 3), ("NoticeBoard", build_notice, 3), ("Flagpole", build_flagpole, 3), ("BikeRack", build_bikerack, 3),
          ("DrinkingFountain", build_fountain, 3), ("SoccerGoal", build_goal, 3), ("PullUpBar", build_pullup, 3),
          ("TeamBench", build_teambench, 3), ("Swing", build_swing, 3), ("Swing_Seat", build_swing_seat, 3),
          ("Seesaw", build_seesaw, 3), ("Seesaw_Plank", build_seesaw_plank, 3), ("Sandbox", build_sandbox, 3),
          ("RunningTrack", build_track, 1), ("Hopscotch", build_hopscotch, 1), ("Ball", build_ball, 3)]


def build_gate_b():                                             # святкова брама школи 5,6 × 4,3: пухкі сині стовпи, червона дуга, зірка; стовпи на ±2,3 м
    for sx in (-1, 1):
        cyl(0.62, 0.56, 0.4, (sx * 2.3, 0, 0.2), "WHITE", sides=(14, 10, 6))
        for i in range(3):
            cyl(0.48, 0.48, 0.8, (sx * 2.3, 0, 0.8 + i * 0.8), ("BLUE", "WHITE", "BLUE")[i], sides=(14, 10, 6))
        sphere(0.56, (sx * 2.3, 0, 2.95), "YELLOW", seg=((12, 8), (8, 6), (6, 4)))
    n = (8, 6, 4)[K.LOD]
    pts = [(-2.3 + 4.6 * i / n, 0, 3.0 + 0.95 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for p0, p1 in zip(pts, pts[1:]):
        tube(p0, p1, 0.26, "RED", sides=(10, 8, 5))
    cyl(0.62, 0.62, 0.2, (0, 0, 4.0), "YELLOW", RX(90), sides=(5, 5, 5))          # пʼятикутний медальйон
    tube((0, 0, 4.4), (0, 0, 6.15), 0.16, "BLUE", sides=(8, 6, 5))                # щогла: гра вішає над брамою двобічний годинник на висоті 7,1 м
    cyl(0.34, 0.26, 0.2, (0, 0, 6.2), "YELLOW", sides=(10, 8, 6))
    if K.LOD < 2:
        cyl(0.4, 0.4, 0.24, (0, 0, 4.0), "WHITE", RX(90), sides=(5, 5, 5))
        for sx in (-1, 1):
            sphere(0.2, (sx * 1.25, 0, 3.72), "GLOW", seg=((8, 5), (6, 4), (5, 3)))


def build_school():                                             # будівля школи 11,2 × 8,0 × 8,6: вежа з ґанком і два крила; габарити й фасад — як у S_Building гри
    def win(x, y, z, w=0.9, h=1.1):                             # вікно на фасаді (лице на −Y)
        box((w + 0.2, 0.12, h + 0.2), (x, y, z), "WHITE", 0); box((w, 0.14, h), (x, y - 0.02, z), "BLUE", 0)
        if K.LOD == 0:
            box((0.06, 0.16, h), (x, y - 0.03, z), "WHITE", 0); box((w, 0.16, 0.06), (x, y - 0.03, z), "WHITE", 0)
    box((11.1, 4.9, 4.8), (0, 1.48, 2.4), "WHITE", 0.16)                            # крила
    box((11.3, 5.1, 0.7), (0, 1.48, 0.35), "YELLOW", 0.1)                           # цоколь
    box((11.6, 5.4, 1.5), (0, 1.48, 5.5), "RED", 0.14, taper=(0.9, 0.5))            # дах крил
    box((7.3, 5.6, 7.0), (0, 1.22, 3.5), "WHITE", 0.18)                             # вежа
    box((7.5, 5.8, 0.75), (0, 1.22, 0.37), "YELLOW", 0.1)
    box((7.8, 6.1, 1.6), (0, 1.22, 7.8), "RED", 0.14, taper=(0.55, 0.45))           # дах вежі
    box((7.5, 5.8, 0.3), (0, 1.22, 6.9), "BLUE", 0.08)                              # карниз
    sphere(0.28, (0, 1.22, 8.75), "YELLOW", seg=((8, 5), (6, 4), (5, 3)))
    cyl(0.95, 0.95, 0.04, (0, -1.585, 5.2), "BLUE", RX(90), sides=(16, 10, 8))          # обідок годинника (сам годинник малює гра)
    box((2.4, 0.2, 2.6), (0, -1.56, 1.5), "BLUE", 0.2)                              # двері
    if K.LOD < 2:
        box((0.06, 0.24, 2.4), (0, -1.6, 1.4), "WHITE", 0); sphere(0.09, (0.3, -1.7, 1.4), "YELLOW", seg=((8, 5), (6, 4), (5, 3)))
    box((4.2, 2.4, 0.3), (0, -2.4, 3.1), "RED", 0.1)                                # дашок ґанку
    for sx in (-1, 1):
        cyl(0.24, 0.24, 3.0, (sx * 1.2, -2.6, 1.5), "WHITE", sides=(10, 8, 6)); sphere(0.3, (sx * 1.2, -2.6, 0.2), "YELLOW", (1, 1, 0.6), seg=((8, 5), (6, 4), (5, 3)))
    for i in range(3):                                          # сходинки
        box((4.4 - i * 0.5, 0.5, 0.2), (0, -2.9 + i * 0.5, 0.1 + i * 0.2), "STONE", 0.04)
    for sx in (-1, 1):                                          # вікна вежі й крил
        win(sx * 2.4, -1.58, 2.0); win(sx * 2.4, -1.58, 4.4)
        for j in range(2):
            win(sx * (4.3 + j * 0.0), -0.97, 1.9 + j * 1.9)
    if K.LOD < 2:
        for sx in (-1, 1):                                      # кущі біля ґанку
            sphere(0.6, (sx * 3.0, -2.2, 0.45), "LEAF", (1.2, 1, 0.8), seg=((10, 6), (8, 4), (6, 3)))


def build_lesson_pad():                                         # плита перед будиночком уроку Ø 3,0 × 0,16: білий обідок, синя середина, жовті «кнопки»; кольорове кільце малює гра
    cyl(1.5, 1.42, 0.1, (0, 0, 0.05), "WHITE", sides=(20, 12, 8))
    cyl(1.22, 1.22, 0.14, (0, 0, 0.07), "BLUE", sides=(20, 12, 8))
    for i in range((8, 8, 0)[K.LOD]):
        a = math.radians(i * 45 + 22.5)
        sphere(0.11, (1.34 * math.cos(a), 1.34 * math.sin(a), 0.1), "YELLOW", (1, 1, 0.6), seg=((8, 4), (6, 3), (5, 3)))


MODELS += [("Gate_B", build_gate_b, 3), ("School", build_school, 3), ("LessonPad", build_lesson_pad, 3)]


def scene(put, slab, flat):                                     # сценка двору для превʼю
    g1, g2 = flat("PV_Grass1", (0.30, 0.72, 0.22)), flat("PV_Grass2", (0.38, 0.80, 0.26))
    for i in range(-8, 8):                                      # трава «в клітинку»
        for j in range(-6, 6):
            slab("PV_G", (2, 2, 0.1), (i * 2 + 1, j * 2 + 1, -0.05), (g1, g2)[(i + j) % 2])
    slab("PV_Path", (3.4, 24, 0.1), (0, 0, -0.03), flat("PV_Asphalt", (0.82, 0.74, 0.56)))
    put("Gate_LOD0", (0, 6, 0))
    for i in range(3):
        put("Fence_LOD0", (-4.0 - i * 3, 6, 0)); put("Fence_LOD0", (4.0 + i * 3, 6, 0))
    put("Flagpole_LOD0", (3.3, 4.2, 0)); put("NoticeBoard_LOD0", (-3.8, 4.2, 0)); put("Bin_LOD0", (-2.2, 3.6, 0))
    put("Flowerbed_LOD0", (-3.6, 0.4, 0)); put("FlowerBox_LOD0", (2.9, 1.2, 0), 90); put("DrinkingFountain_LOD0", (2.5, 3.0, 0))
    put("BikeRack_LOD0", (-6.4, 3.4, 0)); put("Hopscotch", (0, -1.8, 0.03))
    put("RunningTrack", (8, -5.2, 0)); put("RunningTrack", (12, -5.2, 0))
    put("SoccerGoal_LOD0", (11.5, 2.8, 0), -35); put("Ball_LOD0", (9.4, 1.0, 0)); put("TeamBench_LOD0", (6.6, 3.6, 0), 15)
    put("PullUpBar_LOD0", (-9.4, 0.8, 0), 20)
    put("Swing_LOD0", (-7.0, -2.6, 0), 15); put("Swing_Seat_LOD0", (-7.55, -2.75, 2.4), 15); put("Swing_Seat_LOD0", (-6.45, -2.45, 2.4), 15)
    put("Seesaw_LOD0", (5.6, -1.4, 0), -20).name = "PV_S"; o = put("Seesaw_Plank_LOD0", (5.6, -1.4, 0.64), -20); o.rotation_euler[1] = math.radians(10)
    put("Sandbox_LOD0", (-3.4, -4.2, 0), 10)
    return (4.5, -17.5, 9.0), (0.6, 0.2, 0.9), 34


K.setup("Yard", SW, TILES, seed=78)
paint_atlas()
K.build(MODELS)
K.preview(scene, __file__)
