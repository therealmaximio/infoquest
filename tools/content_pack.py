"""K-TEXT → гра: перетворює content/incoming/{kart,td,golf,marble}.md на mg_<гра>_data.js.

Запуск:  python tools/content_pack.py
Файли mg_*_data.js вантажаться разом із міні-грою (MG_FILES в index.html) і пакуються у збірки за маскою mg_*.js.
  window.MG_DATA_KART[клас]   = [["q",  [питання, правильна, хибна…], пояснення, урок], …]
  window.MG_DATA_TD[клас]     = [["tf", [твердження, 1 | 0],          пояснення, урок], …]
  window.MG_DATA_GOLF[клас]   = [{ name, hint, rows, dir, cmds, best, u }, …]   (rows: "S" старт, "O" лунка, "#" стіна, "~" вода)
  window.MG_DATA_MARBLE[клас] = [{ t, o: [["§назва", крок1, …]] }, …]          (формат уроку для MG_MARBLE.challenges)
Кожну лунку перевіряє авторська «Програма» через MG_GOLF.simulate (той самий код, що в грі): має дійти до лунки.
"""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "content" / "incoming"
HEAD = re.compile(r"^## (\d) клас · урок (\d+)")


def lines(name): return (SRC / name).read_text(encoding="utf8").splitlines()


def kart():
    out, k, u, cur = {}, None, None, None
    def flush():
        if cur and len(cur["x"]) >= 3 and cur["right"]:
            out.setdefault(k, []).append(["q", [cur["q"], cur["right"]] + cur["x"][1:], cur["why"], u])
    for l in lines("kart.md"):
        m = HEAD.match(l)
        if m: flush(); cur = None; k, u = int(m[1]), int(m[2]); continue
        if l.startswith("? "): flush(); cur = {"q": l[2:].strip(), "right": None, "x": [None], "why": ""}
        elif cur and l.startswith("+ "): cur["right"] = l[2:].strip()
        elif cur and l.startswith("- "): cur["x"].append(l[2:].strip())
        elif cur and l.startswith("= "): cur["why"] = l[2:].strip()
    flush(); return out


def td():
    out, k, u, cur = {}, None, None, None
    for l in lines("td.md"):
        m = HEAD.match(l)
        if m: k, u = int(m[1]), int(m[2]); continue
        if l[:2] in ("+ ", "- "): cur = ["tf", [l[2:].strip(), 1 if l[0] == "+" else 0], "", u]; out.setdefault(k, []).append(cur)
        elif cur and l.startswith("= "): cur[2] = l[2:].strip()
    return out


GOLF_HEAD = re.compile(r"^## Лунка (\d+) · (\d) клас · тема: (.*?)(?: \(урок (\d+)\))?$")


def golf_program(text):
    """«праворуч, повторити 2 { вперед 1 }, якщо стіна { праворуч }» → ["right", "f1", "rep2", "wall"]."""
    ids = []
    for part in re.findall(r"повторити \d+ \{[^}]*\}|якщо стіна \{[^}]*\}|[^,]+", text):
        part = part.strip()
        if not part: continue
        m = re.fullmatch(r"повторити (\d+) \{\s*(.*?)\s*\}", part)
        if m:
            inner = golf_program(m[2]); assert len(inner) == 1, part
            ids += inner + ["rep%s" % m[1]]; continue
        if re.fullmatch(r"якщо стіна \{\s*праворуч\s*\}", part): ids.append("wall"); continue
        m = re.fullmatch(r"(вперед|назад) (\d)", part)
        if m: ids.append(("f" if m[1] == "вперед" else "b") + m[2]); continue
        ids.append({"ліворуч": "left", "праворуч": "right"}[part])
    return ids


def golf():
    out, hole, grid = {}, None, None
    for l in lines("golf.md") + ["## end"]:
        if l.startswith("## "):
            if hole: out.setdefault(hole["k"], []).append(hole)
            m = GOLF_HEAD.match(l); hole = None
            if m: hole = {"k": int(m[2]), "name": m[3].strip(), "u": int(m[4]) if m[4] else None, "rows": [], "dir": 3, "extra": int(m[1]) > 30}
            continue
        if not hole: continue
        if l.startswith("```"): grid = not grid; continue
        if grid: hole["rows"].append(l.replace(" ", "").replace("H", "O")); continue
        if l.startswith("Команди: "):
            c = l[9:]
            hole["cmds"] = ["left"] + (["right"] if "праворуч" in c.split("{")[0] else []) + (["wall"] if "якщо стіна" in c else []) + (["rep"] if "повторити" in c else []) + (["back"] if "назад" in c else []) + ["fwd1" if "вперед 1" in c else "fwd"]
        elif l.startswith("Програма: "): hole["prog"] = golf_program(l[10:])
        elif l.startswith("Підказка: "): hole["hint"] = l[10:].strip()
    res = {}
    for k, holes in out.items():
        for h in holes:
            res.setdefault(k, []).append({"name": h["name"], "hint": h.get("hint", ""), "rows": h["rows"], "dir": h["dir"], "cmds": h["cmds"], "best": h["prog"], "u": h["u"], "extra": h["extra"]})
    return res


MARBLE_HEAD = re.compile(r"^## (\d) клас · урок (\d+) · (.+)$")


def marble():
    out, cur = {}, None
    for l in lines("marble.md"):
        m = MARBLE_HEAD.match(l)
        if m: cur = {"t": m[3].strip(), "o": [["§" + m[3].strip()]], "u": int(m[2])}; out.setdefault(int(m[1]), []).append(cur); continue
        m = re.match(r"^\d+\. (.+)$", l)
        if cur and m: cur["o"][0].append(m[1].strip())
    return out


def check_golf(data):
    """Авторські програми — через справжній MG_GOLF.simulate (потрібен Node); без Node перевірка пропускається з попередженням."""
    js = "const {simulate}=require(%s);const D=%s;let bad=[];for(const k in D)for(const h of D[k]){const r=simulate(h.rows,h.best,h.dir).result;if(r!=='goal')bad.push(k+' кл. '+h.name+': '+r)}console.log(JSON.stringify(bad))" % (json.dumps(str(ROOT / "mg_golf.js")), json.dumps(data, ensure_ascii=False))
    try: r = subprocess.run(["node", "-e", js], capture_output=True, text=True, encoding="utf8")
    except FileNotFoundError: print("УВАГА: Node не знайдено — лунки не перевірено (tests/mg_golf.test.cjs перевіряє їх теж)"); return
    bad = json.loads(r.stdout or "null"); assert r.returncode == 0 and bad == [], r.stderr or bad


def write(name, var, data):
    p = ROOT / name
    p.write_text("/* Згенеровано tools/content_pack.py з content/incoming (K-TEXT). Не редагувати вручну. */\n(typeof window !== \"undefined\" ? window : global).%s = %s;\n" % (var, json.dumps(data, ensure_ascii=False, separators=(",", ":"))), encoding="utf8", newline="\n")
    n = sum(len(v) for v in data.values()); print(f"{name}: {n} завдань, класи {sorted(data)}, {p.stat().st_size // 1024} КБ")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    G = golf(); check_golf(G)
    write("mg_kart_data.js", "MG_DATA_KART", kart()); write("mg_td_data.js", "MG_DATA_TD", td())
    write("mg_golf_data.js", "MG_DATA_GOLF", G); write("mg_marble_data.js", "MG_DATA_MARBLE", marble())


if __name__ == "__main__":
    main()
