# ============================================================================
#  ІнфоКвест · набір Rooms — оболонки чотирьох кімнат школи (підлога, стіни, стеля)
#  24 моделі без рівнів деталізації — вони й так по 20–260 трикутників (SM_Rooms_<Кімната>_<Частина>):
#    кімнати: Hall 52 × 10 × 4,6 м · Class 18 × 18 × 4,6 м · Gym 24 × 16 × 7 м · Server 14 × 10 × 4,6 м
#    частини: Floor, Wall_N, Wall_S, Wall_E, Wall_W, Ceiling
#  Blender 4.5 LTS:  blender -b --factory-startup -P assets/src/rooms_props.py [-- --preview]
#  Один матеріал MAT_Rooms_Atlas, атлас 1024 px: T_Rooms_BC, T_Rooms_E (світяться лампи на стелі й смуги серверної).
#  УСІ шість частин кімнати мають спільну опорну точку — центр підлоги: гра ставить їх в одну точку.
#  Грані односторонні й дивляться всередину; стіни окремо, щоб гра могла ховати ближню до камери.
#  Поверхні зібрані з клітинок 2 × 2 м, кожна показує тайл цілком — малюнок не розтягується.
#  Дверних і віконних прорізів немає: двері й вікна з набору Hall ставляться поверх стіни.
#  Меблі — у наборах Classroom, Hall, Gym, Server. Спільний каркас — assets/src/iqkit.py, має лежати поруч.
# ============================================================================
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iqkit as K
from iqkit import noise, canvas, put, grid, rect, circ, line, shade, c3

SW = {"WHITE": (0.96, 0.96, 0.94)}
ROOMS = {"Hall": (52, 10, 4.6), "Class": (18, 18, 4.6), "Gym": (24, 16, 7.0), "Server": (14, 10, 4.6)}
TILES = {"FLOOR_Hall": (0, 64, 128, 128), "FLOOR_Class": (128, 64, 128, 128), "FLOOR_Gym": (256, 64, 128, 128), "FLOOR_Server": (384, 64, 128, 128),
         "CEIL": (512, 64, 128, 128), "CEIL_LAMP": (640, 64, 128, 128), "CEIL_Server": (768, 64, 128, 128), "CEIL_Server_LAMP": (896, 64, 128, 128),
         "WALL_Hall": (0, 192, 128, 256), "WALL_Class": (128, 192, 128, 256), "WALL_Gym": (256, 192, 128, 256), "WALL_Server": (384, 192, 128, 256)}
CELL = 2.0


def paint_atlas():
    R = K.R
    T = canvas("FLOOR_Hall", (0.80, 0.86, 0.94), 0.04)           # коридор: лінолеум «у клітинку» 1 × 1 м
    Y, X = grid(T)
    T[((X // 64) + (Y // 64)) % 2 == 0] = c3((0.56, 0.70, 0.90))
    T[(X % 64 < 1) | (Y % 64 < 1)] *= 0.9
    put("FLOOR_Hall", T * (0.97 + 0.05 * noise(128, 128, 8)))

    T = canvas("FLOOR_Class", (0.90, 0.70, 0.44), 0.10, 4)       # клас: паркет дошками
    for r_ in range(8):
        T[r_ * 16:r_ * 16 + 1] *= 0.72
        off = (r_ % 2) * 32
        for x in range(off, 128 + off, 64):
            T[r_ * 16:r_ * 16 + 16, x % 128:(x % 128) + 1] *= 0.72
        T[r_ * 16 + 1:r_ * 16 + 16] *= float(R.uniform(0.92, 1.06))
    put("FLOOR_Class", T)

    T = canvas("FLOOR_Gym", (0.96, 0.80, 0.52), 0.06, 4)         # спортзал: світлий паркет вузькими дошками
    for r_ in range(16):
        T[r_ * 8:r_ * 8 + 1] *= 0.84
        T[r_ * 8 + 1:r_ * 8 + 8] *= float(R.uniform(0.95, 1.04))
    put("FLOOR_Gym", T)

    T = canvas("FLOOR_Server", (0.20, 0.23, 0.30), 0.05)         # серверна: темні плити фальшпідлоги 1 × 1 м
    Y, X = grid(T)
    T[(X % 64 < 2) | (Y % 64 < 2)] *= 0.6
    T[(X % 64 == 2) | (Y % 64 == 2)] *= 1.25
    put("FLOOR_Server", T)

    for name, base, lamp, lamp_col in (("CEIL", (0.95, 0.95, 0.93), False, None), ("CEIL_LAMP", (0.95, 0.95, 0.93), True, (1.0, 0.98, 0.86)),
                                       ("CEIL_Server", (0.26, 0.29, 0.37), False, None), ("CEIL_Server_LAMP", (0.26, 0.29, 0.37), True, (0.45, 0.92, 1.0))):
        T = canvas(name, base, 0.03)                             # стеля: панелі 1 × 1 м, у частині — лампа
        G = np.zeros_like(T)
        Y, X = grid(T)
        T[(X % 64 < 2) | (Y % 64 < 2)] *= 0.86
        if lamp:
            for U in (T, G):
                rect(U, 20, 44, 108, 84, lamp_col)
            rect(T, 16, 40, 108, 44, c3(base) * 0.7); rect(T, 16, 84, 112, 88, c3(base) * 0.7); rect(T, 16, 40, 20, 88, c3(base) * 0.7); rect(T, 108, 40, 112, 88, c3(base) * 0.7)
        put(name, T, glow_img=G if lamp else None)

    def wall(name, top, low, trim, base, h_low, planks=False, glow=None):
        """Стіна: верх, панель знизу заввишки h_low (частка висоти), кант і плінтус. Малюнок замкнений по горизонталі."""
        T = canvas(name, top, 0.03, 16)
        G = np.zeros_like(T)
        y0 = int(256 * (1 - h_low))
        T[y0:] = c3(low) * (0.97 + 0.05 * noise(256 - y0, 128, 8))
        if planks:
            T[y0:, (np.arange(128) % 32) < 2] *= 0.78
        rect(T, 0, y0 - 6, 128, y0, trim); rect(T, 0, 244, 128, 256, base); rect(T, 0, 0, 128, 8, trim)
        T[8:y0 - 6] *= np.linspace(1.04, 0.96, y0 - 14, dtype=np.float32)[:, None, None]
        if glow:
            for U in (T, G):
                rect(U, 0, y0 - 6, 128, y0, glow); rect(U, 0, 0, 128, 6, glow)
            T[:, :2] *= 0.6; T[:, 63:65] *= 0.6
        put(name, T, glow_img=G if glow else None)

    wall("WALL_Hall", (0.97, 0.93, 0.80), (0.24, 0.66, 0.70), (1.0, 0.80, 0.08), (0.30, 0.32, 0.40), 0.26)
    wall("WALL_Class", (0.86, 0.95, 0.86), (0.93, 0.76, 0.50), (0.62, 0.42, 0.25), (0.62, 0.42, 0.25), 0.24, planks=True)
    wall("WALL_Gym", (0.80, 0.90, 0.99), (0.93, 0.76, 0.50), (0.94, 0.18, 0.14), (0.62, 0.42, 0.25), 0.30, planks=True)
    wall("WALL_Server", (0.30, 0.34, 0.44), (0.22, 0.25, 0.33), (0.3, 0.9, 1.0), (0.14, 0.15, 0.20), 0.28, glow=(0.3, 0.9, 1.0))


# ----------------------------- МОДЕЛІ ---------------------------------------
def cells(origin, du, dv, nu, nv, tile_fn):
    """Сітка клітинок: кожна — окремий чотирикутник із повним тайлом. Нормаль = du × dv."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    o, du, dv = Vector(origin), Vector(du), Vector(dv)
    for i in range(nu):
        for j in range(nv):
            x, y, w, h = TILES[tile_fn(i, j)]
            vs = [bm.verts.new(o + du * (i + a) + dv * (j + b)) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
            f = bm.faces.new(vs)
            for l, (a, b) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
                l[uv].uv = ((x + 0.5 + (w - 1) * a) / K.TEX, 1 - (y + 0.5 + (h - 1) * (1 - b)) / K.TEX)
    K.emit(bm, "WHITE", mapped=True)


def build(room, part):
    def f():
        W, D, H = ROOMS[room]
        nx, ny, wt = int(W / CELL), int(D / CELL), lambda i, j: "WALL_" + room
        srv = room == "Server"
        if part == "Floor":
            cells((-W / 2, -D / 2, 0), (CELL, 0, 0), (0, CELL, 0), nx, ny, lambda i, j: "FLOOR_" + room)
        elif part == "Ceiling":                                 # лампа в кожній третій клітинці через ряд
            cells((-W / 2, D / 2, H), (CELL, 0, 0), (0, -CELL, 0), nx, ny,
                  lambda i, j: ("CEIL_Server" if srv else "CEIL") + ("_LAMP" if i % 3 == 1 and j % 2 == 1 else ""))
        elif part == "Wall_N":
            cells((-W / 2, D / 2, 0), (CELL, 0, 0), (0, 0, H), nx, 1, wt)
        elif part == "Wall_S":
            cells((W / 2, -D / 2, 0), (-CELL, 0, 0), (0, 0, H), nx, 1, wt)
        elif part == "Wall_E":
            cells((W / 2, D / 2, 0), (0, -CELL, 0), (0, 0, H), ny, 1, wt)
        else:
            cells((-W / 2, -D / 2, 0), (0, CELL, 0), (0, 0, H), ny, 1, wt)
    return f


PARTS = ("Floor", "Wall_N", "Wall_S", "Wall_E", "Wall_W", "Ceiling")
MODELS = [("%s_%s" % (r_, p), build(r_, p), 1) for r_ in ROOMS for p in PARTS]


def scene(put, slab, flat):                                     # сценка: чотири кімнати «в розрізі» — без ближньої стіни й стелі
    slab("PV_Base", (74, 66, 0.1), (0, 6, -0.2), flat("PV_BaseMat", (0.60, 0.66, 0.76)))
    for room, (x, y) in (("Hall", (0, 28)), ("Class", (-16, 6)), ("Gym", (9, 5)), ("Server", (-14, -13))):
        for p in ("Floor", "Wall_N", "Wall_E", "Wall_W"):
            put("%s_%s" % (room, p), (x, y, 0))
    return (6.0, -62.0, 46.0), (0.0, 6.0, 0.0), 40


K.setup("Rooms", SW, TILES, seed=87)
paint_atlas()
K.build(MODELS)
K.preview(scene, __file__, lods=False)
