# Вшиває assets/build/*.json у index.html між /*IQA-BEGIN*/ і /*IQA-END*/
# Запуск: python3 tools/embed_assets.py
import json, glob, os, re
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tex, models = {}, {}
for p in sorted(glob.glob(os.path.join(root, "assets", "build", "*.json"))):
    d = json.load(open(p))
    clash = set(models) & set(d["m"])
    assert not clash, "однакові id моделей у різних пакетах: %s (задай IQA_PFX)" % sorted(clash)
    tex.update(d["tex"]); models.update(d["m"])
blob = json.dumps({"tex": tex, "m": models}, separators=(",", ":"))
f = os.path.join(root, "index.html")
s = open(f, encoding="utf-8").read()
a, b = s.index("/*IQA-BEGIN*/"), s.index("/*IQA-END*/")
s = s[:a] + "/*IQA-BEGIN*/" + blob + s[b:]
open(f, "w", encoding="utf-8").write(s)
print("embedded %d models, %d textures, %d KB" % (len(models), len(tex), len(blob) // 1024))
