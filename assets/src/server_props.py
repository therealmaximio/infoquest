# ============================================================================
#  ІнфоКвест · набір Server — серверна (фінал сюжету)
#  14 моделей у «пухкому» мультяшному стилі, три рівні деталізації (SM_Server_<Імʼя>_LOD0/1/2):
#    Rack (серверна стійка з вогниками), CableTray (кабельний лоток, секція 2 м), Console (+ Console_Screen),
#    ControlDesk (пульт із кнопками), AdminDesk (стіл адміна з двома моніторами), Chair, Vent (кондиціонер на стіну),
#    FloorTile (фальшпідлога 2 × 2 м зі світними лініями), UPS, WarningLight (маячок тривоги),
#    VirusCrystal_A / _B / _C (фіолетові кристали вірусу)
#  Blender 4.5 LTS:  blender -b --factory-startup -P assets/src/server_props.py [-- --preview]
#  Один матеріал MAT_Server_Atlas, атлас 1024 px: T_Server_BC, T_Server_E (світяться вогники стійок, екрани,
#  лінії підлоги, кнопки, маячок і кристали).
#  Настінні речі (Console, Vent): задня площина на Y = 0, низ на Z = 0. Console_Screen — окрема площина екрана.
#  Кристали — «смішні, не страшні»: товсті, округлі, з мʼяким світінням. Тексту в текстурах немає.
#  Спільний каркас — assets/src/iqkit.py, має лежати поруч.
# ============================================================================
import bpy, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iqkit as K
from iqkit import noise, canvas, put, grid, rect, circ, line, shade, c3, box, cyl, sphere, blob, tube, plane, RX, RY, RZ, T3

SW = {"WHITE": (0.96, 0.96, 0.94), "GREY": (0.68, 0.70, 0.74), "DARK": (0.24, 0.26, 0.32), "BLACK": (0.12, 0.12, 0.15),
      "RED": (0.94, 0.18, 0.14), "YELLOW": (1.0, 0.80, 0.08), "BLUE": (0.10, 0.46, 0.95), "TEAL": (0.17, 0.72, 0.72),
      "VIRUS": (0.62, 0.28, 0.95), "VIRUS_L": (0.82, 0.58, 1.0), "LED_G": (0.3, 0.98, 0.42), "ALARM": (1.0, 0.25, 0.2),
      "CYAN": (0.3, 0.9, 1.0), "ORANGE": (0.97, 0.50, 0.12)}
TILES = {"RACKF": (0, 64, 128, 256), "CONSOLE": (128, 64, 512, 256), "ADMIN": (640, 64, 192, 128), "FLOORG": (832, 64, 128, 128),
         "VENT": (640, 192, 128, 128)}


def paint_atlas():
    R = K.R
    for k, g in (("VIRUS", 0.55), ("VIRUS_L", 0.9), ("LED_G", 1.0), ("ALARM", 1.0), ("CYAN", 1.0)):
        K.glow_swatch(k, g)
    T = canvas("RACKF", SW["BLACK"], 0.03)                       # перед стійки: полиці серверів із вогниками
    G = np.zeros_like(T)
    T[:4] = c3(SW["DARK"]); T[-4:] = c3(SW["DARK"]); T[:, :6] = c3(SW["DARK"]); T[:, -6:] = c3(SW["DARK"])
    for i in range(11):
        y = 10 + i * 22
        rect(T, 12, y, 116, y + 17, (0.30, 0.33, 0.40)); rect(T, 12, y, 116, y + 2, (0.42, 0.45, 0.52))
        for j in range(6):
            rect(T, 16 + j * 8, y + 6, 21 + j * 8, y + 13, SW["BLACK"])
        for j in range(4):
            col = ((0.3, 0.98, 0.42), (0.3, 0.9, 1.0), (1.0, 0.8, 0.1), (0.3, 0.98, 0.42))[int(R.integers(4))]
            if R.random() < 0.85:
                circ(T, 78 + j * 10, y + 9, 3, col); circ(G, 78 + j * 10, y + 9, 3, col)
    put("RACKF", T, glow_img=G)

    T = canvas("CONSOLE", (0.06, 0.10, 0.20), 0.02)              # великий екран: мапа мережі, графік, тривога
    cy_, gr = (0.3, 0.9, 1.0), (0.3, 0.98, 0.42)
    Y, X = grid(T)
    T[((X % 32) < 1) | ((Y % 32) < 1)] = c3((0.10, 0.18, 0.32))
    nodes = [(70, 70), (150, 50), (230, 90), (120, 140), (210, 170), (60, 190)]
    for a, b in ((0, 1), (1, 2), (0, 3), (3, 4), (2, 4), (3, 5)):
        line(T, *nodes[a], *nodes[b], 1.6, cy_)
    for i, (x, y) in enumerate(nodes):
        circ(T, x, y, 12, cy_); circ(T, x, y, 8, (0.06, 0.10, 0.20)); circ(T, x, y, 5, gr if i != 4 else (0.72, 0.36, 1.0))
    for i in range(14):                                          # графік навантаження
        h = int(20 + 60 * abs(math.sin(i * 0.9)) + 10 * (i % 3))
        rect(T, 300 + i * 14, 120 - h, 310 + i * 14, 120, gr if h < 80 else (1.0, 0.8, 0.1))
    rect(T, 296, 122, 500, 125, cy_)
    rect(T, 300, 150, 500, 230, (0.20, 0.08, 0.34)); rect(T, 300, 150, 500, 154, (0.72, 0.36, 1.0)); rect(T, 300, 226, 500, 230, (0.72, 0.36, 1.0))
    T[(np.abs(X - 340) / 26 + np.abs(Y - 190) / 30) < 1] = c3((0.72, 0.36, 1.0))       # знак вірусу — ромб з «очима»
    circ(T, 332, 186, 5, SW["WHITE"]); circ(T, 348, 186, 5, SW["WHITE"])
    for i in range(3):
        rect(T, 384, 168 + i * 18, 384 + (100, 70, 90)[i], 176 + i * 18, (0.82, 0.58, 1.0))
    put("CONSOLE", T, 0.9)

    T = canvas("ADMIN", (0.08, 0.12, 0.20), 0.02)                # монітор адміна: рядки коду
    rect(T, 0, 0, 192, 12, SW["DARK"])
    for i, col in enumerate((SW["RED"], SW["YELLOW"], (0.3, 0.98, 0.42))):
        circ(T, 10 + i * 12, 6, 3.5, col)
    for i in range(9):
        w = int(R.integers(30, 120))
        rect(T, 12 + (i % 3) * 10, 22 + i * 11, 12 + (i % 3) * 10 + w, 27 + i * 11, ((0.3, 0.98, 0.42), (0.3, 0.9, 1.0), (1.0, 0.8, 0.1), (0.82, 0.58, 1.0))[i % 4])
    put("ADMIN", T, 0.85)

    T = canvas("FLOORG", (0.20, 0.23, 0.30), 0.05)               # плита фальшпідлоги зі світними доріжками
    G = np.zeros_like(T)
    T[:3] *= 0.6; T[-3:] *= 0.6; T[:, :3] *= 0.6; T[:, -3:] *= 0.6
    for U in (T, G):
        rect(U, 0, 60, 128, 66, (0.3, 0.9, 1.0)); rect(U, 60, 0, 66, 60, (0.3, 0.9, 1.0)); circ(U, 63, 63, 9, (0.3, 0.9, 1.0))
    circ(T, 63, 63, 5, (0.20, 0.23, 0.30)); circ(G, 63, 63, 5, (0, 0, 0))
    put("FLOORG", T, glow_img=G)

    T = canvas("VENT", SW["WHITE"], 0.02)                        # решітка кондиціонера
    for y in range(40, 112, 12):
        rect(T, 10, y, 118, y + 6, (0.62, 0.66, 0.72))
    circ(T, 104, 20, 5, (0.3, 0.98, 0.42)); rect(T, 12, 14, 60, 26, (0.3, 0.9, 1.0))
    put("VENT", shade(T, 1.05, 0.92))


# ----------------------------- МОДЕЛІ ---------------------------------------
def build_rack():                                               # серверна стійка 0,8 × 1,0 × 2,2
    box((0.7, 0.9, 0.1), (0, 0, 0.05), "BLACK", 0)
    box((0.8, 1.0, 2.0), (0, 0, 1.1), "DARK", 0.06, "RACKF")
    box((0.6, 0.7, 0.1), (0, 0, 2.14), "GREY", 0.04)
    if K.LOD < 2:
        for sx in (-1, 1):
            sphere(0.05, (sx * 0.3, -0.5, 2.04), "LED_G", seg=((8, 4), (6, 3), (5, 3)))


def build_cabletray():                                          # кабельний лоток 2,0 × 0,5 × 0,16; стикується по X
    box((2.0, 0.5, 0.04), (0, 0, 0.02), "GREY", 0.012)
    for sy in (-1, 1):
        box((2.0, 0.05, 0.16), (0, sy * 0.225, 0.08), "GREY", 0.015)
    for i, k in enumerate(("RED", "BLUE", "YELLOW", "TEAL")[:(4, 4, 2)[K.LOD]]):
        tube((-1.0, -0.13 + i * 0.09, 0.08), (1.0, -0.13 + i * 0.09, 0.08), 0.035, k, sides=(6, 5, 4))


def build_console():                                            # великий екран-консоль 4,2 × 2,2 на стіну; екран — окрема модель
    box((4.2, 0.24, 2.2), (0, -0.12, 1.1), "DARK", 0.09)
    box((3.86, 0.02, 1.86), (0, -0.245, 1.1), "BLACK", 0)
    if K.LOD < 2:
        for sx in (-1, 1):
            sphere(0.1, (sx * 1.96, -0.16, 2.12), "CYAN", seg=((8, 4), (6, 3), (5, 3)))


def build_console_screen():
    plane(3.84, 1.84, T3(0, -0.26, 1.1), "BLACK", "CONSOLE")


def build_controldesk():                                        # пульт 3,0 × 0,9 × 1,0 з кнопками
    box((3.0, 0.7, 0.8), (0, 0.1, 0.4), "DARK", 0.07)
    box((3.0, 0.9, 0.16), (0, 0, 0), "GREY", 0.05, rot=T3(0, -0.02, 0.9) @ RX(18))
    n = (9, 7, 5)[K.LOD]
    for i in range(n):
        k = ("CYAN", "LED_G", "ALARM", "YELLOW")[i % 4]
        sphere(0.085, (0, 0, 0), k, (1, 1, 0.6), T3(-1.2 + 2.4 * i / (n - 1), -0.02, 0.9) @ RX(18) @ T3(0, (-0.18, 0.14)[i % 2], 0.09), seg=((8, 4), (6, 3), (5, 3)))


def build_admindesk():                                          # стіл адміна 1,9 × 0,85 × 1,35 з двома моніторами
    box((1.9, 0.85, 0.1), (0, 0, 0.73), "GREY", 0.04)
    for sx in (-1, 1):
        box((0.14, 0.75, 0.68), (sx * 0.8, 0, 0.34), "DARK", 0.04)
    for sx in (-1, 1):
        cyl(0.13, 0.11, 0.03, (sx * 0.42, 0.14, 0.795), "DARK", sides=(10, 8, 6))
        box((0.07, 0.06, 0.14), (sx * 0.42, 0.16, 0.87), "DARK", 0.02)
        box((0.7, 0.09, 0.44), (0, 0, 0), "BLACK", 0.035, "ADMIN", rot=T3(sx * 0.42, 0.14, 1.12) @ RZ(-sx * 12))
    box((0.46, 0.17, 0.035), (0, -0.2, 0.7975), "DARK", 0.012)
    if K.LOD < 2:
        cyl(0.05, 0.055, 0.11, (0.72, -0.22, 0.835), "ORANGE", sides=(8, 6, 4))


def build_chair():                                              # крісло адміна 0,6 × 0,6 × 1,1
    for i in range(5):
        a = math.radians(i * 72)
        tube((0, 0, 0.1), (0.3 * math.cos(a), 0.3 * math.sin(a), 0.06), 0.035, "DARK", sides=(6, 5, 4))
        if K.LOD < 2:
            sphere(0.055, (0.3 * math.cos(a), 0.3 * math.sin(a), 0.055), "BLACK", seg=((8, 4), (6, 3), (5, 3)))
    cyl(0.04, 0.04, 0.36, (0, 0, 0.27), "GREY", sides=(8, 6, 4))
    box((0.52, 0.5, 0.12), (0, 0, 0.5), "TEAL", 0.05)
    box((0.5, 0.12, 0.56), (0, 0.24, 0.84), "TEAL", 0.055, rot=RX(-8))


def build_vent():                                               # кондиціонер 1,3 × 0,34 × 0,5 на стіну
    box((1.3, 0.34, 0.5), (0, -0.17, 0.25), "WHITE", 0.09, "VENT")
    if K.LOD < 2:
        box((1.1, 0.14, 0.04), (0, -0.3, 0.04), "GREY", 0.015, rot=RX(-20))


def build_floortile():                                          # плита фальшпідлоги 2,0 × 2,0; стикується
    box((2.0, 2.0, 0.06), (0, 0, 0.03), "DARK", 0, "FLOORG", (0, 0, 1))


def build_ups():                                                # блок живлення 0,6 × 0,85 × 0,75
    box((0.6, 0.85, 0.7), (0, 0, 0.38), "GREY", 0.07)
    box((0.5, 0.75, 0.06), (0, 0, 0.03), "BLACK", 0)
    box((0.4, 0.04, 0.2), (0, -0.43, 0.5), "BLACK", 0.015)
    for i in range((4, 4, 2)[K.LOD]):
        sphere(0.035, (-0.12 + i * 0.08, -0.455, 0.5), ("LED_G", "LED_G", "CYAN", "YELLOW")[i], seg=((6, 4), (5, 3), (5, 3)))


def build_warning():                                            # маячок тривоги Ø 0,3 × 0,36
    cyl(0.15, 0.13, 0.12, (0, 0, 0.06), "DARK", sides=(12, 8, 6))
    sphere(0.13, (0, 0, 0.2), "ALARM", (1, 1, 1.2), seg=((12, 6), (8, 4), (6, 3)))


def build_crystal(spikes):
    def f():                                                    # кристали вірусу: товсті шестигранні «ріжки»
        for i, (x, y, h, r_, tx, tz) in enumerate(spikes):
            M = T3(x, y, r_ * math.sin(math.radians(tx))) @ RZ(tz) @ RX(tx)      # нахилений кристал піднято, щоб не йшов під підлогу
            cyl(r_, r_ * 0.9, h * 0.6, (0, 0, 0), ("VIRUS", "VIRUS_L")[i % 2], M @ T3(0, 0, h * 0.3), sides=(6, 6, 5))
            cyl(r_ * 0.9, r_ * 0.12, h * 0.4, (0, 0, 0), ("VIRUS_L", "VIRUS")[i % 2], M @ T3(0, 0, h * 0.8), sides=(6, 6, 5))
        blob(spikes[0][3] * 1.5, (0, 0, spikes[0][3] * 0.85), "VIRUS", (1.3, 1.3, 0.5), jitter=0.08, sub=(1, 1, 1))
    return f


CRY_A = [(0, 0, 1.6, 0.26, 0, 0), (0.3, 0.1, 1.0, 0.18, 24, 100), (-0.28, 0.05, 0.85, 0.16, 26, -80), (0.05, -0.3, 0.7, 0.14, 30, 190)]
CRY_B = [(0, 0, 1.0, 0.2, 8, 0), (0.24, 0, 0.6, 0.13, 30, 90), (-0.2, 0.1, 0.5, 0.12, 30, -110)]
CRY_C = [(0, 0, 0.55, 0.13, 6, 0), (0.14, 0.05, 0.34, 0.09, 32, 70)]
MODELS = [("Rack", build_rack, 3), ("CableTray", build_cabletray, 3), ("Console", build_console, 3), ("Console_Screen", build_console_screen, 1),
          ("ControlDesk", build_controldesk, 3), ("AdminDesk", build_admindesk, 3), ("Chair", build_chair, 3), ("Vent", build_vent, 3),
          ("FloorTile", build_floortile, 1), ("UPS", build_ups, 3), ("WarningLight", build_warning, 3),
          ("VirusCrystal_A", build_crystal(CRY_A), 3), ("VirusCrystal_B", build_crystal(CRY_B), 3), ("VirusCrystal_C", build_crystal(CRY_C), 3)]


def scene(put, slab, flat):                                     # сценка: серверна з кристалами вірусу
    wall = flat("PV_Wall", (0.30, 0.34, 0.44))
    slab("PV_WallN", (14, 0.2, 4.6), (0, 5.1, 2.3), wall); slab("PV_WallW", (0.2, 10, 4.6), (-7.1, 0, 2.3), wall)
    for i in range(7):
        for j in range(5):
            put("FloorTile", (-6 + i * 2, -4 + j * 2, 0), 90 * ((i + j) % 4))
    put("Console_LOD0", (0.5, 5.0, 1.5)); put("Console_Screen", (0.5, 5.0, 1.5)); put("ControlDesk_LOD0", (0.5, 3.6, 0.06))
    for i in range(4):
        put("Rack_LOD0", (-6.4, 3.2 - i * 1.15, 0.06), 90); put("Rack_LOD0", (-3.8, 3.2 - i * 1.15, 0.06), -90)
    for i in range(3):
        put("CableTray_LOD0", (-5.1, 3.0 - i * 2, 2.5), 90)
    put("AdminDesk_LOD0", (4.6, 0.6, 0.06), -25); put("Chair_LOD0", (4.3, -0.3, 0.06), 150); put("UPS_LOD0", (6.2, 4.2, 0.06))
    put("Vent_LOD0", (5.0, 5.0, 3.4)); put("WarningLight_LOD0", (1.9, 3.5, 1.12))
    put("VirusCrystal_A_LOD0", (-0.8, -0.6, 0.06)); put("VirusCrystal_B_LOD0", (0.5, -1.4, 0.06), 40); put("VirusCrystal_C_LOD0", (-1.9, -1.5, 0.06), 80)
    put("VirusCrystal_B_LOD0", (-6.2, -3.6, 0.06), 200); put("VirusCrystal_C_LOD0", (1.4, -0.4, 0.06), 10)
    return (6.5, -11.5, 7.5), (-0.6, 1.2, 1.0), 32


K.setup("Server", SW, TILES, seed=84)
paint_atlas()
K.build(MODELS)
K.preview(scene, __file__)
