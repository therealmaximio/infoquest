# ============================================================================
#  ІнфоКвест · набір Deathrun — «смертельна доріжка»: платформи, пастки й знаки для паркуру
#  Моделі у «пухкому» мультяшному стилі, три рівні деталізації (SM_Deathrun_<Імʼя>_LOD0/1/2).
#  Платформи (є _COL):  Platform_Start, Platform_Check (+ Check_Flag), Platform_Small, Platform_Long, Platform_Wide,
#                       Platform_Round, Platform_Crumble, Platform_Finish, Tilt_Base (+ Tilt_Top), Bouncer, Conveyor,
#                       Lava, IcePatch
#  Пастки (нерухома частина + рухома з опорною точкою на осі):
#    Spinner_Base + Spinner_Bar / Spinner_Bar_Cross   — балка, що обертається (вісь Z)
#    Gantry + Hammer_Arm / WreckBall_Arm              — маятник над доріжкою (гойдається довкола Y)
#    Saw_Rail + Saw_Blade                             — пила, що їздить упоперек (уздовж X, крутиться довкола Y)
#    Spikes_Base + Spikes_Tips                        — шипи, що висуваються (уздовж Z)
#    Gantry + Press_Head                              — прес (уздовж Z)
#    Cannon + Cannon_Ball                             — гармата й ядро (летить уздовж −Y)
#    Laser_Posts + Laser_Beam                         — лазер, що блимає або їздить угору-вниз
#    FireJet_Base + FireJet_Flame                     — вогняний струмінь (масштаб по Z)
#    Roller                                           — колода з шипами, що котиться (довкола X)
#    Pusher_Wall + Pusher_Piston                      — поршень-штовхач зі стіни (уздовж X)
#    Fan_Base + Fan_Blades                            — вентилятор, що здуває (довкола X)
#    Trapdoor_Frame + Trapdoor_Leaf                   — люк із двох стулок (довкола Y)
#    Weight                                           — тягар, що падає згори (уздовж Z)
#  Знаки й дрібниці: WarningSign, ArrowSign, Barrier, Rail, Coin, Star
#  Blender 4.5 LTS:  blender -b --factory-startup -P assets/src/deathrun_props.py [-- --preview]
#  Один матеріал MAT_Deathrun_Atlas, атлас 1024 px: T_Deathrun_BC, T_Deathrun_E (світяться лава, лазер, полумʼя,
#  стрілки конвеєра й знаків, лампи).
#  Доріжка йде вздовж +Y (у грі +Z), стандартна ширина 3 м, верх платформ на Z = 0,6 м.
#  Пастки ставляться на верх платформи. Як рухається кожна частина, де її кріпити й як із цього складати трасу
#  з розвилками — в assets/library/deathrun/deathrun_course.json і docs/plan-deathrun.md.
#  Моделі власні: платний набір «Platformer Deathrun» з E:\3D\3D не використано.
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
      "METAL": (0.80, 0.83, 0.87), "STEEL": (0.50, 0.54, 0.62), "WOOD": (0.80, 0.58, 0.36), "GOLD": (1.0, 0.76, 0.16),
      "LAVA": (1.0, 0.45, 0.10), "LASER": (1.0, 0.22, 0.30), "GLOW": (1.0, 0.92, 0.55), "FLAME": (1.0, 0.62, 0.12)}
TILES = {"HAZARD": (0, 128, 256, 64), "ARROWS": (256, 128, 256, 64), "CHECK": (512, 128, 128, 128), "WARN": (640, 128, 128, 128),
         "GRATE": (768, 128, 128, 128), "CRACK": (896, 128, 128, 128),
         "TOP_BLUE": (0, 256, 128, 128), "TOP_ORANGE": (128, 256, 128, 128), "TOP_GREEN": (256, 256, 128, 128), "TOP_PURPLE": (384, 256, 128, 128),
         "LAVA_T": (512, 256, 128, 128), "ICE_T": (640, 256, 128, 128), "ARROW1": (768, 256, 128, 128), "ARROWS_V": (896, 256, 128, 256)}
S_SM = ((8, 5), (6, 4), (5, 3))
TOP = 0.6                                                       # висота верху платформи


def paint_atlas():
    R = K.R
    for k in ("LAVA", "LASER", "GLOW", "FLAME"):
        K.glow_swatch(k)
    T = canvas("HAZARD", SW["YELLOW"], 0.03)                     # жовто-чорні смуги небезпеки
    Y, X = grid(T)
    T[((X + Y) // 16) % 2 == 0] = c3(SW["BLACK"])
    put("HAZARD", T)

    T = canvas("ARROWS", SW["DARK"], 0.03)                       # стрічка конвеєра: шеврони, що світяться
    G = np.zeros_like(T)
    Y, X = grid(T)
    m = (np.abs(((X + np.abs(Y - 32) * 0.9) % 64) - 32) < 9) & (np.abs(Y - 32) < 26)
    T[m] = c3((0.3, 0.95, 1.0)); G[m] = c3((0.3, 0.95, 1.0))
    put("ARROWS", T, glow_img=G)
    put("ARROWS_V", np.rot90(np.concatenate([T, T])), glow_img=np.rot90(np.concatenate([G, G])))   # те саме, але стрілки дивляться вздовж доріжки

    T = canvas("CHECK", SW["WHITE"], 0.02)                       # шахівниця фінішу
    Y, X = grid(T)
    T[((X // 16) + (Y // 16)) % 2 == 0] = c3(SW["BLACK"])
    put("CHECK", T)

    T = canvas("WARN", SW["YELLOW"], 0.02)                       # знак «увага»: трикутник зі знаком оклику
    Y, X = grid(T)
    tri = (Y > 18) & (Y < 112) & (np.abs(X - 64) < (Y - 18) * 0.56)
    T[tri] = c3(SW["BLACK"]); T[(Y > 30) & (Y < 106) & (np.abs(X - 64) < (Y - 30) * 0.5)] = c3(SW["YELLOW"])
    rect(T, 59, 50, 69, 84, SW["BLACK"]); circ(T, 64, 95, 6, SW["BLACK"])
    put("WARN", T)

    T = canvas("GRATE", SW["STEEL"], 0.05)                       # решітка
    Y, X = grid(T)
    T[(X % 16 < 9) & (Y % 16 < 9)] = c3(SW["BLACK"])
    T[:4] = c3(SW["METAL"]); T[-4:] = c3(SW["METAL"]); T[:, :4] = c3(SW["METAL"]); T[:, -4:] = c3(SW["METAL"])
    put("GRATE", T)

    T = canvas("CRACK", (0.74, 0.70, 0.64), 0.10, 6)             # плита, що кришиться: тріщини
    for (x0, y0, x1, y1) in ((20, 10, 60, 50), (60, 50, 44, 90), (60, 50, 104, 64), (104, 64, 118, 110), (44, 90, 20, 120), (60, 50, 78, 20)):
        line(T, x0, y0, x1, y1, 2.2, (0.30, 0.28, 0.28))
    T[:4] *= 0.8; T[-4:] *= 0.8; T[:, :4] *= 0.8; T[:, -4:] *= 0.8
    put("CRACK", T)

    for name, col in (("TOP_BLUE", SW["BLUE"]), ("TOP_ORANGE", SW["ORANGE"]), ("TOP_GREEN", SW["GREEN"]), ("TOP_PURPLE", SW["PURPLE"])):
        T = canvas(name, col, 0.04)                              # верх платформи: світліша вставка й чотири «заклепки»
        Y, X = grid(T)
        T[(np.abs(X - 63.5) < 46) & (np.abs(Y - 63.5) < 46)] = c3(col) * 0.5 + 0.5
        T[(np.abs(X - 63.5) < 38) & (np.abs(Y - 63.5) < 38)] = c3(col) * 0.82 + 0.18
        for cx in (14, 114):
            for cy in (14, 114):
                circ(T, cx, cy, 6, SW["WHITE"])
        put(name, T)

    T = canvas("LAVA_T", SW["LAVA"], 0.20, 14)                   # лава: світлі плями
    Y, X = grid(T)
    for _ in range(9):
        cx, cy, r_ = float(R.uniform(10, 118)), float(R.uniform(10, 118)), float(R.uniform(8, 18))
        T[np.hypot(X - cx, Y - cy) < r_] = c3((1.0, 0.86, 0.3))
        T[np.hypot(X - cx, Y - cy) < r_ * 0.5] = c3((1.0, 0.97, 0.7))
    put("LAVA_T", T, 0.9)

    T = canvas("ICE_T", (0.70, 0.90, 0.99), 0.08, 20)            # лід: відблиски
    for i in range(5):
        line(T, 10 + i * 24, 30, 34 + i * 24, 6, 3.0, (0.94, 0.99, 1.0)); line(T, 6 + i * 24, 110, 22 + i * 24, 92, 2.0, (0.94, 0.99, 1.0))
    put("ICE_T", T)

    T = canvas("ARROW1", SW["DARK"], 0.03)                       # одна стрілка вгору для знака
    G = np.zeros_like(T)
    Y, X = grid(T)
    m = ((Y > 20) & (Y < 70) & (np.abs(X - 64) < (Y - 20) * 0.9)) | ((Y >= 70) & (Y < 108) & (np.abs(X - 64) < 16))
    T[m] = c3((0.4, 1.0, 0.5)); G[m] = c3((0.4, 1.0, 0.5))
    put("ARROW1", T, glow_img=G)


# ----------------------------- ПЛАТФОРМИ ------------------------------------
def plat(w, d, tile, kind, body="WHITE"):
    """Платформа: кольоровий верх із тайлом, біле тіло, темний «кіль» знизу. Верх на Z = TOP."""
    box((w, d, 0.24), (0, 0, TOP - 0.12), kind, 0.09, tile, (0, 0, 1))
    box((w - 0.24, d - 0.24, TOP - 0.22), (0, 0, (TOP - 0.22) / 2), body, 0.08)
    if K.LOD < 2:
        box((w - 0.5, d - 0.5, 0.12), (0, 0, 0.06), "DARK", 0.04)


def col(w, d):
    return lambda: box((w, d, 0.2), (0, 0, TOP - 0.1), "GREY", 0)


def arch(tile, kind, y=0.0, w=5.0, h=3.6):
    for sx in (-1, 1):
        box((0.4, 0.4, h), (sx * w / 2, y, TOP + h / 2), kind, 0.1)
        sphere(0.3, (sx * w / 2, y, TOP + h + 0.2), "YELLOW", seg=((10, 6), (8, 4), (6, 3)))
    box((w + 0.4, 0.3, 0.9), (0, y, TOP + h - 0.45), "WHITE", 0.06, tile, "sides")


def build_start():                                              # стартова платформа 6 × 6 з аркою
    plat(6, 6, "TOP_GREEN", "GREEN"); arch("ARROWS", "BLUE", 2.4)


def build_check():                                              # чекпойнт 4 × 4 зі щоглою; прапор — окрема модель
    plat(4, 4, "TOP_BLUE", "BLUE")
    cyl(0.3, 0.24, 0.2, (1.5, 1.5, TOP + 0.1), "WHITE", sides=(10, 8, 6))
    tube((1.5, 1.5, TOP + 0.1), (1.5, 1.5, TOP + 3.0), 0.06, "METAL", sides=(6, 5, 4))
    sphere(0.12, (1.5, 1.5, TOP + 3.06), "YELLOW", seg=S_SM)
    if K.LOD < 2:
        cyl(0.9, 0.9, 0.04, (0, 0, TOP + 0.02), "GLOW", sides=(14, 10, 6))     # кільце-мітка


def build_check_flag():                                         # прапор чекпойнта: опорна точка — на щоглі, їде вгору на 2,2 м
    box((0.9, 0.04, 0.6), (0.5, 0, 0.3), "YELLOW", 0)
    if K.LOD < 2:
        box((0.3, 0.05, 0.3), (0.5, 0, 0.3), "RED", 0, rot=RY(45))


def build_round():                                              # кругла платформа Ø 3
    cyl(1.5, 1.5, 0.24, (0, 0, TOP - 0.12), "GREEN", tile="TOP_GREEN", sides=(16, 12, 8))
    cyl(1.3, 1.1, TOP - 0.22, (0, 0, (TOP - 0.22) / 2), "WHITE", sides=(16, 12, 8))


def build_crumble():                                            # плита 2 × 2, що кришиться й падає
    box((2.0, 2.0, 0.3), (0, 0, TOP - 0.15), "GREY", 0.06, "CRACK", (0, 0, 1))
    if K.LOD < 2:
        for x, y in ((-0.6, -0.5), (0.5, 0.6), (0.6, -0.6)):
            blob(0.22, (x, y, TOP - 0.36), "GREY", jitter=0.14, sub=(1, 1, 1))


def build_finish():                                             # фініш 6 × 6: шахівниця, арка, пʼєдестал із кубком
    plat(6, 6, "CHECK", "WHITE", "YELLOW"); arch("CHECK", "RED", -2.4)
    box((1.4, 1.4, 0.5), (0, 1.2, TOP + 0.25), "BLUE", 0.08)
    cyl(0.08, 0.06, 0.24, (0, 1.2, TOP + 0.62), "GOLD", sides=(8, 6, 5))
    cyl(0.16, 0.36, 0.5, (0, 1.2, TOP + 0.98), "GOLD", sides=(12, 8, 6)); cyl(0.38, 0.38, 0.06, (0, 1.2, TOP + 1.25), "GOLD", sides=(12, 8, 6))
    if K.LOD < 2:
        for sx in (-1, 1):
            sphere(0.22, (sx * 2.4, 2.4, TOP + 0.22), ("RED", "BLUE")[sx > 0], seg=S_SM)


def build_tilt_base():                                          # опора хиткої платформи: стовп із кулею на Z = 1,2
    cyl(0.6, 0.5, 0.3, (0, 0, 0.15), "DARK", sides=(12, 8, 6)); cyl(0.2, 0.2, 0.8, (0, 0, 0.7), "METAL", sides=(8, 6, 5))
    sphere(0.26, (0, 0, 1.16), "YELLOW", seg=((10, 6), (8, 4), (6, 3)))


def build_tilt_top():                                           # хитка плита 4 × 3: опорна точка — центр верху, хитається довкола X і Y
    box((4.0, 3.0, 0.24), (0, 0, -0.12), "ORANGE", 0.09, "TOP_ORANGE", (0, 0, 1))
    if K.LOD < 2:
        box((3.6, 2.6, 0.1), (0, 0, -0.29), "WHITE", 0.04)


def build_bouncer():                                            # батут Ø 2,2: підкидає
    cyl(1.1, 1.0, 0.3, (0, 0, 0.15), "BLUE", sides=(14, 10, 6))
    for i in range((3, 2, 0)[K.LOD]):
        cyl(0.7, 0.7, 0.06, (0, 0, 0.36 + i * 0.1), "METAL", sides=(12, 8, 6))
    sphere(1.0, (0, 0, TOP - 0.06), "YELLOW", (1.0, 1.0, 0.16), seg=((14, 6), (10, 4), (8, 3)))
    cyl(0.5, 0.5, 0.02, (0, 0, TOP + 0.08), "RED", sides=(12, 8, 6))


def build_conveyor():                                           # конвеєр 2 × 4: стрічка несе вздовж +Y
    box((2.0, 4.0, 0.34), (0, 0, TOP - 0.17), "DARK", 0.06, "ARROWS_V", (0, 0, 1))
    box((2.3, 3.6, TOP - 0.36), (0, 0, (TOP - 0.36) / 2), "BLUE", 0.06)
    for sy in (-1, 1):
        cyl(0.2, 0.2, 2.2, (0, sy * 1.9, TOP - 0.17), "METAL", RY(90), sides=(10, 8, 6))


def build_lava():                                               # лава 4 × 4, вбиває
    box((4.0, 4.0, 0.2), (0, 0, 0.1), "LAVA", 0, "LAVA_T", (0, 0, 1))
    if K.LOD < 2:
        for x, y, r_ in ((-1.2, 0.8, 0.3), (0.9, -1.0, 0.24), (0.4, 1.3, 0.2)):
            sphere(r_, (x, y, 0.2), "GLOW", (1, 1, 0.5), seg=S_SM)             # бульбашки


def build_ice():                                                # слизький лід 2 × 4 поверх платформи
    box((2.0, 4.0, 0.06), (0, 0, 0.03), "WHITE", 0.02, "ICE_T", (0, 0, 1))


# ----------------------------- ПАСТКИ ---------------------------------------
def build_spinner_base():                                       # кругла арена Ø 5 зі стовпом; балка — окрема модель
    cyl(2.5, 2.5, 0.24, (0, 0, TOP - 0.12), "PURPLE", tile="TOP_PURPLE", sides=(18, 12, 8))
    cyl(2.3, 2.0, TOP - 0.22, (0, 0, (TOP - 0.22) / 2), "WHITE", sides=(18, 12, 8))
    cyl(0.46, 0.4, 0.5, (0, 0, TOP + 0.25), "YELLOW", wrap="HAZARD", sides=(12, 8, 6))
    sphere(0.3, (0, 0, TOP + 0.56), "RED", seg=((10, 6), (8, 4), (6, 3)))


def bar(length, rot=None):
    n = (6, 4, 2)[K.LOD]
    for i in range(n):
        x0 = -length / 2 + length * i / n
        cyl(0.2, 0.2, length / n, (0, 0, 0), ("RED", "WHITE")[i % 2], (rot or RZ(0)) @ T3(x0 + length / n / 2, 0, 0) @ RY(90), sides=(10, 8, 6))
    for s in (-1, 1):
        sphere(0.3, (0, 0, 0), "YELLOW", rot=(rot or RZ(0)) @ T3(s * length / 2, 0, 0), seg=((10, 6), (8, 4), (6, 3)))


def build_spinner_bar():                                        # балка 4,6 м: вісь Z у центрі, ставити на Z = TOP + 0,5
    bar(4.6)


def build_spinner_cross():                                      # хрест із двох балок
    bar(4.6); bar(4.6, RZ(90))


def build_gantry():                                             # рама над доріжкою 4,4 × 5,4: на неї вішають молот, кулю або прес
    for sx in (-1, 1):
        box((0.7, 0.7, 0.3), (sx * 2.0, 0, 0.15), "DARK", 0.08)
        box((0.4, 0.4, 5.0), (sx * 2.0, 0, 2.5), "BLUE", 0.1)
        box((0.46, 0.46, 0.8), (sx * 2.0, 0, 0.7), "YELLOW", 0.06, "HAZARD", "sides")
    box((4.8, 0.5, 0.5), (0, 0, 5.15), "BLUE", 0.12)
    cyl(0.2, 0.2, 0.7, (0, 0, 5.0), "METAL", RX(90), sides=(8, 6, 5))


def build_hammer():                                             # молот-маятник: опорна точка — вісь угорі, гойдається довкола Y
    tube((0, 0, 0), (0, 0, -3.3), 0.1, "METAL", sides=(8, 6, 4))
    cyl(0.6, 0.6, 1.8, (0, 0, -3.7), "RED", RY(90), sides=(12, 8, 6))
    for s in (-1, 1):
        cyl(0.66, 0.66, 0.2, (s * 0.9, 0, -3.7), "WHITE", RY(90), sides=(12, 8, 6))
    if K.LOD < 2:
        cyl(0.62, 0.62, 0.3, (0, 0, -3.7), "YELLOW", RY(90), sides=(12, 8, 6))


def build_wreckball():                                          # куля на ланцюгу: опорна точка — вісь угорі, гойдається довкола Y
    n = (6, 4, 1)[K.LOD]
    for i in range(n):
        if n == 1:
            tube((0, 0, 0), (0, 0, -3.0), 0.06, "STEEL", sides=(6, 5, 4))
        else:
            sphere(0.14, (0, 0, -0.3 - i * 2.7 / n), "STEEL", (1, 0.6, 1.6), seg=S_SM)
    sphere(0.8, (0, 0, -3.7), "DARK", seg=((14, 8), (10, 6), (8, 5)))
    if K.LOD < 2:
        sphere(0.2, (-0.35, -0.5, -3.3), "GREY", (1, 0.5, 1), seg=S_SM)     # відблиск
        cyl(0.82, 0.82, 0.24, (0, 0, -3.7), "YELLOW", sides=(12, 8, 6))


def build_saw_rail():                                           # проріз для пили впоперек доріжки 3,6 × 0,5
    box((3.6, 0.5, 0.1), (0, 0, 0.05), "DARK", 0.03, "HAZARD", (0, 0, 1))
    for sx in (-1, 1):
        box((0.3, 0.6, 0.3), (sx * 1.75, 0, 0.15), "YELLOW", 0.06)


def build_saw():                                                # пила Ø 1,6: опорна точка — центр, крутиться довкола Y, їздить уздовж X
    cyl(0.66, 0.66, 0.08, (0, 0, 0), "METAL", RX(90), sides=(16, 10, 8))
    for i in range((12, 8, 6)[K.LOD]):
        n = (12, 8, 6)[K.LOD]
        box((0.26, 0.07, 0.26), (0, 0, 0), "METAL", 0, rot=RY(i * 360 / n) @ T3(0.7, 0, 0) @ RY(45))
    cyl(0.24, 0.24, 0.14, (0, 0, 0), "RED", RX(90), sides=(10, 8, 6))


def build_spikes_base():                                        # плита з отворами 2 × 2
    box((2.0, 2.0, 0.1), (0, 0, 0.05), "DARK", 0.03, "GRATE", (0, 0, 1))
    if K.LOD < 2:
        box((2.1, 2.1, 0.06), (0, 0, 0.03), "YELLOW", 0.02)


def build_spikes():                                             # шипи: опорна точка — верх плити, висуваються на 0,7 м уздовж Z
    n = (3, 3, 2)[K.LOD]
    for i in range(n):
        for j in range(n):
            cyl(0.2 * 3 / n, 0.01, 0.7, (-0.6 + 1.2 * i / (n - 1), -0.6 + 1.2 * j / (n - 1), 0.35), "METAL", sides=(8, 6, 4))


def build_press():                                              # прес 2,8 × 2,2 × 1,2: опорна точка — низ, їде вздовж Z від 3,4 до 0
    box((2.8, 2.2, 1.0), (0, 0, 0.6), "STEEL", 0.1, "HAZARD", "sides")
    box((2.9, 2.3, 0.14), (0, 0, 0.07), "RED", 0.04)
    cyl(0.3, 0.3, 2.6, (0, 0, 2.4), "METAL", sides=(8, 6, 5))


def build_cannon():                                             # гармата 1,4 × 2,0 × 1,5: стріляє вздовж −Y
    box((1.4, 1.6, 0.4), (0, 0.2, 0.2), "DARK", 0.08)
    for sx in (-1, 1):
        cyl(0.5, 0.5, 0.2, (sx * 0.7, 0.2, 0.5), "WOOD", RY(90), sides=(12, 8, 6))
    cyl(0.5, 0.42, 1.6, (0, 0, 0), "BLACK", T3(0, -0.1, 0.95) @ RX(100), sides=(12, 8, 6))
    cyl(0.56, 0.56, 0.2, (0, 0, 0), "RED", T3(0, -0.86, 1.09) @ RX(100), sides=(12, 8, 6))
    sphere(0.5, (0, 0.72, 0.82), "BLACK", seg=((10, 6), (8, 4), (6, 3)))


def build_ball():                                               # ядро Ø 0,8: летить уздовж −Y
    sphere(0.4, (0, 0, 0), "BLACK", seg=((12, 8), (10, 6), (8, 5)))
    if K.LOD < 2:
        sphere(0.1, (-0.16, -0.22, 0.2), "GREY", (1, 0.5, 1), seg=S_SM)


def build_laser_posts():                                        # стійки лазера обабіч доріжки, 3,4 м одна від одної
    for sx in (-1, 1):
        box((0.5, 0.5, 0.2), (sx * 1.7, 0, 0.1), "DARK", 0.06)
        box((0.26, 0.26, 2.4), (sx * 1.7, 0, 1.2), "STEEL", 0.06)
        sphere(0.16, (sx * 1.7, 0, 2.5), "LASER", seg=S_SM)
        if K.LOD < 2:
            for z in (0.5, 1.2, 1.9):
                box((0.1, 0.3, 0.16), (sx * 1.56, 0, z), "LASER", 0.02)


def build_laser_beam():                                         # промінь 3,1 м: опорна точка — центр; блимає або їздить уздовж Z
    cyl(0.06, 0.06, 3.1, (0, 0, 0), "LASER", RY(90), sides=(6, 5, 4))


def build_firejet_base():                                       # сопло в підлозі 1,0 × 1,0
    box((1.0, 1.0, 0.14), (0, 0, 0.07), "DARK", 0.04)
    cyl(0.3, 0.22, 0.2, (0, 0, 0.2), "STEEL", sides=(10, 8, 6)); cyl(0.16, 0.16, 0.02, (0, 0, 0.31), "FLAME", sides=(8, 6, 5))


def build_firejet_flame():                                      # полумʼя 2,4 м: опорна точка — сопло; масштаб по Z від 0 до 1
    cyl(0.32, 0.04, 2.4, (0, 0, 1.2), "FLAME", sides=(8, 6, 5))
    cyl(0.18, 0.02, 1.7, (0, 0, 0.85), "GLOW", sides=(8, 6, 5))
    if K.LOD < 2:
        sphere(0.34, (0, 0, 0.3), "FLAME", (1, 1, 0.9), seg=S_SM)


def build_roller():                                             # колода з шипами 3,0 × Ø 1,0: котиться вздовж Y, обертається довкола X
    cyl(0.5, 0.5, 3.0, (0, 0, 0), "WOOD", RY(90), sides=(12, 8, 6))
    for s in (-1, 1):
        cyl(0.54, 0.54, 0.2, (s * 1.4, 0, 0), "STEEL", RY(90), sides=(12, 8, 6))
    n = (10, 6, 0)[K.LOD]
    for i in range(n):
        a = i * 137.5
        cyl(0.12, 0.01, 0.3, (0, 0, 0), "METAL", T3(-1.1 + 2.2 * i / max(n - 1, 1), 0, 0) @ RX(a) @ T3(0, 0, 0.6), sides=(6, 5, 4))


def build_pusher_wall():                                        # стіна зі штовхачем 1,2 × 2,0 × 2,2 збоку від доріжки
    box((1.2, 2.0, 2.2), (0.6, 0, 1.1), "BLUE", 0.1, "HAZARD", (-1, 0, 0))
    box((0.1, 1.3, 1.3), (-0.02, 0, 1.1), "BLACK", 0.04)


def build_pusher_piston():                                      # поршень: опорна точка — лице стіни; висувається на 3,0 м уздовж −X
    box((0.3, 1.2, 1.2), (-0.15, 0, 0), "RED", 0.08)
    box((0.1, 1.24, 1.24), (-0.32, 0, 0), "YELLOW", 0.03)
    cyl(0.2, 0.2, 3.0, (1.5, 0, 0), "METAL", RY(90), sides=(8, 6, 5))


def build_fan_base():                                           # вентилятор 0,8 × 2,4 × 2,6 збоку від доріжки: дме вздовж −X
    box((0.8, 2.4, 0.3), (0.4, 0, 0.15), "DARK", 0.08)
    n = (12, 8, 6)[K.LOD]
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        tube((0.3, 1.1 * math.cos(a0), 1.45 + 1.1 * math.sin(a0)), (0.3, 1.1 * math.cos(a1), 1.45 + 1.1 * math.sin(a1)), 0.12, "TEAL", sides=(6, 5, 4))
    box((0.5, 0.3, 0.3), (0.5, 0, 1.45), "STEEL", 0.08)
    for a in (0, 90):
        tube((0.3, -1.1 * math.cos(math.radians(a)), 1.45 - 1.1 * math.sin(math.radians(a))), (0.3, 1.1 * math.cos(math.radians(a)), 1.45 + 1.1 * math.sin(math.radians(a))), 0.03, "STEEL", sides=(4, 4, 3))


def build_fan_blades():                                         # лопаті Ø 1,9: опорна точка — центр, крутяться довкола X
    sphere(0.2, (0, 0, 0), "YELLOW", (0.8, 1, 1), seg=S_SM)
    for i in range(3):
        sphere(1.0, (0, 0, 0), "WHITE", (0.04, 0.26, 0.5), RX(i * 120) @ T3(0, 0, 0.5) @ RZ(25), seg=((8, 4), (6, 3), (5, 3)))


def build_trapdoor_frame():                                     # рама люка 2,4 × 2,4 урівень із платформою
    for i in range(4):
        box((2.4, 0.2, 0.24), (0, 0, 0), "YELLOW", 0.05, "HAZARD", (0, 0, 1), rot=RZ(i * 90) @ T3(0, -1.1, TOP - 0.12))


def build_trapdoor_leaf():                                      # стулка 1,0 × 2,0: опорна точка — завіса (край по X = 0), падає довкола Y
    box((1.0, 2.0, 0.12), (0.5, 0, -0.06), "STEEL", 0.03, "GRATE", (0, 0, 1))


def build_weight():                                             # тягар 1,6 × 1,6 × 1,8: опорна точка — низ, падає вздовж Z
    box((1.6, 1.6, 1.4), (0, 0, 0.9), "STEEL", 0.14, "HAZARD", "sides")
    box((1.66, 1.66, 0.2), (0, 0, 0.1), "RED", 0.05)
    tube((0, 0, 1.5), (0, 0, 1.8), 0.1, "METAL", sides=(6, 5, 4))
    if K.LOD < 2:
        cyl(0.26, 0.26, 0.06, (0, 0, 1.84), "METAL", RX(90), sides=(8, 6, 5))


# ----------------------------- ЗНАКИ Й ДРІБНИЦІ ------------------------------
def build_warning():                                            # знак «увага» на стовпчику, 2,2 м
    cyl(0.24, 0.2, 0.14, (0, 0, 0.07), "DARK", sides=(8, 6, 5)); tube((0, 0, 0.1), (0, 0, 1.4), 0.05, "METAL", sides=(6, 5, 4))
    box((1.0, 0.1, 1.0), (0, 0, 1.75), "YELLOW", 0.05, "WARN")


def build_arrow():                                              # стрілка-вказівник, що світиться, 2,2 м
    cyl(0.24, 0.2, 0.14, (0, 0, 0.07), "DARK", sides=(8, 6, 5)); tube((0, 0, 0.1), (0, 0, 1.4), 0.05, "METAL", sides=(6, 5, 4))
    box((1.0, 0.12, 1.0), (0, 0, 1.75), "DARK", 0.05, "ARROW1")


def build_barrier():                                            # смугастий барʼєр 3,0 × 1,0; стикується по X
    for sx in (-1, 1):
        box((0.2, 0.4, 1.0), (sx * 1.3, 0, 0.5), "DARK", 0.05)
    box((3.0, 0.14, 0.4), (0, 0, 0.7), "YELLOW", 0.04, "HAZARD", "sides")


def build_rail():                                               # перила 3,0 × 0,9; стикуються по X
    for x in (-1.4, 0, 1.4):
        tube((x, 0, 0), (x, 0, 0.85), 0.05, "WHITE", sides=(6, 5, 4))
    tube((-1.5, 0, 0.85), (1.5, 0, 0.85), 0.06, "RED", sides=(6, 5, 4))
    if K.LOD < 2:
        tube((-1.5, 0, 0.45), (1.5, 0, 0.45), 0.04, "WHITE", sides=(6, 5, 4))


def build_coin():                                               # монета Ø 0,7: опорна точка — центр, крутиться довкола Z
    cyl(0.35, 0.35, 0.1, (0, 0, 0), "GOLD", RX(90), sides=(14, 10, 8))
    if K.LOD < 2:
        cyl(0.24, 0.24, 0.12, (0, 0, 0), "YELLOW", RX(90), sides=(12, 8, 6))


def build_star():                                               # зірка-бонус 0,9 м: опорна точка — центр
    for i in range(5):
        box((0.24, 0.16, 0.44), (0, 0, 0), "GOLD", 0, taper=(0.06, 1), rot=RY(i * 72) @ T3(0, 0, 0.26))
    sphere(0.24, (0, 0, 0), "GOLD", (1, 0.5, 1), seg=S_SM)


def with_col(name, fn, w, d, lods=3):
    return [(name, fn, lods), (name + "_COL", col(w, d), 1)]


MODELS = (with_col("Platform_Start", build_start, 6, 6) + with_col("Platform_Check", build_check, 4, 4) + [("Check_Flag", build_check_flag, 3)]
          + with_col("Platform_Small", lambda: plat(2, 2, "TOP_ORANGE", "ORANGE"), 2, 2) + with_col("Platform_Long", lambda: plat(2, 6, "TOP_BLUE", "BLUE"), 2, 6)
          + with_col("Platform_Wide", lambda: plat(4, 4, "TOP_PURPLE", "PURPLE"), 4, 4) + with_col("Platform_Round", build_round, 2.4, 2.4)
          + with_col("Platform_Crumble", build_crumble, 2, 2) + with_col("Platform_Finish", build_finish, 6, 6)
          + [("Tilt_Base", build_tilt_base, 3), ("Tilt_Top", build_tilt_top, 3), ("Bouncer", build_bouncer, 3)] + with_col("Conveyor", build_conveyor, 2, 4)
          + [("Lava", build_lava, 3), ("IcePatch", build_ice, 1)]
          + with_col("Spinner_Base", build_spinner_base, 4, 4) + [("Spinner_Bar", build_spinner_bar, 3), ("Spinner_Bar_Cross", build_spinner_cross, 3),
             ("Gantry", build_gantry, 3), ("Hammer_Arm", build_hammer, 3), ("WreckBall_Arm", build_wreckball, 3), ("Saw_Rail", build_saw_rail, 3), ("Saw_Blade", build_saw, 3),
             ("Spikes_Base", build_spikes_base, 3), ("Spikes_Tips", build_spikes, 3), ("Press_Head", build_press, 3), ("Cannon", build_cannon, 3), ("Cannon_Ball", build_ball, 3),
             ("Laser_Posts", build_laser_posts, 3), ("Laser_Beam", build_laser_beam, 1), ("FireJet_Base", build_firejet_base, 3), ("FireJet_Flame", build_firejet_flame, 3),
             ("Roller", build_roller, 3), ("Pusher_Wall", build_pusher_wall, 3), ("Pusher_Piston", build_pusher_piston, 3), ("Fan_Base", build_fan_base, 3),
             ("Fan_Blades", build_fan_blades, 3), ("Trapdoor_Frame", build_trapdoor_frame, 3), ("Trapdoor_Leaf", build_trapdoor_leaf, 3), ("Weight", build_weight, 3),
             ("WarningSign", build_warning, 3), ("ArrowSign", build_arrow, 3), ("Barrier", build_barrier, 3), ("Rail", build_rail, 3), ("Coin", build_coin, 3), ("Star", build_star, 3)])


def scene(put, slab, flat):                                     # сценка: траса з розвилкою — легкий довгий шлях ліворуч і ризикований короткий праворуч
    slab("PV_Sea", (70, 70, 0.1), (0, 8, -0.05), flat("PV_SeaMat", (0.20, 0.62, 0.92), 0.3))
    P = lambda n, x, y, rz=0.0, z=0.0: put(n if n.endswith(("IcePatch", "Laser_Beam")) else n + "_LOD0", (x, y, z), rz)
    P("Platform_Start", 0, -12); P("WarningSign", 2.2, -10.0, 0, TOP)
    for i in range(3):                                          # 1) стрибки з пилою
        P("Platform_Small", (-0.6, 0.6, -0.4)[i], -7.4 + i * 2.9)
    P("Saw_Rail", 0.6, -4.5, 0, TOP); P("Saw_Blade", 0.9, -4.5, 0, TOP + 0.5)
    P("Spinner_Base", 0, 3.6); P("Spinner_Bar_Cross", 0, 3.6, 30, TOP + 0.5)            # 2) арена з хрестом — тут розвилка
    P("ArrowSign", -1.8, 5.2, 40, TOP); P("ArrowSign", 1.8, 5.2, -40, TOP)
    for i in range(3):                                          # 3a) ліворуч: довгий і спокійний — конвеєр, батут, монети
        P("Platform_Long", -6.5, 9.0 + i * 6.6) if i != 1 else P("Conveyor", -6.5, 15.6)
        P("Coin", -6.5, 9.0 + i * 6.6, 0, TOP + 1.2)
    P("Bouncer", -3.6, 5.6); P("Fan_Base", -8.6, 22.2, 180); P("Fan_Blades", -8.9, 22.2, 0, 1.45)
    P("Platform_Wide", 6.0, 9.4); P("Gantry", 6.0, 9.4, 0, TOP); P("Hammer_Arm", 6.0, 9.4, 0, TOP + 5.0).rotation_euler[1] = math.radians(32)   # 3b) праворуч: молот, шипи, прес
    P("Platform_Crumble", 6.0, 13.2); P("Platform_Crumble", 6.6, 15.8); P("Lava", 6.2, 14.6)
    P("Platform_Wide", 6.0, 19.4); P("Spikes_Base", 5.0, 19.0, 0, TOP); P("Spikes_Tips", 5.0, 19.0, 0, TOP); P("Gantry", 6.0, 20.6, 0, TOP); P("Press_Head", 6.0, 20.6, 0, TOP + 1.6)
    P("Star", 6.0, 22.4, 0, TOP + 1.4)
    P("Platform_Check", 0, 27.0); P("Check_Flag", 1.5, 28.5, 0, TOP + 2.2)              # 4) шляхи сходяться на чекпойнті
    P("Tilt_Base", 0, 32.6); P("Tilt_Top", 0, 32.6, 0, 1.42).rotation_euler[0] = math.radians(8)   # 5) фінальний відтинок
    P("Platform_Wide", 0, 37.4); P("Laser_Posts", 0, 36.4, 0, TOP); P("Laser_Beam", 0, 36.4, 0, TOP + 0.9); P("FireJet_Base", -1.0, 38.4, 0, TOP); P("FireJet_Flame", -1.0, 38.4, 0, TOP + 0.3)
    P("Pusher_Wall", 2.2, 38.6, 0, TOP); P("Pusher_Piston", 1.2, 38.6, 0, TOP + 1.1); P("Cannon", 0.4, 46.6, 0, TOP); P("Cannon_Ball", 0.4, 42.0, 0, TOP + 1.3)
    P("Platform_Long", 0, 42.6); P("Roller", 0, 42.2, 0, TOP + 0.5); P("Platform_Finish", 0, 48.6); P("WreckBall_Arm", -6.5, 22.6, 0, TOP + 5.0).rotation_euler[1] = math.radians(-28)
    P("Gantry", -6.5, 22.6, 0, TOP); P("Barrier", 0, -14.8, 0, TOP); P("Rail", -2.9, -12, 90, TOP); P("Trapdoor_Frame", 0, 27.0 - 4.6); P("Trapdoor_Leaf", -1.0, 22.4, 0, TOP).rotation_euler[1] = math.radians(40)
    return (22.0, -26.0, 30.0), (0.0, 17.0, 0.0), 36


K.setup("Deathrun", SW, TILES, seed=93)
paint_atlas()
K.build(MODELS)
K.preview(scene, __file__)
