"""Resume v4 (2026-11-20), Gavin's requested changes:
1) new Technical Projects section (AI internship research system: Claude, Claude Code, AI agents, 200+ role dashboard);
2) Technical Projects placed above Experience; 3) stronger Magfootballco bullets; 4) skills split into Programming,
Analytics and AI Tools; 5) stronger, professional UPS bullets. Facts unchanged; nothing invented.
Use: from resume_v4 import build_resume; build_resume(track, company, path)."""
import os
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.opc.constants import RELATIONSHIP_TYPE as RT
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

MENLO_CW = {
 "pm": "Artificial Intelligence, Business Analytics, Data Visualization, Database Management, Statistics",
 "analytics": "Business Analytics, Statistics, Database Management, Data Visualization, Artificial Intelligence",
 "ops": "Business Analytics, Data Visualization, Statistics, Database Management, Artificial Intelligence"}
FP_CW = {
 "pm": "Business Strategy, Marketing, Organizational Leadership, Financial Management, Accounting, Business Law",
 "analytics": "Financial Management, Accounting, Business Strategy, Marketing, Organizational Leadership, Business Law",
 "ops": "Business Strategy, Organizational Leadership, Financial Management, Accounting, Marketing, Business Law"}
MAG = {
 "found": "Founded Magfootballco, a soccer organization on Guam that hosts island-wide tournaments, secures sponsorships and helps young student athletes get seen",
 "spons": "Secured 4 sponsors by pitching local businesses to fund prize money and event costs",
 "manage": "Manage the budget, registration, scheduling and field logistics for 40 expected teams across youth and men's tournaments",
 "site": "Launched magfootballco.com for event information, rules and team registration"}
MAG_ORDER = {"pm": ["found", "site", "spons", "manage"], "analytics": ["found", "manage", "spons", "site"], "ops": ["found", "manage", "spons", "site"]}


PROJECT = [
 "Built an AI-assisted internship research system with Claude and Claude Code, directing AI agents to find postings, confirm they are open and record each role's requirements",
 "Created a live dashboard that tracks 200+ Summer 2027 internship roles with fit scores, deadlines, application status and Menlo alumni contacts",
 "Developed AI-assisted workflows to research internship opportunities and generate tailored resumes and cover letters based on verified job requirements",
]
MAG4 = {
 "found": "Founded Magfootballco, a soccer organization on Guam that hosts island-wide tournaments, secures sponsorships and helps young student athletes get seen",
 "spons": "Secured 4 local business sponsors through direct pitches, funding prize money and event costs",
 "site": "Launched magfootballco.com, the organization's website for event information, rules and online team registration",
 "manage": "Lead budgeting, registration, scheduling and field logistics for 40 expected teams across youth and men's tournaments",
}
ORDER4 = {"pm": ["found", "site", "spons", "manage"], "analytics": ["found", "manage", "spons", "site"], "ops": ["found", "manage", "spons", "site"]}
UPS4 = ["Processed and sorted daily package volume and coordinated delivery handoffs to keep shipments on schedule",
        "Served customers at the front desk, answering shipping questions and completing time-sensitive requests accurately"]

def build_resume(track, company, path):
    t = track if track in ("pm", "analytics", "ops") else "analytics"
    d = new_doc(10.5); r = R(d); r.header()
    r.section("Education")
    r.entry("Menlo College", "Atherton, CA", "AI and Analytics; GPA 3.8", "Aug. 2026 – Dec. 2027 (expected)")
    r.bullet(("Coursework: ",), MENLO_CW[t]); r.bullet(("Activities: ",), "Accounting Club; Division II Men's Soccer")
    r.entry("Franklin Pierce University", "Rindge, NH", "Accelerated Business Management Program (3+1); GPA 3.7", "Aug. 2024 – May 2026")
    r.bullet(("Honors: ",), "Dean's List and Honor Roll; Division II Men's Soccer National Champions (2024–2026)")
    r.bullet(("Coursework: ",), FP_CW[t])
    r.section("Technical Skills")
    r.skill("Programming: ", "SQL, Python")
    r.skill("Analytics: ", "Tableau, Power BI, Microsoft Excel; business analytics, statistics, data visualization, database management")
    r.skill("AI Tools: ", "Claude, Claude Code, AI agents")
    r.skill("Business: ", {"pm": "Product research, event launch, sponsor outreach, budgeting, scheduling",
                           "analytics": "Budgeting, financial management, reporting, sponsor outreach, scheduling",
                           "ops": "Logistics, scheduling, budgeting, sponsor outreach, customer service"}[t])
    r.skill("Certifications: ", "FAA Private Pilot License (2026); Instrument Rating Training Program, AIRE Services LLC")
    r.section("Technical Projects")
    r.entry("AI Internship Research System", "Nov. 2026 – Present", "Personal project: Claude, Claude Code, AI agents", "")
    for b in PROJECT: r.bullet(b)
    r.section("Experience")
    r.entry("Founder and Organizer", "Nov. 2026 – Present", "Magfootballco", "Guam")
    for k in ORDER4[t]: r.bullet(MAG4[k])
    r.entry("Mail Processor and Front Desk Clerk", "Dec. 2025 – Aug. 2026", "UPS", "Guam")
    for b in (UPS4[::-1] if t == "pm" else UPS4): r.bullet(b)
    r.entry("Youth Soccer Coach", "", "Sidekick Soccer Club", "Guam")
    r.bullet("Coached and coordinated a U6 team, teaching basic skills, teamwork and sportsmanship")
    r.section("Leadership and Athletics")
    r.entry("Player and U17 Team Captain", "2019 – Present", "Guam National Soccer Team", "Guam")
    r.bullet("Captained the U17 men's team and played at the U20, U23 and senior men's levels; competed in Vietnam, Indonesia, Singapore and the Philippines")
    d.core_properties.title = f"Gavin Lloyd Baker Resume - {company}"
    d.save(path)
