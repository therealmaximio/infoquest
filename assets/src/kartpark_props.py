# ============================================================================
#  ІнфоКвест · набір KartPark — яскраве оточення траси картингу («аркадні перегони»)
#  Моделі у «пухкому» мультяшному стилі, три рівні деталізації (SM_KartPark_<Імʼя>_LOD0/1/2):
#    над трасою:   BoostArch (арка прискорення), TunnelArch (секція тунелю 6 м), TimingTower (вежа хронометражу),
#                  брами островів — IceArch, LanternGate, SandGate, ColumnGate
#    на трасі:     JumpRamp (трамплін), BonusCapsule (бонус, що ширяє), CoinBig, BouncePost (пружний стовпчик)
#    узбіччя:      Bumper (надувний відбійник 4 м), ChevronWall_L / _R (стіна зі стрілками 6 м), Billboard_A / _B,
#                  Crowd (глядачі, секція 4 м), WinnersPodium
#    у небі:       Blimp (дирижабль), Cloud_A, Cloud_B
#    «компʼютерний світ» — велетенські речі з уроків: GiantPencil, GiantEraser, GiantRuler (стінка 8 м),
#                  GiantBooks, GiantKeycap, GiantMouse, GiantChip, GiantCursor
#  Blender 4.5 LTS:  blender -b --factory-startup -P assets/src/kartpark_props.py [-- --preview]
#  Один матеріал MAT_KartPark_Atlas, атлас 1024 px: T_KartPark_BC, T_KartPark_E (світяться стрілки, екрани, бонус,
#  ліхтарі, лампи).
#  Розміри під трасу гри: полотно 10 м (TW у mg_kart.js) + поребрики й шини, тому брами мають проїзд 13 × 5,5 м.
#  Траса йде вздовж +Y (у грі +Z). BonusCapsule, CoinBig, Blimp і хмари мають опорну точку в центрі — гра їх крутить і гойдає.
#  Усе власне: загальний настрій аркадних перегонів, без чужих персонажів, трас і впізнаваних предметів інших ігор.
#  Тексту в текстурах немає. Доповнює iqa_kart.js (карт, ворота-відповіді) і набір Track (трибуна, світлофор, бокс).
#  Спільний каркас — assets/src/iqkit.py, має лежати поруч.
# ============================================================================
import bpy, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iqkit as K
from iqkit import noise, canvas, put, grid, rect, circ, line, shade, c3, box, cyl, sphere, blob, dome, tube, RX, RY, RZ, T3

SW = {"WHITE": (0.97, 0.97, 0.95), "GREY": (0.68, 0.70, 0.74), "DARK": (0.24, 0.26, 0.32), "BLACK": (0.12, 0.12, 0.15),
      "RED": (0.94, 0.18, 0.14), "YELLOW": (1.0, 0.80, 0.08), "BLUE": (0.10, 0.46, 0.95), "GREEN": (0.20, 0.72, 0.26),
      "ORANGE": (0.97, 0.50, 0.12), "PURPLE": (0.58, 0.36, 0.86), "TEAL": (0.17, 0.72, 0.72), "PINK": (0.98, 0.50, 0.70),
      "GOLD": (1.0, 0.76, 0.16), "WOOD": (0.86, 0.66, 0.42), "METAL": (0.80, 0.83, 0.87), "SKIN": (0.99, 0.82, 0.68),
      "ICE": (0.62, 0.86, 0.97), "ICE_D": (0.38, 0.68, 0.92), "SNOW": (0.96, 0.98, 1.0), "TORII": (0.85, 0.28, 0.17),
      "DARKWOOD": (0.36, 0.23, 0.12), "SAND": (0.93, 0.80, 0.54), "CLAY": (0.79, 0.55, 0.30), "MARBLE": (0.95, 0.92, 0.86),
      "TERRA": (0.77, 0.40, 0.25), "GLOW": (1.0, 0.92, 0.55), "CYAN": (0.30, 0.92, 1.0), "LANT": (0.95, 0.25, 0.20)}
TILES = {"CHEV_UP": (0, 128, 128, 128), "CHEV_R": (128, 128, 256, 128), "CHEV_L": (384, 128, 256, 128), "STRIPE": (640, 128, 256, 64),
         "CHECK": (896, 128, 128, 128), "RULER": (640, 192, 256, 64), "BILL_A": (0, 256, 256, 128), "BILL_B": (256, 256, 256, 128),
         "SCREEN": (512, 256, 128, 128), "KEY": (640, 256, 128, 128), "CHIP": (768, 256, 128, 128)}
S_SM = ((8, 5), (6, 4), (5, 3))
S_MD = ((12, 8), (8, 6), (6, 4))
HALF, CLEAR = 7.6, 5.6                                          # половина проїзду брами й висота


def paint_atlas():
    for k in ("GLOW", "CYAN", "LANT"):
        K.glow_swatch(k, 0.9)
    cy = (0.30, 0.92, 1.0)
    T = canvas("CHEV_UP", SW["BLACK"], 0.03)                     # шеврони вперед (арка, трамплін)
    G = np.zeros_like(T)
    Y, X = grid(T)
    m = np.abs(((Y + np.abs(X - 64) * 0.8) % 44) - 22) < 8
    T[m] = c3(cy); G[m] = c3(cy)
    put("CHEV_UP", T, glow_img=G)

    T = canvas("CHEV_R", SW["BLACK"], 0.03)                      # три стрілки повороту
    G = np.zeros_like(T)
    Y, X = grid(T)
    for i in range(3):
        m = (np.abs((X - 40 - i * 76) - (38 - np.abs(Y - 64) * 0.72)) < 13) & (np.abs(Y - 64) < 50)
        T[m] = c3(SW["YELLOW"]); G[m] = c3(SW["YELLOW"])
    T[:6] = c3(SW["YELLOW"]); T[-6:] = c3(SW["YELLOW"])
    put("CHEV_R", T, glow_img=G * 0.8)
    put("CHEV_L", T[:, ::-1], glow_img=G[:, ::-1] * 0.8)

    T = canvas("STRIPE", SW["WHITE"], 0.03)                      # червоно-білі смуги
    Y, X = grid(T)
    T[((X + Y) // 32) % 2 == 0] = c3(SW["RED"])
    put("STRIPE", T)

    T = canvas("CHECK", SW["WHITE"], 0.02)
    Y, X = grid(T)
    T[((X // 16) + (Y // 16)) % 2 == 0] = c3(SW["BLACK"])
    put("CHECK", T)

    T = canvas("RULER", SW["YELLOW"], 0.04)                      # лінійка: поділки без цифр
    for i in range(64):
        h = 30 if i % 8 == 0 else 20 if i % 4 == 0 else 12
        rect(T, 2 + i * 4, 0, 4 + i * 4, h, SW["BLACK"])
    rect(T, 0, 58, 256, 64, (0.85, 0.62, 0.05))
    put("RULER", T)

    T = canvas("BILL_A", (0.20, 0.60, 0.98), 0.03)               # щит: карт на тлі сонця
    T = shade(T, 1.15, 0.9)
    circ(T, 196, 44, 26, SW["YELLOW"])
    rect(T, 0, 100, 256, 128, SW["GREEN"])
    rect(T, 60, 70, 160, 92, SW["RED"]); rect(T, 84, 52, 128, 72, SW["RED"]); rect(T, 90, 56, 122, 68, (0.80, 0.94, 1.0))
    for cx in (80, 142):
        circ(T, cx, 96, 13, SW["BLACK"]); circ(T, cx, 96, 6, SW["GREY"])
    rect(T, 150, 60, 172, 70, SW["WHITE"])
    for a in (0, 122):
        T[:, a:a + 6] = c3(SW["WHITE"]) if a == 0 else T[:, a:a + 6]
    T[:5] = c3(SW["WHITE"]); T[-5:] = c3(SW["WHITE"]); T[:, :5] = c3(SW["WHITE"]); T[:, -5:] = c3(SW["WHITE"])
    put("BILL_A", T)

    T = canvas("BILL_B", SW["PURPLE"], 0.03)                     # щит: робот і зірки
    rect(T, 96, 34, 160, 96, SW["BLUE"]); rect(T, 104, 44, 152, 80, (0.10, 0.14, 0.24))
    circ(T, 118, 60, 7, cy); circ(T, 138, 60, 7, cy); rect(T, 116, 72, 140, 76, cy)
    rect(T, 124, 20, 132, 34, SW["DARK"]); circ(T, 128, 18, 6, SW["RED"])
    Y, X = grid(T)
    for cx, cy_, r_ in ((44, 44, 18), (212, 84, 22), (206, 30, 10), (50, 96, 10)):
        th = np.arctan2(X - cx, -(Y - cy_))
        ph = np.abs(((th + math.pi / 5) % (2 * math.pi / 5)) - math.pi / 5)
        T[np.hypot(X - cx, Y - cy_) < r_ * math.sin(math.pi / 10) / np.sin(math.pi / 10 + ph)] = c3(SW["YELLOW"])
    T[:5] = c3(SW["WHITE"]); T[-5:] = c3(SW["WHITE"]); T[:, :5] = c3(SW["WHITE"]); T[:, -5:] = c3(SW["WHITE"])
    put("BILL_B", T)

    T = canvas("SCREEN", (0.06, 0.10, 0.20), 0.02)               # екран вежі: смужки місць
    for i, (w, col) in enumerate(((96, SW["GOLD"]), (80, SW["METAL"]), (64, SW["ORANGE"]), (48, cy))):
        rect(T, 12, 14 + i * 28, 28, 34 + i * 28, col); rect(T, 34, 18 + i * 28, 34 + w * 0.8, 30 + i * 28, col)
    put("SCREEN", T, 0.9)

    T = canvas("KEY", (0.92, 0.93, 0.96), 0.03)                  # клавіша зі стрілкою вгору
    G = np.zeros_like(T)
    Y, X = grid(T)
    m = ((Y > 26) & (Y < 70) & (np.abs(X - 64) < (Y - 26) * 0.8)) | ((Y >= 70) & (Y < 102) & (np.abs(X - 64) < 13))
    T[m] = c3(SW["BLUE"]); G[m] = c3(SW["BLUE"]) * 0.6
    T[:6] *= 0.82; T[-6:] *= 0.82; T[:, :6] *= 0.82; T[:, -6:] *= 0.82
    put("KEY", T, glow_img=G)

    T = canvas("CHIP", SW["BLACK"], 0.04)                        # мікросхема згори: доріжки й «ядро»
    G = np.zeros_like(T)
    rect(T, 36, 36, 92, 92, SW["DARK"])
    for U in (T, G):
        for i in range(5):
            rect(U, 12, 20 + i * 22, 36, 23 + i * 22, cy); rect(U, 92, 20 + i * 22, 116, 23 + i * 22, cy)
            rect(U, 20 + i * 22, 12, 23 + i * 22, 36, cy); rect(U, 20 + i * 22, 92, 23 + i * 22, 116, cy)
        circ(U, 64, 64, 12, SW["YELLOW"])
    put("CHIP", T, glow_img=G)


# ----------------------------- НАД ТРАСОЮ -----------------------------------
def arc_pts(n, w=HALF, z0=CLEAR, rise=1.7):
    return [(-w + 2 * w * i / n, 0, z0 + rise * math.sin(math.pi * i / n)) for i in range(n + 1)]


def build_boost_arch():                                         # арка прискорення: проїзд 13 × 5,6 м
    for sx in (-1, 1):
        cyl(0.9, 0.7, 0.5, (sx * HALF, 0, 0.25), "DARK", sides=(12, 8, 6))
        for i in range(4):
            cyl(0.55, 0.55, CLEAR / 4, (sx * HALF, 0, 0.5 + CLEAR / 8 + i * CLEAR / 4 - 0.5 * (i == 3)), ("BLUE", "CYAN")[i % 2], sides=(12, 8, 6))
        sphere(0.75, (sx * HALF, 0, CLEAR + 0.1), "YELLOW", seg=S_MD)
    pts = arc_pts((8, 6, 4)[K.LOD])
    for a, b in zip(pts, pts[1:]):
        tube(a, b, 0.5, "BLUE", sides=(10, 8, 5))
    for x in (-4.0, 0, 4.0):
        box((3.0, 0.3, 1.6), (x, 0, CLEAR + 0.2 + 1.0 * math.cos(x / HALF * math.pi / 2)), "BLACK", 0.08, "CHEV_UP", "sides")


def build_tunnel():                                             # секція тунелю 16,6 × 6 × 8; стикується по Y
    for sx in (-1, 1):
        box((1.2, 6.0, CLEAR), (sx * (HALF + 0.1), 0, CLEAR / 2), "DARK", 0.1, "STRIPE", (-sx, 0, 0))
        box((0.3, 6.0, 0.3), (sx * (HALF - 0.6), 0, CLEAR - 0.6), "CYAN", 0.06)
    n = (6, 4, 3)[K.LOD]
    pts = arc_pts(n, HALF + 0.6, CLEAR, 2.2)
    for a, b in zip(pts, pts[1:]):
        mx, mz, ln = (a[0] + b[0]) / 2, (a[2] + b[2]) / 2, math.hypot(b[0] - a[0], b[2] - a[2])
        box((ln + 0.2, 6.0, 0.6), (0, 0, 0), "PURPLE", 0.08, rot=T3(mx, 0, mz) @ RY(-math.degrees(math.atan2(b[2] - a[2], b[0] - a[0]))))
    for sy in (-1, 1):
        box((2 * HALF + 2.6, 0.5, 0.6), (0, sy * 2.9, CLEAR + 2.7), "YELLOW", 0.1)


def build_tower():                                              # вежа хронометражу 3,2 × 3,2 × 9
    box((3.0, 3.0, 0.5), (0, 0, 0.25), "DARK", 0.1)
    box((2.0, 2.0, 5.6), (0, 0, 3.3), "BLUE", 0.14)
    box((3.2, 3.2, 2.0), (0, 0, 7.0), "DARK", 0.16, "SCREEN", "sides")
    box((3.4, 3.4, 0.3), (0, 0, 8.15), "YELLOW", 0.1)
    tube((0, 0, 8.2), (0, 0, 9.4), 0.07, "METAL", sides=(6, 5, 4)); sphere(0.2, (0, 0, 9.46), "LANT", seg=S_SM)
    if K.LOD < 2:
        for z in (1.6, 3.2, 4.8):
            box((2.06, 2.06, 0.3), (0, 0, z), "WHITE", 0.04)


def build_ice_arch():                                           # зимова брама: крижані стовпи, дуга з брил, сніг
    for sx in (-1, 1):
        cyl(1.2, 0.8, CLEAR + 0.4, (sx * HALF, 0, (CLEAR + 0.4) / 2), "ICE_D", sides=(6, 6, 5))
        dome(1.5, (sx * HALF, 0, 0), "SNOW", (1.1, 1.1, 0.4), seg=((10, 4), (8, 3), (6, 3)))
    n = (7, 5, 3)[K.LOD]
    pts = arc_pts(n, HALF, CLEAR + 0.2, 1.9)
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        mx, mz, ln = (a[0] + b[0]) / 2, (a[2] + b[2]) / 2, math.hypot(b[0] - a[0], b[2] - a[2])
        M = T3(mx, 0, mz) @ RY(-math.degrees(math.atan2(b[2] - a[2], b[0] - a[0])))
        box((ln + 0.1, 1.4, 1.1), (0, 0, 0), ("ICE", "ICE_D")[i % 2], 0.14, rot=M)
        box((ln * 0.9, 1.5, 0.3), (0, 0, 0), "SNOW", 0.12, rot=M @ T3(0, 0, 0.6))
    for i in range((7, 5, 0)[K.LOD]):
        m = (7, 5, 1)[K.LOD]
        x = -5.0 + 10.0 * i / max(m - 1, 1)
        cyl(0.02, 0.16, 0.7, (x, 0, CLEAR + 1.5 * math.sin(math.pi * (x + HALF) / (2 * HALF)) - 0.6), "ICE", sides=(6, 5, 4))


def build_lantern_gate():                                       # брама сакури: червоні стовпи, дві балки, ліхтарі
    for sx in (-1, 1):
        cyl(0.8, 0.7, 0.5, (sx * HALF, 0, 0.25), "DARK", sides=(12, 8, 6))
        cyl(0.5, 0.42, CLEAR + 1.4, (sx * HALF, 0, (CLEAR + 1.4) / 2 + 0.4), "TORII", sides=(12, 8, 6))
    box((2 * HALF + 1.0, 0.6, 0.6), (0, 0, CLEAR + 0.3), "TORII", 0.12)
    box((2 * HALF + 3.0, 0.9, 0.7), (0, 0, CLEAR + 1.8), "TORII", 0.14)
    box((2 * HALF + 3.6, 1.1, 0.36), (0, 0, CLEAR + 2.3), "DARKWOOD", 0.1)
    for sx in (-1, 1):
        box((1.4, 1.1, 0.36), (0, 0, 0), "DARKWOOD", 0.1, rot=T3(sx * (HALF + 2.3), 0, CLEAR + 2.5) @ RY(-sx * 20))
    for i in range((5, 5, 3)[K.LOD]):
        m = (5, 5, 3)[K.LOD]
        x = -5.0 + 10.0 * i / (m - 1)
        sphere(0.5, (x, 0, CLEAR - 0.7), "LANT", (1, 1, 1.2), seg=((10, 6), (8, 4), (6, 3)))
        if K.LOD < 2:
            cyl(0.22, 0.22, 0.1, (x, 0, CLEAR - 0.1), "DARK", sides=(8, 6, 5)); cyl(0.22, 0.22, 0.1, (x, 0, CLEAR - 1.3), "DARK", sides=(8, 6, 5))


def build_sand_gate():                                          # брама пустелі: глиняні вежі з банями й смугастим полотнищем
    for sx in (-1, 1):
        box((2.4, 2.4, CLEAR + 1.6), (sx * (HALF + 0.6), 0, (CLEAR + 1.6) / 2), "CLAY", 0.2, taper=(0.86, 0.86))
        box((2.5, 2.5, 0.4), (sx * (HALF + 0.6), 0, CLEAR + 1.7), "SAND", 0.12)
        dome(1.05, (sx * (HALF + 0.6), 0, CLEAR + 1.9), "WHITE"); sphere(0.2, (sx * (HALF + 0.6), 0, CLEAR + 3.0), "TEAL", seg=S_SM)
        if K.LOD < 2:
            box((0.8, 0.2, 1.2), (sx * (HALF + 0.6), -1.12, 3.4), "GLOW", 0.3)
    box((2 * HALF, 1.0, 1.0), (0, 0, CLEAR + 0.6), "SAND", 0.16)
    n = (9, 7, 5)[K.LOD]
    for i in range(n):
        box((1.3 * 9 / n, 0.08, 1.5 + 0.3 * (i % 2)), (-5.6 + 11.2 * i / (n - 1), -0.5, CLEAR - 0.6 - 0.15 * (i % 2)), ("RED", "WHITE", "TEAL")[i % 3], 0)


def column(x, y, h, r_=0.5):
    cyl(r_ * 1.5, r_ * 1.3, 0.4, (x, y, 0.2), "MARBLE", sides=(12, 8, 6))
    cyl(r_ * 1.05, r_ * 0.9, h - 0.9, (x, y, 0.4 + (h - 0.9) / 2), "MARBLE", sides=(12, 8, 6))
    box((r_ * 3.0, r_ * 3.0, 0.5), (x, y, h - 0.25), "MARBLE", 0.1)


def build_column_gate():                                        # антична брама: колони, фриз, фронтон
    for sx in (-1, 1):
        column(sx * HALF, 0, CLEAR + 0.4)
        if K.LOD < 2:
            column(sx * (HALF + 1.9), 0, CLEAR + 0.4, 0.4)
    box((2 * HALF + 5.4, 1.6, 1.1), (0, 0, CLEAR + 0.95), "MARBLE", 0.12)
    box((2 * HALF + 5.0, 1.3, 0.3), (0, 0, CLEAR + 0.95), "BLUE", 0.04)
    box((2 * HALF + 5.8, 1.8, 2.4), (0, 0, CLEAR + 2.7), "TERRA", 0.12, taper=(0.04, 1))
    sphere(0.34, (0, 0, CLEAR + 4.05), "GOLD", seg=S_SM)


# ----------------------------- НА ТРАСІ -------------------------------------
def build_ramp():                                               # трамплін 6 × 5 × 1,5: заїзд із −Y
    box((6.0, 5.2, 0.24), (0, 0, 0), "BLACK", 0.06, "CHEV_UP", (0, 0, 1), rot=T3(0, 0, 0.74) @ RX(16.5))
    for sx in (-1, 1):
        box((0.4, 5.0, 1.5), (sx * 3.0, 0, 0.75), "YELLOW", 0.1, "STRIPE", (sx, 0, 0), taper=(1, 1))
    box((6.0, 0.5, 1.4), (0, 2.3, 0.7), "DARK", 0.08)
    if K.LOD < 2:
        for sx in (-1, 1):
            sphere(0.3, (sx * 3.0, 2.4, 1.7), "CYAN", seg=S_SM)


def build_capsule():                                            # бонус, що ширяє, 1,4 м: кристал із зіркою всередині; опорна точка — центр
    cyl(0.62, 0.02, 0.7, (0, 0, 0.36), "CYAN", sides=(6, 6, 5)); cyl(0.02, 0.62, 0.7, (0, 0, -0.36), "CYAN", sides=(6, 6, 5))
    cyl(0.7, 0.7, 0.1, (0, 0, 0), "WHITE", sides=(6, 6, 5))
    if K.LOD < 2:
        for i in range(5):
            box((0.16, 0.76, 0.3), (0, 0, 0), "GOLD", 0, taper=(0.06, 1), rot=RY(i * 72) @ T3(0, 0, 0.18))


def build_coin():                                               # велика монета Ø 1,2: опорна точка — центр
    cyl(0.6, 0.6, 0.16, (0, 0, 0), "GOLD", RX(90), sides=(16, 10, 8))
    if K.LOD < 2:
        cyl(0.42, 0.42, 0.2, (0, 0, 0), "YELLOW", RX(90), sides=(12, 8, 6))


def build_bounce():                                             # пружний стовпчик Ø 1,6 × 1,9: відбиває карт
    cyl(0.8, 0.7, 0.3, (0, 0, 0.15), "DARK", sides=(12, 8, 6))
    for i in range(3):
        cyl(0.6, 0.6, 0.34, (0, 0, 0.47 + i * 0.34), ("RED", "WHITE", "RED")[i], sides=(12, 8, 6))
    cyl(0.75, 0.75, 0.14, (0, 0, 1.38), "CYAN", sides=(12, 8, 6))
    dome(0.7, (0, 0, 1.44), "YELLOW", (1, 1, 0.7), seg=((12, 6), (8, 4), (6, 3)))


# ----------------------------- УЗБІЧЧЯ --------------------------------------
def build_bumper():                                             # надувний відбійник 4,0 × 0,9; стикується по X
    n = (4, 4, 2)[K.LOD]
    for i in range(n):
        cyl(0.45, 0.45, 4.0 / n, (-2.0 + 4.0 * (i + 0.5) / n, 0, 0.45), ("RED", "WHITE")[i % 2], RY(90), sides=(12, 8, 6))
    for sx in (-1, 1):
        sphere(0.45, (sx * 2.0, 0, 0.45), "YELLOW", (0.5, 1, 1), seg=S_SM)


def build_chevron(tile):
    def f():                                                    # стіна зі стрілками повороту 6,0 × 2,2; стикується по X
        for sx in (-1, 1):
            box((0.4, 0.5, 2.2), (sx * 2.7, 0, 1.1), "DARK", 0.1)
            sphere(0.28, (sx * 2.7, 0, 2.3), "YELLOW", seg=S_SM)
        box((6.0, 0.36, 1.5), (0, 0, 1.25), "BLACK", 0.08, tile, "sides")
    return f


def build_billboard(tile):
    def f():                                                    # рекламний щит 7 × 6 без тексту
        for sx in (-1, 1):
            box((0.5, 0.5, 5.6), (sx * 2.6, 0.1, 2.8), "BLUE", 0.12)
            box((1.0, 1.0, 0.4), (sx * 2.6, 0.1, 0.2), "DARK", 0.1)
        box((7.0, 0.4, 3.6), (0, -0.1, 4.2), "WHITE", 0.1, tile)
        if K.LOD < 2:
            for x in (-2.6, 0, 2.6):
                box((0.5, 0.5, 0.3), (x, -0.5, 6.2), "DARK", 0.06); sphere(0.2, (x, -0.7, 6.1), "GLOW", seg=S_SM)
    return f


def build_crowd():                                              # глядачі на помості, секція 4,0 × 1,6 × 2,4; стикується по X
    box((4.0, 1.6, 0.6), (0, 0, 0.3), "BLUE", 0.08, "STRIPE", (0, -1, 0))
    n = (6, 5, 3)[K.LOD]
    for i in range(n):
        x, y, k = -1.6 + 3.2 * i / (n - 1), (-0.25, 0.3)[i % 2], ("RED", "YELLOW", "GREEN", "PURPLE", "ORANGE", "TEAL")[i % 6]
        z = 0.6 + (0.0, 0.25)[i % 2]
        sphere(0.3, (x, y, z + 0.38), k, (1, 0.85, 1.25), seg=((10, 6), (8, 4), (6, 3)))
        sphere(0.27, (x, y, z + 1.0), "SKIN", seg=((10, 6), (8, 4), (6, 3)))
        if K.LOD < 2:
            for s in (-1, 1):
                tube((x + s * 0.22, y, z + 0.55), (x + s * 0.42, y, z + 1.25 + 0.15 * ((i + (s > 0)) % 2)), 0.07, k, sides=(5, 4, 3))
                sphere(0.04, (x + s * 0.1, y - 0.24, z + 1.04), "BLACK", seg=S_SM)
        if K.LOD == 0 and i % 2 == 0:
            tube((x + 0.42, y, z + 1.3), (x + 0.5, y, z + 2.0), 0.02, "WOOD", sides=(4, 4, 3)); box((0.4, 0.02, 0.28), (x + 0.72, y, z + 1.84), ("YELLOW", "WHITE", "RED")[i // 2 % 3], 0)


def build_podium():                                             # пʼєдестал для трьох картів 10 × 4 × 1,6
    for x, h, k, n in ((0, 1.6, "GOLD", 1), (-3.3, 1.1, "METAL", 2), (3.3, 0.8, "ORANGE", 3)):
        box((3.2, 4.0, h), (x, 0, h / 2), k, 0.14)
        box((3.3, 4.1, 0.24), (x, 0, h - 0.09), "WHITE", 0.08, "CHECK", (0, 0, 1))
        for j in range(n if K.LOD < 2 else 0):
            sphere(0.2, (x - 0.3 * (n - 1) + j * 0.6, -2.02, h * 0.5), "WHITE", (1, 0.4, 1), seg=S_SM)


# ----------------------------- У НЕБІ ---------------------------------------
def build_blimp():                                              # дирижабль 11 × 3,6 × 4,6: опорна точка — центр, летить уздовж +X
    sphere(1.0, (0, 0, 0), "RED", (5.4, 1.8, 1.8), seg=((16, 10), (12, 8), (8, 6)))
    cyl(1.83, 1.83, 1.8, (0, 0, 0), "WHITE", RY(90), sides=(16, 12, 8))
    box((2.4, 0.9, 0.8), (0.4, 0, -1.9), "DARK", 0.2)
    for a in (0, 120, 240):
        box((1.8, 0.14, 1.5), (0, 0, 0), "YELLOW", 0.05, rot=T3(-4.4, 0, 0) @ RX(a) @ T3(0, 0, 1.2))
    if K.LOD < 2:
        box((1.6, 0.94, 0.3), (0.4, 0, -1.86), "CYAN", 0.08)


def build_cloud(pts):
    def f():                                                    # хмарка: опорна точка — центр
        for x, y, z, r_ in pts[:(len(pts), len(pts), max(2, len(pts) - 2))[K.LOD]]:
            sphere(r_, (x, y, z), "WHITE", (1.2, 1, 0.8), seg=((12, 8), (8, 6), (6, 4)))
    return f


# ----------------------------- «КОМПʼЮТЕРНИЙ СВІТ» ---------------------------
def build_pencil():                                             # велетенський олівець-стовп, 6,4 м
    cyl(0.5, 0.5, 4.2, (0, 0, 2.1), "YELLOW", sides=(6, 6, 6))
    cyl(0.5, 0.12, 1.0, (0, 0, 4.7), "WOOD", sides=(6, 6, 6)); cyl(0.12, 0.01, 0.3, (0, 0, 5.35), "DARK", sides=(6, 6, 6))
    cyl(0.54, 0.54, 0.5, (0, 0, 0.75), "METAL", sides=(12, 8, 6)); cyl(0.5, 0.46, 0.5, (0, 0, 0.25), "PINK", sides=(12, 8, 6))
    if K.LOD < 2:
        cyl(0.56, 0.56, 0.08, (0, 0, 0.62), "GREY", sides=(12, 8, 6)); cyl(0.56, 0.56, 0.08, (0, 0, 0.88), "GREY", sides=(12, 8, 6))


def build_eraser():                                             # велетенська гумка 3,0 × 1,4 × 1,2
    box((3.0, 1.4, 1.2), (0, 0, 0.6), "PINK", 0.22)
    box((1.6, 1.46, 1.26), (0.5, 0, 0.6), "BLUE", 0.1)
    if K.LOD < 2:
        box((0.3, 1.48, 1.28), (0.5, 0, 0.6), "WHITE", 0.03)


def build_ruler():                                              # велетенська лінійка-стінка 8,0 × 0,3 × 1,5; стикується по X
    box((8.0, 0.3, 1.5), (0, 0, 0.75), "YELLOW", 0.05, "RULER", "sides")


def build_books():                                              # стос велетенських книжок 5 × 4 × 2,6
    for i, (k, a, w) in enumerate((("RED", 6, 5.0), ("BLUE", -8, 4.6), ("GREEN", 10, 4.2))):
        M = T3(0, 0, 0.42 + i * 0.84) @ RZ(a)
        box((w, 3.6, 0.8), (0, 0, 0), k, 0.1, rot=M)
        box((w - 0.3, 3.5, 0.6), (0, 0, 0), "WHITE", 0, rot=M @ T3(0.2, -0.14, 0))
        if K.LOD < 2:
            box((0.3, 3.62, 0.82), (0, 0, 0), "YELLOW", 0.04, rot=M @ T3(-w * 0.3, 0, 0))


def build_keycap():                                             # клавіша зі стрілкою 2,6 × 2,6 × 1,7
    box((2.6, 2.6, 0.5), (0, 0, 0.25), "DARK", 0.1)
    box((2.4, 2.4, 1.2), (0, 0, 1.1), "WHITE", 0.2, "KEY", (0, 0, 1), taper=(0.82, 0.82))


def build_mouse():                                              # компʼютерна миша 2,4 × 3,6 × 1,3
    dome(1.0, (0, 0, 0), "WHITE", (1.2, 1.8, 1.25))
    box((0.06, 1.3, 0.3), (0, -1.0, 1.0), "DARK", 0, rot=RX(-22))
    cyl(0.18, 0.18, 0.26, (0, -1.05, 1.08), "BLUE", T3(0, 0, 0) @ RY(90), sides=(10, 8, 6))
    if K.LOD < 2:
        tube((0, -1.7, 0.4), (0.3, -2.6, 0.15), 0.1, "DARK", sides=(6, 5, 4)); tube((0.3, -2.6, 0.15), (-0.5, -3.4, 0.12), 0.1, "DARK", sides=(6, 5, 4))


def build_chip():                                               # мікросхема на ніжках 3,8 × 3,8 × 1,1
    box((3.0, 3.0, 0.7), (0, 0, 0.7), "BLACK", 0.08, "CHIP", (0, 0, 1))
    n = (5, 4, 3)[K.LOD]
    for i in range(n):
        o = -1.1 + 2.2 * i / (n - 1)
        for s in (-1, 1):
            box((0.5, 0.26, 0.14), (s * 1.7, o, 0.5), "METAL", 0); box((0.14, 0.26, 0.5), (s * 1.88, o, 0.25), "METAL", 0)
            box((0.26, 0.5, 0.14), (o, s * 1.7, 0.5), "METAL", 0); box((0.26, 0.14, 0.5), (o, s * 1.88, 0.25), "METAL", 0)


def build_cursor():                                             # велетенський курсор-стрілка, 4,2 м
    cyl(0.8, 0.7, 0.3, (0, 0, 0.15), "DARK", sides=(12, 8, 6))
    M = T3(0, 0, 0.3) @ RY(-20)
    box((2.2, 0.5, 2.4), (0, 0, 0), "WHITE", 0.08, taper=(0.03, 1), rot=M @ T3(0, 0, 2.6))
    box((0.8, 0.5, 1.6), (0, 0, 0), "WHITE", 0.08, rot=M @ T3(0.25, 0, 0.9) @ RY(-14))
    if K.LOD < 2:
        box((2.5, 0.4, 2.7), (0, 0.06, 0), "BLACK", 0.08, taper=(0.03, 1), rot=M @ T3(0, 0, 2.56))


MODELS = [("BoostArch", build_boost_arch, 3), ("TunnelArch", build_tunnel, 3), ("TimingTower", build_tower, 3), ("IceArch", build_ice_arch, 3),
          ("LanternGate", build_lantern_gate, 3), ("SandGate", build_sand_gate, 3), ("ColumnGate", build_column_gate, 3),
          ("JumpRamp", build_ramp, 3), ("BonusCapsule", build_capsule, 3), ("CoinBig", build_coin, 3), ("BouncePost", build_bounce, 3),
          ("Bumper", build_bumper, 3), ("ChevronWall_L", build_chevron("CHEV_L"), 3), ("ChevronWall_R", build_chevron("CHEV_R"), 3),
          ("Billboard_A", build_billboard("BILL_A"), 3), ("Billboard_B", build_billboard("BILL_B"), 3), ("Crowd", build_crowd, 3), ("WinnersPodium", build_podium, 3),
          ("Blimp", build_blimp, 3), ("Cloud_A", build_cloud([(0, 0, 0, 1.4), (1.6, 0.2, -0.2, 1.0), (-1.6, -0.1, -0.2, 1.1), (0.6, 0.3, 0.7, 0.9)]), 3),
          ("Cloud_B", build_cloud([(0, 0, 0, 1.1), (1.3, 0, -0.1, 0.8), (-1.2, 0.2, 0, 0.7)]), 3),
          ("GiantPencil", build_pencil, 3), ("GiantEraser", build_eraser, 3), ("GiantRuler", build_ruler, 1), ("GiantBooks", build_books, 3),
          ("GiantKeycap", build_keycap, 3), ("GiantMouse", build_mouse, 3), ("GiantChip", build_chip, 3), ("GiantCursor", build_cursor, 3)]


def scene(put, slab, flat):                                     # сценка: відтинок траси «Компʼютерний світ» із брамами островів далі
    g1, g2 = flat("PV_Grass1", (0.30, 0.74, 0.24)), flat("PV_Grass2", (0.40, 0.82, 0.28))
    for i in range(-11, 11):
        for j in range(-6, 24):
            slab("PV_G", (3, 3, 0.1), (i * 3 + 1.5, j * 3 + 1.5, -0.05), (g1, g2)[(i + j) % 2])
    slab("PV_Road", (10, 96, 0.1), (0, 24, -0.02), flat("PV_Asphalt", (0.34, 0.36, 0.42)))
    for sx in (-1, 1):
        slab("PV_Curb", (0.9, 96, 0.12), (sx * 5.45, 24, -0.01), flat("PV_CurbMat", (0.94, 0.20, 0.16)))
    P = lambda n, x, y, rz=0.0, z=0.0, s=1.0: put(n if n == "GiantRuler" else n + "_LOD0", (x, y, z), rz, s)
    P("BoostArch", 0, -4); P("JumpRamp", -2.2, 4); P("BouncePost", 3.2, 8.5); P("BouncePost", 1.6, 11)
    for i in range(3):
        P("BonusCapsule", -3 + i * 3, 15, i * 30, 1.3); P("CoinBig", 2.4, 19 + i * 2.2, 0, 1.0)
    P("TunnelArch", 0, 27); P("TunnelArch", 0, 33)
    P("IceArch", 0, 43); P("LanternGate", 0, 52); P("SandGate", 0, 61); P("ColumnGate", 0, 70)
    for i in range(4):
        P("Bumper", -7.4, -9 + i * 4, 90); P("Bumper", 7.4, -9 + i * 4, 90)
    P("ChevronWall_R", -9.4, 9, 70); P("ChevronWall_L", 9.4, 9, -70); P("Billboard_A", -13, 16, 60); P("Billboard_B", 13.5, 18, -60)
    P("Crowd", 9.4, -2, -90); P("Crowd", 9.4, 2, -90); P("TimingTower", -11, -4); P("WinnersPodium", 15, -8, -30)
    P("GiantPencil", -8.6, 2); P("GiantPencil", -8.6, 20, 30); P("GiantPencil", 8.6, 22); P("GiantEraser", -10.4, 23.5, 20); P("GiantBooks", 13, 7, 15)
    P("GiantRuler", -8.2, 14, 90); P("GiantKeycap", 9.8, 13.5, -10); P("GiantKeycap", 12.6, 13.0, 8); P("GiantMouse", -13.4, 6, 200); P("GiantChip", 12.6, 26, 10); P("GiantCursor", -12.6, 28, -40)
    P("Blimp", -9, 34, 20, 13); P("Cloud_A", 12, 40, 0, 12); P("Cloud_B", -14, 52, 0, 14); P("Cloud_B", 6, 20, 0, 15)
    return (17.0, -30.0, 17.0), (-0.5, 16.0, 2.0), 32


K.setup("KartPark", SW, TILES, seed=94)
paint_atlas()
K.build(MODELS)
K.preview(scene, __file__)
