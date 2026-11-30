"""(v4 builder, 2026-11-20: same as build_packages_generic.py but resumes come from resume_v4.build_resume (Technical Projects section first, split skills). Generic builder, 2026-11-19: PKG=<module> SKIP=<ids>. Same layout as v3. Humanizer pass on letters and UPS/coach bullets. Built from the 2026-11-18 copy: resumes only, Magfootballco wording, 40 expected teams.) Build a tailored resume + cover letter (.docx) for each package in packages.py.
Resume layout = Gavin's base resume (Jake's Resume style, Times New Roman, one column, ATS-safe).
Tailoring = reorder coursework, bullets and sections by track; no new facts."""
import sys, os, re, json
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.opc.constants import RELATIONSHIP_TYPE as RT
sys.path.insert(0, os.path.dirname(__file__))
import importlib
P=[p for p in importlib.import_module(os.environ['PKG']).P if p['id'] not in os.environ.get('SKIP','').split(',')]

OUT = sys.argv[1]
FONT = "Times New Roman"
EMAIL, LI = "you@example.edu", "linkedin.com/in/your-name"

def new_doc(sz):
    d = Document(); s = d.sections[0]
    s.page_width, s.page_height = Inches(8.5), Inches(11)
    s.top_margin = s.bottom_margin = Inches(0.5)
    s.left_margin = s.right_margin = Inches(0.6)
    for name in ('Normal', 'List Bullet'):
        st = d.styles[name]; st.font.name, st.font.size = FONT, Pt(sz)
        rpr = st.element.get_or_add_rPr(); rf = rpr.find(qn('w:rFonts'))
        if rf is None: rf = OxmlElement('w:rFonts'); rpr.append(rf)
        for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'): rf.set(qn(a), FONT)
        pf = st.paragraph_format; pf.space_before, pf.space_after, pf.line_spacing = Pt(0), Pt(0), 1.0
    lb = d.styles['List Bullet'].paragraph_format
    lb.left_indent, lb.first_line_indent = Inches(0.42), Inches(-0.14)
    d.core_properties.author = "Gavin Lloyd Baker"
    return d

class R:
    def __init__(s, doc):
        s.d = doc; sec = doc.sections[0]
        s.IND = Inches(0.15); s.RIGHT = sec.page_width - sec.left_margin - sec.right_margin - s.IND
    def para(s, before=0, after=0, align=None, keep=False, indent=None):
        p = s.d.add_paragraph(); f = p.paragraph_format
        f.space_before, f.space_after, f.keep_with_next = Pt(before), Pt(after), keep
        if indent is not None: f.left_indent = indent
        if align is not None: p.alignment = align
        return p
    def add(s, p, t, bold=False, italic=False, size=None, sc=False):
        r = p.add_run(t); r.bold, r.italic = bold, italic
        if size: r.font.size = Pt(size)
        if sc: r.font.small_caps = True
        return r
    def link(s, p, t, url):
        rid = p.part.relate_to(url, RT.HYPERLINK, is_external=True)
        h = OxmlElement('w:hyperlink'); h.set(qn('r:id'), rid)
        r = OxmlElement('w:r'); rpr = OxmlElement('w:rPr'); u = OxmlElement('w:u'); u.set(qn('w:val'), 'single')
        rpr.append(u); r.append(rpr); tt = OxmlElement('w:t'); tt.text = t; r.append(tt); h.append(r); p._p.append(h)
    def header(s):
        p = s.para(0, 2, WD_ALIGN_PARAGRAPH.CENTER); s.add(p, "Gavin Lloyd Baker", bold=True, size=24)
        p = s.para(0, 2, WD_ALIGN_PARAGRAPH.CENTER)
        s.add(p, "(555) 555-0100 | "); s.link(p, EMAIL, "mailto:" + EMAIL); s.add(p, " | ")
        s.link(p, LI, "https://www.linkedin.com/in/your-name"); s.add(p, " | Atherton, CA")
    def section(s, t):
        p = s.para(6, 3, keep=True); s.add(p, t, size=12.5, sc=True)
        pPr = p._p.get_or_add_pPr(); bdr = OxmlElement('w:pBdr'); b = OxmlElement('w:bottom')
        for k, v in (('w:val', 'single'), ('w:sz', '6'), ('w:space', '1'), ('w:color', '000000')): b.set(qn(k), v)
        bdr.append(b); pPr.append(bdr)
    def two(s, l, r, bold=False, italic=False, before=0, size=None):
        p = s.para(before, 0, keep=True, indent=s.IND)
        p.paragraph_format.tab_stops.add_tab_stop(s.RIGHT, WD_TAB_ALIGNMENT.RIGHT)
        s.add(p, l, bold=bold, italic=italic, size=size)
        if r: s.add(p, "\t" + r, italic=italic, size=size)
    def entry(s, a, b, c, d):
        s.two(a, b, bold=True, before=3, size=11); s.two(c, d, italic=True)
    def bullet(s, *parts):
        p = s.d.add_paragraph(style='List Bullet')
        for x in parts:
            if isinstance(x, tuple): s.add(p, x[0], bold=True)
            else: s.add(p, x)
    def skill(s, a, b):
        p = s.para(0, 0, indent=s.IND); s.add(p, a, bold=True); s.add(p, b)

from resume_v4 import build_resume
def resume(pkg, path): build_resume(pkg['track'], pkg['company'], path)

def letter(pkg, path):
    d = new_doc(11); r = R(d); r.header()
    p = r.para(14, 10); r.add(p, os.environ.get("LETTER_DATE", "November 20, 2026"))
    p = r.para(0, 0); r.add(p, pkg["company"])
    p = r.para(0, 10); r.add(p, "Re: " + pkg["role"])
    p = r.para(0, 8); r.add(p, pkg["greeting"])
    for t in pkg["letter"]:
        p = r.para(0, 8); p.paragraph_format.line_spacing = 1.08; r.add(p, t)
    p = r.para(4, 0); r.add(p, "Sincerely,")
    p = r.para(14, 0); r.add(p, "Gavin Lloyd Baker")
    d.core_properties.title = f"Gavin Lloyd Baker Cover Letter - {pkg['company']}"
    d.save(path)

def clean(s):
    s = re.sub(r"[\\/:*?\"<>|]", "-", s); return re.sub(r"\s+", " ", s).strip()

index = []
for pkg in P:
    short = clean(pkg["role"])[:70].rstrip(" -")
    folder = os.path.join(OUT, clean(f"{pkg['company']} - {short}"))
    os.makedirs(folder, exist_ok=True)
    co = clean(pkg["company"]).replace(" ", "_")
    rp = os.path.join(folder, f"Gavin_Baker_Resume_{co}.docx")
    lp = os.path.join(folder, f"Gavin_Baker_Cover_Letter_{co}.docx")
    resume(pkg, rp); letter(pkg, lp)
    index.append(dict(id=pkg["id"], company=pkg["company"], role=pkg["role"], track=pkg["track"], folder=folder, resume=rp, letter=lp,
                      brackets=sum(t.count("[") for t in pkg["letter"])))
json.dump(index, open(os.environ["IDX"], "w"), indent=1)
print(len(index), "packages built")
