#!/usr/bin/env python3
"""Packs PNG illustrations from E:\\3D\\infoquest-hd\\assets\\illustrations into iqa_art.js (window.IQ_ART).
Uses Blender's built-in image rescaler & WebP encoder (zero external Python deps).
"""
import json
import os
import subprocess
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART_DIR = os.environ.get("IQ_ART_DIR", r"E:\3D\infoquest-hd\assets\illustrations")
OUT_JS = os.path.join(ROOT, "iqa_art.js")

BLENDER_CANDIDATES = [
    os.environ.get("BLENDER_BIN", ""),
    r"C:\Program Files\Blender Foundation\Blender 4.5\blender.exe",
    os.path.expanduser("~/Applications/Blender.app/Contents/MacOS/Blender"),
    "blender",
]
BLENDER = next((p for p in BLENDER_CANDIDATES if p and (os.path.exists(p) or p == "blender")), "blender")

# Max target width & WebP quality by prefix
RULES = [
    ("boss_",   384, 88),
    ("poster_", 480, 86),
    ("island_", 640, 84),
    ("mode_",   640, 84),
    ("cert_",   800, 84),
    ("hero_",   960, 85),
    ("app_",    512, 90),
]

BLENDER_SCRIPT = r'''
import base64, json, os, sys
import bpy

argv = sys.argv[sys.argv.index("--") + 1:]
SPEC_JSON, TMP_DIR, OUT_JSON = argv[0], argv[1], argv[2]
items = json.load(open(SPEC_JSON, encoding="utf-8"))

sc = bpy.context.scene
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
s = sc.render.image_settings
s.file_format = 'WEBP'
s.color_mode = 'RGB'

out = {}
for it in items:
    key, path, max_w, qual = it["key"], it["path"], it["max_w"], it["qual"]
    im = bpy.data.images.load(path, check_existing=False)
    w, h = im.size[0], im.size[1]
    if w > max_w:
        nw = max_w
        nh = max(1, int(round(h * (max_w / float(w)))))
        im.scale(nw, nh)
    else:
        nw, nh = w, h
    s.quality = qual
    out_p = os.path.join(TMP_DIR, key + ".webp")
    im.save_render(out_p, scene=sc)
    bpy.data.images.remove(im)
    raw = open(out_p, "rb").read()
    out[key] = "data:image/webp;base64," + base64.b64encode(raw).decode("ascii")
    print(f"ART {key:24s} {w}x{h} -> {nw}x{nh}  {len(raw)/1024:5.1f} KB")

with open(OUT_JSON, "w", encoding="utf-8") as fh:
    json.dump(out, fh, separators=(",", ":"))
'''

def main():
    if not os.path.isdir(ART_DIR):
        raise SystemExit(f"Illustrations folder not found: {ART_DIR}")
    items = []
    for fn in sorted(os.listdir(ART_DIR)):
        low = fn.lower()
        if not (low.endswith(".png") or low.endswith(".jpg") or low.endswith(".jpeg") or low.endswith(".webp")):
            continue
        key = os.path.splitext(fn)[0]
        max_w, qual = 640, 85
        for pref, mw, q in RULES:
            if key.startswith(pref):
                max_w, qual = mw, q
                break
        items.append({"key": key, "path": os.path.join(ART_DIR, fn), "max_w": max_w, "qual": qual})

    with tempfile.TemporaryDirectory(prefix="iq_art_") as tmp:
        spec_p = os.path.join(tmp, "spec.json")
        script_p = os.path.join(tmp, "pack.py")
        out_json = os.path.join(tmp, "art.json")
        with open(spec_p, "w", encoding="utf-8") as fh:
            json.dump(items, fh)
        with open(script_p, "w", encoding="utf-8") as fh:
            fh.write(BLENDER_SCRIPT)
        res = subprocess.run([BLENDER, "-b", "--factory-startup", "--python", script_p, "--", spec_p, tmp, out_json],
                             capture_output=True, text=True)
        for line in res.stdout.splitlines():
            if line.startswith("ART "):
                print(line)
        if res.returncode != 0 or not os.path.exists(out_json):
            print(res.stdout[-2000:])
            print(res.stderr[-2000:])
            raise SystemExit(1)
        data = open(out_json, encoding="utf-8").read()
        with open(OUT_JS, "w", encoding="utf-8") as fh:
            fh.write("window.IQ_ART=" + data + ";\n")
        print(f"DONE {OUT_JS}: {len(items)} illustrations, {os.path.getsize(OUT_JS)/1024:.1f} KB")

if __name__ == "__main__":
    main()
