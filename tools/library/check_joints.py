"""ІнфоКвест: перевірка стиків частин тіла в наборах Zoo (тварини) і Kids (учні, учителі).
Запуск: blender -b --factory-startup -P tools/library/check_joints.py
Складає кожну фігуру з частин на шарнірах і перевіряє, чи кожна частина торкається тулуба:
поверхні перетинаються або частина сидить усередині тулуба. Якщо ні — друкує GAP і розмір зазору.
Перевіряються всі три рівні деталізації."""
import bpy, bmesh, os, sys, runpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets", "src")
sys.path.insert(0, SRC)
sys.argv = sys.argv[:1]
import iqkit as K


def tree(ob, off):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.translate(bm, vec=Vector(off), verts=bm.verts)
    return BVHTree.FromBMesh(bm), [v.co.copy() for v in bm.verts]


def inside(bvh, p):
    """Чи точка всередині замкненої оболонки: непарна кількість перетинів променя вгору."""
    n, o = 0, p.copy()
    for _ in range(40):
        hit = bvh.ray_cast(o, Vector((0, 0, 1)))
        if hit[0] is None:
            break
        n, o = n + 1, hit[0] + Vector((0, 0, 1e-4))
    return n % 2 == 1


bad = total = 0
for script, figs in (("zoo_props.py", None), ("kids_props.py", None), ("obbykids_props.py", None), ("bots_props.py", None)):
    G = runpy.run_path(os.path.join(SRC, script), run_name="__main__")
    obj = dict(K.OBJ)
    piv = G["PIVOTS"] if "PIVOTS" in G else {n: G["PIV"] for n in G["CH"]}
    for name, P in piv.items():
        for lod in range(3):
            get = lambda p: obj["SM_%s_%s_%s_LOD%d" % (K.SET, name, p, lod)][0]
            body, _ = tree(get("Body"), P["Body"])
            for p in P:
                if p == "Body":
                    continue
                total += 1
                t, vs = tree(get(p), P[p])
                if t.overlap(body) or any(inside(body, v) for v in vs):
                    continue
                gap = min(body.find_nearest(v)[3] for v in vs)
                bad += 1
                print("GAP %s %s LOD%d: зазор %.3f м" % (name, p, lod, gap))
print("JOINTS: перевірено %d стиків, зазорів %d" % (total, bad))
