# ІнфоКвест: простий Markdown -> HTML для друку в PDF через Chrome (заголовки, списки, таблиці, жирний, код, лінії).
# Запуск: python3 tools/md2pdf.py docs/plan-mira.md out.html "Заголовок"
import sys, re, html

src, out, title = sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "ІнфоКвест"
sub = sys.argv[4] if len(sys.argv) > 4 else "ІнфоКвест · мир, модели, новые 3D-игры · 17.11.2026"
lines = open(src, encoding="utf-8").read().split("\n")


def inl(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", t)
    t = re.sub(r"(\d) (\d{3})", "\\1\u00a0\\2", t)
    return t


body, i, para = [], 0, []


def flush():
    if para:
        body.append("<p>" + inl(" ".join(para)) + "</p>")
        para.clear()


while i < len(lines):
    ln = lines[i]
    s = ln.strip()
    if not s:
        flush(); i += 1; continue
    m = re.match(r"^(#{1,4})\s+(.*)", s)
    if m:
        flush(); n = len(m.group(1)); body.append(f"<h{n}>{inl(m.group(2))}</h{n}>"); i += 1; continue
    if s == "---":
        flush(); body.append("<hr>"); i += 1; continue
    if s.startswith("|"):
        flush(); rows = []
        while i < len(lines) and lines[i].strip().startswith("|"):
            rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")]); i += 1
        hdr, rest = rows[0], [r for r in rows[1:] if not all(re.fullmatch(r":?-+:?", c) for c in r)]
        body.append("<table><thead><tr>" + "".join(f"<th>{inl(c)}</th>" for c in hdr) + "</tr></thead><tbody>"
                    + "".join("<tr>" + "".join(f"<td>{inl(c)}</td>" for c in r) + "</tr>" for r in rest) + "</tbody></table>")
        continue
    if s.startswith("```"):
        flush(); i += 1; code = []
        while i < len(lines) and not lines[i].strip().startswith("```"):
            code.append(lines[i]); i += 1
        i += 1; ind = min((len(c) - len(c.lstrip()) for c in code if c.strip()), default=0)
        body.append("<pre>" + html.escape("\n".join(c[ind:] for c in code)) + "</pre>"); continue
    if re.match(r"^(\s*)([-*]|\d+\.)\s+", ln):
        flush(); stack = []
        LI = r"^(\s*)([-*]|\d+\.)\s+(.*)"
        while i < len(lines):
            cur = lines[i]; mm = re.match(LI, cur)
            if not mm:
                st = cur.strip()
                if st and cur.startswith(" ") and stack:          # продовження пункту або вкладений код
                    if st.startswith("```"):
                        i += 1; code = []
                        while i < len(lines) and not lines[i].strip().startswith("```"):
                            code.append(lines[i]); i += 1
                        i += 1; ind = min((len(c) - len(c.lstrip()) for c in code if c.strip()), default=0)
                        body.append("<pre>" + html.escape("\n".join(c[ind:] for c in code)) + "</pre>")
                    else:
                        body.append("<br>" + inl(st)); i += 1
                    continue
                if not st and i + 1 < len(lines) and re.match(LI, lines[i + 1]):
                    i += 1; continue
                break
            ind = len(mm.group(1)); tag = "ol" if mm.group(2)[0].isdigit() else "ul"
            while stack and stack[-1][0] > ind:
                body.append(f"</li></{stack.pop()[1]}>")
            if not stack or stack[-1][0] < ind:
                start = f' start="{mm.group(2)[:-1]}"' if tag == "ol" else ""
                body.append(f"<{tag}{start}><li>"); stack.append((ind, tag))
            else:
                body.append("</li><li>")
            body.append(inl(re.sub(r"^\[ \] ", "☐ ", mm.group(3)))); i += 1
        while stack:
            body.append(f"</li></{stack.pop()[1]}>")
        continue
    para.append(s); i += 1
flush()

CSS = """
@page { size: A4; margin: 16mm 14mm 18mm; }
body { font-family: -apple-system, "Helvetica Neue", Arial, sans-serif; color: #1f2430; font-size: 10.5pt; line-height: 1.45; }
.cover { background: linear-gradient(135deg,#4DABF7,#9775FA 55%,#F783AC); color: #fff; border-radius: 14px; padding: 22px 26px; margin-bottom: 18px; }
.cover h1 { margin: 0 0 6px; font-size: 24pt; color: #fff; border: 0; }
.cover p { margin: 0; opacity: .92; }
h1 { font-size: 18pt; color: #3B1E8E; }
h2 { font-size: 14pt; color: #fff; background: #5F3DC4; padding: 6px 12px; border-radius: 8px; margin: 18px 0 8px; break-after: avoid; }
h3 { font-size: 11.5pt; color: #5F3DC4; margin: 14px 0 6px; break-after: avoid; }
hr { border: 0; height: 0; margin: 4px 0; }
table { width: 100%; border-collapse: collapse; margin: 6px 0 10px; font-size: 9.3pt; }
thead { display: table-header-group; }
th { background: #EDE7FF; color: #3B1E8E; text-align: left; padding: 5px 7px; border: 1px solid #D3C8F5; }
td { padding: 5px 7px; border: 1px solid #E3DDF5; vertical-align: top; }
tr { break-inside: avoid; }
tbody tr:nth-child(even) td { background: #FAF8FF; }
code { font-family: Menlo, monospace; font-size: 8.8pt; background: #F1EEFA; padding: 0 3px; border-radius: 3px; }
ul, ol { margin: 4px 0 8px; padding-left: 20px; }
li { margin: 2px 0; }
p { margin: 5px 0 7px; }
pre { font-family: Menlo, monospace; font-size: 7.6pt; background: #F6F4FC; border: 1px solid #E3DDF5; border-radius: 6px; padding: 7px 9px; white-space: pre-wrap; break-inside: avoid; }
"""
first_h1 = next((k for k, b in enumerate(body) if b.startswith("<h1>")), None)
if first_h1 is not None:
    body[first_h1] = f'<div class="cover"><h1>{inl(title)}</h1><p>{html.escape(sub)}</p></div>'
open(out, "w", encoding="utf-8").write(f'<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>{html.escape(title)}</title><style>{CSS}</style></head><body>{"".join(body)}</body></html>')
print("ok", out)
