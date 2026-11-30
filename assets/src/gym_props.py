# ============================================================================
#  ІнфоКвест · набір Gym — спортзал (школа всередині)
#  14 моделей у «пухкому» мультяшному стилі, три рівні деталізації (SM_Gym_<Імʼя>_LOD0/1/2):
#    Backboard (щит із кільцем на стіну), WallBars (шведська стінка), Mat, Bench, BallCart, Cone,
#    MiniGoal (ворота міні-футболу), Bleachers (трибуна, секція 4 м), Scoreboard (+ Scoreboard_Screen),
#    VaultHorse (гімнастичний козел), ClimbRope (канат), Hoop (обруч), Basketball
#  Blender 4.5 LTS:  blender -b --factory-startup -P assets/src/gym_props.py [-- --preview]
#  Один матеріал MAT_Gym_Atlas, атлас 1024 px: T_Gym_BC, T_Gym_E (світиться екран табло).
#  Настінні речі (Backboard, WallBars, Scoreboard): задня площина на Y = 0, низ на Z = 0.
#  Scoreboard_Screen — окрема площина екрана: гра може підставити свій рахунок.
#  Спільний каркас — assets/src/iqkit.py, має лежати поруч.
# ============================================================================
import bpy, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iqkit as K
from iqkit import noise, canvas, put, grid, rect, circ, line, shade, c3, box, cyl, sphere, blob, tube, plane, RX, RY, RZ, T3

SW = {"WHITE": (0.96, 0.96, 0.94), "GREY": (0.68, 0.70, 0.74), "DARK": (0.24, 0.26, 0.32), "RED": (0.94, 0.18, 0.14),
      "YELLOW": (1.0, 0.80, 0.08), "BLUE": (0.10, 0.46, 0.95), "GREEN": (0.20, 0.70, 0.22), "ORANGE": (0.97, 0.50, 0.12),
      "WOOD": (0.93, 0.76, 0.50), "WOOD_D": (0.62, 0.42, 0.25), "ROPE": (0.86, 0.72, 0.44), "PINK": (0.98, 0.48, 0.70),
      "PURPLE": (0.58, 0.36, 0.86), "BLACK": (0.12, 0.12, 0.15)}
TILES = {"BACKB": (0, 64, 128, 128), "MATT": (128, 64, 128, 128), "NET": (256, 64, 128, 128), "BBALL": (384, 64, 128, 64),
         "SCORE": (512, 64, 256, 128)}


def paint_atlas():
    T = canvas("BACKB", SW["WHITE"], 0.02)                       # баскетбольний щит
    for (x0, y0, x1, y1, t) in ((4, 4, 124, 124, 4), (40, 58, 88, 100, 5)):
        rect(T, x0, y0, x1, y0 + t, SW["RED"]); rect(T, x0, y1 - t, x1, y1, SW["RED"]); rect(T, x0, y0, x0 + t, y1, SW["RED"]); rect(T, x1 - t, y0, x1, y1, SW["RED"])
    put("BACKB", T)

    T = canvas("MATT", SW["BLUE"], 0.05)                         # мат: шви й блік
    for a in (0, 42, 85):
        T[:, a:a + 2] *= 0.72; T[a:a + 2, :] *= 0.72
    put("MATT", shade(T, 1.1, 0.9))

    T = canvas("NET", (0.80, 0.86, 0.94), 0.02)                  # сітка
    Y, X = grid(T)
    T[(((X + Y) % 16) < 2.2) | (((X - Y) % 16) < 2.2)] = c3((0.99, 0.99, 0.97))
    put("NET", T)

    T = canvas("BBALL", SW["ORANGE"], 0.05, 3)                   # баскетбольний мʼяч
    Y, X = grid(T)
    T[(np.abs(Y - 32) < 1.5) | (np.abs((X % 64) - 32) < 1.5) | (np.abs(Y - 32 - 20 * np.cos(X / 128 * 4 * math.pi)) < 1.5)] = c3(SW["BLACK"])
    put("BBALL", T)

    T = canvas("SCORE", SW["BLACK"], 0.02)                       # табло: рахунок 0 : 0 і смужка часу
    led = lambda col: c3(col)
    for x0, col in ((34, (1.0, 0.3, 0.2)), (166, (0.3, 0.8, 1.0))):
        rect(T, x0, 22, x0 + 56, 92, col); rect(T, x0 + 12, 34, x0 + 44, 80, SW["BLACK"])
    circ(T, 128, 44, 5, SW["YELLOW"]); circ(T, 128, 70, 5, SW["YELLOW"])
    for i in range(10):
        rect(T, 34 + i * 19, 104, 48 + i * 19, 116, (0.4, 1.0, 0.45) if i < 7 else (0.2, 0.3, 0.25))
    put("SCORE", T, 0.9)


# ----------------------------- МОДЕЛІ ---------------------------------------
def ring(c, rad, r_, kind, n):
    """Кільце з трубок у площині XY."""
    pts = [(c[0] + rad * math.cos(i * 2 * math.pi / n), c[1] + rad * math.sin(i * 2 * math.pi / n), c[2]) for i in range(n + 1)]
    for a, b in zip(pts, pts[1:]):
        tube(a, b, r_, kind, sides=(6, 5, 4))


def build_backboard():                                          # щит із кільцем: 1,8 × 1,7, виліт 1,3 м; низ сітки на Z = 0, кільце на 0,36 м
    box((0.3, 0.6, 0.3), (0, -0.3, 0.82), "DARK", 0.06)
    box((1.8, 0.1, 1.1), (0, -0.62, 0.77), "WHITE", 0.04, "BACKB")
    box((0.16, 0.14, 0.1), (0, -0.74, 0.36), "ORANGE", 0.02)
    ring((0, -1.03, 0.36), 0.23, 0.028, "ORANGE", (12, 8, 6)[K.LOD])
    cyl(0.14, 0.23, 0.36, (0, -1.03, 0.18), "WHITE", sides=(10, 8, 6))    # сітка — суцільний конус


def build_wallbars():                                           # шведська стінка 1,1 × 2,7
    for sx in (-1, 1):
        box((0.12, 0.18, 2.7), (sx * 0.48, -0.09, 1.35), "WOOD", 0.035)
    for i in range((10, 10, 6)[K.LOD]):
        n = (10, 10, 6)[K.LOD]
        tube((-0.48, -0.1, 0.25 + 2.25 * i / (n - 1)), (0.48, -0.1, 0.25 + 2.25 * i / (n - 1)), 0.035, ("RED", "YELLOW", "BLUE", "GREEN")[i % 4], sides=(6, 5, 4))
    box((1.2, 0.26, 0.08), (0, -0.13, 2.7), "WOOD_D", 0.03)


def build_mat():                                                # мат 2,0 × 1,0 × 0,14
    box((2.0, 1.0, 0.14), (0, 0, 0.07), "BLUE", 0.05, "MATT", (0, 0, 1))
    if K.LOD < 2:
        for sx in (-1, 1):
            box((0.05, 0.3, 0.06), (sx * 1.0, 0, 0.07), "YELLOW", 0.02)


def build_bench():                                              # гімнастична лава 3,0 × 0,32 × 0,38
    box((3.0, 0.32, 0.1), (0, 0, 0.33), "WOOD", 0.04)
    for x in (-1.2, 0, 1.2):
        box((0.12, 0.3, 0.28), (x, 0, 0.14), "WOOD_D", 0.04, taper=(1, 0.7))
    if K.LOD < 2:
        box((2.5, 0.08, 0.08), (0, 0, 0.12), "WOOD_D", 0.025)


def build_ballcart():                                           # візок із мʼячами 1,0 × 0,7 × 0,95
    for sx in (-1, 1):
        for sy in (-1, 1):
            tube((sx * 0.45, sy * 0.3, 0.1), (sx * 0.45, sy * 0.3, 0.8), 0.04, "BLUE")
            sphere(0.07, (sx * 0.45, sy * 0.3, 0.07), "BLACK", seg=((8, 4), (6, 3), (5, 3)))
        for z in (0.24, 0.8):
            tube((sx * 0.45, -0.3, z), (sx * 0.45, 0.3, z), 0.035, "BLUE")
    for sy in (-1, 1):
        for z in (0.24, 0.8):
            tube((-0.45, sy * 0.3, z), (0.45, sy * 0.3, z), 0.035, "BLUE")
    box((0.86, 0.56, 0.04), (0, 0, 0.24), "GREY", 0)
    for i, (x, y, z, k) in enumerate(((-0.22, -0.08, 0.44, None), (0.22, 0.08, 0.44, "RED"), (0, -0.02, 0.76, "YELLOW"), (-0.22, 0.12, 0.74, "PURPLE"), (0.24, -0.1, 0.78, None))[:(5, 5, 3)[K.LOD]]):
        sphere(0.18, (x, y, z), k or "ORANGE", tile=None if k else "BBALL", seg=((12, 6), (8, 4), (6, 4)))


def build_cone():                                               # фішка-конус 0,36 × 0,45
    box((0.36, 0.36, 0.05), (0, 0, 0.025), "ORANGE", 0.015)
    cyl(0.15, 0.035, 0.4, (0, 0, 0.25), "ORANGE", sides=(10, 8, 6))
    if K.LOD < 2:
        cyl(0.108, 0.085, 0.08, (0, 0, 0.26), "WHITE", sides=(10, 8, 6))


def build_minigoal():                                           # ворота міні-футболу 2,2 × 0,9 × 1,4
    for sx in (-1, 1):
        tube((sx * 1.0, 0, 0), (sx * 1.0, 0, 1.3), 0.07, "WHITE")
        tube((sx * 1.0, 0, 1.3), (sx * 1.0, 0.8, 0.07), 0.045, "BLUE")
        if K.LOD < 2:
            sphere(0.075, (sx * 1.0, 0, 1.3), "WHITE", seg=((8, 4), (6, 3), (5, 3)))
    tube((-1.0, 0, 1.3), (1.0, 0, 1.3), 0.07, "WHITE")
    tube((-1.0, 0.8, 0.05), (1.0, 0.8, 0.05), 0.045, "BLUE")
    box((2.0, 0.02, 1.52), (0, 0.4, 0.68), "WHITE", 0, "NET", "sides", rot=RX(32.0))


def build_bleachers():                                          # трибуна 4,0 × 2,4 × 1,2, три ряди; стикується по X
    for i in range(3):
        box((4.0, 0.8, 0.36 * (i + 1)), (0, -0.8 + i * 0.8, 0.18 * (i + 1)), "GREY", 0.03)
        box((3.8, 0.4, 0.12), (0, -0.85 + i * 0.8, 0.36 * (i + 1) + 0.06), ("RED", "YELLOW", "BLUE")[i], 0.045)


def build_scoreboard():                                         # табло 2,6 × 1,4 на стіну; екран — окрема модель
    box((2.6, 0.18, 1.4), (0, -0.09, 0.7), "DARK", 0.07)
    box((2.3, 0.02, 1.1), (0, -0.185, 0.7), "BLACK", 0)
    if K.LOD < 2:
        for sx, k in ((-1, "RED"), (1, "BLUE")):
            sphere(0.1, (sx * 1.2, -0.12, 1.36), k, seg=((8, 4), (6, 3), (5, 3)))


def build_scoreboard_screen():
    plane(2.28, 1.08, T3(0, -0.2, 0.7), "BLACK", "SCORE")


def build_vault():                                              # гімнастичний козел 1,3 × 0,9 × 1,15
    box((1.2, 0.42, 0.34), (0, 0, 0.98), "WOOD_D", 0.13)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tube((sx * 0.4, sy * 0.1, 0.86), (sx * 0.55, sy * 0.36, 0.05), 0.045, "GREY")
            if K.LOD < 2:
                sphere(0.06, (sx * 0.55, sy * 0.36, 0.05), "BLACK", (1, 1, 0.7), seg=((8, 4), (6, 3), (5, 3)))
    if K.LOD == 0:
        box((1.22, 0.44, 0.04), (0, 0, 0.9), "YELLOW", 0.015)


def build_rope():                                               # канат 4,6 м: підвішений до стелі, низ на Z = 0,25
    cyl(0.14, 0.14, 0.06, (0, 0, 4.57), "DARK", sides=(10, 8, 6))
    tube((0, 0, 0.3), (0, 0, 4.55), 0.045, "ROPE", sides=(8, 6, 4))
    sphere(0.09, (0, 0, 0.32), "ROPE", (1, 1, 1.2), seg=((8, 5), (6, 4), (5, 3)))
    if K.LOD < 2:
        for z in (1.2, 2.2, 3.2):
            sphere(0.065, (0, 0, z), "RED", (1, 1, 0.6), seg=((8, 4), (6, 3), (5, 3)))


def build_hoop():                                               # обруч Ø 0,9, лежить
    ring((0, 0, 0.03), 0.45, 0.03, "PINK", (16, 10, 6)[K.LOD])


def build_ball():                                               # баскетбольний мʼяч Ø 0,36
    sphere(0.18, (0, 0, 0.18), "ORANGE", tile="BBALL", seg=((14, 8), (10, 6), (8, 5)))


MODELS = [("Backboard", build_backboard, 3), ("WallBars", build_wallbars, 3), ("Mat", build_mat, 3), ("Bench", build_bench, 3),
          ("BallCart", build_ballcart, 3), ("Cone", build_cone, 3), ("MiniGoal", build_minigoal, 3), ("Bleachers", build_bleachers, 3),
          ("Scoreboard", build_scoreboard, 3), ("Scoreboard_Screen", build_scoreboard_screen, 1), ("VaultHorse", build_vault, 3),
          ("ClimbRope", build_rope, 3), ("Hoop", build_hoop, 3), ("Basketball", build_ball, 3)]


def scene(put, slab, flat):                                     # сценка: куток спортзалу
    wall = flat("PV_Wall", (0.86, 0.90, 0.96))
    slab("PV_Floor2", (18, 12, 0.1), (0, 0, -0.05), flat("PV_Parquet", (0.78, 0.56, 0.30)))
    slab("PV_WallN", (18, 0.2, 5.0), (0, 6.1, 2.5), wall); slab("PV_WallW", (0.2, 12, 5.0), (-9.1, 0, 2.5), wall)
    put("Backboard_LOD0", (0, 6.0, 2.69)); put("Scoreboard_LOD0", (4.6, 6.0, 3.0)); put("Scoreboard_Screen", (4.6, 6.0, 3.0))
    for i in range(3):
        put("WallBars_LOD0", (-7.4 + i * 1.3, 6.0, 0))
    put("ClimbRope_LOD0", (-3.2, 4.6, 0)); put("Mat_LOD0", (-3.2, 4.2, 0)); put("Mat_LOD0", (-6.0, 3.6, 0), 10)
    put("VaultHorse_LOD0", (-5.6, 0.6, 0), 30); put("Bench_LOD0", (5.6, 4.6, 0)); put("BallCart_LOD0", (2.6, 4.8, 0), -15)
    put("Bleachers_LOD0", (-8.9 + 1.3, -2.6, 0), -90)
    put("MiniGoal_LOD0", (5.2, -0.4, 0), -60); put("Basketball_LOD0", (0.6, 2.6, 0)); put("Hoop_LOD0", (2.2, 0.2, 0)); put("Hoop_LOD0", (2.9, 0.9, 0.02))
    for i in range(4):
        put("Cone_LOD0", (-2.4 + i * 1.3, -1.6 + 0.5 * (i % 2), 0))
    return (5.5, -15.0, 9.0), (-1.0, 1.8, 1.4), 34


K.setup("Gym", SW, TILES, seed=83)
paint_atlas()
K.build(MODELS)
K.preview(scene, __file__)
