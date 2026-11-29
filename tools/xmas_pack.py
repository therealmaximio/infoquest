# ІнфоКвест HD · K-NY: пакет iqa_xmas.js (моделі KayKit Holiday для «Новорічного потяга» і «Сніжків знань»).
# Спершу: Blender -b --factory-startup -P tools/iqa_export.py -- assets/build/xmas/xmas.json assets/src/kaykit_xmas.py
# Потім:  python3 tools/xmas_pack.py
import json, os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(root, "assets", "build", "xmas", "xmas.json")))
keep = ("tris", "verts", "box", "pos", "nrm", "uv", "idx", "i32", "groups", "mats")
out = {"tex": d["tex"], "m": {k: {f: v[f] for f in keep} for k, v in d["m"].items()}}
js = "/* ІнфоКвест: новорічні моделі KayKit Holiday Bits (CC0, Kay Lousberg) для міні-ігор — assets/src/kaykit_xmas.py, tools/xmas_pack.py */window.XMAS_SRC='" + json.dumps(out, separators=(",", ":")) + "';\n"
open(os.path.join(root, "iqa_xmas.js"), "w", encoding="utf-8").write(js)
print("iqa_xmas.js", len(js) // 1024, "KB,", len(out["m"]), "моделей")
