# ІнфоКвест HD · K-ANIM: «запікання» анімацій KayKit (скелет Rig_Medium) у частини Біта.
# Біт складається з частин на шарнірах (legL, legR, body, armL, armR, head) — скелета немає. Тому з кожного кадру
# анімації KayKit знімаємо повороти кісток і перераховуємо їх у повороти частин:
#   chest (з hips·spine) -> body;  head -> head (відносно body);  upperarm -> рука (відносно body);  upperleg -> нога;  висота hips -> підскок.
# Усе відносно пози «спокій» (Idle_A, кадр 0): у ній Біт стоїть у своїй звичайній позі. Лікті й коліна в Біта не гнуться — їх відкидаємо.
# Осі: Blender (Z угору, обличчя персонажа на -Y) -> гра (Y угору, обличчя Біта на +Z): (x, y, z) -> (x, z, -y).
# Запуск: Blender -b --factory-startup -P tools/kaykit_anim_bake.py -- <out.js> <Rig_Medium_*.glb> ...
import bpy, sys, json, math
from mathutils import Matrix, Quaternion

argv = sys.argv[sys.argv.index("--") + 1:]
OUT, SRCS = argv[0], argv[1:]
FPS = 20
CLIPS = {  # кліп KayKit -> (ім'я в грі, зациклений)
    "Idle_A": ("idle", True), "Idle_B": ("idle2", True), "Walking_A": ("walk", True), "Running_A": ("run", True),
    "Jump_Start": ("jumpUp", False), "Jump_Idle": ("jumpAir", True), "Jump_Land": ("land", False),
    "Cheering": ("cheer", True), "Waving": ("wave", True), "Hit_A": ("hit", False), "Interact": ("interact", False),
    "PickUp": ("pickup", False), "Throw": ("throw", False), "Sit_Chair_Idle": ("sit", True), "Sit_Floor_Idle": ("sitFloor", True),
    "Dodge_Forward": ("dodge", False), "Crouching": ("crouch", True),
}

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for f in SRCS:
    bpy.ops.import_scene.gltf(filepath=f)
arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
arm = arms[0]
sc = bpy.context.scene
src_fps = sc.render.fps / sc.render.fps_base
if arm.animation_data is None:
    arm.animation_data_create()

C = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))  # Blender -> гра
CT = C.transposed()


def bone_rot(name):
    pb = arm.pose.bones[name]
    m = (arm.matrix_world @ pb.matrix).to_3x3().normalized()
    return (C @ m @ CT).to_quaternion()


def bone_pos(name):
    pb = arm.pose.bones[name]
    p = arm.matrix_world @ pb.head
    return (C @ p)


def pose():
    return {b: bone_rot(b) for b in ("chest", "head", "upperarm.l", "upperarm.r", "upperleg.l", "upperleg.r")}, bone_pos("hips")


def set_action(name):
    act = bpy.data.actions.get(name)
    if act is None:
        return None
    arm.animation_data.action = act
    # Blender 4.4+: у дії є «слоти»; дія з іншого файлу без слота не застосовується до цього скелета
    if hasattr(act, "slots") and len(act.slots):
        arm.animation_data.action_slot = act.slots[0]
    return act


# опорна поза: Idle_A, кадр 0
set_action("Idle_A")
f0 = int(bpy.data.actions["Idle_A"].frame_range[0])
sc.frame_set(f0)
REF, HIP0 = pose()
hip_h = HIP0.y
# ліва/права: Біт armL і legL — з боку -X у грі
side = {}
for s in ("l", "r"):
    side[s] = "L" if bone_pos("upperarm." + s).x < 0 else "R"
print("KAYANIM side map", side, "hips height", round(hip_h, 3), "src fps", src_fps)


def delta(P, b):
    return P[b] @ REF[b].inverted()


def q4(q):
    q = q.normalized()
    if q.w < 0:
        q = -q
    return [round(q.x, 3), round(q.y, 3), round(q.z, 3), round(q.w, 3)]


out = {"fps": FPS, "order": ["body", "head", "armL", "armR", "legL", "legR"], "clips": {}}
for kname, (gname, loop) in CLIPS.items():
    act = set_action(kname)
    if not act:
        print("KAYANIM !! немає кліпу", kname)
        continue
    a, b = act.frame_range
    dur = (b - a) / src_fps
    n = max(2, int(round(dur * FPS)) + (0 if loop else 1))
    frames = []
    for i in range(n):
        t = a + (i / FPS) * src_fps
        sc.frame_set(int(math.floor(t)), subframe=t - math.floor(t))
        P, hp = pose()
        body = delta(P, "chest")
        bi = body.inverted()
        part = {"body": body, "head": bi @ delta(P, "head")}
        for s in ("l", "r"):
            part["arm" + side[s]] = bi @ delta(P, "upperarm." + s)
            part["leg" + side[s]] = delta(P, "upperleg." + s)
        row = []
        for k in out["order"]:
            row += q4(part[k])
        row.append(round((hp.y - hip_h) / hip_h, 3))  # підскок відносно висоти таза
        frames.append(row)
    out["clips"][gname] = {"loop": loop, "dur": round(dur, 3), "f": frames}
    print("KAYANIM %-10s <- %-15s %3d кадрів %.2f с %s" % (gname, kname, n, dur, "цикл" if loop else ""))

js = "/* ІнфоКвест: анімації Біта, запечені з KayKit Character Animations (CC0, Kay Lousberg) — tools/kaykit_anim_bake.py */window.ANIM_SRC='" + json.dumps(out, separators=(",", ":")) + "';\n"
open(OUT, "w", encoding="utf-8").write(js)
print("KAYANIM ->", OUT, len(js) // 1024, "KB,", len(out["clips"]), "кліпів")
