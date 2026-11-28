#!/usr/bin/env python3
"""ІнфоКвест HD · K-CONV: універсальний конвертер 3D-моделей Kenney (GLB/GLTF/FBX/OBJ) і KayKit (GLTF/FBX)
у формат гри (tools/iqa_export.py) з 5 палітрами островів і запіканням безтекстурних матеріалів у палітру 64×64.

Два режими запуску:
  1) Однією командою з Python (сам викликає Blender 4.5 LTS + tools/iqa_export.py):
     python3 tools/kenney_import.py --pack "Platformer Kit" --models block-grass-large,key,lock,chest \
       --theme winter --out assets/build/kenney_platformer_winter.json --preview assets/kenney/preview/platformer_winter.png

  2) Напряму всередині tools/iqa_export.py через змінні оточення:
     KENNEY_PACK="Racing Kit" KENNEY_MODELS="barrierRed,overheadRound,fenceCurved" KENNEY_THEME=school \
       Blender -b --factory-startup -P tools/iqa_export.py -- assets/build/kenney_racing.json tools/kenney_import.py
"""
import argparse
import fnmatch
import glob
import json
import math
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_ASSETS_ROOT = os.path.expanduser("~/Work/Ассети ІнфоКвест")
DEFAULT_KENNEY_ROOT = os.path.join(DEFAULT_ASSETS_ROOT, "Kenney", "Kenney Game Assets All-in-1", "3D assets")
DEFAULT_KAYKIT_ROOT = os.path.join(DEFAULT_ASSETS_ROOT, "KayKit")
DEFAULT_BLENDER = (
    os.environ.get("BLENDER_BIN")
    or next(
        (p for p in [
            os.path.expanduser("~/Applications/Blender.app/Contents/MacOS/Blender"),
            "/Applications/Blender.app/Contents/MacOS/Blender",
            "/usr/local/bin/blender",
            "/usr/bin/blender",
        ] if os.path.exists(p)),
        "blender",
    )
)

# 5 палітр островів за docs/tz-modeli.md §1 (плюс original — без перефарбування)
THEMES = {
    "original": None,
    "school": {
        "grass": (0x8B, 0xE0, 0x5A),
        "foliage": (0x38, 0xA8, 0x3D),
        "stone": (0xE8, 0xEE, 0xF5),
        "earth": (0xB8, 0x7A, 0x45),
        "red": (0xE6, 0x33, 0x29),
        "yellow": (0xFC, 0xC2, 0x1A),
        "blue": (0x21, 0x6B, 0xDB),
        "sat_mul": 1.12,
        "mix": 0.42,
    },
    "winter": {
        "grass": (0xF4, 0xFB, 0xFF),
        "foliage": (0x5F, 0xA8, 0xC8),
        "stone": (0xD8, 0xEC, 0xFA),
        "earth": (0x8B, 0x5E, 0x3C),
        "red": (0xD9, 0x38, 0x38),
        "yellow": (0xF5, 0xC8, 0x4C),
        "blue": (0x9A, 0xD8, 0xF5),
        "sat_mul": 0.98,
        "mix": 0.88,
    },
    "sakura": {
        "grass": (0xF8, 0xA5, 0xC8),
        "foliage": (0xA6, 0xE3, 0x9B),
        "stone": (0xC8, 0xCC, 0xD2),
        "earth": (0x5C, 0x3B, 0x1E),
        "red": (0xD9, 0x47, 0x2B),
        "yellow": (0xF7, 0xC9, 0x6E),
        "blue": (0x6B, 0x9E, 0xC8),
        "sat_mul": 1.05,
        "mix": 0.84,
    },
    "desert": {
        "grass": (0xED, 0xCB, 0x8A),
        "foliage": (0x4E, 0x9A, 0x3A),
        "stone": (0xED, 0xCB, 0x8A),
        "earth": (0xC9, 0x8B, 0x4B),
        "red": (0xD6, 0x67, 0x3B),
        "yellow": (0xF4, 0xC4, 0x52),
        "blue": (0x2B, 0xB3, 0xB1),
        "sat_mul": 1.06,
        "mix": 0.86,
    },
    "ancient": {
        "grass": (0x7D, 0xB3, 0x5A),
        "foliage": (0x68, 0x9E, 0x4A),
        "stone": (0xF1, 0xEA, 0xDB),
        "earth": (0xC4, 0x67, 0x3F),
        "red": (0xC4, 0x67, 0x3F),
        "yellow": (0xB0, 0x7A, 0x3B),
        "blue": (0x2F, 0x6B, 0xB3),
        "sat_mul": 1.0,
        "mix": 0.82,
    },
}

FORMAT_ORDER = ("glb", "gltf", "fbx", "obj")


def camel(s):
    parts = re.split(r"[^A-Za-z0-9]+", s)
    return "".join(p[:1].upper() + p[1:] for p in parts if p)


def clean_stem(name):
    return re.sub(r"[^A-Za-z0-9_]+", "_", name).strip("_")


def resolve_pack_dir(pack):
    """Знаходить теку набору: абсолютний шлях, у Kenney 3D assets або у KayKit."""
    p = os.path.expanduser(pack)
    if os.path.isdir(p):
        return os.path.abspath(p)
    kenney_root = os.environ.get("KENNEY_ROOT", DEFAULT_KENNEY_ROOT)
    kaykit_root = os.environ.get("KAYKIT_ROOT", DEFAULT_KAYKIT_ROOT)
    candidates = [
        os.path.join(kenney_root, pack),
        os.path.join(kaykit_root, pack),
        os.path.join(DEFAULT_ASSETS_ROOT, pack),
    ]
    if pack.lower().startswith("kenney/"):
        candidates.insert(0, os.path.join(kenney_root, pack[7:]))
    if pack.lower().startswith("kaykit/"):
        candidates.insert(0, os.path.join(kaykit_root, pack[7:]))
    for c in candidates:
        if os.path.isdir(c):
            return os.path.abspath(c)
    raise FileNotFoundError(f"Набір '{pack}' не знайдено. Перевірено: {candidates}")


def index_pack_models(pack_dir, pref_format="auto"):
    """Індексує всі 3D-файли набору за іменем моделі з пріоритетом форматів GLB > GLTF > FBX > OBJ."""
    order = FORMAT_ORDER if pref_format == "auto" else (pref_format,) + tuple(f for f in FORMAT_ORDER if f != pref_format)
    rank = {ext: i for i, ext in enumerate(order)}
    by_stem = {}
    for root, dirs, files in os.walk(pack_dir):
        # пропускаємо службові та архівні теки
        dirs[:] = [d for d in dirs if not d.startswith(".") and d.lower() not in ("_архіви", "_архів", "demo", "samples")]
        for fn in files:
            ext = os.path.splitext(fn)[1].lower().lstrip(".")
            if ext not in rank:
                continue
            stem = os.path.splitext(fn)[0]
            full = os.path.join(root, fn)
            # для KayKit/Kenney: список варіантів (основний + запасний формат, напр. OBJ при ASCII FBX)
            by_stem.setdefault(stem, []).append((rank[ext], ext, full))
    for stem in by_stem:
        by_stem[stem].sort(key=lambda t: (t[0], t[2]))
    return by_stem


def select_models(by_stem, spec):
    """Відбирає моделі за списком через кому, масками glob, @файлом або 'all'."""
    all_stems = sorted(by_stem.keys())
    if not spec or spec.strip().lower() == "all":
        return all_stems
    raw = spec.strip()
    if raw.startswith("@") and os.path.isfile(raw[1:]):
        with open(raw[1:], encoding="utf-8") as fh:
            tokens = [l.strip() for l in fh if l.strip() and not l.strip().startswith("#")]
    else:
        tokens = [t.strip() for t in re.split(r"[,\n;]+", raw) if t.strip()]
    picked, seen = [], set()
    for tok in tokens:
        matches = [s for s in all_stems if fnmatch.fnmatch(s, tok) or fnmatch.fnmatch(s.lower(), tok.lower())]
        if not matches and tok in by_stem:
            matches = [tok]
        if not matches:
            print(f"K-CONV !! модель не знайдено: {tok}")
        for m in matches:
            if m not in seen:
                seen.add(m)
                picked.append(m)
    return picked


def default_prefix(pack, pack_dir):
    low = pack_dir.lower()
    base = os.path.basename(pack_dir.rstrip("/"))
    if "kaykit" in low:
        return "KayKit" + camel(base.replace("KayKit", "").replace("Pack", "").replace("1.0", "").replace("FREE", ""))
    return "Kenney" + camel(base.replace("Kit", "").replace("Pack", ""))


# ---------------- Режим Blender ----------------
def run_in_blender():
    import bpy
    import numpy as np

    pack = os.environ.get("KENNEY_PACK", "").strip()
    if not pack:
        raise RuntimeError("Не задано KENNEY_PACK (назва або шлях до набору Kenney/KayKit).")
    models_spec = os.environ.get("KENNEY_MODELS", "all")
    theme_name = os.environ.get("KENNEY_THEME", "original").strip().lower()
    scale = float(os.environ.get("KENNEY_SCALE", "1.0"))
    rot_z = float(os.environ.get("KENNEY_ROT_Z", "0.0"))
    pref_format = os.environ.get("KENNEY_FORMAT", "auto").strip().lower()
    palette_dir = os.environ.get("KENNEY_PALETTE_DIR", "").strip()
    preview_path = os.environ.get("KENNEY_PREVIEW", "").strip()
    if theme_name not in THEMES:
        raise ValueError(f"Невідома тема '{theme_name}'. Доступні: {list(THEMES)}")

    pack_dir = resolve_pack_dir(pack)
    prefix = os.environ.get("KENNEY_PREFIX", "").strip() or default_prefix(pack, pack_dir)
    by_stem = index_pack_models(pack_dir, pref_format)
    stems = select_models(by_stem, models_spec)
    if not stems:
        raise RuntimeError(f"У наборі '{pack_dir}' не знайдено жодної моделі за списком '{models_spec}'.")

    # Пошук зовнішніх текстур набору (для FBX/OBJ, якщо імпортер не підтягнув шлях)
    pack_textures = {}
    for root, _, files in os.walk(pack_dir):
        for fn in files:
            if fn.lower().endswith((".png", ".jpg", ".jpeg", ".webp")) and "preview" not in fn.lower() and "sample" not in fn.lower() and "contents" not in fn.lower():
                pack_textures.setdefault(fn.lower(), os.path.join(root, fn))

    def srgb_to_linear(c):
        return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

    def linear_to_srgb(c):
        c = np.clip(c, 0.0, 1.0)
        return np.where(c <= 0.0031308, c * 12.92, 1.055 * (c ** (1.0 / 2.4)) - 0.055)

    def recolor_rgba_array(rgba, theme):
        """Перефарбовує RGBA-масив [0..1] (sRGB) під палітру острова зі збереженням світлотіні."""
        if theme is None:
            return rgba
        rgb = np.clip(rgba[..., :3], 0.0, 1.0)
        alpha = rgba[..., 3:4]
        mx = rgb.max(axis=-1)
        mn = rgb.min(axis=-1)
        df = mx - mn
        val = mx
        sat = np.where(mx > 1e-5, df / np.maximum(mx, 1e-5), 0.0)
        # Hue [0..360)
        hue = np.zeros_like(mx)
        m_r = (df > 1e-5) & (mx == rgb[..., 0])
        m_g = (df > 1e-5) & (mx == rgb[..., 1]) & ~m_r
        m_b = (df > 1e-5) & ~m_r & ~m_g
        hue[m_r] = (60.0 * ((rgb[..., 1][m_r] - rgb[..., 2][m_r]) / df[m_r])) % 360.0
        hue[m_g] = (60.0 * ((rgb[..., 2][m_g] - rgb[..., 0][m_g]) / df[m_g]) + 120.0) % 360.0
        hue[m_b] = (60.0 * ((rgb[..., 0][m_b] - rgb[..., 1][m_b]) / df[m_b]) + 240.0) % 360.0

        def tc(key):
            r, g, b = theme[key]
            return np.array([r / 255.0, g / 255.0, b / 255.0], dtype=np.float32)

        target = rgb.copy()
        # 1) Нейтральні (камінь, білий, сірий) — лишаємо дуже темні майже чорними
        is_neutral = (sat < 0.16) & (val > 0.20)
        # 2) Зелений (трава — світліший/жовто-зелений, листя — глибший зелений)
        is_green = (sat >= 0.16) & (hue >= 62.0) & (hue <= 165.0)
        is_grass = is_green & (val > 0.55)
        is_foliage = is_green & ~is_grass
        # 3) Земля / дерево (помаранчево-коричневі, невисока яскравість)
        is_earth = (sat >= 0.16) & (hue >= 14.0) & (hue < 50.0) & (val < 0.72)
        # 4) Жовтий / золото
        is_yellow = (sat >= 0.16) & (hue >= 42.0) & (hue < 62.0)
        # 5) Червоний / теплий акцент
        is_red = (sat >= 0.16) & ((hue < 18.0) | (hue >= 330.0) | ((hue >= 18.0) & (hue < 42.0) & (val >= 0.72)))
        # 6) Синій / бірюзовий / фіолетовий
        is_blue = (sat >= 0.16) & (hue > 165.0) & (hue < 330.0)

        # Світлотіньовий коефіцієнт: зберігаємо тіні/обʼєм, але не затемнюємо світлі цільові кольори (сніг, пісок, мармур, сакуру)
        lum = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2])[..., None]

        def shade(col_rgb):
            c_lum = float(0.299 * col_rgb[0] + 0.587 * col_rgb[1] + 0.114 * col_rgb[2])
            raw = np.clip((lum + 0.12) / max(c_lum + 0.12, 0.2), 0.55, 1.35)
            ratio = 0.62 + 0.38 * raw
            return np.clip(col_rgb * ratio, 0.0, 1.0)

        # На палітрах Kenney зелена трава зазвичай має val ~0.42–0.75: беремо всю яскравішу половину як grass
        is_grass = is_green & (val > 0.36)
        is_foliage = is_green & ~is_grass

        for mask, key in (
            (is_neutral, "stone"),
            (is_grass, "grass"),
            (is_foliage, "foliage"),
            (is_earth, "earth"),
            (is_yellow, "yellow"),
            (is_red, "red"),
            (is_blue, "blue"),
        ):
            if np.any(mask):
                target[mask] = shade(tc(key))[mask]

        mix = theme["mix"]
        out = rgb * (1.0 - mix) + target * mix
        # Насиченість
        ol = (0.299 * out[..., 0] + 0.587 * out[..., 1] + 0.114 * out[..., 2])[..., None]
        out = np.clip(ol + (out - ol) * theme["sat_mul"], 0.0, 1.0)
        return np.concatenate([out, alpha], axis=-1)

    def apply_theme_to_image(img, suffix):
        """Створює перефарбовану копію текстури (або повертає оригінал для theme=original)."""
        theme = THEMES[theme_name]
        if theme is None:
            return img
        new_name = f"{os.path.splitext(img.name)[0]}_{suffix}"
        if new_name in bpy.data.images:
            return bpy.data.images[new_name]
        w, h = img.size[0], img.size[1]
        if w == 0 or h == 0:
            return img
        pix = np.empty(w * h * 4, dtype=np.float32)
        img.pixels.foreach_get(pix)
        arr = pix.reshape((h, w, 4))
        recolored = recolor_rgba_array(arr, theme)
        out_img = bpy.data.images.new(new_name, width=w, height=h, alpha=True)
        out_img.pixels.foreach_set(recolored.reshape(-1))
        out_img.pack()
        if palette_dir:
            os.makedirs(palette_dir, exist_ok=True)
            out_path = os.path.join(palette_dir, f"{clean_stem(prefix)}_{theme_name}.png")
            out_img.filepath_raw = out_path
            out_img.file_format = 'PNG'
            out_img.save()
        return out_img

    def import_file(candidates):
        """Пробує імпортувати перший робочий формат моделі (з фолбеком при ASCII FBX)."""
        last_err = None
        for _, ext, path in candidates:
            before = set(bpy.data.objects)
            try:
                if ext in ("glb", "gltf"):
                    bpy.ops.import_scene.gltf(filepath=path)
                elif ext == "fbx":
                    bpy.ops.import_scene.fbx(filepath=path)
                elif ext == "obj":
                    bpy.ops.wm.obj_import(filepath=path)
                new = [o for o in bpy.data.objects if o not in before]
                if any(o.type == 'MESH' for o in new):
                    return new, ext, path
            except Exception as e:
                last_err = e
                for o in list(bpy.data.objects):
                    if o not in before:
                        bpy.data.objects.remove(o, do_unlink=True)
        raise RuntimeError(f"Не вдалося імпортувати модель ({candidates}): {last_err}")

    def linked_base_tex(mat):
        if not mat or not mat.use_nodes:
            return None
        for nd in mat.node_tree.nodes:
            if nd.type == 'BSDF_PRINCIPLED':
                inp = nd.inputs.get("Base Color")
                if inp and inp.is_linked and inp.links[0].from_node.type == 'TEX_IMAGE':
                    return inp.links[0].from_node
        return None

    def flat_base_color_srgb(mat):
        """Повертає плоский Base Color (sRGB 0..1) безтекстурного матеріалу."""
        rgba = (0.8, 0.8, 0.8, 1.0)
        if mat and mat.use_nodes:
            for nd in mat.node_tree.nodes:
                if nd.type == 'BSDF_PRINCIPLED':
                    c = nd.inputs["Base Color"].default_value
                    lin = np.array([c[0], c[1], c[2]], dtype=np.float32)
                    srgb = linear_to_srgb(lin)
                    return (float(srgb[0]), float(srgb[1]), float(srgb[2]), float(c[3]))
        elif mat:
            c = mat.diffuse_color
            srgb = linear_to_srgb(np.array([c[0], c[1], c[2]], dtype=np.float32))
            return (float(srgb[0]), float(srgb[1]), float(srgb[2]), 1.0)
        return rgba

    # Створюємо колекцію COL_<Prefix>
    col_name = f"COL_{clean_stem(prefix)}"
    col = bpy.data.collections.new(col_name)
    bpy.context.scene.collection.children.link(col)

    imported_objs = []
    # Загальна таблиця плоских кольорів для безтекстурних наборів -> єдина палітра 64×64 (8×8 клітинок по 8×8 пікс.)
    flat_colors = []
    flat_index = {}

    def get_flat_swatch(rgba):
        key = tuple(int(round(v * 255)) for v in rgba[:3])
        if key not in flat_index:
            if len(flat_colors) >= 64:
                # якщо раптом > 64 кольорів, беремо найближчий
                best = min(range(len(flat_colors)), key=lambda i: sum((flat_colors[i][k] * 255 - key[k]) ** 2 for k in range(3)))
                return best
            flat_index[key] = len(flat_colors)
            flat_colors.append(rgba)
        return flat_index[key]

    x_cursor = 0.0
    for stem in stems:
        new_obs, ext, src_path = import_file(by_stem[stem])
        meshes = [o for o in new_obs if o.type == 'MESH' and len(o.data.vertices) > 0]
        if not meshes:
            for o in new_obs:
                if o.name in bpy.data.objects:
                    bpy.data.objects.remove(o, do_unlink=True)
            continue

        # Прибираємо вбудовані анімації (напр., door-rotate.glb), щоб обʼєкт не стрибав при рендері
        for o in meshes:
            o.animation_data_clear()
            mw = o.matrix_world.copy()
            o.parent = None
            o.matrix_world = mw

        bpy.ops.object.select_all(action='DESELECT')
        for o in meshes:
            o.select_set(True)
        bpy.context.view_layer.objects.active = meshes[0]
        if len(meshes) > 1:
            bpy.ops.object.join()
        ob = bpy.context.view_layer.objects.active

        # Видаляємо порожні Empty / Armature / Light / Camera з імпорту (не чіпаємо злиті meshes, бо join їх уже видалив)
        mesh_set = set(meshes)
        for o in new_obs:
            if o not in mesh_set:
                try:
                    bpy.data.objects.remove(o, do_unlink=True)
                except ReferenceError:
                    pass

        # Застосовуємо масштаб і поворот навколо Z (фасад на -Y за потреби)
        if abs(scale - 1.0) > 1e-6:
            ob.scale = (ob.scale.x * scale, ob.scale.y * scale, ob.scale.z * scale)
        if abs(rot_z) > 1e-6:
            ob.rotation_euler.z += math.radians(rot_z)
        bpy.ops.object.select_all(action='DESELECT')
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

        # Опорна точка = центр основи, Z = 0
        vs = ob.data.vertices
        xs = [v.co.x for v in vs]
        ys = [v.co.y for v in vs]
        zs = [v.co.z for v in vs]
        cx, cy, z0 = (min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0, min(zs)
        w_x = max(xs) - min(xs)
        for v in vs:
            v.co.x -= cx
            v.co.y -= cy
            v.co.z -= z0
        ob.data.update()

        # Перевіряємо матеріали: чи потрібна текстура з теки набору, чи запікання у палітру 64×64
        for slot in ob.material_slots:
            m = slot.material
            tex_nd = linked_base_tex(m)
            if tex_nd and tex_nd.image and tex_nd.image.size[0] == 0:
                # битий шлях у FBX -> підвантажуємо текстуру з теки набору
                cand = pack_textures.get(os.path.basename(tex_nd.image.filepath or tex_nd.image.name).lower())
                if cand:
                    tex_nd.image = bpy.data.images.load(cand, check_existing=True)

        # Перенесення в колекцію COL_<Prefix> та іменування SM_<Prefix>_<Name>
        for c in list(ob.users_collection):
            c.objects.unlink(ob)
        col.objects.link(ob)
        ob.name = f"SM_{clean_stem(prefix)}_{clean_stem(stem)}"
        ob.location = (x_cursor + w_x / 2.0, 0.0, 0.0)
        x_cursor += max(w_x, 0.5) + 1.2
        imported_objs.append(ob)

    # 1) Запікання безтекстурних матеріалів у спільну палітру 64×64 (для Racing Kit, Car Kit, Watercraft тощо)
    untextured_objs = []
    for ob in imported_objs:
        has_flat = any(linked_base_tex(s.material) is None for s in ob.material_slots) or len(ob.material_slots) == 0
        if has_flat:
            untextured_objs.append(ob)
            if len(ob.material_slots) == 0:
                get_flat_swatch((0.8, 0.8, 0.8, 1.0))
            else:
                for s in ob.material_slots:
                    if linked_base_tex(s.material) is None:
                        get_flat_swatch(flat_base_color_srgb(s.material))

    pal64_mat = None
    if untextured_objs and flat_colors:
        pal_arr = np.ones((64, 64, 4), dtype=np.float32)
        for idx, rgba in enumerate(flat_colors):
            gx, gy = idx % 8, idx // 8
            pal_arr[gy * 8:(gy + 1) * 8, gx * 8:(gx + 1) * 8, :] = rgba
        if THEMES[theme_name] is not None:
            pal_arr = recolor_rgba_array(pal_arr, THEMES[theme_name])
        img_name = f"T_{clean_stem(prefix)}_Pal64_{theme_name}"
        pal_img = bpy.data.images.new(img_name, width=64, height=64, alpha=True)
        pal_img.pixels.foreach_set(pal_arr.reshape(-1))
        pal_img.pack()
        if palette_dir:
            os.makedirs(palette_dir, exist_ok=True)
            out_path = os.path.join(palette_dir, f"{clean_stem(prefix)}_pal64_{theme_name}.png")
            pal_img.filepath_raw = out_path
            pal_img.file_format = 'PNG'
            pal_img.save()

        pal64_mat = bpy.data.materials.new(f"MAT_{clean_stem(prefix)}_Pal64")
        pal64_mat.use_nodes = True
        bsdf = next(nd for nd in pal64_mat.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED')
        tex_nd = pal64_mat.node_tree.nodes.new('ShaderNodeTexImage')
        tex_nd.image = pal_img
        tex_nd.interpolation = 'Closest'
        pal64_mat.node_tree.links.new(tex_nd.outputs['Color'], bsdf.inputs['Base Color'])

        for ob in untextured_objs:
            me = ob.data
            if not me.uv_layers:
                me.uv_layers.new(name="UVMap")
            uvl = me.uv_layers.active.data
            old_mats = [s.material for s in ob.material_slots]
            # Визначаємо, які полігони без текстури -> переносимо їх UV у центр відповідної клітинки 8×8
            flat_slot_uv = {}
            for si, m in enumerate(old_mats):
                if linked_base_tex(m) is None:
                    sw = get_flat_swatch(flat_base_color_srgb(m))
                    u = (sw % 8 + 0.5) / 8.0
                    v = (sw // 8 + 0.5) / 8.0
                    flat_slot_uv[si] = (u, v)
            if not old_mats:
                sw = get_flat_swatch((0.8, 0.8, 0.8, 1.0))
                flat_slot_uv[0] = ((sw % 8 + 0.5) / 8.0, (sw // 8 + 0.5) / 8.0)

            all_flat = len(flat_slot_uv) >= max(1, len(old_mats))
            if all_flat:
                for p in me.polygons:
                    uv = flat_slot_uv.get(p.material_index, (0.5 / 8.0, 0.5 / 8.0))
                    for li in p.loop_indices:
                        uvl[li].uv = uv
                    p.material_index = 0
                me.materials.clear()
                me.materials.append(pal64_mat)
            else:
                # Змішаний меш: частина з текстурою, частина плоскі -> додаємо pal64_mat одним слотом
                pal_idx = len(me.materials)
                me.materials.append(pal64_mat)
                for p in me.polygons:
                    if p.material_index in flat_slot_uv:
                        uv = flat_slot_uv[p.material_index]
                        for li in p.loop_indices:
                            uvl[li].uv = uv
                        p.material_index = pal_idx
        print(f"K-CONV запечено {len(flat_colors)} плоских кольорів у палітру 64×64 ({img_name}) для {len(untextured_objs)} моделей")

    # 2) Дедуплікація однакових текстур (напр., platformer_texture.001/.002 -> один атлас) та перефарбування під тему
    import hashlib
    canon_img = {}
    for ob in imported_objs:
        for s in ob.material_slots:
            m = s.material
            if m == pal64_mat:
                continue
            tex_nd = linked_base_tex(m)
            if not tex_nd or not tex_nd.image or tex_nd.image.size[0] == 0:
                continue
            im = tex_nd.image
            w, h = im.size[0], im.size[1]
            pix = np.empty(w * h * 4, dtype=np.float32)
            im.pixels.foreach_get(pix)
            sig = (w, h, hashlib.md5(pix.tobytes()).hexdigest())
            if sig not in canon_img:
                canon_img[sig] = apply_theme_to_image(im, theme_name) if THEMES[theme_name] is not None else im
            tex_nd.image = canon_img[sig]

    # 3) Превʼю-картинка ряду моделей (за запитом --preview / KENNEY_PREVIEW)
    if preview_path and imported_objs:
        os.makedirs(os.path.dirname(os.path.abspath(preview_path)), exist_ok=True)
        sc = bpy.context.scene
        sc.render.engine = 'BLENDER_WORKBENCH'
        sc.view_settings.view_transform = 'Standard'
        sc.view_settings.look = 'None'
        sc.display.shading.light = 'STUDIO'
        sc.display.shading.color_type = 'TEXTURE'
        sc.render.resolution_x = 1280
        sc.render.resolution_y = 480
        sc.render.film_transparent = False
        sc.world.use_nodes = False
        bg_map = {
            "winter": (0.78, 0.89, 0.97),
            "sakura": (0.97, 0.87, 0.92),
            "desert": (0.96, 0.88, 0.72),
            "ancient": (0.88, 0.91, 0.95),
            "school": (0.82, 0.92, 0.98),
            "original": (0.85, 0.91, 0.96),
        }
        sc.world.color = bg_map.get(theme_name, (0.85, 0.91, 0.96))

        # Обчислюємо загальний bounding box усіх SM_ обʼєктів
        bpy.context.view_layer.update()
        all_min = [1e9, 1e9, 1e9]
        all_max = [-1e9, -1e9, -1e9]
        for ob in imported_objs:
            for v in ob.data.vertices:
                wp = ob.matrix_world @ v.co
                for k in range(3):
                    all_min[k] = min(all_min[k], wp[k])
                    all_max[k] = max(all_max[k], wp[k])
        cx = (all_min[0] + all_max[0]) / 2.0
        cy = (all_min[1] + all_max[1]) / 2.0
        cz = (all_min[2] + all_max[2]) / 2.0
        span_x = max(all_max[0] - all_min[0], 1.5)
        span_z = max(all_max[2] - all_min[2], 1.0)
        aspect = sc.render.resolution_x / sc.render.resolution_y
        span = max(span_x * 1.15, span_z * aspect * 1.35)

        cam_data = bpy.data.cameras.new("PV_Cam")
        cam_data.type = 'ORTHO'
        cam_data.ortho_scale = span
        cam = bpy.data.objects.new("PV_Cam", cam_data)
        sc.collection.objects.link(cam)
        cam.location = (cx, cy - span * 1.5, cz + span * 0.45)
        from mathutils import Vector
        direction = Vector((cx, cy, cz)) - cam.location
        cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
        sc.camera = cam
        sc.render.filepath = preview_path
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam, do_unlink=True)
        print(f"K-CONV превʼю збережено: {preview_path}")

    print(f"K-CONV готово: {len(imported_objs)} моделей ({prefix}, тема {theme_name})")


# ---------------- Режим CLI-обгортки (python3 tools/kenney_import.py ...) ----------------
def pack_json_to_js(json_path, js_path, var_name):
    with open(json_path, encoding="utf-8") as fh:
        d = json.load(fh)
    keep = ("tris", "verts", "box", "pos", "nrm", "uv", "idx", "i32", "groups", "mats", "lod", "col", "lv")
    out = {"tex": d.get("tex", {}), "m": {k: {f: v[f] for f in keep if f in v} for k, v in d.get("m", {}).items()}}
    if d.get("texS"):
        out["texS"] = d["texS"]
    os.makedirs(os.path.dirname(os.path.abspath(js_path)), exist_ok=True)
    js = f"/* ІнфоКвест HD · пакет моделей ({var_name}) */\nwindow.{var_name}='{json.dumps(out, separators=(',', ':'))}';\n"
    with open(js_path, "w", encoding="utf-8") as fh:
        fh.write(js)
    return os.path.getsize(js_path)


def run_cli():
    ap = argparse.ArgumentParser(description="ІнфоКвест HD · K-CONV: конвертер Kenney/KayKit -> iqa_export JSON / JS")
    ap.add_argument("--pack", required=True, help="Назва набору (напр. 'Platformer Kit', 'Racing Kit', 'KayKit/Forest') або шлях")
    ap.add_argument("--models", default="all", help="Список моделей через кому, glob-маски, @файл або 'all'")
    ap.add_argument("--theme", default="original", choices=list(THEMES.keys()), help="Палітра острова")
    ap.add_argument("--all-themes", action="store_true", help="Згенерувати одразу всі 5 тем островів (school, winter, sakura, desert, ancient)")
    ap.add_argument("--scale", type=float, default=1.0, help="Масштаб моделей")
    ap.add_argument("--rot-z", type=float, default=0.0, help="Поворот навколо Z (градуси)")
    ap.add_argument("--prefix", default="", help="Префікс у SM_<Prefix>_<Name>")
    ap.add_argument("--format", default="auto", choices=["auto", "glb", "gltf", "fbx", "obj"])
    ap.add_argument("--out", required=True, help="Вихідний JSON-файл (для --all-themes додається _<тема>)")
    ap.add_argument("--js", default="", help="Опційно: запакувати JSON у JS-пакет")
    ap.add_argument("--var", default="KENNEY_SRC", help="Ім'я глобальної змінної для --js")
    ap.add_argument("--tex-size", type=int, default=512, help="IQA_TEX для експортера (128/256/512/1024)")
    ap.add_argument("--palette-dir", default="", help="Тека для збереження PNG-палітр")
    ap.add_argument("--preview", default="", help="Шлях до PNG-превʼю ряду моделей")
    ap.add_argument("--blender", default=DEFAULT_BLENDER, help="Шлях до Blender 4.5 LTS")
    args = ap.parse_args()

    themes = ["school", "winter", "sakura", "desert", "ancient"] if args.all_themes else [args.theme]
    export_py = os.path.join(ROOT, "tools", "iqa_export.py")
    self_py = os.path.abspath(__file__)

    for th in themes:
        out_json = args.out
        if args.all_themes:
            base, ext = os.path.splitext(args.out)
            out_json = f"{base}_{th}{ext or '.json'}"
        os.makedirs(os.path.dirname(os.path.abspath(out_json)), exist_ok=True)
        env = os.environ.copy()
        env.update({
            "KENNEY_PACK": args.pack,
            "KENNEY_MODELS": args.models,
            "KENNEY_THEME": th,
            "KENNEY_SCALE": str(args.scale),
            "KENNEY_ROT_Z": str(args.rot_z),
            "KENNEY_PREFIX": args.prefix,
            "KENNEY_FORMAT": args.format,
            "IQA_TEX": str(args.tex_size),
        })
        if args.palette_dir:
            env["KENNEY_PALETTE_DIR"] = os.path.abspath(args.palette_dir)
        if args.preview:
            pv = args.preview
            if args.all_themes:
                b, e = os.path.splitext(pv)
                pv = f"{b}_{th}{e or '.png'}"
            env["KENNEY_PREVIEW"] = os.path.abspath(pv)

        cmd = [args.blender, "-b", "--factory-startup", "--python-exit-code", "1", "-P", export_py, "--", os.path.abspath(out_json), self_py]
        res = subprocess.run(cmd, env=env, text=True)
        if res.returncode != 0:
            sys.exit(res.returncode)
        if args.js:
            js_path = args.js
            if args.all_themes:
                b, e = os.path.splitext(js_path)
                js_path = f"{b}_{th}{e or '.js'}"
            sz = pack_json_to_js(out_json, js_path, args.var)
            print(f"K-CONV JS-пакет: {js_path} ({sz // 1024} КБ)")


def _in_blender():
    try:
        import bpy  # noqa: F401
        return True
    except ImportError:
        return False


if __name__ == "__main__":
    if _in_blender():
        run_in_blender()
    else:
        run_cli()
