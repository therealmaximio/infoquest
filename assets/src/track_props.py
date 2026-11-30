# ============================================================================
#  ІнфоКвест · набір Track — оточення траси картингу
#  14 моделей у «пухкому» мультяшному стилі, три рівні деталізації (SM_Track_<Імʼя>_LOD0/1/2):
#    Curb (поребрик, секція 4 м), Barrier (червоно-білий блок 2 м), TireStack, Grandstand (трибуна),
#    InflatableArch (надувна арка з шахівницею), ArrowSign_L / ArrowSign_R (щити повороту),
#    StartLights_Red / StartLights_Green (світлофор старту), PitGarage (бокс), FlagPost (фінішний прапор),
#    Pennants (гірлянда прапорців 4 м), Floodlight (прожектор), Trophy (кубок)
#  Blender 4.5 LTS:  blender -b --factory-startup -P assets/src/track_props.py [-- --preview]
#  Один матеріал MAT_Track_Atlas, атлас 1024 px: T_Track_BC (колір), T_Track_E (світіння: вогні світлофора,
#  лампи прожектора). Світлофор — дві моделі з однаковою геометрією: гра міняє одну на іншу на старті.
#  Curb, Barrier і Pennants стикуються по X. Тексту в текстурах немає. Опорна точка — центр основи (Z = 0).
#  Спільний каркас — assets/src/iqkit.py, має лежати поруч.
# ============================================================================
import bpy, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iqkit as K
from iqkit import noise, canvas, put, grid, rect, circ, line, shade, c3, box, cyl, sphere, blob, tube, RX, RY, RZ, T3

SW = {"WHITE": (0.96, 0.96, 0.94), "GREY": (0.68, 0.70, 0.74), "DARK": (0.24, 0.26, 0.32), "RED": (0.94, 0.18, 0.14),
      "YELLOW": (1.0, 0.80, 0.08), "BLUE": (0.10, 0.46, 0.95), "GREEN": (0.20, 0.70, 0.22), "ORANGE": (0.97, 0.50, 0.12),
      "BLACK": (0.12, 0.12, 0.15), "TEAL": (0.17, 0.72, 0.72), "GLOW": (1.0, 0.95, 0.75), "PURPLE": (0.58, 0.36, 0.86),
      "GOLD": (1.0, 0.76, 0.16), "STONE": (0.78, 0.78, 0.76)}
TILES = {"CURB": (0, 64, 256, 64), "CHECK": (256, 64, 128, 128), "ARROW_R": (384, 64, 256, 128), "ARROW_L": (640, 64, 256, 128),
         "LIGHTS_R": (0, 192, 256, 64), "LIGHTS_G": (256, 192, 256, 64), "GARAGE": (512, 192, 256, 192)}


def paint_atlas():
    K.glow_swatch("GLOW")
    T = canvas("CURB", SW["WHITE"], 0.03)                        # поребрик: червоно-білі смуги
    Y, X = grid(T)
    T[(X // 32) % 2 == 0] = c3(SW["RED"])
    put("CURB", shade(T, 1.06, 0.9))

    T = canvas("CHECK", SW["WHITE"], 0.02)                       # шахівниця фінішу
    Y, X = grid(T)
    T[((X // 16) + (Y // 16)) % 2 == 0] = c3(SW["BLACK"])
    put("CHECK", T)

    T = canvas("ARROW_R", SW["YELLOW"], 0.03)                    # щит повороту: три шеврони
    Y, X = grid(T)
    for i in range(3):
        m = np.abs((X - 40 - i * 72) - (40 - np.abs(Y - 64) * 0.75)) < 14
        T[m & (np.abs(Y - 64) < 50)] = c3(SW["BLACK"])
    T[:6] = c3(SW["BLACK"]); T[-6:] = c3(SW["BLACK"]); T[:, :6] = c3(SW["BLACK"]); T[:, -6:] = c3(SW["BLACK"])
    put("ARROW_R", T)
    put("ARROW_L", T[:, ::-1])

    for name, on in (("LIGHTS_R", SW["RED"]), ("LIGHTS_G", (0.25, 0.95, 0.30))):   # світлофор: пʼять ламп
        T = canvas(name, SW["BLACK"], 0.03)
        G = np.zeros_like(T)
        for i in range(5):
            circ(T, 28 + i * 50, 32, 22, SW["DARK"]); circ(T, 28 + i * 50, 32, 18, on); circ(G, 28 + i * 50, 32, 18, on)
            circ(T, 22 + i * 50, 26, 5, c3(on) * 0.5 + 0.5)
        put(name, T, glow_img=G)

    T = canvas("GARAGE", SW["WHITE"], 0.03)                      # бокс: ролета, смуга, вікно
    rect(T, 0, 0, 256, 34, SW["BLUE"]); rect(T, 0, 34, 256, 42, SW["YELLOW"])
    rect(T, 24, 60, 168, 192, SW["DARK"])
    for y in range(64, 190, 12):
        rect(T, 28, y, 164, y + 9, (0.78, 0.80, 0.84)); rect(T, 28, y + 7, 164, y + 9, (0.60, 0.62, 0.68))
    rect(T, 186, 70, 240, 120, SW["DARK"]); rect(T, 190, 74, 236, 116, (0.55, 0.85, 0.98))
    rect(T, 190, 74, 236, 86, (0.80, 0.94, 1.0))
    for i in range(4):
        rect(T, 186 + i * 14, 150, 196 + i * 14, 192, (SW["RED"], SW["WHITE"])[i % 2])
    put("GARAGE", T)


# ----------------------------- МОДЕЛІ ---------------------------------------
def build_curb():                                               # поребрик 4,0 × 0,6 × 0,16; стикується по X
    box((4.0, 0.6, 0.16), (0, 0, 0.08), "WHITE", 0.05, "CURB", (0, 0, 1))


def build_barrier():                                            # водоналивний блок 2,0 × 0,6 × 0,85
    for i in range(2):
        box((1.0, 0.6, 0.85), (-0.5 + i, 0, 0.425), ("RED", "WHITE")[i], 0.1, taper=(1, 0.6))
        if K.LOD < 2:
            cyl(0.09, 0.09, 0.06, (-0.5 + i, 0, 0.87), "DARK", sides=(8, 6, 4))


def build_tires():                                              # стос шин Ø 1,0 × 1,05
    for i in range(3):
        sphere(0.5, (0, 0, 0.21 + i * 0.33), "BLACK", (1, 1, 0.42), seg=((14, 6), (10, 4), (6, 3)))
        if K.LOD < 2:
            cyl(0.505, 0.505, 0.07, (0, 0, 0.21 + i * 0.33), ("RED", "YELLOW", "BLUE")[i], sides=(14, 10, 6))
    cyl(0.26, 0.26, 0.02, (0, 0, 1.075), "DARK", sides=(12, 8, 6))


def build_grandstand():                                         # трибуна 6,4 × 3,8 × 4,0, три ряди
    for i in range(3):
        box((6.0, 1.0, 0.5 * (i + 1)), (0, -1.0 + i, 0.25 * (i + 1)), "GREY", 0.04)
        box((5.6, 0.42, 0.14), (0, -1.05 + i, 0.5 * (i + 1) + 0.07), ("RED", "YELLOW", "BLUE")[i], 0.05)
        if K.LOD < 2:
            box((5.6, 0.12, 0.36), (0, -0.8 + i, 0.5 * (i + 1) + 0.25), ("RED", "YELLOW", "BLUE")[i], 0.04)
    box((6.2, 0.2, 3.2), (0, 1.6, 1.6), "BLUE", 0.06)
    for sx in (-1, 1):
        box((0.2, 3.2, 1.6), (sx * 3.0, 0.1, 0.8), "BLUE", 0.06)
        tube((sx * 2.9, -1.4, 0), (sx * 2.9, -1.4, 3.5), 0.09, "YELLOW")
    box((6.6, 3.8, 0.24), (0, 0.05, 3.62), "RED", 0.09, rot=RX(-8))
    if K.LOD == 0:
        box((6.7, 0.16, 0.34), (0, -1.86, 3.34), "WHITE", 0.06, rot=RX(-8))


def build_arch():                                               # надувна арка 8,0 × 4,0; проїзд 5,6 м
    for sx in (-1, 1):
        for i in range(4):
            cyl(0.5, 0.5, 0.82, (sx * 3.4, 0, 0.41 + i * 0.8), ("RED", "WHITE")[i % 2], sides=(14, 10, 6))
        sphere(0.56, (sx * 3.4, 0, 3.45), "RED", seg=((14, 8), (10, 6), (6, 4)))
        if K.LOD < 2:
            cyl(0.62, 0.56, 0.16, (sx * 3.4, 0, 0.08), "DARK", sides=(14, 10, 6))
    cyl(0.5, 0.5, 6.8, (0, 0, 3.45), "WHITE", RY(90), wrap="CHECK", sides=(14, 10, 6))


def build_arrow(tile):
    def f():                                                    # щит повороту 2,4 × 1,9
        for sx in (-1, 1):
            tube((sx * 0.8, 0, 0), (sx * 0.8, 0, 1.2), 0.08, "DARK")
        box((2.4, 0.18, 1.1), (0, 0, 1.35), "BLACK", 0.06, tile)
    return f


def build_lights(tile):
    def f():                                                    # світлофор старту над трасою 7,6 × 4,7
        for sx in (-1, 1):
            box((0.5, 0.5, 0.3), (sx * 3.5, 0, 0.15), "STONE", 0.08)
            box((0.32, 0.32, 4.2), (sx * 3.5, 0, 2.3), "BLUE", 0.07)
            sphere(0.24, (sx * 3.5, 0, 4.5), "YELLOW", seg=((10, 6), (8, 4), (6, 3)))
        box((7.2, 0.36, 0.4), (0, 0, 4.1), "BLUE", 0.09)
        box((3.4, 0.44, 0.9), (0, 0, 3.52), "BLACK", 0.09, tile, "sides")
    return f


def build_garage():                                             # бокс 5,4 × 4,4 × 3,5
    box((5.0, 4.0, 3.0), (0, 0, 1.5), "WHITE", 0.08, "GARAGE")
    box((5.4, 4.4, 0.34), (0, 0, 3.17), "RED", 0.12)
    if K.LOD < 2:
        box((1.2, 0.5, 0.5), (1.6, 0, 3.55), "GREY", 0.1)
    if K.LOD == 0:
        for x in (-2.1, 1.0):
            cyl(0.07, 0.07, 0.5, (x, -2.12, 0.25), "YELLOW", sides=(8, 6, 4))


def build_flagpost():                                           # фінішний прапор на стійці, 3,3 м
    cyl(0.32, 0.26, 0.18, (0, 0, 0.09), "STONE", sides=(12, 8, 6))
    tube((0, 0, 0.1), (0, 0, 3.2), 0.06, "GREY")
    sphere(0.12, (0, 0, 3.25), "YELLOW", seg=((10, 6), (8, 4), (6, 3)))
    box((1.3, 0.04, 0.9), (0.71, 0, 2.7), "WHITE", 0, "CHECK", "sides")


def build_pennants():                                           # гірлянда прапорців 4,0 × 3,2; стикується по X
    for sx in (-1, 1):
        tube((sx * 2.0, 0, 0), (sx * 2.0, 0, 3.1), 0.07, "BLUE")
        sphere(0.12, (sx * 2.0, 0, 3.14), "YELLOW", seg=((10, 6), (8, 4), (6, 3)))
    n = (7, 7, 5)[K.LOD]
    zs = lambda x: 3.0 - 0.5 * (1 - (x / 2.0) ** 2)
    pts = [(-2.0 + 4.0 * i / 6, 0, zs(-2.0 + 4.0 * i / 6)) for i in range(7)] if K.LOD < 2 else [(-2, 0, 3.0), (0, 0, 2.5), (2, 0, 3.0)]
    for a, b in zip(pts, pts[1:]):
        tube(a, b, 0.02, "DARK", sides=(5, 4, 3))
    for i in range(n):
        x = -1.6 + 3.2 * i / (n - 1)
        box((0.42, 0.03, 0.5), (0, 0, 0), ("RED", "YELLOW", "BLUE", "GREEN", "PURPLE")[i % 5], 0, taper=(0.06, 1), rot=T3(x, 0, zs(x) - 0.28) @ RY(180))


def build_floodlight():                                         # прожектор-щогла 6,6 м
    cyl(0.4, 0.34, 0.3, (0, 0, 0.15), "STONE", sides=(12, 8, 6))
    tube((0, 0, 0.2), (0, 0, 5.9), 0.12, "GREY")
    box((1.9, 0.4, 1.0), (0, 0, 0), "DARK", 0.1, rot=T3(0, -0.1, 6.1) @ RX(20))
    for i in range(6):
        sphere(0.24, (0, 0, 0), "GLOW", (1, 0.45, 1), T3(0, -0.1, 6.1) @ RX(20) @ T3(-0.6 + (i % 3) * 0.6, -0.2, -0.24 + (i // 3) * 0.48), seg=((10, 6), (8, 4), (6, 3)))


def build_trophy():                                             # кубок переможця, 1,1 м
    box((0.6, 0.6, 0.2), (0, 0, 0.1), "DARK", 0.05)
    box((0.4, 0.4, 0.16), (0, 0, 0.28), "RED", 0.04)
    cyl(0.07, 0.05, 0.22, (0, 0, 0.47), "GOLD", sides=(10, 8, 5))
    cyl(0.14, 0.32, 0.46, (0, 0, 0.81), "GOLD", sides=(12, 8, 6))
    cyl(0.34, 0.34, 0.06, (0, 0, 1.06), "GOLD", sides=(12, 8, 6))
    if K.LOD < 2:
        for sx in (-1, 1):
            pts = [(sx * 0.26, 0, 0.96), (sx * 0.46, 0, 0.92), (sx * 0.46, 0, 0.72), (sx * 0.2, 0, 0.64)]
            for a, b in zip(pts, pts[1:]):
                tube(a, b, 0.035, "GOLD", sides=(6, 5, 4))


MODELS = [("Curb", build_curb, 3), ("Barrier", build_barrier, 3), ("TireStack", build_tires, 3), ("Grandstand", build_grandstand, 3),
          ("InflatableArch", build_arch, 3), ("ArrowSign_L", build_arrow("ARROW_L"), 3), ("ArrowSign_R", build_arrow("ARROW_R"), 3),
          ("StartLights_Red", build_lights("LIGHTS_R"), 3), ("StartLights_Green", build_lights("LIGHTS_G"), 3),
          ("PitGarage", build_garage, 3), ("FlagPost", build_flagpost, 3), ("Pennants", build_pennants, 3),
          ("Floodlight", build_floodlight, 3), ("Trophy", build_trophy, 3)]


def scene(put, slab, flat):                                     # сценка: стартова пряма
    g1, g2 = flat("PV_Grass1", (0.30, 0.72, 0.22)), flat("PV_Grass2", (0.38, 0.80, 0.26))
    for i in range(-10, 10):
        for j in range(-8, 8):
            slab("PV_G", (2, 2, 0.1), (i * 2 + 1, j * 2 + 1, -0.05), (g1, g2)[(i + j) % 2])
    slab("PV_Road", (40, 7, 0.1), (0, 0, -0.03), flat("PV_Asphalt", (0.36, 0.38, 0.44)))
    for i in range(-4, 5):
        put("Curb_LOD0", (i * 4, 3.8, 0)); put("Curb_LOD0", (i * 4, -3.8, 0))
    put("StartLights_Red_LOD0", (-2, 0, 0), 90); put("InflatableArch_LOD0", (6, 0, 0), 90)
    put("Grandstand_LOD0", (-5, 7.6, 0)); put("PitGarage_LOD0", (3.2, 8.2, 0)); put("Floodlight_LOD0", (-9.6, 6.4, 0), -20)
    for i in range(3):
        put("Barrier_LOD0", (-8 + i * 2, -4.9, 0)); put("TireStack_LOD0", (8.4 + i * 1.1, 5.0, 0))
    put("ArrowSign_R_LOD0", (11.5, -5.4, 0), 10); put("ArrowSign_L_LOD0", (0.5, -5.4, 0)); put("FlagPost_LOD0", (-2.8, -4.8, 0))
    put("Pennants_LOD0", (-12, -5.2, 0)); put("Pennants_LOD0", (5.4, -5.2, 0)); put("Trophy_LOD0", (-0.6, 4.9, 0))
    return (9.0, -20.0, 11.0), (0.5, 0.8, 1.2), 34


K.setup("Track", SW, TILES, seed=80)
paint_atlas()
K.build(MODELS)
K.preview(scene, __file__)
