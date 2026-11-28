"""Імпорт GLB-моделей (Kenney, CC0) у формат ігрових моделей ІнфоКвесту (const IQA у index.html).

Запуск:  python tools/kenney_iqa_embed.py
Додає або оновлює моделі зі списку MODELS. Повторний запуск безпечний: однакові id перезаписуються.

Формат запису IQA.m[id] той самий, що в iqaGeo(): pos — Int16, квантовані в межах box; nrm — Int8;
uv — Float32 (v перевернуто під TextureLoader з flipY); idx — Uint16/Uint32; mats[0].map — ім’я текстури в IQA.tex.
Моделі без текстури (лише кольори матеріалів) отримують маленьку текстуру-палітру: клітинка на матеріал.
"""
import base64, json, struct, sys, zlib
from pathlib import Path

KENNEY = Path(r"E:\3D\3D\Kenney Game Assets All-in-1\Kenney Game Assets All-in-1\3D assets")
HTML = Path(__file__).resolve().parent.parent / "index.html"

# id у грі: (файл, перефарбування матеріалів {назва: "#RRGGBB"})
BASALT = {"dirt": "#4B403B", "grass": "#6B5A50", "_defaultMat": "#3A322F"}
MODELS = {
    "K_TreeSnowA": ("Holiday Kit/Models/GLB format/tree-snow-a.glb", None),
    "K_TreeSnowB": ("Holiday Kit/Models/GLB format/tree-snow-b.glb", None),
    "K_TreeSnowC": ("Holiday Kit/Models/GLB format/tree-snow-c.glb", None),
    "K_Lantern": ("Holiday Kit/Models/GLB format/lantern.glb", None),
    "K_TreeDecorated": ("Holiday Kit/Models/GLB format/tree-decorated-snow.glb", None),
    "K_PresentA": ("Holiday Kit/Models/GLB format/present-a-cube.glb", None),
    "K_PresentB": ("Holiday Kit/Models/GLB format/present-b-round.glb", None),
    "K_PresentC": ("Holiday Kit/Models/GLB format/present-a-rectangle.glb", None),
    "K_CandyCane": ("Holiday Kit/Models/GLB format/candy-cane-red.glb", None),
    "K_CandyCaneG": ("Holiday Kit/Models/GLB format/candy-cane-green.glb", None),
    "K_Nutcracker": ("Holiday Kit/Models/GLB format/nutcracker.glb", None),
    "K_Reindeer": ("Holiday Kit/Models/GLB format/reindeer.glb", None),
    "K_Sled": ("Holiday Kit/Models/GLB format/sled.glb", None),
    "K_SnowmanHat": ("Holiday Kit/Models/GLB format/snowman-hat.glb", None),
    "K_RockTallA": ("Nature Kit/Models/GLTF format/rock_tallA.glb", BASALT),
    "K_RockTallB": ("Nature Kit/Models/GLTF format/rock_tallB.glb", BASALT),
    "K_RockTallC": ("Nature Kit/Models/GLTF format/rock_tallC.glb", BASALT),
}

COMP = {5120: ("b", 1), 5121: ("B", 1), 5122: ("h", 2), 5123: ("H", 2), 5125: ("I", 4), 5126: ("f", 4)}
NCOMP = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def read_glb(path):
    d = path.read_bytes()
    assert d[:4] == b"glTF", path
    jl = struct.unpack("<I", d[12:16])[0]
    j = json.loads(d[20:20 + jl])
    bl = struct.unpack("<I", d[20 + jl:24 + jl])[0]
    return j, d[28 + jl:28 + jl + bl]


def accessor(j, binb, i):
    a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]
    fmt, size = COMP[a["componentType"]]; n = NCOMP[a["type"]]
    stride = v.get("byteStride") or size * n
    base = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    out = [struct.unpack_from("<" + fmt * n, binb, base + k * stride) for k in range(a["count"])]
    return [x[0] for x in out] if n == 1 else out


def qmul(q, v):  # кватерніон (x, y, z, w) × вектор
    x, y, z, w = q; vx, vy, vz = v
    tx, ty, tz = 2 * (y * vz - z * vy), 2 * (z * vx - x * vz), 2 * (x * vy - y * vx)
    return (vx + w * tx + y * tz - z * ty, vy + w * ty + z * tx - x * tz, vz + w * tz + x * ty - y * tx)


def node_xf(n):
    assert "matrix" not in n, "matrix-вузли не підтримано"
    t = n.get("translation", (0, 0, 0)); r = n.get("rotation", (0, 0, 0, 1)); s = n.get("scale", (1, 1, 1))
    return t, r, s


def apply(chain, p, normal=False):
    for t, r, s in chain:  # від вузла до кореня
        p = (p[0] * s[0], p[1] * s[1], p[2] * s[2]) if not normal else (p[0] / s[0], p[1] / s[1], p[2] / s[2])
        p = qmul(r, p)
        if not normal: p = (p[0] + t[0], p[1] + t[1], p[2] + t[2])
    return p


def png(w, h, rows):  # rows: список байтових рядків RGBA
    raw = b"".join(b"\x00" + r for r in rows)
    chunk = lambda t, data: struct.pack(">I", len(data)) + t + data + struct.pack(">I", zlib.crc32(t + data) & 0xffffffff)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


def hexrgb(h): return [int(h[i:i + 2], 16) for i in (1, 3, 5)]


def convert(mid, rel, recolor, tex):
    path = KENNEY / rel; j, binb = read_glb(path)
    parents = {c: i for i, n in enumerate(j["nodes"]) for c in n.get("children", [])}
    mats = j.get("materials", [])
    textured = any("baseColorTexture" in m.get("pbrMetallicRoughness", {}) for m in mats)
    if textured:
        uri = j["images"][0]["uri"]; tname = "K_" + path.parent.parent.parent.name.replace(" ", "") + "_" + Path(uri).stem
        if tname not in tex: tex[tname] = "data:image/png;base64," + base64.b64encode((path.parent / uri).read_bytes()).decode()
    else:  # палітра: клітинка 4×4 px на матеріал
        cols = []
        for m in mats:
            c = recolor.get(m.get("name"), None) if recolor else None
            cols.append(hexrgb(c) if c else [round(255 * (x ** (1 / 2.2))) for x in m["pbrMetallicRoughness"].get("baseColorFactor", [1, 1, 1, 1])[:3]])
        row = b"".join(bytes(c + [255]) * 4 for c in cols)
        tname = mid + "_pal"; tex[tname] = "data:image/png;base64," + base64.b64encode(png(4 * len(cols), 4, [row] * 4)).decode()
    P, N, U, I = [], [], [], []
    for ni, n in enumerate(j["nodes"]):
        if "mesh" not in n: continue
        chain, k = [], ni
        while k is not None: chain.append(node_xf(j["nodes"][k])); k = parents.get(k)
        for pr in j["meshes"][n["mesh"]]["primitives"]:
            at = pr["attributes"]; base = len(P)
            pos = accessor(j, binb, at["POSITION"]); nrm = accessor(j, binb, at["NORMAL"])
            if textured: uv = [(u, 1 - v) for u, v in accessor(j, binb, at["TEXCOORD_0"])]
            else: m = pr.get("material", 0); uv = [((m + .5) / len(mats), .5)] * len(pos)
            for p, q, t in zip(pos, nrm, uv):
                P.append(apply(chain, p)); nn = apply(chain, q, True); L = sum(c * c for c in nn) ** .5 or 1
                N.append(tuple(c / L for c in nn)); U.append(t)
            idx = accessor(j, binb, pr["indices"]) if "indices" in pr else list(range(len(pos)))
            I += [base + x for x in idx]
    miny = min(p[1] for p in P); P = [(x, y - miny, z) for x, y, z in P]  # модель стоїть на землі
    box = [round(min(p[k] for p in P), 4) for k in range(3)] + [round(max(p[k] for p in P), 4) for k in range(3)]
    qv = []
    for p in P:
        for k in range(3):
            span = box[k + 3] - box[k] or 1
            qv.append(max(-32767, min(32767, round((p[k] - box[k]) / span * 65534 - 32767))))
    b64 = lambda b: base64.b64encode(b).decode()
    i32 = len(P) > 65535
    A = {"tris": len(I) // 3, "verts": len(P), "box": box,
         "pos": b64(struct.pack("<%dh" % len(qv), *qv)),
         "nrm": b64(struct.pack("<%db" % (3 * len(N)), *[max(-127, min(127, round(c * 127))) for n in N for c in n])),
         "uv": b64(struct.pack("<%df" % (2 * len(U)), *[c for t in U for c in t])),
         "idx": b64(struct.pack("<%d%s" % (len(I), "I" if i32 else "H"), *I)), "i32": i32,
         "groups": [[0, len(I), 0]], "mats": [{"map": tname}]}
    # самоперевірка: декодування першої вершини як у iqaGeo() дає вихідну точку
    q0 = struct.unpack_from("<3h", base64.b64decode(A["pos"]))
    back = [box[k] + (q0[k] + 32767) / 65534 * (box[k + 3] - box[k]) for k in range(3)]
    assert all(abs(back[k] - P[0][k]) < 1e-3 * max(1, box[k + 3] - box[k]) for k in range(3)), (mid, back, P[0])
    return A


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    h = HTML.read_text(encoding="utf8")
    tag = "const IQA = /*IQA-BEGIN*/"; a = h.index(tag) + len(tag); b = h.index("/*IQA-END*/", a)
    IQA = json.loads(h[a:b].rstrip().rstrip(";"))
    for mid, (rel, recolor) in MODELS.items():
        A = convert(mid, rel, recolor, IQA["tex"]); IQA["m"][mid] = A
        bx = A["box"]; print(f"{mid}: {A['tris']} tris, {bx[3]-bx[0]:.2f}×{bx[4]-bx[1]:.2f}×{bx[5]-bx[2]:.2f} м, {A['mats'][0]['map']}")
    HTML.write_text(h[:a] + json.dumps(IQA, ensure_ascii=False, separators=(",", ":")) + h[b:], encoding="utf8", newline="")


if __name__ == "__main__":
    main()
