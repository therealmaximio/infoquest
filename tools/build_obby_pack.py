#!/usr/bin/env python3
"""ІнфоКвест HD · K-OBBY-M: збірка пакетів iqa_obby.js (KayKit Platformer + EXTRA-пастки + Kenney ключі/двері/декор у 5 темах)
та iqa_forest.js (KayKit Forest Nature Pack — дерева, кущі, камені для картингу, обби й підскель островів)
+ превʼю всіх тем у assets/kenney/preview/.

Запуск:
  python3 tools/build_obby_pack.py
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONV = os.path.join(ROOT, "tools", "kenney_import.py")
BUILD_DIR = os.path.join(ROOT, "assets", "build", "obby")
PREV_DIR = os.path.join(ROOT, "assets", "kenney", "preview")
PAL_DIR = os.path.join(ROOT, "assets", "kenney", "palettes")

COLORS = ("blue", "red", "green", "yellow")
THEMES = ("school", "winter", "sakura", "desert", "ancient")

# 1) KayKit Platformer FREE: 4-кольорові модулі відповідей А–Г + нейтральні деталі й фініш
KAYKIT_FREE_4C = [
    f"{base}_{c}"
    for base in (
        "platform_2x2x1",
        "platform_4x2x1",
        "platform_4x4x1",
        "platform_6x6x1",
        "platform_slope_4x2x2",
        "arch",
        "hoop",
        "spring_pad",
        "button_base",
        "flag_A",
    )
    for c in COLORS
]
KAYKIT_FREE_EXTRA = [
    "floor_wood_2x2",
    "floor_wood_4x4",
    "pillar_1x1x4",
    "pillar_2x2x4",
    "signage_finish",
    "signage_finish_wide",
    "signage_arrows_left",
    "signage_arrows_right",
    "spring",
    "star_yellow",
    "diamond_blue",
    "heart_red",
    "barrier_2x1x2_blue",
    "railing_straight_single_blue",
]

# 2) KayKit Platformer EXTRA (Unity FBX): пастки, конвеєри, пушка, сітка, скрині
KAYKIT_TRAPS = [
    "saw_trap_red",
    "sawblade",
    "hammer_red",
    "hammerblock",
    "floor_spikes_2x2x1",
    "floor_spikes_4x4x1",
    "floor_spikes_trap_2x2x1_red",
    "spikeball",
    "spikeroller_horizontal",
    "spikeblock_omni_red",
    "swiper_long_red",
    "swiper_double_red",
    "conveyor_2x4x1_blue",
    "conveyor_4x4x1_blue",
    "safetynet_4x2x1_green",
    "cannon_base_red",
    "cannon_bullet",
    "chest_yellow",
    "chest_large_yellow",
]

# 3) Kenney Platformer Kit: ключі, замки, двері, монети, декор (5 тем островів)
# Пропи масштабуємо 1.5x під зріст Біта (1,5 м): двері ~1,5–2,2 м, ключ ~0,57 м, скриня ~0,8 м
KENNEY_PROPS = [
    "key",
    "lock",
    "door-rotate",
    "door-large-open",
    "coin-gold",
    "jewel",
    "crate",
    "barrel",
    "ladder",
    "sign",
    "fence-straight",
    "tree",
    "rocks",
]

# 4) KayKit Forest Nature Pack: дерева, голі дерева, кущі, камені, трава
KAYKIT_FOREST = [
    "Tree_1_A_Color1",
    "Tree_2_A_Color1",
    "Tree_3_A_Color1",
    "Tree_4_A_Color1",
    "Tree_Bare_1_A_Color1",
    "Tree_Bare_2_A_Color1",
    "Bush_1_A_Color1",
    "Bush_2_A_Color1",
    "Bush_3_A_Color1",
    "Bush_4_A_Color1",
    "Rock_1_A_Color1",
    "Rock_1_C_Color1",
    "Rock_2_A_Color1",
    "Rock_2_D_Color1",
    "Rock_3_A_Color1",
    "Rock_3_F_Color1",
    "Grass_1_A_Color1",
    "Grass_2_A_Color1",
]


def run_conv(args):
    cmd = [sys.executable, CONV] + args
    print(">>>", " ".join(args))
    res = subprocess.run(cmd, cwd=ROOT)
    if res.returncode != 0:
        sys.exit(res.returncode)


def merge_bundles(parts, tex_rename_map, out_js, var_name, extra_meta=None):
    """Зливає кілька JSON-пакетів iqa_export у єдиний компактний JS-файл, прибираючи дублі текстур."""
    keep = ("tris", "verts", "box", "pos", "nrm", "uv", "idx", "i32", "groups", "mats", "lod", "col", "lv")
    tex, texS, models = {}, {}, {}
    data_to_key = {}

    def register_tex(src_key, data_url, data_url_s, preferred=None):
        if data_url in data_to_key:
            return data_to_key[data_url]
        key = preferred or src_key
        while key in tex and tex[key] != data_url:
            key += "_"
        tex[key] = data_url
        if data_url_s:
            texS[key] = data_url_s
        data_to_key[data_url] = key
        return key

    for json_path, id_remap in parts:
        with open(json_path, encoding="utf-8") as fh:
            d = json.load(fh)
        local_map = {}
        for k, v in d.get("tex", {}).items():
            pref = tex_rename_map.get((os.path.basename(json_path), k))
            local_map[k] = register_tex(k, v, d.get("texS", {}).get(k), pref)
        for mid, m in d.get("m", {}).items():
            nm = id_remap(mid)
            entry = {f: m[f] for f in keep if f in m}
            new_mats = []
            for mt in entry.get("mats", []):
                mt2 = dict(mt)
                if mt2.get("map") in local_map:
                    mt2["map"] = local_map[mt2["map"]]
                if mt2.get("emis") in local_map:
                    mt2["emis"] = local_map[mt2["emis"]]
                new_mats.append(mt2)
            entry["mats"] = new_mats
            models[nm] = entry

    out = {"tex": tex, "texS": texS, "m": models}
    if extra_meta:
        out.update(extra_meta)
    js = f"/* ІнфоКвест HD · K-OBBY-M ({var_name}) · CC0 KayKit + Kenney */\nwindow.{var_name}='{json.dumps(out, separators=(',', ':'))}';\n"
    with open(out_js, "w", encoding="utf-8") as fh:
        fh.write(js)
    sz = os.path.getsize(out_js)
    print(f"PACKED {out_js}: {len(models)} models, {len(tex)} textures, {sz // 1024} KB")
    return out, sz


def main():
    os.makedirs(BUILD_DIR, exist_ok=True)
    os.makedirs(PREV_DIR, exist_ok=True)
    os.makedirs(PAL_DIR, exist_ok=True)

    # 1. KayKit Platformer FREE (128px текстура-градієнт — за планом §4.1)
    j_free = os.path.join(BUILD_DIR, "kaykit_free.json")
    run_conv([
        "--pack", "KayKit/Platformer",
        "--models", ",".join(KAYKIT_FREE_4C + KAYKIT_FREE_EXTRA),
        "--prefix", "OB",
        "--theme", "original",
        "--tex-size", "128",
        "--out", j_free,
    ])
    # Компактне превʼю вибірки платформ і воріт (щоб чітко читалось на картинці)
    run_conv([
        "--pack", "KayKit/Platformer",
        "--models", "platform_2x2x1_blue,platform_2x2x1_red,platform_2x2x1_green,platform_2x2x1_yellow,platform_slope_4x2x2_blue,arch_red,hoop_green,spring_pad_yellow,flag_A_blue,signage_finish,star_yellow,diamond_blue,heart_red",
        "--prefix", "OBP",
        "--theme", "original",
        "--tex-size", "128",
        "--preview", os.path.join(PREV_DIR, "obby_kaykit_platforms.png"),
        "--out", os.path.join(BUILD_DIR, "_pv_plat.json"),
    ])

    # 2. KayKit Platformer EXTRA (FBX-пастки й скрині)
    j_traps = os.path.join(BUILD_DIR, "kaykit_traps.json")
    run_conv([
        "--pack", "KayKit/Platformer_EXTRA (з Unity)",
        "--models", ",".join(KAYKIT_TRAPS),
        "--prefix", "OB",
        "--theme", "original",
        "--tex-size", "128",
        "--preview", os.path.join(PREV_DIR, "obby_kaykit_traps.png"),
        "--out", j_traps,
    ])

    # 3. Kenney Platformer Kit (ключі, замки, двері, декор) у всіх 5 темах островів
    j_kenney_base = os.path.join(BUILD_DIR, "kenney_props.json")
    run_conv([
        "--pack", "Platformer Kit",
        "--models", ",".join(KENNEY_PROPS),
        "--prefix", "OBK",
        "--scale", "1.5",
        "--all-themes",
        "--tex-size", "256",
        "--palette-dir", PAL_DIR,
        "--preview", os.path.join(PREV_DIR, "obby_theme.png"),
        "--out", j_kenney_base,
    ])

    # Витягуємо 5 тематичних текстур Kenney (геометрія зберігається 1 раз, текстури — для всіх 5 тем!)
    kenney_theme_tex = {}
    kenney_theme_texS = {}
    for th in THEMES:
        jp = os.path.join(BUILD_DIR, f"kenney_props_{th}.json")
        with open(jp, encoding="utf-8") as fh:
            d = json.load(fh)
        tk = next(iter(d["tex"]))
        kenney_theme_tex[f"kenney_obby_{th}"] = d["tex"][tk]
        if d.get("texS", {}).get(tk):
            kenney_theme_texS[f"kenney_obby_{th}"] = d["texS"][tk]

    # Збираємо єдиний iqa_obby.js (геометрія KayKit FREE + EXTRA + Kenney school + 5 текстур тем)
    j_kenney_school = os.path.join(BUILD_DIR, "kenney_props_school.json")
    with open(j_kenney_school, encoding="utf-8") as fh:
        k_tex_key = next(iter(json.load(fh)["tex"]))

    out_obby, sz_obby = merge_bundles(
        parts=[
            (j_free, lambda m: m),
            (j_traps, lambda m: m),
            (j_kenney_school, lambda m: m),
        ],
        tex_rename_map={
            ("kaykit_free.json", "platformer_texture"): "kaykit_platformer",
            ("kaykit_traps.json", "platformer_texture.png"): "kaykit_platformer",
            ("kenney_props_school.json", k_tex_key): "kenney_obby_school",
        },
        out_js=os.path.join(ROOT, "iqa_obby.js"),
        var_name="OBBY_SRC",
        extra_meta={"themes": {th: f"kenney_obby_{th}" for th in THEMES}},
    )
    # Додаємо решту 4 тематичні текстури до iqa_obby.js
    for th in THEMES:
        key = f"kenney_obby_{th}"
        out_obby["tex"][key] = kenney_theme_tex[key]
        if key in kenney_theme_texS:
            out_obby["texS"][key] = kenney_theme_texS[key]
    obby_path = os.path.join(ROOT, "iqa_obby.js")
    with open(obby_path, "w", encoding="utf-8") as fh:
        fh.write(f"/* ІнфоКвест HD · K-OBBY-M (OBBY_SRC) · CC0 KayKit Platformer + EXTRA + Kenney Platformer (5 тем) */\nwindow.OBBY_SRC='{json.dumps(out_obby, separators=(',', ':'))}';\n")
    sz_obby = os.path.getsize(obby_path)
    print(f"FINAL iqa_obby.js: {len(out_obby['m'])} models, {len(out_obby['tex'])} textures, {sz_obby // 1024} KB (ліміт 1536 КБ)")
    assert sz_obby <= 1500 * 1024, f"iqa_obby.js перевищує ліміт 1,5 МБ: {sz_obby // 1024} КБ"

    # 4. KayKit Forest Nature Pack -> iqa_forest.js (для картингу, обби й підскель островів)
    j_forest = os.path.join(BUILD_DIR, "kaykit_forest.json")
    run_conv([
        "--pack", "KayKit/Forest",
        "--models", ",".join(KAYKIT_FOREST),
        "--prefix", "FR",
        "--theme", "original",
        "--tex-size", "256",
        "--preview", os.path.join(PREV_DIR, "forest_nature.png"),
        "--out", j_forest,
    ])
    # Додаткові палітри тем для Forest (зима, сакура, пустеля, античність)
    forest_themes = {}
    forest_themesS = {}
    for th in ("winter", "sakura", "desert", "ancient"):
        jf_th = os.path.join(BUILD_DIR, f"kaykit_forest_{th}.json")
        run_conv([
            "--pack", "KayKit/Forest",
            "--models", "Tree_1_A_Color1",
            "--prefix", "FR",
            "--theme", th,
            "--tex-size", "256",
            "--out", jf_th,
        ])
        with open(jf_th, encoding="utf-8") as fh:
            d = json.load(fh)
        tk = next(iter(d["tex"]))
        forest_themes[f"kaykit_forest_{th}"] = d["tex"][tk]
        if d.get("texS", {}).get(tk):
            forest_themesS[f"kaykit_forest_{th}"] = d["texS"][tk]

    with open(j_forest, encoding="utf-8") as fh:
        f_tex_key = next(iter(json.load(fh)["tex"]))
    out_forest, _ = merge_bundles(
        parts=[(j_forest, lambda m: m)],
        tex_rename_map={("kaykit_forest.json", f_tex_key): "kaykit_forest_school"},
        out_js=os.path.join(ROOT, "iqa_forest.js"),
        var_name="FOREST_SRC",
        extra_meta={"themes": {th: f"kaykit_forest_{th}" for th in THEMES}},
    )
    out_forest["tex"].update(forest_themes)
    out_forest["texS"].update(forest_themesS)
    forest_path = os.path.join(ROOT, "iqa_forest.js")
    with open(forest_path, "w", encoding="utf-8") as fh:
        fh.write(f"/* ІнфоКвест HD · K-OBBY-M (FOREST_SRC) · CC0 KayKit Forest Nature Pack (5 тем) */\nwindow.FOREST_SRC='{json.dumps(out_forest, separators=(',', ':'))}';\n")
    sz_forest = os.path.getsize(forest_path)
    print(f"FINAL iqa_forest.js: {len(out_forest['m'])} models, {len(out_forest['tex'])} textures, {sz_forest // 1024} KB")


if __name__ == "__main__":
    main()
