# ІнфоКвест HD · K-NY: новорічні моделі з KayKit Holiday Bits (CC0, Kay Lousberg) для міні-ігор «Новорічний потяг» і «Сніжки знань».
# Імпортує glTF із папки ассетів автора, кожен файл склеює в один меш SM_XM_<ім'я> (центр основи — у нулі) і розкладає в ряд.
# Збірка: Blender -b --factory-startup -P tools/iqa_export.py -- assets/build/xmas.json assets/src/kaykit_xmas.py
# (окремий пакет iqa_xmas.js вантажиться лише в цих міні-іграх — див. tools/xmas_pack.py).
import bpy, os, glob

SRC = os.environ.get("KAYKIT_HOLIDAY", os.path.expanduser("~/Work/Ассети ІнфоКвест/KayKit/Holiday"))
NAMES = ["train_locomotive", "train_tender_presents_A", "train_wagon", "tracks_straight", "snowman_A", "snowman_B", "snowball", "snowball_pile",
         "snowball_cannon", "present_A_red", "present_A_blue", "present_A_green", "present_A_yellow", "present_B_red", "present_B_blue",
         "present_B_green", "present_B_yellow", "christmas_tree", "lantern_decorated", "wreath", "candycane_small", "hot_chocolate_decorated"]
files = {os.path.splitext(os.path.basename(p))[0]: p for p in glob.glob(os.path.join(SRC, "**", "*.gltf"), recursive=True)}
x = 0.0
for nm in NAMES:
    p = files.get(nm)
    if not p:
        print("XMAS !! немає", nm)
        continue
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=p)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == 'MESH']
    for o in new:
        o.select_set(o in meshes)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True) if False else None
    for o in meshes:  # застосувати батьківські трансформи
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    # центр основи -> нуль
    xs = [v.co for v in ob.data.vertices]
    cx = (min(v.x for v in xs) + max(v.x for v in xs)) / 2; cy = (min(v.y for v in xs) + max(v.y for v in xs)) / 2; z0 = min(v.z for v in xs)
    for v in ob.data.vertices:
        v.co.x -= cx; v.co.y -= cy; v.co.z -= z0
    ob.name = "SM_XM_" + nm
    ob.location = (x, 0, 0)
    x += 4.0
    for o in new:
        if o != ob and o.name in bpy.data.objects and o.type != 'MESH':
            bpy.data.objects.remove(o, do_unlink=True)
    print("XMAS", ob.name, len(ob.data.polygons), "граней", [round(d, 2) for d in ob.dimensions])
