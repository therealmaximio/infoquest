# Вшиває assets/build/*.json у index.html між /*IQA-BEGIN*/ і /*IQA-END*/
# HQ-рівні (LOD0 великих моделей + текстури 2048) -> assets/hq/iqa-hq.js (гра вантажить лише на потужних ПК).
# Запуск: python3 tools/embed_assets.py
import json, glob, os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tex, texS, models, hq_tex, hq_m = {}, {}, {}, {}, {}
for p in sorted(glob.glob(os.path.join(root, "assets", "build", "*.json"))):
    d = json.load(open(p))
    clash = set(models) & set(d["m"])
    assert not clash, "однакові id моделей у різних пакетах: %s (задай IQA_PFX)" % sorted(clash)
    tex.update(d["tex"]); texS.update(d.get("texS", {})); models.update(d["m"])
    if "hq" in d:
        hq_tex.update(d["hq"]["tex"]); hq_m.update(d["hq"]["m"])
bundle = {"tex": tex, "texS": texS, "m": models}
hq_path = os.path.join(root, "assets", "hq", "iqa-hq.js")
if hq_m:
    bundle["hq"] = 1
    os.makedirs(os.path.dirname(hq_path), exist_ok=True)
    with open(hq_path, "w", encoding="utf-8") as f:
        f.write("window.IQA_HQ=" + json.dumps({"tex": hq_tex, "m": hq_m}, separators=(",", ":")) + ";\n")
    print("HQ: %d models, %d textures, %d KB -> assets/hq/iqa-hq.js" % (len(hq_m), len(hq_tex), os.path.getsize(hq_path) // 1024))
elif os.path.exists(hq_path):
    os.remove(hq_path)
blob = json.dumps(bundle, separators=(",", ":"))
f = os.path.join(root, "index.html")
s = open(f, encoding="utf-8").read()
a, b = s.index("/*IQA-BEGIN*/"), s.index("/*IQA-END*/")
s = s[:a] + "/*IQA-BEGIN*/" + blob + s[b:]
open(f, "w", encoding="utf-8").write(s)
print("embedded %d models, %d textures (+%d small), %d KB" % (len(models), len(tex), len(texS), len(blob) // 1024))
