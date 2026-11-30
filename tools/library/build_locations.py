"""ІнфоКвест: готові локації з наборів бібліотеки моделей.
Запуск: blender -b --factory-startup -P tools/library/build_locations.py [-- локація ...]   (IQ_FAST=1 — чернетка в EEVEE)
Для кожної локації пише в assets/library/locations/:
  <локація>.json — розстановка в осях ГРИ (Y вгору): [{id, x, y, z, ry, s}], готова для iqaProp(id, x, y, z, ry, s);
  <локація>.jpg  — рендер (кімнати — «в розрізі»: без південної стіни й стелі);
і спільну таблицю трикутників locations.md.
Розстановки нижче задано в осях Blender (Z вгору, північ = +Y), кут rz — у градусах довкола Z; у файл іде ry = rz у радіанах.
Персонажі (Kids_*) у файлі — один запис із позначкою "character": гра збирає їх із шести частин на шарнірах Біта."""
import bpy, json, math, os, sys, runpy
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(ROOT, "assets", "src")
OUT = os.path.join(ROOT, "assets", "library", "locations")
sys.path.insert(0, SRC)
import iqkit as K

want = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sys.argv = sys.argv[:1]                                         # набори не мають рендерити власні превʼю
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
REG = {}                                                        # "SM_Набір_Імʼя[_LODk]" -> (обʼєкт, трикутники)
for s in ("rooms", "classroom", "hall", "gym", "server", "yard", "flora", "track", "bridges", "kids", "fest"):
    runpy.run_path(os.path.join(SRC, s + "_props.py"), run_name="__main__")
    REG.update(K.OBJ)
for o, _ in REG.values():
    o.hide_render = True
#  шарніри частин персонажа — ті самі, що PIV у assets/src/kids_props.py
KIDS = {"Head": (0, 0, 1.52), "Body": (0, 0, 0.4), "ArmL": (0.29, 0, 0.9), "ArmR": (-0.29, 0, 0.9), "LegL": (0.155, 0, 0.44), "LegR": (-0.155, 0, 0.44)}


def rot(x, y, rz):
    a = math.radians(rz)
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)


class Loc:
    """Розстановка: put(id, x, y, z=0, rz=0, s=1, show=True); show=False — не рендерити (ближня стіна, стеля)."""
    def __init__(self, title, cam, ground=None):
        self.title, self.cam, self.ground, self.items = title, cam, ground, []

    def put(self, mid, x, y, z=0.0, rz=0.0, s=1.0, show=True):
        self.items.append((mid, x, y, z, rz, s, show))
        return self

    def room(self, name):
        for p in ("Floor", "Wall_N", "Wall_E", "Wall_W"):
            self.put("Rooms_%s_%s" % (name, p), 0, 0)
        for p in ("Wall_S", "Ceiling"):
            self.put("Rooms_%s_%s" % (name, p), 0, 0, show=False)

    def row(self, mid, x0, y0, dx, dy, n, z=0.0, rz=0.0, s=1.0, show=True):
        for i in range(n):
            self.put(mid, x0 + dx * i, y0 + dy * i, z, rz, s, show)
        return self

    def door(self, x, y, rz, leaf="Hall_Door_Leaf", open_=0.0):
        self.put("Hall_Door_Frame", x, y, 0, rz)
        dx, dy = rot(-0.6, -0.05, rz)
        self.put(leaf, x + dx, y + dy, 0, rz - open_)


# ----------------------------- ЛОКАЦІЇ --------------------------------------
def loc_class():
    L = Loc("Клас інформатики", ((7.5, -19.0, 12.5), (0.0, 0.5, 0.6), 30))
    L.room("Class")
    L.put("Classroom_Board", -1.5, 8.98, 0.9).put("Classroom_Board_Screen", -1.5, 8.98, 0.9).put("Classroom_Chalkboard", -5.4, 8.98, 0.95)
    L.put("Classroom_Clock", 1.2, 8.98, 3.0).put("Hall_Bell", 3.0, 8.98, 3.1)
    for i, p in enumerate(("Classroom_Poster_A", "Classroom_Poster_B", "Classroom_Poster_A")):
        L.put(p, 8.98, 3.0 - i * 2.2, 1.4, -90)
    L.put("Hall_Window", -8.98, -4.0, 1.0, 90).put("Hall_Window", -8.98, -0.5, 1.0, 90)
    L.put("Classroom_Lockers", -8.72, 6.9, 0, 90).put("Classroom_Lockers", -8.72, 5.6, 0, 90)
    L.put("Classroom_Cabinet", -8.7, 4.2, 0, 90).put("Classroom_Bookshelf", -8.75, 2.9, 0, 90)
    for r in range(4):                                          # 4 ряди по 4 парти
        for c in range(4):
            x, y = -5.2 + c * 3.0, 3.6 - r * 2.5
            L.put("Classroom_Desk", x, y).put("Classroom_PC", x, y, 0.76).put("Classroom_Chair", x, y - 0.68, 0, 180)
    L.put("Classroom_TeacherDesk", 6.0, 6.6, 0, 180).put("Classroom_Chair", 6.0, 7.4).put("Classroom_PC", 5.6, 6.6, 0.78, 180).put("Classroom_Globe", 6.6, 6.6, 0.78)
    L.put("Classroom_Plant", 8.2, 8.2).put("Classroom_Plant", -8.2, 8.2).put("Classroom_Bin", 7.9, 5.0).put("Hall_CoatRack", 8.98, -5.0, 1.1, -90)
    L.door(8.86, -7.2, -90, open_=40)
    L.put("Kids_Teacher_W", 2.6, 7.2, 0, 10).put("Kids_Girl_A", -6.4, -5.6, 0, 200).put("Kids_Boy_B", 6.6, -3.0, 0, 150).put("Kids_Boy_A", -0.6, 6.0, 0, -20)
    return L


def loc_hall():
    L = Loc("Шкільний коридор", ((14.0, -30.0, 15.0), (0.0, 1.5, 0.8), 30))
    L.room("Hall")
    L.row("Hall_Runner", -22, -0.6, 4, 0, 12)
    for i in range(6):                                          # двері класів уздовж північної стіни; останні — на мапи
        x = -20 + i * 8
        L.door(x, 4.86, 0, "Hall_Door_Leaf_Map" if i == 5 else "Hall_Door_Leaf", open_=35 if i in (2, 5) else 0)
        L.put("Hall_Bell" if i % 3 == 0 else "Classroom_Clock", x, 4.98, 2.9)
    for i in range(5):                                          # простінки між дверима
        x = -16 + i * 8
        if i % 2 == 0:
            L.row("Classroom_Lockers", x - 1.3, 4.72, 1.3, 0, 3)
        else:
            L.put("Hall_StarsBoard" if i == 1 else "Classroom_Poster_B", x - 0.6 * (i != 1), 4.98, 1.2).put("Hall_Bench", x, 4.5)
            if i == 3:
                L.put("Classroom_Poster_A", x + 0.6, 4.98, 1.2)
        L.put("Hall_Extinguisher", x + 2.6, 4.98, 0.9) if i % 2 else L.put("Hall_PlantTub", x + 2.7, 4.4)
    L.put("Hall_TrophyCase", -24.0, 4.6).put("Hall_Cooler", 22.6, 4.6).put("Hall_CoatRack", 24.6, 4.98, 1.1)
    L.row("Hall_Window", -18, -4.98, 9, 0, 5, 1.0, 180, show=False)
    L.row("Hall_Bench", -13.5, -4.5, 9, 0, 4, 0, 180, show=False)
    L.put("Hall_Turnstile", -24.6, -1.6, 0, 90).put("Hall_Turnstile_Arms", -24.6, -1.34, 0.72, 90).put("Hall_Turnstile", -24.6, 1.0, 0, 90).put("Hall_Turnstile_Arms", -24.6, 1.26, 0.72, 90)
    for n, x, y, rz in (("Kids_Boy_A", -9.0, 0.6, 80), ("Kids_Girl_B", -7.8, 1.0, 100), ("Kids_Girl_A", 3.0, -1.4, -90), ("Kids_Boy_B", 12.0, 2.6, 200), ("Kids_Teacher_M", 17.5, 0.2, -100)):
        L.put(n, x, y, 0, rz)
    return L


def loc_gym():
    L = Loc("Спортзал", ((10.0, -24.0, 15.0), (0.0, 0.6, 1.2), 30))
    L.room("Gym")
    L.put("Gym_Backboard", 11.98, 0, 2.69, -90).put("Gym_Backboard", -11.98, 0, 2.69, 90)
    L.put("Gym_Scoreboard", 0, 7.98, 4.2).put("Gym_Scoreboard_Screen", 0, 7.98, 4.2)
    L.row("Gym_WallBars", -10.6, 7.98, 1.3, 0, 4).put("Gym_ClimbRope", -4.2, 6.4).put("Gym_ClimbRope", -2.8, 6.4)
    L.put("Gym_Mat", -3.5, 6.0).put("Gym_Mat", -8.6, 6.0).put("Gym_Mat", -8.6, 4.8)
    L.row("Gym_Bleachers", 4.2, 6.7, 4.0, 0, 2).put("Gym_Bench", -10.9, -3.0, 0, 90).put("Gym_Bench", 10.9, -4.5, 0, 90)
    L.put("Gym_VaultHorse", -6.5, 0.5, 0, 20).put("Gym_Mat", -6.3, -1.4, 0, 20).put("Gym_BallCart", 9.6, 5.0, 0, -20)
    L.put("Gym_MiniGoal", 7.6, -5.2, 0, -60).put("Gym_MiniGoal", -8.0, -5.0, 0, 60)
    L.row("Gym_Cone", -2.4, -2.6, 1.3, 0.35, 5).put("Gym_Hoop", 3.0, 1.0).put("Gym_Hoop", 3.8, 1.8, 0.02).put("Gym_Hoop", 2.2, 2.0, 0.02)
    L.put("Gym_Basketball", 8.4, 0.6).put("Gym_Basketball", -1.0, -5.6)
    L.put("Hall_Window", -5.0, 7.98, 4.4).put("Hall_Window", 5.0, 7.98, 4.4)
    L.door(11.86, -6.4, -90)
    for n, x, y, rz in (("Kids_Teacher_M", 0.6, 3.6, -10), ("Kids_Boy_A", 6.6, 0.4, -110), ("Kids_Girl_B", -3.2, -4.4, 160), ("Kids_Boy_B", 1.6, -5.6, 190), ("Kids_Girl_A", 4.4, 2.6, 200)):
        L.put(n, x, y, 0, rz)
    return L


def loc_server():
    L = Loc("Серверна (фінал)", ((7.5, -12.5, 9.0), (-0.4, 0.4, 0.9), 30))
    L.room("Server")
    L.put("Server_Console", 1.0, 4.98, 1.5).put("Server_Console_Screen", 1.0, 4.98, 1.5).put("Server_ControlDesk", 1.0, 3.5)
    for i in range(4):
        L.put("Server_Rack", -6.4, 3.4 - i * 1.15, 0, 90).put("Server_Rack", -3.9, 3.4 - i * 1.15, 0, -90)
    L.row("Server_CableTray", -5.15, 3.2, 0, -2.0, 4, 2.5, 90)
    L.row("Server_FloorTile", -1.0, 1.0, 2.0, 0, 3, 0.01).row("Server_FloorTile", -1.0, -1.0, 2.0, 0, 3, 0.01, 90)
    L.put("Server_AdminDesk", 4.9, 0.4, 0, -25).put("Server_Chair", 4.6, -0.5, 0, 150).put("Server_UPS", 6.4, 4.3).put("Server_UPS", 6.4, 3.3)
    L.put("Server_Vent", 5.2, 4.98, 3.4).put("Server_Vent", -4.6, 4.98, 3.4).put("Server_WarningLight", 2.4, 3.4, 1.05).put("Server_WarningLight", -0.4, 3.4, 1.05)
    L.put("Server_VirusCrystal_A", -0.6, -0.8).put("Server_VirusCrystal_B", 0.8, -1.6, 0, 40).put("Server_VirusCrystal_C", -1.8, -1.6, 0, 80)
    L.put("Server_VirusCrystal_B", -6.3, -3.9, 0, 200).put("Server_VirusCrystal_C", 1.6, -0.4, 0, 10).put("Server_VirusCrystal_A", 6.2, -3.6, 0, 120, 0.8)
    L.door(6.86, -1.8, -90, "Hall_Door_Leaf_Map")
    L.put("Kids_Boy_B", 2.6, -3.4, 0, 160).put("Kids_Girl_A", 3.8, -3.0, 0, 190)
    return L


def yard_base(L, fest=False):
    L.put("Yard_Gate", 0, 9).row("Yard_Fence", -4.0, 9, -3, 0, 5).row("Yard_Fence", 4.0, 9, 3, 0, 5)
    L.put("Yard_Flagpole", 3.4, 7.2).put("Yard_NoticeBoard", -4.0, 7.2).put("Yard_Bin", -2.3, 6.4).put("Yard_DrinkingFountain", 2.6, 5.6)
    L.put("Yard_Flowerbed", -4.2, 2.6).put("Yard_Flowerbed", 4.2, 2.6).put("Yard_FlowerBox", -2.2, -1.5, 0, 90).put("Yard_FlowerBox", 2.2, -1.5, 0, 90)
    L.put("Yard_BikeRack", -7.6, 7.4).put("Yard_Hopscotch", 0, -4.0, 0.03)
    L.put("Yard_Swing", -10.5, 1.5, 0, 10).put("Yard_Swing_Seat", *rot(-0.55, 0, 10), 2.4, 10).put("Yard_Swing_Seat", *rot(0.55, 0, 10), 2.4, 10)
    for it in L.items[-2:]:                                     # сидіння — відносно рами гойдалки
        L.items[L.items.index(it)] = (it[0], it[1] - 10.5, it[2] + 1.5) + it[3:]
    L.put("Yard_Seesaw", -9.0, -3.4, 0, -20).put("Yard_Seesaw_Plank", -9.0, -3.4, 0.64, -20).put("Yard_Sandbox", -5.2, -5.6, 0, 10).put("Yard_PullUpBar", -13.2, -3.0, 0, 25)
    L.row("Yard_RunningTrack", 7.0, -6.6, 4, 0, 3).put("Yard_SoccerGoal", 15.4, 1.6, 0, -90).put("Yard_Ball", 11.6, 0.8).put("Yard_TeamBench", 9.4, 5.6)
    for i, (n, x, y) in enumerate((("Oak", -13.5, 6.6), ("Birch", 13.2, 7.0), ("Chestnut", 6.6, 7.4), ("Birch", -15.0, 1.4), ("Oak", 15.6, -3.4), ("Chestnut", -15.4, -6.6))):
        L.put("Flora_%s_%s" % (n, "Autumn" if fest else "Summer"), x, y, 0, i * 50)
    L.row("Flora_Hedge", -13.0, -8.6, 2.0, 0, 5).put("Flora_Bush_A", 6.2, 4.4).put("Flora_Bush_B", -7.4, 4.8).put("Flora_Bush_B", 13.6, 3.6)
    for i in range(8):
        L.put(("Flora_Flowers_A", "Flora_Flowers_B", "Flora_TallGrass")[i % 3], -1.9 + (i % 2) * 3.8, 4.6 - (i // 2) * 0.9, 0, i * 40)
    L.put("Flora_Stump", 14.6, -6.6).put("Flora_Mushrooms", 15.4, -6.0)


def loc_yard():
    L = Loc("Шкільне подвірʼя", ((6.0, -24.0, 13.0), (0.0, 0.6, 0.8), 30), ground="grass+path")
    yard_base(L)
    for n, x, y, rz in (("Kids_Boy_A", 10.6, -0.2, -70), ("Kids_Girl_A", 0.3, -3.2, 180), ("Kids_Boy_B", -4.6, -4.6, 20), ("Kids_Girl_B", 1.2, 6.0, 170), ("Kids_Teacher_W", -1.0, 6.4, 190)):
        L.put(n, x, y, 0, rz)
    return L


def loc_yard_fest():
    L = Loc("Подвірʼя на 1 вересня", ((6.0, -24.0, 13.0), (0.0, 0.6, 0.8), 30), ground="grass+path")
    yard_base(L, fest=True)
    L.put("Fest_Stage", 9.6, 2.6, 0, -25).put("Fest_Bell", 8.6, 2.6, 0.45, -25).put("Fest_GradCap", 10.6, 2.2, 0.45, -25)
    L.put("Fest_BalloonArch", 0, 6.4).put("Fest_Banner", -8.0, 8.4).put("Fest_Bunting", 8.2, 8.4).put("Fest_Bunting", -2.0, -7.6).put("Fest_Bunting", 2.0, -7.6)
    for x, y in ((-2.6, 4.4), (2.6, 4.4), (-2.4, 0.4), (2.4, 0.4), (5.6, -0.2)):
        L.put("Fest_Balloons", x, y, 0, x * 40)
    L.put("Fest_Bouquet", -1.4, 6.9).put("Fest_Bouquet", 1.4, 6.9).put("Fest_ConfettiCannon", 6.4, -1.0, 0, 60).put("Fest_Sunflower", -6.2, 2.0).put("Fest_Sunflower", -6.9, 2.6, 0, 40)
    L.put("Fest_Pumpkin", 5.9, 3.0).put("Fest_Sheaf", 6.6, 3.6).put("Fest_Rushnyk", -6.4, -0.6, 0, 30).put("Fest_Wreath", -7.4, 0.4, 0, 30)
    for n, x, y, rz in (("Kids_Teacher_W", 7.0, 0.6, 150), ("Kids_Teacher_M", 5.2, 1.4, 200), ("Kids_Girl_A", 0.6, 2.0, 30), ("Kids_Boy_A", -0.8, 1.6, -10), ("Kids_Girl_B", 1.6, 0.4, 40), ("Kids_Boy_B", -1.4, 3.0, 10)):
        L.put(n, x, y, 0, rz)
    return L


def loc_track():
    L = Loc("Траса картингу: стартова пряма", ((12.0, -27.0, 14.0), (0.5, 0.6, 1.2), 30), ground="grass+road")
    L.row("Track_Curb", -22, 3.8, 4, 0, 12).row("Track_Curb", -22, -3.8, 4, 0, 12)
    L.put("Track_StartLights_Red", -4, 0, 0, 90).put("Track_InflatableArch", 8, 0, 0, 90)
    L.put("Track_Grandstand", -8, 8.0).put("Track_Grandstand", -1.4, 8.0).put("Track_PitGarage", 7.0, 8.4).put("Track_PitGarage", 12.6, 8.4)
    L.put("Track_Floodlight", -13.0, 6.6, 0, -20).put("Track_Floodlight", 17.0, 6.6, 0, 20)
    L.row("Track_Barrier", -14, -5.0, 2, 0, 5).row("Track_TireStack", 14.2, -5.2, 1.1, 0, 4).row("Track_TireStack", 14.8, -6.2, 1.1, 0, 3)
    L.put("Track_ArrowSign_R", 19.0, -5.6, 0, 10).put("Track_ArrowSign_L", -19.0, 5.4, 0, 190).put("Track_FlagPost", -5.0, -4.8).put("Track_FlagPost", -3.0, -4.8)
    L.put("Track_Pennants", -18.0, -5.4).put("Track_Pennants", 4.0, -5.4).put("Track_Pennants", 8.0, -5.4).put("Track_Trophy", 2.6, 5.2)
    for i, (n, x, y) in enumerate((("Oak", -19, 9.5), ("Birch", -14.6, 10.4), ("Chestnut", 18.6, 10.0), ("Oak", 22, 5.0), ("Birch", -22, -8.4), ("Chestnut", 10, -9.4), ("Oak", -8, -9.6), ("Birch", 20, -9.0))):
        L.put("Flora_%s_Summer" % n, x, y, 0, i * 45)
    L.row("Flora_Bush_A", -12.0, -8.0, 5.5, 0, 5).row("Flora_Hedge", 2.4, 5.4, 2.0, 0, 2)
    L.put("Kids_Boy_A", 1.6, 5.0, 0, 160).put("Kids_Girl_B", 3.6, 4.8, 0, 200).put("Kids_Teacher_M", -4.6, 5.0, 0, 180)
    return L


def loc_obby():
    L = Loc("Паркур: пʼять островів", ((13.0, -26.0, 17.0), (0.0, 1.0, 0.4), 30), ground="sea")
    for i, t in enumerate(("School", "Nordic", "Japanese", "Desert", "Ancient")):   # ланцюжок: платформа — місток — платформа — …
        y = 9.0 - i * 4.6
        for k in range(3):
            L.put("Bridges_Platform_" + t, -7.0 + k * 7.0, y)
        L.put("Bridges_Bridge_" + t, -3.5, y).put("Bridges_Bridge_" + t, 3.5, y)
    L.put("Flora_Bush_A", -7.0, 9.0, 0.6).put("Flora_Flowers_A", 7.4, 9.4, 0.6).put("Flora_Birch_Summer", 7.0, 9.0, 0.6, 30, 0.6)
    L.put("Flora_Birch_Winter", -7.0, 4.4, 0.6, 0, 0.6).put("Flora_Oak_Autumn", 7.0, -0.2, 0.6, 0, 0.5).put("Flora_Flowers_B", -7.4, -0.4, 0.6)
    L.put("Fest_Sheaf", -7.0, -4.8, 0.6).put("Fest_Pumpkin", 7.2, -4.6, 0.6).put("Fest_Pysanka_A", 0.6, -9.2, 0.6).put("Fest_Sunflower", -7.2, -9.2, 0.6)
    L.put("Kids_Girl_A", 0.0, 9.0, 0.6, 180).put("Kids_Boy_B", -3.5, -0.2, 0.86, 90).put("Kids_Boy_A", 7.0, -9.4, 0.6, 200)
    return L


LOCS = {"class": loc_class, "hall": loc_hall, "gym": loc_gym, "server": loc_server, "yard": loc_yard, "yard_fest": loc_yard_fest,
        "track": loc_track, "obby": loc_obby}


# ----------------------------- ЗБИРАННЯ, ФАЙЛИ, РЕНДЕР -----------------------
def lookup(mid, lod):
    return REG.get("SM_%s_LOD%d" % (mid, lod)) or REG.get("SM_" + mid)


def flat(name, col, rough=0.9):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    return m


def slab(size, loc, mat, made):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object
    o.name, o.scale = "PV_Slab", (size[0] / 2, size[1] / 2, size[2] / 2)
    o.data.materials.append(mat)
    made.append(o)


def build(name):
    L = LOCS[name]()
    S = bpy.context.scene
    made, tris, out, miss = [], [0, 0, 0], [], set()
    for mid, x, y, z, rz, s, show in L.items:
        char = mid.startswith("Kids_")
        parts = [(mid + "_" + p, v) for p, v in KIDS.items()] if char else [(mid, (0, 0, 0))]
        for pid, piv in parts:
            if not lookup(pid, 0):
                miss.add(pid)
                continue
            for k in range(3):
                tris[k] += lookup(pid, k)[1]
            if show:
                dx, dy = rot(piv[0] * s, piv[1] * s, rz)
                o = lookup(pid, 0)[0].copy()
                o.name, o.hide_render, o.location, o.rotation_euler, o.scale = "LOC_" + pid, False, (x + dx, y + dy, z + piv[2] * s), (0, 0, math.radians(rz)), (s,) * 3
                S.collection.objects.link(o)
                made.append(o)
        e = {"id": mid, "x": round(-x, 3), "y": round(z, 3), "z": round(y, 3), "ry": round(math.radians(rz), 4), "s": s}   # осі гри: (−x, z, y)
        if char:
            e["character"] = True
        out.append(e)
    if miss:
        print("LOC !!", name, "немає моделей:", sorted(miss))
    if L.ground:                                                # земля для рендера (у файл розстановки не йде)
        g1, g2 = flat("PV_Grass1", (0.30, 0.72, 0.22)), flat("PV_Grass2", (0.38, 0.80, 0.26))
        if L.ground == "sea":
            slab((70, 60, 0.1), (0, 0, -0.05), flat("PV_Sea", (0.20, 0.62, 0.92), 0.3), made)
        else:
            for i in range(-14, 14):
                for j in range(-8, 8):
                    slab((2, 2, 0.1), (i * 2 + 1, j * 2 + 1, -0.05), (g1, g2)[(i + j) % 2], made)
            if L.ground == "grass+path":
                slab((3.4, 32, 0.1), (0, 0, -0.03), flat("PV_Path", (0.82, 0.74, 0.56)), made)
            else:
                slab((56, 7, 0.1), (0, 0, -0.03), flat("PV_Road", (0.36, 0.38, 0.44)), made)
    json.dump({"name": name, "title": L.title, "tris": tris, "items": out}, open(os.path.join(OUT, name + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    loc, target, lens = L.cam
    cam = bpy.data.objects.new("LOC_Cam", bpy.data.cameras.new("LOC_Cam"))
    S.collection.objects.link(cam)
    made.append(cam)
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens, cam.data.clip_end = lens, 800
    S.camera = cam
    S.render.filepath = os.path.join(OUT, name + ".jpg")
    bpy.ops.render.render(write_still=True)
    for o in made:
        bpy.data.objects.remove(o, do_unlink=True)
    print("LOC", name, len(out), "обʼєктів, трикутників", tris)
    return L.title, len(out), tris


os.makedirs(OUT, exist_ok=True)
S = bpy.context.scene
S.render.engine = "BLENDER_EEVEE_NEXT" if os.environ.get("IQ_FAST") else "CYCLES"
S.cycles.samples = 32
S.view_settings.view_transform = "Standard"
S.render.image_settings.file_format, S.render.image_settings.quality = "JPEG", 88
S.render.resolution_x, S.render.resolution_y = 1920, 1080
W = bpy.data.worlds.new("LOC_World")
W.use_nodes = True
W.node_tree.nodes["Background"].inputs[0].default_value = (0.78, 0.88, 1.0, 1)
W.node_tree.nodes["Background"].inputs[1].default_value = 0.8
S.world = W
sun = bpy.data.objects.new("LOC_Sun", bpy.data.lights.new("LOC_Sun", "SUN"))
S.collection.objects.link(sun)
sun.data.energy, sun.data.color, sun.data.angle = 2.4, (1.0, 0.95, 0.85), math.radians(6)
sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
rows = [(n,) + build(n) for n in LOCS if not want or n in want]
if not want:                                                    # спільна таблиця — лише коли зібрано всі локації
    with open(os.path.join(OUT, "locations.md"), "w", encoding="utf-8") as f:
        f.write("| Локація | Файл | Обʼєктів | Трикутників LOD0 / LOD1 / LOD2 |\n|---|---|---|---|\n")
        for n, title, cnt, t in rows:
            f.write("| %s | `%s.json` · [рендер](%s.jpg) | %d | %s |\n" % (title, n, n, cnt, " / ".join("{:,}".format(v).replace(",", " ") for v in t)))
