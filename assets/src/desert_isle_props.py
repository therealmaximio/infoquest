# ============================================================================
#  ІнфоКвест · набір DesertIsle — піщаний острів (східний базар, оазис)
#  15 моделей у «пухкому» мультяшному стилі, три рівні деталізації (SM_DesertIsle_<Імʼя>_LOD0/1/2):
#    AdobeHouse (глиняний дім із банею), Tent (смугастий намет), Palm_A, Palm_B, Cactus_A, Cactus_B, Well,
#    MarketStall (ятка з навісом), Pots (глечики), Carpet, OasisPond, RockArch, Lamp, RopeFence (секція 3 м), Signpost
#  Blender 4.5 LTS:  blender -b --factory-startup -P assets/src/desert_isle_props.py [-- --preview]
#  Один матеріал MAT_DesertIsle_Atlas, атлас 1024 px: T_DesertIsle_BC, T_DesertIsle_E (світяться ліхтар і вікна дому).
#  Палітра — з docs/tz-modeli.md §1. Тексту в текстурах немає.
#  Імʼя набору DesertIsle: префікс «Desert_» експортер зрізає. Канатний місток — у наборі Bridges.
#  Спільний каркас — assets/src/iqkit.py, має лежати поруч.
# ============================================================================
import bpy, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iqkit as K
from iqkit import noise, canvas, put, grid, rect, circ, line, shade, c3, box, cyl, sphere, blob, dome, tube, RX, RY, RZ, T3

SW = {"SAND": (0.93, 0.80, 0.54), "CLAY": (0.79, 0.55, 0.30), "CLAY_D": (0.62, 0.40, 0.22), "TEAL": (0.17, 0.70, 0.69),
      "WHITE": (0.97, 0.95, 0.90), "PALM": (0.31, 0.60, 0.23), "PALM_L": (0.52, 0.78, 0.30), "TRUNK": (0.62, 0.44, 0.28),
      "CACTUS": (0.36, 0.68, 0.36), "RED": (0.90, 0.22, 0.16), "YELLOW": (1.0, 0.80, 0.08), "ORANGE": (0.97, 0.50, 0.12),
      "WATER": (0.25, 0.66, 0.88), "DARK": (0.22, 0.18, 0.16), "GLOW": (1.0, 0.86, 0.46), "ROPE": (0.86, 0.72, 0.44),
      "PINK": (0.98, 0.50, 0.70), "STONE": (0.84, 0.70, 0.50)}
TILES = {"STRIPE": (0, 128, 256, 128), "CARPET": (256, 128, 128, 256), "WATERO": (384, 128, 128, 128)}
S_SM = ((8, 5), (6, 4), (5, 3))


def paint_atlas():
    K.glow_swatch("GLOW")
    T = canvas("STRIPE", SW["WHITE"], 0.04)                      # смугаста тканина навісів і намету
    Y, X = grid(T)
    k = (X // 16) % 4
    T[k == 0] = c3(SW["RED"]); T[k == 2] = c3(SW["TEAL"])
    put("STRIPE", shade(T, 1.1, 0.86))

    T = canvas("CARPET", SW["RED"], 0.08, 4)                     # килим: облямівка й ромби
    for a, col in ((0, SW["YELLOW"]), (6, SW["TEAL"]), (12, SW["WHITE"])):
        rect(T, a, a, 128 - a, a + 4, col); rect(T, a, 252 - a, 128 - a, 256 - a, col); rect(T, a, a, a + 4, 256 - a, col); rect(T, 124 - a, a, 128 - a, 256 - a, col)
    Y, X = grid(T)
    for cy in (64, 128, 192):
        d = np.abs(X - 64) + np.abs(Y - cy) * 0.9
        T[d < 28] = c3(SW["YELLOW"]); T[d < 20] = c3(SW["TEAL"]); T[d < 9] = c3(SW["WHITE"])
    for y in range(0, 256, 8):
        rect(T, 0, y, 3, y + 4, SW["WHITE"]); rect(T, 125, y, 128, y + 4, SW["WHITE"])
    put("CARPET", T)

    T = canvas("WATERO", SW["WATER"], 0.08, 20)                  # вода оазису
    Y, X = grid(T)
    d = np.hypot(X - 64, Y - 64)
    T[(d % 20) < 1.6] *= 1.25
    put("WATERO", T)


# ----------------------------- МОДЕЛІ ---------------------------------------
def build_house():                                              # глиняний дім із банею 5,4 × 4,6 × 4,6
    box((5.0, 4.2, 2.8), (0, 0, 1.4), "CLAY", 0.18, taper=(0.94, 0.94))
    box((5.0, 4.2, 0.3), (0, 0, 2.85), "SAND", 0.1)
    dome(1.5, (-0.8, 0, 2.95), "WHITE", (1, 1, 1.0)); sphere(0.16, (-0.8, 0, 4.5), "TEAL", seg=S_SM)
    box((1.2, 0.2, 1.9), (-0.9, -2.06, 0.95), "DARK", 0.3)
    box((1.36, 0.24, 2.05), (-0.9, -2.0, 1.03), "TEAL", 0.34)
    for x in (0.9, 1.9):
        box((0.6, 0.16, 0.8), (x, -2.04, 1.7), "GLOW", 0.2)
    box((2.2, 1.2, 0.08), (1.4, -2.6, 2.3), "WHITE", 0, "STRIPE", (0, 0, 1), rot=RX(-14))
    for x in (0.4, 2.4):
        tube((x, -3.1, 0), (x, -3.1, 2.18), 0.05, "TRUNK", sides=(6, 5, 4))
    if K.LOD < 2:
        for x in (-2.0, -1.0, 0, 1.0, 2.0):
            tube((x, -2.0, 2.5), (x, -2.36, 2.5), 0.07, "TRUNK", sides=(6, 5, 4))                # балки зі стіни
        box((1.0, 1.0, 0.7), (1.6, 1.0, 3.3), "CLAY", 0.12)


def build_tent():                                               # смугастий намет 4,0 × 4,0 × 3,3
    box((4.0, 4.0, 2.9), (0, 0, 1.45), "WHITE", 0.12, "STRIPE", "sides", taper=(0.08, 0.08))
    box((1.1, 0.5, 1.6), (0, -1.45, 0.8), "DARK", 0.2, taper=(0.3, 1))
    tube((0, 0, 2.8), (0, 0, 3.3), 0.04, "TRUNK", sides=(6, 5, 4))
    box((0.5, 0.03, 0.3), (0.27, 0, 3.12), "RED", 0)
    if K.LOD < 2:
        for sx in (-1, 1):
            for sy in (-1, 1):
                tube((sx * 1.5, sy * 1.5, 1.0), (sx * 2.5, sy * 2.5, 0.02), 0.02, "ROPE", sides=(4, 4, 3))
                box((0.1, 0.1, 0.2), (sx * 2.5, sy * 2.5, 0.1), "TRUNK", 0.02)


def build_palm(h, lean, n):
    def f():                                                    # пальма
        dome(0.9, (0, 0, 0), "SAND", (1, 1, 0.16), seg=((10, 4), (8, 3), (6, 3)))
        seg = (5, 4, 2)[K.LOD]
        pts = [(lean * (i / seg) ** 2, 0, 0.1 + (h - 0.1) * i / seg) for i in range(seg + 1)]
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            tube(a, b, 0.2 - 0.07 * i / seg, "TRUNK", sides=(8, 6, 5))
        top = pts[-1]
        for i in range((n, n - 1, n - 2)[K.LOD]):
            m = (n, n - 1, n - 2)[K.LOD]
            M = T3(*top) @ RZ(i * 360 / m) @ RY(28)
            sphere(1.0, (0, 0, 0), ("PALM", "PALM_L")[i % 2], (1.0, 0.24, 0.07), M @ T3(0.9, 0, 0), seg=((8, 4), (6, 3), (5, 3)))
            if K.LOD < 2:
                sphere(1.0, (0, 0, 0), ("PALM", "PALM_L")[i % 2], (0.6, 0.2, 0.06), M @ T3(1.8, 0, -0.22) @ RY(40), seg=((6, 3), (5, 3), (5, 3)))
        sphere(0.24, top, "PALM", seg=S_SM)
        if K.LOD < 2:
            for i in range(3):
                a = i * 2.1
                sphere(0.14, (top[0] + 0.2 * math.cos(a), 0.2 * math.sin(a), top[2] - 0.22), "TRUNK", seg=S_SM)   # кокоси
    return f


def build_cactus_a():                                           # кактус-сагуаро, 2,4 м
    dome(0.7, (0, 0, 0), "SAND", (1, 1, 0.16), seg=((10, 4), (8, 3), (6, 3)))
    cyl(0.3, 0.28, 2.0, (0, 0, 1.05), "CACTUS", sides=(10, 8, 6)); sphere(0.28, (0, 0, 2.05), "CACTUS", seg=((10, 6), (8, 4), (6, 3)))
    for s, z, hh in ((1, 0.9, 0.8), (-1, 1.2, 0.6)):
        tube((0, 0, z), (s * 0.62, 0, z), 0.17, "CACTUS", sides=(8, 6, 5))
        cyl(0.17, 0.16, hh, (s * 0.62, 0, z + hh / 2), "CACTUS", sides=(8, 6, 5))
        sphere(0.17, (s * 0.62, 0, z), "CACTUS", seg=S_SM); sphere(0.16, (s * 0.62, 0, z + hh), "CACTUS", seg=S_SM)
    if K.LOD < 2:
        sphere(0.12, (0.1, -0.1, 2.32), "PINK", (1, 1, 0.6), seg=S_SM); sphere(0.06, (0.1, -0.1, 2.36), "YELLOW", seg=S_SM)


def build_cactus_b():                                           # кулястий кактус із квіткою, 0,9 м
    sphere(0.5, (0, 0, 0.42), "CACTUS", (1, 1, 0.84))
    sphere(0.3, (0.52, 0.1, 0.26), "CACTUS", (1, 1, 0.86), seg=((10, 6), (8, 4), (6, 3)))
    sphere(0.16, (0, 0, 0.86), "PINK", (1, 1, 0.5), seg=S_SM)
    if K.LOD < 2:
        sphere(0.07, (0, 0, 0.92), "YELLOW", seg=S_SM); sphere(0.1, (0.52, 0.1, 0.54), "ORANGE", (1, 1, 0.5), seg=S_SM)


def build_well():                                               # криниця 2,4 × 2,0 × 3,0
    cyl(0.95, 0.9, 0.8, (0, 0, 0.4), "CLAY", sides=(14, 10, 6))
    cyl(1.02, 1.02, 0.14, (0, 0, 0.85), "SAND", sides=(14, 10, 6))
    cyl(0.7, 0.7, 0.02, (0, 0, 0.93), "WATER", sides=(12, 8, 6))
    for sx in (-1, 1):
        box((0.2, 0.2, 2.4), (sx * 1.0, 0, 1.2), "TRUNK", 0.05)
    tube((-1.0, 0, 2.0), (1.0, 0, 2.0), 0.07, "TRUNK", sides=(8, 6, 4))
    box((2.6, 1.6, 0.6), (0, 0, 2.7), "TEAL", 0.08, taper=(1, 0.08))
    tube((0, 0, 2.0), (0, 0, 1.3), 0.02, "ROPE", sides=(4, 4, 3))
    cyl(0.14, 0.18, 0.28, (0, 0, 1.18), "CLAY_D", sides=(8, 6, 5))
    if K.LOD < 2:
        tube((1.1, 0, 2.0), (1.3, 0, 2.0), 0.04, "DARK", sides=(5, 4, 3)); tube((1.3, 0, 2.0), (1.3, 0, 1.7), 0.04, "DARK", sides=(5, 4, 3))


def build_stall():                                              # ятка з навісом 3,2 × 2,4 × 2,9
    box((2.8, 1.1, 0.9), (0, 0, 0.45), "CLAY", 0.1)
    box((3.0, 1.3, 0.1), (0, 0, 0.94), "TRUNK", 0.035)
    for sx in (-1, 1):
        for sy in (-0.5, 0.9):
            tube((sx * 1.4, sy, 0), (sx * 1.4, sy, 2.6 if sy > 0 else 2.2), 0.06, "TRUNK", sides=(6, 5, 4))
    box((3.3, 2.0, 0.08), (0, 0.2, 2.44), "WHITE", 0, "STRIPE", (0, 0, 1), rot=RX(16))
    for i in range((6, 5, 3)[K.LOD]):
        n = (6, 5, 3)[K.LOD]
        sphere(0.16, (-1.0 + 2.0 * i / (n - 1), (-0.15, 0.2)[i % 2], 1.12), ("ORANGE", "YELLOW", "RED")[i % 3], seg=S_SM)
    if K.LOD < 2:
        cyl(0.22, 0.28, 0.3, (1.0, -0.2, 1.14), "TRUNK", sides=(8, 6, 5))
        for i in range(4):
            sphere(0.09, (1.0 + 0.1 * math.cos(i * 1.6), -0.2 + 0.1 * math.sin(i * 1.6), 1.34), "CLAY_D", (1, 1, 1.4), seg=S_SM)   # фініки


def pot(x, y, s, kind, band):
    cyl(0.16 * s, 0.2 * s, 0.06 * s, (x, y, 0.03 * s), kind, sides=(10, 8, 6))
    sphere(0.3 * s, (x, y, 0.36 * s), kind, (1, 1, 1.15), seg=((12, 6), (8, 4), (6, 3)))
    cyl(0.14 * s, 0.18 * s, 0.2 * s, (x, y, 0.74 * s), kind, sides=(10, 8, 6))
    if K.LOD < 2:
        cyl(0.305 * s, 0.305 * s, 0.07 * s, (x, y, 0.4 * s), band, sides=(12, 8, 6))


def build_pots():                                               # три глечики 1,5 × 1,1 × 1,1
    pot(0, 0, 1.3, "CLAY", "TEAL"); pot(0.6, -0.2, 0.9, "CLAY_D", "WHITE"); pot(-0.5, -0.25, 0.7, "TEAL", "YELLOW")


def build_carpet():                                             # килим 2,0 × 4,0
    box((2.0, 4.0, 0.04), (0, 0, 0.02), "RED", 0, "CARPET", (0, 0, 1))


def build_pond():                                               # оазис: вода, каміння, очерет Ø 4,4
    cyl(2.2, 2.3, 0.1, (0, 0, 0.05), "SAND", sides=(16, 12, 8))
    cyl(1.8, 1.8, 0.11, (0, 0, 0.056), "WATER", tile="WATERO", sides=(16, 12, 8))
    for i in range((6, 5, 4)[K.LOD]):
        a = i * 1.05 + 0.4
        blob(0.3, (1.9 * math.cos(a), 1.9 * math.sin(a), 0.27), "STONE", (1.1, 1, 0.8), RZ(i * 40), 0.1, sub=(1, 1, 1))
    for i in range((7, 5, 3)[K.LOD]):                           # очерет
        a = 3.6 + i * 0.3
        x, y = 1.7 * math.cos(a), 1.7 * math.sin(a)
        tube((x, y, 0.08), (x * 1.04, y * 1.04, 1.0 + 0.2 * (i % 2)), 0.03, "PALM_L", sides=(5, 4, 3))
        if K.LOD < 2:
            cyl(0.05, 0.05, 0.22, (x * 1.04, y * 1.04, 1.0 + 0.2 * (i % 2)), "TRUNK", sides=(5, 4, 3))


def build_arch():                                               # кам'яна арка з пісковику 4,6 × 3,4
    for sx in (-1, 1):
        blob(0.8, (sx * 1.5, 0, 0.86), "STONE", (1, 1, 1.0), jitter=0.1, sub=(2, 1, 1))
        blob(0.66, (sx * 1.4, 0, 1.7), "CLAY", (1, 1, 1.1), jitter=0.1, sub=(2, 1, 1))
    blob(1.0, (0, 0, 2.7), "STONE", (2.3, 0.9, 0.6), jitter=0.08, sub=(2, 1, 1))
    if K.LOD < 2:
        blob(0.4, (2.3, 0.3, 0.37), "CLAY", (1, 1, 0.8), jitter=0.1, sub=(1, 1, 1))


def build_lamp():                                               # східний ліхтар на стовпі, 2,7 м
    cyl(0.26, 0.2, 0.18, (0, 0, 0.09), "STONE", sides=(10, 8, 6))
    tube((0, 0, 0.1), (0, 0, 2.5), 0.06, "TRUNK", sides=(8, 6, 4))
    tube((0, 0, 2.5), (0.5, 0, 2.6), 0.045, "TRUNK", sides=(6, 5, 4))
    cyl(0.08, 0.16, 0.14, (0.5, 0, 2.5), "TEAL", sides=(8, 6, 5))
    sphere(0.2, (0.5, 0, 2.26), "GLOW", (1, 1, 1.25), seg=((10, 6), (8, 4), (6, 3)))
    cyl(0.14, 0.03, 0.2, (0.5, 0, 1.96), "TEAL", sides=(8, 6, 5))


def build_fence():                                              # канатна огорожа, секція 3,0 × 1,1; стикується по X
    for sx in (-1, 1):
        box((0.2, 0.2, 1.0), (sx * 1.4, 0, 0.5), "TRUNK", 0.05, taper=(0.8, 0.8))
        sphere(0.14, (sx * 1.4, 0, 1.04), "TEAL", seg=S_SM)
    for z in (0.5, 0.85):
        pts = [(-1.4 + 2.8 * i / 4, 0, z - 0.14 * math.sin(math.pi * i / 4)) for i in range(5)] if K.LOD < 2 else [(-1.4, 0, z), (0, 0, z - 0.14), (1.4, 0, z)]
        for a, b in zip(pts, pts[1:]):
            tube(a, b, 0.04, "ROPE", sides=(6, 5, 4))


def build_signpost():                                           # вказівник 1,3 × 2,6
    cyl(0.26, 0.2, 0.16, (0, 0, 0.08), "STONE", sides=(10, 8, 6))
    box((0.16, 0.16, 2.4), (0, 0, 1.3), "TRUNK", 0.04)
    sphere(0.14, (0, 0, 2.54), "TEAL", seg=S_SM)
    box((1.0, 0.08, 0.3), (0.36, -0.1, 2.0), "SAND", 0.03, rot=RZ(8))
    box((1.0, 0.08, 0.3), (-0.36, -0.1, 1.55), "TEAL", 0.03, rot=RZ(-8))


MODELS = [("AdobeHouse", build_house, 3), ("Tent", build_tent, 3), ("Palm_A", build_palm(3.6, 0.9, 7), 3), ("Palm_B", build_palm(2.6, -0.6, 6), 3),
          ("Cactus_A", build_cactus_a, 3), ("Cactus_B", build_cactus_b, 3), ("Well", build_well, 3), ("MarketStall", build_stall, 3),
          ("Pots", build_pots, 3), ("Carpet", build_carpet, 1), ("OasisPond", build_pond, 3), ("RockArch", build_arch, 3),
          ("Lamp", build_lamp, 3), ("RopeFence", build_fence, 3), ("Signpost", build_signpost, 3)]



# ----------------------------- ДРУГІ ВАРІАНТИ (_B) -------------------------
def build_house_b():                                            # двоповерхова вежа з пласким дахом і драбиною 3,6 × 3,6 × 5,6
    box((3.4, 3.4, 2.6), (0, 0, 1.3), "SAND", 0.16, taper=(0.94, 0.94))
    box((2.6, 2.6, 2.2), (0, 0, 3.7), "CLAY", 0.14, taper=(0.94, 0.94))
    box((3.4, 3.4, 0.24), (0, 0, 2.66), "CLAY_D", 0.08); box((2.7, 2.7, 0.24), (0, 0, 4.86), "SAND", 0.08)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box((0.4, 0.4, 0.4), (sx * 1.1, sy * 1.1, 5.16), "SAND", 0.08)
    box((1.0, 0.2, 1.7), (0, -1.66, 0.85), "DARK", 0.28)
    box((0.5, 0.16, 0.7), (0, -1.26, 3.8), "GLOW", 0.18)
    if K.LOD < 2:
        for sx in (-1, 1):
            tube((1.2 + sx * 0.2, -1.9, 0.02), (1.2 + sx * 0.2, -1.7, 2.7), 0.04, "TRUNK", sides=(5, 4, 3))
        for i in range(5):
            tube((1.0, -1.88 + i * 0.03, 0.4 + i * 0.5), (1.4, -1.88 + i * 0.03, 0.4 + i * 0.5), 0.03, "TRUNK", sides=(5, 4, 3))


def build_tent_b():                                             # низький широкий навіс бедуїнів 5,0 × 3,0 × 2,2
    for sx in (-1, 0, 1):
        for sy in (-1, 1):
            tube((sx * 2.2, sy * 1.2, 0), (sx * 2.2, sy * 1.2, 1.6 + 0.4 * (sx == 0)), 0.06, "TRUNK", sides=(6, 5, 4))
    for sx in (-1, 1):
        box((2.3, 2.8, 0.08), (0, 0, 0), "WHITE", 0, "STRIPE", (0, 0, 1), rot=T3(sx * 1.1, 0, 1.84) @ RY(sx * 10))
    box((2.0, 4.0, 0.04), (0, 0, 0.02), "RED", 0, "CARPET", (0, 0, 1), rot=RZ(90))
    if K.LOD < 2:
        box((0.5, 0.5, 0.14), (-1.2, 0.4, 0.1), "TEAL", 0.05); box((0.5, 0.5, 0.14), (1.2, -0.3, 0.1), "ORANGE", 0.05)


def build_lamp_b():                                             # підлоговий ліхтар-лампа, 1,0 м
    cyl(0.2, 0.16, 0.1, (0, 0, 0.05), "CLAY_D", sides=(8, 6, 5))
    sphere(0.26, (0, 0, 0.4), "GLOW", (1, 1, 1.2), seg=((10, 6), (8, 4), (6, 3)))
    for a in (0, 90, 180, 270):
        tube((0.2 * math.cos(math.radians(a)), 0.2 * math.sin(math.radians(a)), 0.1), (0.1 * math.cos(math.radians(a)), 0.1 * math.sin(math.radians(a)), 0.74), 0.025, "TEAL", sides=(4, 4, 3))
    cyl(0.14, 0.02, 0.24, (0, 0, 0.84), "TEAL", sides=(8, 6, 5))


def build_fence_b():                                            # низька глиняна стінка, секція 3,0 × 0,9; стикується по X
    box((3.0, 0.5, 0.7), (0, 0, 0.35), "CLAY", 0.12)
    box((3.0, 0.6, 0.16), (0, 0, 0.74), "SAND", 0.06)
    if K.LOD < 2:
        for x in (-1.0, 0, 1.0):
            box((0.3, 0.52, 0.3), (x, 0, 0.36), "TEAL", 0.06)


def build_pots_b():                                             # кошики з фруктами 1,6 × 0,8 × 0,6
    for i, (x, y, k) in enumerate(((-0.5, 0, "ORANGE"), (0.5, 0.05, "YELLOW"), (0, -0.3, "RED"))):
        cyl(0.24, 0.32, 0.3, (x, y, 0.15), "ROPE", sides=(10, 8, 6))
        n = (5, 4, 1)[K.LOD]
        for j in range(n):
            a = j * 2.39996
            sphere(0.11 if n > 1 else 0.26, (x + 0.14 * math.cos(a) * (n > 1), y + 0.14 * math.sin(a) * (n > 1), 0.34), k, seg=S_SM)


MODELS += [("AdobeHouse_B", build_house_b, 3), ("Tent_B", build_tent_b, 3), ("Lamp_B", build_lamp_b, 3), ("RopeFence_B", build_fence_b, 3), ("Pots_B", build_pots_b, 3)]


# ----------------------------- ДОДАТКОВІ МОДЕЛІ ---------------------------
def build_cart():                                               # караванний візок 3,2 × 1,8 × 1,9
    box((2.4, 1.4, 0.16), (0, 0, 0.78), "TRUNK", 0.04)
    for sx in (-1, 1):
        cyl(0.5, 0.5, 0.14, (0.2, sx * 0.82, 0.5), "TRUNK", RX(90), sides=(12, 8, 6)); cyl(0.12, 0.12, 0.2, (0.2, sx * 0.82, 0.5), "CLAY_D", RX(90), sides=(8, 6, 5))
        box((2.4, 0.08, 0.4), (0, sx * 0.66, 1.04), "CLAY", 0.03)
        tube((-1.2, sx * 0.4, 0.8), (-2.2, sx * 0.4, 0.5), 0.04, "TRUNK", sides=(5, 4, 3))
    box((1.6, 1.1, 0.6), (0.2, 0, 1.2), "WHITE", 0.2, "STRIPE", "sides")
    if K.LOD < 2:
        sphere(0.24, (-0.84, 0.1, 1.06), "CLAY_D", (1, 1, 1.2), seg=S_SM)


def build_dune():                                               # дюна 5,0 × 3,4 × 1,2
    dome(1.6, (0, 0, 0), "SAND", (1.5, 1.0, 0.74)); dome(1.1, (1.6, 0.4, 0), "SAND", (1.3, 1.0, 0.6), seg=((10, 4), (8, 3), (6, 3)))
    if K.LOD < 2:
        dome(0.8, (-1.7, -0.5, 0), "SAND", (1.2, 1.0, 0.5), seg=((10, 4), (8, 3), (6, 3)))


def build_ruins():                                              # руїни: стіна з аркою й уламки 3,6 × 1,2 × 2,6
    box((1.0, 0.8, 2.4), (-1.2, 0, 1.2), "STONE", 0.14, taper=(0.9, 0.9)); box((1.0, 0.8, 1.5), (1.2, 0, 0.75), "STONE", 0.14, taper=(0.86, 0.9))
    box((1.6, 0.8, 0.5), (-0.4, 0, 2.3), "CLAY", 0.14)
    blob(0.36, (1.3, 0.1, 1.74), "CLAY", (1.1, 1, 0.7), jitter=0.1, sub=(1, 1, 1))
    if K.LOD < 2:
        blob(0.3, (0.4, -0.6, 0.34), "STONE", jitter=0.12, sub=(1, 1, 1)); blob(0.2, (-0.2, 0.6, 0.24), "CLAY", jitter=0.12, sub=(1, 1, 1))
        box((1.02, 0.82, 0.14), (-1.2, 0, 1.0), "TEAL", 0.04)


def build_chest():                                              # скриня зі скарбами 1,2 × 0,8 × 1,0
    box((1.2, 0.8, 0.5), (0, 0, 0.25), "TRUNK", 0.06)
    box((1.2, 0.3, 0.7), (0, 0.42, 0.78), "CLAY_D", 0.1, rot=RX(-20))                         # відкинуте віко
    for x in (-0.42, 0.42):
        box((0.12, 0.84, 0.54), (x, 0, 0.27), "YELLOW", 0.03)
    for i in range((7, 5, 3)[K.LOD]):
        a = i * 2.39996
        sphere(0.11, (0.34 * math.cos(a), 0.2 * math.sin(a) - 0.02, 0.54 + 0.04 * (i % 2)), ("YELLOW", "YELLOW", "TEAL", "RED")[i % 4], (1, 1, 0.6), seg=S_SM)


def build_agave():                                              # агава, 1,0 м
    n = (9, 7, 5)[K.LOD]
    for i in range(n):
        box((0.26, 0.08, 0.9), (0, 0, 0), ("CACTUS", "PALM_L")[i % 2], 0.02, taper=(0.06, 0.5), rot=RZ(i * 360 / n) @ T3(0.1, 0, 0.16) @ RY(20 + 24 * (i % 2)) @ T3(0, 0, 0.42))
    sphere(0.2, (0, 0, 0.14), "CACTUS", (1, 1, 0.8), seg=S_SM)


def build_oven():                                               # глиняна піч 1,6 × 1,6 × 1,7
    box((1.6, 1.6, 0.5), (0, 0, 0.25), "STONE", 0.08)
    dome(0.74, (0, 0, 0.5), "CLAY", (1, 1, 1.1)); box((0.5, 0.2, 0.44), (0, -0.66, 0.74), "DARK", 0.14)
    cyl(0.14, 0.12, 0.5, (0, 0.2, 1.46), "CLAY_D", sides=(8, 6, 5))
    if K.LOD < 2:
        box((0.36, 0.12, 0.22), (0, -0.7, 0.66), "GLOW", 0.06)
        for i in range(3):
            sphere(0.14, (-0.5 + i * 0.22, -0.56, 0.56), "SAND", (1, 1, 0.4), seg=S_SM)                      # коржі


def build_fountain():                                           # фонтан у кахлях Ø 2,6 × 1,5
    cyl(1.3, 1.3, 0.5, (0, 0, 0.25), "TEAL", sides=(8, 8, 8)); cyl(1.36, 1.36, 0.1, (0, 0, 0.52), "WHITE", sides=(8, 8, 8))
    cyl(1.06, 1.06, 0.02, (0, 0, 0.575), "WATER", tile="WATERO", sides=(8, 8, 8))
    cyl(0.16, 0.2, 0.7, (0, 0, 0.9), "CLAY", sides=(8, 6, 5)); sphere(0.24, (0, 0, 1.3), "TEAL", seg=((10, 6), (8, 4), (6, 3)))
    if K.LOD < 2:
        for i in range(4):
            a = i * math.pi / 2
            tube((0.14 * math.cos(a), 0.14 * math.sin(a), 1.2), (0.6 * math.cos(a), 0.6 * math.sin(a), 0.6), 0.035, "WATER", sides=(5, 4, 3))


def build_banner():                                             # прапори на жердинах 3,0 × 3,4; стикується по X
    for sx in (-1, 1):
        tube((sx * 1.4, 0, 0), (sx * 1.4, 0, 3.3), 0.05, "TRUNK", sides=(6, 5, 4)); sphere(0.1, (sx * 1.4, 0, 3.34), "YELLOW", seg=S_SM)
    tube((-1.4, 0, 3.0), (1.4, 0, 3.0), 0.02, "ROPE", sides=(4, 4, 3))
    n = (5, 5, 3)[K.LOD]
    for i in range(n):
        box((0.44, 0.03, 0.8 + 0.2 * (i % 2)), (-1.0 + 2.0 * i / (n - 1), 0, 2.58 - 0.1 * (i % 2)), ("RED", "TEAL", "YELLOW", "WHITE", "ORANGE")[i % 5], 0)


MODELS += [("Cart", build_cart, 3), ("Dune", build_dune, 3), ("Ruins", build_ruins, 3), ("Chest", build_chest, 3), ("Agave", build_agave, 3), ("Oven", build_oven, 3), ("TileFountain", build_fountain, 3), ("Banner", build_banner, 3)]

def scene(put, slab, flat):                                     # сценка: базар біля оазису
    slab("PV_Sand", (40, 30, 0.1), (0, 0, -0.05), flat("PV_SandMat", (0.90, 0.76, 0.50)))
    slab("PV_Path", (3.0, 30, 0.1), (0, 0, -0.03), flat("PV_PathMat", (0.96, 0.86, 0.64)))
    put("AdobeHouse_LOD0", (-6.0, 5.4, 0), 15); put("Tent_LOD0", (5.6, 6.0, 0), -20); put("MarketStall_LOD0", (-5.6, -1.0, 0), 20); put("RockArch_LOD0", (0, 8.4, 0))
    for i, (x, y, n) in enumerate(((-10.6, 2.0, "A"), (9.6, 2.4, "B"), (8.6, -3.4, "A"), (-11.0, -4.6, "B"), (3.4, 9.6, "A"), (-2.6, 10.0, "B"))):
        put("Palm_%s_LOD0" % n, (x, y, 0), i * 60)
    for i in range(3):
        put("RopeFence_LOD0", (-9.2 + i * 3, -6.8, 0)); put("RopeFence_LOD0", (3.2 + i * 3, -6.8, 0))
    put("OasisPond_LOD0", (6.0, -1.0, 0)); put("Well_LOD0", (-2.6, 3.6, 0), 30); put("Lamp_LOD0", (-1.9, -3.4, 0)); put("Lamp_LOD0", (1.9, 1.6, 0), 180)
    put("Pots_LOD0", (-8.4, -2.4, 0), 20); put("Pots_LOD0", (3.0, 4.4, 0), 200); put("Carpet", (-4.4, -4.4, 0), 70); put("Signpost_LOD0", (1.9, -1.6, 0), -20)
    put("Cactus_A_LOD0", (10.6, 6.4, 0)); put("Cactus_B_LOD0", (2.8, -4.6, 0)); put("Cactus_A_LOD0", (-11.4, 7.4, 0), 60); put("Cactus_B_LOD0", (-9.0, 8.6, 0), 30)
    put("AdobeHouse_B_LOD0", (-12.4, -1.0, 0), 50); put("Tent_B_LOD0", (11.6, -1.0, 0), -60); put("Lamp_B_LOD0", (-3.6, -5.6, 0)); put("Pots_B_LOD0", (-7.0, 1.0, 0))
    for i in range(2):
        put("RopeFence_B_LOD0", (-13.8, -5.4 + i * 3, 0), 90)
    put("Cart_LOD0", (-9.6, 6.2, 0), 160); put("Dune_LOD0", (11.6, 7.6, 0), 30); put("Ruins_LOD0", (11.0, 2.0, 0), -50); put("Chest_LOD0", (3.6, -5.6, 0), 20)
    put("Agave_LOD0", (-3.2, 1.0, 0)); put("Agave_LOD0", (7.6, -5.6, 0), 40); put("Oven_LOD0", (-9.4, -5.0, 0), 30); put("TileFountain_LOD0", (3.4, 3.0, 0)); put("Banner_LOD0", (0, -8.2, 0))
    return (3.0, -24.0, 13.0), (-1.0, 0.6, 1.0), 30


K.setup("DesertIsle", SW, TILES, seed=90)
paint_atlas()
K.build(MODELS)
K.preview(scene, __file__)
