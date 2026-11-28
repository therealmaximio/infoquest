#!/usr/bin/env python3
"""
===============================================================================
  INFOQUEST HD  ·  K-KART-M  ("Гонка знань" — Karting 3D Asset Pack)
  Blender 4.5 LTS  |  Headless: blender -b --factory-startup -P kart_models.py
===============================================================================
  Set:       Kart  (Collection: COL_Kart)
  Material:  MAT_Kart_Atlas  (Base Color: T_Kart_BC, Emission: T_Kart_E)
  Atlas:     2048 x 2048 px (procedural numpy, zero external files/network)
  Tint Band: Horizontal neutral band V in [0.875, 1.000] (top 256 px of atlas,
             Blender V=0 is bottom, V=1 is top) — used for dynamic team/lane
             recoloring (chassis body, answer arch frame/sign, tire collar,
             bot helmet shell).
  Axes:      Blender Z-up, facade -Y -> Game Y-up, facade -Z via iqa_export.py.
  SEED:      20261129

  Objects (11 models x 3 explicit LODs = 33 SM_Kart_* meshes):
    1. SM_Kart_Chassis_LOD0/1/2       — Toy racing kart monocoque body (tintable)
    2. SM_Kart_Wheel_LOD0/1/2         — Movable racing wheel (origin at hub, R=0.34m)
    3. SM_Kart_SteeringWheel_LOD0/1/2 — Movable steering wheel (origin at hub)
    4. SM_Kart_StartGate_LOD0/1/2     — 12.6m Start/Finish gantry + glowing lights
    5. SM_Kart_AnswerGate_LOD0/1/2    — 12.6m Track-wide Answer Gate gantry
    6. SM_Kart_AnswerArch_LOD0/1/2    — 3.0m Single-lane Answer Arch (tintable + LED)
    7. SM_Kart_BoostPad_LOD0/1/2      — Glowing turbo chevron boost pad
    8. SM_Kart_HazardPad_LOD0/1/2     — Virus-glitch oil skid puddle (glowing)
    9. SM_Kart_TireBarrier_LOD0/1/2   — Trackside twin stacked tire barrier
   10. SM_Kart_Cone_LOD0/1/2          — Racing traffic cone
   11. SM_Kart_BotHelmet_LOD0/1/2     — Chibi racing helmet for bot drivers (tintable)
===============================================================================
"""

import math
import os
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Matrix, Euler

# ------------------------------- SETTINGS ------------------------------------
COLLECTION_NAME = "COL_Kart"
MAT_NAME = "MAT_Kart_Atlas"
TEX_BC_NAME = "T_Kart_BC"
TEX_E_NAME = "T_Kart_E"
ATLAS_SIZE = 2048
SEED = 20261129

# Optional color theme override via env var KART_TINT_COLOR:
#   "tint" (default neutral white/grey tint band per tz-modeli.md §2.4),
#   "red" (#E63329), "blue" (#216BDB), "yellow" (#FCC21A), "orange" (#FF922B)
TINT_PRESETS = {
    "tint":   (0.95, 0.96, 0.98),   # neutral light grey-white for runtime tinting
    "red":    (0.90, 0.20, 0.16),   # Hero School Red #E63329
    "blue":   (0.13, 0.42, 0.86),   # Cyber Blue #216BDB
    "yellow": (0.99, 0.76, 0.10),   # Turbo Gold #FCC21A
    "orange": (1.00, 0.57, 0.17),   # Bot Orange #FF922B
}
TINT_MODE = os.environ.get("KART_TINT_COLOR", "tint").strip().lower()
TINT_RGB = TINT_PRESETS.get(TINT_MODE, TINT_PRESETS["tint"])

# Exact mount coordinates in Blender space (Z-up, facade -Y), matching mg_kart.js:
#   Wheels (R=0.34m, W=0.30m): FL(+0.85,-0.78,0.34), FR(-0.85,-0.78,0.34),
#                              RL(+0.85,+0.80,0.34), RR(-0.85,+0.80,0.34)
#   Steering wheel pivot:      (0.0, -0.04, 0.90), tilt 34 deg toward driver (+Y)
#   Bit seated position:       (0.0, +0.45, 0.28), legs -83 deg, arms -60 deg

# -------------------------- ATLAS LAYOUT (2048x2048) -------------------------
# Note: in numpy image array A[y, x], y=0 is TOP of image (Blender V=1.0),
# y=ATLAS_SIZE-1 is BOTTOM (Blender V=0.0).
#
# Band 0 (y:   0..256,   V: [0.875, 1.000]) -> TINT BAND (full-width neutral painted metal + gloss highlight + subtle stripe)
# Band 1 (y: 256..512,   V: [0.750, 0.875]) -> Checkered racing banner (black & white crisp grid with subtle shading)
# Band 2 (y: 512..768,   V: [0.625, 0.750]) -> Boost Pad top (dark brushed metal + 3 glowing cyan-gold chevron arrows)
# Band 3 (y: 768..1024,  V: [0.500, 0.625]) -> Hazard Pad top (deep glossy purple-black oil + glowing violet glitch pixels & bubbles)
# Band 4 (y:1024..1280,  V: [0.375, 0.500]) -> Racing Cone stripes (vivid safety orange + twin reflective white bands)
# Band 5 (y:1280..1536,  V: [0.250, 0.375]) -> Swatch row A (8 blocks x 256px):
#     0: Dark Carbon / Chassis Frame       (#232834)
#     1: Tire Rubber (matte charcoal+tread)(#1D2028)
#     2: Bright Alloy / Chrome Rim         (#DDE4EE)
#     3: Seat Cushion Charcoal+Stitch      (#2E3444)
#     4: White Trim / Gantry Steel         (#ECEFF5)
#     5: Red Accent / Spoiler / Brake      (#E63329)
#     6: Cyber Blue Accent / Trim          (#216BDB)
#     7: Visor Dark Glass + Cyan Sheen     (#14243D + subtle cyan E)
# Band 6 (y:1536..1792,  V: [0.125, 0.250]) -> Swatch row B (8 blocks x 256px, Emissive & Special):
#     0: Headlight Warm-White Glow (E)     (#FFF8DC)
#     1: Taillight / Red Start Lamp (E)    (#FF3B30)
#     2: Yellow Start Lamp / Gold Glow (E) (#FFD43B)
#     3: Green Go Lamp / Emerald Glow (E)  (#2EE66B)
#     4: Cyan LED Strip / Turbo Ring (E)   (#38E8FF)
#     5: Purple Virus Glitch Glow (E)      (#A855F7)
#     6: Tire Red/White Barrier Collar     (red + white stripe)
#     7: White Racing Stripe on Dark Metal (number plate / sidepod panel)
# Band 7 (y:1792..2048,  V: [0.000, 0.125]) -> Tire Sidewall Ring + Rim Radial Pattern (left half) & Exhaust/Metal Grate (right half)

# UV helper: returns (u0, v0, u1, v1) in Blender UV coords (v=0 bottom, v=1 top)
def px_rect_uv(x0, y0, x1, y1, pad=4):
    s = float(ATLAS_SIZE)
    u0 = (x0 + pad) / s
    u1 = (x1 - pad) / s
    v1 = 1.0 - (y0 + pad) / s
    v0 = 1.0 - (y1 - pad) / s
    return (u0, v0, u1, v1)


UV_TINT        = px_rect_uv(0,    0,    2048, 256,  pad=8)
UV_CHECKER     = px_rect_uv(0,    256,  2048, 512,  pad=4)
UV_BOOST_TOP   = px_rect_uv(64,   512,  1984, 768,  pad=4)
UV_HAZARD_TOP  = px_rect_uv(64,   768,  1984, 1024, pad=4)
UV_CONE_BODY   = px_rect_uv(0,    1024, 2048, 1280, pad=4)

# Band 5 swatches (row A)
UV_CARBON      = px_rect_uv(0,    1280, 256,  1536, pad=12)
UV_RUBBER      = px_rect_uv(256,  1280, 512,  1536, pad=12)
UV_ALLOY       = px_rect_uv(512,  1280, 768,  1536, pad=12)
UV_SEAT        = px_rect_uv(768,  1280, 1024, 1536, pad=12)
UV_WHITE_STEEL = px_rect_uv(1024, 1280, 1280, 1536, pad=12)
UV_RED_ACCENT  = px_rect_uv(1280, 1280, 1536, 1536, pad=12)
UV_BLUE_ACCENT = px_rect_uv(1536, 1280, 1792, 1536, pad=12)
UV_VISOR       = px_rect_uv(1792, 1280, 2048, 1536, pad=12)

# Band 6 swatches (row B - Emissive & Special)
UV_GLOW_HEAD   = px_rect_uv(0,    1536, 256,  1792, pad=12)
UV_GLOW_RED    = px_rect_uv(256,  1536, 512,  1792, pad=12)
UV_GLOW_YELLOW = px_rect_uv(512,  1536, 768,  1792, pad=12)
UV_GLOW_GREEN  = px_rect_uv(768,  1536, 1024, 1792, pad=12)
UV_GLOW_CYAN   = px_rect_uv(1024, 1536, 1280, 1792, pad=12)
UV_GLOW_PURPLE = px_rect_uv(1280, 1536, 1536, 1792, pad=12)
UV_TIRE_STRIPE = px_rect_uv(1536, 1536, 1792, 1792, pad=8)
UV_SIDEPOD     = px_rect_uv(1792, 1536, 2048, 1792, pad=8)

# Band 7
UV_TIRE_FACE   = px_rect_uv(0,    1792, 1024, 2048, pad=4)
UV_GRATE       = px_rect_uv(1024, 1792, 2048, 2048, pad=8)


def srgb_to_linear_arr(arr):
    a = np.clip(arr, 0.0, 1.0)
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def paint_atlas(seed=SEED, tint_rgb=TINT_RGB):
    """Generates crisp 2048x2048 stylized Base Color and Emission atlases (sRGB float32)."""
    rng = np.random.default_rng(seed)
    S = ATLAS_SIZE
    A = np.full((S, S, 3), 0.18, dtype=np.float32)
    E = np.zeros((S, S, 3), dtype=np.float32)

    def c3(*rgb):
        return np.array(rgb, dtype=np.float32)

    def soft_noise(h, w, step=16):
        gh, gw = max(2, h // step + 2), max(2, w // step + 2)
        g = rng.random((gh, gw)).astype(np.float32)
        yy = np.linspace(0, gh - 2, h, dtype=np.float32)
        xx = np.linspace(0, gw - 2, w, dtype=np.float32)
        y0 = np.floor(yy).astype(int)
        x0 = np.floor(xx).astype(int)
        fy = (yy - y0)[:, None]
        fx = (xx - x0)[None, :]
        fy = fy * fy * (3.0 - 2.0 * fy)
        fx = fx * fx * (3.0 - 2.0 * fx)
        top = g[y0][:, x0] * (1.0 - fx) + g[y0][:, x0 + 1] * fx
        bot = g[y0 + 1][:, x0] * (1.0 - fx) + g[y0 + 1][:, x0 + 1] * fx
        return (top * (1.0 - fy) + bot * fy)[..., None]

    # ---- Band 0 (y: 0..256): TINT BAND (full-width neutral/colored stylized paint) ----
    h0 = 256
    yy0 = np.linspace(0.0, 1.0, h0, dtype=np.float32)[:, None, None]
    # Bright glossy top fading slightly into warm shadow at bottom (baked cartoon AO)
    grad0 = 1.06 - 0.22 * yy0
    # Soft specular band near upper third for toy-car sheen
    spec0 = 0.09 * np.exp(-((yy0 - 0.22) / 0.11) ** 2)
    n0 = (soft_noise(h0, S, 32) - 0.5) * 0.025
    base0 = np.clip(c3(*tint_rgb) * grad0 + spec0 + n0, 0.0, 1.0)
    # Subtle panel seam near bottom edge
    base0[218:226, :, :] *= 0.84
    A[0:256, :] = base0

    # ---- Band 1 (y: 256..512): CHECKERED RACING BANNER ----
    ch_h, ch_w = 256, S
    cy, cx = np.mgrid[0:ch_h, 0:ch_w]
    cell = 64
    chk = ((cy // cell) + (cx // cell)) % 2
    chk_col = np.where(chk[..., None] == 0, c3(0.96, 0.97, 0.99), c3(0.11, 0.13, 0.18))
    # Subtle top-to-bottom shading + racing border stripes (red/yellow accent edge)
    chk_grad = (1.03 - 0.14 * (cy / float(ch_h)))[..., None]
    chk_img = np.clip(chk_col * chk_grad, 0.0, 1.0)
    chk_img[0:18, :] = c3(0.90, 0.20, 0.16)
    chk_img[238:256, :] = c3(0.99, 0.76, 0.10)
    A[256:512, :] = chk_img

    # ---- Band 2 (y: 512..768): BOOST PAD TOP (3 glowing chevrons) ----
    bh, bw = 256, S
    by, bx = np.mgrid[0:bh, 0:bw]
    u = bx / float(bw)   # along pad length (0..1) -> maps across pad
    v = by / float(bh)   # across pad width (0..1)
    # Brushed dark tech plate
    plate = c3(0.14, 0.17, 0.24) * (0.94 + 0.10 * soft_noise(bh, bw, 12))
    # Diagonal metallic hazard trim along v borders
    border = (v < 0.09) | (v > 0.91)
    stripe = (((bx + by) // 36) % 2 == 0)
    plate = np.where((border & stripe)[..., None], c3(0.99, 0.76, 0.10), plate)
    plate = np.where((border & (~stripe))[..., None], c3(0.12, 0.14, 0.19), plate)
    # 3 crisp chevrons pointing toward u=0 (front -Y)
    emit_b = np.zeros((bh, bw, 3), dtype=np.float32)
    dv = np.abs(v - 0.5)  # 0 at center, 0.5 at edge
    for ci, u_tip in enumerate((0.18, 0.45, 0.72)):
        # Chevron shape: u - u_tip - 0.24*dv in [0, 0.11] and dv < 0.37
        d_chev = u - (u_tip + 0.24 * dv)
        in_chev = (d_chev >= 0.0) & (d_chev <= 0.115) & (dv <= 0.37)
        in_core = (d_chev >= 0.025) & (d_chev <= 0.09) & (dv <= 0.33)
        # Outer halo
        halo = np.exp(-((np.maximum(0.0, np.abs(d_chev - 0.057) - 0.057)) / 0.03) ** 2) * (dv <= 0.41)
        col_c = c3(0.15, 0.92, 1.00) if ci != 1 else c3(1.00, 0.88, 0.20)
        plate = np.where(in_chev[..., None], col_c, plate)
        plate = np.where(in_core[..., None], c3(0.92, 1.00, 1.00), plate)
        emit_b = np.maximum(emit_b, col_c * (in_chev[..., None] * 0.95 + halo[..., None] * 0.35))
        emit_b = np.where(in_core[..., None], np.maximum(emit_b, c3(0.85, 0.98, 1.00)), emit_b)
    A[512:768, :] = np.clip(plate, 0.0, 1.0)
    E[512:768, :] = np.clip(emit_b, 0.0, 1.0)

    # ---- Band 3 (y: 768..1024): HAZARD PAD (virus-glitch oil slick) ----
    hh, hw = 256, S
    hy, hx = np.mgrid[0:hh, 0:hw]
    nu = hx / float(hw)
    nv = hy / float(hh)
    # Deep glossy oil purple-indigo base with swirling sheen
    swirl = 0.5 + 0.5 * np.sin(nu * 18.0 + np.sin(nv * 10.0) * 2.4)
    oil = c3(0.11, 0.07, 0.19) * (0.85 + 0.30 * swirl[..., None]) + c3(0.12, 0.05, 0.22) * (swirl[..., None] ** 3)
    # Rim highlight
    edge_d = np.minimum(np.minimum(nu, 1.0 - nu), np.minimum(nv, 1.0 - nv))
    oil += c3(0.28, 0.12, 0.45) * np.exp(-((edge_d - 0.04) / 0.04) ** 2)[..., None] * 0.55
    # Digital virus-glitch glowing purple pixel blocks scattered inside
    emit_h = np.zeros((hh, hw, 3), dtype=np.float32)
    gx, gy = hx // 32, hy // 32
    ghash = ((gx * 73856093) ^ (gy * 19349663)) % 23
    glitch_px = (ghash == 0) & (edge_d > 0.08)
    glitch_px2 = (ghash == 7) & (edge_d > 0.10)
    oil = np.where(glitch_px[..., None], c3(0.68, 0.34, 0.98), oil)
    oil = np.where(glitch_px2[..., None], c3(0.95, 0.35, 0.72), oil)
    emit_h = np.where(glitch_px[..., None], c3(0.66, 0.33, 0.97), emit_h)
    emit_h = np.where(glitch_px2[..., None], c3(0.90, 0.28, 0.65), emit_h)
    A[768:1024, :] = np.clip(oil, 0.0, 1.0)
    E[768:1024, :] = np.clip(emit_h, 0.0, 1.0)

    # ---- Band 4 (y: 1024..1280): RACING CONE (safety orange + twin white bands) ----
    cone_img = np.ones((256, S, 3), dtype=np.float32) * c3(0.98, 0.42, 0.08)
    yy4 = np.linspace(0.0, 1.0, 256, dtype=np.float32)[:, None, None]
    cone_img *= (1.06 - 0.20 * yy4)
    # Two bright reflective white stripes
    cone_img[66:112, :] = c3(0.96, 0.97, 0.99)
    cone_img[142:182, :] = c3(0.95, 0.96, 0.98)
    # Dark rubber base band at bottom of cone UV
    cone_img[216:256, :] = c3(0.16, 0.18, 0.22)
    A[1024:1280, :] = np.clip(cone_img, 0.0, 1.0)

    # ---- Band 5 (y: 1280..1536): SWATCH ROW A (8 x 256px) ----
    row_a = [
        (0, c3(0.15, 0.17, 0.23), "carbon"),
        (1, c3(0.12, 0.13, 0.16), "rubber"),
        (2, c3(0.86, 0.89, 0.94), "alloy"),
        (3, c3(0.19, 0.22, 0.29), "seat"),
        (4, c3(0.93, 0.95, 0.97), "steel"),
        (5, c3(0.90, 0.20, 0.16), "paint"),
        (6, c3(0.13, 0.42, 0.86), "paint"),
        (7, c3(0.08, 0.16, 0.28), "visor"),
    ]
    for idx, col, kind in row_a:
        x0, x1 = idx * 256, (idx + 1) * 256
        yy = np.linspace(0.0, 1.0, 256, dtype=np.float32)[:, None, None]
        xx = np.linspace(0.0, 1.0, 256, dtype=np.float32)[None, :, None]
        tile = np.ones((256, 256, 3), dtype=np.float32) * col
        if kind == "carbon":
            py, px = np.mgrid[0:256, 0:256]
            weave = (((px // 8) + (py // 8)) % 2) * 0.08
            tile = np.clip(tile * (0.94 + weave[..., None]) * (1.04 - 0.16 * yy), 0.0, 1.0)
        elif kind == "rubber":
            py, px = np.mgrid[0:256, 0:256]
            rib = np.where((py % 24) < 5, 0.84, 1.02)[..., None]
            tile = np.clip(tile * rib * (0.95 + 0.08 * soft_noise(256, 256, 16)), 0.0, 1.0)
        elif kind == "alloy":
            shine = 0.10 * np.exp(-((yy - 0.25) / 0.14) ** 2)
            tile = np.clip(tile * (1.04 - 0.20 * yy) + shine, 0.0, 1.0)
        elif kind == "seat":
            py, px = np.mgrid[0:256, 0:256]
            rib = np.where((py % 32) < 4, 0.78, 1.0)[..., None]
            tile = np.clip(tile * rib * (1.05 - 0.18 * yy), 0.0, 1.0)
        elif kind == "steel":
            tile = np.clip(tile * (1.04 - 0.15 * yy) + (soft_noise(256, 256, 24) - 0.5) * 0.02, 0.0, 1.0)
        elif kind == "paint":
            shine = 0.11 * np.exp(-((yy - 0.22) / 0.12) ** 2)
            tile = np.clip(tile * (1.06 - 0.20 * yy) + shine, 0.0, 1.0)
        elif kind == "visor":
            # Glossy dark blue-cyan helmet visor with bright diagonal reflection band
            diag = np.exp(-(((xx * 0.8 + yy * 0.7) - 0.55) / 0.12) ** 2)
            tile = np.clip(tile * (1.15 - 0.30 * yy) + c3(0.20, 0.78, 0.98) * diag * 0.55, 0.0, 1.0)
            E[1280:1536, x0:x1] = np.clip(c3(0.10, 0.45, 0.60) * diag * 0.45, 0.0, 1.0)
        A[1280:1536, x0:x1] = tile

    # ---- Band 6 (y: 1536..1792): SWATCH ROW B (Emissive & Special) ----
    emit_swatches = [
        (0, c3(1.00, 0.98, 0.88), c3(1.00, 0.96, 0.80)),  # Headlight
        (1, c3(1.00, 0.24, 0.20), c3(1.00, 0.18, 0.14)),  # Red Lamp / Tail
        (2, c3(1.00, 0.84, 0.22), c3(1.00, 0.80, 0.15)),  # Yellow Lamp
        (3, c3(0.20, 0.92, 0.44), c3(0.15, 0.95, 0.38)),  # Green Lamp
        (4, c3(0.24, 0.92, 1.00), c3(0.18, 0.90, 1.00)),  # Cyan LED
        (5, c3(0.70, 0.35, 1.00), c3(0.68, 0.30, 1.00)),  # Purple Virus Glow
    ]
    for idx, bcol, ecol in emit_swatches:
        x0, x1 = idx * 256, (idx + 1) * 256
        yy, xx = np.mgrid[0:256, 0:256]
        r2 = ((xx - 128.0) / 128.0) ** 2 + ((yy - 128.0) / 128.0) ** 2
        core = np.clip(1.12 - 0.30 * r2, 0.72, 1.12)[..., None]
        A[1536:1792, x0:x1] = np.clip(bcol * core, 0.0, 1.0)
        E[1536:1792, x0:x1] = np.clip(ecol * core, 0.0, 1.0)

    # 6: Tire Red/White racing barrier stripe
    x0, x1 = 6 * 256, 7 * 256
    py, px = np.mgrid[0:256, 0:256]
    band_rw = ((px // 64) % 2 == 0)[..., None]
    rw = np.where(band_rw, c3(0.92, 0.20, 0.18), c3(0.96, 0.97, 0.98))
    rw *= (1.04 - 0.18 * (py / 256.0))[..., None]
    A[1536:1792, x0:x1] = np.clip(rw, 0.0, 1.0)

    # 7: Sidepod panel (dark carbon + crisp white-gold racing stripe)
    x0, x1 = 7 * 256, 8 * 256
    sp = np.ones((256, 256, 3), dtype=np.float32) * c3(0.17, 0.20, 0.27)
    sp[86:146, :] = c3(0.96, 0.97, 0.99)
    sp[146:168, :] = c3(0.99, 0.76, 0.10)
    A[1536:1792, x0:x1] = sp

    # ---- Band 7 (y: 1792..2048): TIRE SIDEWALL (left) + METAL GRATE (right) ----
    # Left 1024x256: radial strip (u=angle, v=radius 0..1) -> center hubcap, alloy spokes, white sidewall ring, dark tire
    ty, tx = np.mgrid[0:256, 0:1024]
    rv = ty / 255.0   # 0=outer rubber edge, 1=center hub
    tire_f = np.ones((256, 1024, 3), dtype=np.float32) * c3(0.13, 0.14, 0.18)
    # Crisp racing sidewall ring
    ring = (rv > 0.28) & (rv < 0.36)
    tire_f = np.where(ring[..., None], c3(0.95, 0.96, 0.98), tire_f)
    # Bright alloy dish
    dish = rv >= 0.42
    tire_f = np.where(dish[..., None], c3(0.84, 0.88, 0.94), tire_f)
    # Center red racing hub nut
    nut = rv >= 0.80
    tire_f = np.where(nut[..., None], c3(0.90, 0.20, 0.16), tire_f)
    A[1792:2048, 0:1024] = tire_f

    # Right 1024x256: metallic grate / air intake
    gy, gx = np.mgrid[0:256, 0:1024]
    grate = np.where(((gy % 24) < 8) | ((gx % 32) < 6), 0.28, 0.11)[..., None] * c3(1.0, 1.04, 1.12)
    A[1792:2048, 1024:2048] = np.clip(grate, 0.0, 1.0)

    return A, E


def make_material(tint_rgb=TINT_RGB, mat_name=MAT_NAME, bc_name=TEX_BC_NAME, e_name=TEX_E_NAME):
    """Creates the single shared Principled BSDF material (Base Color + Emission only)."""
    A, E = paint_atlas(SEED, tint_rgb=tint_rgb)
    S = ATLAS_SIZE

    def make_img(name, arr_srgb, is_data=False):
        if name in bpy.data.images:
            bpy.data.images.remove(bpy.data.images[name])
        img = bpy.data.images.new(name, width=S, height=S, alpha=False, float_buffer=False)
        # Flip vertically because Blender image pixels start at bottom-left
        flipped = np.flipud(arr_srgb)
        rgba = np.ones((S, S, 4), dtype=np.float32)
        rgba[:, :, :3] = flipped
        img.pixels.foreach_set(rgba.ravel())
        img.pack()
        img.colorspace_settings.name = 'Non-Color' if is_data else 'sRGB'
        return img

    img_bc = make_img(bc_name, A, False)
    img_e = make_img(e_name, E, False)

    if mat_name in bpy.data.materials:
        bpy.data.materials.remove(bpy.data.materials[mat_name])
    mat = bpy.data.materials.new(mat_name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (420, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (100, 0)
    # Stylized matte-toy look for Cycles previews (exporter reads only BC + Emission)
    bsdf.inputs["Roughness"].default_value = 0.42
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.35

    tex_bc = nt.nodes.new("ShaderNodeTexImage")
    tex_bc.location = (-260, 140)
    tex_bc.image = img_bc
    tex_bc.extension = 'REPEAT'

    tex_e = nt.nodes.new("ShaderNodeTexImage")
    tex_e.location = (-260, -160)
    tex_e.image = img_e
    tex_e.extension = 'REPEAT'

    nt.links.new(tex_bc.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex_e.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 2.2
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    return mat


# -------------------------- BMESH BUILDING HELPERS ---------------------------
def assign_box_uv(bm, faces, uv_rect, repeat_u=False):
    """Box-projects faces cleanly into uv_rect=(u0, v0, u1, v1)."""
    uv_layer = bm.loops.layers.uv.verify()
    u0, v0, u1, v1 = uv_rect
    du, dv = u1 - u0, v1 - v0
    if not faces:
        return
    # Compute local bounds for normalized mapping
    pts = [v.co for f in faces for v in f.verts]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    sz = Vector((max(hi.x - lo.x, 1e-4), max(hi.y - lo.y, 1e-4), max(hi.z - lo.z, 1e-4)))

    for f in faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            p = loop.vert.co
            if az >= ax and az >= ay:
                tu = (p.x - lo.x) / sz.x
                tv = (p.y - lo.y) / sz.y
            elif ax >= ay:
                tu = (p.y - lo.y) / sz.y
                tv = (p.z - lo.z) / sz.z
            else:
                tu = (p.x - lo.x) / sz.x
                tv = (p.z - lo.z) / sz.z
            if repeat_u:
                loop[uv_layer].uv = (tu * 2.0, v0 + tv * dv)
            else:
                loop[uv_layer].uv = (u0 + tu * du, v0 + tv * dv)


def assign_planar_z_uv(bm, faces, uv_rect, swap_xy=False, flip_u=False, flip_v=False):
    """Maps top/bottom faces cleanly across uv_rect using world XY."""
    uv_layer = bm.loops.layers.uv.verify()
    u0, v0, u1, v1 = uv_rect
    du, dv = u1 - u0, v1 - v0
    pts = [v.co for f in faces for v in f.verts]
    if not pts:
        return
    lox, hix = min(p.x for p in pts), max(p.x for p in pts)
    loy, hiy = min(p.y for p in pts), max(p.y for p in pts)
    sx, sy = max(hix - lox, 1e-4), max(hiy - loy, 1e-4)
    for f in faces:
        for loop in f.loops:
            p = loop.vert.co
            tx = (p.x - lox) / sx
            ty = (p.y - loy) / sy
            tu, tv = (ty, tx) if swap_xy else (tx, ty)
            if flip_u:
                tu = 1.0 - tu
            if flip_v:
                tv = 1.0 - tv
            loop[uv_layer].uv = (u0 + tu * du, v0 + tv * dv)


def assign_cyl_uv(bm, faces, uv_rect, axis='Z'):
    """Maps cylindrical / conical surface along height -> V and angle -> U."""
    uv_layer = bm.loops.layers.uv.verify()
    u0, v0, u1, v1 = uv_rect
    du, dv = u1 - u0, v1 - v0
    pts = [v.co for f in faces for v in f.verts]
    if not pts:
        return
    if axis == 'Z':
        lo_h, hi_h = min(p.z for p in pts), max(p.z for p in pts)
        sh = max(hi_h - lo_h, 1e-4)
        cx = 0.5 * (min(p.x for p in pts) + max(p.x for p in pts))
        cy = 0.5 * (min(p.y for p in pts) + max(p.y for p in pts))
        for f in faces:
            for loop in f.loops:
                p = loop.vert.co
                ang = (math.atan2(p.y - cy, p.x - cx) + math.pi) / (2.0 * math.pi)
                th = (p.z - lo_h) / sh
                loop[uv_layer].uv = (u0 + ang * du, v0 + th * dv)
    else:
        lo_h, hi_h = min(p.x for p in pts), max(p.x for p in pts)
        sh = max(hi_h - lo_h, 1e-4)
        cy = 0.5 * (min(p.y for p in pts) + max(p.y for p in pts))
        cz = 0.5 * (min(p.z for p in pts) + max(p.z for p in pts))
        for f in faces:
            for loop in f.loops:
                p = loop.vert.co
                ang = (math.atan2(p.z - cz, p.y - cy) + math.pi) / (2.0 * math.pi)
                th = (p.x - lo_h) / sh
                loop[uv_layer].uv = (u0 + ang * du, v0 + th * dv)


def add_box(bm, center, size, uv_rect, bevel=0.0, segs=1, rot=(0, 0, 0), smooth=False, repeat_u=False):
    """Creates a box (optionally beveled) and assigns UV cleanly."""
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    bmesh.ops.scale(bm, vec=Vector(size), verts=verts)
    if bevel > 0.0 and segs > 0:
        edges = list({e for v in verts for e in v.link_edges})
        bmesh.ops.bevel(
            bm, geom=edges, offset=bevel, offset_type='OFFSET',
            segments=segs, profile=0.5, affect='EDGES', clamp_overlap=True
        )
        verts = list({v for f in bm.faces for v in f.verts})
    # Collect faces belonging to this new island via flood from first vert
    all_v = set(verts)
    # Better: record faces before creating!
    return None


class MeshBuilder:
    """Clean bmesh builder that tracks per-primitive faces/verts via set diffs (100% bevel-safe)."""

    def __init__(self):
        self.bm = bmesh.new()
        self.bm.loops.layers.uv.verify()

    def _snap(self):
        return set(self.bm.faces), set(self.bm.verts)

    def _diff(self, prev_faces, prev_verts):
        faces = [f for f in self.bm.faces if f not in prev_faces]
        verts = [v for v in self.bm.verts if v not in prev_verts]
        return faces, verts

    def box(self, center, size, uv_rect, bevel=0.0, segs=1, rot=(0.0, 0.0, 0.0), smooth=False, repeat_u=False, planar_top=False, swap_top=False):
        bm = self.bm
        pf, pv = self._snap()
        ret = bmesh.ops.create_cube(bm, size=1.0)
        verts = ret["verts"]
        bmesh.ops.scale(bm, vec=Vector(size), verts=verts)
        if bevel > 0.0 and segs > 0:
            edges = list({e for v in verts for e in v.link_edges})
            bmesh.ops.bevel(
                bm, geom=edges, offset=bevel, offset_type='OFFSET',
                segments=segs, profile=0.5, affect='EDGES', clamp_overlap=True
            )
        faces, fverts = self._diff(pf, pv)
        if any(abs(a) > 1e-6 for a in rot):
            M = Euler(rot, 'XYZ').to_matrix().to_4x4()
            bmesh.ops.transform(bm, matrix=M, verts=fverts)
        bmesh.ops.translate(bm, vec=Vector(center), verts=fverts)
        bm.normal_update()
        if planar_top:
            assign_planar_z_uv(bm, faces, uv_rect, swap_xy=swap_top)
        else:
            assign_box_uv(bm, faces, uv_rect, repeat_u=repeat_u)
        for f in faces:
            f.smooth = smooth
        return faces

    def tapered_box(self, center, size_bot, size_top, height, uv_rect, bevel=0.0, segs=1, rot=(0.0, 0.0, 0.0), shift_top=(0.0, 0.0), smooth=False, repeat_u=False):
        """Frustum/trapezoid box: ideal for aerodynamic kart nosecones, bumpers, spoilers, bases."""
        bm = self.bm
        pf, pv = self._snap()
        hx0, hy0 = size_bot[0] * 0.5, size_bot[1] * 0.5
        hx1, hy1 = size_top[0] * 0.5, size_top[1] * 0.5
        sx, sy = shift_top
        hz = height * 0.5
        pts = [
            (-hx0, -hy0, -hz), (hx0, -hy0, -hz), (hx0, hy0, -hz), (-hx0, hy0, -hz),
            (-hx1 + sx, -hy1 + sy, hz), (hx1 + sx, -hy1 + sy, hz),
            (hx1 + sx, hy1 + sy, hz), (-hx1 + sx, hy1 + sy, hz),
        ]
        vs = [bm.verts.new(p) for p in pts]
        quads = [
            (vs[0], vs[3], vs[2], vs[1]),
            (vs[4], vs[5], vs[6], vs[7]),
            (vs[0], vs[1], vs[5], vs[4]),
            (vs[1], vs[2], vs[6], vs[5]),
            (vs[2], vs[3], vs[7], vs[6]),
            (vs[3], vs[0], vs[4], vs[7]),
        ]
        for q in quads:
            bm.faces.new(q)
        if bevel > 0.0 and segs > 0:
            edges = list({e for v in vs for e in v.link_edges})
            bmesh.ops.bevel(
                bm, geom=edges, offset=bevel, offset_type='OFFSET',
                segments=segs, profile=0.5, affect='EDGES', clamp_overlap=True
            )
        faces, fverts = self._diff(pf, pv)
        if any(abs(a) > 1e-6 for a in rot):
            bmesh.ops.transform(bm, matrix=Euler(rot, 'XYZ').to_matrix().to_4x4(), verts=fverts)
        bmesh.ops.translate(bm, vec=Vector(center), verts=fverts)
        bm.normal_update()
        assign_box_uv(bm, faces, uv_rect, repeat_u=repeat_u)
        for f in faces:
            f.smooth = smooth
        return faces

    def cylinder(self, center, r1, r2, depth, segs, uv_rect, rot=(0.0, 0.0, 0.0), cap_ends=True, bevel=0.0, bsegs=1, smooth=True, cyl_uv=False):
        bm = self.bm
        pf, pv = self._snap()
        bmesh.ops.create_cone(
            bm, cap_ends=cap_ends, cap_tris=False, segments=segs,
            radius1=r1, radius2=r2, depth=depth
        )
        faces, fverts = self._diff(pf, pv)
        if bevel > 0.0 and bsegs > 0 and cap_ends:
            cap_edges = [e for f in faces if len(f.verts) > 4 for e in f.edges]
            if cap_edges:
                bmesh.ops.bevel(
                    bm, geom=list(set(cap_edges)), offset=bevel, offset_type='OFFSET',
                    segments=bsegs, profile=0.5, affect='EDGES', clamp_overlap=True
                )
            faces, fverts = self._diff(pf, pv)
        if any(abs(a) > 1e-6 for a in rot):
            bmesh.ops.transform(bm, matrix=Euler(rot, 'XYZ').to_matrix().to_4x4(), verts=fverts)
        bmesh.ops.translate(bm, vec=Vector(center), verts=fverts)
        bm.normal_update()
        if cyl_uv:
            assign_cyl_uv(bm, faces, uv_rect, axis='Z')
        else:
            assign_box_uv(bm, faces, uv_rect)
        for f in faces:
            f.smooth = smooth
        return faces

    def sphere(self, center, radii, u_segs, v_segs, uv_rect, rot=(0.0, 0.0, 0.0), smooth=True, clip_z_min=None):
        bm = self.bm
        pf, pv = self._snap()
        ret = bmesh.ops.create_uvsphere(bm, u_segments=u_segs, v_segments=v_segs, radius=1.0)
        verts = ret["verts"]
        if clip_z_min is not None:
            for v in verts:
                if v.co.z < clip_z_min:
                    v.co.z = clip_z_min
        bmesh.ops.scale(bm, vec=Vector(radii), verts=verts)
        if any(abs(a) > 1e-6 for a in rot):
            bmesh.ops.transform(bm, matrix=Euler(rot, 'XYZ').to_matrix().to_4x4(), verts=verts)
        bmesh.ops.translate(bm, vec=Vector(center), verts=verts)
        faces, _ = self._diff(pf, pv)
        bm.normal_update()
        assign_box_uv(bm, faces, uv_rect)
        for f in faces:
            f.smooth = smooth
        return faces

    def torus(self, center, major_r, minor_r, maj_segs, min_segs, uv_rect, rot=(0.0, 0.0, 0.0), smooth=True, scale_vec=(1.0, 1.0, 1.0)):
        """Clean closed torus ring (for steering wheel rim, tire barriers, wheel shoulders)."""
        bm = self.bm
        pf, pv = self._snap()
        rings = []
        for i in range(maj_segs):
            a = 2.0 * math.pi * i / maj_segs
            ca, sa = math.cos(a), math.sin(a)
            ring = []
            for j in range(min_segs):
                b = 2.0 * math.pi * j / min_segs
                r = major_r + minor_r * math.cos(b)
                x = r * ca * scale_vec[0]
                y = r * sa * scale_vec[1]
                z = minor_r * math.sin(b) * scale_vec[2]
                ring.append(bm.verts.new((x, y, z)))
            rings.append(ring)
        for i in range(maj_segs):
            r0 = rings[i]
            r1 = rings[(i + 1) % maj_segs]
            for j in range(min_segs):
                jn = (j + 1) % min_segs
                bm.faces.new((r0[j], r1[j], r1[jn], r0[jn]))
        faces, fverts = self._diff(pf, pv)
        if any(abs(a) > 1e-6 for a in rot):
            bmesh.ops.transform(bm, matrix=Euler(rot, 'XYZ').to_matrix().to_4x4(), verts=fverts)
        bmesh.ops.translate(bm, vec=Vector(center), verts=fverts)
        bm.normal_update()
        assign_box_uv(bm, faces, uv_rect)
        for f in faces:
            f.smooth = smooth
        return faces

    def extrude_2d_poly(self, pts_xy, z0, z1, uv_rect, bevel=0.0, bsegs=1, smooth=False, planar_top=True, swap_top=False):
        """Extrudes a CCW 2D polygon from z0 to z1 with optional top-edge bevel."""
        bm = self.bm
        pf, pv = self._snap()
        bot = [bm.verts.new((x, y, z0)) for (x, y) in pts_xy]
        top = [bm.verts.new((x, y, z1)) for (x, y) in pts_xy]
        n = len(pts_xy)
        bm.faces.new(list(reversed(bot)))
        f_top = bm.faces.new(top)
        for i in range(n):
            inext = (i + 1) % n
            bm.faces.new((bot[i], bot[inext], top[inext], top[i]))
        if bevel > 0.0 and bsegs > 0:
            top_edges = list(f_top.edges)
            bmesh.ops.bevel(
                bm, geom=top_edges, offset=bevel, offset_type='OFFSET',
                segments=bsegs, profile=0.5, affect='EDGES', clamp_overlap=True
            )
        faces, _ = self._diff(pf, pv)
        bm.normal_update()
        if planar_top:
            assign_planar_z_uv(bm, faces, uv_rect, swap_xy=swap_top)
        else:
            assign_box_uv(bm, faces, uv_rect)
        for f in faces:
            f.smooth = smooth
        return faces

    def finalize(self, name, mat, col, location=(0.0, 0.0, 0.0)):
        """Cleans mesh, fixes normals, assigns single material, links to collection."""
        bm = self.bm
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(mat)
        me.update()
        obj = bpy.data.objects.new(name, me)
        obj.location = Vector(location)
        col.objects.link(obj)
        return obj


# ============================= 1. KART CHASSIS ===============================
def build_kart_chassis(lod, mat, col, loc):
    """
    Toy stylized racing kart monocoque (facade -Y, Z up).
    Chassis sits cleanly at Z=0.14..1.14m so 4 wheels (R=0.34m at Z=0.34m) touch Z=0.00.
    Cockpit floor Z=0.28m, backrest at Y=+0.66..+0.88m, leaving clean room for Bit
    seated at (0, +0.45, 0.28) with hands reaching steering wheel at (0, -0.04, 0.90).
    """
    mb = MeshBuilder()
    b0 = 0.045 if lod == 0 else (0.025 if lod == 1 else 0.0)
    bs = 2 if lod == 0 else (1 if lod == 1 else 0)
    cs = 16 if lod == 0 else (10 if lod == 1 else 6)
    sm = lod < 2

    # 1) Lower carbon chassis floorpan (Z: 0.14 .. 0.28)
    mb.tapered_box((0, 0.02, 0.21), (1.38, 2.34), (1.46, 2.40), 0.14, UV_CARBON, bevel=b0 * 0.5, segs=bs, smooth=sm)

    # 2) Aerodynamic sculpted front nosecone (tint-banded!) (Y: -1.32 .. -0.26, Z: 0.26 .. 0.68)
    mb.tapered_box((0, -0.82, 0.45), (1.16, 1.06), (0.86, 0.84), 0.38, UV_TINT, bevel=b0, segs=bs, shift_top=(0.0, 0.14), smooth=sm)
    # Upper dashboard cowling arch (Y: -0.44 .. -0.14, Z: 0.52 .. 0.78) — keeps Bit's shoes clear underneath!
    mb.tapered_box((0, -0.32, 0.65), (1.02, 0.42), (0.84, 0.28), 0.26, UV_TINT, bevel=b0 * 0.8, segs=bs, shift_top=(0.0, 0.05), smooth=sm)

    # 3) Chunky rounded front racing bumper (Y: -1.40 .. -1.20)
    mb.tapered_box((0, -1.32, 0.27), (1.56, 0.28), (1.46, 0.22), 0.22, UV_CARBON, bevel=b0 * 0.9, segs=bs, smooth=sm)
    # Front white/red accent lip on nose
    if lod <= 1:
        mb.box((0, -1.26, 0.41), (0.76, 0.14, 0.09), UV_WHITE_STEEL, bevel=b0 * 0.3, segs=1, smooth=sm)

    # 4) Twin glowing toy-kart headlights embedded in front nose pods (Emission!)
    for sx in (-1, 1):
        mb.cylinder((sx * 0.44, -1.16, 0.48), 0.125, 0.115, 0.18, cs, UV_CARBON, rot=(math.pi / 2, 0, sx * -0.14), smooth=sm)
        mb.cylinder((sx * 0.445, -1.24, 0.48), 0.095, 0.095, 0.06, cs, UV_GLOW_HEAD, rot=(math.pi / 2, 0, sx * -0.14), smooth=sm)

    # 5) Sculpted sidepods (left & right, tint-banded + side intake & racing stripe)
    for sx in (-1, 1):
        # Main rounded sidepod body
        mb.tapered_box((sx * 0.64, 0.06, 0.42), (0.44, 1.32), (0.36, 1.18), 0.34, UV_TINT, bevel=b0, segs=bs, smooth=sm)
        # Sidepod carbon/white racing trim panel
        if lod <= 1:
            mb.box((sx * 0.83, 0.06, 0.40), (0.06, 0.98, 0.18), UV_SIDEPOD, bevel=0.01 if lod == 0 else 0.0, segs=1)
        # Sidepod front air-intake vent
        if lod == 0:
            mb.box((sx * 0.64, -0.57, 0.41), (0.24, 0.08, 0.18), UV_GRATE)
        # Front wheel hub suspension struts (connect body to front wheels at ±0.85, -0.78, 0.34)
        mb.box((sx * 0.62, -0.78, 0.34), (0.46, 0.12, 0.10), UV_ALLOY, bevel=b0 * 0.25, segs=1)
        # Rear axle shaft connecting rear wheels at ±0.85, +0.80, 0.34
        mb.cylinder((sx * 0.62, 0.80, 0.34), 0.055, 0.055, 0.46, max(6, cs // 2), UV_ALLOY, rot=(0, math.pi / 2, 0), smooth=sm)

    # 6) Rear engine cowling behind seat (Y: +0.72 .. +1.28, Z: 0.26 .. 0.74)
    mb.tapered_box((0, 0.96, 0.50), (1.26, 0.62), (1.04, 0.48), 0.48, UV_TINT, bevel=b0, segs=bs, smooth=sm)
    # Rear bumper guard
    mb.tapered_box((0, 1.28, 0.28), (1.48, 0.22), (1.38, 0.18), 0.20, UV_CARBON, bevel=b0 * 0.7, segs=bs, smooth=sm)
    # Glowing red rear tail-light bar (Emission!)
    mb.box((0, 1.24, 0.56), (0.84, 0.09, 0.11), UV_GLOW_RED, bevel=0.015 if lod == 0 else 0.0, segs=1)

    # 7) Racing bucket seat (cushion + slanted backrest + side bolsters) — fits Bit at Y=+0.45, Z=0.28
    mb.box((0, 0.44, 0.32), (0.76, 0.54, 0.10), UV_SEAT, bevel=b0 * 0.5, segs=bs, smooth=sm)
    mb.tapered_box((0, 0.78, 0.68), (0.78, 0.18), (0.68, 0.14), 0.68, UV_SEAT, bevel=b0 * 0.6, segs=bs, rot=(-0.16, 0, 0), smooth=sm)
    if lod <= 1:
        for sx in (-1, 1):
            mb.box((sx * 0.39, 0.58, 0.52), (0.10, 0.38, 0.36), UV_SEAT, bevel=b0 * 0.4, segs=1, smooth=sm)
    # Headrest cushion accent
    mb.box((0, 0.84, 1.01), (0.46, 0.14, 0.18), UV_WHITE_STEEL, bevel=b0 * 0.4, segs=bs, rot=(-0.16, 0, 0), smooth=sm)

    # 8) Steering column shaft from dashboard to steering wheel mount (0, -0.04, 0.90)
    mb.cylinder((0, -0.22, 0.78), 0.055, 0.045, 0.44, max(6, cs // 2), UV_CARBON, rot=(math.radians(56), 0, 0), smooth=sm)
    if lod == 0:
        # Mini digital speedometer screen on dashboard (glowing cyan!)
        mb.box((0, -0.26, 0.80), (0.28, 0.06, 0.14), UV_CARBON, bevel=0.01, segs=1, rot=(-0.45, 0, 0))
        mb.box((0, -0.23, 0.80), (0.22, 0.02, 0.10), UV_GLOW_CYAN, rot=(-0.45, 0, 0))

    # 9) Twin chunky rear turbo exhaust pipes with glowing cyan turbo inner rings (Emission!)
    for sx in (-1, 1):
        mb.cylinder((sx * 0.36, 1.18, 0.72), 0.11, 0.135, 0.42, cs, UV_ALLOY, rot=(math.radians(72), 0, 0), smooth=sm)
        mb.cylinder((sx * 0.36, 1.38, 0.78), 0.09, 0.09, 0.04, cs, UV_GLOW_CYAN, rot=(math.radians(72), 0, 0), smooth=sm)

    # 10) Raised twin-pylon rear racing spoiler wing (iconic silhouette from 30m!)
    for sx in (-1, 1):
        mb.box((sx * 0.44, 1.06, 0.86), (0.09, 0.24, 0.38), UV_CARBON, bevel=0.015 if lod == 0 else 0.0, segs=1, rot=(-0.22, 0, 0))
    # Main wing airfoil (tint-banded!)
    mb.tapered_box((0, 1.14, 1.06), (1.56, 0.34), (1.52, 0.28), 0.09, UV_TINT, bevel=b0 * 0.5, segs=bs, rot=(-0.14, 0, 0), smooth=sm)
    # Wing endplates (checkered / white accent)
    for sx in (-1, 1):
        mb.box((sx * 0.78, 1.14, 1.06), (0.06, 0.40, 0.26), UV_WHITE_STEEL, bevel=b0 * 0.3, segs=1, smooth=sm)

    return mb.finalize(f"SM_Kart_Chassis_LOD{lod}", mat, col, loc)


# ============================= 2. KART WHEEL =================================
def build_kart_wheel(lod, mat, col, loc):
    """
    Movable racing slick wheel (R = 0.34m, W = 0.30m).
    Origin at exact wheel hub (0, 0, 0). Spin axis: X. Steer axis: Z.
    """
    mb = MeshBuilder()
    segs = 24 if lod == 0 else (14 if lod == 1 else 8)
    bsegs = 2 if lod == 0 else (1 if lod == 1 else 0)
    bev = 0.048 if lod < 2 else 0.0
    sm = lod < 2

    # Outer rubber tire cylinder along X axis (R=0.34, width=0.30)
    mb.cylinder((0, 0, 0), 0.34, 0.34, 0.30, segs, UV_RUBBER, rot=(0, math.pi / 2, 0), bevel=bev, bsegs=bsegs, smooth=sm)

    # Outer & inner deep-dish alloy rim cylinders
    mb.cylinder((0, 0, 0), 0.21, 0.21, 0.312, segs, UV_ALLOY, rot=(0, math.pi / 2, 0), bevel=0.012 if lod == 0 else 0.0, bsegs=1, smooth=sm)

    # Crisp white racing sidewall accent rings on both faces (LOD0 & LOD1)
    if lod <= 1:
        for sx in (-1, 1):
            mb.torus((sx * 0.146, 0, 0), 0.245, 0.018, segs, 6 if lod == 0 else 4, UV_WHITE_STEEL, rot=(0, math.pi / 2, 0), smooth=sm)

    # 5-spoke star alloy wheel spokes + red racing center lock nut
    spokes = 5 if lod <= 1 else 0
    for i in range(spokes):
        a = 2.0 * math.pi * i / spokes
        cy = math.cos(a) * 0.105
        cz = math.sin(a) * 0.105
        mb.box((0, cy, cz), (0.326, 0.17, 0.052), UV_ALLOY, bevel=0.008 if lod == 0 else 0.0, segs=1, rot=(a, 0, 0), smooth=sm)
    # Center hub cap (bright red racing bolt)
    mb.cylinder((0, 0, 0), 0.068, 0.056, 0.34, max(6, segs // 2), UV_RED_ACCENT, rot=(0, math.pi / 2, 0), smooth=sm)

    return mb.finalize(f"SM_Kart_Wheel_LOD{lod}", mat, col, loc)


# ============================ 3. STEERING WHEEL ==============================
def build_steering_wheel(lod, mat, col, loc):
    """
    Movable toy-kart steering wheel (diameter 0.44m).
    Origin at steering column hub (0, 0, 0), plane facing driver (+Y), tilted 34 deg.
    """
    maj = 20 if lod == 0 else (12 if lod == 1 else 8)
    mn = 8 if lod == 0 else (6 if lod == 1 else 4)
    sm = lod < 2

    mb2 = MeshBuilder()
    # Rim in XZ plane (driver looks along -Y, so wheel face is along +Y)
    mb2.torus((0, 0, 0), 0.225, 0.038, maj, mn, UV_CARBON, rot=(math.pi / 2, 0, 0), smooth=sm)
    # Red top center stripe at (0, 0, +0.225)
    mb2.box((0, 0, 0.225), (0.058, 0.084, 0.084), UV_RED_ACCENT, bevel=0.012 if lod == 0 else 0.0, segs=1, smooth=sm)
    # 3 sporty alloy spokes (left, right, bottom)
    for ang_deg in (0, 180, -90):
        a = math.radians(ang_deg)
        cx = math.cos(a) * 0.115
        cz = math.sin(a) * 0.115
        mb2.box((cx, 0, cz), (0.20, 0.028, 0.044), UV_ALLOY, bevel=0.006 if lod == 0 else 0.0, segs=1, rot=(0, -a, 0), smooth=sm)
    # Center boss + glowing cyan Bit horn button
    mb2.cylinder((0, 0, 0), 0.068, 0.060, 0.075, max(8, maj // 2), UV_CARBON, rot=(math.pi / 2, 0, 0), smooth=sm)
    mb2.cylinder((0, 0.038, 0), 0.042, 0.042, 0.02, max(8, maj // 2), UV_GLOW_CYAN, rot=(math.pi / 2, 0, 0), smooth=sm)
    # Tilt whole steering wheel slightly upward (34 deg around X) to match steering column angle
    bmesh.ops.transform(mb2.bm, matrix=Euler((math.radians(-34), 0, 0), 'XYZ').to_matrix().to_4x4(), verts=mb2.bm.verts)
    return mb2.finalize(f"SM_Kart_SteeringWheel_LOD{lod}", mat, col, loc)


# ============================ 4. START / FINISH GATE =========================
def build_start_gate(lod, mat, col, loc):
    """
    12.6m wide x 6.2m tall Start/Finish gantry for TW=10m track (clearance 4.75m, minZ=0).
    Includes checkered racing arch, 3 glowing traffic start lights, twin checkered side flags.
    """
    mb = MeshBuilder()
    b0 = 0.05 if lod == 0 else (0.03 if lod == 1 else 0.0)
    bs = 2 if lod == 0 else (1 if lod == 1 else 0)
    cs = 14 if lod == 0 else (10 if lod == 1 else 6)
    sm = lod < 2
    px = 5.95  # pillar center X -> inner clearance = 2*(5.95 - 0.55) = 10.8m (> TW=10m)

    for sx in (-1, 1):
        # Heavy beveled pedestal base (Z: 0.0 .. 0.65)
        mb.tapered_box((sx * px, 0, 0.325), (1.36, 1.36), (1.10, 1.10), 0.65, UV_CARBON, bevel=b0, segs=bs, smooth=sm)
        # Main vertical racing tower pillar (Z: 0.65 .. 5.20)
        mb.tapered_box((sx * px, 0, 2.92), (0.86, 0.86), (0.72, 0.72), 4.55, UV_WHITE_STEEL, bevel=b0 * 0.8, segs=bs, smooth=sm)
        # Red & yellow collar accents around pillar
        if lod <= 1:
            mb.box((sx * px, 0, 1.35), (0.94, 0.94, 0.34), UV_RED_ACCENT, bevel=0.02 if lod == 0 else 0.0, segs=1)
            mb.box((sx * px, 0, 4.40), (0.84, 0.84, 0.30), UV_RED_ACCENT, bevel=0.02 if lod == 0 else 0.0, segs=1)
        # Top tower cap + glowing cyan beacon dome
        mb.tapered_box((sx * px, 0, 5.45), (1.02, 1.02), (0.82, 0.82), 0.50, UV_CARBON, bevel=b0 * 0.6, segs=bs, smooth=sm)
        mb.sphere((sx * px, 0, 5.86), (0.28, 0.28, 0.24), cs, max(6, cs // 2), UV_GLOW_CYAN, smooth=sm)
        # Stylized racing roof flagpole + waving banner on outer side (LOD0/LOD1)
        if lod <= 1:
            mb.cylinder((sx * (px + 0.58), 0, 5.95), 0.05, 0.04, 1.45, max(6, cs // 2), UV_ALLOY, rot=(0, sx * 0.26, 0), smooth=sm)
            mb.box((sx * (px + 1.08), 0, 6.28), (0.82, 0.08, 0.50), UV_CHECKER, bevel=0.01 if lod == 0 else 0.0, segs=1, rot=(0, sx * 0.16, 0))

    # Main overhead checkered banner bridge (Z: 4.78 .. 5.88, width 12.6m)
    mb.box((0, 0, 5.33), (12.60, 0.78, 1.10), UV_CHECKER, bevel=b0, segs=bs, repeat_u=True)
    # Upper & lower aerodynamic frame rails on bridge
    mb.box((0, 0, 5.96), (12.80, 0.92, 0.22), UV_RED_ACCENT, bevel=b0 * 0.5, segs=bs, smooth=sm)
    mb.box((0, 0, 4.72), (12.40, 0.88, 0.18), UV_CARBON, bevel=b0 * 0.4, segs=bs, smooth=sm)

    # Center Start-Light Pod hanging underneath bridge (Z: 4.18 .. 4.68) with 3 glowing race lamps (R, Y, G)
    mb.box((0, 0, 4.46), (2.75, 0.56, 0.54), UV_CARBON, bevel=b0 * 0.6, segs=bs, smooth=sm)
    for lx, luv in ((-0.80, UV_GLOW_RED), (0.0, UV_GLOW_YELLOW), (0.80, UV_GLOW_GREEN)):
        # Visible on BOTH -Y (front) and +Y (back)
        mb.cylinder((lx, -0.29, 4.46), 0.17, 0.17, 0.08, cs, luv, rot=(math.pi / 2, 0, 0), smooth=sm)
        mb.cylinder((lx,  0.29, 4.46), 0.17, 0.17, 0.08, cs, luv, rot=(math.pi / 2, 0, 0), smooth=sm)

    return mb.finalize(f"SM_Kart_StartGate_LOD{lod}", mat, col, loc)


# ============================ 5. ANSWER GATE (FULL) ==========================
def build_answer_gate(lod, mat, col, loc):
    """
    12.6m wide x 5.5m tall Answer Gate gantry for TW=10m track (clearance 4.6m, minZ=0).
    Clean racing cyber-portal with 4 glowing lane-indicator overhead pods so mg_kart.js
    can hang floating A/B/C/D signs at y=3.8m cleanly underneath.
    """
    mb = MeshBuilder()
    b0 = 0.045 if lod == 0 else (0.025 if lod == 1 else 0.0)
    bs = 2 if lod == 0 else (1 if lod == 1 else 0)
    cs = 12 if lod == 0 else (8 if lod == 1 else 6)
    sm = lod < 2
    px = 6.00

    for sx in (-1, 1):
        # Angled heavy sci-fi racing base (Z: 0.0 .. 0.56)
        mb.tapered_box((sx * px, 0, 0.28), (1.24, 1.28), (0.96, 1.00), 0.56, UV_CARBON, bevel=b0, segs=bs, smooth=sm)
        # Main vertical pillar (Z: 0.56 .. 4.95)
        mb.tapered_box((sx * px, 0, 2.76), (0.76, 0.78), (0.64, 0.66), 4.40, UV_WHITE_STEEL, bevel=b0 * 0.7, segs=bs, smooth=sm)
        # Glowing vertical cyan LED strip on inner face of pillar
        mb.box((sx * (px - 0.36), 0, 2.75), (0.08, 0.24, 3.60), UV_GLOW_CYAN)
        # Top shoulder joint
        mb.tapered_box((sx * px, 0, 5.14), (0.96, 0.96), (0.82, 0.82), 0.48, UV_BLUE_ACCENT, bevel=b0 * 0.6, segs=bs, smooth=sm)

    # Overhead horizontal beam (Z: 4.68 .. 5.34, width 12.6m)
    mb.box((0, 0, 5.00), (12.60, 0.68, 0.62), UV_WHITE_STEEL, bevel=b0, segs=bs, smooth=sm)
    # Glowing cyan LED lightbar along front and back of beam
    mb.box((0, -0.35, 5.00), (11.20, 0.06, 0.14), UV_GLOW_CYAN)
    mb.box((0,  0.35, 5.00), (11.20, 0.06, 0.14), UV_GLOW_CYAN)
    # Top accent cap rail
    mb.box((0, 0, 5.40), (12.20, 0.76, 0.20), UV_BLUE_ACCENT, bevel=b0 * 0.4, segs=bs, smooth=sm)

    # 4 lane marker light pods along underside of beam (aligned to 4 lanes of TW=10m: -3.75, -1.25, +1.25, +3.75)
    lane_glows = (UV_GLOW_CYAN, UV_GLOW_YELLOW, UV_GLOW_PURPLE, UV_GLOW_GREEN)
    if lod <= 1:
        for lx, luv in zip((-3.75, -1.25, 1.25, 3.75), lane_glows):
            mb.box((lx, 0, 4.62), (1.35, 0.46, 0.18), UV_CARBON, bevel=0.02 if lod == 0 else 0.0, segs=1)
            mb.box((lx, 0, 4.52), (1.05, 0.28, 0.06), luv)
    # Decorative corner gussets (LOD0)
    if lod == 0:
        for sx in (-1, 1):
            mb.box((sx * 5.25, 0, 4.32), (1.10, 0.36, 0.26), UV_CARBON, bevel=0.02, segs=1, rot=(0, sx * -0.58, 0))

    return mb.finalize(f"SM_Kart_AnswerGate_LOD{lod}", mat, col, loc)


# ============================ 6. ANSWER ARCH (SINGLE LANE) ===================
def build_answer_arch(lod, mat, col, loc):
    """
    Single-lane 3.0m wide x 4.4m tall Answer Arch (clearance 3.3m, minZ=0).
    Uses TINT BAND on main arch trim & signboard frame for LANE_C dynamic coloring (A-D)
    plus glowing LED inner strip. Works in BOTH karting and obby!
    """
    mb = MeshBuilder()
    b0 = 0.04 if lod == 0 else (0.02 if lod == 1 else 0.0)
    bs = 2 if lod == 0 else (1 if lod == 1 else 0)
    sm = lod < 2

    # Two chunky beveled pillars (X = ±1.35m -> clear inner span 2.26m)
    for sx in (-1, 1):
        mb.tapered_box((sx * 1.35, 0, 0.22), (0.64, 0.68), (0.50, 0.54), 0.44, UV_CARBON, bevel=b0, segs=bs, smooth=sm)
        mb.box((sx * 1.35, 0, 1.94), (0.42, 0.44, 3.04), UV_TINT, bevel=b0 * 0.8, segs=bs, smooth=sm)
        # Inner glowing LED strip (Emission!)
        mb.box((sx * 1.12, 0, 1.92), (0.07, 0.18, 2.86), UV_GLOW_CYAN)

    # Top arch crossbar (tint-banded!)
    mb.tapered_box((0, 0, 3.60), (3.18, 0.52), (3.00, 0.46), 0.46, UV_TINT, bevel=b0, segs=bs, smooth=sm)
    # Underside glowing LED bar
    mb.box((0, 0, 3.35), (2.28, 0.20, 0.07), UV_GLOW_CYAN)

    # Top centered letter signboard frame (1.42 x 0.96 m) — game places A/B/C/D letter onto the clean light face
    mb.box((0, 0, 4.18), (1.50, 0.28, 0.92), UV_TINT, bevel=b0 * 0.8, segs=bs, smooth=sm)
    mb.box((0, -0.145, 4.18), (1.24, 0.04, 0.72), UV_WHITE_STEEL)
    mb.box((0,  0.145, 4.18), (1.24, 0.04, 0.72), UV_WHITE_STEEL)

    return mb.finalize(f"SM_Kart_AnswerArch_LOD{lod}", mat, col, loc)


# ============================ 7. BOOST PAD ===================================
def build_boost_pad(lod, mat, col, loc):
    """
    Turbo Boost Pad (2.2m wide x 3.4m long x 0.11m tall, minZ=0).
    Low chamfered ramp plate with 3 bright glowing cyan/gold chevron arrows pointing -Y.
    """
    mb = MeshBuilder()
    b0 = 0.025 if lod == 0 else (0.015 if lod == 1 else 0.0)
    bs = 2 if lod == 0 else (1 if lod == 1 else 0)
    sm = lod < 2

    # Tapered beveled ramp deck (Z: 0.0 .. 0.085) — top mapped directly to UV_BOOST_TOP!
    mb.tapered_box((0, 0, 0.0425), (2.20, 3.40), (1.98, 3.10), 0.085, UV_CARBON, bevel=b0, segs=bs, smooth=sm)
    # Top glowing textured chevron panel (slightly proud of deck)
    mb.box((0, 0, 0.088), (1.84, 2.94, 0.022), UV_BOOST_TOP, planar_top=True, swap_top=True)

    # Side metallic guard rails with glowing cyan edge accents
    for sx in (-1, 1):
        mb.tapered_box((sx * 1.03, 0, 0.055), (0.18, 3.24), (0.13, 3.00), 0.11, UV_ALLOY, bevel=b0 * 0.6, segs=bs, smooth=sm)
        if lod <= 1:
            mb.box((sx * 1.03, 0, 0.112), (0.06, 2.60, 0.022), UV_GLOW_CYAN)

    # Raised 3D chevron strips aligned exactly with the 3 painted chevrons pointing -Y (forward)
    if lod == 0:
        for cy, cuv in ((-0.74, UV_GLOW_CYAN), (0.04, UV_GLOW_YELLOW), (0.82, UV_GLOW_CYAN)):
            for sx in (-1, 1):
                mb.box((sx * 0.30, cy + 0.14, 0.104), (0.68, 0.13, 0.018), cuv, rot=(0, 0, sx * 0.42))

    return mb.finalize(f"SM_Kart_BoostPad_LOD{lod}", mat, col, loc)


# ============================ 8. HAZARD PAD (SKID / GLITCH OIL) ==============
def build_hazard_pad(lod, mat, col, loc):
    """
    Comic Virus-Glitch Oil Slick puddle (2.4m x 2.6m x 0.10m, minZ=0).
    Organic wavy blob silhouette with glossy dark-purple oil + glowing violet glitch bubbles.
    """
    mb = MeshBuilder()
    pts_n = 28 if lod == 0 else (16 if lod == 1 else 10)
    sm = lod < 2

    # Deterministic organic multi-lobe puddle outline
    pts = []
    for i in range(pts_n):
        a = 2.0 * math.pi * i / pts_n
        r = 1.04 + 0.18 * math.sin(3 * a + 0.4) + 0.12 * math.cos(5 * a - 0.8) + 0.07 * math.sin(2 * a)
        pts.append((math.cos(a) * r * 1.02, math.sin(a) * r * 1.12))

    mb.extrude_2d_poly(pts, 0.0, 0.055, UV_HAZARD_TOP, bevel=0.024 if lod < 2 else 0.0,
                       bsegs=2 if lod == 0 else 1, smooth=sm, planar_top=True)

    # Cartoon oil bubbles & glowing purple virus-glitch cubes sticking out of puddle
    if lod <= 1:
        b_u = 10 if lod == 0 else 6
        b_v = 6 if lod == 0 else 4
        bubbles = [(-0.42, -0.32, 0.16), (0.48, 0.18, 0.14), (-0.18, 0.56, 0.12), (0.28, -0.58, 0.11)]
        for bx, by, br in bubbles:
            mb.sphere((bx, by, 0.04), (br, br, br * 0.65), b_u, b_v, UV_HAZARD_TOP, smooth=sm, clip_z_min=-0.2)
    # Glowing glitch pixel sparkles (visible at all LODs for clear gameplay warning!)
    pixels = [(-0.55, 0.25, 0.075, 0.13), (0.44, -0.22, 0.070, 0.12), (0.04, 0.08, 0.080, 0.15)]
    for px, py, pz, ps in (pixels if lod <= 1 else pixels[:2]):
        mb.box((px, py, pz), (ps, ps, 0.04), UV_GLOW_PURPLE, rot=(0, 0, 0.35))

    return mb.finalize(f"SM_Kart_HazardPad_LOD{lod}", mat, col, loc)


# ============================ 9. TIRE BARRIER ================================
def build_tire_barrier(lod, mat, col, loc):
    """
    Trackside twin stacked racing tire barrier (1.16m x 1.16m x 0.68m, minZ=0).
    Bottom dark matte tire + top red/white striped safety tire.
    """
    mb = MeshBuilder()
    maj = 20 if lod == 0 else (12 if lod == 1 else 8)
    mn = 12 if lod == 0 else (8 if lod == 1 else 4)
    sm = lod < 2

    # Bottom tire (Z: 0.00 .. 0.35)
    mb.torus((0, 0, 0.175), 0.40, 0.175, maj, mn, UV_RUBBER, smooth=sm)
    # Top tire (Z: 0.33 .. 0.68) — slightly offset for hand-stacked toy feel, striped red/white
    mb.torus((0.02, -0.02, 0.505), 0.39, 0.175, maj, mn, UV_TIRE_STRIPE, smooth=sm)

    return mb.finalize(f"SM_Kart_TireBarrier_LOD{lod}", mat, col, loc)


# ============================ 10. TRAFFIC CONE ===============================
def build_cone(lod, mat, col, loc):
    """
    Stylized racing traffic cone (0.56m x 0.56m x 0.78m, minZ=0).
    Beveled square/octagonal base + tapered safety-orange cone with twin white stripes.
    """
    mb = MeshBuilder()
    segs = 16 if lod == 0 else (10 if lod == 1 else 6)
    b0 = 0.02 if lod == 0 else (0.01 if lod == 1 else 0.0)
    bs = 2 if lod == 0 else (1 if lod == 1 else 0)
    sm = lod < 2

    # Weighted rubber base (Z: 0.0 .. 0.085)
    mb.tapered_box((0, 0, 0.0425), (0.56, 0.56), (0.48, 0.48), 0.085, UV_CARBON, bevel=b0, segs=bs, smooth=sm)
    # Tapered orange/white striped cone body (Z: 0.08 .. 0.76)
    mb.cylinder((0, 0, 0.42), 0.21, 0.048, 0.68, segs, UV_CONE_BODY, bevel=0.015 if lod == 0 else 0.0, bsegs=1, smooth=sm, cyl_uv=True)
    # Rounded top dome cap (Z: 0.75 .. 0.78)
    if lod <= 1:
        mb.sphere((0, 0, 0.755), (0.048, 0.048, 0.028), max(8, segs // 2), 4, UV_RED_ACCENT, smooth=sm)

    return mb.finalize(f"SM_Kart_Cone_LOD{lod}", mat, col, loc)


# ============================ 11. BOT HELMET =================================
def build_bot_helmet(lod, mat, col, loc):
    """
    Chibi-proportioned stylized racing helmet for the 3 bot drivers (0.76 x 0.84 x 0.74m, minZ=0).
    Shell uses TINT BAND so each bot gets its own team color; dark tinted visor faces -Y.
    """
    mb = MeshBuilder()
    u_s = 20 if lod == 0 else (12 if lod == 1 else 8)
    v_s = 12 if lod == 0 else (8 if lod == 1 else 6)
    sm = lod < 2

    # Main spherical-egg helmet dome (bottom clipped flat at Z=0.06, collar brings minZ=0)
    mb.sphere((0, 0.02, 0.38), (0.37, 0.41, 0.36), u_s, v_s, UV_TINT, smooth=sm, clip_z_min=-0.88)
    # Dark padded neck collar ring at bottom (Z: 0.0 .. 0.11)
    mb.cylinder((0, 0.02, 0.055), 0.27, 0.30, 0.11, max(8, u_s // 2), UV_CARBON, smooth=sm)
    # Glossy dark racing visor facing -Y (front), cleanly proud of shell with zero intersection glitch
    mb.sphere((0, -0.175, 0.39), (0.345, 0.275, 0.165), max(12, u_s // 2), max(6, v_s // 2), UV_VISOR, smooth=sm)
    # Sporty top fin / racing mohawk crest + side visor pivot discs
    mb.tapered_box((0, 0.08, 0.72), (0.14, 0.48), (0.09, 0.36), 0.10, UV_WHITE_STEEL,
                   bevel=0.015 if lod == 0 else 0.0, segs=1, smooth=sm)
    if lod <= 1:
        for sx in (-1, 1):
            mb.cylinder((sx * 0.35, -0.02, 0.36), 0.075, 0.075, 0.06, max(8, u_s // 2), UV_ALLOY, rot=(0, math.pi / 2, 0), smooth=sm)

    return mb.finalize(f"SM_Kart_BotHelmet_LOD{lod}", mat, col, loc)


# ============================= SCENE ASSEMBLY ================================
BUILDERS = [
    ("Chassis",       build_kart_chassis,   0.0),
    ("Wheel",         build_kart_wheel,     3.2),
    ("SteeringWheel", build_steering_wheel, 5.2),
    ("BoostPad",      build_boost_pad,      8.2),
    ("HazardPad",     build_hazard_pad,     12.0),
    ("TireBarrier",   build_tire_barrier,   15.4),
    ("Cone",          build_cone,           17.6),
    ("BotHelmet",     build_bot_helmet,     19.6),
    ("AnswerArch",    build_answer_arch,    23.2),
    ("AnswerGate",    build_answer_gate,    33.5),
    ("StartGate",     build_start_gate,     49.0),
]


def build_all(tint_rgb=TINT_RGB):
    """Clears scene and builds all 11 K-KART-M models x 3 LODs laid out in clean rows."""
    # Remove default objects if any
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for me in list(bpy.data.meshes):
        if me.users == 0:
            bpy.data.meshes.remove(me)

    if COLLECTION_NAME in bpy.data.collections:
        col = bpy.data.collections[COLLECTION_NAME]
    else:
        col = bpy.data.collections.new(COLLECTION_NAME)
        bpy.context.scene.collection.children.link(col)

    mat = make_material(tint_rgb=tint_rgb)
    created = {}
    for name, fn, x_off in BUILDERS:
        created[name] = []
        for lod in (0, 1, 2):
            y_off = lod * 5.0  # LOD0 at Y=0, LOD1 at Y=5, LOD2 at Y=10
            obj = fn(lod, mat, col, (x_off, y_off, 0.0))
            created[name].append(obj)
    return created, mat


if __name__ == "__main__":
    build_all()
    print(f"K-KART-M built {len(BUILDERS) * 3} SM_Kart_* objects (tint={TINT_MODE}).")
