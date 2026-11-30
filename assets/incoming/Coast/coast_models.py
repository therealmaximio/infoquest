#!/usr/bin/env python3
"""
M-H — Побережье, общие мелочи и интерактивные точки (набор Coast)
InfoQuest HD (ІнфоКвест HD) · docs/tz-modeli.md §8 H

Objects (16 main + 6 moving parts + 1 _Detail + 2 _COL = 25 logical parts):
  1.  SM_Coast_Rowboat          (3.0 x 1.3 m)  + SM_Coast_Rowboat_Oar_L / _Oar_R (origin at oarlock)
  2.  SM_Coast_Sailboat         (5.0 x 6.0 m)  (sail in tint band V[0.875; 1.0])
  3.  SM_Coast_Pier             (4.0 x 2.5 m)  + SM_Coast_Pier_COL (walkable deck)
  4.  SM_Coast_BeachUmbrella    (Ø 2.4 m)      (canopy in tint band V[0.875; 1.0])
  5.  SM_Coast_Lounger          (2.0 x 0.7 m)
  6.  SM_Coast_Kiosk            (3.0 x 3.0 x 3.0 m, ice-cream kiosk)
  7.  SM_Coast_Aquarium         (4.0 x 2.5 x 2.0 m, Emission water) + SM_Coast_Aquarium_Detail (fish)
  8.  SM_Coast_Chest            (1.1 x 0.8 m)  + SM_Coast_Chest_Lid (origin at rear hinge)
  9.  SM_Coast_Coin             (Ø 0.6 m, centered for spin)
  10. SM_Coast_Crystal          (0.5 x 1.0 m, Emission glow)
  11. SM_Coast_Flag             (flag 0.9 x 0.6 on 3.0 m pole, cloth in tint band V[0.875; 1.0])
  12. SM_Coast_SledHill         (4.0 x 10.0 x 3.0 m, winter) + SM_Coast_SledHill_COL (walkable ramp)
  13. SM_Coast_TempleBell       (2.5 x 3.5 m, sakura) + SM_Coast_TempleBell_Bell (origin at top hook)
  14. SM_Coast_OasisWell        (2.5 x 2.5 m, desert) + _Bucket + _Crank (origin at axle)
  15. SM_Coast_WishFountain     (Ø 3.0 m, antique, Emission water)
  16. SM_Coast_BasketBall       (Ø 0.30 m, center)

Atlas: 2048x2048 T_Coast_BC (Base Color) + T_Coast_E (Emission, Strength = 2.0)
Tint band: horizontal full-width strip V [0.875; 1.0] (Row 7 of 8x8 atlas)
Axes: Blender Z-up, front -Y, minZ = 0 on static bases, fixed SEED = 20261129.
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
TINT_V = (0.875, 1.0)


# ============================================================================
# 1. PROCEDURAL 2048x2048 STYLIZED ATLAS (Base Color + Emission)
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
    v = yy / tile  # 0 bottom -> 1 top

    def put(col, row, rgb, emissive=None):
        x0, x1 = col * tile, (col + 1) * tile
        y0, y1 = row * tile, (row + 1) * tile
        bc[y0:y1, x0:x1, :3] = np.clip(rgb, 0.0, 1.0)
        if emissive is not None:
            em[y0:y1, x0:x1, :3] = np.clip(emissive, 0.0, 1.0)

    def solid_shaded(c_top, c_bot, grain=0.025):
        t = v[:, :, None]
        base = np.array(c_bot) * (1.0 - t) + np.array(c_top) * t
        n = rng.normal(0.0, grain, (tile, tile, 1)).astype(np.float32)
        return np.clip(base + n, 0.0, 1.0)

    def planks(c_top, c_bot, count=6, vertical=False):
        rgb = solid_shaded(c_top, c_bot, grain=0.02)
        coord = u if vertical else v
        wave = 0.025 * np.sin((v if vertical else u) * 32.0 + np.sin(coord * 18.0) * 2.0)
        rgb = np.clip(rgb + wave[:, :, None], 0.0, 1.0)
        idx = np.floor(coord * count).astype(np.int32)
        tint_shift = ((idx % 3) - 1) * 0.035
        rgb = np.clip(rgb + tint_shift[:, :, None], 0.0, 1.0)
        frac = (coord * count) % 1.0
        seam = (frac < 0.05) | (frac > 0.96)
        rgb[seam] *= 0.58
        hi = (frac >= 0.05) & (frac < 0.11)
        rgb[hi] = np.clip(rgb[hi] * 1.09, 0.0, 1.0)
        return rgb

    # ---- Row 7 (V 0.875..1.0): FULL-WIDTH NEUTRAL TINT BAND (fabric weave) ----
    full_u = np.linspace(0, 1, res, dtype=np.float32)[None, :]
    full_v = np.linspace(0, 1, tile, dtype=np.float32)[:, None]
    weave = 0.018 * np.sin(full_u * 260.0) * np.sin(full_v * 48.0)
    fold = 0.045 * np.sin(full_u * 18.0 * math.pi)
    grad = 0.86 + 0.12 * full_v + weave + fold
    y0, y1 = 7 * tile, 8 * tile
    for ch in range(3):
        bc[y0:y1, :, ch] = np.clip(grad, 0.72, 1.0)

    # ---- Row 6: Woods, Roofs & Rope ----
    put(0, 6, planks((0.80, 0.54, 0.30), (0.60, 0.38, 0.19), count=6))         # Warm boat wood
    put(1, 6, planks((0.72, 0.56, 0.38), (0.52, 0.39, 0.25), count=7))         # Weathered pier planks
    put(2, 6, planks((0.36, 0.24, 0.15), (0.24, 0.15, 0.09), count=5))         # Dark espresso wood
    put(3, 6, planks((0.97, 0.97, 0.99), (0.84, 0.87, 0.92), count=5))         # Crisp white hull wood

    # Terracotta curved tiles
    tt = solid_shaded((0.86, 0.42, 0.22), (0.68, 0.29, 0.14), grain=0.025)
    scallop = (np.sin(u * 8 * math.pi) * 0.5 + 0.5) * 0.25 + (v * 6 % 1.0)
    tt[(v * 6 % 1.0) < 0.08] *= 0.62
    tt[scallop < 0.18] *= 0.78
    put(4, 6, tt)

    put(5, 6, planks((0.84, 0.20, 0.18), (0.62, 0.12, 0.11), count=5))         # Temple crimson lacquer
    # Dark blue-slate pagoda roof tiles
    pg = solid_shaded((0.26, 0.31, 0.40), (0.17, 0.21, 0.29), grain=0.02)
    pg[((u * 10) % 1.0) < 0.09] *= 0.66
    pg[((v * 7) % 1.0) < 0.09] *= 0.62
    put(6, 6, pg)

    # Hemp rope diagonal weave
    rp = solid_shaded((0.84, 0.71, 0.46), (0.68, 0.55, 0.32), grain=0.03)
    diag = np.sin((u * 16.0 + v * 16.0) * math.pi)
    rp = np.clip(rp + diag[:, :, None] * 0.08, 0.0, 1.0)
    put(7, 6, rp)

    # ---- Row 5: Metals, Stone, Marble, Snow, Sand ----
    # Gold sheen
    gd = solid_shaded((1.00, 0.84, 0.26), (0.86, 0.60, 0.08), grain=0.012)
    band = np.exp(-((u - 0.38) ** 2) / 0.035) * 0.16
    put(0, 5, np.clip(gd + band[:, :, None], 0.0, 1.0))

    # Temple bronze + verdigris patina
    bz = solid_shaded((0.64, 0.50, 0.28), (0.42, 0.32, 0.17), grain=0.025)
    patina = np.clip(np.sin(u * 15) * np.cos(v * 13) * 0.5 + 0.1, 0.0, 1.0)
    bz[:, :, 1] = np.clip(bz[:, :, 1] + patina * 0.12, 0.0, 1.0)
    bz[:, :, 2] = np.clip(bz[:, :, 2] + patina * 0.09, 0.0, 1.0)
    put(1, 5, bz)

    # Dark wrought iron
    ir = solid_shaded((0.30, 0.34, 0.40), (0.18, 0.20, 0.26), grain=0.02)
    put(2, 5, ir)

    # Classical marble with subtle veins
    mb = solid_shaded((0.97, 0.96, 0.94), (0.86, 0.85, 0.84), grain=0.012)
    vein = np.abs(np.sin((u * 5.0 + v * 3.0 + np.sin(u * 9.0) * 0.4) * math.pi))
    mb[vein < 0.06] *= 0.87
    put(3, 5, mb)

    # Desert sandstone blocks
    ss = solid_shaded((0.91, 0.78, 0.54), (0.76, 0.62, 0.39), grain=0.03)
    row_id = np.floor(v * 5)
    u_off = (u * 4 + (row_id % 2) * 0.5) % 1.0
    mortar = ((v * 5) % 1.0 < 0.06) | (u_off < 0.05)
    ss[mortar] *= 0.72
    put(4, 5, ss)

    # Coastal gray stone
    st = solid_shaded((0.64, 0.68, 0.74), (0.46, 0.50, 0.56), grain=0.03)
    st[((v * 4) % 1.0 < 0.06) | (((u * 3 + (np.floor(v * 4) % 2) * 0.5) % 1.0) < 0.05)] *= 0.72
    put(5, 5, st)

    # Packed crisp snow
    sn = solid_shaded((0.98, 0.99, 1.00), (0.80, 0.90, 0.98), grain=0.012)
    put(6, 5, sn)

    # Warm beach / aquarium sand
    sd = solid_shaded((0.95, 0.85, 0.60), (0.84, 0.72, 0.46), grain=0.035)
    put(7, 5, sd)

    # ---- Row 4: Emissives + Kiosk & Ice Cream ----
    # (0,4) Glowing Aquarium Water (Emission!)
    aq_rip = 0.07 * np.sin(u * 22.0 + v * 12.0) + 0.05 * np.cos(u * 14.0 - v * 20.0)
    aq_bc = np.clip(solid_shaded((0.36, 0.94, 1.00), (0.08, 0.62, 0.86), grain=0.01) + aq_rip[:, :, None], 0, 1)
    aq_em = np.clip(solid_shaded((0.28, 0.90, 1.00), (0.06, 0.56, 0.82), grain=0.005) + aq_rip[:, :, None] * 0.5, 0, 1)
    put(0, 4, aq_bc, aq_em)

    # (1,4) Glowing Secret Crystal (Emission!)
    cr_facet = 0.08 * np.abs(np.sin(u * 10.0) * np.cos(v * 10.0))
    cr_bc = np.clip(solid_shaded((0.62, 0.96, 1.00), (0.28, 0.52, 0.98), grain=0.008) + cr_facet[:, :, None], 0, 1)
    cr_em = np.clip(solid_shaded((0.55, 0.94, 1.00), (0.24, 0.46, 0.96), grain=0.005) + cr_facet[:, :, None], 0, 1)
    put(1, 4, cr_bc, cr_em)

    # (2,4) Glowing WishFountain / Oasis Water (Emission!)
    fw_rip = 0.08 * np.sin(np.hypot(u - 0.5, v - 0.5) * 34.0)
    fw_bc = np.clip(solid_shaded((0.46, 0.96, 0.96), (0.12, 0.74, 0.84), grain=0.01) + fw_rip[:, :, None], 0, 1)
    fw_em = np.clip(solid_shaded((0.34, 0.92, 0.92), (0.08, 0.64, 0.78), grain=0.005) + fw_rip[:, :, None] * 0.5, 0, 1)
    put(2, 4, fw_bc, fw_em)

    # (3,4) Glowing Gold Treasure Pile (Emission!)
    tr_bc = solid_shaded((1.00, 0.88, 0.30), (0.90, 0.66, 0.12), grain=0.03)
    tr_em = solid_shaded((0.75, 0.58, 0.12), (0.45, 0.30, 0.04), grain=0.01)
    put(3, 4, tr_bc, tr_em)

    # (4,4) Kiosk mint siding
    put(4, 4, planks((0.58, 0.93, 0.84), (0.42, 0.80, 0.72), count=8, vertical=True))

    # (5,4) Kiosk pink/white awning stripes
    aw = np.zeros((tile, tile, 3), dtype=np.float32)
    stripe = (np.floor(u * 8) % 2) == 0
    aw[stripe] = (0.98, 0.38, 0.54)
    aw[~stripe] = (0.99, 0.98, 0.96)
    aw *= (0.86 + 0.14 * v[:, :, None])
    put(5, 4, aw)

    # (6,4) Ice-cream waffle cone crisscross
    wf = solid_shaded((0.92, 0.69, 0.38), (0.76, 0.52, 0.24), grain=0.02)
    grid_w = (np.abs(np.sin((u + v) * 14 * math.pi)) < 0.14) | (np.abs(np.sin((u - v) * 14 * math.pi)) < 0.14)
    wf[grid_w] *= 0.76
    put(6, 4, wf)

    # (7,4) Dark blue chalkboard / menu panel
    put(7, 4, solid_shaded((0.18, 0.24, 0.36), (0.12, 0.16, 0.26), grain=0.015))

    # ---- Row 3: Vibrant Accents & Props ----
    # (0,3) Basketball vibrant orange pebbled
    bb = solid_shaded((0.98, 0.46, 0.10), (0.84, 0.32, 0.05), grain=0.035)
    put(0, 3, bb)
    put(1, 3, solid_shaded((0.16, 0.18, 0.24), (0.10, 0.11, 0.16), grain=0.015))  # Rubber black
    # (2,3) Lounger sky-blue striped cushion
    cs = np.zeros((tile, tile, 3), dtype=np.float32)
    st2 = (np.floor(u * 6) % 2) == 0
    cs[st2] = (0.28, 0.68, 0.97)
    cs[~st2] = (0.97, 0.99, 1.00)
    cs *= (0.88 + 0.12 * v[:, :, None])
    put(2, 3, cs)
    put(3, 3, solid_shaded((0.20, 0.48, 0.94), (0.13, 0.34, 0.76), grain=0.015))  # Royal blue boat stripe
    put(4, 3, solid_shaded((1.00, 0.48, 0.66), (0.88, 0.30, 0.48), grain=0.018))  # Strawberry pink
    put(5, 3, solid_shaded((1.00, 0.86, 0.24), (0.94, 0.68, 0.10), grain=0.015))  # Sunny yellow
    put(6, 3, solid_shaded((0.98, 0.36, 0.24), (0.82, 0.22, 0.14), grain=0.018))  # Coral red-orange
    put(7, 3, solid_shaded((0.26, 0.78, 0.42), (0.16, 0.58, 0.28), grain=0.02))   # Emerald seaweed / mint

    return bc, em


def create_coast_material(mat_name="MAT_Coast_Atlas", bc_name="T_Coast_BC", em_name="T_Coast_E"):
    if mat_name in bpy.data.materials:
        return bpy.data.materials[mat_name]
    bc_arr, em_arr = _make_atlas_arrays(ATLAS_RES)

    def _to_img(name, arr):
        if name in bpy.data.images:
            bpy.data.images.remove(bpy.data.images[name])
        img = bpy.data.images.new(name, width=ATLAS_RES, height=ATLAS_RES, alpha=False, float_buffer=False)
        img.pixels.foreach_set(arr.ravel())
        img.pack()
        return img

    img_bc = _to_img(bc_name, bc_arr)
    img_em = _to_img(em_name, em_arr)

    mat = bpy.data.materials.new(mat_name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.62
    bsdf.inputs["Emission Strength"].default_value = 2.0

    t_bc = nt.nodes.new("ShaderNodeTexImage")
    t_bc.image = img_bc
    t_em = nt.nodes.new("ShaderNodeTexImage")
    t_em.image = img_em

    nt.links.new(t_bc.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(t_em.outputs["Color"], bsdf.inputs["Emission Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


# ============================================================================
# 2. ROBUST BMESH BUILDER (set-diff tracking, safe UV tile box projection)
# ============================================================================
class MeshBuilder:
    def __init__(self):
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")

    def _snap(self):
        return set(self.bm.faces)

    def _diff(self, prev):
        return [f for f in self.bm.faces if f not in prev]

    def _apply_uv(self, faces, tile_xy, smooth=False):
        col, row = tile_xy
        pad = 0.008
        u0 = col / GRID_N + pad
        u1 = (col + 1) / GRID_N - pad
        v0 = row / GRID_N + pad
        v1 = (row + 1) / GRID_N - pad
        if row == 7:
            # Tint band: full width usable, safe vertical inset inside V[0.875; 1.0]
            u0, u1 = 0.04, 0.96
            v0, v1 = 0.885, 0.990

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
                    lu = (co.x - mx) / dx
                    lv = (co.y - my) / dy
                elif ax >= ay:
                    lu = (co.y - my) / dy
                    lv = (co.z - mz) / dz
                else:
                    lu = (co.x - mx) / dx
                    lv = (co.z - mz) / dz
                l[self.uv_layer].uv = (u0 + lu * (u1 - u0), v0 + lv * (v1 - v0))

    def _xform_faces(self, faces, loc=(0, 0, 0), rot=(0, 0, 0)):
        verts = list({v for f in faces for v in f.verts})
        if any(rot):
            rm = Euler(rot, 'XYZ').to_matrix().to_4x4()
            bmesh.ops.transform(self.bm, matrix=rm, verts=verts)
        if any(loc):
            bmesh.ops.translate(self.bm, vec=Vector(loc), verts=verts)

    def box(self, size, loc=(0, 0, 0), rot=(0, 0, 0), tile=(0, 6), bevel=0.0, segs=1, smooth=False):
        prev = self._snap()
        sx, sy, sz = size
        m = Matrix.Diagonal((sx, sy, sz, 1.0))
        bmesh.ops.create_cube(self.bm, size=1.0, matrix=m)
        faces = self._diff(prev)
        if bevel > 0.0:
            edges = list({e for f in faces for e in f.edges})
            bmesh.ops.bevel(self.bm, geom=edges, offset=bevel, segments=segs,
                            affect='EDGES', clamp_overlap=True)
            faces = self._diff(prev)
        self._xform_faces(faces, loc, rot)
        self._apply_uv(faces, tile, smooth=smooth)
        return faces

    def cyl(self, r1, r2, h, segs=16, loc=(0, 0, 0), rot=(0, 0, 0), tile=(0, 6), smooth=True, cap=True):
        prev = self._snap()
        bmesh.ops.create_cone(
            self.bm, cap_ends=cap, cap_tris=False, segments=segs,
            radius1=r1, radius2=r2, depth=h
        )
        faces = self._diff(prev)
        self._xform_faces(faces, loc, rot)
        self._apply_uv(faces, tile, smooth=smooth)
        return faces

    def sphere(self, r, segs=16, rings=10, scale=(1, 1, 1), loc=(0, 0, 0), rot=(0, 0, 0), tile=(0, 6), smooth=True):
        prev = self._snap()
        bmesh.ops.create_uvsphere(self.bm, u_segments=segs, v_segments=rings, radius=r)
        faces = self._diff(prev)
        verts = list({v for f in faces for v in f.verts})
        if scale != (1, 1, 1):
            bmesh.ops.transform(self.bm, matrix=Matrix.Diagonal((*scale, 1.0)), verts=verts)
        self._xform_faces(faces, loc, rot)
        self._apply_uv(faces, tile, smooth=smooth)
        return faces

    def lathe(self, profile_rz, segs=18, loc=(0, 0, 0), rot=(0, 0, 0), tile=(0, 6), smooth=True, cap_bot=True, cap_top=True):
        """Revolve list of (r, z) points around Z to create closed watertight manifold."""
        prev = self._snap()
        rings = []
        for r, z in profile_rz:
            rr = max(r, 1e-4)
            ring = []
            for i in range(segs):
                a = 2.0 * math.pi * i / segs
                ring.append(self.bm.verts.new((rr * math.cos(a), rr * math.sin(a), z)))
            rings.append(ring)
        for j in range(len(rings) - 1):
            r0, r1 = rings[j], rings[j + 1]
            for i in range(segs):
                ni = (i + 1) % segs
                self.bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
        if cap_bot and len(rings) > 0:
            self.bm.faces.new(list(reversed(rings[0])))
        if cap_top and len(rings) > 0:
            self.bm.faces.new(rings[-1])
        faces = self._diff(prev)
        bmesh.ops.recalc_face_normals(self.bm, faces=faces)
        self._xform_faces(faces, loc, rot)
        self._apply_uv(faces, tile, smooth=smooth)
        return faces

    def loft_hull(self, sections, loc=(0, 0, 0), rot=(0, 0, 0), tile=(0, 6), smooth=False):
        """
        Loft a closed watertight stylized boat hull from cross-sections:
        sections = [(y, half_width_bottom, half_width_top, z_bot, z_top), ...]
        """
        prev = self._snap()
        rings = []
        for y, wb, wt, zb, zt in sections:
            pts = [
                (-wt, y, zt), (-wb, y, zb), (wb, y, zb), (wt, y, zt)
            ]
            # 6-point closed loop around cross-section (thick gunwale & deck-free hollow or solid)
            rings.append([self.bm.verts.new(p) for p in pts])
        for j in range(len(rings) - 1):
            r0, r1 = rings[j], rings[j + 1]
            n = len(r0)
            for i in range(n):
                ni = (i + 1) % n
                self.bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
        self.bm.faces.new(list(reversed(rings[0])))
        self.bm.faces.new(rings[-1])
        faces = self._diff(prev)
        bmesh.ops.recalc_face_normals(self.bm, faces=faces)
        self._xform_faces(faces, loc, rot)
        self._apply_uv(faces, tile, smooth=smooth)
        return faces

    def prism_ramp(self, w, length, h_back, h_front=0.05, loc=(0, 0, 0), tile=(6, 5), smooth=False):
        """Closed sloped wedge: front at -Y (low), back at +Y (high)."""
        prev = self._snap()
        hw, hl = w * 0.5, length * 0.5
        v0 = self.bm.verts.new((-hw, -hl, 0.0))
        v1 = self.bm.verts.new((hw, -hl, 0.0))
        v2 = self.bm.verts.new((hw, hl, 0.0))
        v3 = self.bm.verts.new((-hw, hl, 0.0))
        v4 = self.bm.verts.new((-hw, -hl, h_front))
        v5 = self.bm.verts.new((hw, -hl, h_front))
        v6 = self.bm.verts.new((hw, hl, h_back))
        v7 = self.bm.verts.new((-hw, hl, h_back))
        for q in [(v0, v3, v2, v1), (v4, v5, v6, v7), (v0, v1, v5, v4),
                  (v2, v3, v7, v6), (v0, v4, v7, v3), (v1, v2, v6, v5)]:
            self.bm.faces.new(q)
        faces = self._diff(prev)
        bmesh.ops.recalc_face_normals(self.bm, faces=faces)
        self._xform_faces(faces, loc)
        self._apply_uv(faces, tile, smooth=smooth)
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


# Tile shortcuts
T_TINT       = (0, 7)  # Neutral white/silver fabric in V[0.875; 1.0]
T_BOAT_WOOD  = (0, 6)
T_PIER_WOOD  = (1, 6)
T_DARK_WOOD  = (2, 6)
T_WHITE_WOOD = (3, 6)
T_TERRACOTTA = (4, 6)
T_CRIMSON    = (5, 6)
T_PAGODA     = (6, 6)
T_ROPE       = (7, 6)

T_GOLD       = (0, 5)
T_BRONZE     = (1, 5)
T_IRON       = (2, 5)
T_MARBLE     = (3, 5)
T_SANDSTONE  = (4, 5)
T_STONE      = (5, 5)
T_SNOW       = (6, 5)
T_SAND       = (7, 5)

T_AQ_WATER   = (0, 4)  # Emission
T_CRYSTAL    = (1, 4)  # Emission
T_FOUNT_WTR  = (2, 4)  # Emission
T_TREASURE   = (3, 4)  # Emission
T_MINT       = (4, 4)
T_AWNING     = (5, 4)
T_WAFFLE     = (6, 4)
T_CHALK      = (7, 4)

T_BBALL      = (0, 3)
T_RUBBER     = (1, 3)
T_CUSHION    = (2, 3)
T_ROYAL      = (3, 3)
T_PINK       = (4, 3)
T_YELLOW     = (5, 3)
T_CORAL      = (6, 3)
T_GREEN      = (7, 3)


# ============================================================================
# 3. ALL 16 COAST OBJECTS + MOVING PARTS + _DETAIL + _COL
# ============================================================================

def build_rowboat(lod=0):
    """1. SM_Coast_Rowboat (3.0 x 1.3 m), front -Y, minZ = 0."""
    mb = MeshBuilder()
    bv = 0.025 if lod == 0 else (0.012 if lod == 1 else 0.0)
    # Tapered wooden hull (bow at -Y = -1.5, stern at +Y = +1.5)
    secs = [
        (-1.50, 0.05, 0.10, 0.14, 0.64),
        (-1.00, 0.34, 0.56, 0.02, 0.54),
        (-0.20, 0.44, 0.64, 0.00, 0.50),
        (0.65,  0.42, 0.60, 0.00, 0.50),
        (1.38,  0.32, 0.46, 0.04, 0.54),
        (1.50,  0.28, 0.42, 0.08, 0.56),
    ] if lod < 2 else [
        (-1.50, 0.06, 0.11, 0.14, 0.64),
        (-0.60, 0.42, 0.63, 0.00, 0.50),
        (0.70,  0.40, 0.58, 0.00, 0.50),
        (1.50,  0.28, 0.42, 0.08, 0.56),
    ]
    mb.loft_hull(secs, tile=T_BOAT_WOOD)
    # Recessed dark interior floor + blue hull stripe trim
    mb.box((0.78, 2.15, 0.06), loc=(0, 0.08, 0.14), tile=T_DARK_WOOD)
    mb.box((1.22, 1.95, 0.10), loc=(0, 0.05, 0.43), tile=T_ROYAL, bevel=bv)
    # 3 wooden bench seats (thwarts)
    for sy, sw in [(-0.75, 0.88), (0.0, 1.18), (0.85, 0.96)]:
        mb.box((sw, 0.28, 0.06), loc=(0, sy, 0.48), tile=T_PIER_WOOD, bevel=bv)
    # Gunwale rim bars + oarlocks on sides
    for s in (-1, 1):
        mb.box((0.08, 2.40, 0.07), loc=(s * 0.58, 0.08, 0.54), tile=T_DARK_WOOD, bevel=bv)
        if lod < 2:
            mb.cyl(0.035, 0.035, 0.10, segs=8, loc=(s * 0.60, 0.05, 0.60), tile=T_IRON)
    # Bow cleat & coil of rope on LOD0/1
    if lod < 2:
        mb.cyl(0.14, 0.16, 0.08, segs=12 if lod == 0 else 8, loc=(0, -1.05, 0.56), tile=T_ROPE)
    return mb


def build_rowboat_oar(side=1, lod=0):
    """Moving part: SM_Coast_Rowboat_Oar_L/R, origin at oarlock pivot (0,0,0)."""
    mb = MeshBuilder()
    segs = 10 if lod == 0 else (8 if lod == 1 else 6)
    bv = 0.012 if lod == 0 else 0.0
    # Shaft extending outward along +X*side (handle inboard, blade outboard)
    mb.cyl(0.028, 0.028, 1.55, segs=segs, loc=(side * 0.42, 0, 0), rot=(0, math.pi / 2, 0), tile=T_PIER_WOOD)
    # Leather collar at oarlock
    mb.cyl(0.042, 0.042, 0.12, segs=segs, loc=(0, 0, 0), rot=(0, math.pi / 2, 0), tile=T_DARK_WOOD)
    # Flat paddle blade at outer end
    mb.box((0.52, 0.16, 0.03), loc=(side * 1.18, 0, 0), tile=T_ROYAL, bevel=bv)
    return mb


def build_sailboat(lod=0):
    """2. SM_Coast_Sailboat (5.0 x 2.0 x 6.0 m), sail in tint band V[0.875; 1.0]."""
    mb = MeshBuilder()
    segs = 14 if lod == 0 else (10 if lod == 1 else 8)
    bv = 0.03 if lod == 0 else (0.015 if lod == 1 else 0.0)
    # Sleek white hull (length 5.0m: -2.5 to +2.5, width ~2.0m)
    secs = [
        (-2.50, 0.05, 0.12, 0.35, 1.15),
        (-1.60, 0.46, 0.84, 0.04, 0.98),
        (-0.30, 0.66, 1.00, 0.00, 0.92),
        (1.20,  0.60, 0.94, 0.02, 0.92),
        (2.35,  0.46, 0.74, 0.14, 0.98),
        (2.50,  0.42, 0.70, 0.20, 1.00),
    ] if lod < 2 else [
        (-2.50, 0.06, 0.12, 0.35, 1.15),
        (-0.50, 0.65, 1.00, 0.00, 0.92),
        (1.30,  0.58, 0.92, 0.04, 0.92),
        (2.50,  0.42, 0.70, 0.20, 1.00),
    ]
    mb.loft_hull(secs, tile=T_WHITE_WOOD)
    # Royal blue stripe & wood deck
    mb.box((1.96, 3.30, 0.14), loc=(0, 0.15, 0.76), tile=T_ROYAL, bevel=bv)
    mb.box((1.66, 3.60, 0.08), loc=(0, 0.10, 0.94), tile=T_PIER_WOOD, bevel=bv)
    # Cute stylized cabin roof + portholes
    mb.box((1.18, 1.55, 0.46), loc=(0, 0.65, 1.18), tile=T_WHITE_WOOD, bevel=bv * 1.5)
    mb.box((1.24, 1.60, 0.08), loc=(0, 0.65, 1.44), tile=T_ROYAL, bevel=bv)
    if lod < 2:
        for s in (-1, 1):
            for py in (0.30, 0.95):
                mb.cyl(0.11, 0.11, 0.06, segs=10, loc=(s * 0.60, py, 1.20), rot=(0, math.pi / 2, 0), tile=T_GOLD)
    # Tall wooden mast (reaches Z = 6.0 m!)
    mb.cyl(0.08, 0.045, 5.05, segs=segs, loc=(0, -0.35, 3.45), tile=T_BOAT_WOOD)
    # Horizontal boom
    mb.cyl(0.055, 0.045, 2.55, segs=segs, loc=(0, 0.92, 1.95), rot=(math.pi / 2, 0, 0), tile=T_BOAT_WOOD)
    # Main triangular curved billowing sail — TINT BAND!
    # Built as a closed thick billowing wedge/ribbon (zero boundary edges!)
    n_u = 6 if lod == 0 else (4 if lod == 1 else 2)
    n_v = 6 if lod == 0 else (4 if lod == 1 else 2)
    prev = mb._snap()
    front_grid, back_grid = [], []
    thick = 0.045
    for iv in range(n_v + 1):
        tv = iv / n_v  # 0 bottom (z=2.02) -> 1 top (z=5.72)
        z = 2.02 + tv * 3.70
        y_len = (1.0 - tv * 0.92) * 2.40
        f_row, b_row = [], []
        for iu in range(n_u + 1):
            tu = iu / n_u
            y = -0.28 + tu * y_len
            billow = math.sin(tu * math.pi) * math.sin((1.0 - tv * 0.85) * math.pi) * 0.38
            f_row.append(mb.bm.verts.new((billow + thick * 0.5, y, z)))
            b_row.append(mb.bm.verts.new((billow - thick * 0.5, y, z)))
        front_grid.append(f_row)
        back_grid.append(b_row)
    for iv in range(n_v):
        for iu in range(n_u):
            mb.bm.faces.new((front_grid[iv][iu], front_grid[iv][iu + 1], front_grid[iv + 1][iu + 1], front_grid[iv + 1][iu]))
            mb.bm.faces.new((back_grid[iv][iu + 1], back_grid[iv][iu], back_grid[iv + 1][iu], back_grid[iv + 1][iu + 1]))
    # Stitch all 4 perimeter edges so sail is 100% closed manifold (0 boundary edges)
    for iu in range(n_u):
        mb.bm.faces.new((front_grid[0][iu + 1], front_grid[0][iu], back_grid[0][iu], back_grid[0][iu + 1]))
        mb.bm.faces.new((front_grid[n_v][iu], front_grid[n_v][iu + 1], back_grid[n_v][iu + 1], back_grid[n_v][iu]))
    for iv in range(n_v):
        mb.bm.faces.new((front_grid[iv][0], front_grid[iv + 1][0], back_grid[iv + 1][0], back_grid[iv][0]))
        mb.bm.faces.new((front_grid[iv + 1][n_u], front_grid[iv][n_u], back_grid[iv][n_u], back_grid[iv + 1][n_u]))
    sail_faces = mb._diff(prev)
    bmesh.ops.recalc_face_normals(mb.bm, faces=sail_faces)
    mb._apply_uv(sail_faces, T_TINT, smooth=True)

    # Front triangular jib sail (closed manifold wedge tapering to masthead) — TINT BAND!
    prev_j = mb._snap()
    jt = 0.022
    j_pts_f = [(jt, -2.35, 1.18), (jt, -0.42, 1.98), (jt, -0.42, 5.45)]
    j_pts_b = [(-jt, -2.35, 1.18), (-jt, -0.42, 1.98), (-jt, -0.42, 5.45)]
    vf = [mb.bm.verts.new(p) for p in j_pts_f]
    vb = [mb.bm.verts.new(p) for p in j_pts_b]
    mb.bm.faces.new((vf[0], vf[1], vf[2]))
    mb.bm.faces.new((vb[2], vb[1], vb[0]))
    for i in range(3):
        ni = (i + 1) % 3
        mb.bm.faces.new((vf[i], vb[i], vb[ni], vf[ni]))
    jib_faces = mb._diff(prev_j)
    bmesh.ops.recalc_face_normals(mb.bm, faces=jib_faces)
    mb._apply_uv(jib_faces, T_TINT, smooth=False)
    # Top coral pennant
    mb.box((0.04, 0.65, 0.20), loc=(0, 0.02, 5.90), tile=T_CORAL)
    return mb


def build_pier(lod=0):
    """3. SM_Coast_Pier (4.0 x 2.5 m tileable dock section), minZ = 0."""
    mb = MeshBuilder()
    segs = 12 if lod == 0 else (8 if lod == 1 else 6)
    bv = 0.018 if lod == 0 else 0.0
    deck_z = 1.05
    # 4 sturdy dark timber pilings + rope wraps
    for px in (-1.70, 1.70):
        for py in (-1.00, 1.00):
            mb.cyl(0.16, 0.14, 1.48, segs=segs, loc=(px, py, 0.74), tile=T_DARK_WOOD)
            if lod < 2:
                mb.cyl(0.18, 0.18, 0.14, segs=segs, loc=(px, py, 1.24), tile=T_ROPE)
            mb.cyl(0.16, 0.12, 0.06, segs=segs, loc=(px, py, 1.51), tile=T_IRON)
    # Longitudinal support stringers
    for py in (-1.00, 0.0, 1.00):
        mb.box((4.00, 0.18, 0.22), loc=(0, py, deck_z - 0.15), tile=T_DARK_WOOD)
    # Tileable wooden planks across X (4.0 m long, 2.5 m wide)
    n_planks = 12 if lod == 0 else (8 if lod == 1 else 1)
    if n_planks > 1:
        pw = 4.00 / n_planks - 0.025
        for i in range(n_planks):
            px = -2.00 + (i + 0.5) * (4.00 / n_planks)
            dz = ((i % 3) - 1) * 0.008
            mb.box((pw, 2.48, 0.09), loc=(px, 0, deck_z + dz), tile=T_PIER_WOOD, bevel=bv)
    else:
        mb.box((4.00, 2.48, 0.10), loc=(0, 0, deck_z), tile=T_PIER_WOOD)
    # Side curb rails & mooring cleat
    for py in (-1.18, 1.18):
        mb.box((4.00, 0.12, 0.09), loc=(0, py, deck_z + 0.08), tile=T_BOAT_WOOD, bevel=bv)
    if lod < 2:
        mb.box((0.28, 0.08, 0.08), loc=(0.0, -1.16, deck_z + 0.16), tile=T_IRON)
    return mb


def build_pier_col():
    """Walkable collision box for SM_Coast_Pier_COL (no material, <=300 tris)."""
    mb = MeshBuilder()
    mb.box((4.00, 2.50, 0.16), loc=(0, 0, 1.02), tile=T_PIER_WOOD)
    return mb


def build_beach_umbrella(lod=0):
    """4. SM_Coast_BeachUmbrella (Ø 2.4 m, H 2.3 m), canopy in tint band V[0.875; 1.0]."""
    mb = MeshBuilder()
    segs = 16 if lod == 0 else (12 if lod == 1 else 8)
    # Heavy sand-colored weighted base + wooden pole
    mb.cyl(0.28, 0.24, 0.12, segs=segs, loc=(0, 0, 0.06), tile=T_STONE)
    mb.cyl(0.042, 0.038, 2.24, segs=max(6, segs // 2), loc=(0, 0, 1.16), tile=T_BOAT_WOOD)
    # Scalloped umbrella canopy (lathed thick shell, 0 boundary edges) — TINT BAND!
    # Outer top profile + inner bottom return so it is completely closed manifold
    prof = [
        (0.06, 2.28), (0.48, 2.20), (0.95, 2.02), (1.20, 1.78),
        (1.18, 1.66), (1.13, 1.68), (0.90, 1.94), (0.44, 2.12), (0.06, 2.18)
    ] if lod < 2 else [
        (0.06, 2.28), (0.72, 2.08), (1.20, 1.74), (1.14, 1.68), (0.68, 2.00), (0.06, 2.18)
    ]
    mb.lathe(prof, segs=segs, tile=T_TINT, smooth=(lod == 0))
    # Wooden finial tip on top + white/gold ribs underneath
    mb.sphere(0.075, segs=10, rings=6, loc=(0, 0, 2.32), tile=T_GOLD)
    if lod == 0:
        for i in range(8):
            a = i * math.pi / 4.0
            mb.box((0.022, 0.96, 0.022), loc=(math.cos(a) * 0.50, math.sin(a) * 0.50, 1.92),
                   rot=(0.35 * math.sin(a), -0.35 * math.cos(a), a + math.pi / 2), tile=T_WHITE_WOOD)
    return mb


def build_lounger(lod=0):
    """5. SM_Coast_Lounger (2.0 x 0.7 m), front -Y, minZ = 0."""
    mb = MeshBuilder()
    bv = 0.02 if lod == 0 else 0.0
    # Crisp white wooden frame legs & side rails
    for sx in (-0.31, 0.31):
        mb.box((0.06, 1.92, 0.08), loc=(sx, 0.0, 0.30), tile=T_WHITE_WOOD, bevel=bv)
        for py in (-0.82, 0.05, 0.82):
            mb.box((0.06, 0.07, 0.30), loc=(sx, py, 0.15), tile=T_WHITE_WOOD)
    # Crossbars
    for py in (-0.82, 0.05, 0.82):
        mb.box((0.64, 0.06, 0.06), loc=(0, py, 0.26), tile=T_WHITE_WOOD)
    # Flat lower seat cushion (sky-blue striped!)
    mb.box((0.66, 1.24, 0.09), loc=(0, -0.34, 0.37), tile=T_CUSHION, bevel=bv * 1.3)
    # Reclined backrest frame + cushion (at +Y end)
    mb.box((0.68, 0.78, 0.07), loc=(0, 0.58, 0.56), rot=(-0.56, 0, 0), tile=T_WHITE_WOOD, bevel=bv)
    mb.box((0.64, 0.74, 0.09), loc=(0, 0.56, 0.62), rot=(-0.56, 0, 0), tile=T_CUSHION, bevel=bv * 1.3)
    # Soft yellow headrest pillow
    mb.box((0.46, 0.22, 0.10), loc=(0, 0.74, 0.78), rot=(-0.56, 0, 0), tile=T_YELLOW, bevel=bv * 1.5, smooth=True)
    # Rear support brace
    mb.box((0.56, 0.05, 0.44), loc=(0, 0.74, 0.44), rot=(0.45, 0, 0), tile=T_BOAT_WOOD)
    return mb


def build_kiosk(lod=0):
    """6. SM_Coast_Kiosk (3.0 x 3.0 x 3.0 m, ice-cream kiosk), front -Y, minZ = 0."""
    mb = MeshBuilder()
    bv = 0.028 if lod == 0 else (0.015 if lod == 1 else 0.0)
    segs = 14 if lod == 0 else (10 if lod == 1 else 8)
    # Stone floor plinth (3.0 x 3.0 m)
    mb.box((3.00, 3.00, 0.16), loc=(0, 0, 0.08), tile=T_STONE, bevel=bv)
    # Lower pastel mint booth walls (counter height 1.05 m)
    mb.box((2.64, 2.54, 0.96), loc=(0, 0.06, 0.64), tile=T_MINT, bevel=bv)
    # Rear wall & side upper walls (open serving window on -Y front!)
    mb.box((2.64, 0.22, 1.38), loc=(0, 1.22, 1.76), tile=T_MINT, bevel=bv)
    for sx in (-1.22, 1.22):
        mb.box((0.20, 2.34, 1.38), loc=(sx, 0.14, 1.76), tile=T_MINT, bevel=bv)
        # Front corner white trim posts
        mb.box((0.16, 0.16, 2.30), loc=(sx, -1.16, 1.30), tile=T_WHITE_WOOD, bevel=bv)
    # Serving counter top protruding at front (-Y)
    mb.box((2.86, 0.56, 0.11), loc=(0, -1.18, 1.15), tile=T_WHITE_WOOD, bevel=bv)
    # Colorful ice-cream tubs visible on counter (LOD0/1)
    if lod < 2:
        mb.box((1.55, 0.36, 0.24), loc=(-0.35, -0.92, 1.28), tile=T_WHITE_WOOD, bevel=bv * 0.5)
        for i, tc in enumerate([T_PINK, T_YELLOW, T_MINT, T_CORAL]):
            mb.sphere(0.11, segs=10, rings=6, scale=(1, 1, 0.75), loc=(-0.86 + i * 0.34, -0.92, 1.42), tile=tc)
        # Small dark menu board on side post
        mb.box((0.68, 0.06, 0.54), loc=(0.82, -1.18, 1.62), tile=T_CHALK, bevel=0.01)
    # Striped pink & white sloped awning canopy over front & roof
    mb.box((3.04, 2.84, 0.22), loc=(0, 0.04, 2.48), tile=T_AWNING, bevel=bv)
    mb.box((3.06, 0.84, 0.16), loc=(0, -1.32, 2.26), rot=(0.34, 0, 0), tile=T_AWNING, bevel=bv)
    # Giant sculpted ice-cream cone sign on top of roof (reaches ~3.05 m!)
    mb.cyl(0.04, 0.24, 0.42, segs=segs, loc=(0, -0.65, 2.74), rot=(0.15, 0, 0), tile=T_WAFFLE)
    mb.sphere(0.24, segs=segs, rings=8, loc=(0, -0.62, 2.94), tile=T_PINK)
    if lod < 2:
        mb.sphere(0.18, segs=10, rings=6, loc=(0.12, -0.58, 3.02), tile=T_YELLOW)
        mb.sphere(0.06, segs=8, rings=6, loc=(0.0, -0.62, 3.16), tile=T_CORAL)
    return mb


def build_aquarium(lod=0):
    """7. SM_Coast_Aquarium (4.0 x 2.5 x 2.0 m), glowing cyan water (Emission)."""
    mb = MeshBuilder()
    bv = 0.03 if lod == 0 else (0.015 if lod == 1 else 0.0)
    # Sturdy stone pedestal base (4.0 x 2.5 x 0.55 m)
    mb.box((4.00, 2.50, 0.52), loc=(0, 0, 0.26), tile=T_STONE, bevel=bv)
    mb.box((4.08, 2.58, 0.08), loc=(0, 0, 0.54), tile=T_MARBLE, bevel=bv * 0.6)
    # Glowing cyan aquarium tank water block (Emission!)
    mb.box((3.64, 2.14, 1.24), loc=(0, 0, 1.18), tile=T_AQ_WATER, bevel=bv)
    # 4 corner framing pillars & top cornice rim (reaches Z = 2.0 m)
    for sx in (-1.86, 1.86):
        for sy in (-1.11, 1.11):
            mb.box((0.20, 0.20, 1.38), loc=(sx, sy, 1.24), tile=T_DARK_WOOD, bevel=bv)
    mb.box((4.06, 2.56, 0.16), loc=(0, 0, 1.92), tile=T_DARK_WOOD, bevel=bv)
    mb.box((3.72, 2.22, 0.06), loc=(0, 0, 1.85), tile=T_AQ_WATER)
    # Stylized coral & rocky ridge visible along bottom front edge (LOD0/1)
    if lod < 2:
        for cx, cy, cr, tc in [(-1.2, -0.82, 0.18, T_CORAL), (0.1, -0.86, 0.22, T_SAND), (1.15, -0.82, 0.17, T_PINK)]:
            mb.sphere(cr, segs=10, rings=6, scale=(1.2, 0.8, 0.9), loc=(cx, cy, 0.68), tile=tc)
        for kx in (-0.65, 0.65):
            mb.box((0.10, 0.10, 0.58), loc=(kx, -0.84, 0.86), rot=(0, 0.12, 0), tile=T_GREEN, bevel=0.015)
    return mb


def build_aquarium_detail():
    """Detail mesh: SM_Coast_Aquarium_Detail (colorful stylized fish school flush with front & back glass)."""
    mb = MeshBuilder()
    fish_specs = [
        (-1.15, -1.10, 1.42, 0.24, T_YELLOW, 0.0),
        (-0.35, -1.10, 1.02, 0.22, T_CORAL,  0.0),
        (0.55,  -1.10, 1.48, 0.26, T_PINK,   math.pi),
        (1.22,  -1.10, 1.06, 0.20, T_YELLOW, math.pi),
        (-0.65,  1.10, 1.34, 0.24, T_CORAL,  0.0),
        (0.65,   1.10, 1.16, 0.22, T_YELLOW, math.pi),
    ]
    for fx, fy, fz, sc, tc, yaw in fish_specs:
        dir_x = 1.0 if abs(yaw) < 0.5 else -1.0
        out_y = -1.0 if fy < 0 else 1.0
        # Plump stylized fish body
        mb.sphere(sc * 0.55, segs=10, rings=6, scale=(1.45, 0.35, 0.90), loc=(fx, fy, fz), tile=tc)
        # Triangular/diamond tail fin behind body
        mb.box((sc * 0.42, sc * 0.14, sc * 0.56), loc=(fx - dir_x * sc * 0.88, fy, fz), rot=(0, 0.78, 0), tile=tc)
        # Top dorsal fin + cute eye dot on glass side
        mb.box((sc * 0.42, sc * 0.12, sc * 0.26), loc=(fx - dir_x * sc * 0.05, fy, fz + sc * 0.48), tile=T_GOLD)
        mb.sphere(sc * 0.14, segs=6, rings=4, loc=(fx + dir_x * sc * 0.36, fy + out_y * sc * 0.17, fz + sc * 0.10), tile=T_RUBBER)
    return mb


def build_chest(lod=0):
    """8. SM_Coast_Chest (1.1 x 0.8 m base + treasure inside), front -Y, minZ = 0."""
    mb = MeshBuilder()
    bv = 0.022 if lod == 0 else (0.012 if lod == 1 else 0.0)
    # Main wooden chest box (1.10 x 0.78 x 0.48 m)
    mb.box((1.06, 0.74, 0.46), loc=(0, 0, 0.23), tile=T_BOAT_WOOD, bevel=bv)
    # Glowing mound of golden treasure peeking slightly inside rim (Emission!)
    mb.box((0.88, 0.56, 0.12), loc=(0, 0, 0.46), tile=T_TREASURE, bevel=bv)
    # Wrought iron vertical bands & corner brackets
    for sx in (-0.42, 0.42):
        mb.box((0.10, 0.78, 0.48), loc=(sx, 0, 0.24), tile=T_IRON, bevel=bv * 0.5)
    mb.box((1.10, 0.78, 0.07), loc=(0, 0, 0.035), tile=T_IRON)
    # Front golden lock plate & keyhole
    mb.box((0.20, 0.06, 0.22), loc=(0, -0.39, 0.36), tile=T_GOLD, bevel=bv * 0.6)
    if lod < 2:
        mb.box((0.05, 0.03, 0.09), loc=(0, -0.42, 0.34), tile=T_IRON)
        # Side carry handles
        for sx in (-0.56, 0.56):
            mb.box((0.06, 0.24, 0.06), loc=(sx, 0, 0.26), tile=T_GOLD)
    return mb


def build_chest_lid(lod=0):
    """Moving part: SM_Coast_Chest_Lid, origin at REAR HINGE (0, 0, 0), minZ = 0. Rotate -X to open!"""
    mb = MeshBuilder()
    bv = 0.018 if lod == 0 else 0.0
    # Upper arched barrel-top lid built entirely at Z >= 0 (no underside cylinder protruding below hinge!)
    # Extends forward along -Y from Y=0 (rear hinge) to Y=-0.76 (front clasp)
    segs = 8 if lod == 0 else (6 if lod == 1 else 4)
    def add_arch_prism(x0, x1, radius, y_center, tile):
        prev = mb._snap()
        pts_l, pts_r = [], []
        for i in range(segs + 1):
            a = math.pi * i / segs  # 0 (back +radius) -> pi (front -radius)
            y = y_center + math.cos(a) * radius
            z = math.sin(a) * (radius * 0.82)
            pts_l.append(mb.bm.verts.new((x0, y, z)))
            pts_r.append(mb.bm.verts.new((x1, y, z)))
        n = len(pts_l)
        for i in range(n - 1):
            mb.bm.faces.new((pts_l[i], pts_r[i], pts_r[i + 1], pts_l[i + 1]))
        # Flat bottom deck at Z = 0
        mb.bm.faces.new((pts_l[-1], pts_r[-1], pts_r[0], pts_l[0]))
        # Left & right arch caps
        mb.bm.faces.new(list(reversed(pts_l)))
        mb.bm.faces.new(pts_r)
        ff = mb._diff(prev)
        bmesh.ops.recalc_face_normals(mb.bm, faces=ff)
        mb._apply_uv(ff, tile, smooth=(lod == 0))

    # Main wooden vaulted lid (width 1.06 m, depth 0.76 m -> radius 0.38 m centered at Y = -0.38)
    add_arch_prism(-0.53, 0.53, 0.38, -0.38, T_BOAT_WOOD)
    # Iron reinforcing straps wrapping arch
    for sx in (-0.42, 0.42):
        add_arch_prism(sx - 0.055, sx + 0.055, 0.398, -0.38, T_IRON)
    # Gold clasp lip at front (-Y = -0.76)
    mb.box((0.20, 0.06, 0.12), loc=(0, -0.77, 0.06), tile=T_GOLD, bevel=bv * 0.5)
    # Rear hinge barrels right at Y=0, Z=0.02
    if lod < 2:
        for sx in (-0.32, 0.32):
            mb.cyl(0.036, 0.036, 0.14, segs=8, loc=(sx, 0.0, 0.036), rot=(0, math.pi / 2, 0), tile=T_IRON)
    return mb


def build_coin(lod=0):
    """9. SM_Coast_Coin (Ø 0.60 m, stands vertically on Z=0, spins around Z)."""
    mb = MeshBuilder()
    segs = 24 if lod == 0 else (16 if lod == 1 else 10)
    # Vertical coin disc (radius 0.30, center at Z=0.30 so minZ = 0)
    mb.cyl(0.30, 0.30, 0.09, segs=segs, loc=(0, 0, 0.30), rot=(math.pi / 2, 0, 0), tile=T_GOLD)
    # Raised inner rim & embossed diamond/star emblem on both front and back faces
    mb.cyl(0.23, 0.23, 0.115, segs=segs, loc=(0, 0, 0.30), rot=(math.pi / 2, 0, 0), tile=T_TREASURE)
    if lod < 2:
        mb.box((0.16, 0.135, 0.16), loc=(0, 0, 0.30), rot=(0, math.pi / 4, 0), tile=T_GOLD, bevel=0.015 if lod == 0 else 0.0)
    return mb


def build_crystal(lod=0):
    """10. SM_Coast_Crystal (0.5 x 0.5 x 1.0 m), glowing secret crystal cluster (Emission)."""
    mb = MeshBuilder()
    segs = 6 if lod < 2 else 5
    # Rocky base cluster
    mb.cyl(0.24, 0.18, 0.16, segs=8, loc=(0, 0, 0.08), tile=T_STONE, smooth=False)
    # Main tall glowing hexagonal spire (reaches Z = 1.0 m!)
    mb.lathe([(0.12, 0.06), (0.16, 0.68), (0.01, 1.00)], segs=segs, loc=(0, 0, 0.0), tile=T_CRYSTAL, smooth=False)
    # 3 angled satellite shards
    shards = [
        ((0.14, -0.08, 0.04), (0.28, 0.34, 0.4), 0.58, 0.095),
        ((-0.13, -0.06, 0.04), (0.22, -0.38, -0.5), 0.50, 0.085),
        ((0.02, 0.14, 0.04), (-0.36, 0.10, 0.2), 0.46, 0.080),
    ] if lod < 2 else [
        ((0.14, -0.06, 0.04), (0.25, 0.34, 0.4), 0.55, 0.095),
        ((-0.13, -0.05, 0.04), (0.20, -0.36, -0.5), 0.48, 0.085),
    ]
    for loc, rot, h, r in shards:
        mb.lathe([(r * 0.85, 0.0), (r, h * 0.68), (0.01, h)], segs=segs, loc=loc, rot=rot, tile=T_CRYSTAL, smooth=False)
    return mb


def build_flag(lod=0):
    """11. SM_Coast_Flag (flag 0.9 x 0.6 m on 3.0 m flagpole), cloth in tint band V[0.875; 1.0]."""
    mb = MeshBuilder()
    segs = 12 if lod == 0 else (8 if lod == 1 else 6)
    # Stone stepped base + tall white/silver pole (3.0 m) + gold finial orb
    mb.cyl(0.24, 0.20, 0.18, segs=segs, loc=(0, 0, 0.09), tile=T_STONE)
    mb.cyl(0.045, 0.032, 2.86, segs=segs, loc=(0, 0, 1.54), tile=T_WHITE_WOOD)
    mb.sphere(0.08, segs=10, rings=6, loc=(0, 0, 3.00), tile=T_GOLD)
    # Waving flag cloth (0.90 m wide along +X, 0.60 m tall from Z=2.30 to 2.90) — TINT BAND!
    n_x = 8 if lod == 0 else (4 if lod == 1 else 2)
    prev = mb._snap()
    f_top, f_bot, b_top, b_bot = [], [], [], []
    thick = 0.03
    for i in range(n_x + 1):
        t = i / n_x
        x = 0.03 + t * 0.90
        wave = math.sin(t * math.pi * 2.0) * 0.08 * t
        droop = -0.05 * t * t
        f_top.append(mb.bm.verts.new((x, wave - thick * 0.5, 2.90 + droop)))
        f_bot.append(mb.bm.verts.new((x, wave - thick * 0.5, 2.30 + droop)))
        b_top.append(mb.bm.verts.new((x, wave + thick * 0.5, 2.90 + droop)))
        b_bot.append(mb.bm.verts.new((x, wave + thick * 0.5, 2.30 + droop)))
    for i in range(n_x):
        mb.bm.faces.new((f_bot[i], f_bot[i + 1], f_top[i + 1], f_top[i]))
        mb.bm.faces.new((b_bot[i + 1], b_bot[i], b_top[i], b_top[i + 1]))
        mb.bm.faces.new((f_top[i], f_top[i + 1], b_top[i + 1], b_top[i]))
        mb.bm.faces.new((f_bot[i + 1], f_bot[i], b_bot[i], b_bot[i + 1]))
    mb.bm.faces.new((f_bot[0], f_top[0], b_top[0], b_bot[0]))
    mb.bm.faces.new((f_top[n_x], f_bot[n_x], b_bot[n_x], b_top[n_x]))
    ff = mb._diff(prev)
    bmesh.ops.recalc_face_normals(mb.bm, faces=ff)
    mb._apply_uv(ff, T_TINT, smooth=True)
    return mb


def build_sled_hill(lod=0):
    """12. SM_Coast_SledHill (4.0 x 10.0 x 3.0 m, winter island), front -Y = exit, +Y = top platform."""
    mb = MeshBuilder()
    bv = 0.04 if lod == 0 else (0.02 if lod == 1 else 0.0)
    # Main snowy ramp body (front -Y = -5.0 low, +Y = +2.2 climbs to 3.0 m)
    mb.prism_ramp(3.60, 7.20, h_back=2.95, h_front=0.06, loc=(0, -1.40, 0.0), tile=T_SNOW)
    # Flat launch platform at top (+Y = +2.2 to +5.0, width 4.0 m, height 2.95 m)
    mb.box((4.00, 2.80, 2.95), loc=(0, 3.60, 1.475), tile=T_SNOW, bevel=bv)
    # Wooden timber support structure & side retaining walls
    for sx in (-1.92, 1.92):
        mb.box((0.26, 7.20, 0.45), loc=(sx, -1.40, 1.65), rot=(0.382, 0, 0), tile=T_BOAT_WOOD, bevel=bv)
        # Side wooden fence posts along top platform
        for py in (2.35, 3.60, 4.85):
            mb.box((0.16, 0.16, 3.85), loc=(sx, py, 1.925), tile=T_DARK_WOOD, bevel=bv * 0.5)
        mb.box((0.12, 2.65, 0.12), loc=(sx, 3.60, 3.65), tile=T_BOAT_WOOD)
    # Rear railing on top platform
    mb.box((3.90, 0.14, 0.14), loc=(0, 4.88, 3.65), tile=T_BOAT_WOOD)
    mb.box((3.90, 0.14, 0.14), loc=(0, 4.88, 3.25), tile=T_BOAT_WOOD)
    # Festive winter arch + red/blue pennant flags at top launch
    mb.box((4.00, 0.18, 0.24), loc=(0, 2.35, 3.82), tile=T_ROYAL, bevel=bv)
    if lod < 2:
        for i, tc in enumerate([T_CORAL, T_YELLOW, T_ROYAL, T_CORAL, T_YELLOW]):
            mb.box((0.46, 0.08, 0.34), loc=(-1.20 + i * 0.60, 2.30, 3.55), tile=tc)
        # Wooden snow slide guide tracks on ramp
        for sx in (-1.35, 1.35):
            mb.box((0.18, 7.10, 0.14), loc=(sx, -1.40, 1.56), rot=(0.382, 0, 0), tile=T_SNOW, bevel=bv)
    return mb


def build_sled_hill_col():
    """Walkable collision boxes for SM_Coast_SledHill_COL (stepped boxes along ramp + top deck)."""
    mb = MeshBuilder()
    # Top platform deck
    mb.box((4.00, 2.80, 2.95), loc=(0, 3.60, 1.475), tile=T_SNOW)
    # 8 smooth walkable steps descending the 7.2 m ramp (each rise ~0.36 m <= 0.45 m norm!)
    n_steps = 8
    step_len = 7.20 / n_steps
    for i in range(n_steps):
        h = 0.20 + (i + 0.5) / n_steps * 2.72
        y = -5.00 + (i + 0.5) * step_len
        mb.box((3.60, step_len + 0.05, h), loc=(0, y, h * 0.5), tile=T_SNOW)
    return mb


def build_temple_bell(lod=0):
    """13. SM_Coast_TempleBell (2.5 x 2.5 x 3.5 m, sakura island belfry frame), minZ = 0."""
    mb = MeshBuilder()
    bv = 0.025 if lod == 0 else (0.012 if lod == 1 else 0.0)
    segs = 12 if lod == 0 else (8 if lod == 1 else 6)
    # Stepped gray stone plinth (2.5 x 2.5 m)
    mb.box((2.50, 2.50, 0.24), loc=(0, 0, 0.12), tile=T_STONE, bevel=bv)
    mb.box((2.16, 2.16, 0.16), loc=(0, 0, 0.32), tile=T_MARBLE, bevel=bv)
    # 4 crimson Japanese pillars (slanted slightly inward for authentic stylized belfry)
    for sx in (-0.86, 0.86):
        for sy in (-0.86, 0.86):
            mb.cyl(0.11, 0.095, 2.38, segs=segs, loc=(sx, sy, 1.56), tile=T_CRIMSON)
            mb.cyl(0.15, 0.13, 0.14, segs=segs, loc=(sx, sy, 0.44), tile=T_STONE)
    # Horizontal crimson beams & top bell-hanging crossbeam
    for sy in (-0.86, 0.86):
        mb.box((2.14, 0.16, 0.18), loc=(0, sy, 2.66), tile=T_CRIMSON, bevel=bv)
    for sx in (-0.86, 0.86):
        mb.box((0.16, 2.14, 0.18), loc=(sx, 0, 2.66), tile=T_CRIMSON, bevel=bv)
    mb.box((0.20, 1.92, 0.22), loc=(0, 0, 2.62), tile=T_DARK_WOOD, bevel=bv)
    # Pagoda tiered flared dark-slate roof (reaches Z = 3.5 m!)
    mb.box((2.76, 2.76, 0.18), loc=(0, 0, 2.86), tile=T_PAGODA, bevel=bv)
    mb.box((2.18, 2.18, 0.26), loc=(0, 0, 3.08), tile=T_PAGODA, bevel=bv)
    mb.box((1.48, 1.48, 0.24), loc=(0, 0, 3.30), tile=T_PAGODA, bevel=bv)
    # Gold ridge beam & upturned eaves accents
    mb.box((1.58, 0.18, 0.14), loc=(0, 0, 3.44), tile=T_GOLD, bevel=bv * 0.6)
    if lod < 2:
        for sx in (-1.34, 1.34):
            for sy in (-1.34, 1.34):
                mb.box((0.22, 0.22, 0.12), loc=(sx, sy, 2.98), tile=T_GOLD)
        # Gold hanging hook at (0, 0, 2.48)
        mb.cyl(0.05, 0.05, 0.18, segs=8, loc=(0, 0, 2.48), tile=T_GOLD)
    return mb


def build_temple_bell_part(lod=0):
    """Moving part: SM_Coast_TempleBell_Bell, origin at TOP HOOK (0, 0, 0) so swinging works!"""
    mb = MeshBuilder()
    segs = 20 if lod == 0 else (12 if lod == 1 else 8)
    # Hanging loop at Z=0, ornate bronze bell hangs downward to Z = -1.18 m
    mb.cyl(0.11, 0.11, 0.16, segs=max(6, segs // 2), loc=(0, 0, -0.06), tile=T_GOLD)
    prof = [
        (0.08, -0.14), (0.30, -0.22), (0.38, -0.40), (0.40, -0.78),
        (0.48, -1.04), (0.50, -1.16), (0.42, -1.16), (0.32, -0.82), (0.28, -0.35), (0.08, -0.24)
    ] if lod < 2 else [
        (0.08, -0.14), (0.34, -0.28), (0.42, -0.86), (0.50, -1.16), (0.38, -1.16), (0.08, -0.24)
    ]
    mb.lathe(prof, segs=segs, tile=T_BRONZE, smooth=True)
    # Decorative gold band around bell waist & clapper inside
    if lod < 2:
        mb.cyl(0.425, 0.425, 0.08, segs=segs, loc=(0, 0, -0.68), tile=T_GOLD)
        mb.sphere(0.11, segs=8, rings=6, loc=(0, 0, -1.12), tile=T_GOLD)
    return mb


def build_oasis_well(lod=0):
    """14. SM_Coast_OasisWell (2.5 x 2.5 x 2.6 m, desert island), minZ = 0."""
    mb = MeshBuilder()
    segs = 18 if lod == 0 else (12 if lod == 1 else 8)
    bv = 0.025 if lod == 0 else 0.0
    # Stepped sandstone courtyard base (2.5 x 2.5 m)
    mb.cyl(1.25, 1.20, 0.16, segs=segs, loc=(0, 0, 0.08), tile=T_SANDSTONE, smooth=False)
    # Circular sandstone well wall (hollow outer + inner cylinder via lathe, 0 boundary edges)
    prof = [
        (0.92, 0.14), (0.94, 0.92), (0.98, 1.00), (0.68, 1.00), (0.68, 0.56), (0.10, 0.56)
    ]
    mb.lathe(prof, segs=segs, tile=T_SANDSTONE, smooth=False)
    # Glowing turquoise oasis water inside well (Emission!)
    mb.cyl(0.67, 0.67, 0.06, segs=segs, loc=(0, 0, 0.64), tile=T_FOUNT_WTR)
    # Two sturdy dark timber roof posts
    for sx in (-0.84, 0.84):
        mb.box((0.18, 0.18, 1.62), loc=(sx, 0, 1.72), tile=T_DARK_WOOD, bevel=bv)
    # Pitched terracotta desert canopy roof (reaches Z = 2.62 m)
    mb.box((2.28, 1.18, 0.14), loc=(0, -0.44, 2.38), rot=(0.44, 0, 0), tile=T_TERRACOTTA, bevel=bv)
    mb.box((2.28, 1.18, 0.14), loc=(0, 0.44, 2.38), rot=(-0.44, 0, 0), tile=T_TERRACOTTA, bevel=bv)
    mb.box((2.32, 0.22, 0.16), loc=(0, 0, 2.60), tile=T_GOLD, bevel=bv * 0.5)
    # Rope hanging down from center roller
    mb.cyl(0.025, 0.025, 0.72, segs=6, loc=(0, 0, 1.44), tile=T_ROPE)
    return mb


def build_oasis_bucket(lod=0):
    """Moving part: SM_Coast_OasisWell_Bucket, origin at top bail handle (0,0,0)."""
    mb = MeshBuilder()
    segs = 14 if lod == 0 else (10 if lod == 1 else 6)
    # Bucket body hanging from Z = -0.14 down to -0.52
    mb.cyl(0.16, 0.22, 0.38, segs=segs, loc=(0, 0, -0.33), tile=T_BOAT_WOOD)
    # Iron hoops & glowing water fill on top
    if lod < 2:
        mb.cyl(0.19, 0.195, 0.04, segs=segs, loc=(0, 0, -0.42), tile=T_IRON)
        mb.cyl(0.215, 0.22, 0.04, segs=segs, loc=(0, 0, -0.22), tile=T_IRON)
    mb.cyl(0.19, 0.19, 0.03, segs=segs, loc=(0, 0, -0.15), tile=T_FOUNT_WTR)
    # Top iron arch handle meeting origin (0,0,0)
    mb.box((0.40, 0.03, 0.03), loc=(0, 0, -0.01), tile=T_IRON)
    for sx in (-0.19, 0.19):
        mb.box((0.03, 0.03, 0.18), loc=(sx, 0, -0.10), tile=T_IRON)
    return mb


def build_oasis_crank(lod=0):
    """Moving part: SM_Coast_OasisWell_Crank, origin on horizontal X axle (0,0,0)."""
    mb = MeshBuilder()
    segs = 12 if lod == 0 else (8 if lod == 1 else 6)
    # Wooden windlass roller along X
    mb.cyl(0.11, 0.11, 1.48, segs=segs, loc=(0, 0, 0), rot=(0, math.pi / 2, 0), tile=T_ROPE)
    mb.cyl(0.045, 0.045, 1.98, segs=8, loc=(0.06, 0, 0), rot=(0, math.pi / 2, 0), tile=T_IRON)
    # Crank arm + wooden grip on +X side
    mb.box((0.05, 0.05, 0.34), loc=(1.04, 0, -0.15), tile=T_IRON)
    mb.cyl(0.042, 0.042, 0.22, segs=8, loc=(1.15, 0, -0.30), rot=(0, math.pi / 2, 0), tile=T_BOAT_WOOD)
    return mb


def build_wish_fountain(lod=0):
    """15. SM_Coast_WishFountain (Ø 3.0 m, H 2.15 m, antique island), glowing water (Emission)."""
    mb = MeshBuilder()
    segs = 24 if lod == 0 else (16 if lod == 1 else 10)
    # Wide marble octagonal/circular basin (Ø 3.0 m -> radius 1.50 m)
    basin_prof = [
        (1.50, 0.00), (1.50, 0.18), (1.38, 0.24), (1.42, 0.66),
        (1.48, 0.74), (1.24, 0.74), (1.22, 0.36), (0.10, 0.36)
    ]
    mb.lathe(basin_prof, segs=segs, tile=T_MARBLE, smooth=(lod == 0))
    # Lower glowing turquoise water pool (Emission!)
    mb.cyl(1.25, 1.25, 0.08, segs=segs, loc=(0, 0, 0.58), tile=T_FOUNT_WTR)
    # Central classical fluted pedestal + middle bowl + top urn
    ped_prof = [
        (0.46, 0.34), (0.36, 0.54), (0.24, 0.80), (0.22, 1.24),
        (0.76, 1.38), (0.80, 1.48), (0.64, 1.48), (0.20, 1.34),
        (0.16, 1.72), (0.34, 1.88), (0.36, 1.98), (0.14, 2.08), (0.04, 2.15)
    ] if lod < 2 else [
        (0.44, 0.34), (0.24, 1.20), (0.78, 1.44), (0.18, 1.72), (0.34, 1.96), (0.04, 2.15)
    ]
    mb.lathe(ped_prof, segs=segs, tile=T_MARBLE, smooth=True)
    # Middle bowl glowing water disc & sparkling fountain water jets (Emission!)
    mb.cyl(0.64, 0.64, 0.05, segs=segs, loc=(0, 0, 1.44), tile=T_FOUNT_WTR)
    if lod < 2:
        for i in range(4):
            a = i * math.pi / 2.0
            mb.cyl(0.035, 0.05, 0.84, segs=6, loc=(math.cos(a) * 0.72, math.sin(a) * 0.72, 1.02),
                   rot=(math.sin(a) * 0.14, -math.cos(a) * 0.14, 0), tile=T_FOUNT_WTR)
        # Gold coin glints on fountain rim
        for i in range(3):
            a = i * 2.1 + 0.4
            mb.cyl(0.06, 0.06, 0.02, segs=8, loc=(math.cos(a) * 0.92, math.sin(a) * 0.92, 0.63), tile=T_GOLD)
    return mb


def build_basketball(lod=0):
    """16. SM_Coast_BasketBall (Ø 0.30 m, center island), minZ = 0."""
    mb = MeshBuilder()
    segs = 20 if lod == 0 else (14 if lod == 1 else 10)
    rings = 14 if lod == 0 else (10 if lod == 1 else 6)
    r = 0.15
    mb.sphere(r, segs=segs, rings=rings, loc=(0, 0, r), tile=T_BBALL, smooth=True)
    # Crisp raised dark basketball seam rings (equator + 2 meridians)
    if lod < 2:
        sr = r + 0.004
        mb.cyl(sr, sr, 0.014, segs=segs, loc=(0, 0, r), tile=T_RUBBER)
        mb.cyl(sr, sr, 0.014, segs=segs, loc=(0, 0, r), rot=(math.pi / 2, 0, 0), tile=T_RUBBER)
        mb.cyl(sr, sr, 0.014, segs=segs, loc=(0, 0, r), rot=(0, math.pi / 2, 0), tile=T_RUBBER)
    return mb


# ============================================================================
# 4. MASTER BUILD FUNCTION (places all models in COL_Coast)
# ============================================================================
def build_all():
    random.seed(SEED)
    # Clean scene objects
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.meshes):
        if m.users == 0:
            bpy.data.meshes.remove(m)

    col_name = "COL_Coast"
    if col_name in bpy.data.collections:
        col = bpy.data.collections[col_name]
    else:
        col = bpy.data.collections.new(col_name)
        bpy.context.scene.collection.children.link(col)

    mat = create_coast_material()
    created = {}

    def emit_lods(base, fn, x, y=0.0, z=0.0):
        objs = []
        for lod in (0, 1, 2):
            name = f"{base}_LOD{lod}"
            mb = fn(lod)
            ob = mb.to_object(name, mat, col, loc=(x, y, z))
            created[name] = ob
            objs.append(ob)
        return objs

    # Lay out cleanly in a row along X (exporter ignores object location except _Detail/_COL offsets!)
    # Note: _Detail and _COL MUST share exact location with their parent LOD0!
    emit_lods("SM_Coast_Rowboat",         build_rowboat,                 x=0.0)
    emit_lods("SM_Coast_Rowboat_Oar_L",   lambda l: build_rowboat_oar(-1, l), x=0.0, y=0.05, z=0.60)
    emit_lods("SM_Coast_Rowboat_Oar_R",   lambda l: build_rowboat_oar(1, l),  x=0.0, y=0.05, z=0.60)

    emit_lods("SM_Coast_Sailboat",        build_sailboat,                x=5.0)

    emit_lods("SM_Coast_Pier",            build_pier,                    x=11.0)
    ob_pcol = build_pier_col().to_object("SM_Coast_Pier_COL", None, col, loc=(11.0, 0.0, 0.0))
    created["SM_Coast_Pier_COL"] = ob_pcol

    emit_lods("SM_Coast_BeachUmbrella",   build_beach_umbrella,          x=16.5)
    emit_lods("SM_Coast_Lounger",         build_lounger,                 x=20.0)
    emit_lods("SM_Coast_Kiosk",           build_kiosk,                   x=24.0)

    emit_lods("SM_Coast_Aquarium",        build_aquarium,                x=30.0)
    ob_aqd = build_aquarium_detail().to_object("SM_Coast_Aquarium_Detail", mat, col, loc=(30.0, 0.0, 0.0))
    created["SM_Coast_Aquarium_Detail"] = ob_aqd

    emit_lods("SM_Coast_Chest",           build_chest,                   x=34.5)
    emit_lods("SM_Coast_Chest_Lid",       build_chest_lid,               x=34.5, y=0.38, z=0.46)

    emit_lods("SM_Coast_Coin",            build_coin,                    x=37.0)
    emit_lods("SM_Coast_Crystal",         build_crystal,                 x=39.0)
    emit_lods("SM_Coast_Flag",            build_flag,                    x=41.5)

    emit_lods("SM_Coast_SledHill",        build_sled_hill,               x=47.0)
    ob_scol = build_sled_hill_col().to_object("SM_Coast_SledHill_COL", None, col, loc=(47.0, 0.0, 0.0))
    created["SM_Coast_SledHill_COL"] = ob_scol

    emit_lods("SM_Coast_TempleBell",      build_temple_bell,             x=53.5)
    emit_lods("SM_Coast_TempleBell_Bell", build_temple_bell_part,        x=53.5, y=0.0, z=2.48)

    emit_lods("SM_Coast_OasisWell",       build_oasis_well,              x=58.5)
    emit_lods("SM_Coast_OasisWell_Bucket", build_oasis_bucket,           x=58.5, y=0.0, z=1.18)
    emit_lods("SM_Coast_OasisWell_Crank",  build_oasis_crank,            x=58.5, y=0.0, z=1.80)

    emit_lods("SM_Coast_WishFountain",    build_wish_fountain,           x=64.0)
    emit_lods("SM_Coast_BasketBall",      build_basketball,              x=67.5)

    # Flush view_layer so matrix_world.translation matches ob.location for iqa_export.py _Detail/_COL!
    bpy.context.view_layer.update()
    return created, mat


if __name__ == "__main__":
    build_all()
