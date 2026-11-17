# ============================================================================
#  BIT'S SCHOOL PROPS  -  14 stylized low-poly game props (toy-like, bright)
#  Basketball hoop, Robot statue, Hot-air balloon, Bench, Merry-go-round, Slide,
#  Popcorn cart, Fountain, Candy stall, Street lamp, School bus, Winners podium,
#  Apple tree, Autumn tree.
#  Blender 4.x  |  Scripting tab -> Open -> Run Script
#  Result: 14 separate meshes that SHARE ONE material and ONE 1024px atlas.
#  Every mesh has its origin at the centre of its base; objects are only laid
#  out in a row (object location). Detail is painted into the atlas.
#  NOTE: U coordinate tiles horizontally -> texture Wrap Mode must be "Repeat".
# ============================================================================
import bpy
import bmesh
import math
import random
import numpy as np
from mathutils import Vector, Matrix, Euler

# ----------------------------- SETTINGS -------------------------------------
COLLECTION = "School_Props"
TEX_NAME = "T_School_Props"
MAT_NAME = "M_School_Props_Atlas"
SEED = 51              # change for other tree / mound shapes
TEX = 1024             # atlas size in px (512 is enough for mobile)
STRIP_M = 2.5          # metres of surface per one texture wrap
GAP = 1.2              # distance between props in the row
BUDGET = {"SM_School_BasketballHoop": 400, "SM_School_RobotStatue": 900, "SM_School_HotAirBalloon": 900,
          "SM_School_Bench": 400, "SM_School_MerryGoRound": 400, "SM_School_Slide": 900,
          "SM_School_PopcornCart": 900, "SM_School_Fountain": 900, "SM_School_CandyStall": 900,
          "SM_School_StreetLamp": 400, "SM_School_Bus": 900, "SM_School_Podium": 400,
          "SM_School_AppleTree": 400, "SM_School_AutumnTree": 400}

# ----------------------------- SURFACE KINDS --------------------------------
(STONE, WOODY, WOODW, WOODB, AWN, BALLOON, GRASS, FOLIAGE, AUT_O, AUT_Y, AUT_R, WICKER, TILEB, NET, BOARDS,
 RED, YELLOW, BLUE, GREEN, WHITE, ORANGE, DARK, GOLD, BRONZE, CREAM, TRUNK, JET, GREY, NAVY, TEAL, BROWN, SACK, GLOW,
 CAROUSEL, BUSSIDE, BUSWIND, BUSGRILLE, BUSBACK, BACKBOARD, ROBOFACE,
 WATER, WHEEL, STAR_R, STAR_B, STAR_G, PLAIN_R, PLAIN_B, PLAIN_G, GEAR, PLATE, JAR_P, JAR_O, JAR_C, CUPC, SIGN, PANEL,
 MEDAL, BURNER, LOLLI, BALLK, POPCORN) = range(61)

# Atlas layout in px for a 1024 sheet (y = 0 is the TOP of the image)
(Y_STONE, Y_WOODY, Y_WOODW, Y_WOODB, Y_AWN, Y_BALLOON, Y_GRASS, Y_FOLIAGE, Y_AUTUMN, Y_WICKER, Y_TILEB, Y_NET,
 Y_SW, Y_BIG, Y_T2, Y_T3, Y_BOARDS) = (0, 128, 176, 224, 272, 336, 400, 448, 512, 576, 624, 656, 688, 736, 864, 928, 992)
SWATCH = {k: i for i, k in enumerate((RED, YELLOW, BLUE, GREEN, WHITE, ORANGE, DARK, GOLD, BRONZE, CREAM, TRUNK, JET, GREY,
                                      NAVY, TEAL, BROWN, SACK, GLOW))}
SW_COL = [(0.90, 0.20, 0.16), (0.99, 0.76, 0.10), (0.13, 0.42, 0.86), (0.22, 0.66, 0.24), (0.95, 0.95, 0.93),
          (0.97, 0.48, 0.12), (0.27, 0.27, 0.31), (0.98, 0.70, 0.16), (0.80, 0.50, 0.22), (0.95, 0.88, 0.70),
          (0.50, 0.30, 0.18), (0.55, 0.88, 0.96), (0.66, 0.67, 0.70), (0.16, 0.24, 0.42), (0.30, 0.62, 0.52),
          (0.42, 0.32, 0.28), (0.72, 0.60, 0.42), (1.00, 0.93, 0.70)]
TILES = {CAROUSEL: (0, Y_BIG, 128, 128, False), BUSSIDE: (128, Y_BIG, 256, 128, True), BUSWIND: (384, Y_BIG, 128, 128, True),
         BUSGRILLE: (512, Y_BIG, 128, 128, True), BUSBACK: (640, Y_BIG, 128, 128, True), BACKBOARD: (768, Y_BIG, 128, 128, True),
         ROBOFACE: (896, Y_BIG, 128, 128, True)}
for _i, _k in enumerate((WATER, WHEEL, STAR_R, STAR_B, STAR_G, PLAIN_R, PLAIN_B, PLAIN_G, GEAR, PLATE, JAR_P, JAR_O, JAR_C,
                         CUPC, SIGN, PANEL)):
    TILES[_k] = (_i * 64, Y_T2, 64, 64, _k != WATER)
for _i, _k in enumerate((MEDAL, BURNER, LOLLI)):
    TILES[_k] = (_i * 64, Y_T3, 64, 64, True)
PROJ = {BALLK: (192, Y_T3), POPCORN: (256, Y_T3)}      # 64 px tiles projected on a ball


def paint_atlas(seed):
    """Paints base-colour and emission maps (1024 layout, sRGB values)."""
    r = np.random.default_rng(seed)
    S = 1024
    A = np.full((S, S, 3), 0.5, np.float32)
    E = np.zeros((S, S, 3), np.float32)
    f3 = lambda *c: np.array(c, np.float32)

    def noise(h, w, cy, cx):
        gh, gw = h // cy + 2, max(1, w // cx)
        g = r.random((gh, gw)).astype(np.float32)
        yy, xx = np.arange(h) / cy, np.arange(w) / cx
        y0, x0 = np.floor(yy).astype(int), np.floor(xx).astype(int)
        fy, fx = (yy - y0)[:, None], (xx - x0)[None, :]
        fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
        x1, x0, y1 = (x0 + 1) % gw, x0 % gw, y0 + 1
        top = g[y0][:, x0] * (1 - fx) + g[y0][:, x1] * fx
        bot = g[y1][:, x0] * (1 - fx) + g[y1][:, x1] * fx
        return (top * (1 - fy) + bot * fy)[..., None]

    def blocks(y, h, pal, mortar, wmin, wmax, gap=3):
        """One course of stone blocks, tiles in U."""
        A[y:y + h] = f3(*mortar)
        x = start = int(r.integers(0, 80))
        while x < start + S:
            w = min(int(r.integers(wmin, wmax)), start + S - x)
            if start + S - x - w < wmin * 0.6:
                w = start + S - x
            w2, h2 = w - 2 * gap, h - 2 * gap
            blk = np.ones((h2, w2, 3), np.float32) * f3(*pal[int(r.integers(len(pal)))]) * float(r.uniform(0.94, 1.04))
            blk *= np.linspace(1.04, 0.94, h2, dtype=np.float32)[:, None, None] * (0.96 + 0.08 * noise(h2, w2, 8, 8))
            blk[:2] *= 1.10; blk[:, :2] *= 1.06; blk[-2:] *= 0.84; blk[:, -2:] *= 0.90
            for cy, cx in ((slice(0, 2), slice(0, 2)), (slice(0, 2), slice(-2, None)),
                           (slice(-2, None), slice(0, 2)), (slice(-2, None), slice(-2, None))):
                blk[cy, cx] = f3(*mortar)
            A[np.ix_(np.arange(y + gap, y + gap + h2), np.arange(x + gap, x + gap + w2) % S)] = np.clip(blk, 0, 1)
            x += w

    def flat(y, h, col, x0=0, w=S):
        """Flat painted band with a lit top edge and a shaded bottom edge."""
        B = np.ones((h, w, 3), np.float32) * f3(*col) * (0.93 + 0.12 * noise(h, w, 8, 16))
        B[:3] *= 1.18; B[-3:] *= 0.78
        A[y:y + h, x0:x0 + w] = np.clip(B, 0, 1)

    def wood(y_hl, y_end, col):
        """16 px edge-highlight band + grain band."""
        h = y_end - y_hl
        T = f3(*col) * (0.80 + 0.28 * noise(h, S, 2, 128) + 0.14 * noise(h, S, 4, 32))
        T[0:16] *= 1.45
        T[16:21] *= 1.35; T[-5:] *= 1.2
        xs = np.arange(S)
        for _ in range(5):
            y = 24 + int(r.integers(0, h - 32))
            yy = y + np.round(1.5 * np.sin(xs / S * 2 * np.pi * int(r.integers(2, 6)) + float(r.uniform(0, 6)))).astype(int)
            T[yy, xs] *= 0.70
        A[y_hl:y_end] = np.clip(T, 0, 1)

    def terracotta(y, col):
        t = np.linspace(0, 1, 64, dtype=np.float32)[:, None, None]
        P = np.ones((64, S, 3), np.float32) * f3(*col) * (1.10 - 0.28 * t) * (0.94 + 0.10 * noise(64, S, 16, 32))
        P[:6] *= 1.15; P[6:9] *= 0.72; P[40:42] *= 0.80; P[42:44] *= 1.12
        A[y:y + 64] = np.clip(P, 0, 1)

    def grid(h, w):
        g = np.mgrid[0:h, 0:w].astype(np.float32)
        return g[0], g[1]

    def tile(x, y, img, emit=None):
        h, w = img.shape[:2]
        A[y:y + h, x:x + w] = np.clip(img, 0, 1)
        if emit is not None:
            E[y:y + h, x:x + w] = np.clip(emit, 0, 1)

    def full(h, w, col, n=0.06):
        return np.ones((h, w, 3), np.float32) * f3(*col) * (1 - n / 2 + n * noise(h, w, 16, 16))

    def outline(T, x0, y0, x1, y1, t, col):
        c = f3(*col)
        T[y0:y0 + t, x0:x1] = c; T[y1 - t:y1, x0:x1] = c; T[y0:y1, x0:x0 + t] = c; T[y0:y1, x1 - t:x1] = c

    def star_mask(Yq, Xq, cx, cy, R):
        th = np.arctan2(Xq - cx, -(Yq - cy))
        ph = np.abs(((th + math.pi / 5) % (2 * math.pi / 5)) - math.pi / 5)
        return np.hypot(Xq - cx, Yq - cy) < R * math.sin(math.pi / 10) / np.sin(math.pi / 10 + ph)

    def balls(bg, cols, rad, n, hw=64):
        T = full(hw, hw, bg)
        Yq, Xq = grid(hw, hw)
        for _ in range(n):
            cx, cy = float(r.uniform(0, hw)), float(r.uniform(0, hw))
            T[np.hypot(Xq - cx, Yq - cy) < rad] = f3(*cols[int(r.integers(len(cols)))])
            T[np.hypot(Xq - cx + rad * 0.3, Yq - cy + rad * 0.3) < rad * 0.3] *= 1.15
        return T

    for i, c in enumerate(SW_COL):                 # flat colour swatches: light top -> dark bottom
        T = np.ones((48, 48, 3), np.float32) * f3(*c) * np.linspace(1.14, 0.80, 48, dtype=np.float32)[:, None, None]
        tile(i * 48, Y_SW, T * (0.97 + 0.06 * noise(48, 48, 8, 8)))

    Yb, Xb = grid(64, S)
    for c in range(2):
        blocks(c * 64, 64, [(0.92, 0.92, 0.90), (0.86, 0.87, 0.86), (0.95, 0.94, 0.90)], (0.55, 0.56, 0.58), 110, 200)
    wood(Y_WOODY, Y_WOODW, (0.98, 0.72, 0.10))
    wood(Y_WOODW, Y_WOODB, (0.93, 0.92, 0.88))
    wood(Y_WOODB, Y_AWN, (0.74, 0.52, 0.30))
    shade = np.linspace(1.08, 0.88, 64, dtype=np.float32)[:, None, None]

    # --- awning: red / white stripes with a scalloped hem ---
    Aw = np.ones((64, S, 3), np.float32) * f3(0.93, 0.22, 0.16)
    Aw[(Xb % 128) >= 64] = f3(0.97, 0.95, 0.90)
    Aw *= shade * (0.94 + 0.08 * noise(64, S, 16, 16))
    Aw[(Yb >= 48) & (np.hypot((Xb % 32) - 16, Yb - 48) > 15)] = f3(0.30, 0.20, 0.20)
    A[Y_AWN:Y_BALLOON] = np.clip(Aw, 0, 1)

    # --- balloon gores: red / yellow / teal ---
    Bl = np.ones((64, S, 3), np.float32)
    for i in range(16):
        Bl[:, i * 64:(i + 1) * 64] = f3(*[(0.90, 0.20, 0.16), (0.98, 0.78, 0.14), (0.10, 0.66, 0.66)][i % 3])
    Bl *= shade * (0.95 + 0.07 * noise(64, S, 16, 16))
    Bl[:, (np.arange(S) % 64) < 2] *= 0.72
    A[Y_BALLOON:Y_GRASS] = np.clip(Bl, 0, 1)

    t = np.linspace(0, 1, 48, dtype=np.float32)[:, None, None]
    A[Y_GRASS:Y_FOLIAGE] = np.clip((f3(0.52, 0.80, 0.22) * (1 - t) + f3(0.28, 0.54, 0.14) * t) * (0.88 + 0.22 * noise(48, S, 6, 3)), 0, 1)

    t = np.linspace(0, 1, 64, dtype=np.float32)[:, None, None]
    Fo = (f3(0.56, 0.86, 0.24) * (1 - t) + f3(0.30, 0.62, 0.16) * t) * (0.95 + 0.08 * noise(64, S, 16, 16))
    for _ in range(26):
        cx, cy, rx, ry = int(r.integers(0, S)), int(r.integers(10, 46)), int(r.integers(9, 17)), int(r.integers(5, 9))
        Fo[((Xb - cx) / rx) ** 2 + ((Yb - cy) / ry) ** 2 < 1] = f3(0.74, 0.94, 0.38)
    A[Y_FOLIAGE:Y_AUTUMN] = np.clip(Fo, 0, 1)

    # --- autumn crowns: orange | yellow | red zones with scalloped leaf layers ---
    Au = np.ones((64, S, 3), np.float32)
    for i, c in enumerate(((0.96, 0.56, 0.16), (0.98, 0.80, 0.24), (0.90, 0.30, 0.18))):
        Au[:, i * 341:(i + 1) * 341 + 2] = f3(*c)
    Au *= (1.10 - 0.26 * t) * (0.93 + 0.12 * noise(64, S, 16, 24))
    for y0 in (16, 36):
        Au[np.abs(Yb - (y0 + 7 * np.abs(np.sin(Xb * math.pi / 48)))) < 1.3] *= 0.74
    A[Y_AUTUMN:Y_WICKER] = np.clip(Au, 0, 1)

    Yw, Xw = grid(48, S)
    Wk = np.ones((48, S, 3), np.float32) * f3(0.88, 0.64, 0.30)
    Wk[((Xw // 16 + Yw // 8) % 2) == 0] *= 0.80
    Wk[(Yw % 8) < 1] *= 0.66; Wk[(Xw % 16) < 1] *= 0.80
    A[Y_WICKER:Y_TILEB] = np.clip(Wk * (0.94 + 0.10 * noise(48, S, 8, 64)), 0, 1)

    Yt, Xt = grid(32, S)
    Tb = np.ones((32, S, 3), np.float32) * f3(0.16, 0.46, 0.90) * (0.80 + 0.40 * noise(32, S, 32, 32))
    Tb[(Xt % 32) < 2] = f3(0.70, 0.84, 0.96); Tb[:2] = f3(0.70, 0.84, 0.96); Tb[-2:] = f3(0.10, 0.30, 0.62)
    A[Y_TILEB:Y_NET] = np.clip(Tb, 0, 1)
    Nt = np.ones((32, S, 3), np.float32) * f3(0.62, 0.74, 0.92)
    Nt[(((Xt + Yt) % 16) < 2.5) | (((Xt - Yt) % 16) < 2.5)] = f3(0.98, 0.98, 0.96)
    A[Y_NET:Y_SW] = Nt
    Bd = np.ones((32, S, 3), np.float32) * f3(0.88, 0.20, 0.16)
    Bd[(Xt % 256) < 48] = f3(0.95, 0.94, 0.90)
    Bd *= 0.92 + 0.12 * noise(32, S, 32, 4)
    Bd[(Xt % 32) < 2] *= 0.62
    A[Y_BOARDS:Y_BOARDS + 32] = np.clip(Bd, 0, 1)
    E[Y_SW:Y_SW + 48, SWATCH[GLOW] * 48:SWATCH[GLOW] * 48 + 48] = A[Y_SW:Y_SW + 48, SWATCH[GLOW] * 48:SWATCH[GLOW] * 48 + 48]

    # --- big tiles (128 px) ---
    red, yel, blu, grn = SW_COL[0], SW_COL[1], SW_COL[2], SW_COL[3]
    glass, frame = f3(0.36, 0.80, 0.95), f3(0.45, 0.50, 0.56)
    Yq, Xq = grid(128, 128)
    th = np.arctan2(Yq - 63.5, Xq - 63.5) + math.pi
    idx = np.clip((th / (math.pi / 4)).astype(int), 0, 7)
    C = np.zeros((128, 128, 3), np.float32)
    for i, c in enumerate((red, yel, grn, red, yel, blu, yel, blu)):
        C[idx == i] = f3(*c)
    fr = th / (math.pi / 4) - idx
    C[(fr < 0.035) | (fr > 0.965)] *= 0.70
    tile(0, Y_BIG, C * (0.94 + 0.08 * noise(128, 128, 16, 16)))            # merry-go-round deck

    B = full(128, 256, yel)                                               # bus side
    for i in range(5):
        x = 14 + i * 47
        B[12:60, x:x + 40] = frame
        B[15:57, x + 3:x + 37] = glass * np.linspace(1.08, 0.90, 42, dtype=np.float32)[:, None, None]
        B[35:37, x + 3:x + 37] = frame
    B[74:88] = f3(*red)
    Y2, X2 = grid(128, 256)
    B[np.hypot(X2 - 192, Y2 - 128) < 32] = f3(0.20, 0.19, 0.21)
    B[-4:] *= 0.8
    tile(128, Y_BIG, B)
    Wd = full(128, 128, yel)                                              # bus windshield
    for x in (8, 68):
        Wd[10:64, x:x + 52] = frame
        Wd[13:61, x + 3:x + 49] = glass * np.linspace(1.08, 0.90, 48, dtype=np.float32)[:, None, None]
    Wd[74:88] = f3(*red)
    tile(384, Y_BIG, Wd)
    G = full(128, 128, yel); Ge = np.zeros((128, 128, 3), np.float32)     # bus grille + headlights (glow)
    G[34:98, 40:88] = f3(0.62, 0.64, 0.68)
    for y in range(40, 94, 9):
        G[y:y + 4, 44:84] = f3(0.30, 0.31, 0.35)
    for cx in (19, 109):
        d = np.hypot((Xq - cx) / 12.0, (Yq - 62) / 22.0)
        G[d < 1.25] = f3(0.62, 0.64, 0.68); G[d < 1] = f3(1.0, 1.0, 0.92); Ge[d < 1] = f3(1.0, 1.0, 0.9)
    tile(512, Y_BIG, G, Ge)
    Bk = full(128, 128, yel)                                              # bus back
    Bk[12:60, 20:108] = frame; Bk[15:57, 23:105] = glass
    Bk[74:88] = f3(*red)
    for cx in (14, 114):
        Bk[np.hypot(Xq - cx, Yq - 104) < 8] = f3(0.95, 0.15, 0.12)
    tile(640, Y_BIG, Bk)
    Bb = full(128, 128, (0.96, 0.96, 0.95), 0.03)                         # backboard
    outline(Bb, 6, 6, 122, 122, 2, (0.78, 0.80, 0.84))
    outline(Bb, 40, 54, 88, 104, 7, red)
    tile(768, Y_BIG, Bb)
    Rf = full(128, 128, (0.86, 0.58, 0.22))                               # robot face
    Rf[16:112, 16:112] = f3(0.36, 0.62, 0.52) * (0.90 + 0.18 * noise(96, 96, 16, 16))
    outline(Rf, 13, 13, 115, 115, 3, (0.52, 0.32, 0.12))
    for cx in (44, 84):
        Rf[np.hypot(Xq - cx, Yq - 66) < 19] = f3(0.95, 0.72, 0.28)
        Rf[np.hypot(Xq - cx, Yq - 66) < 13] = f3(0.22, 0.16, 0.10)
        Rf[np.hypot(Xq - cx + 4, Yq - 62) < 3.5] = f3(0.80, 0.70, 0.50)
    tile(896, Y_BIG, Rf)

    # --- 64 px tiles, row 2 ---
    Ys, Xs = grid(64, 64)
    d = np.hypot(Xs - 31.5, Ys - 31.5)
    an = np.arctan2(Ys - 31.5, Xs - 31.5)
    Wt = full(64, 64, (0.22, 0.78, 0.88), 0.12)
    Wt[(d % 12) < 1.6] = f3(0.70, 0.95, 1.0)
    tile(0, Y_T2, Wt)
    Wh = full(64, 64, (0.24, 0.23, 0.25))
    Wh[(d > 24) & (((an * 12 / math.pi).astype(int) % 2) == 0)] *= 0.72
    Wh[d < 20] = f3(0.70, 0.70, 0.74)
    Wh[(d > 7) & (d < 19) & (np.abs(np.sin(2 * an)) < 0.20)] = f3(0.50, 0.50, 0.54)
    Wh[np.abs(d - 19) < 1.5] = f3(0.45, 0.45, 0.50); Wh[d < 7] = f3(0.84, 0.84, 0.87)
    tile(64, Y_T2, Wh)
    gold = f3(0.98, 0.74, 0.20)
    for i, c in enumerate((red, blu, grn)):
        for j in (0, 1):                                                  # podium panels: with star / plain
            T = full(64, 64, (0.94, 0.94, 0.92), 0.03)
            T[5:59, 5:59] = f3(*c) * (0.94 + 0.10 * noise(54, 54, 16, 16))
            if j == 0:
                m = star_mask(Ys, Xs, 32, 34, 21)
                T[star_mask(Ys, Xs, 33, 36, 22)] *= 0.6
                T[m] = gold
                T[m & (((np.arctan2(Xs - 32, -(Ys - 34))) % (2 * math.pi / 5)) > math.pi / 5)] *= 0.84
            tile((2 + i + 3 * j) * 64, Y_T2, T)
    Gr = full(64, 64, SW_COL[8])                                          # gear emblem on bronze
    Gr[d < 28] = f3(0.40, 0.30, 0.22)
    Gr[d < 18 + 5 * (np.cos(8 * an) > 0)] = f3(0.95, 0.72, 0.28)
    Gr[d < 9] = f3(0.40, 0.30, 0.22); Gr[d < 5] = f3(0.95, 0.72, 0.28)
    tile(8 * 64, Y_T2, Gr)
    Pl = full(64, 64, SW_COL[8]); Pl[8:56, 5:59] = f3(0.93, 0.92, 0.88) * (0.95 + 0.06 * noise(48, 54, 8, 8))
    outline(Pl, 5, 8, 59, 56, 2, (0.45, 0.28, 0.12))
    tile(9 * 64, Y_T2, Pl)
    for i, c in enumerate(((0.93, 0.30, 0.62), (0.98, 0.62, 0.10))):      # candy jars
        J = full(64, 64, c) * np.linspace(1.10, 0.86, 64, dtype=np.float32)[:, None, None]
        J[:12] = f3(0.80, 0.84, 0.90); J[:, 10:16] *= 1.18
        tile((10 + i) * 64, Y_T2, J)
    J = balls((0.20, 0.16, 0.22), [(0.95, 0.25, 0.25), (0.25, 0.60, 0.95), (0.98, 0.80, 0.20), (0.35, 0.80, 0.35), (0.90, 0.45, 0.80)], 6.5, 60)
    J[:12] = f3(0.80, 0.84, 0.90)
    tile(12 * 64, Y_T2, J)
    Cu = full(64, 64, (0.72, 0.73, 0.76)); outline(Cu, 2, 2, 62, 62, 2, (0.50, 0.51, 0.55))
    for k, (cx, cy) in enumerate([(x, y) for y in (19, 45) for x in (13, 32, 51)]):
        Cu[np.hypot(Xs - cx, Ys - cy) < 9.5] = f3(0.62, 0.40, 0.24)
        Cu[np.hypot(Xs - cx, Ys - cy) < 7.5] = f3(*((0.97, 0.90, 0.75) if k % 2 else (0.95, 0.45, 0.65)))
        Cu[np.hypot(Xs - cx, Ys - cy) < 2.5] = f3(0.85, 0.10, 0.12)
    tile(13 * 64, Y_T2, Cu)
    Sg = full(64, 64, red); Sg[:, (np.arange(64) % 16) < 2] *= 0.62        # oval sign on boards
    Sg[d < 28] = f3(0.55, 0.56, 0.60); Sg[d < 24] = f3(0.95, 0.94, 0.90)
    tile(14 * 64, Y_T2, Sg)
    Pn = full(64, 64, red); Pn[12:52, 7:57] = f3(*yel) * (0.94 + 0.10 * noise(40, 50, 8, 8))
    outline(Pn, 7, 12, 57, 52, 2, (0.70, 0.45, 0.05))
    for cx, cy in ((12, 17), (52, 17), (12, 47), (52, 47)):
        Pn[np.hypot(Xs - cx, Ys - cy) < 2.5] = f3(0.70, 0.70, 0.74)
    tile(15 * 64, Y_T2, Pn)

    # --- 64 px tiles, row 3 ---
    Md = full(64, 64, (0.98, 0.74, 0.20))
    Md[np.abs(d - 25) < 2] = f3(0.72, 0.48, 0.10); Md[star_mask(Ys, Xs, 32, 33, 15)] = f3(0.80, 0.54, 0.12)
    tile(0, Y_T3, Md)
    Bu = full(64, 64, (0.22, 0.18, 0.18)); Be = np.zeros((64, 64, 3), np.float32)
    m = ((Ys % 10) < 5) & (Xs > 8) & (Xs < 56)
    Bu[m] = f3(1.0, 0.62, 0.15); Be[m] = f3(1.0, 0.55, 0.12)
    tile(64, Y_T3, Bu, Be)
    Lo = full(64, 64, red, 0.02)
    Lo[(d < 30) & (np.sin(3 * an + d * 0.38) > 0)] = f3(0.97, 0.93, 0.93)
    tile(128, Y_T3, Lo)
    Ba = full(64, 64, (0.93, 0.50, 0.16), 0.10)                           # basketball
    Ba[(np.abs(Xs - 32) < 1.6) | (np.abs(Ys - 32) < 1.6) | (np.abs(np.hypot(Xs - 66, Ys - 32) - 24) < 1.6)
       | (np.abs(np.hypot(Xs + 2, Ys - 32) - 24) < 1.6)] = f3(0.20, 0.12, 0.10)
    tile(192, Y_T3, Ba)
    tile(256, Y_T3, balls((0.80, 0.58, 0.22), [(0.99, 0.94, 0.76), (0.98, 0.88, 0.60), (1.0, 0.97, 0.86)], 6.5, 70))
    return A, E


def make_image(name, arr):
    if TEX != arr.shape[0]:                       # simple box downscale (TEX = 512 / 256)
        k = arr.shape[0] // TEX
        arr = arr.reshape(TEX, k, TEX, k, 3).mean(axis=(1, 3))
    old = bpy.data.images.get(name)
    if old:
        bpy.data.images.remove(old)
    img = bpy.data.images.new(name, TEX, TEX, alpha=False)
    rgba = np.ones((TEX, TEX, 4), np.float32)
    rgba[..., :3] = arr[::-1]                     # Blender's origin is bottom-left
    img.pixels.foreach_set(rgba.ravel())
    img.pack()
    return img


def make_material():
    base, emis = paint_atlas(SEED)
    img_c = make_image(TEX_NAME + "_BaseColor", base)
    img_e = make_image(TEX_NAME + "_Emissive", emis) if emis.max() > 0 else None
    name = MAT_NAME
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (300, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (0, 0)
    tc = nt.nodes.new("ShaderNodeTexImage"); tc.location = (-320, 120); tc.image = img_c
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    nt.links.new(tc.outputs["Color"], bsdf.inputs["Base Color"])
    if img_e:                                     # only assets with glowing parts
        te = nt.nodes.new("ShaderNodeTexImage"); te.location = (-320, -180); te.image = img_e
        for n in ("Emission Color", "Emission"):
            if n in bsdf.inputs:
                nt.links.new(te.outputs["Color"], bsdf.inputs[n]); break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = 2.5
    bsdf.inputs["Roughness"].default_value = 0.85
    for n in ("Specular IOR Level", "Specular"):
        if n in bsdf.inputs:
            bsdf.inputs[n].default_value = 0.2; break
    return mat


# ----------------------------- UV MAPPING (trim sheet) ----------------------
UV_RNG = random.Random(SEED + 1)


def uv_map(part, kind_of):
    """Writes UVs for a finished part (world space, before the cartoon taper).
    kind_of = a kind, or a function face -> kind (mixed parts like the roof)."""
    uvl = part.loops.layers.uv.verify()
    part.normal_update()
    groups = {}
    for f in part.faces:
        groups.setdefault(kind_of(f) if callable(kind_of) else kind_of, []).append(f)

    def put(loop, u_px, y_px):
        loop[uvl].uv = (u_px / 1024.0, 1.0 - y_px / 1024.0)

    def band(y0, y1, t, pad=2.5):                 # t: 0 = bottom of band, 1 = top
        return y1 - pad - min(1.0, max(0.0, t)) * (y1 - y0 - 2 * pad)

    def strip_along(faces, y_hl, y_grain, y_end):  # texture follows the longest edge
        for f in faces:
            e = max(f.edges, key=lambda ed: ed.calc_length())
            ud = (e.verts[1].co - e.verts[0].co).normalized()
            vd = f.normal.cross(ud)
            dv = [l.vert.co.dot(vd) for l in f.loops]
            lo, ext = min(dv), max(max(dv) - min(dv), 1e-4)
            y0, y1 = (y_hl, y_grain) if ext < 0.07 else (y_grain, y_end)   # chamfer = highlight
            fo = UV_RNG.uniform(0, 1024)
            for l, d in zip(f.loops, dv):
                put(l, l.vert.co.dot(ud) / STRIP_M * 1024 + fo, band(y0, y1, (d - lo) / ext))

    def around(faces, y0, y1, px_turn, off):       # cylindrical: U wraps around Z axis
        vs = {v for f in faces for v in f.verts}
        cen = sum((v.co for v in vs), Vector()) / len(vs)
        zs = [v.co.z for v in vs]
        z0, zh = min(zs), max(max(zs) - min(zs), 1e-4)
        for f in faces:
            ang = [math.atan2(l.vert.co.y - cen.y, l.vert.co.x - cen.x) for l in f.loops]
            if max(ang) - min(ang) > math.pi:
                ang = [a + 2 * math.pi if a < 0 else a for a in ang]
            for l, a in zip(f.loops, ang):
                put(l, a / (2 * math.pi) * px_turn + off, band(y0, y1, (l.vert.co.z - z0) / zh, 1.5))

    def fit(faces, x0, y0, w, h):                  # planar fit of the whole group into a tile
        cs = [l.vert.co for f in faces for l in f.loops]
        ext = [max(c[i] for c in cs) - min(c[i] for c in cs) for i in range(3)]
        ua = 0 if ext[0] >= ext[1] else 1
        va = 2 if ext[2] > 1e-3 else 1 - ua
        u0, v0 = min(c[ua] for c in cs), min(c[va] for c in cs)
        for f in faces:
            for l in f.loops:
                c = l.vert.co
                put(l, x0 + 1.5 + (c[ua] - u0) / max(ext[ua], 1e-4) * (w - 3),
                    y0 + 1.5 + (1 - (c[va] - v0) / max(ext[va], 1e-4)) * (h - 3))

    def fit_each(faces, x0, y0, w, h):             # every face gets the whole tile
        for f in faces:
            fit([f], x0, y0, w, h)

    def by_height(faces, y0, y1, off, m=4.0):       # V = height inside the part (top = top of band)
        zs = [v.co.z for f in faces for v in f.verts]
        lo, hh = min(zs), max(max(zs) - min(zs), 1e-4)
        for f in faces:
            n = f.normal
            for l in f.loops:
                c = l.vert.co
                d = c.x if abs(n.x) <= abs(n.y) else c.y
                put(l, d / m * 1024 + off, band(y0, y1, (c.z - lo) / hh, 4.0))

    def masonry(faces, y_top, max_k, course_m, off):   # block courses on walls, pavers on tops
        zs = [v.co.z for f in faces for v in f.verts]
        z0, zh = min(zs), max(max(zs) - min(zs), 1e-4)
        k = max(1, min(max_k, round(zh / course_m)))
        hc = zh / k
        for f in faces:
            n = f.normal
            if abs(n.z) < 0.8:
                for l in f.loops:
                    c = l.vert.co
                    d = c.x if abs(n.y) >= abs(n.x) else c.y + 7.0
                    put(l, d / hc * 64 + off, band(y_top, y_top + k * 64, (c.z - z0) / zh, 1.0))
            else:
                xs = [l.vert.co.x for l in f.loops]; ys = [l.vert.co.y for l in f.loops]
                ex, ey = max(xs) - min(xs), max(ys) - min(ys)
                ext = max(min(ex, ey), 1e-4)
                rows = max(1, min(max_k, round(ext / (course_m * 1.3))))
                for l in f.loops:
                    c = l.vert.co
                    du, dv = (c.x, c.y - min(ys)) if ex >= ey else (c.y, c.x - min(xs))
                    put(l, du / ext * 64 * rows * 0.7 + off, band(y_top, y_top + rows * 64, dv / ext, 1.0))

    for kind, faces in groups.items():
        zs = [v.co.z for f in faces for v in f.verts]
        z0, zh = min(zs), max(max(zs) - min(zs), 1e-4)
        off = UV_RNG.uniform(0, 1024)

        if kind in SWATCH:                         # flat colour: V = height inside the part
            x0 = SWATCH[kind] * 48
            for f in faces:
                for i, l in enumerate(f.loops):
                    put(l, x0 + 10 + 28 * (i % 2), band(Y_SW, Y_SW + 48, (l.vert.co.z - z0) / zh, 5.0))
        elif kind in TILES:                        # painted tile: whole group or every face
            tx, ty, tw, th_, each = TILES[kind]
            (fit_each if each else fit)(faces, tx, ty, tw, th_)
        elif kind in PROJ:                         # tile projected on a ball
            px, py = PROJ[kind]
            vs = {v for f in faces for v in f.verts}
            cen = sum((v.co for v in vs), Vector()) / len(vs)
            for f in faces:
                for l in f.loops:
                    n = (l.vert.co - cen).normalized()
                    put(l, px + 32 + n.x * 26, py + 32 - n.z * 26)
        elif kind == STONE:
            masonry(faces, Y_STONE, 2, 0.30, off)
        elif kind in (WOODY, WOODW, WOODB):
            y = {WOODY: Y_WOODY, WOODW: Y_WOODW, WOODB: Y_WOODB}[kind]
            strip_along(faces, y, y + 16, y + 48)
        elif kind == AWN:                          # stripes run down the slope, hem at the bottom
            for f in faces:
                for l in f.loops:
                    c = l.vert.co
                    u = 20 + (c.y % 0.1) * 100 if abs(f.normal.x) > 0.7 else c.x / 0.5 * 128
                    put(l, u, band(Y_AWN, Y_BALLOON, (c.z - z0) / zh, 1.0))
        elif kind == BALLOON:
            around(faces, Y_BALLOON, Y_GRASS, 768, 384)
        elif kind == GRASS:
            by_height(faces, Y_GRASS, Y_FOLIAGE, off)
        elif kind == FOLIAGE:
            around(faces, Y_FOLIAGE, Y_AUTUMN, 300, off)
        elif kind in (AUT_O, AUT_Y, AUT_R):
            around(faces, Y_AUTUMN, Y_WICKER, 270, 150 + 341 * (kind - AUT_O))
        elif kind == WICKER:
            by_height(faces, Y_WICKER, Y_TILEB, off, 2.0)
        elif kind == TILEB:
            around(faces, Y_TILEB, Y_NET, 1024, 0)
        elif kind == NET:
            around(faces, Y_NET, Y_SW, 512, 0)
        else:                                      # BOARDS
            by_height(faces, Y_BOARDS, Y_BOARDS + 32, 0, 2.0)

# ----------------------------- GEOMETRY HELPERS -----------------------------
BM = bmesh.new()       # the whole house is built in one bmesh (no bpy.ops)
BM.loops.layers.uv.new("UVMap")
AXES = {"+X": Vector((1, 0, 0)), "-X": Vector((-1, 0, 0)),
        "+Y": Vector((0, 1, 0)), "-Y": Vector((0, -1, 0)),
        "+Z": Vector((0, 0, 1)), "-Z": Vector((0, 0, -1))}


def commit(part, kind, matrix=None, smooth=False):
    """UV-map a finished part and move it into the main bmesh."""
    if matrix is not None:
        part.transform(matrix)
    for f in part.faces:
        f.smooth = smooth
    uv_map(part, kind)
    tmp = bpy.data.meshes.new("_tmp_part")
    part.to_mesh(tmp)
    tmp.uv_layers[0].name = "UVMap"
    part.free()
    BM.from_mesh(tmp)
    bpy.data.meshes.remove(tmp)


def kill(part, test):
    """Delete hidden faces (never seen by the player)."""
    part.normal_update()
    dead = [f for f in part.faces if test(f)]
    if dead:
        bmesh.ops.delete(part, geom=dead, context='FACES')


def box(size, loc, kind, rot=(0, 0, 0), bevel=0.0, bevel_axis=None,
        drop=(), drop_thr=0.9, parent=None, smooth=False):
    """Box with optional 1-segment bevel. `drop` = local sides to delete."""
    p = bmesh.new()
    bmesh.ops.create_cube(p, size=1.0)
    for v in p.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    if bevel > 0:
        edges = p.edges[:]
        if bevel_axis:
            i = "XYZ".index(bevel_axis)
            edges = [e for e in edges
                     if abs((e.verts[1].co - e.verts[0].co).normalized()[i]) > 0.99]
        bmesh.ops.bevel(p, geom=edges, offset=bevel, offset_type='OFFSET',
                        segments=1, profile=0.5, affect='EDGES')
    if drop:
        kill(p, lambda f: any(f.normal.dot(AXES[d]) > drop_thr for d in drop))
    m = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4()
    if parent is not None:
        m = parent @ m
    commit(p, kind, m, smooth)


def poly(part, coords, want_normal):
    """Single face with a guaranteed normal direction."""
    f = part.faces.new([part.verts.new(c) for c in coords])
    f.normal_update()
    if f.normal.dot(want_normal) < 0:
        f.normal_flip()
    return f


def loft(rings):
    """Closed solid from a list of profile rings (lists of Vector)."""
    p = bmesh.new()
    vr = [[p.verts.new(c) for c in ring] for ring in rings]
    n = len(rings[0])
    for a, b in zip(vr, vr[1:]):
        for i in range(n):
            j = (i + 1) % n
            p.faces.new((a[i], a[j], b[j], b[i]))
    p.faces.new(vr[0])
    p.faces.new(vr[-1][::-1])
    bmesh.ops.recalc_face_normals(p, faces=p.faces[:])
    return p


def face_center(f):
    return f.calc_center_median()


# ----------------------------- SHAPE HELPERS --------------------------------
def begin():
    """Start a new asset (fresh bmesh)."""
    global BM
    BM = bmesh.new()
    BM.loops.layers.uv.new("UVMap")


def ico(sub, radius=1.0):
    p = bmesh.new()
    bmesh.ops.create_icosphere(p, subdivisions=sub, radius=radius)
    return p


def lathe(profile, x, y, z, sides):
    """Solid of revolution from (height, radius) pairs."""
    rings = [[Vector((x + rad * math.cos(2 * math.pi * a / sides),
                      y + rad * math.sin(2 * math.pi * a / sides), z + h)) for a in range(sides)]
             for h, rad in profile]
    return loft(rings)


def tube(p0, p1, radius, sides):
    """Cylinder between two points (with end caps)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = (p1 - p0).normalized()
    a = d.orthogonal().normalized()
    b = d.cross(a)
    ring = lambda c: [c + radius * (a * math.cos(2 * math.pi * i / sides) + b * math.sin(2 * math.pi * i / sides))
                      for i in range(sides)]
    return loft([ring(p0), ring(p1)])


def rect_ring(cx, cy, z, sx, sy):
    return [Vector((cx - sx / 2, cy - sy / 2, z)), Vector((cx + sx / 2, cy - sy / 2, z)),
            Vector((cx + sx / 2, cy + sy / 2, z)), Vector((cx - sx / 2, cy + sy / 2, z))]


def ring_band(r0, z0, r1, z1, sides, hint, cx=0.0, cy=0.0):
    """Quads between two circles; hint = 'up' | 'down' | 'in' | 'out' fixes the normals."""
    p = bmesh.new()
    for i in range(sides):
        a0, a1 = 2 * math.pi * i / sides, 2 * math.pi * (i + 1) / sides
        am = (a0 + a1) / 2
        want = {"up": Vector((0, 0, 1)), "out": Vector((math.cos(am), math.sin(am), 0)),
                "in": Vector((-math.cos(am), -math.sin(am), 0)), "down": Vector((0, 0, -1))}[hint]
        poly(p, [Vector((cx + r0 * math.cos(a0), cy + r0 * math.sin(a0), z0)),
                 Vector((cx + r0 * math.cos(a1), cy + r0 * math.sin(a1), z0)),
                 Vector((cx + r1 * math.cos(a1), cy + r1 * math.sin(a1), z1)),
                 Vector((cx + r1 * math.cos(a0), cy + r1 * math.sin(a0), z1))], want)
    bmesh.ops.remove_doubles(p, verts=p.verts[:], dist=0.0005)
    return p


def mound(rng, cx, cy, rx, ry, h, n=10, kind=None):
    """Low mound the asset stands on."""
    outer, inner = [], []
    for i in range(n):
        a, k = 2 * math.pi * i / n, rng.uniform(0.88, 1.08)
        outer.append(Vector((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a), 0.0)))
        inner.append(Vector((cx + rx * k * 0.62 * math.cos(a), cy + ry * k * 0.62 * math.sin(a), h)))
    p = bmesh.new()
    vo, vi = [p.verts.new(c) for c in outer], [p.verts.new(c) for c in inner]
    for i in range(n):
        j = (i + 1) % n
        p.faces.new((vo[i], vo[j], vi[j], vi[i]))
    p.faces.new(vi)
    bmesh.ops.recalc_face_normals(p, faces=p.faces[:])
    p.normal_update()
    if sum(f.normal.z for f in p.faces) < 0:
        bmesh.ops.reverse_faces(p, faces=p.faces[:])
    commit(p, kind, smooth=True)


def leaves(rng, c, n, length, droop, kind=None):
    """Fan of diamond-shaped leaves around a point (double sided)."""
    p = bmesh.new()
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-0.2, 0.2)
        d, s = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        ln = length * rng.uniform(0.85, 1.1)
        quad = [Vector(c), Vector(c) + d * ln * 0.5 + s * ln * 0.24 + Vector((0, 0, -droop * 0.25)),
                Vector(c) + d * ln + Vector((0, 0, -droop)),
                Vector(c) + d * ln * 0.5 - s * ln * 0.24 + Vector((0, 0, -droop * 0.25))]
        poly(p, quad, Vector((0, 0, 1)))
        poly(p, quad, Vector((0, 0, -1)))
    commit(p, LEAF if kind is None else kind)


def rock(rng, x, y, sx, sy, sz, kind, sub=1):
    p = ico(sub)
    for v in p.verts:
        v.co *= 1 + rng.uniform(-0.10, 0.10)
    p.transform(Matrix.Translation((x, y, sz * 0.45)) @ Matrix.Rotation(rng.uniform(0, 3), 4, 'Z')
                @ Matrix.Diagonal((sx, sy, sz, 1)))
    kill(p, lambda f: face_center(f).z < 0.02)
    for v in p.verts:
        v.co.z = max(v.co.z, 0.0)
    commit(p, kind)


def blob(rng, x, y, z, sx, sy, sz, kind, sub=1):
    p = ico(sub)
    for v in p.verts:
        v.co *= 1 + rng.uniform(-0.06, 0.06)
    commit(p, kind, Matrix.Translation((x, y, z)) @ Matrix.Rotation(rng.uniform(0, 3), 4, 'Z')
           @ Matrix.Diagonal((sx, sy, sz, 1)), smooth=True)


def curved_tube(points, radii, sides, kind):
    """Tube along a polyline (trunks, water jet)."""
    rings = []
    for i, c in enumerate(points):
        c = Vector(c)
        a, b = Vector(points[max(i - 1, 0)]), Vector(points[min(i + 1, len(points) - 1)])
        d = (b - a).normalized()
        u = d.cross(Vector((0, 1, 0)))
        u = u.normalized() if u.length > 0.2 else Vector((1, 0, 0))
        w = d.cross(u).normalized()
        rings.append([c + radii[i] * (u * math.cos(2 * math.pi * k / sides) + w * math.sin(2 * math.pi * k / sides))
                      for k in range(sides)])
    p = loft(rings)
    commit(p, kind, smooth=True)


def solid(profile, x, y, z, sides, kind, caps="t", smooth=True):
    """Lathe; caps: 't' keeps the top cap, 'b' keeps the bottom cap."""
    p = lathe(profile, x, y, z, sides)
    lo, hi = z + profile[0][0], z + profile[-1][0]
    kill(p, lambda f: (len(f.verts) > 4 or sides <= 4) and abs(f.normal.z) > 0.99 and
         ((abs(face_center(f).z - lo) < 1e-4 and "b" not in caps) or (abs(face_center(f).z - hi) < 1e-4 and "t" not in caps)))
    commit(p, kind, smooth=smooth)


def cyl(x, y, z0, z1, r0, r1, sides, kind, caps="t", smooth=True):
    solid([(z0, r0), (z1, r1)], x, y, 0, sides, kind, caps, smooth)


def sphere(x, y, z, rx, rz, kind, sides=6, rings=4):
    prof = [(-math.cos(math.pi * k / rings) * rz, max(math.sin(math.pi * k / rings) * rx, 0.03 * rx)) for k in range(rings + 1)]
    solid(prof, x, y, z, sides, kind, caps="t")


def pipe(points, radii, sides, kind):
    """Tube along a polyline without twisting (handles, trunks, water jets)."""
    pts = [Vector(c) for c in points]
    if not isinstance(radii, (list, tuple)):
        radii = [radii] * len(pts)
    rings, u = [], None
    for i, c in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if u is None:
            u = d.orthogonal().normalized()
        else:
            u = u - d * u.dot(d)
            u = u.normalized() if u.length > 1e-3 else d.orthogonal().normalized()
        w = d.cross(u)
        rings.append([c + radii[i] * (u * math.cos(2 * math.pi * k / sides) + w * math.sin(2 * math.pi * k / sides))
                      for k in range(sides)])
    commit(loft(rings), kind, smooth=True)


def ngon(coords, normal, kind):
    p = bmesh.new()
    poly(p, [Vector(c) for c in coords], Vector(normal))
    commit(p, kind)


def disc(x, y, z, rad, sides, kind):
    ngon([(x + rad * math.cos(2 * math.pi * i / sides), y + rad * math.sin(2 * math.pi * i / sides), z) for i in range(sides)],
         (0, 0, 1), kind)


def wheel(x, y, z, rad, width, sides=8):
    p = tube((x, y - width / 2, z), (x, y + width / 2, z), rad, sides)
    commit(p, lambda f: WHEEL if abs(f.normal.y) > 0.9 else DARK, smooth=True)


def awning(x0, x1, yh, z_eave, z_ridge, hem):
    """Gable awning, ridge along X, two layers (no Two Sided needed)."""
    p = bmesh.new()
    for s in (-1, 1):
        q = [Vector((x0, s * yh, z_eave)), Vector((x1, s * yh, z_eave)), Vector((x1, 0, z_ridge)), Vector((x0, 0, z_ridge))]
        poly(p, q, Vector((0, s, 1)))
        poly(p, [v - Vector((0, 0, 0.02)) for v in q], Vector((0, -s, -1)))
        h = [Vector((x0, s * yh, z_eave)), Vector((x1, s * yh, z_eave)), Vector((x1, s * yh, z_eave - hem)), Vector((x0, s * yh, z_eave - hem))]
        poly(p, h, Vector((0, s, 0)))
        poly(p, [v - Vector((0, s * 0.02, 0)) for v in h], Vector((0, -s, 0)))
    for x, sx in ((x0, -1), (x1, 1)):
        poly(p, [Vector((x, -yh, z_eave)), Vector((x, yh, z_eave)), Vector((x, 0, z_ridge))], Vector((sx, 0, 0)))
    commit(p, AWN)


def gear(x, y, z, R, th, kind, teeth=8):
    """Gear wheel standing in the XZ plane."""
    p = bmesh.new()
    ri, rm = R * 0.36, R * 0.74
    P = lambda rr, a, yy: Vector((x + rr * math.cos(a), y + yy, z + rr * math.sin(a)))
    for i in range(teeth):
        a0, a1 = 2 * math.pi * i / teeth, 2 * math.pi * (i + 1) / teeth
        am, dd = (a0 + a1) / 2, (a1 - a0) * 0.22
        t0, t1 = a0 + dd, a1 - dd
        out = Vector((math.cos(am), 0, math.sin(am)))
        for yy, ny in ((-th / 2, -1), (th / 2, 1)):
            poly(p, [P(ri, a0, yy), P(rm, a0, yy), P(rm, a1, yy), P(ri, a1, yy)], Vector((0, ny, 0)))
            poly(p, [P(rm, t0, yy), P(R, t0, yy), P(R, t1, yy), P(rm, t1, yy)], Vector((0, ny, 0)))
        poly(p, [P(ri, a0, -th / 2), P(ri, a1, -th / 2), P(ri, a1, th / 2), P(ri, a0, th / 2)], -out)
        for b0, b1 in ((a0, t0), (t1, a1)):
            poly(p, [P(rm, b0, -th / 2), P(rm, b1, -th / 2), P(rm, b1, th / 2), P(rm, b0, th / 2)], out)
        poly(p, [P(R, t0, -th / 2), P(R, t1, -th / 2), P(R, t1, th / 2), P(R, t0, th / 2)], out)
        for tt, sg in ((t0, -1), (t1, 1)):
            poly(p, [P(rm, tt, -th / 2), P(R, tt, -th / 2), P(R, tt, th / 2), P(rm, tt, th / 2)],
                 sg * Vector((-math.sin(am), 0, math.cos(am))))
    bmesh.ops.remove_doubles(p, verts=p.verts[:], dist=0.0005)
    commit(p, kind)


# ----------------------------- THE 14 PROPS ---------------------------------
def build_hoop(rng):
    box((1.0, 1.0, 0.24), (0, 0, 0.12), YELLOW, bevel=0.05, drop=("-Z",))
    box((0.62, 0.62, 0.50), (0, 0.1, 0.47), YELLOW, bevel=0.08, drop=("-Z",))
    pipe([(0, 0.1, 0.70), (0, 0.1, 2.05), (0, -0.2, 2.5)], [0.11, 0.10, 0.10], 6, BLUE)
    box((1.4, 0.12, 1.0), (0, -0.28, 2.85), lambda f: BACKBOARD if f.normal.y < -0.9 else WHITE)   # red square is painted
    zr, yr, R = 2.55, -0.80, 0.34
    box((0.2, 0.2, 0.06), (0, -0.42, zr), ORANGE)
    for hint, r0, z0, r1, z1 in (("up", R - 0.05, zr + 0.03, R + 0.02, zr + 0.03), ("down", R - 0.05, zr - 0.03, R + 0.02, zr - 0.03),
                                 ("out", R + 0.02, zr - 0.03, R + 0.02, zr + 0.03), ("in", R - 0.05, zr - 0.03, R - 0.05, zr + 0.03)):
        commit(ring_band(r0, z0, r1, z1, 8, hint, 0, yr), ORANGE)
    commit(ring_band(R - 0.05, zr - 0.03, 0.08, zr - 0.80, 8, "out", 0, yr), NET)                   # net is painted, 2 layers
    commit(ring_band(R - 0.07, zr - 0.03, 0.07, zr - 0.78, 8, "in", 0, yr), NET)
    commit(ico(2), BALLK, Matrix.Translation((0.78, -0.5, 0.3)) @ Matrix.Diagonal((0.3, 0.3, 0.3, 1)), smooth=True)


def build_statue(rng):
    p = loft([rect_ring(0, 0, 0, 1.8, 1.5), rect_ring(0, 0, 0.5, 1.5, 1.2)])
    kill(p, lambda f: f.normal.z < -0.9)
    commit(p, STONE)
    box((0.8, 0.05, 0.24), (0, -0.70, 0.25), lambda f: PLATE if f.normal.y < -0.8 else BRONZE, rot=(-0.29, 0, 0))
    for s in (-1, 1):
        box((0.24, 0.34, 0.14), (s * 0.2, -0.04, 0.57), BRONZE, bevel=0.04, drop=("-Z",))
        cyl(s * 0.2, 0, 0.62, 0.82, 0.07, 0.07, 6, BRONZE, caps="")
        pipe([(s * 0.36, 0, 1.28), (s * 0.62, 0.02, 1.14), (s * 0.44, -0.04, 0.95)], [0.075, 0.07, 0.075], 5, BRONZE)
        commit(tube((s * 0.52, 0, 1.88), (s * 0.64, 0, 1.88), 0.19, 8), lambda f: TEAL if abs(f.normal.x) > 0.9 else BRONZE, smooth=True)
    sphere(0, 0, 1.12, 0.42, 0.40, BRONZE, 8, 5)
    ngon([(0.2 * math.cos(2 * math.pi * i / 8), -0.425, 1.12 + 0.2 * math.sin(2 * math.pi * i / 8)) for i in range(8)], (0, -1, 0), GEAR)
    cyl(0, 0, 1.44, 1.53, 0.2, 0.2, 8, DARK, caps="")
    box((1.05, 0.8, 0.74), (0, 0, 1.88), BRONZE, bevel=0.07)
    ngon([(-0.45, -0.41, 1.58), (0.45, -0.41, 1.58), (0.45, -0.41, 2.18), (-0.45, -0.41, 2.18)], (0, -1, 0), ROBOFACE)   # painted face
    commit(tube((-0.25, 0, 2.25), (-0.3, 0, 2.62), 0.025, 4), GREY)
    sphere(-0.31, 0, 2.7, 0.09, 0.09, GOLD, 6, 4)


def build_balloon(rng):
    box((1.7, 1.7, 0.1), (0, 0, 0.05), DARK, drop=("-Z",))
    box((1.55, 1.55, 0.85), (0, 0, 0.52), WICKER, drop=("-Z", "+Z"))
    box((1.72, 1.72, 0.16), (0, 0, 1.0), BROWN, bevel=0.04)
    for x, y in ((-0.5, -0.9), (0.5, -0.9), (-0.9, 0.4), (0.9, -0.4), (0.9, 0.5), (-0.4, 0.9)):
        blob(rng, x, y, 0.72, 0.16, 0.14, 0.24, SACK)
    for sx in (-1, 1):
        for sy in (-1, 1):
            commit(tube((sx * 0.75, sy * 0.75, 1.05), (sx * 0.62, sy * 0.62, 2.36), 0.05, 4), BROWN)
    commit(ring_band(0.92, 2.30, 0.92, 2.42, 10, "out"), DARK)
    commit(ring_band(0.88, 2.30, 0.88, 2.42, 10, "in"), DARK)
    box((1.8, 0.06, 0.06), (0, 0, 2.36), DARK)
    box((0.4, 0.3, 0.25), (0, 0, 1.86), GOLD)
    cyl(0, 0, 1.98, 2.36, 0.14, 0.14, 6, BURNER)                                # glowing burner (emissive)
    commit(ring_band(1.0, 2.75, 1.08, 2.38, 12, "out"), ORANGE)
    commit(ring_band(0.97, 2.75, 1.05, 2.38, 12, "in"), ORANGE)
    p = lathe([(0, 0.95), (0.45, 1.5), (1.3, 2.2), (2.3, 2.45), (3.2, 2.1), (3.85, 1.3), (4.2, 0.3)], 0, 0, 2.7, 12)
    commit(p, lambda f: DARK if f.normal.z < -0.9 else BALLOON, smooth=True)   # 12 painted gores


def build_bench(rng):
    for s in (-1, 1):
        x = s * 0.78
        box((0.14, 0.22, 0.5), (x, -0.26, 0.25), BLUE, drop=("-Z",))
        box((0.14, 0.16, 1.15), (x, 0.26, 0.575), BLUE, rot=(-0.12, 0, 0), drop=("-Z",))
        box((0.2, 0.3, 0.1), (x, -0.26, 0.05), BLUE, drop=("-Z",))
        box((0.2, 0.26, 0.1), (x, 0.3, 0.05), BLUE, drop=("-Z",))
        box((0.13, 0.62, 0.08), (x, 0.0, 0.74), BLUE)
        commit(tube((x - 0.08, -0.33, 0.70), (x + 0.08, -0.33, 0.70), 0.11, 6), BLUE, smooth=True)
        commit(tube((x - 0.08, 0.36, 1.18), (x + 0.08, 0.36, 1.18), 0.11, 6), BLUE, smooth=True)
    for i in range(3):
        box((1.75, 0.19, 0.07), (0, -0.3 + i * 0.21, 0.53), WOODY)
        box((1.75, 0.06, 0.2), (0, 0.185 + 0.0276 * i, 0.72 + i * 0.23), WOODY, rot=(-0.12, 0, 0))


def build_carousel(rng):
    cyl(0, 0, 0, 0.18, 0.55, 0.5, 8, DARK, caps="")
    p = lathe([(0.18, 1.5), (0.30, 1.5)], 0, 0, 0, 16)
    kill(p, lambda f: f.normal.z < -0.9)
    commit(p, lambda f: CAROUSEL if f.normal.z > 0.9 else YELLOW)               # 8 painted sectors
    solid([(0.30, 0.18), (1.0, 0.18), (1.0, 0.23), (1.12, 0.23), (1.22, 0.16), (1.27, 0.03)], 0, 0, 0, 8, DARK)
    for i, c in enumerate((BLUE, YELLOW, RED, GREEN, YELLOW, RED)):
        a = 2 * math.pi * i / 6 + 0.26
        dx, dy = math.cos(a), math.sin(a)
        pipe([(dx * 0.2, dy * 0.2, 1.06), (dx * 1.05, dy * 1.05, 1.06), (dx * 1.27, dy * 1.27, 0.92), (dx * 1.27, dy * 1.27, 0.30)],
             0.055, 5, c)


def build_slide(rng):
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(sx * 0.75, sy * 0.75, 0, 3.0, 0.11, 0.11, 6, BLUE, caps="")
            solid([(0, 0.21), (0.16, 0.21), (0.3, 0.13)], sx * 0.75, sy * 0.75, 0, 6, BLUE)
    box((1.75, 1.75, 0.14), (0, 0, 1.3), WOODB)
    commit(loft([rect_ring(0, 0, 2.95, 2.2, 2.2), rect_ring(0, 0, 3.9, 0.06, 0.06)]), RED)
    box((1.4, 0.07, 0.07), (0, 0.75, 1.95), GREEN)
    box((0.07, 1.4, 0.07), (-0.75, 0, 1.95), GREEN)
    for i in (-1, 0, 1):
        box((0.07, 0.07, 0.55), (i * 0.4, 0.75, 1.65), GREEN, drop=("-Z", "+Z"))
        box((0.07, 0.07, 0.55), (-0.75, i * 0.4, 1.65), GREEN, drop=("-Z", "+Z"))
    path = [(0.85, 1.37), (1.5, 1.2), (2.4, 0.55), (3.1, 0.28), (3.7, 0.28)]    # chute: U profile, 2 layers
    prof = lambda x, z: [Vector((x, -0.42, z + 0.2)), Vector((x, -0.34, z)), Vector((x, 0.34, z)), Vector((x, 0.42, z + 0.2))]
    p = bmesh.new()
    for (xa, za), (xb, zb) in zip(path, path[1:]):
        a, b = prof(xa, za), prof(xb, zb)
        for k, n in enumerate((Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((0, -1, 0)))):
            q = [a[k], a[k + 1], b[k + 1], b[k]]
            poly(p, q, n)
            poly(p, [v - n * 0.03 for v in q], -n)
    commit(p, YELLOW)
    box((0.3, 0.5, 0.26), (3.4, 0, 0.13), YELLOW, drop=("-Z", "+Z"))
    for s in (-1, 1):
        commit(tube((s * 0.3, -0.88, 1.3), (s * 0.3, -1.7, 0.02), 0.04, 4), GREEN)
    for i in range(5):
        t = (i + 0.5) / 5
        box((0.72, 0.2, 0.06), (0, -0.88 - 0.82 * t, 1.3 - 1.28 * t), GREEN)


def build_cart(rng):
    box((1.5, 0.9, 0.6), (0, 0, 0.75), lambda f: PANEL if abs(f.normal.y) > 0.9 else RED, drop=("-Z", "+Z"))
    box((1.58, 0.98, 0.08), (0, 0, 0.42), GREY)
    box((1.66, 1.04, 0.1), (0, 0, 1.1), GREY)
    for sy in (-1, 1):
        box((0.12, 0.12, 0.4), (-0.6, sy * 0.3, 0.2), YELLOW, drop=("-Z", "+Z"))
        wheel(0.35, sy * 0.58, 0.34, 0.34, 0.2, 10)
    pipe([(-0.75, 0, 0.85), (-1.0, 0, 0.85), (-1.2, 0, 1.0), (-1.45, 0, 1.0)], 0.045, 5, DARK)
    box((0.8, 0.7, 0.5), (0.3, 0, 1.4), CREAM, drop=("-Z", "+Z"))
    blob(rng, 0.3, 0, 1.70, 0.47, 0.41, 0.38, POPCORN, sub=2)                    # popcorn is painted
    for x in (-0.74, 0.74):
        for y in (-0.44, 0.44):
            cyl(x, y, 1.15, 2.0, 0.045, 0.045, 5, CREAM, caps="")
    awning(-0.95, 0.95, 0.62, 2.0, 2.35, 0.14)


def build_fountain(rng):
    commit(ring_band(2.0, 0.0, 2.0, 0.22, 16, "out"), STONE)
    commit(ring_band(2.0, 0.22, 2.0, 0.40, 16, "out"), TILEB)                   # blue tiles are painted
    commit(ring_band(2.05, 0.40, 2.05, 0.58, 16, "out"), STONE)
    commit(ring_band(2.05, 0.58, 1.68, 0.58, 16, "up"), STONE)
    commit(ring_band(1.68, 0.44, 1.68, 0.58, 16, "in"), TILEB)
    disc(0, 0, 0.44, 1.68, 16, WATER)
    solid([(0.44, 0.55), (0.56, 0.55), (0.56, 0.4), (0.68, 0.32), (1.0, 0.46), (1.3, 0.3), (1.46, 0.2), (1.52, 0.3)], 0, 0, 0, 8, WHITE, caps="")
    solid([(1.52, 0.28), (1.78, 0.92), (1.88, 0.98)], 0, 0, 0, 10, YELLOW, caps="")
    commit(ring_band(0.98, 1.88, 0.84, 1.88, 10, "up"), YELLOW)
    commit(ring_band(0.84, 1.80, 0.84, 1.88, 10, "in"), YELLOW)
    disc(0, 0, 1.80, 0.84, 10, WATER)
    cyl(0, 0, 1.8, 2.14, 0.07, 0.07, 6, GREY, caps="")
    gear(0, 0, 2.5, 0.40, 0.12, RED)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        dx, dy = math.cos(a), math.sin(a)
        pipe([(dx * rr, dy * rr, z) for rr, z in ((0.75, 1.86), (1.0, 2.15), (1.25, 1.9), (1.38, 1.2), (1.42, 0.46))], 0.07, 4, JET)


def build_candy(rng):
    box((2.6, 1.0, 0.95), (0, 0, 0.475), BOARDS, drop=("-Z", "+Z"))
    ngon([(-0.5, -0.515, 0.22), (0.5, -0.515, 0.22), (0.5, -0.515, 0.76), (-0.5, -0.515, 0.76)], (0, -1, 0), SIGN)
    box((2.9, 1.25, 0.1), (0, 0, 1.0), WOODW)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box((0.13, 0.13, 1.2), (sx * 1.3, sy * 0.5, 1.65), WOODW, drop=("-Z", "+Z"))
    awning(-1.6, 1.6, 0.8, 2.25, 2.65, 0.2)
    for i, k in enumerate((JAR_P, JAR_O, JAR_C)):                               # jar contents are painted
        x, z = -0.85 + i * 0.5, 1.05
        p = lathe([(0, 0.17), (0.30, 0.20), (0.36, 0.12), (0.42, 0.14), (0.50, 0.03)], x, -0.15, z, 6)
        kill(p, lambda f: f.normal.z < -0.9)
        commit(p, lambda f, k=k, z=z: k if face_center(f).z < z + 0.2 and abs(f.normal.z) < 0.5 else GREY, smooth=True)
    box((0.6, 0.4, 0.04), (0.75, -0.15, 1.07), lambda f: CUPC if f.normal.z > 0.9 else GREY)
    box((0.5, 0.5, 0.45), (1.95, 0, 0.225), ORANGE, drop=("-Z",))
    for dx, h, rad in ((-0.12, 1.2, 0.2), (0.0, 1.75, 0.34), (0.13, 1.35, 0.22)):
        x = 1.95 + dx * 2.2
        commit(tube((1.95 + dx, 0, 0.45), (x, 0, h), 0.025, 4), CREAM)
        commit(tube((x, -0.05, h + rad * 0.8), (x, 0.05, h + rad * 0.8), rad, 10), lambda f: LOLLI if abs(f.normal.y) > 0.9 else RED, smooth=True)


def build_lamp(rng):
    solid([(0, 0.62), (0.1, 0.62), (0.1, 0.5), (0.2, 0.5), (0.2, 0.38), (0.32, 0.38), (0.42, 0.17), (0.95, 0.15)], 0, 0, 0, 8, NAVY, caps="")
    solid([(0.93, 0.15), (0.95, 0.21), (1.1, 0.21), (1.12, 0.15)], 0, 0, 0, 8, YELLOW, caps="")
    solid([(1.12, 0.15), (1.6, 0.12), (1.68, 0.2), (1.78, 0.2)], 0, 0, 0, 8, NAVY)
    sphere(0, 0, 2.05, 0.32, 0.32, GLOW, 8, 5)                                  # emissive globe
    solid([(0, 0.36), (0.06, 0.36), (0.2, 0.24), (0.27, 0.07), (0.33, 0.05)], 0, 0, 2.22, 8, RED)


def build_bus(rng):
    def body(f):
        n = f.normal
        return BUSSIDE if abs(n.y) > 0.9 else BUSWIND if n.x < -0.9 else BUSBACK if n.x > 0.9 else YELLOW
    box((3.0, 1.5, 1.55), (0.6, 0, 1.225), body, bevel=0.1)                     # windows and stripe are painted
    box((0.95, 1.4, 0.75), (-1.33, 0, 0.825), lambda f: BUSGRILLE if f.normal.x < -0.9 else YELLOW, bevel=0.08, drop=("+X",))
    box((0.14, 1.5, 0.16), (-1.85, 0, 0.5), GREY)
    box((0.12, 1.5, 0.16), (2.14, 0, 0.5), GREY)
    for x in (-1.25, 1.35):
        for sy in (-1, 1):
            wheel(x, sy * 0.68, 0.36, 0.36, 0.24, 8)


def build_podium(rng):
    for x, h, ks, kp in ((-0.92, 0.6, STAR_R, PLAIN_R), (0, 0.95, STAR_B, PLAIN_B), (0.92, 0.42, STAR_G, PLAIN_G)):
        box((0.92, 0.92, h), (x, 0, h / 2), lambda f, ks=ks, kp=kp: ks if f.normal.y < -0.9 else kp, drop=("-Z",))
    solid([(0, 0.22), (0.05, 0.22), (0.1, 0.1), (0.2, 0.06), (0.3, 0.1), (0.4, 0.24), (0.78, 0.32), (0.82, 0.34)], 0, 0, 0.95, 8, GOLD, caps="")
    commit(ring_band(0.34, 1.77, 0.27, 1.77, 8, "up"), GOLD)
    commit(ring_band(0.27, 1.70, 0.27, 1.77, 8, "in"), BRONZE)
    disc(0, 0, 1.70, 0.27, 8, BRONZE)
    for s in (-1, 1):
        pipe([(s * 0.3, 0, 1.66), (s * 0.52, 0, 1.66), (s * 0.52, 0, 1.42), (s * 0.27, 0, 1.34)], 0.035, 4, GOLD)
    for x, y in ((0.78, -0.2), (1.08, -0.05)):
        p = lathe([(0.42, 0.17), (0.46, 0.17)], x, y, 0, 8)
        kill(p, lambda f: f.normal.z < -0.9)
        commit(p, lambda f: MEDAL if f.normal.z > 0.9 else GOLD)
        box((0.1, 0.3, 0.02), (x, y + 0.28, 0.43), BLUE)


def build_apple_tree(rng):
    mound(rng, 0, 0, 1.0, 1.0, 0.16, 6, GRASS)
    pipe([(0, 0, 0.1), (0.03, 0, 0.6), (0, 0, 1.2)], [0.22, 0.17, 0.15], 4, TRUNK)
    for s in (-1, 1):
        pipe([(s * 0.05, 0, 0.75), (s * 0.42, 0, 0.98), (s * 0.58, 0, 1.25)], [0.09, 0.08, 0.07], 4, TRUNK)
    for x, y, z, rad in ((0, -0.25, 1.75, 0.62), (-0.6, 0.05, 1.6, 0.5), (0.62, 0.1, 1.55, 0.5), (0.05, 0.3, 2.25, 0.62),
                         (-0.45, 0.35, 2.1, 0.45)):
        sphere(x, y, z, rad, rad * 0.92, FOLIAGE, 6, 4)
    for x, y, z in ((-0.42, -0.62, 1.95), (0.62, -0.42, 1.8), (-0.45, -0.5, 0.2)):
        blob(rng, x, y, z, 0.14, 0.14, 0.14, RED)


def build_autumn_tree(rng):
    mound(rng, 0, 0, 1.15, 1.15, 0.18, 8, GRASS)
    pipe([(0, 0, 0.12), (0.12, 0, 0.6), (-0.02, 0, 1.1), (0.1, 0, 1.6), (0.05, 0, 2.1)], [0.2, 0.15, 0.13, 0.1, 0.08], 5, TRUNK)
    pipe([(0.0, 0, 1.15), (-0.3, 0, 1.3), (-0.45, 0, 1.5)], 0.05, 4, TRUNK)
    pipe([(0.1, 0, 1.3), (0.45, 0, 1.4), (0.6, 0, 1.5)], 0.05, 4, TRUNK)
    for x, y, z, rx, rz, k in ((-0.5, 0, 1.75, 0.7, 0.42, AUT_R), (0.62, 0.05, 1.6, 0.52, 0.32, AUT_R),
                               (0.45, -0.1, 2.15, 0.62, 0.36, AUT_Y), (-0.05, 0.05, 2.55, 0.75, 0.45, AUT_O)):
        sphere(x, y, z, rx, rz, k, 6, 4)
    blob(rng, -0.5, -0.45, 0.2, 0.16, 0.13, 0.1, GREY)
    blob(rng, 0.45, -0.4, 0.19, 0.24, 0.2, 0.07, ORANGE)


# ----------------------------- SCENE HELPERS --------------------------------
def prepare_collection():
    if bpy.context.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    col = bpy.data.collections.get(COLLECTION)
    if col is None:
        col = bpy.data.collections.new(COLLECTION)
        bpy.context.scene.collection.children.link(col)
    for ob in list(col.objects):          # only this collection is cleared
        data = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        if data and data.users == 0:
            bpy.data.meshes.remove(data)
    return col


MATERIAL = None
CURSOR_X = 0.0


def finish(col, name):
    """Turn the current bmesh into an object: origin = centre of the base."""
    global MATERIAL, CURSOR_X
    xs, ys, zs = zip(*[v.co for v in BM.verts])
    off = Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(zs)))
    for v in BM.verts:
        v.co -= off
    limit = math.radians(50)              # = Shade Auto Smooth 50 deg
    for e in BM.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > limit:
            e.smooth = False
    me = bpy.data.meshes.new(name)
    BM.to_mesh(me)
    BM.free()
    if MATERIAL is None:
        MATERIAL = make_material()        # painted once, shared by all props
    me.materials.append(MATERIAL)
    if hasattr(me, "use_auto_smooth"):    # Blender 4.0 only
        me.use_auto_smooth = True
        me.auto_smooth_angle = math.pi
    me.update()
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    width = max(xs) - min(xs)
    ob.location = (CURSOR_X + width / 2, 0, 0)        # layout only; mesh origin stays at its base
    CURSOR_X += width + GAP
    me.calc_loop_triangles()
    tris = len(me.loop_triangles)
    print("%s %-22s %4d tris (budget %d)" % ("OK  " if tris <= BUDGET[name] else "OVER", name, tris, BUDGET[name]))
    return ob


def main():
    col = prepare_collection()
    props = []
    for name, fn in (("SM_School_BasketballHoop", build_hoop), ("SM_School_RobotStatue", build_statue),
                     ("SM_School_HotAirBalloon", build_balloon), ("SM_School_Bench", build_bench),
                     ("SM_School_MerryGoRound", build_carousel), ("SM_School_Slide", build_slide),
                     ("SM_School_PopcornCart", build_cart), ("SM_School_Fountain", build_fountain),
                     ("SM_School_CandyStall", build_candy), ("SM_School_StreetLamp", build_lamp),
                     ("SM_School_Bus", build_bus), ("SM_School_Podium", build_podium),
                     ("SM_School_AppleTree", build_apple_tree), ("SM_School_AutumnTree", build_autumn_tree)):
        begin()
        fn(random.Random(SEED + len(props)))
        props.append(finish(col, name))
    return props


props = main()


# ----------------------------- QUICK EXPORT ---------------------------------
# Save the .blend first (files go next to it), then uncomment the last line.
# Every prop is exported to its own file with the origin at (0,0,0).
def export_all(objs, fmt="GLB"):
    folder = bpy.path.abspath("//")
    for n in (TEX_NAME + "_BaseColor", TEX_NAME + "_Emissive"):
        img = bpy.data.images.get(n)
        if img:
            img.filepath_raw = folder + n + ".png"
            img.file_format = 'PNG'
            img.save()
    for obj in objs:
        for o in bpy.context.view_layer.objects:
            if o is not None:
                o.select_set(False)
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        keep = obj.location.copy()
        obj.location = (0, 0, 0)
        if fmt == "FBX":      # Unreal / Unity
            bpy.ops.export_scene.fbx(filepath=folder + obj.name + ".fbx", use_selection=True,
                                     object_types={'MESH'}, mesh_smooth_type='FACE',
                                     use_triangles=True, apply_scale_options='FBX_SCALE_ALL',
                                     axis_forward='-Z', axis_up='Y', bake_anim=False,
                                     path_mode='COPY', embed_textures=True)
        else:                 # GLB: Godot / web / Roblox (textures are embedded)
            bpy.ops.export_scene.gltf(filepath=folder + obj.name + ".glb", export_format='GLB',
                                      use_selection=True, export_apply=True)
        obj.location = keep
    print("Exported to", folder)


# export_all(props, "GLB")
# export_all(props, "FBX")
