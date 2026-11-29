#!/usr/bin/env python3
"""
M-D — Школа внутри: 4 локации (набор Interior: Hall, Class, Gym, Server)
InfoQuest HD (ІнфоКвест HD) · docs/tz-modeli.md §8 D

37 modular interior objects (with LOD0/1/2, 0 boundary edges):
  Shared Doors & Architecture:
    SM_Interior_Door_Class       (1.1 x 2.3 m, origin at left hinge X=0)
    SM_Interior_Door_Map         (1.1 x 2.3 m, purple portal door, origin at left hinge)
    SM_Interior_Window           (2.4 x 1.8 m, frame + blinds + glowing sky glass)
    SM_Interior_WallClock        (Ø 0.55 m)
  1) Hall (52 x 10 x 4.6 m):
    SM_Interior_Hall_Lockers     (2.4 x 0.55 x 2.0 m, 2-tone lockers)
    SM_Interior_Hall_NoticeBoard (2.2 x 1.3 m, cork + colorful notes, no text)
    SM_Interior_Hall_StarStand   (2.4 x 2.1 m, «Зірки класу» stand)
    SM_Interior_Hall_Cooler      (0.46 x 1.42 m, glowing blue bottle)
    SM_Interior_Hall_Bench       (2.0 x 0.50 m)
    SM_Interior_Hall_Planter     (0.65 x 1.55 m, potted indoor plant)
    SM_Interior_Hall_Extinguisher(0.30 x 0.78 m)
    SM_Interior_Hall_TrashBin    (0.42 x 0.62 m)
    SM_Interior_Hall_Turnstile   (1.80 x 1.05 m, entry gate + green pass LED)
    SM_Interior_Hall_Runner      (4.0 x 2.2 m, tileable carpet runner)
  2) Class (18 x 18 x 4.6 m):
    SM_Interior_Class_PCDesk     (1.40 x 0.75 x 1.24 m, desk + PC monitor/kbd/mouse)
    SM_Interior_Class_TeacherDesk(1.80 x 0.85 x 1.15 m, desk + laptop + books)
    SM_Interior_Class_Board      (3.40 x 1.55 m) + SM_Interior_Class_Board_Screen (MAT_Interior_Screen)
    SM_Interior_Class_Chair      (0.50 x 0.86 m)
    SM_Interior_Class_Bookshelf  (1.60 x 2.10 m, books & folders)
    SM_Interior_Class_Printer    (0.62 x 0.42 m)
    SM_Interior_Class_MiniRack   (0.75 x 1.45 m, glowing LEDs)
    SM_Interior_Class_Decor      (globe + desk cactus)
  3) Gym (24 x 16 x 7.0 m):
    SM_Interior_Gym_Hoop         (1.80 x 1.45 m, backboard + rim + net)
    SM_Interior_Gym_WallBars     (1.20 x 2.85 m, Swedish wall bars)
    SM_Interior_Gym_Mat          (2.00 x 1.20 x 0.12 m)
    SM_Interior_Gym_BallCart     (1.10 x 0.95 m, cart filled with basketballs)
    SM_Interior_Gym_Goal         (3.00 x 2.00 m, mini-football goal)
    SM_Interior_Gym_Bleachers    (4.00 x 2.10 x 1.45 m) + SM_Interior_Gym_Bleachers_COL
    SM_Interior_Gym_Scoreboard   (2.60 x 1.20 m) + SM_Interior_Gym_Scoreboard_Screen (MAT_Interior_Screen)
  4) Server (14 x 10 x 4.6 m — Story Finale):
    SM_Interior_Server_Rack      (0.90 x 1.00 x 2.35 m, glowing LED server rack)
    SM_Interior_Server_CableTray (4.00 x 0.65 m, overhead tray + glowing cables)
    SM_Interior_Server_Console   (3.20 x 2.40 m) + SM_Interior_Server_Console_Screen (MAT_Interior_Screen)
    SM_Interior_Server_Vent      (1.40 x 1.40 m, wall ventilation unit)
    SM_Interior_Server_Crystal_A (1.30 x 2.20 m, glowing purple virus crystal cluster)
    SM_Interior_Server_Crystal_B (0.85 x 1.35 m, secondary glowing purple virus crystal)

Materials:
  - MAT_Interior_Atlas  (2048x2048 T_Interior_BC + T_Interior_E, Emission Strength = 2.2)
  - MAT_Interior_Screen (256x256 T_Interior_Screen_BC + T_Interior_Screen_E, replaceable by game)
Axes: Blender Z-up, front -Y, minZ = 0 on static props, fixed SEED = 20261129.
"""

import math
import random
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Matrix, Euler

SEED = 20261129
ATLAS_RES = 2048
GRID_N = 8


# ============================================================================
# 1. PROCEDURAL 2048x2048 STYLIZED INTERIOR ATLAS + SEPARATE SCREEN MATERIAL
# ============================================================================
def _make_atlas_arrays(res=ATLAS_RES):
    rng = np.random.default_rng(SEED)
    bc = np.zeros((res, res, 4), dtype=np.float32)
    bc[:, :, 3] = 1.0
    em = np.zeros((res, res, 4), dtype=np.float32)
    em[:, :, 3] = 1.0
    tile = res // GRID_N  # 256
    yy, xx = np.mgrid[0:tile, 0:tile].astype(np.float32)
    u = xx / tile
    v = yy / tile

    def put(col, row, rgb, emissive=None):
        x0, x1 = col * tile, (col + 1) * tile
        y0, y1 = row * tile, (row + 1) * tile
        bc[y0:y1, x0:x1, :3] = np.clip(rgb, 0.0, 1.0)
        if emissive is not None:
            em[y0:y1, x0:x1, :3] = np.clip(emissive, 0.0, 1.0)

    def shaded(c_top, c_bot, grain=0.02):
        t = v[:, :, None]
        base = np.array(c_bot) * (1.0 - t) + np.array(c_top) * t
        n = rng.normal(0.0, grain, (tile, tile, 1)).astype(np.float32)
        return np.clip(base + n, 0.0, 1.0)

    def planks(c_top, c_bot, count=6, vertical=False):
        rgb = shaded(c_top, c_bot, grain=0.018)
        c = u if vertical else v
        frac = (c * count) % 1.0
        rgb[(frac < 0.05) | (frac > 0.96)] *= 0.64
        rgb[(frac >= 0.05) & (frac < 0.11)] = np.clip(rgb[(frac >= 0.05) & (frac < 0.11)] * 1.07, 0, 1)
        return rgb

    # Row 7: Woods & Furniture Surfaces
    put(0, 7, planks((0.86, 0.69, 0.46), (0.72, 0.54, 0.34), count=6))       # Warm birch school desk wood
    put(1, 7, planks((0.68, 0.45, 0.25), (0.50, 0.31, 0.16), count=5))       # Medium oak (doors, wall bars, shelves)
    put(2, 7, planks((0.35, 0.24, 0.17), (0.24, 0.16, 0.10), count=5))       # Dark walnut trim
    put(3, 7, shaded((0.96, 0.97, 0.99), (0.85, 0.88, 0.93), grain=0.012))   # Clean white school plastic/frame
    put(4, 7, shaded((0.76, 0.80, 0.86), (0.60, 0.65, 0.72), grain=0.015))   # Brushed light steel / aluminum
    put(5, 7, shaded((0.26, 0.30, 0.38), (0.16, 0.19, 0.26), grain=0.015))   # Dark charcoal chassis / server steel
    put(6, 7, shaded((0.82, 0.63, 0.41), (0.70, 0.50, 0.31), grain=0.045))   # Cork bulletin board
    # Carpet runner (royal blue + gold long side borders along V so sections tile seamlessly along X!)
    cr = shaded((0.22, 0.42, 0.78), (0.16, 0.32, 0.64), grain=0.03)
    border = ((v > 0.07) & (v < 0.14)) | ((v > 0.86) & (v < 0.93))
    cr[border] = (0.96, 0.78, 0.22)
    put(7, 7, cr)

    # Row 6: School Accent Colors (Lockers, Doors, Gym, Plants)
    put(0, 6, shaded((0.30, 0.66, 0.96), (0.18, 0.48, 0.82), grain=0.015))   # Locker sky blue
    put(1, 6, shaded((1.00, 0.80, 0.22), (0.88, 0.62, 0.08), grain=0.015))   # Locker warm gold / stars
    put(2, 6, shaded((0.60, 0.44, 0.96), (0.42, 0.26, 0.78), grain=0.015))   # Purple Map Door
    put(3, 6, shaded((0.92, 0.26, 0.24), (0.72, 0.14, 0.14), grain=0.015))   # Fire extinguisher red / basketball rim
    put(4, 6, shaded((0.24, 0.76, 0.40), (0.14, 0.54, 0.26), grain=0.022))   # Indoor plant / cactus emerald
    put(5, 6, shaded((0.96, 0.52, 0.18), (0.82, 0.36, 0.08), grain=0.025))   # Basketball / traffic cone orange
    put(6, 6, shaded((0.24, 0.54, 0.88), (0.16, 0.38, 0.70), grain=0.02))    # Gym mat blue
    put(7, 6, shaded((0.90, 0.56, 0.40), (0.74, 0.40, 0.26), grain=0.02))    # Terracotta planter pot

    # Row 5: Glowing Emissives (Monitors, Server LEDs, Virus Crystals, Water Cooler, Sky Window)
    # (0,5) PC Monitor glowing cyan screen
    mon = shaded((0.34, 0.86, 0.98), (0.14, 0.56, 0.82), grain=0.01)
    # Fake code/UI bars (no text!)
    for ry, x1 in [(0.74, 0.68), (0.62, 0.52), (0.50, 0.78), (0.38, 0.44)]:
        bar = (np.abs(v - ry) < 0.03) & (u > 0.12) & (u < x1)
        mon[bar] = (0.90, 0.98, 1.00)
    put(0, 5, mon, mon * 0.85)

    # (1,5) Server Rack Front Face with glowing green/cyan/amber LED dots & vents!
    srv = shaded((0.18, 0.22, 0.30), (0.12, 0.15, 0.22), grain=0.015)
    srv_em = np.zeros_like(srv)
    # Horizontal server blade dividers & vent slots
    blade = (v * 8) % 1.0
    srv[blade < 0.08] *= 0.45
    vent = (blade > 0.32) & (blade < 0.68) & (u > 0.10) & (u < 0.64)
    srv[vent] *= 0.55
    # Blinking status LEDs on right side of each blade
    for bi in range(8):
        cy = (bi + 0.5) / 8.0
        for cx, col_led in [(0.74, (0.20, 1.00, 0.52)), (0.82, (0.24, 0.90, 1.00)), (0.90, (1.00, 0.76, 0.18) if bi % 3 else (1.00, 0.28, 0.32))]:
            m_led = ((u - cx) ** 2 + ((v - cy) * 1.4) ** 2) < 0.00055
            srv[m_led] = col_led
            srv_em[m_led] = col_led
    put(1, 5, srv, srv_em)

    # (2,5) Glowing Purple Virus-X Crystal (Server Room Finale — Emission!)
    vc_fac = 0.09 * np.abs(np.sin(u * 11.0) * np.cos(v * 9.0))
    vc_bc = np.clip(shaded((0.86, 0.46, 1.00), (0.48, 0.14, 0.92), grain=0.01) + vc_fac[:, :, None], 0, 1)
    vc_em = np.clip(shaded((0.82, 0.38, 1.00), (0.44, 0.10, 0.88), grain=0.005) + vc_fac[:, :, None], 0, 1)
    put(2, 5, vc_bc, vc_em)

    # (3,5) Glowing Cyan Water Cooler Bottle / Turnstile Pass LED
    wt = shaded((0.55, 0.92, 1.00), (0.22, 0.72, 0.94), grain=0.01)
    put(3, 5, wt, wt * 0.55)

    # (4,5) Glowing Green Status Indicator (Turnstile / Printer / Map Door rune)
    gl = shaded((0.30, 1.00, 0.58), (0.14, 0.84, 0.40), grain=0.005)
    put(4, 5, gl, gl * 0.95)

    # (5,5) Bright Daylight Window Glass (soft sky-blue emission)
    wg = shaded((0.86, 0.96, 1.00), (0.58, 0.84, 0.98), grain=0.008)
    put(5, 5, wg, wg * 0.45)

    # (6,5) Backboard White + Red Shooter Square
    bb = shaded((0.97, 0.98, 1.00), (0.88, 0.91, 0.95), grain=0.008)
    sq = ((np.abs(u - 0.5) < 0.22) & (np.abs(v - 0.34) < 0.20)) & ~((np.abs(u - 0.5) < 0.17) & (np.abs(v - 0.34) < 0.15))
    bb[sq] = (0.92, 0.22, 0.20)
    rim_b = (u < 0.05) | (u > 0.95) | (v < 0.05) | (v > 0.95)
    bb[rim_b] = (0.92, 0.22, 0.20)
    put(6, 5, bb)

    # (7,5) Stylized Net Mesh (Goal & Basketball Net — solid opaque bright white crisscross)
    nt = shaded((0.96, 0.97, 0.99), (0.84, 0.88, 0.94), grain=0.01)
    mesh_g = (np.abs(np.sin((u + v) * 14 * math.pi)) < 0.18) | (np.abs(np.sin((u - v) * 14 * math.pi)) < 0.18)
    nt[~mesh_g] *= 0.82
    put(7, 5, nt)

    # Row 4: Books, Notes, Clock Face, Vent Louvers, Globe
    # (0,4) Colorful Bookshelf Spines
    bk = np.zeros((tile, tile, 3), dtype=np.float32)
    bcols = [(0.92, 0.28, 0.28), (0.28, 0.64, 0.96), (0.24, 0.76, 0.44), (1.00, 0.78, 0.22), (0.64, 0.42, 0.96), (0.98, 0.56, 0.20)]
    bi = np.floor(u * 12).astype(np.int32)
    for k, col_b in enumerate(bcols):
        bk[(bi % len(bcols)) == k] = col_b
    bk[((u * 12) % 1.0) < 0.09] *= 0.45
    bk[(v > 0.72) & (v < 0.78)] = (0.98, 0.96, 0.90)
    put(0, 4, bk * (0.85 + 0.15 * v[:, :, None]))

    # (1,4) Clock Face (white dial + 12 tick marks)
    ck = shaded((0.99, 0.99, 1.00), (0.92, 0.94, 0.97), grain=0.005)
    dx, dy = u - 0.5, v - 0.5
    rad = np.hypot(dx, dy)
    ang = np.arctan2(dy, dx)
    ticks = (rad > 0.34) & (rad < 0.44) & (np.abs(np.sin(ang * 6.0)) < 0.12)
    ck[ticks] = (0.14, 0.18, 0.28)
    ck[rad < 0.04] = (0.92, 0.24, 0.22)
    put(1, 4, ck)

    # (2,4) Industrial Vent Louver Slats
    vl = shaded((0.52, 0.58, 0.66), (0.34, 0.39, 0.47), grain=0.015)
    vl[((v * 10) % 1.0) < 0.35] *= 0.42
    put(2, 4, vl)

    # (3,4) Globe (ocean blue + green stylized continents)
    gl_m = shaded((0.20, 0.62, 0.94), (0.12, 0.46, 0.80), grain=0.01)
    land = (np.sin(u * 9.0 + 0.8) * np.cos(v * 7.0 - 0.4) + 0.3 * np.sin(u * 17.0)) > 0.22
    gl_m[land] = (0.28, 0.78, 0.40)
    put(3, 4, gl_m)

    # (4,4) Colorful Data Cables (cyan/magenta/gold parallel bundles)
    cb = shaded((0.22, 0.26, 0.34), (0.16, 0.19, 0.26), grain=0.01)
    cb_em = np.zeros_like(cb)
    for cx, c_col in [(0.24, (0.24, 0.92, 1.00)), (0.50, (0.78, 0.36, 1.00)), (0.76, (1.00, 0.80, 0.22))]:
        m_c = np.abs(u - cx) < 0.08
        cb[m_c] = c_col
        cb_em[m_c] = np.array(c_col) * 0.65
    put(4, 4, cb, cb_em)

    # (5,4) Mint/Pink sticky notes / posters (no text!)
    put(5, 4, shaded((1.00, 0.92, 0.48), (0.96, 0.82, 0.32), grain=0.015))
    put(6, 4, shaded((1.00, 0.56, 0.72), (0.92, 0.38, 0.56), grain=0.015))
    put(7, 4, shaded((0.50, 0.92, 0.78), (0.32, 0.78, 0.64), grain=0.015))

    return bc, em


def create_interior_materials():
    # 1) Main Atlas Material
    if "MAT_Interior_Atlas" in bpy.data.materials:
        mat_atlas = bpy.data.materials["MAT_Interior_Atlas"]
    else:
        bc_arr, em_arr = _make_atlas_arrays(ATLAS_RES)

        def _img(name, arr, res):
            if name in bpy.data.images:
                bpy.data.images.remove(bpy.data.images[name])
            im = bpy.data.images.new(name, width=res, height=res, alpha=False, float_buffer=False)
            im.pixels.foreach_set(arr.ravel())
            im.pack()
            return im

        im_bc = _img("T_Interior_BC", bc_arr, ATLAS_RES)
        im_em = _img("T_Interior_E", em_arr, ATLAS_RES)

        mat_atlas = bpy.data.materials.new("MAT_Interior_Atlas")
        mat_atlas.use_nodes = True
        nt = mat_atlas.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Roughness"].default_value = 0.62
        bsdf.inputs["Emission Strength"].default_value = 2.2
        t_bc = nt.nodes.new("ShaderNodeTexImage"); t_bc.image = im_bc
        t_em = nt.nodes.new("ShaderNodeTexImage"); t_em.image = im_em
        nt.links.new(t_bc.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(t_em.outputs["Color"], bsdf.inputs["Emission Color"])
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # 2) Separate Replaceable Screen Material (MAT_Interior_Screen per §8 D!)
    if "MAT_Interior_Screen" in bpy.data.materials:
        mat_scr = bpy.data.materials["MAT_Interior_Screen"]
    else:
        sres = 256
        yy, xx = np.mgrid[0:sres, 0:sres].astype(np.float32) / sres
        sbc = np.zeros((sres, sres, 4), dtype=np.float32); sbc[:, :, 3] = 1.0
        sem = np.zeros((sres, sres, 4), dtype=np.float32); sem[:, :, 3] = 1.0
        # Deep tech navy screen with subtle cyan grid (game replaces texture at runtime)
        base = np.stack([0.08 + 0.06 * yy, 0.16 + 0.18 * yy, 0.30 + 0.24 * yy], axis=-1)
        grid = ((xx * 16) % 1.0 < 0.05) | ((yy * 10) % 1.0 < 0.06)
        base[grid] = (0.20, 0.62, 0.82)
        sbc[:, :, :3] = np.clip(base, 0, 1)
        sem[:, :, :3] = np.clip(base * 0.85, 0, 1)

        def _simg(name, arr):
            if name in bpy.data.images:
                bpy.data.images.remove(bpy.data.images[name])
            im = bpy.data.images.new(name, width=sres, height=sres, alpha=False, float_buffer=False)
            im.pixels.foreach_set(arr.ravel())
            im.pack()
            return im

        mat_scr = bpy.data.materials.new("MAT_Interior_Screen")
        mat_scr.use_nodes = True
        nt = mat_scr.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Roughness"].default_value = 0.25
        bsdf.inputs["Emission Strength"].default_value = 1.8
        t_bc = nt.nodes.new("ShaderNodeTexImage"); t_bc.image = _simg("T_Interior_Screen_BC", sbc)
        t_em = nt.nodes.new("ShaderNodeTexImage"); t_em.image = _simg("T_Interior_Screen_E", sem)
        nt.links.new(t_bc.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(t_em.outputs["Color"], bsdf.inputs["Emission Color"])
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    return mat_atlas, mat_scr


# ============================================================================
# 2. ROBUST BMESH BUILDER
# ============================================================================
class MeshBuilder:
    def __init__(self, full_uv=False):
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.full_uv = full_uv

    def _snap(self):
        return set(self.bm.faces)

    def _diff(self, prev):
        return [f for f in self.bm.faces if f not in prev]

    def _apply_uv(self, faces, tile_xy, smooth=False):
        if self.full_uv:
            u0, u1, v0, v1 = 0.02, 0.98, 0.02, 0.98
        else:
            col, row = tile_xy
            pad = 0.008
            u0 = col / GRID_N + pad
            u1 = (col + 1) / GRID_N - pad
            v0 = row / GRID_N + pad
            v1 = (row + 1) / GRID_N - pad

        verts = {v for f in faces for v in f.verts}
        if not verts:
            return
        xs = [v.co.x for v in verts]
        ys = [v.co.y for v in verts]
        zs = [v.co.z for v in verts]
        dx = max(max(xs) - min(xs), 1e-4)
        dy = max(max(ys) - min(ys), 1e-4)
        dz = max(max(zs) - min(zs), 1e-4)
        mx, my, mz = min(xs), min(ys), min(zs)

        for f in faces:
            f.smooth = smooth
            n = f.normal
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            for l in f.loops:
                co = l.vert.co
                if az >= ax and az >= ay:
                    lu, lv = (co.x - mx) / dx, (co.y - my) / dy
                elif ax >= ay:
                    lu, lv = (co.y - my) / dy, (co.z - mz) / dz
                else:
                    lu, lv = (co.x - mx) / dx, (co.z - mz) / dz
                l[self.uv_layer].uv = (u0 + lu * (u1 - u0), v0 + lv * (v1 - v0))

    def _xform(self, faces, loc=(0, 0, 0), rot=(0, 0, 0)):
        verts = list({v for f in faces for v in f.verts})
        if any(rot):
            bmesh.ops.transform(self.bm, matrix=Euler(rot, 'XYZ').to_matrix().to_4x4(), verts=verts)
        if any(loc):
            bmesh.ops.translate(self.bm, vec=Vector(loc), verts=verts)

    def box(self, size, loc=(0, 0, 0), rot=(0, 0, 0), tile=(0, 7), bevel=0.0, smooth=False):
        prev = self._snap()
        bmesh.ops.create_cube(self.bm, size=1.0, matrix=Matrix.Diagonal((*size, 1.0)))
        faces = self._diff(prev)
        if bevel > 0.0:
            edges = list({e for f in faces for e in f.edges})
            bmesh.ops.bevel(self.bm, geom=edges, offset=bevel, segments=1, affect='EDGES', clamp_overlap=True)
            faces = self._diff(prev)
        self._xform(faces, loc, rot)
        self._apply_uv(faces, tile, smooth=smooth)
        return faces

    def cyl(self, r1, r2, h, segs=12, loc=(0, 0, 0), rot=(0, 0, 0), tile=(0, 7), smooth=True):
        prev = self._snap()
        bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=h)
        faces = self._diff(prev)
        self._xform(faces, loc, rot)
        self._apply_uv(faces, tile, smooth=smooth)
        return faces

    def sphere(self, r, segs=12, rings=8, scale=(1, 1, 1), loc=(0, 0, 0), rot=(0, 0, 0), tile=(0, 7), smooth=True):
        prev = self._snap()
        bmesh.ops.create_uvsphere(self.bm, u_segments=segs, v_segments=rings, radius=r)
        faces = self._diff(prev)
        if scale != (1, 1, 1):
            verts = list({v for f in faces for v in f.verts})
            bmesh.ops.transform(self.bm, matrix=Matrix.Diagonal((*scale, 1.0)), verts=verts)
        self._xform(faces, loc, rot)
        self._apply_uv(faces, tile, smooth=smooth)
        return faces

    def spire(self, r_base, r_mid, h, segs=6, loc=(0, 0, 0), rot=(0, 0, 0), tile=(2, 5)):
        """Closed faceted crystal spire (0 boundary edges)."""
        prev = self._snap()
        prof = [(r_base, 0.0), (r_mid, h * 0.66), (0.012, h)]
        rings = []
        for r, z in prof:
            ring = [self.bm.verts.new((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), z)) for i in range(segs)]
            rings.append(ring)
        for j in range(len(rings) - 1):
            for i in range(segs):
                ni = (i + 1) % segs
                self.bm.faces.new((rings[j][i], rings[j][ni], rings[j + 1][ni], rings[j + 1][i]))
        self.bm.faces.new(list(reversed(rings[0])))
        self.bm.faces.new(rings[-1])
        faces = self._diff(prev)
        bmesh.ops.recalc_face_normals(self.bm, faces=faces)
        self._xform(faces, loc, rot)
        self._apply_uv(faces, tile, smooth=False)
        return faces

    def to_object(self, name, mat, col, loc=(0, 0, 0)):
        bmesh.ops.remove_doubles(self.bm, verts=list(self.bm.verts), dist=1e-4)
        bmesh.ops.recalc_face_normals(self.bm, faces=list(self.bm.faces))
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me)
        self.bm.free()
        if mat is not None:
            me.materials.append(mat)
        ob = bpy.data.objects.new(name, me)
        ob.location = Vector(loc)
        col.objects.link(ob)
        return ob


# Tile constants
T_BIRCH   = (0, 7); T_OAK     = (1, 7); T_WALNUT  = (2, 7); T_WHITE   = (3, 7)
T_STEEL   = (4, 7); T_DARK    = (5, 7); T_CORK    = (6, 7); T_CARPET  = (7, 7)

T_BLUE    = (0, 6); T_GOLD    = (1, 6); T_PURPLE  = (2, 6); T_RED     = (3, 6)
T_GREEN   = (4, 6); T_ORANGE  = (5, 6); T_MATBLUE = (6, 6); T_POT     = (7, 6)

T_MON     = (0, 5); T_SRV_LED = (1, 5); T_VIRUS   = (2, 5); T_WATER   = (3, 5)
T_LED_GRN = (4, 5); T_WIN     = (5, 5); T_BBOARD  = (6, 5); T_NET     = (7, 5)

T_BOOKS   = (0, 4); T_CLOCK   = (1, 4); T_VENT    = (2, 4); T_GLOBE   = (3, 4)
T_CABLES  = (4, 4); T_NOTE_Y  = (5, 4); T_NOTE_P  = (6, 4); T_NOTE_M  = (7, 4)


# ============================================================================
# 3. SHARED DOORS & ARCHITECTURAL PROPS
# ============================================================================
def build_door(purple=False, lod=0):
    """Hinged door (1.1 x 2.3 m): origin at LEFT HINGE (0,0,0), extends +X to +1.10 m."""
    mb = MeshBuilder()
    bv = 0.015 if lod == 0 else 0.0
    body_t = T_PURPLE if purple else T_OAK
    mb.box((1.06, 0.075, 2.28), loc=(0.53, 0, 1.14), tile=body_t, bevel=bv)
    # Recessed decorative upper window or glowing map rune
    if purple:
        mb.box((0.52, 0.095, 0.72), loc=(0.53, 0, 1.54), tile=T_VIRUS, bevel=bv * 0.5)
        mb.box((0.64, 0.09, 0.08), loc=(0.53, 0, 1.96), tile=T_GOLD)
        mb.box((0.64, 0.09, 0.08), loc=(0.53, 0, 1.12), tile=T_GOLD)
    else:
        mb.box((0.54, 0.09, 0.72), loc=(0.53, 0, 1.56), tile=T_WIN)
    # Handles on both sides near +X = 0.94 m
    mb.box((0.16, 0.16, 0.045), loc=(0.92, 0, 1.02), tile=T_GOLD if purple else T_STEEL, bevel=bv * 0.4)
    # Hinge barrels right along X = 0
    if lod < 2:
        for hz in (0.42, 1.82):
            mb.cyl(0.028, 0.028, 0.14, segs=8, loc=(0.0, 0, hz), tile=T_DARK)
    return mb


def build_window(lod=0):
    """School window (2.4 x 1.8 m) with blinds & sunlit glass."""
    mb = MeshBuilder()
    bv = 0.018 if lod == 0 else 0.0
    mb.box((2.40, 0.18, 0.14), loc=(0, 0, 0.07), tile=T_WHITE, bevel=bv)
    mb.box((2.40, 0.18, 0.14), loc=(0, 0, 1.73), tile=T_WHITE, bevel=bv)
    for sx in (-1.13, 0.0, 1.13):
        mb.box((0.14, 0.16, 1.70), loc=(sx, 0, 0.90), tile=T_WHITE, bevel=bv)
    mb.box((2.16, 0.06, 1.54), loc=(0, 0.02, 0.90), tile=T_WIN)
    # Top rolled blinds
    if lod < 2:
        for bz in (1.56, 1.44, 1.32):
            mb.box((2.14, 0.06, 0.05), loc=(0, -0.05, bz), rot=(0.25, 0, 0), tile=T_BIRCH)
    return mb


def build_wall_clock(lod=0):
    """Round school wall clock (Ø 0.55 m)."""
    mb = MeshBuilder()
    segs = 18 if lod == 0 else (12 if lod == 1 else 8)
    mb.cyl(0.275, 0.275, 0.09, segs=segs, loc=(0, 0, 0.275), rot=(math.pi / 2, 0, 0), tile=T_DARK)
    mb.cyl(0.23, 0.23, 0.098, segs=segs, loc=(0, -0.004, 0.275), rot=(math.pi / 2, 0, 0), tile=T_CLOCK)
    if lod < 2:
        mb.box((0.025, 0.03, 0.15), loc=(0, -0.055, 0.34), tile=T_DARK)
        mb.box((0.12, 0.03, 0.025), loc=(0.05, -0.055, 0.275), tile=T_RED)
    return mb


# ============================================================================
# 4. HALL (Коридор) PROPS
# ============================================================================
def build_hall_lockers(lod=0):
    """Row of 4 two-tone school lockers (2.4 x 0.55 x 2.0 m)."""
    mb = MeshBuilder()
    bv = 0.015 if lod == 0 else 0.0
    mb.box((2.40, 0.54, 0.10), loc=(0, 0, 0.05), tile=T_DARK)
    mb.box((2.40, 0.54, 1.90), loc=(0, 0.02, 1.05), tile=T_STEEL, bevel=bv)
    for i in range(4):
        x = -0.885 + i * 0.59
        tc = T_BLUE if i % 2 == 0 else T_GOLD
        mb.box((0.55, 0.05, 1.82), loc=(x, -0.26, 1.05), tile=tc, bevel=bv)
        if lod < 2:
            mb.box((0.32, 0.03, 0.12), loc=(x, -0.29, 1.72), tile=T_DARK)
            mb.box((0.04, 0.05, 0.14), loc=(x + 0.18, -0.30, 1.06), tile=T_DARK)
    return mb


def build_hall_notice_board(lod=0):
    """Bulletin board (2.2 x 1.3 m) with colorful pinned notes (no text)."""
    mb = MeshBuilder()
    bv = 0.015 if lod == 0 else 0.0
    mb.box((2.20, 0.10, 1.30), loc=(0, 0, 0.65), tile=T_OAK, bevel=bv)
    mb.box((2.02, 0.11, 1.12), loc=(0, -0.01, 0.65), tile=T_CORK)
    if lod < 2:
        notes = [(-0.68, 0.86, 0.34, 0.42, T_NOTE_Y), (-0.18, 0.82, 0.40, 0.34, T_NOTE_M),
                 (0.42, 0.86, 0.36, 0.40, T_NOTE_P), (-0.42, 0.36, 0.42, 0.32, T_WHITE),
                 (0.28, 0.38, 0.46, 0.34, T_NOTE_Y)]
        for nx, nz, nw, nh, tc in notes:
            mb.box((nw, 0.03, nh), loc=(nx, -0.07, nz), tile=tc)
    return mb


def build_hall_star_stand(lod=0):
    """«Зірки класу» trophy & star display stand (2.4 x 0.35 x 2.1 m)."""
    mb = MeshBuilder()
    bv = 0.018 if lod == 0 else 0.0
    mb.box((2.40, 0.36, 0.22), loc=(0, 0, 0.11), tile=T_WALNUT, bevel=bv)
    mb.box((2.26, 0.14, 1.72), loc=(0, 0.08, 1.08), tile=T_MATBLUE, bevel=bv)
    mb.box((2.38, 0.22, 0.16), loc=(0, 0.04, 2.02), tile=T_GOLD, bevel=bv)
    # 3 golden trophy stars / plaques
    for sx in (-0.68, 0.0, 0.68):
        mb.box((0.46, 0.08, 0.56), loc=(sx, -0.02, 1.38), tile=T_WHITE, bevel=bv * 0.5)
        mb.box((0.20, 0.09, 0.20), loc=(sx, -0.04, 1.44), rot=(0, math.pi / 4, 0), tile=T_GOLD)
    # Trophy shelf & cup
    mb.box((2.10, 0.28, 0.08), loc=(0, -0.06, 0.82), tile=T_BIRCH, bevel=bv * 0.5)
    if lod < 2:
        mb.cyl(0.08, 0.14, 0.26, segs=10, loc=(0, -0.08, 0.99), tile=T_GOLD)
    return mb


def build_hall_cooler(lod=0):
    """Water dispenser cooler (0.46 x 0.46 x 1.42 m) with glowing blue jug."""
    mb = MeshBuilder()
    segs = 14 if lod == 0 else (10 if lod == 1 else 6)
    bv = 0.018 if lod == 0 else 0.0
    mb.box((0.44, 0.44, 0.94), loc=(0, 0, 0.47), tile=T_WHITE, bevel=bv)
    mb.box((0.36, 0.12, 0.24), loc=(0, -0.18, 0.64), tile=T_DARK)
    if lod < 2:
        mb.box((0.05, 0.06, 0.06), loc=(-0.08, -0.24, 0.72), tile=T_RED)
        mb.box((0.05, 0.06, 0.06), loc=(0.08, -0.24, 0.72), tile=T_BLUE)
    # Glowing blue water jug on top
    mb.cyl(0.17, 0.17, 0.46, segs=segs, loc=(0, 0, 1.18), tile=T_WATER)
    mb.cyl(0.10, 0.17, 0.06, segs=segs, loc=(0, 0, 0.96), tile=T_WATER)
    return mb


def build_hall_bench(lod=0):
    """Hallway wooden bench (2.0 x 0.50 x 0.50 m)."""
    mb = MeshBuilder()
    bv = 0.015 if lod == 0 else 0.0
    for sx in (-0.84, 0.84):
        mb.box((0.08, 0.46, 0.42), loc=(sx, 0, 0.21), tile=T_DARK, bevel=bv * 0.4)
    for sy in (-0.15, 0.0, 0.15) if lod < 2 else (0.0,):
        mb.box((2.00, 0.13 if lod < 2 else 0.48, 0.07), loc=(0, sy, 0.465), tile=T_BIRCH, bevel=bv)
    return mb


def build_hall_planter(lod=0):
    """Potted stylized indoor plant (0.65 x 0.65 x 1.55 m)."""
    mb = MeshBuilder()
    segs = 12 if lod == 0 else (8 if lod == 1 else 6)
    mb.cyl(0.24, 0.32, 0.52, segs=segs, loc=(0, 0, 0.26), tile=T_POT)
    mb.cyl(0.28, 0.28, 0.05, segs=segs, loc=(0, 0, 0.51), tile=T_WALNUT)
    mb.cyl(0.05, 0.04, 0.68, segs=max(6, segs // 2), loc=(0, 0, 0.84), tile=T_OAK)
    # Lush stylized foliage crown puffs
    puffs = [(0, 0, 1.28, 0.30), (-0.18, -0.10, 1.14, 0.22), (0.18, 0.08, 1.16, 0.23), (0.04, -0.16, 1.06, 0.19)] if lod < 2 else [(0, 0, 1.24, 0.33)]
    for px, py, pz, pr in puffs:
        mb.sphere(pr, segs=segs, rings=max(5, segs // 2), loc=(px, py, pz), tile=T_GREEN)
    return mb


def build_hall_extinguisher(lod=0):
    """Red fire extinguisher (0.30 x 0.30 x 0.78 m)."""
    mb = MeshBuilder()
    segs = 12 if lod == 0 else (8 if lod == 1 else 6)
    mb.cyl(0.11, 0.11, 0.54, segs=segs, loc=(0, 0, 0.27), tile=T_RED)
    mb.sphere(0.11, segs=segs, rings=6, loc=(0, 0, 0.54), tile=T_RED)
    mb.cyl(0.035, 0.035, 0.14, segs=8, loc=(0, 0, 0.68), tile=T_DARK)
    mb.box((0.18, 0.04, 0.04), loc=(0.06, 0, 0.74), tile=T_DARK)
    if lod < 2:
        mb.cyl(0.025, 0.05, 0.18, segs=6, loc=(-0.13, 0, 0.52), rot=(0, 0.35, 0), tile=T_DARK)
    return mb


def build_hall_trashbin(lod=0):
    """School corridor trash bin (0.42 x 0.42 x 0.62 m)."""
    mb = MeshBuilder()
    segs = 12 if lod == 0 else 8
    mb.cyl(0.16, 0.21, 0.56, segs=segs, loc=(0, 0, 0.28), tile=T_STEEL)
    mb.cyl(0.22, 0.22, 0.06, segs=segs, loc=(0, 0, 0.59), tile=T_BLUE)
    return mb


def build_hall_turnstile(lod=0):
    """School entry turnstile gate (1.80 x 0.80 x 1.05 m) with green LED indicator."""
    mb = MeshBuilder()
    bv = 0.018 if lod == 0 else 0.0
    for sx in (-0.72, 0.72):
        mb.box((0.32, 0.80, 0.98), loc=(sx, 0, 0.49), tile=T_STEEL, bevel=bv)
        mb.box((0.34, 0.82, 0.08), loc=(sx, 0, 1.00), tile=T_DARK, bevel=bv * 0.5)
        mb.box((0.14, 0.04, 0.10), loc=(sx, -0.41, 0.84), tile=T_LED_GRN)
    # Tripod barrier bars in center passage
    mb.cyl(0.03, 0.03, 0.62, segs=8, loc=(-0.26, 0, 0.76), rot=(0, math.pi / 2, 0), tile=T_STEEL)
    mb.cyl(0.03, 0.03, 0.62, segs=8, loc=(0.26, 0, 0.76), rot=(0, math.pi / 2, 0), tile=T_STEEL)
    return mb


def build_hall_runner(lod=0):
    """Tileable blue-gold hallway carpet runner (4.0 x 2.2 x 0.03 m)."""
    mb = MeshBuilder()
    mb.box((4.00, 2.20, 0.03), loc=(0, 0, 0.015), tile=T_CARPET)
    return mb


# ============================================================================
# 5. CLASS (Класс информатики) PROPS
# ============================================================================
def build_class_pcdesk(lod=0):
    """Student desk + PC monitor, keyboard, mouse & mini-tower (1.40 x 0.75 x 1.24 m)."""
    mb = MeshBuilder()
    bv = 0.014 if lod == 0 else 0.0
    # Desk legs & tabletop
    for sx in (-0.64, 0.64):
        for sy in (-0.31, 0.31):
            mb.box((0.055, 0.055, 0.74), loc=(sx, sy, 0.37), tile=T_DARK)
    mb.box((1.40, 0.74, 0.055), loc=(0, 0, 0.75), tile=T_BIRCH, bevel=bv)
    # Monitor stand + glowing cyan screen
    mb.box((0.20, 0.16, 0.03), loc=(-0.10, 0.14, 0.79), tile=T_DARK)
    mb.box((0.07, 0.05, 0.16), loc=(-0.10, 0.16, 0.87), tile=T_DARK)
    mb.box((0.64, 0.05, 0.39), loc=(-0.10, 0.14, 1.05), tile=T_DARK, bevel=bv * 0.6)
    mb.box((0.58, 0.02, 0.33), loc=(-0.10, 0.11, 1.05), tile=T_MON)
    # PC tower on right
    mb.box((0.22, 0.44, 0.44), loc=(0.48, 0.06, 0.99), tile=T_DARK, bevel=bv * 0.6)
    if lod < 2:
        mb.box((0.04, 0.02, 0.04), loc=(0.48, -0.165, 1.12), tile=T_LED_GRN)
        # Keyboard + mouse
        mb.box((0.44, 0.15, 0.025), loc=(-0.14, -0.14, 0.79), tile=T_STEEL, bevel=0.005)
        mb.box((0.07, 0.11, 0.03), loc=(0.18, -0.14, 0.79), tile=T_WHITE, bevel=0.008)
    return mb


def build_class_teacher_desk(lod=0):
    """Teacher desk with drawers, laptop & book stack (1.80 x 0.85 x 1.15 m)."""
    mb = MeshBuilder()
    bv = 0.016 if lod == 0 else 0.0
    mb.box((1.80, 0.84, 0.06), loc=(0, 0, 0.77), tile=T_OAK, bevel=bv)
    mb.box((0.46, 0.74, 0.74), loc=(0.62, 0, 0.37), tile=T_BIRCH, bevel=bv)
    mb.box((0.07, 0.74, 0.74), loc=(-0.82, 0, 0.37), tile=T_OAK)
    mb.box((1.24, 0.04, 0.56), loc=(-0.22, -0.34, 0.46), tile=T_OAK)
    # Open laptop
    mb.box((0.38, 0.26, 0.025), loc=(-0.12, 0.02, 0.81), tile=T_STEEL)
    mb.box((0.38, 0.025, 0.26), loc=(-0.12, 0.15, 0.93), rot=(-0.22, 0, 0), tile=T_DARK)
    mb.box((0.34, 0.015, 0.22), loc=(-0.12, 0.135, 0.93), rot=(-0.22, 0, 0), tile=T_MON)
    if lod < 2:
        # Stack of books on left
        mb.box((0.28, 0.22, 0.05), loc=(-0.58, -0.05, 0.825), tile=T_BLUE)
        mb.box((0.26, 0.20, 0.05), loc=(-0.57, -0.04, 0.875), rot=(0, 0, 0.18), tile=T_RED)
    return mb


def build_class_board(lod=0):
    """Interactive classroom smartboard frame (3.40 x 0.16 x 1.55 m)."""
    mb = MeshBuilder()
    bv = 0.016 if lod == 0 else 0.0
    mb.box((3.40, 0.12, 1.55), loc=(0, 0.04, 0.775), tile=T_WHITE, bevel=bv)
    mb.box((3.26, 0.14, 0.08), loc=(0, -0.04, 0.04), tile=T_STEEL, bevel=bv * 0.4)
    if lod < 2:
        for mx, tc in [(-0.4, T_BLUE), (-0.15, T_RED), (0.1, T_GREEN)]:
            mb.cyl(0.016, 0.016, 0.14, segs=6, loc=(mx, -0.07, 0.095), rot=(0, math.pi / 2, 0), tile=tc)
    return mb


def build_screen_quad(w, h, y_off, z_center):
    """Replaceable screen mesh using MAT_Interior_Screen (thin closed box, 0 boundary edges)."""
    mb = MeshBuilder(full_uv=True)
    mb.box((w, 0.03, h), loc=(0, y_off, z_center), tile=(0, 0))
    return mb


def build_class_chair(lod=0):
    """Ergonomic school chair (0.50 x 0.52 x 0.86 m)."""
    mb = MeshBuilder()
    bv = 0.012 if lod == 0 else 0.0
    for sx in (-0.20, 0.20):
        for sy in (-0.20, 0.20):
            mb.box((0.038, 0.038, 0.45), loc=(sx, sy, 0.225), tile=T_DARK)
    mb.box((0.46, 0.44, 0.05), loc=(0, 0, 0.46), tile=T_BLUE, bevel=bv)
    for sx in (-0.18, 0.18):
        mb.box((0.038, 0.038, 0.40), loc=(sx, 0.20, 0.65), tile=T_DARK)
    mb.box((0.46, 0.05, 0.28), loc=(0, 0.21, 0.72), tile=T_BLUE, bevel=bv)
    return mb


def build_class_bookshelf(lod=0):
    """Classroom wooden cabinet with colorful books (1.60 x 0.45 x 2.10 m)."""
    mb = MeshBuilder()
    bv = 0.015 if lod == 0 else 0.0
    mb.box((1.60, 0.44, 2.10), loc=(0, 0, 1.05), tile=T_OAK, bevel=bv)
    # 3 visible shelves of colorful books on front (-Y)
    for sz in (0.48, 1.04, 1.60):
        mb.box((1.44, 0.08, 0.36), loc=(0, -0.20, sz), tile=T_BOOKS)
        mb.box((1.48, 0.10, 0.05), loc=(0, -0.20, sz - 0.20), tile=T_BIRCH)
    return mb


def build_class_printer(lod=0):
    """Classroom laser printer (0.62 x 0.52 x 0.42 m)."""
    mb = MeshBuilder()
    bv = 0.016 if lod == 0 else 0.0
    mb.box((0.60, 0.48, 0.34), loc=(0, 0, 0.17), tile=T_WHITE, bevel=bv)
    mb.box((0.42, 0.12, 0.18), loc=(0, 0.12, 0.36), rot=(-0.28, 0, 0), tile=T_STEEL)
    mb.box((0.38, 0.18, 0.04), loc=(0, -0.22, 0.10), tile=T_WHITE)
    mb.box((0.05, 0.03, 0.05), loc=(0.22, -0.245, 0.26), tile=T_LED_GRN)
    return mb


def build_class_mini_rack(lod=0):
    """Small classroom server rack (0.75 x 0.70 x 1.45 m) with glowing LEDs."""
    mb = MeshBuilder()
    bv = 0.018 if lod == 0 else 0.0
    mb.box((0.75, 0.70, 1.45), loc=(0, 0, 0.725), tile=T_DARK, bevel=bv)
    mb.box((0.64, 0.04, 1.28), loc=(0, -0.34, 0.74), tile=T_SRV_LED)
    return mb


def build_class_decor(lod=0):
    """Desk globe + small potted cactus pair (0.68 x 0.36 x 0.56 m)."""
    mb = MeshBuilder()
    segs = 14 if lod == 0 else (10 if lod == 1 else 6)
    # Globe on left (-X)
    mb.cyl(0.11, 0.09, 0.04, segs=segs, loc=(-0.18, 0, 0.02), tile=T_WALNUT)
    mb.cyl(0.025, 0.025, 0.14, segs=8, loc=(-0.18, 0, 0.10), tile=T_GOLD)
    mb.sphere(0.17, segs=segs, rings=max(6, segs // 2), loc=(-0.18, 0, 0.34), rot=(0.25, 0.3, 0), tile=T_GLOBE)
    # Cute potted cactus on right (+X)
    mb.cyl(0.075, 0.095, 0.14, segs=segs, loc=(0.18, 0, 0.07), tile=T_POT)
    mb.cyl(0.055, 0.050, 0.24, segs=segs, loc=(0.18, 0, 0.24), tile=T_GREEN)
    mb.sphere(0.050, segs=segs, rings=6, loc=(0.18, 0, 0.36), tile=T_GREEN)
    if lod < 2:
        mb.cyl(0.032, 0.028, 0.12, segs=8, loc=(0.25, 0, 0.26), rot=(0, 0.55, 0), tile=T_GREEN)
    return mb


# ============================================================================
# 6. GYM (Спортзал) PROPS
# ============================================================================
def build_gym_hoop(lod=0):
    """Wall-mounted basketball backboard, orange rim & net (1.80 x 1.15 x 1.45 m)."""
    mb = MeshBuilder()
    segs = 14 if lod == 0 else (10 if lod == 1 else 6)
    bv = 0.015 if lod == 0 else 0.0
    # Wall mount struts
    for sx in (-0.52, 0.52):
        mb.box((0.08, 0.56, 0.08), loc=(sx, 0.30, 0.90), tile=T_DARK)
        mb.box((0.08, 0.56, 0.08), loc=(sx, 0.30, 0.36), tile=T_DARK)
    # Backboard
    mb.box((1.80, 0.08, 1.15), loc=(0, 0, 0.72), tile=T_BBOARD, bevel=bv)
    # Orange rim + stylized white net
    mb.cyl(0.26, 0.26, 0.04, segs=segs, loc=(0, -0.32, 0.34), tile=T_RED)
    mb.cyl(0.16, 0.24, 0.42, segs=segs, loc=(0, -0.32, 0.13), tile=T_NET)
    return mb


def build_gym_wallbars(lod=0):
    """Swedish wooden wall bars / шведська стінка (1.20 x 0.36 x 2.85 m)."""
    mb = MeshBuilder()
    bv = 0.012 if lod == 0 else 0.0
    for sx in (-0.54, 0.54):
        mb.box((0.08, 0.16, 2.85), loc=(sx, 0.08, 1.425), tile=T_OAK, bevel=bv)
        # Top pull-up overhang arms
        mb.box((0.08, 0.34, 0.12), loc=(sx, -0.10, 2.72), tile=T_OAK, bevel=bv)
    n_rungs = 11 if lod == 0 else (7 if lod == 1 else 5)
    for i in range(n_rungs):
        z = 0.24 + i * (2.36 / max(1, n_rungs - 1))
        mb.cyl(0.026, 0.026, 1.08, segs=8 if lod < 2 else 6, loc=(0, 0.04, z), rot=(0, math.pi / 2, 0), tile=T_BIRCH)
    # Top overhang pull-up bar
    mb.cyl(0.028, 0.028, 1.16, segs=8, loc=(0, -0.24, 2.72), rot=(0, math.pi / 2, 0), tile=T_RED)
    return mb


def build_gym_mat(lod=0):
    """Cushioned blue gymnastic mat (2.00 x 1.20 x 0.12 m)."""
    mb = MeshBuilder()
    mb.box((2.00, 1.20, 0.12), loc=(0, 0, 0.06), tile=T_MATBLUE, bevel=0.025 if lod == 0 else 0.0)
    return mb


def build_gym_ballcart(lod=0):
    """Rolling gym ball cage filled with basketballs (1.10 x 0.75 x 0.95 m)."""
    mb = MeshBuilder()
    bv = 0.012 if lod == 0 else 0.0
    # Frame posts & rails
    for sx in (-0.50, 0.50):
        for sy in (-0.33, 0.33):
            mb.box((0.05, 0.05, 0.86), loc=(sx, sy, 0.50), tile=T_STEEL)
            mb.cyl(0.05, 0.05, 0.04, segs=8, loc=(sx, sy, 0.05), rot=(0, math.pi / 2, 0), tile=T_DARK)
    mb.box((1.06, 0.70, 0.05), loc=(0, 0, 0.14), tile=T_STEEL)
    # Open hollow top rim (4 side bars so basketballs are visible from above!)
    for sy in (-0.33, 0.33):
        mb.box((1.06, 0.055, 0.06), loc=(0, sy, 0.92), tile=T_BLUE, bevel=bv)
    for sx in (-0.50, 0.50):
        mb.box((0.055, 0.70, 0.06), loc=(sx, 0, 0.92), tile=T_BLUE, bevel=bv)
    # Basketballs piled inside!
    balls = [(-0.28, -0.14, 0.32), (0.04, -0.12, 0.32), (0.30, -0.10, 0.32),
             (-0.24, 0.14, 0.32), (0.12, 0.14, 0.32), (-0.12, 0.0, 0.58), (0.18, 0.02, 0.58)] if lod < 2 else [(-0.20, 0, 0.42), (0.20, 0, 0.42)]
    for bx, by, bz in balls:
        mb.sphere(0.15, segs=10 if lod == 0 else 8, rings=6, loc=(bx, by, bz), tile=T_ORANGE)
    return mb


def build_gym_goal(lod=0):
    """Mini-football goal (3.00 x 1.15 x 2.00 m) with stylized white frame & net."""
    mb = MeshBuilder()
    segs = 10 if lod == 0 else 6
    # Front goal posts & crossbar
    for sx in (-1.46, 1.46):
        mb.cyl(0.05, 0.05, 2.00, segs=segs, loc=(sx, -0.52, 1.00), tile=T_WHITE)
        mb.box((0.06, 1.06, 0.06), loc=(sx, 0.0, 0.03), tile=T_WHITE)
        mb.box((0.06, 0.90, 0.06), loc=(sx, -0.08, 1.94), tile=T_WHITE)
    mb.cyl(0.05, 0.05, 3.00, segs=segs, loc=(0, -0.52, 1.98), rot=(0, math.pi / 2, 0), tile=T_WHITE)
    mb.box((2.96, 0.06, 0.06), loc=(0, 0.52, 0.03), tile=T_WHITE)
    # Back sloped & side net panels (opaque bright stylized net)
    mb.box((2.90, 0.04, 1.94), loc=(0, 0.44, 0.98), rot=(-0.10, 0, 0), tile=T_NET)
    for sx in (-1.44, 1.44):
        mb.box((0.04, 0.94, 1.90), loc=(sx, 0.0, 0.98), tile=T_NET)
    mb.box((2.90, 0.88, 0.04), loc=(0, -0.08, 1.94), tile=T_NET)
    return mb


def build_gym_bleachers(lod=0):
    """3-tier wooden spectator bleachers (4.00 x 2.10 x 1.45 m)."""
    mb = MeshBuilder()
    bv = 0.018 if lod == 0 else 0.0
    for i in range(3):
        h = 0.42 + i * 0.45
        y = -0.68 + i * 0.68
        mb.box((4.00, 0.66, 0.09), loc=(0, y, h), tile=T_BIRCH, bevel=bv)
        mb.box((3.92, 0.62, h - 0.06), loc=(0, y, (h - 0.06) * 0.5), tile=T_DARK)
    return mb


def build_gym_bleachers_col():
    """Walkable stepped collision boxes for SM_Interior_Gym_Bleachers_COL."""
    mb = MeshBuilder()
    for i in range(3):
        h = 0.45 + i * 0.45
        y = -0.68 + i * 0.68
        mb.box((4.00, 0.66, h), loc=(0, y, h * 0.5), tile=T_DARK)
    return mb


def build_gym_scoreboard(lod=0):
    """Gym electronic scoreboard casing (2.60 x 0.22 x 1.20 m)."""
    mb = MeshBuilder()
    mb.box((2.60, 0.18, 1.20), loc=(0, 0.04, 0.60), tile=T_DARK, bevel=0.02 if lod == 0 else 0.0)
    mb.box((2.66, 0.06, 0.10), loc=(0, -0.05, 1.18), tile=T_GOLD)
    return mb


# ============================================================================
# 7. SERVER ROOM (Серверная — финал сюжета) PROPS
# ============================================================================
def build_server_rack(lod=0):
    """Full-height server rack with blinking Emission LEDs (0.90 x 1.00 x 2.35 m)."""
    mb = MeshBuilder()
    bv = 0.02 if lod == 0 else 0.0
    mb.box((0.90, 1.00, 2.35), loc=(0, 0, 1.175), tile=T_DARK, bevel=bv)
    # Glowing LED blade front & rear panels
    mb.box((0.76, 0.04, 2.10), loc=(0, -0.49, 1.18), tile=T_SRV_LED)
    mb.box((0.76, 0.04, 2.10), loc=(0, 0.49, 1.18), tile=T_SRV_LED)
    # Top glowing status strip
    mb.box((0.74, 0.08, 0.06), loc=(0, -0.46, 2.30), tile=T_LED_GRN)
    return mb


def build_server_cable_tray(lod=0):
    """Overhead metallic cable tray with colorful glowing data cables (4.00 x 0.65 x 0.22 m)."""
    mb = MeshBuilder()
    for sy in (-0.30, 0.30):
        mb.box((4.00, 0.05, 0.18), loc=(0, sy, 0.09), tile=T_STEEL)
    mb.box((4.00, 0.62, 0.04), loc=(0, 0, 0.02), tile=T_DARK)
    mb.box((4.00, 0.46, 0.08), loc=(0, 0, 0.08), tile=T_CABLES)
    return mb


def build_server_console(lod=0):
    """Main server admin console desk + giant screen frame (3.20 x 1.10 x 2.40 m)."""
    mb = MeshBuilder()
    bv = 0.02 if lod == 0 else 0.0
    # Admin desk pedestal
    mb.box((2.80, 0.90, 0.84), loc=(0, -0.10, 0.42), tile=T_DARK, bevel=bv)
    mb.box((2.92, 0.96, 0.08), loc=(0, -0.10, 0.86), tile=T_STEEL, bevel=bv)
    # Console glowing mini keyboard & status strip
    mb.box((1.40, 0.34, 0.05), loc=(0, -0.24, 0.92), tile=T_MON)
    # Big overhead display housing
    mb.box((3.20, 0.22, 1.42), loc=(0, 0.32, 1.68), tile=T_DARK, bevel=bv)
    mb.box((3.26, 0.10, 0.08), loc=(0, 0.24, 2.38), tile=T_VIRUS)
    return mb


def build_server_vent(lod=0):
    """Industrial wall ventilation louver & fan casing (1.40 x 0.45 x 1.40 m)."""
    mb = MeshBuilder()
    bv = 0.02 if lod == 0 else 0.0
    mb.box((1.40, 0.42, 1.40), loc=(0, 0, 0.70), tile=T_STEEL, bevel=bv)
    mb.box((1.16, 0.06, 1.16), loc=(0, -0.20, 0.70), tile=T_VENT)
    return mb


def build_server_crystal(big=True, lod=0):
    """Glowing purple Virus-X crystal cluster bursting from server wall/floor (Emission!)."""
    mb = MeshBuilder()
    segs = 6 if lod < 2 else 5
    sc = 1.0 if big else 0.62
    # Dark fractured base collar
    mb.cyl(0.55 * sc, 0.42 * sc, 0.24 * sc, segs=8, loc=(0, 0, 0.12 * sc), tile=T_DARK, smooth=False)
    # Central massive purple virus spire
    mb.spire(0.28 * sc, 0.36 * sc, 2.20 * sc, segs=segs, loc=(0, 0, 0.06 * sc), rot=(0.08, -0.06, 0.2), tile=T_VIRUS)
    # Surrounding jagged virus shards
    shards = [
        ((0.30, -0.18, 0.08), (0.32, 0.42, 0.3), 1.45, 0.20),
        ((-0.28, -0.14, 0.08), (0.28, -0.44, -0.4), 1.30, 0.18),
        ((0.06, 0.28, 0.08), (-0.42, 0.12, 0.1), 1.15, 0.17),
        ((-0.18, 0.22, 0.08), (-0.34, -0.32, 0.8), 0.95, 0.15),
    ] if lod < 2 else [
        ((0.28, -0.16, 0.08), (0.32, 0.40, 0.3), 1.40, 0.20),
        ((-0.26, -0.12, 0.08), (0.26, -0.40, -0.4), 1.25, 0.18),
    ]
    for (lx, ly, lz), rot, h, r in shards:
        mb.spire(r * 0.85 * sc, r * sc, h * sc, segs=segs, loc=(lx * sc, ly * sc, lz * sc), rot=rot, tile=T_VIRUS)
    return mb


# ============================================================================
# 8. MASTER BUILD FUNCTION
# ============================================================================
def build_all():
    random.seed(SEED)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.meshes):
        if m.users == 0:
            bpy.data.meshes.remove(m)

    col_name = "COL_Interior"
    col = bpy.data.collections.get(col_name) or bpy.data.collections.new(col_name)
    if col_name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(col)

    mat_atlas, mat_scr = create_interior_materials()
    created = {}

    def emit(base, fn, x, y=0.0, z=0.0, mat=mat_atlas):
        for lod in (0, 1, 2):
            name = f"{base}_LOD{lod}"
            ob = fn(lod).to_object(name, mat, col, loc=(x, y, z))
            created[name] = ob

    # Shared doors & architecture (row Y = 0)
    emit("SM_Interior_Door_Class",       lambda l: build_door(False, l), x=0.0)
    emit("SM_Interior_Door_Map",         lambda l: build_door(True, l),  x=2.2)
    emit("SM_Interior_Window",           build_window,                   x=5.4)
    emit("SM_Interior_WallClock",        build_wall_clock,               x=8.4)

    # Hall props (row Y = 4)
    emit("SM_Interior_Hall_Lockers",     build_hall_lockers,             x=0.0,  y=4.0)
    emit("SM_Interior_Hall_NoticeBoard", build_hall_notice_board,        x=3.5,  y=4.0)
    emit("SM_Interior_Hall_StarStand",   build_hall_star_stand,          x=7.0,  y=4.0)
    emit("SM_Interior_Hall_Cooler",      build_hall_cooler,              x=10.0, y=4.0)
    emit("SM_Interior_Hall_Bench",       build_hall_bench,               x=12.4, y=4.0)
    emit("SM_Interior_Hall_Planter",     build_hall_planter,             x=15.0, y=4.0)
    emit("SM_Interior_Hall_Extinguisher",build_hall_extinguisher,        x=17.0, y=4.0)
    emit("SM_Interior_Hall_TrashBin",    build_hall_trashbin,            x=18.8, y=4.0)
    emit("SM_Interior_Hall_Turnstile",   build_hall_turnstile,           x=21.4, y=4.0)
    emit("SM_Interior_Hall_Runner",      build_hall_runner,              x=26.0, y=4.0)

    # Class props (row Y = 9)
    emit("SM_Interior_Class_PCDesk",     build_class_pcdesk,             x=0.0,  y=9.0)
    emit("SM_Interior_Class_TeacherDesk",build_class_teacher_desk,       x=3.0,  y=9.0)
    emit("SM_Interior_Class_Board",      build_class_board,              x=7.0,  y=9.0)
    emit("SM_Interior_Class_Board_Screen", lambda l: build_screen_quad(3.16, 1.32, -0.04, 0.80), x=7.0, y=9.0, mat=mat_scr)
    emit("SM_Interior_Class_Chair",      build_class_chair,              x=10.5, y=9.0)
    emit("SM_Interior_Class_Bookshelf",  build_class_bookshelf,          x=12.6, y=9.0)
    emit("SM_Interior_Class_Printer",    build_class_printer,            x=15.0, y=9.0)
    emit("SM_Interior_Class_MiniRack",   build_class_mini_rack,          x=17.0, y=9.0)
    emit("SM_Interior_Class_Decor",      build_class_decor,              x=19.0, y=9.0)

    # Gym props (row Y = 14)
    emit("SM_Interior_Gym_Hoop",         build_gym_hoop,                 x=0.0,  y=14.0)
    emit("SM_Interior_Gym_WallBars",     build_gym_wallbars,             x=3.0,  y=14.0)
    emit("SM_Interior_Gym_Mat",          build_gym_mat,                  x=6.0,  y=14.0)
    emit("SM_Interior_Gym_BallCart",     build_gym_ballcart,             x=9.0,  y=14.0)
    emit("SM_Interior_Gym_Goal",         build_gym_goal,                 x=12.6, y=14.0)
    emit("SM_Interior_Gym_Bleachers",    build_gym_bleachers,            x=17.6, y=14.0)
    created["SM_Interior_Gym_Bleachers_COL"] = build_gym_bleachers_col().to_object(
        "SM_Interior_Gym_Bleachers_COL", None, col, loc=(17.6, 14.0, 0.0)
    )
    emit("SM_Interior_Gym_Scoreboard",   build_gym_scoreboard,           x=22.4, y=14.0)
    emit("SM_Interior_Gym_Scoreboard_Screen", lambda l: build_screen_quad(2.38, 0.94, -0.06, 0.58), x=22.4, y=14.0, mat=mat_scr)

    # Server room props (row Y = 20)
    emit("SM_Interior_Server_Rack",      build_server_rack,              x=0.0,  y=20.0)
    emit("SM_Interior_Server_CableTray", build_server_cable_tray,        x=3.6,  y=20.0)
    emit("SM_Interior_Server_Console",   build_server_console,           x=8.6,  y=20.0)
    emit("SM_Interior_Server_Console_Screen", lambda l: build_screen_quad(2.96, 1.18, 0.20, 1.68), x=8.6, y=20.0, mat=mat_scr)
    emit("SM_Interior_Server_Vent",      build_server_vent,              x=12.6, y=20.0)
    emit("SM_Interior_Server_Crystal_A", lambda l: build_server_crystal(True, l),  x=15.2, y=20.0)
    emit("SM_Interior_Server_Crystal_B", lambda l: build_server_crystal(False, l), x=17.6, y=20.0)

    bpy.context.view_layer.update()
    return created, mat_atlas, mat_scr


if __name__ == "__main__":
    build_all()
