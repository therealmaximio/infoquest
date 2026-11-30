# ============================================================================
#  ІнфоКвест · набір Fest — свята шкільного року (крім зимових)
#  20 моделей у «пухкому» мультяшному стилі, три рівні деталізації (SM_Fest_<Імʼя>_LOD0/1/2):
#    1 вересня й останній дзвоник: Bell (дзвоник на постаменті), Bouquet, Balloons, BalloonArch, Bunting, Banner
#    Великдень:                    Pysanka_A / _B / _C, Paska, EasterBasket, Willow
#    День вишиванки:               Rushnyk (рушник на стійці), Wreath (вінок зі стрічками), Sunflower
#    Випускний:                    Stage (сцена, є _COL), GradCap, ConfettiCannon
#    Осінь:                        Pumpkin, Sheaf (сніп)
#  Blender 4.5 LTS:  blender -b --factory-startup -P assets/src/fest_props.py [-- --preview]
#  Один матеріал MAT_Fest_Atlas, атлас 1024 px T_Fest_BC, світіння немає. Тексту в текстурах немає.
#  Bunting і Banner стикуються по X (крок 4 м). Опорна точка — центр основи (Z = 0).
#  Зимові свята вже є в грі: iqa_newyear.js, iqa_xmas.js.
#  Спільний каркас — assets/src/iqkit.py, має лежати поруч.
# ============================================================================
import bpy, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iqkit as K
from iqkit import noise, canvas, put, grid, rect, circ, line, shade, c3, box, cyl, sphere, blob, tube, RX, RY, RZ, T3

SW = {"WHITE": (0.97, 0.97, 0.95), "GREY": (0.68, 0.70, 0.74), "DARK": (0.24, 0.26, 0.32), "RED": (0.94, 0.18, 0.14),
      "YELLOW": (1.0, 0.80, 0.08), "BLUE": (0.10, 0.46, 0.95), "GREEN": (0.20, 0.70, 0.22), "LEAF": (0.46, 0.86, 0.26),
      "ORANGE": (0.97, 0.50, 0.12), "PINK": (0.98, 0.50, 0.70), "PURPLE": (0.58, 0.36, 0.86), "GOLD": (1.0, 0.76, 0.16),
      "WOOD": (0.93, 0.76, 0.50), "WOOD_D": (0.62, 0.42, 0.25), "NAVY": (0.16, 0.24, 0.50), "BROWN": (0.70, 0.46, 0.24),
      "CREAM": (0.98, 0.93, 0.80), "TEAL": (0.17, 0.72, 0.72), "WHEAT": (0.96, 0.80, 0.38), "BLACK": (0.14, 0.14, 0.17)}
TILES = {"PYS_A": (0, 128, 128, 64), "PYS_B": (128, 128, 128, 64), "PYS_C": (256, 128, 128, 64), "RUSH": (384, 128, 128, 256),
         "BANNER": (512, 128, 256, 128)}
S_SM = ((8, 5), (6, 4), (5, 3))


def paint_atlas():
    T = canvas("PYS_A", SW["RED"], 0.02)                         # писанка: червона із зигзагом
    Y, X = grid(T)
    zig = np.abs((X % 16) - 8)
    T[np.abs(Y - 24 - zig) < 2.2] = c3(SW["WHITE"]); T[np.abs(Y - 40 + zig) < 2.2] = c3(SW["YELLOW"])
    for y in (8, 54):
        rect(T, 0, y, 128, y + 3, SW["BLACK"])
    put("PYS_A", T)

    T = canvas("PYS_B", SW["YELLOW"], 0.02)                      # жовта з ромбами
    Y, X = grid(T)
    d = np.abs((X % 32) - 16) + np.abs(Y - 32) * 1.2
    T[d < 14] = c3(SW["GREEN"]); T[d < 8] = c3(SW["RED"]); T[d < 3] = c3(SW["WHITE"])
    for y in (4, 56):
        rect(T, 0, y, 128, y + 4, SW["RED"])
    put("PYS_B", T)

    T = canvas("PYS_C", SW["BLUE"], 0.02)                        # синя із зірочками
    Y, X = grid(T)
    for i in range(8):
        cx = 8 + i * 16
        T[(np.abs(X - cx) < 1.6) & (np.abs(Y - 32) < 9)] = c3(SW["WHITE"]); T[(np.abs(Y - 32) < 1.6) & (np.abs(X - cx) < 6)] = c3(SW["WHITE"])
    for y in (12, 50):
        rect(T, 0, y, 128, y + 3, SW["YELLOW"])
    put("PYS_C", T)

    T = canvas("RUSH", SW["WHITE"], 0.03)                        # рушник: вишивка хрестиком на кінцях
    Y, X = grid(T)
    cell = ((X // 4).astype(int) + (Y // 4).astype(int)) % 2 == 0
    for y0 in (20, 196):
        yy = Y - y0
        dm = np.abs((X % 32) - 16) + np.abs(yy - 20)
        band = (yy >= 0) & (yy < 40)
        T[band & (dm < 16) & cell] = c3(SW["RED"]); T[band & (dm < 8)] = c3(SW["BLACK"]); T[band & (dm < 3)] = c3(SW["RED"])
        for dy in (-8, 46):
            rect(T, 0, y0 + dy, 128, y0 + dy + 3, SW["RED"]); rect(T, 0, y0 + dy + 5, 128, y0 + dy + 7, SW["BLACK"])
    T[:, :3] = c3(SW["RED"]); T[:, -3:] = c3(SW["RED"])
    put("RUSH", T)

    T = canvas("BANNER", SW["BLUE"], 0.02)                       # святкова розтяжка: синьо-жовта з ромбами
    T[64:] = c3(SW["YELLOW"])
    Y, X = grid(T)
    d = np.abs((X % 32) - 16) + np.abs(Y - 64)
    T[d < 12] = c3(SW["WHITE"]); T[d < 6] = c3(SW["RED"])
    T[:4] = c3(SW["WHITE"]); T[-4:] = c3(SW["WHITE"])
    put("BANNER", T * (0.94 + 0.08 * np.sin(X / 256 * 6 * math.pi))[..., None])


# ----------------------------- МОДЕЛІ ---------------------------------------
def flower(x, y, h, col, s=1.0, face=-35, base=0.0):
    """Велика квітка: стебло, пʼять пелюсток і серединка; на LOD2 пелюстки зливаються в один диск."""
    tube((x, y, base), (x, y, h), 0.035 * s, "GREEN", sides=(6, 5, 4))
    M = T3(x, y, h) @ RX(face)
    if K.LOD < 2:
        for i in range(5):
            a = math.radians(i * 72 + 18)
            sphere(0.12 * s, (0, 0, 0), col, (1, 1, 0.5), M @ T3(0.15 * s * math.cos(a), 0.15 * s * math.sin(a), 0), seg=((8, 4), (6, 3), (5, 3)))
    else:
        sphere(0.25 * s, (0, 0, 0), col, (1, 1, 0.3), M, seg=((8, 4), (6, 3), (6, 3)))
    sphere(0.10 * s, (0, 0, 0), "YELLOW" if col != "YELLOW" else "ORANGE", (1, 1, 0.7), M @ T3(0, 0, 0.04 * s), seg=S_SM)


def vase(kind, h=0.5):
    cyl(0.16, 0.2, 0.06, (0, 0, 0.03), kind, sides=(12, 8, 6))
    sphere(0.24, (0, 0, h * 0.45), kind, (1, 1, h * 1.7), seg=((12, 6), (8, 4), (6, 3)))
    cyl(0.12, 0.16, 0.12, (0, 0, h - 0.02), kind, sides=(12, 8, 6))


def build_bell():                                               # шкільний дзвоник на постаменті, 1,5 м
    box((0.7, 0.7, 0.16), (0, 0, 0.08), "GREY", 0.05)
    box((0.5, 0.5, 0.5), (0, 0, 0.41), "BLUE", 0.07)
    cyl(0.34, 0.12, 0.44, (0, 0, 0.9), "GOLD", sides=(14, 10, 6))
    cyl(0.37, 0.34, 0.06, (0, 0, 0.69), "GOLD", sides=(14, 10, 6))
    sphere(0.13, (0, 0, 1.12), "GOLD", seg=((10, 6), (8, 4), (6, 3)))
    cyl(0.045, 0.045, 0.26, (0, 0, 1.3), "WOOD_D", sides=(8, 6, 4))
    sphere(0.07, (0, 0, 1.45), "WOOD_D", seg=S_SM)
    for s in (-1, 1):                                           # бант
        sphere(0.14, (s * 0.14, -0.1, 1.2), "RED", (1.2, 0.5, 0.8), seg=S_SM)
        if K.LOD < 2:
            box((0.09, 0.03, 0.3), (0, 0, 0), "RED", 0.012, rot=T3(s * 0.08, -0.13, 1.04) @ RY(s * 18))
    sphere(0.06, (0, -0.12, 1.2), "YELLOW", seg=S_SM)


def build_bouquet():                                            # букет у вазі, 1,1 м
    vase("TEAL")
    for i, (x, y, h, col) in enumerate(((0, 0, 1.0, "RED"), (-0.2, -0.05, 0.85, "PINK"), (0.2, -0.06, 0.9, "YELLOW"), (-0.1, 0.16, 0.92, "WHITE"), (0.12, 0.15, 0.8, "PURPLE"))[:(5, 5, 3)[K.LOD]]):
        flower(x, y, h, col, 0.9, -30, 0.4)
    if K.LOD < 2:
        for a in (30, 150, 270):
            sphere(0.09, (0, 0, 0), "LEAF", (2.2, 0.8, 0.35), RZ(a) @ T3(0.2, 0, 0.56) @ RY(-30), seg=S_SM)


def build_balloons():                                           # три кульки на тягарці, 2,3 м
    box((0.3, 0.3, 0.14), (0, 0, 0.07), "DARK", 0.05)
    for i, (x, y, z, k) in enumerate(((-0.28, 0.05, 1.7, "RED"), (0.26, -0.04, 1.82, "YELLOW"), (0.0, 0.1, 2.05, "BLUE"))):
        tube((0, 0, 0.14), (x, y, z - 0.3), 0.012, "WHITE", sides=(4, 4, 3))
        sphere(0.26, (x, y, z), k, (1, 1, 1.2), seg=((12, 8), (10, 6), (6, 4)))
        if K.LOD < 2:
            cyl(0.045, 0.02, 0.06, (x, y, z - 0.32), k, sides=(6, 5, 4))


def build_balloon_arch():                                       # арка з кульок 5,6 × 3,3; прохід 4,2 м
    n = (17, 13, 9)[K.LOD]
    for i in range(n):
        a = math.pi * i / (n - 1)
        rad = 0.4 * (17 / n) ** 0.5
        x, z = 2.4 * math.cos(a), rad + 2.5 * math.sin(a)
        sphere(rad, (x, (-0.12, 0.12)[i % 2], z), ("BLUE", "YELLOW")[i % 2], seg=((10, 6), (8, 4), (6, 3)))
    for sx in (-1, 1):
        box((0.6, 0.6, 0.2), (sx * 2.4, 0, 0.1), "DARK", 0.06)


def build_bunting():                                            # гірлянда синьо-жовтих прапорців 4,0 × 3,2; стикується по X
    for sx in (-1, 1):
        tube((sx * 2.0, 0, 0), (sx * 2.0, 0, 3.1), 0.07, "WHITE")
        sphere(0.12, (sx * 2.0, 0, 3.14), "YELLOW", seg=((10, 6), (8, 4), (6, 3)))
    n = (8, 8, 6)[K.LOD]
    zs = lambda x: 3.0 - 0.5 * (1 - (x / 2.0) ** 2)
    pts = [(-2.0 + 4.0 * i / 6, 0, zs(-2.0 + 4.0 * i / 6)) for i in range(7)] if K.LOD < 2 else [(-2, 0, 3.0), (0, 0, 2.5), (2, 0, 3.0)]
    for a, b in zip(pts, pts[1:]):
        tube(a, b, 0.02, "DARK", sides=(5, 4, 3))
    for i in range(n):
        x = -1.65 + 3.3 * i / (n - 1)
        box((0.4, 0.03, 0.5), (0, 0, 0), ("BLUE", "YELLOW")[i % 2], 0, taper=(0.06, 1), rot=T3(x, 0, zs(x) - 0.28) @ RY(180))


def build_banner():                                             # святкова розтяжка 4,2 × 3,2 на двох стійках
    for sx in (-1, 1):
        cyl(0.24, 0.2, 0.16, (sx * 2.0, 0, 0.08), "GREY", sides=(10, 8, 6))
        tube((sx * 2.0, 0, 0.1), (sx * 2.0, 0, 3.1), 0.07, "WHITE")
        sphere(0.12, (sx * 2.0, 0, 3.14), "RED", seg=((10, 6), (8, 4), (6, 3)))
    box((3.9, 0.05, 1.1), (0, 0, 2.4), "WHITE", 0, "BANNER", "sides")


def build_pysanka(tile, kind):
    def f():                                                    # писанка-велетень на підставці, 0,95 м
        cyl(0.22, 0.16, 0.1, (0, 0, 0.05), "WOOD_D", sides=(12, 8, 6))
        sphere(0.3, (0, 0, 0.52), kind, (1, 1, 1.38), tile=tile, seg=((14, 8), (10, 6), (8, 5)))
    return f


def build_paska():                                              # паска на тарелі, 0,75 м
    cyl(0.4, 0.36, 0.05, (0, 0, 0.025), "WHITE", sides=(14, 10, 6))
    cyl(0.26, 0.29, 0.42, (0, 0, 0.26), "BROWN", sides=(14, 10, 6))
    sphere(0.31, (0, 0, 0.5), "CREAM", (1, 1, 0.62), seg=((14, 8), (10, 6), (6, 4)))            # глазур
    if K.LOD < 2:
        for i in range(5):
            a = i * 1.257
            sphere(0.1, (0.24 * math.cos(a), 0.24 * math.sin(a), 0.4), "CREAM", (0.8, 0.8, 1.3), seg=S_SM)   # патьоки
        for i in range(9):
            a, r_ = i * 2.39996, 0.2 * math.sqrt((i + 0.5) / 9)
            sphere(0.03, (r_ * math.cos(a), r_ * math.sin(a), 0.68 - 0.4 * r_ * r_), ("RED", "YELLOW", "BLUE", "GREEN", "PINK")[i % 5], seg=S_SM)


def build_basket():                                             # великодній кошик 0,8 × 0,95
    cyl(0.28, 0.38, 0.34, (0, 0, 0.17), "WOOD", sides=(14, 10, 6))
    cyl(0.4, 0.4, 0.06, (0, 0, 0.35), "WOOD_D", sides=(14, 10, 6))
    cyl(0.34, 0.34, 0.02, (0, 0, 0.37), "WHITE", sides=(14, 10, 6))
    pts = [(-0.38, 0, 0.36), (-0.34, 0, 0.72), (-0.14, 0, 0.9), (0.14, 0, 0.9), (0.34, 0, 0.72), (0.38, 0, 0.36)]
    if K.LOD == 2:
        pts = [pts[0], (-0.3, 0, 0.9), (0.3, 0, 0.9), pts[5]]
    for a, b in zip(pts, pts[1:]):
        tube(a, b, 0.035, "WOOD_D", sides=(6, 5, 4))
    for i, (x, y, k) in enumerate(((-0.14, -0.1, "RED"), (0.14, -0.08, "YELLOW"), (0, 0.14, "BLUE"), (-0.02, -0.02, "GREEN"))[:(4, 4, 3)[K.LOD]]):
        sphere(0.1, (x, y, 0.44 + 0.04 * (i == 3)), k, (1, 1, 1.3), RX(40) if i < 3 else None, seg=((8, 5), (6, 4), (5, 3)))


def build_willow():                                             # верба у вазі, 1,5 м
    vase("BLUE")
    for i in range((5, 4, 3)[K.LOD]):
        a = math.radians(i * 72 + 10)
        p1 = (0.34 * math.cos(a), 0.34 * math.sin(a), 1.35 + 0.1 * (i % 2))
        tube((0, 0, 0.45), p1, 0.02, "WOOD_D", sides=(5, 4, 3))
        for j in range((4, 3, 2)[K.LOD]):
            t = 0.4 + 0.18 * j
            sphere(0.05, (p1[0] * t, p1[1] * t, 0.45 + (p1[2] - 0.45) * t), "GREY", (1, 1, 1.4), seg=S_SM)   # котики


def build_rushnyk():                                            # рушник на стійці 1,3 × 1,7
    for sx in (-1, 1):
        box((0.3, 0.3, 0.1), (sx * 0.55, 0, 0.05), "WOOD_D", 0.035)
        tube((sx * 0.55, 0, 0.08), (sx * 0.55, 0, 1.6), 0.05, "WOOD")
        sphere(0.08, (sx * 0.55, 0, 1.63), "WOOD_D", seg=S_SM)
    tube((-0.55, 0, 1.5), (0.55, 0, 1.5), 0.045, "WOOD")
    for sy in (-1, 1):                                          # полотнище перекинуте через перекладину
        box((0.7, 0.03, 1.0 + 0.12 * sy), (0, sy * 0.06, 1.02 - 0.06 * sy), "WHITE", 0, "RUSH", "sides")
    box((0.7, 0.16, 0.05), (0, 0, 1.54), "WHITE", 0.02)


def build_wreath():                                             # вінок зі стрічками на стійці, 1,7 м
    cyl(0.26, 0.2, 0.14, (0, 0, 0.07), "WOOD_D", sides=(10, 8, 6))
    tube((0, 0, 0.1), (0, 0, 1.1), 0.045, "WOOD")
    M = T3(0, 0, 1.4) @ RX(-70)
    n = (12, 9, 6)[K.LOD]
    for i in range(n):
        a = i * 2 * math.pi / n
        sphere(0.12 * (12 / n) ** 0.5, (0, 0, 0), ("RED", "YELLOW", "BLUE", "WHITE", "PINK", "LEAF")[i % 6], (1, 1, 0.75), M @ T3(0.3 * math.cos(a), 0.3 * math.sin(a), 0), seg=((8, 5), (6, 4), (5, 3)))
    for i, k in enumerate(("RED", "YELLOW", "BLUE", "GREEN", "PINK")[:(5, 5, 3)[K.LOD]]):
        box((0.06, 0.012, 0.6 + 0.08 * (i % 2)), (-0.22 + i * 0.11, 0.16, 1.0 - 0.04 * (i % 2)), k, 0)


def build_sunflower():                                          # соняшник, 1,9 м
    cyl(0.2, 0.14, 0.12, (0, 0, 0.06), "BROWN", sides=(10, 8, 6))
    tube((0, 0, 0.1), (0, 0.05, 1.6), 0.05, "GREEN")
    for s in (-1, 1):
        sphere(0.14, (0, 0, 0), "LEAF", (2.0, 1.0, 0.3), T3(s * 0.26, 0.02, 0.8 + 0.2 * s) @ RY(s * 25), seg=S_SM)
    M = T3(0, -0.02, 1.62) @ RX(-70)
    cyl(0.22, 0.22, 0.08, (0, 0, 0), "BROWN", M, sides=(12, 8, 6))
    n = (12, 9, 6)[K.LOD]
    for i in range(n):
        a = i * 2 * math.pi / n
        sphere(0.12 * (12 / n) ** 0.5, (0, 0, 0), "YELLOW", (1.5, 0.8, 0.3), M @ RZ(math.degrees(a)) @ T3(0.3, 0, 0), seg=S_SM)


def build_stage():                                              # сцена 5,0 × 3,0, поміст 0,45 м, задник і куліси
    box((5.0, 3.0, 0.45), (0, 0, 0.225), "WOOD", 0.04)
    box((5.0, 0.16, 3.0), (0, 1.42, 1.95), "NAVY", 0.05)
    for sx in (-1, 1):
        box((0.7, 0.4, 3.0), (sx * 2.15, 1.2, 1.95), "RED", 0.12)
    box((5.2, 0.5, 0.5), (0, 1.25, 3.5), "RED", 0.14)
    for i in range((5, 5, 3)[K.LOD]):
        n = (5, 5, 3)[K.LOD]
        sphere(0.2, (-1.4 + 2.8 * i / (n - 1), 1.3, 2.3 + 0.3 * (i % 2)), ("YELLOW", "WHITE")[i % 2], (1, 0.3, 1), seg=S_SM)    # зірки-кружечки на заднику
    box((1.6, 0.4, 0.22), (0, -1.7, 0.11), "WOOD_D", 0.03)      # сходинка


def build_stage_col():
    box((5.0, 3.0, 0.2), (0, 0, 0.35), "GREY", 0); box((1.6, 0.4, 0.2), (0, -1.7, 0.12), "GREY", 0)


def build_gradcap():                                            # шапка випускника на підставці, 0,7 м
    cyl(0.2, 0.16, 0.3, (0, 0, 0.15), "WOOD_D", sides=(10, 8, 6))
    cyl(0.2, 0.22, 0.16, (0, 0, 0.42), "NAVY", sides=(12, 8, 6))
    box((0.62, 0.62, 0.05), (0, 0, 0.53), "NAVY", 0.015, rot=RZ(20))
    sphere(0.045, (0, 0, 0.57), "GOLD", seg=S_SM)
    if K.LOD < 2:
        tube((0, 0, 0.57), (0.3, -0.1, 0.56), 0.012, "GOLD", sides=(4, 4, 3))
        tube((0.3, -0.1, 0.56), (0.31, -0.11, 0.34), 0.03, "GOLD", sides=(5, 4, 3))


def build_cannon():                                             # хлопавка з конфеті, 1,0 м
    M = RX(-30)
    cyl(0.07, 0.2, 0.6, (0, 0, 0), "PURPLE", T3(0, 0, 0.32) @ M, sides=(10, 8, 6))
    cyl(0.21, 0.21, 0.05, (0, 0, 0), "GOLD", T3(0, 0, 0.32) @ M @ T3(0, 0, 0.3), sides=(10, 8, 6))
    box((0.3, 0.3, 0.08), (0, 0.12, 0.04), "DARK", 0.03)
    for i in range((10, 6, 3)[K.LOD]):
        a = i * 2.39996
        p = (0.22 * math.cos(a), -0.45 - 0.05 * (i % 3), 0.85 + 0.2 * math.sin(a) + 0.05 * (i % 2))
        box((0.07, 0.07, 0.02), (0, 0, 0), ("RED", "YELLOW", "BLUE", "GREEN", "PINK")[i % 5], 0, rot=T3(*p) @ RX(i * 50) @ RZ(i * 70))


def build_pumpkin():                                            # гарбуз Ø 0,7
    n = (6, 6, 1)[K.LOD]
    for i in range(n):                                          # часточки
        a = i * 2 * math.pi / n
        sphere(0.2, (0.16 * math.cos(a) * (n > 1), 0.16 * math.sin(a) * (n > 1), 0.22), "ORANGE", (1.0 if n > 1 else 1.7, 1.0 if n > 1 else 1.7, 1.1), seg=((8, 6), (6, 4), (8, 4)))
    cyl(0.05, 0.03, 0.14, (0, 0, 0.48), "GREEN", sides=(6, 5, 4))
    if K.LOD < 2:
        sphere(0.08, (0.1, 0.02, 0.46), "LEAF", (1.6, 1, 0.3), seg=S_SM)


def build_sheaf():                                              # сніп пшениці, 1,3 м
    cyl(0.34, 0.16, 0.6, (0, 0, 0.3), "WHEAT", sides=(10, 8, 6))
    cyl(0.16, 0.3, 0.5, (0, 0, 0.85), "WHEAT", sides=(10, 8, 6))
    cyl(0.18, 0.18, 0.08, (0, 0, 0.6), "RED", sides=(10, 8, 6))
    for i in range((7, 5, 3)[K.LOD]):
        a = i * 2.39996
        sphere(0.07, (0.2 * math.cos(a), 0.2 * math.sin(a), 1.16 + 0.05 * (i % 2)), "GOLD", (0.8, 0.8, 1.8), seg=S_SM)


MODELS = [("Bell", build_bell, 3), ("Bouquet", build_bouquet, 3), ("Balloons", build_balloons, 3), ("BalloonArch", build_balloon_arch, 3),
          ("Bunting", build_bunting, 3), ("Banner", build_banner, 3),
          ("Pysanka_A", build_pysanka("PYS_A", "RED"), 3), ("Pysanka_B", build_pysanka("PYS_B", "YELLOW"), 3), ("Pysanka_C", build_pysanka("PYS_C", "BLUE"), 3),
          ("Paska", build_paska, 3), ("EasterBasket", build_basket, 3), ("Willow", build_willow, 3),
          ("Rushnyk", build_rushnyk, 3), ("Wreath", build_wreath, 3), ("Sunflower", build_sunflower, 3),
          ("Stage", build_stage, 3), ("Stage_COL", build_stage_col, 1), ("GradCap", build_gradcap, 3), ("ConfettiCannon", build_cannon, 3),
          ("Pumpkin", build_pumpkin, 3), ("Sheaf", build_sheaf, 3)]


def scene(put, slab, flat):                                     # сценка: святковий двір
    g1, g2 = flat("PV_Grass1", (0.30, 0.72, 0.22)), flat("PV_Grass2", (0.38, 0.80, 0.26))
    for i in range(-8, 8):
        for j in range(-6, 6):
            slab("PV_G", (2, 2, 0.1), (i * 2 + 1, j * 2 + 1, -0.05), (g1, g2)[(i + j) % 2])
    put("Stage_LOD0", (0, 5.2, 0)); put("BalloonArch_LOD0", (0, 2.6, 0)); put("GradCap_LOD0", (-1.2, 4.6, 0.45)); put("Bell_LOD0", (1.2, 4.6, 0.45))
    put("Banner_LOD0", (-6.4, 5.4, 0)); put("Bunting_LOD0", (6.4, 5.4, 0))
    put("Balloons_LOD0", (-3.4, 3.4, 0)); put("Balloons_LOD0", (3.4, 3.4, 0), 120); put("ConfettiCannon_LOD0", (-5.0, 2.2, 0), -20); put("Bouquet_LOD0", (5.0, 2.2, 0))
    for i, n in enumerate(("Pysanka_A", "Pysanka_B", "Pysanka_C", "Paska", "EasterBasket", "Willow")):
        put(n + "_LOD0", (-7.4 + i * 1.3, -0.6 - 0.25 * (i % 2), 0))
    for i, n in enumerate(("Rushnyk", "Wreath", "Sunflower", "Sunflower", "Sheaf", "Pumpkin", "Pumpkin")):
        put(n + "_LOD0", (1.2 + i * 1.15, -0.8 - 0.3 * (i % 2), 0), 10 * i, 0.8 if i == 6 else 1.0)
    return (2.0, -15.5, 8.0), (0.0, 1.8, 1.0), 34


K.setup("Fest", SW, TILES, seed=86)
paint_atlas()
K.build(MODELS)
K.preview(scene, __file__)
