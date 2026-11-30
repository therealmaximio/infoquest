# ============================================================================
#  ІнфоКвест · набір Bridges — містки й платформи паркуру в темах пʼяти островів
#  10 моделей у «пухкому» мультяшному стилі, три рівні деталізації (SM_Bridges_<Імʼя>_LOD0/1/2),
#  до кожної — SM_Bridges_<Імʼя>_COL (прохідні поверхні, коробки без LOD):
#    Bridge_School (фарбований дощатий), Bridge_Nordic (крижаний зі снігом), Bridge_Japanese (червоний горбатий),
#    Bridge_Desert (підвісний канатний), Bridge_Ancient (мармуровий із балюстрадою),
#    Platform_School / _Nordic / _Japanese / _Desert / _Ancient (3 × 3 × 0,6)
#  Blender 4.5 LTS:  blender -b --factory-startup -P assets/src/bridges_props.py [-- --preview]
#  Один матеріал MAT_Bridges_Atlas, атлас 1024 px T_Bridges_BC, світіння немає.
#  Місток: довжина 4 м уздовж X, прохід 1,6 м, настил на висоті 0,6 м — урівень із верхом платформи.
#  Горбатий місток піднімається сходинками по 0,13 м, канатний провисає на 0,2 м. Опорна точка — центр основи (Z = 0).
#  Спільний каркас — assets/src/iqkit.py, має лежати поруч.
# ============================================================================
import bpy, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iqkit as K
from iqkit import noise, canvas, put, grid, rect, circ, line, shade, c3, box, cyl, sphere, blob, tube, RX, RY, RZ, T3

SW = {"WOOD": (0.90, 0.70, 0.42), "WOOD_D": (0.60, 0.40, 0.24), "ROPE": (0.86, 0.72, 0.44), "RED": (0.94, 0.18, 0.14),
      "YELLOW": (1.0, 0.80, 0.08), "BLUE": (0.10, 0.46, 0.95), "GREEN": (0.20, 0.70, 0.22), "WHITE": (0.96, 0.96, 0.94),
      "ICE": (0.62, 0.86, 0.97), "ICE_D": (0.38, 0.68, 0.92), "SNOW": (0.96, 0.98, 1.0), "TORII": (0.86, 0.28, 0.17),
      "DARKWOOD": (0.38, 0.24, 0.13), "SAND": (0.93, 0.80, 0.54), "CLAY": (0.79, 0.55, 0.30), "TEAL": (0.17, 0.70, 0.69),
      "MARBLE": (0.95, 0.92, 0.86), "STONE": (0.66, 0.67, 0.70), "GRASS": (0.46, 0.84, 0.28), "SOIL": (0.56, 0.38, 0.24),
      "BRONZE": (0.72, 0.50, 0.24), "PINK": (0.98, 0.66, 0.80)}
TILES = {"PLANKS": (0, 128, 256, 128), "STONEB": (256, 128, 256, 128), "ICE_T": (512, 128, 128, 128), "GRASS_T": (640, 128, 128, 128),
         "MOSAIC": (768, 128, 128, 128), "SANDR": (896, 128, 128, 128), "DARKPL": (0, 256, 256, 128)}
L, W, H = 4.0, 1.8, 0.6                                         # довжина містка, ширина настилу, висота настилу


def paint_atlas():
    R = K.R
    for name, col in (("PLANKS", SW["WOOD"]), ("DARKPL", SW["DARKWOOD"])):      # настил: дошки впоперек проходу
        T = canvas(name, col, 0.12, 4) * (0.92 + 0.14 * noise(128, 256, 2))
        Y, X = grid(T)
        T[(X % 32) < 2] *= 0.62
        T[(X % 32) == 2] *= 1.15
        for i in range(8):
            for y in (10, 118):
                circ(T, 16 + i * 32, y, 2.2, c3(col) * 0.5)
        put(name, T)

    T = canvas("STONEB", (0.50, 0.50, 0.54), 0.04)               # кладка
    for r_ in range(4):
        for c_ in range(-1, 5):
            x0 = c_ * 64 + (32 if r_ % 2 else 0)
            col = c3(SW["STONE"]) * float(R.uniform(0.9, 1.12))
            xa, xb = max(x0 + 2, 0), min(x0 + 62, 256)
            if xb > xa:
                T[r_ * 32 + 2:r_ * 32 + 30, xa:xb] = col
                T[r_ * 32 + 2:r_ * 32 + 5, xa:xb] = col * 1.12
                T[r_ * 32 + 26:r_ * 32 + 30, xa:xb] = col * 0.84
    put("STONEB", shade(T))

    T = canvas("ICE_T", SW["ICE"], 0.10, 20)                     # лід: відблиски й тріщини
    for _ in range(7):
        x0, y0 = float(R.uniform(0, 128)), float(R.uniform(0, 128))
        line(T, x0, y0, x0 + float(R.uniform(-40, 40)), y0 + float(R.uniform(-40, 40)), 0.9, (0.92, 0.98, 1.0))
    for i in range(4):
        line(T, 10 + i * 30, 20, 30 + i * 30, 0, 2.5, (0.90, 0.97, 1.0))
    put("ICE_T", T)

    T = canvas("GRASS_T", SW["GRASS"], 0.16, 6)                  # трава з квіточками
    for i in range(14):
        cx, cy = float(R.uniform(8, 120)), float(R.uniform(8, 120))
        circ(T, cx, cy, 4.2, (SW["WHITE"], SW["YELLOW"], SW["PINK"])[i % 3]); circ(T, cx, cy, 1.6, SW["YELLOW"] if i % 3 else (0.97, 0.5, 0.12))
    put("GRASS_T", T)

    T = canvas("MOSAIC", SW["MARBLE"], 0.03)                     # мозаїка: синій меандр
    blue = (0.18, 0.42, 0.70)
    for a in (8, 112):
        rect(T, 8, a, 120, a + 8, blue); rect(T, a, 8, a + 8, 120, blue)
    Y, X = grid(T)
    T[(np.abs(X - 63.5) + np.abs(Y - 63.5)) < 34] = c3(blue)
    T[(np.abs(X - 63.5) + np.abs(Y - 63.5)) < 24] = c3(SW["MARBLE"])
    circ(T, 63.5, 63.5, 9, SW["BRONZE"])
    T[(X % 16 < 1) | (Y % 16 < 1)] *= 0.90
    put("MOSAIC", T)

    T = canvas("SANDR", SW["SAND"], 0.06)                        # пісок із хвильками
    Y, X = grid(T)
    T *= (0.95 + 0.07 * np.sin((Y + 6 * np.sin(X / 20)) / 5))[..., None]
    put("SANDR", T)


# ----------------------------- МІСТКИ ---------------------------------------
def col_boxes(steps):
    """Прохідні поверхні: [(центр X, верх Z, довжина)] -> коробки шириною W."""
    def f():
        for x, z, ln in steps:
            box((ln, W, 0.2), (x, 0, z - 0.1), "STONE", 0)
    return f


def posts(kind, cap, xs=(-1.85, 1.85), h=1.0, size=0.22):
    for x in xs:
        for sy in (-1, 1):
            box((size, size, h + H), (x, sy * (W / 2 + 0.02), (h + H) / 2), kind, 0.05)
            sphere(size * 0.72, (x, sy * (W / 2 + 0.02), h + H + size * 0.35), cap, seg=((10, 6), (8, 4), (6, 3)))


def build_bridge_school():                                      # фарбований дощатий місток
    box((L, W, 0.14), (0, 0, H - 0.07), "WOOD", 0.04, "PLANKS", (0, 0, 1))
    for sy in (-1, 1):
        box((L, 0.2, 0.26), (0, sy * 0.7, H - 0.27), "BLUE", 0.05)
        tube((-1.85, sy * 0.92, H + 0.9), (1.85, sy * 0.92, H + 0.9), 0.07, "RED")
        if K.LOD < 2:
            tube((-1.85, sy * 0.92, H + 0.45), (1.85, sy * 0.92, H + 0.45), 0.05, "YELLOW")
    posts("BLUE", "YELLOW")


def build_bridge_nordic():                                      # крижаний місток зі сніговими бортами
    box((L, W, 0.34), (0, 0, H - 0.17), "ICE_D", 0.08, "ICE_T", (0, 0, 1))
    for sy in (-1, 1):
        box((L, 0.34, 0.3), (0, sy * 0.86, H + 0.12), "SNOW", 0.12)
        for x in (-1.8, 1.8):
            box((0.34, 0.34, 0.9), (x, sy * 0.86, H + 0.45), "ICE", 0.06, taper=(0.3, 0.3))
    for i in range((7, 5, 3)[K.LOD]):
        n = (7, 5, 3)[K.LOD]
        x = -1.6 + 3.2 * i / (n - 1)
        hh = 0.18 + 0.06 * (i % 2)                              # бурульки під настилом, не нижче Z = 0
        cyl(0.02, 0.13, hh, (x, (-0.5, 0.5)[i % 2], H - 0.34 - hh / 2), "ICE", sides=(6, 5, 4))


def arc_z(x, rise):
    return H + rise * (1 - (x / 2.0) ** 2)


def build_bridge_japanese():                                    # червоний горбатий місток
    n = 5
    for i in range(n):
        x = -1.6 + i * 0.8
        box((0.86, W, 0.14), (0, 0, 0), "DARKWOOD", 0.03, "DARKPL", (0, 0, 1), rot=T3(x, 0, arc_z(x, 0.26) - 0.07) @ RY(math.degrees(math.atan(0.13 * x))))
    for sy in (-1, 1):
        box((L, 0.18, 0.3), (0, sy * 0.72, H - 0.2), "TORII", 0.05)
        pts = [(-1.9 + 3.8 * i / 6, sy * 0.92, arc_z(-1.9 + 3.8 * i / 6, 0.26) + 0.85) for i in range(7)] if K.LOD < 2 else \
              [(-1.9, sy * 0.92, H + 0.85), (0, sy * 0.92, H + 1.11), (1.9, sy * 0.92, H + 0.85)]
        for a, b in zip(pts, pts[1:]):
            tube(a, b, 0.075, "TORII")
    for x in (-1.85, 0, 1.85):
        for sy in (-1, 1):
            h = arc_z(x, 0.26) + 0.95
            box((0.2, 0.2, h), (x, sy * 0.92, h / 2), "TORII", 0.045)
            box((0.3, 0.3, 0.12), (x, sy * 0.92, h + 0.04), "DARKWOOD", 0.04)


def build_bridge_desert():                                      # підвісний канатний місток
    n = 9
    for i in range(n):
        x = -1.76 + i * 0.44
        box((0.36, 1.6, 0.1), (x, 0, arc_z(x, -0.2) - 0.05), ("WOOD", "WOOD_D")[i % 2], 0.03)
    for sy in (-1, 1):
        for dz, rad in ((-0.1, 0.05), (0.85, 0.045)):
            m = 7 if K.LOD < 2 else 3
            pts = [(-1.85 + 3.7 * i / (m - 1), sy * 0.84, arc_z(-1.85 + 3.7 * i / (m - 1), -0.2 if dz < 0 else -0.3) + dz) for i in range(m)]
            for a, b in zip(pts, pts[1:]):
                tube(a, b, rad, "ROPE", sides=(6, 5, 4))
        if K.LOD < 2:
            for x in (-1.1, -0.37, 0.37, 1.1):
                tube((x, sy * 0.84, arc_z(x, -0.2) - 0.1), (x, sy * 0.84, arc_z(x, -0.3) + 0.85), 0.025, "ROPE", sides=(5, 4, 3))
    for x in (-1.9, 1.9):
        for sy in (-1, 1):
            box((0.3, 0.3, 1.75), (x, sy * 0.88, 0.875), "CLAY", 0.06, taper=(0.8, 0.8))
            box((0.34, 0.34, 0.14), (x, sy * 0.88, 1.2), "TEAL", 0.04)
            sphere(0.17, (x, sy * 0.88, 1.8), "SAND", seg=((10, 6), (8, 4), (6, 3)))


def build_bridge_ancient():                                     # мармуровий місток із балюстрадою
    box((L, W, 0.3), (0, 0, H - 0.15), "MARBLE", 0.06, "MOSAIC", (0, 0, 1))
    box((3.0, 1.5, 0.3), (0, 0, H - 0.42), "STONE", 0.08, "STONEB", "sides")
    for sy in (-1, 1):
        box((L - 0.3, 0.2, 0.14), (0, sy * 0.9, H + 0.85), "MARBLE", 0.05)
        n = (7, 5, 3)[K.LOD]
        for i in range(n):
            x = -1.4 + 2.8 * i / (n - 1)
            cyl(0.09, 0.06, 0.4, (x, sy * 0.9, H + 0.2), "MARBLE", sides=(8, 6, 4))
            cyl(0.06, 0.09, 0.4, (x, sy * 0.9, H + 0.6), "MARBLE", sides=(8, 6, 4))
        for x in (-1.85, 1.85):
            cyl(0.17, 0.15, 1.0 + H, (x, sy * 0.9, (1.0 + H) / 2), "MARBLE", sides=(10, 8, 6))
            sphere(0.17, (x, sy * 0.9, 1.1 + H), "BRONZE", seg=((10, 6), (8, 4), (6, 3)))


# ----------------------------- ПЛАТФОРМИ 3 × 3 × 0,6 -------------------------
def build_platform(theme):
    def f():
        if theme == "School":                                   # трава на цегляній основі
            box((2.8, 2.8, 0.42), (0, 0, 0.21), "SOIL", 0.06, "STONEB", "sides")
            box((3.0, 3.0, 0.22), (0, 0, 0.49), "GRASS", 0.09, "GRASS_T", (0, 0, 1))
        elif theme == "Nordic":                                 # сніг на крижаній брилі
            box((2.8, 2.8, 0.44), (0, 0, 0.22), "ICE_D", 0.08, "ICE_T", "sides", taper=(1.0, 1.0))
            box((3.0, 3.0, 0.22), (0, 0, 0.49), "SNOW", 0.1)
            if K.LOD < 2:
                for i, (x, y) in enumerate(((-1.2, -1.2), (1.2, -1.2), (1.2, 1.2), (-1.2, 1.2))):
                    blob(0.3, (x, y, 0.56), "SNOW", (1.2, 1.2, 0.5), jitter=0.06, sub=(1, 1, 1))
        elif theme == "Japanese":                               # темний настил на червоній рамі
            box((2.8, 2.8, 0.4), (0, 0, 0.2), "TORII", 0.06)
            box((3.0, 3.0, 0.2), (0, 0, 0.5), "DARKWOOD", 0.05, "DARKPL", (0, 0, 1))
            if K.LOD < 2:
                for x, y in ((-1.4, -1.4), (1.4, -1.4), (1.4, 1.4), (-1.4, 1.4)):
                    box((0.26, 0.26, 0.74), (x, y, 0.37), "TORII", 0.05)
        elif theme == "Desert":                                 # пісок на глиняній основі з бірюзовим поясом
            box((2.8, 2.8, 0.42), (0, 0, 0.21), "CLAY", 0.08)
            box((2.9, 2.9, 0.1), (0, 0, 0.3), "TEAL", 0.03)
            box((3.0, 3.0, 0.2), (0, 0, 0.5), "SAND", 0.09, "SANDR", (0, 0, 1))
        else:                                                   # мармур із мозаїкою
            box((2.7, 2.7, 0.42), (0, 0, 0.21), "STONE", 0.05, "STONEB", "sides")
            box((3.0, 3.0, 0.2), (0, 0, 0.5), "MARBLE", 0.06, "MOSAIC", (0, 0, 1))
    return f


FLAT = [(0, H, L)]
MODELS = []
for _n, _f, _c in (("Bridge_School", build_bridge_school, FLAT), ("Bridge_Nordic", build_bridge_nordic, FLAT),
                   ("Bridge_Japanese", build_bridge_japanese, [(-1.6, H + 0.09, 0.8), (-0.8, H + 0.22, 0.8), (0, H + 0.26, 0.8), (0.8, H + 0.22, 0.8), (1.6, H + 0.09, 0.8)]),
                   ("Bridge_Desert", build_bridge_desert, [(-1.5, H - 0.07, 1.0), (0, H - 0.2, 2.0), (1.5, H - 0.07, 1.0)]),
                   ("Bridge_Ancient", build_bridge_ancient, FLAT)):
    MODELS += [(_n, _f, 3), (_n + "_COL", col_boxes(_c), 1)]
for _t in ("School", "Nordic", "Japanese", "Desert", "Ancient"):
    MODELS += [("Platform_" + _t, build_platform(_t), 3), ("Platform_%s_COL" % _t, lambda: box((3.0, 3.0, 0.2), (0, 0, H - 0.1), "STONE", 0), 1)]


def scene(put, slab, flat):                                     # сценка: пʼять пар платформ із містками над «морем»
    slab("PV_Sea", (46, 40, 0.1), (0, 0, -0.05), flat("PV_SeaMat", (0.20, 0.62, 0.92), 0.3))
    for i, t in enumerate(("School", "Nordic", "Japanese", "Desert", "Ancient")):
        y = 8.0 - i * 4.2
        x = -3.0 + (i % 2) * 2.0
        put("Platform_%s_LOD0" % t, (x - 3.5, y, 0)); put("Bridge_%s_LOD0" % t, (x, y, 0)); put("Platform_%s_LOD0" % t, (x + 3.5, y, 0))
    return (12.0, -22.0, 14.0), (-1.6, -0.4, 0.4), 36


K.setup("Bridges", SW, TILES, seed=81)
paint_atlas()
K.build(MODELS)
K.preview(scene, __file__)
