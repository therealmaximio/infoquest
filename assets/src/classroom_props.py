# ============================================================================
#  ІнфоКвест · набір Classroom — клас інформатики (школа всередині)
#  15 моделей у «пухкому» мультяшному стилі, кожна у трьох рівнях деталізації (SM_Classroom_<Імʼя>_LOD0/1/2):
#    Desk, Chair, TeacherDesk, Board (+ Board_Screen), Chalkboard, Cabinet, Bookshelf,
#    PC, Plant, Globe, Clock, Lockers, Bin, Poster_A, Poster_B
#  Blender 4.5 LTS:  blender -b --factory-startup -P assets/src/classroom_props.py [-- --preview]
#  Один матеріал MAT_Classroom_Atlas, атлас 1024 px: T_Classroom_BC (колір), T_Classroom_E (світіння:
#  екран дошки, монітор, індикатор системного блока). Смуги підфарбовування немає.
#  Осі: Z вгору, «лице» (бік користувача: дверцята, екран, сидіння) дивиться на −Y.
#  Опорна точка — центр основи, Z = 0. Настінні речі (Board, Chalkboard, Clock, Poster):
#  задня площина на Y = 0, низ на Z = 0 — гра сама піднімає їх на стіну.
#  PC стоїть на стільниці: Z = 0 — поверхня парти.
#  --preview: рендер рядів LOD і сценки класу в assets/library/classroom/.
#  Спільний каркас (атлас, частини, LOD, превʼю) — assets/src/iqkit.py, має лежати поруч.
# ============================================================================
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iqkit as K
from iqkit import noise, canvas, put, grid, rect, circ, line, c3, box, cyl, sphere, plane, RX, RY, RZ, T3

SW = {"WOOD": (0.93, 0.76, 0.50), "WOOD_D": (0.62, 0.42, 0.25), "WHITE": (0.95, 0.95, 0.93), "GREY": (0.68, 0.70, 0.74),
      "DARK": (0.24, 0.26, 0.32), "RED": (0.94, 0.18, 0.14), "YELLOW": (1.0, 0.80, 0.08), "BLUE": (0.10, 0.46, 0.95),
      "GREEN": (0.20, 0.70, 0.22), "LEAF": (0.46, 0.86, 0.26), "TERRA": (0.86, 0.48, 0.30), "TEAL": (0.17, 0.70, 0.69),
      "METAL": (0.80, 0.83, 0.87), "BLACK": (0.12, 0.13, 0.16), "CREAM": (0.96, 0.90, 0.76), "SOIL": (0.36, 0.25, 0.18)}
TILES = {"WOODTOP": (0, 64, 256, 128), "BOOKS": (256, 64, 256, 128), "LOCKER_B": (512, 64, 128, 128),
         "LOCKER_Y": (640, 64, 128, 128), "CABDOOR": (768, 64, 128, 128), "CLOCK": (896, 64, 128, 128),
         "SCREEN": (0, 192, 512, 256), "CHALK": (512, 192, 512, 256),
         "MONITOR": (0, 448, 192, 128), "GLOBE": (192, 448, 256, 128), "DRAWER": (448, 448, 128, 128),
         "PCFRONT": (576, 448, 64, 128), "KEYBOARD": (640, 448, 128, 64),
         "POSTER_A": (0, 576, 128, 192), "POSTER_B": (128, 576, 128, 192)}



def paint_atlas():
    R = K.R
    T = canvas("WOODTOP", SW["WOOD"], 0.10, 4) * (0.94 + 0.10 * noise(128, 256, 2))   # стільниця: дошки й волокна
    T[(np.arange(128) % 32) < 2] *= 0.80
    T[:3] *= 1.10; T[-3:] *= 0.86
    put("WOODTOP", T)

    T = canvas("BOOKS", (0.25, 0.18, 0.14))                      # корінці книжок
    x, pal = 2, [SW["RED"], SW["YELLOW"], SW["BLUE"], SW["GREEN"], SW["TEAL"], (0.97, 0.48, 0.12), (0.62, 0.36, 0.80), SW["CREAM"]]
    while x < 250:
        w, top = int(R.integers(10, 22)), int(R.integers(6, 34))
        w = min(w, 254 - x)
        col = c3(pal[int(R.integers(len(pal)))]) * float(R.uniform(0.9, 1.05))
        T[top:124, x:x + w] = col * np.linspace(1.12, 0.84, w, dtype=np.float32)[None, :, None]
        T[top + 14:top + 20, x + 1:x + w - 1] = c3((0.97, 0.95, 0.88))
        T[104:108, x + 1:x + w - 1] = col * 0.6
        x += w + 1
    T[124:] = c3(SW["WOOD_D"])
    put("BOOKS", T)

    for name, col in (("LOCKER_B", SW["BLUE"]), ("LOCKER_Y", SW["YELLOW"])):     # дверцята шафки (тайл розтягується по висоті)
        T = canvas(name, col) * np.linspace(1.08, 0.86, 128, dtype=np.float32)[:, None, None]
        T[:2] *= 0.7; T[-2:] *= 0.7; T[:, :5] *= 0.72; T[:, -5:] *= 0.72
        for y in (10, 14, 18):
            rect(T, 30, y, 98, y + 2, c3(col) * 0.45)
        rect(T, 40, 28, 88, 33, SW["WHITE"])
        rect(T, 96, 60, 112, 66, SW["METAL"])
        rect(T, 96, 65, 112, 66, c3(SW["METAL"]) * 0.6)
        put(name, T)

    T = canvas("CABDOOR", SW["CREAM"]) * np.linspace(1.06, 0.88, 128, dtype=np.float32)[:, None, None]   # дверцята шафи
    T[:2] *= 0.75; T[-2:] *= 0.75; T[:, :4] *= 0.78; T[:, -4:] *= 0.78
    for x0, y0, x1, y1 in ((16, 8, 112, 9), (16, 60, 112, 61), (16, 68, 112, 69), (16, 119, 112, 120)):
        rect(T, x0, y0, x1, y1, c3(SW["CREAM"]) * 0.70)
    for x0 in (16, 110):
        T[8:61, x0:x0 + 2] *= 0.72; T[68:120, x0:x0 + 2] *= 0.72
    rect(T, 100, 62, 118, 67, SW["WOOD_D"])
    put("CABDOOR", T)

    T = canvas("CLOCK", SW["WHITE"], 0.03)                      # циферблат: 10:10
    for i in range(12):
        a = i * math.pi / 6
        line(T, 64 + 46 * math.sin(a), 64 - 46 * math.cos(a), 64 + 54 * math.sin(a), 64 - 54 * math.cos(a), 3.2 if i % 3 == 0 else 1.6, SW["DARK"])
    line(T, 64, 64, 64 - 26, 64 - 16, 3.4, SW["DARK"])
    line(T, 64, 64, 64 + 36, 64 - 22, 2.4, SW["DARK"])
    circ(T, 64, 64, 6, SW["RED"])
    put("CLOCK", T)

    T = canvas("SCREEN", (0.93, 0.97, 1.0), 0.02)               # інтерактивна дошка: блок-схема без тексту
    rect(T, 0, 0, 512, 26, SW["BLUE"])
    for i, col in enumerate((SW["RED"], SW["YELLOW"], SW["GREEN"])):
        circ(T, 16 + i * 22, 13, 6, col)
    boxes = [(60, 60, SW["TEAL"]), (220, 60, SW["YELLOW"]), (380, 60, SW["RED"]), (220, 160, SW["GREEN"])]
    for (x, y, col) in boxes:
        rect(T, x + 4, y + 4, x + 104, y + 54, (0.70, 0.76, 0.84))
        rect(T, x, y, x + 100, y + 50, col)
        rect(T, x + 12, y + 14, x + 70, y + 20, SW["WHITE"]); rect(T, x + 12, y + 28, x + 50, y + 34, SW["WHITE"])
    for x0, y0, x1, y1 in ((160, 85, 220, 85), (320, 85, 380, 85), (270, 110, 270, 160)):
        line(T, x0, y0, x1, y1, 2.5, SW["DARK"])
    for i in range(5):
        rect(T, 40, 150 + i * 16, 40 + (120, 90, 140, 70, 110)[i], 158 + i * 16, (0.72, 0.78, 0.86))
    for i, col in enumerate((SW["BLUE"], SW["TEAL"], SW["YELLOW"], SW["RED"])):
        rect(T, 370 + i * 30, 230 - (40, 62, 30, 52)[i], 390 + i * 30, 230, col)
    put("SCREEN", T, 0.75)

    T = canvas("CHALK", (0.17, 0.42, 0.32), 0.16, 24) * (0.92 + 0.14 * noise(256, 512, 6))   # крейдяна дошка
    chalk = c3((0.90, 0.95, 0.90))
    C = T.copy()
    for i in range(5):
        line(C, 40, 50 + i * 22, 180, 50 + i * 22, 1.3, chalk); line(C, 40 + i * 35, 50, 40 + i * 35, 138, 1.3, chalk)
    for (x0, y0, x1, y1) in ((250, 150, 330, 150), (330, 150, 290, 80), (290, 80, 250, 150)):
        line(C, x0, y0, x1, y1, 1.8, chalk)
    Y, X = grid(C)
    C[np.abs(np.hypot(X - 420, Y - 90) - 34) < 1.8] = chalk
    for i in range(8):
        a = i * math.pi / 4
        line(C, 420 + 42 * math.cos(a), 90 + 42 * math.sin(a), 420 + 54 * math.cos(a), 90 + 54 * math.sin(a), 1.5, chalk)
    for i in range(12):                                          # ряд «0 1 0 1» рисками й кільцями
        if i % 3 == 1:
            line(C, 60 + i * 34, 185, 60 + i * 34, 215, 1.8, c3((0.98, 0.90, 0.55)))
        else:
            C[np.abs(np.hypot((X - 60 - i * 34) / 0.7, Y - 200) - 14) < 2.0] = c3((0.98, 0.90, 0.55))
    put("CHALK", T * 0.25 + C * 0.75)

    T = canvas("MONITOR", (0.16, 0.44, 0.86), 0.02) * np.linspace(1.15, 0.85, 128, dtype=np.float32)[:, None, None]   # робочий стіл
    rect(T, 0, 116, 192, 128, (0.10, 0.16, 0.30)); rect(T, 4, 119, 14, 125, SW["TEAL"])
    rect(T, 26, 16, 150, 100, (0.96, 0.97, 0.99)); rect(T, 26, 16, 150, 28, SW["DARK"])
    for i, col in enumerate((SW["RED"], SW["YELLOW"], SW["GREEN"])):
        circ(T, 134 - i * 10, 22, 3, col)
    for i, (w, col) in enumerate(((60, SW["BLUE"]), (90, SW["TEAL"]), (40, SW["RED"]), (76, SW["GREEN"]), (54, (0.62, 0.36, 0.80)))):
        rect(T, 36 + (i % 2) * 10, 38 + i * 12, 36 + (i % 2) * 10 + w, 44 + i * 12, col)
    rect(T, 160, 20, 180, 40, SW["YELLOW"]); rect(T, 160, 50, 180, 70, SW["WHITE"])
    put("MONITOR", T, 0.85)

    T = canvas("GLOBE", (0.18, 0.52, 0.90), 0.05)              # глобус: океан, материки, полюси
    land = (noise(128, 256, 28) * 0.65 + noise(128, 256, 9) * 0.35)[..., 0]
    T[land > 0.56] = c3((0.36, 0.74, 0.30)); T[land > 0.66] = c3((0.80, 0.74, 0.40))
    T[:9] = c3((0.96, 0.97, 1.0)); T[-9:] = c3((0.96, 0.97, 1.0))
    T *= np.linspace(1.10, 0.84, 128, dtype=np.float32)[:, None, None]
    put("GLOBE", T)

    T = canvas("DRAWER", SW["WOOD_D"], 0.10, 4)                 # тумба стола вчителя: три шухляди
    for i in range(3):
        y = 4 + i * 41
        T[y:y + 2, 6:122] *= 1.25; T[y + 36:y + 38, 6:122] *= 0.6; T[y:y + 38, 4:6] *= 0.6; T[y:y + 38, 122:124] *= 0.6
        rect(T, 46, y + 15, 82, y + 20, SW["CREAM"]); rect(T, 46, y + 20, 82, y + 22, c3(SW["WOOD_D"]) * 0.5)
    put("DRAWER", T)

    T = canvas("PCFRONT", SW["DARK"], 0.04)                     # перед системного блока
    Tg = np.zeros_like(T)
    rect(T, 8, 10, 56, 20, SW["BLACK"]); rect(T, 8, 26, 56, 36, SW["BLACK"]); rect(T, 40, 29, 52, 33, SW["GREY"])
    for i in range(6):
        rect(T, 10, 80 + i * 7, 54, 83 + i * 7, SW["BLACK"])
    circ(T, 32, 56, 8, SW["GREY"]); circ(T, 32, 56, 5, (0.30, 0.95, 1.0)); circ(Tg, 32, 56, 5, (0.30, 0.95, 1.0))
    put("PCFRONT", T, glow_img=Tg)

    T = canvas("KEYBOARD", SW["DARK"], 0.03)                    # клавіатура згори
    for r_ in range(5):
        for c_ in range(14):
            if r_ == 4 and 3 < c_ < 10:
                continue
            rect(T, 5 + c_ * 8.5, 5 + r_ * 11, 11.5 + c_ * 8.5, 13 + r_ * 11, (0.86, 0.88, 0.92))
    rect(T, 39, 49, 90, 57, (0.86, 0.88, 0.92))
    put("KEYBOARD", T)

    T = canvas("POSTER_A", (0.99, 0.80, 0.22), 0.04)           # плакат: робот
    rect(T, 0, 0, 128, 6, SW["WHITE"]); rect(T, 0, 186, 128, 192, SW["WHITE"]); T[:, :5] = c3(SW["WHITE"]); T[:, -5:] = c3(SW["WHITE"])
    rect(T, 60, 34, 68, 52, SW["DARK"]); circ(T, 64, 32, 7, SW["RED"])
    rect(T, 26, 52, 102, 118, SW["BLUE"]); rect(T, 36, 62, 92, 106, (0.10, 0.14, 0.24))
    circ(T, 52, 80, 8, (0.30, 0.95, 1.0)); circ(T, 76, 80, 8, (0.30, 0.95, 1.0)); rect(T, 52, 94, 76, 98, (0.30, 0.95, 1.0))
    rect(T, 40, 124, 88, 166, SW["BLUE"]); circ(T, 64, 144, 9, SW["YELLOW"])
    rect(T, 22, 126, 36, 156, SW["BLUE"]); rect(T, 92, 126, 106, 156, SW["BLUE"])
    put("POSTER_A", T)

    T = canvas("POSTER_B", (0.16, 0.60, 0.72), 0.04)           # плакат: фігури (алгоритм «якщо — то»)
    rect(T, 0, 0, 128, 6, SW["WHITE"]); rect(T, 0, 186, 128, 192, SW["WHITE"]); T[:, :5] = c3(SW["WHITE"]); T[:, -5:] = c3(SW["WHITE"])
    rect(T, 40, 20, 88, 44, SW["YELLOW"])
    Y, X = grid(T)
    T[(np.abs(X - 64) / 30 + np.abs(Y - 82) / 22) < 1] = c3(SW["WHITE"])
    rect(T, 14, 130, 54, 154, SW["GREEN"]); rect(T, 74, 130, 114, 154, SW["RED"])
    for x0, y0, x1, y1 in ((64, 44, 64, 60), (34, 82, 34, 130), (94, 82, 94, 130), (64, 154, 64, 170)):
        line(T, x0, y0, x1, y1, 2.0, SW["DARK"])
    circ(T, 64, 174, 8, SW["DARK"])
    put("POSTER_B", T)


# ----------------------------- МОДЕЛІ ---------------------------------------
#  Стиль: «пухкий» мультяшний лоу-полі, як у наборі Yard — товсті ніжки, великі скоси, кулі-ручки.
def build_desk():                                               # учнівська парта 1,3 × 0,7 × 0,76
    box((1.3, 0.7, 0.1), (0, 0, 0.71), "WOOD", 0.04, "WOODTOP", (0, 0, 1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            box((0.11, 0.11, 0.68), (sx * 0.54, sy * 0.25, 0.34), "BLUE", 0.035)
            if K.LOD < 2:
                sphere(0.085, (sx * 0.54, sy * 0.25, 0.053), "YELLOW", (1, 1, 0.6), seg=((8, 4), (6, 3), (5, 3)))
    box((1.0, 0.07, 0.3), (0, 0.25, 0.5), "BLUE", 0.03)
    if K.LOD < 2:
        box((1.0, 0.46, 0.05), (0, 0, 0.56), "GREY", 0.02)


def build_chair():                                              # стілець 0,5 × 0,5 × 0,9; спинка на +Y
    box((0.48, 0.46, 0.09), (0, 0, 0.45), "YELLOW", 0.04)
    box((0.48, 0.09, 0.36), (0, 0.21, 0.74), "YELLOW", 0.045, rot=RX(-8))
    for sx in (-1, 1):
        box((0.075, 0.075, 0.42), (sx * 0.18, -0.16, 0.21), "BLUE", 0.025)
        box((0.075, 0.075, 0.62), (sx * 0.18, 0.2, 0.31), "BLUE", 0.025)
        if K.LOD < 2:
            box((0.06, 0.36, 0.06), (sx * 0.18, 0.02, 0.2), "BLUE", 0.02)


def build_teacher_desk():                                       # стіл учителя 1,7 × 0,8 × 0,78; шухляди на −Y
    box((1.7, 0.8, 0.1), (0, 0, 0.73), "WOOD", 0.04, "WOODTOP", (0, 0, 1))
    box((0.5, 0.7, 0.68), (-0.54, 0, 0.34), "WOOD_D", 0.04, "DRAWER")
    box((0.12, 0.7, 0.68), (0.72, 0, 0.34), "WOOD_D", 0.04)
    box((1.0, 0.07, 0.46), (0.2, 0.3, 0.45), "WOOD_D", 0.03)
    if K.LOD < 2:
        for i in range(3):
            sphere(0.045, (-0.54, -0.36, 0.56 - i * 0.22), "YELLOW", seg=((8, 4), (6, 3), (5, 3)))


def build_board():                                              # рама інтерактивної дошки 3,0 × 1,7; екран — окрема модель
    box((3.0, 0.14, 1.7), (0, -0.07, 0.87), "BLUE", 0.06)
    box((2.76, 0.02, 1.46), (0, -0.145, 0.87), "BLACK", 0)
    box((1.5, 0.18, 0.08), (0, -0.2, 0.05), "YELLOW", 0.03)
    if K.LOD == 0:
        for i, k in enumerate(("RED", "BLUE", "GREEN")):
            cyl(0.022, 0.022, 0.16, (-0.3 + i * 0.24, -0.22, 0.11), k, RY(90), sides=(8, 6, 4))


def build_board_screen():                                       # площина екрана: гра може замінити малюнок своїм
    plane(2.74, 1.44, T3(0, -0.158, 0.87), "WHITE", "SCREEN")


def build_chalkboard():                                         # крейдяна дошка 3,0 × 1,4
    box((3.0, 0.12, 1.4), (0, -0.06, 0.74), "WOOD_D", 0.05)
    box((2.78, 0.02, 1.18), (0, -0.125, 0.74), "GREEN", 0, "CHALK")
    box((2.6, 0.16, 0.07), (0, -0.18, 0.05), "WOOD", 0.025)
    if K.LOD == 0:
        box((0.18, 0.08, 0.06), (0.9, -0.2, 0.115), "GREY", 0.02)
        for x in (-0.75, -0.6):
            cyl(0.016, 0.016, 0.09, (x, -0.2, 0.1), "WHITE", RY(90), sides=(6, 6, 4))


def build_cabinet():                                            # шафа 1,1 × 0,55 × 2,05
    for sx in (-1, 1):
        for sy in (-1, 1):
            sphere(0.09, (sx * 0.4, sy * 0.17, 0.074), "WOOD_D", (1, 1, 0.8), seg=((8, 4), (6, 3), (5, 3)))
    box((1.05, 0.5, 1.8), (0, 0, 1.02), "CREAM", 0.06)
    for sx in (-1, 1):
        box((0.47, 0.03, 1.62), (sx * 0.245, -0.255, 1.02), "CREAM", 0.012, "CABDOOR")
        if K.LOD < 2:
            sphere(0.05, (sx * 0.07, -0.29, 1.0), "YELLOW", seg=((8, 4), (6, 3), (5, 3)))
    box((1.12, 0.56, 0.12), (0, 0, 1.97), "WOOD_D", 0.045)


def build_bookshelf():                                          # стелаж із книжками 1,3 × 0,4 × 1,95
    for sx in (-1, 1):
        box((0.09, 0.4, 1.9), (sx * 0.6, 0, 0.95), "WOOD", 0.03)
    box((1.16, 0.03, 1.86), (0, 0.18, 0.95), "WOOD_D", 0)
    for z in (0.04, 0.5, 0.96, 1.42, 1.88):
        box((1.2, 0.38, 0.08), (0, 0, z), "WOOD", 0.03)
    box((1.34, 0.44, 0.08), (0, 0, 1.92), "WOOD_D", 0.03)
    for i, z in enumerate((0.08, 0.54, 1.0, 1.46)):
        w = (1.1, 0.84, 1.1, 0.7)[i]
        box((w, 0.24, 0.3), (-0.55 + w / 2, 0.03, z + 0.15), "CREAM", 0, "BOOKS")
    if K.LOD < 2:
        sphere(0.12, (0.4, 0, 0.66), "TEAL", seg=((10, 6), (8, 4), (6, 4)))
        box((0.22, 0.2, 0.22), (0.4, 0, 1.57), "RED", 0.04)


def build_pc():                                                 # компʼютер учня: стоїть на стільниці (Z = 0)
    cyl(0.14, 0.12, 0.03, (0.12, 0.12, 0.015), "DARK", sides=(12, 8, 6))
    box((0.08, 0.06, 0.14), (0.12, 0.14, 0.09), "DARK", 0.02)
    box((0.58, 0.09, 0.38), (0.12, 0.12, 0.32), "BLACK", 0.035, "MONITOR")
    box((0.4, 0.16, 0.035), (0.12, -0.17, 0.0175), "DARK", 0.012, "KEYBOARD", (0, 0, 1))
    box((0.22, 0.42, 0.42), (-0.4, 0.06, 0.21), "DARK", 0.04, "PCFRONT")
    if K.LOD < 2:
        sphere(0.045, (0.42, -0.17, 0.027), "WHITE", (0.8, 1.3, 0.6), seg=((8, 4), (6, 4), (6, 4)))


def build_plant():                                              # рослина в горщику, висота ≈ 1,3
    sphere(0.3, (0, 0, 0.224), "TERRA", (1, 1, 0.74), seg=((12, 6), (8, 4), (6, 3)))
    cyl(0.25, 0.28, 0.1, (0, 0, 0.4), "TERRA", sides=(12, 8, 6))
    cyl(0.22, 0.22, 0.012, (0, 0, 0.452), "SOIL", sides=(12, 8, 6))
    cyl(0.045, 0.03, 0.5, (0, 0, 0.68), "WOOD_D", sides=(8, 6, 4))
    for i in range((7, 6, 5)[K.LOD]):
        a, tier = i * 137.5, i % 3
        tilt, z, ln = (64, 42, 16)[tier], (0.66, 0.86, 1.02)[tier], (0.30, 0.27, 0.24)[tier]
        M = RZ(a) @ T3(0, 0, z) @ RX(tilt) @ T3(0, 0, ln * 0.85)
        sphere(1.0, (0, 0, 0), ("LEAF", "GREEN")[i % 2], (0.16, 0.055, ln), M, seg=((8, 5), (6, 4), (4, 3)))


def build_globe():                                              # глобус, висота ≈ 0,62
    cyl(0.17, 0.14, 0.06, (0, 0, 0.03), "WOOD_D", sides=(12, 8, 6))
    cyl(0.03, 0.03, 0.12, (0, 0, 0.12), "YELLOW", sides=(8, 6, 4))
    sphere(0.21, (0, 0, 0.38), "BLUE", rot=RY(23), tile="GLOBE")
    if K.LOD < 2:
        sphere(0.04, (0.086, 0, 0.59), "YELLOW", seg=((8, 4), (6, 3), (5, 3)))


def build_clock():                                              # настінний годинник Ø 0,5
    cyl(0.25, 0.25, 0.1, (0, -0.05, 0.25), "RED", RX(90), sides=(20, 12, 8))
    cyl(0.2, 0.2, 0.11, (0, -0.055, 0.25), "WHITE", RX(90), "CLOCK", (0, -1, 0), sides=(20, 12, 8))
    if K.LOD < 2:
        sphere(0.05, (0, -0.05, 0.52), "YELLOW", seg=((8, 4), (6, 3), (5, 3)))


def build_lockers():                                            # секція з трьох шафок 1,3 × 0,5 × 1,95
    box((1.2, 0.42, 0.1), (0, 0, 0.05), "DARK", 0)
    box((1.26, 0.48, 1.76), (0, 0, 0.98), "GREY", 0.05)
    for i in range(3):
        box((0.375, 0.03, 1.62), (-0.39 + i * 0.39, -0.245, 0.98), ("BLUE", "YELLOW")[i % 2], 0.012, ("LOCKER_B", "LOCKER_Y")[i % 2])
    box((1.32, 0.54, 0.1), (0, 0, 1.9), "BLUE", 0.04)


def build_bin():                                                # урна-бочечка, висота 0,45
    sphere(0.2, (0, 0, 0.2), "TEAL", (1, 1, 1.0), seg=((12, 6), (8, 4), (6, 3)))
    cyl(0.2, 0.2, 0.08, (0, 0, 0.39), "YELLOW", sides=(12, 8, 6))
    cyl(0.15, 0.15, 0.01, (0, 0, 0.432), "BLACK", sides=(12, 8, 6))


def build_poster(tile):
    def f():                                                    # плакат 0,8 × 1,1 у рамці на стіну
        box((0.8, 0.06, 1.1), (0, -0.03, 0.55), "WOOD", 0.025)
        box((0.7, 0.02, 1.0), (0, -0.065, 0.55), "WHITE", 0, tile)
    return f


MODELS = [("Desk", build_desk, 3), ("Chair", build_chair, 3), ("TeacherDesk", build_teacher_desk, 3), ("Board", build_board, 3),
          ("Board_Screen", build_board_screen, 1), ("Chalkboard", build_chalkboard, 3), ("Cabinet", build_cabinet, 3),
          ("Bookshelf", build_bookshelf, 3), ("PC", build_pc, 3), ("Plant", build_plant, 3), ("Globe", build_globe, 3),
          ("Clock", build_clock, 3), ("Lockers", build_lockers, 3), ("Bin", build_bin, 3),
          ("Poster_A", build_poster("POSTER_A"), 3), ("Poster_B", build_poster("POSTER_B"), 3)]


def scene(put, slab, flat):                                     # сценка класу для превʼю
    wall = flat("PV_Wall", (0.90, 0.86, 0.74))
    slab("PV_RoomFloor", (10, 9, 0.1), (0, 0, -0.05), flat("PV_Lino", (0.62, 0.52, 0.40)))
    slab("PV_WallN", (10, 0.2, 3.4), (0, 4.6, 1.7), wall)
    slab("PV_WallW", (0.2, 9, 3.4), (-5.1, 0, 1.7), wall)
    put("Board_LOD0", (-0.6, 4.5, 0.9)); put("Board_Screen", (-0.6, 4.5, 0.9))
    put("Chalkboard_LOD0", (-3.6, 4.5, 0.95)); put("Clock_LOD0", (1.6, 4.5, 2.5))
    put("Poster_A_LOD0", (2.7, 4.5, 1.2)); put("Poster_B_LOD0", (3.7, 4.5, 1.2))
    put("TeacherDesk_LOD0", (2.6, 2.9, 0), 180); put("Chair_LOD0", (2.6, 3.7, 0)); put("Globe_LOD0", (3.15, 2.9, 0.78)); put("PC_LOD0", (2.2, 2.9, 0.78), 180)
    for r in range(2):
        for c in range(3):
            x, y = -2.6 + c * 2.0, 0.9 - r * 2.0
            put("Desk_LOD0", (x, y, 0)); put("PC_LOD0", (x, y, 0.76)); put("Chair_LOD0", (x, y - 0.65, 0), 180)
    put("Lockers_LOD0", (-4.75, 2.9, 0), 90); put("Cabinet_LOD0", (-4.75, 1.5, 0), 90); put("Bookshelf_LOD0", (-4.8, 0.2, 0), 90)
    put("Plant_LOD0", (4.3, 4.0, 0)); put("Bin_LOD0", (4.2, 2.2, 0))
    return (4.6, -7.6, 5.2), (-0.6, 1.6, 0.8), 32


K.setup("Classroom", SW, TILES, seed=77)
paint_atlas()
K.build(MODELS)
K.preview(scene, __file__)


