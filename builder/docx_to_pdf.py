"""Turn the package .docx files (built by the build_*.py scripts) into PDFs that look the same.
No Word needed. Uses the standard PDF Times fonts. Handles what those builders use: Times New Roman, bold/italic/small caps/size runs,
hyperlinks, right tab stops, bullets (List Bullet), bottom borders, spacing and indents.
Usage: python docx_to_pdf.py file1.docx [file2.docx ...]   -> writes file.pdf next to each file."""
import sys, os
from docx import Document
from docx.shared import Emu
from docx.oxml.ns import qn
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# Standard PDF Times fonts (same look as Times New Roman, nothing embedded, so files stay small).
PT = lambda emu: Emu(emu).pt if emu is not None else 0.0
def font(b, i): return "Times-BoldItalic" if b and i else "Times-Bold" if b else "Times-Italic" if i else "Times-Roman"

def style_chain(style, attr):
    s = style
    while s is not None:
        v = getattr(s.paragraph_format, attr)
        if v is not None: return v
        s = s.base_style
    return None

def style_size(style, default):
    s = style
    while s is not None:
        if s.font.size is not None: return s.font.size.pt
        s = s.base_style
    return default

def runs_of(p):
    """Yield (text, bold, italic, size, smallcaps, url) for runs, including inside hyperlinks."""
    for child in p._p:
        url = None; rs = []
        if child.tag == qn("w:r"): rs = [child]
        elif child.tag == qn("w:hyperlink"):
            rid = child.get(qn("r:id")); url = p.part.rels[rid].target_ref if rid in p.part.rels else None
            rs = child.findall(qn("w:r"))
        for r in rs:
            rpr = r.find(qn("w:rPr"))
            def on(tag):
                if rpr is None: return False
                e = rpr.find(qn(tag))
                return e is not None and e.get(qn("w:val")) not in ("0", "false")
            sz = None
            if rpr is not None and rpr.find(qn("w:sz")) is not None: sz = int(rpr.find(qn("w:sz")).get(qn("w:val"))) / 2
            txt = ""
            for e in r:
                if e.tag == qn("w:t"): txt += e.text or ""
                elif e.tag == qn("w:tab"): txt += "\t"
                elif e.tag in (qn("w:br"), qn("w:cr")): txt += "\n"
            if txt: yield (txt, on("w:b"), on("w:i"), sz, on("w:smallCaps"), url)

def has_bottom_border(p):
    ppr = p._p.pPr
    return ppr is not None and ppr.find(qn("w:pBdr")) is not None and ppr.find(qn("w:pBdr")).find(qn("w:bottom")) is not None

def convert(src, dst):
    d = Document(src); sec = d.sections[0]
    W, H = PT(sec.page_width), PT(sec.page_height)
    L, R, T, B = PT(sec.left_margin), PT(sec.right_margin), PT(sec.top_margin), PT(sec.bottom_margin)
    c = canvas.Canvas(dst, pagesize=(W, H))
    c.setTitle(d.core_properties.title or os.path.basename(dst)); c.setAuthor(d.core_properties.author or "")
    y = H - T; base = style_size(d.styles["Normal"], 11)
    def newpage():
        nonlocal y; c.showPage(); y = H - T
    for p in d.paragraphs:
        pf = p.paragraph_format; st = p.style
        bullet = st.name == "List Bullet"
        ind = pf.left_indent if pf.left_indent is not None else style_chain(st, "left_indent")
        fli = pf.first_line_indent if pf.first_line_indent is not None else style_chain(st, "first_line_indent")
        ind = ind.pt if ind is not None else 0.0; fli = fli.pt if fli is not None else 0.0
        sb = pf.space_before.pt if pf.space_before is not None else 0.0
        sa = pf.space_after.pt if pf.space_after is not None else 0.0
        ls = pf.line_spacing if isinstance(pf.line_spacing, float) else 1.0
        dsz = style_size(st, base)
        align = pf.alignment
        tabs = [PT(t.position) for t in pf.tab_stops]
        # tokens: (word, fontname, size, url) with spaces as separate tokens
        toks = []
        for txt, b, i, sz, sc, url in runs_of(p):
            size = sz or dsz; fn = font(b, i)
            parts = []
            buf = ""
            for ch in txt:
                if ch in " \t\n":
                    if buf: parts.append(buf); buf = ""
                    parts.append(ch)
                else: buf += ch
            if buf: parts.append(buf)
            for w in parts:
                if sc and w not in (" ", "\t", "\n"):
                    # small caps: split into case runs
                    seg = ""; low = None
                    for ch in w:
                        l = ch.islower()
                        if low is not None and l != low: toks.append((seg.upper(), fn, size * (0.8 if low else 1), url)); seg = ""
                        seg += ch; low = l
                    toks.append((seg.upper(), fn, size * (0.8 if low else 1), url)); toks[-1] = toks[-1] + ("nosp",)
                else: toks.append((w, fn, size, url))
        maxsz = max([t[2] for t in toks] + [dsz])
        lh = maxsz * 1.15 * ls
        y -= sb
        if not toks:
            y -= dsz * 1.15 * ls + sa; continue
        left = L + ind; right = W - R
        # tab paragraph: left part, right part aligned to tab stop
        if "\t" in [t[0] for t in toks] and tabs:
            k = [t[0] for t in toks].index("\t"); lt, rt = toks[:k], toks[k + 1:]
            if y - lh < B: newpage()
            base_y = y - maxsz
            x = left
            for w, fn, sz, url, *_ in lt:
                c.setFont(fn, sz); c.drawString(x, base_y, w); x += pdfmetrics.stringWidth(w, fn, sz)
            wr = sum(pdfmetrics.stringWidth(t[0], t[1], t[2]) for t in rt)
            x = min(L + tabs[-1], right) - wr
            for w, fn, sz, url, *_ in rt:
                c.setFont(fn, sz); c.drawString(x, base_y, w); x += pdfmetrics.stringWidth(w, fn, sz)
            y -= lh
        else:
            # wrap into lines
            lines = []; cur = []; curw = 0.0
            first_x = left + (fli if not bullet else 0)
            avail0 = right - first_x; avail = right - left
            for t in toks:
                if t[0] == "\n":
                    lines.append(cur); cur = []; curw = 0.0; continue
                w = pdfmetrics.stringWidth(t[0], t[1], t[2])
                lim = avail0 if not lines else avail
                if t[0] != " " and curw + w > lim and cur:
                    while cur and cur[-1][0] == " ": curw -= pdfmetrics.stringWidth(" ", cur[-1][1], cur[-1][2]); cur.pop()
                    lines.append(cur); cur = []; curw = 0.0
                if t[0] == " " and not cur: continue
                cur.append(t); curw += w
            if cur: lines.append(cur)
            for li, line in enumerate(lines):
                if y - lh < B: newpage()
                base_y = y - maxsz
                x0 = first_x if li == 0 else left
                lw = sum(pdfmetrics.stringWidth(t[0], t[1], t[2]) for t in line)
                if align is not None and int(align) == 1: x0 = L + (W - L - R - lw) / 2
                if bullet and li == 0:
                    c.setFont("Times-Roman", dsz); c.drawString(left + fli, base_y, "•")
                x = x0
                for t in line:
                    w, fn, sz, url = t[:4]
                    c.setFont(fn, sz); c.drawString(x, base_y, w); ww = pdfmetrics.stringWidth(w, fn, sz)
                    if url and w.strip():
                        c.setLineWidth(0.5); c.line(x, base_y - 1.2, x + ww + (0 if True else 0), base_y - 1.2)
                        c.linkURL(url, (x, base_y - 2, x + ww, base_y + sz), relative=0)
                    x += ww
                y -= lh
        if has_bottom_border(p):
            c.setLineWidth(0.6); c.line(L, y - 1.0, W - R, y - 1.0); y -= 1.5
        y -= sa
    c.save()

if __name__ == "__main__":
    for f in sys.argv[1:]:
        out = os.path.splitext(f)[0] + ".pdf"; convert(f, out); print("ok", out)
