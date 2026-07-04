"""
AutoResume — Flask Backend (app.py)
=====================================
Handles:
  POST /download/pdf   → returns a PDF of the resume
  POST /download/docx  → returns a DOCX of the resume

Requirements:
  pip install flask fpdf2 python-docx

Run:
  python app.py
Then open: http://localhost:5000
"""

from flask import Flask, request, jsonify, send_file, render_template_string
from fpdf import FPDF
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
import io
import os

app = Flask(__name__, static_folder='', static_url_path='')

# ─────────────────────────────────────────────
#  Serve the HTML frontend
# ─────────────────────────────────────────────
@app.route("/")
def index():
    html_path = os.path.join(os.path.dirname(__file__), "autoresume.html")
    if os.path.exists(html_path):
        with open(html_path, "r", encoding="utf-8") as f:
            return f.read()
    return "<h2>Place autoresume.html in the same folder as app.py</h2>", 404


# ─────────────────────────────────────────────
#  Serve static files (CSS, JS)
# ─────────────────────────────────────────────
@app.route("/css/<path:filename>")
def serve_css(filename):
    css_path = os.path.join(os.path.dirname(__file__), "css", filename)
    if os.path.exists(css_path):
        with open(css_path, "r", encoding="utf-8") as f:
            return f.read(), 200, {"Content-Type": "text/css"}
    return "Not Found", 404


@app.route("/js/<path:filename>")
def serve_js(filename):
    js_path = os.path.join(os.path.dirname(__file__), "js", filename)
    if os.path.exists(js_path):
        with open(js_path, "r", encoding="utf-8") as f:
            return f.read(), 200, {"Content-Type": "application/javascript"}
    return "Not Found", 404


# ─────────────────────────────────────────────
#  Helper: Parse JSON body
# ─────────────────────────────────────────────
def get_data():
    return request.get_json(force=True) or {}


# ─────────────────────────────────────────────
#  PDF GENERATOR  (uses fpdf2)
# ─────────────────────────────────────────────
class ResumePDF(FPDF):
    PRIMARY = (30, 64, 175)   # blue-700
    DARK    = (15, 23, 42)    # slate-900
    GRAY    = (71, 85, 105)   # slate-600
    LIGHT   = (241, 245, 249) # slate-100
    LINE_C  = (203, 213, 225) # slate-300

    def section_title(self, title):
        self.set_fill_color(*self.LIGHT)
        self.set_draw_color(*self.LINE_C)
        self.set_text_color(*self.PRIMARY)
        self.set_font("Helvetica", "B", 9)
        self.set_fill_color(*self.LIGHT)
        self.cell(0, 7, title.upper(), ln=True, fill=True)
        self.ln(1)

    def divider(self):
        self.set_draw_color(*self.LINE_C)
        self.line(self.get_x(), self.get_y(), self.get_x() + 190, self.get_y())
        self.ln(3)


def build_pdf(d: dict) -> bytes:
    pdf = ResumePDF(orientation="P", unit="mm", format="A4")
    pdf.set_margins(15, 15, 15)
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    # ── Header ──────────────────────────────────
    pdf.set_fill_color(*ResumePDF.PRIMARY)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 20)
    pdf.cell(0, 10, d.get("name", "Your Name"), ln=True, fill=False)

    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(*ResumePDF.GRAY)
    pdf.cell(0, 6, d.get("title", ""), ln=True)

    # Contact row
    pdf.set_font("Helvetica", "", 8.5)
    pdf.set_text_color(*ResumePDF.GRAY)
    contact_parts = []
    for key in ("email", "phone", "address", "linkedin"):
        v = d.get(key, "").strip()
        if v:
            contact_parts.append(v)
    pdf.cell(0, 6, "  |  ".join(contact_parts), ln=True)
    pdf.ln(3)
    pdf.divider()

    # ── Summary ─────────────────────────────────
    summary = d.get("summary", "").strip()
    if summary:
        pdf.section_title("Professional Summary")
        pdf.set_font("Helvetica", "", 9.5)
        pdf.set_text_color(*ResumePDF.DARK)
        pdf.multi_cell(0, 5.5, summary)
        pdf.ln(3)
        pdf.divider()

    # ── Education ───────────────────────────────
    degree = d.get("degree", "").strip()
    inst   = d.get("institution", "").strip()
    year   = d.get("year", "").strip()
    cgpa   = d.get("cgpa", "").strip()
    if degree or inst:
        pdf.section_title("Education")
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(*ResumePDF.DARK)
        pdf.cell(0, 6, degree, ln=True)
        pdf.set_font("Helvetica", "", 9.5)
        pdf.set_text_color(*ResumePDF.GRAY)
        line = inst
        if year:  line += f"  |  {year}"
        if cgpa:  line += f"  |  CGPA: {cgpa}"
        pdf.cell(0, 5.5, line, ln=True)
        # Certifications
        for key in ("cert1", "cert2", "cert3"):
            c = d.get(key, "").strip()
            if c:
                pdf.set_font("Helvetica", "", 9)
                pdf.cell(5);  pdf.cell(0, 5, f"• {c}", ln=True)
        pdf.ln(2)
        pdf.divider()

    # ── Skills ──────────────────────────────────
    skill_fields = {
        "Programming Languages": "proglangs",
        "Frameworks & Libraries": "frameworks",
        "Databases":             "databases",
        "Tools & Platforms":     "tools",
        "Soft Skills":           "softskills",
        "Languages":             "langs",
    }
    has_skills = any(d.get(v, "").strip() for v in skill_fields.values())
    if has_skills:
        pdf.section_title("Skills")
        pdf.set_font("Helvetica", "", 9.5)
        for label, key in skill_fields.items():
            val = d.get(key, "").strip()
            if val:
                pdf.set_text_color(*ResumePDF.PRIMARY)
                pdf.set_font("Helvetica", "B", 9.5)
                pdf.cell(52, 5.5, f"{label}:", ln=False)
                pdf.set_text_color(*ResumePDF.DARK)
                pdf.set_font("Helvetica", "", 9.5)
                pdf.cell(0, 5.5, val, ln=True)
        pdf.ln(2)
        pdf.divider()

    # ── Experience ──────────────────────────────
    jobs = [
        ("job1title","job1company","job1start","job1end","job1desc"),
        ("job2title","job2company","job2start","job2end","job2desc"),
    ]
    has_jobs = any(d.get(j[0],"").strip() for j in jobs)
    if has_jobs:
        pdf.section_title("Work Experience")
        for (t, c, s, e, desc) in jobs:
            title   = d.get(t, "").strip()
            company = d.get(c, "").strip()
            start   = d.get(s, "").strip()
            end     = d.get(e, "").strip()
            desc_v  = d.get(desc, "").strip()
            if not title:
                continue
            pdf.set_font("Helvetica", "B", 10)
            pdf.set_text_color(*ResumePDF.DARK)
            pdf.cell(0, 6, title, ln=True)
            pdf.set_font("Helvetica", "", 9.5)
            pdf.set_text_color(*ResumePDF.GRAY)
            date_str = f"{start} – {end}" if start or end else ""
            pdf.cell(0, 5, f"{company}  {date_str}".strip(), ln=True)
            if desc_v:
                pdf.set_text_color(*ResumePDF.DARK)
                pdf.set_font("Helvetica", "", 9)
                for line in desc_v.split("\n"):
                    pdf.multi_cell(0, 5, line.strip())
            pdf.ln(2)
        pdf.divider()

    # ── Projects ────────────────────────────────
    projects = [
        ("proj1name","proj1tech","proj1year","proj1desc"),
        ("proj2name","proj2tech","proj2year","proj2desc"),
    ]
    has_proj = any(d.get(p[0],"").strip() for p in projects)
    if has_proj:
        pdf.section_title("Projects")
        for (n, tech, yr, desc) in projects:
            name = d.get(n, "").strip()
            if not name:
                continue
            pdf.set_font("Helvetica", "B", 10)
            pdf.set_text_color(*ResumePDF.DARK)
            tech_v = d.get(tech, "").strip()
            year_v = d.get(yr, "").strip()
            pdf.cell(0, 6, name, ln=True)
            pdf.set_font("Helvetica", "", 9)
            pdf.set_text_color(*ResumePDF.GRAY)
            meta = "  |  ".join(filter(None, [tech_v, year_v]))
            if meta:
                pdf.cell(0, 5, meta, ln=True)
            desc_v = d.get(desc, "").strip()
            if desc_v:
                pdf.set_text_color(*ResumePDF.DARK)
                pdf.multi_cell(0, 5, desc_v)
            pdf.ln(2)

    buf = io.BytesIO()
    pdf.output(buf)
    buf.seek(0)
    return buf.read()


# ─────────────────────────────────────────────
#  DOCX GENERATOR  (uses python-docx)
# ─────────────────────────────────────────────
def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

BLUE = RGBColor(30, 64, 175)
DARK = RGBColor(15, 23, 42)
GRAY = RGBColor(71, 85, 105)


def add_heading(doc, text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after  = Pt(2)
    run = p.add_run(text.upper())
    run.font.size  = Pt(9)
    run.font.bold  = True
    run.font.color.rgb = BLUE
    return p


def add_body(doc, text, bold=False, color=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(1)
    run = p.add_run(text)
    run.font.size  = Pt(10)
    run.font.bold  = bold
    run.font.color.rgb = color or DARK
    return p


def build_docx(d: dict) -> bytes:
    doc = Document()

    # Page margins
    for section in doc.sections:
        section.top_margin    = Cm(1.5)
        section.bottom_margin = Cm(1.5)
        section.left_margin   = Cm(2)
        section.right_margin  = Cm(2)

    # ── Header ──────────────────────────────────
    name_p = doc.add_paragraph()
    name_run = name_p.add_run(d.get("name", "Your Name"))
    name_run.font.size  = Pt(22)
    name_run.font.bold  = True
    name_run.font.color.rgb = DARK

    if d.get("title"):
        t = doc.add_paragraph()
        tr = t.add_run(d["title"])
        tr.font.size = Pt(12)
        tr.font.color.rgb = GRAY

    contact_parts = [d.get(k,"").strip() for k in ("email","phone","address","linkedin") if d.get(k,"").strip()]
    if contact_parts:
        cp = doc.add_paragraph()
        cr = cp.add_run("  |  ".join(contact_parts))
        cr.font.size = Pt(9)
        cr.font.color.rgb = GRAY

    doc.add_paragraph()

    # ── Summary ─────────────────────────────────
    if d.get("summary", "").strip():
        add_heading(doc, "Professional Summary")
        add_body(doc, d["summary"].strip())
        doc.add_paragraph()

    # ── Education ───────────────────────────────
    degree = d.get("degree","").strip()
    if degree or d.get("institution","").strip():
        add_heading(doc, "Education")
        add_body(doc, degree, bold=True)
        meta = d.get("institution","")
        if d.get("year"):    meta += f"  |  {d['year']}"
        if d.get("cgpa"):    meta += f"  |  CGPA: {d['cgpa']}"
        if meta.strip():
            add_body(doc, meta.strip(), color=GRAY)
        for key in ("cert1","cert2","cert3"):
            c = d.get(key,"").strip()
            if c:
                add_body(doc, f"• {c}")
        doc.add_paragraph()

    # ── Skills ──────────────────────────────────
    skill_fields = {
        "Programming Languages": "proglangs",
        "Frameworks & Libraries": "frameworks",
        "Databases":             "databases",
        "Tools & Platforms":     "tools",
        "Soft Skills":           "softskills",
        "Languages":             "langs",
    }
    if any(d.get(v,"").strip() for v in skill_fields.values()):
        add_heading(doc, "Skills")
        for label, key in skill_fields.items():
            val = d.get(key,"").strip()
            if val:
                p = doc.add_paragraph()
                p.paragraph_format.space_after = Pt(1)
                r1 = p.add_run(f"{label}: ")
                r1.font.bold = True
                r1.font.size = Pt(10)
                r1.font.color.rgb = BLUE
                r2 = p.add_run(val)
                r2.font.size = Pt(10)
                r2.font.color.rgb = DARK
        doc.add_paragraph()

    # ── Experience ──────────────────────────────
    jobs = [
        ("job1title","job1company","job1start","job1end","job1desc"),
        ("job2title","job2company","job2start","job2end","job2desc"),
    ]
    if any(d.get(j[0],"").strip() for j in jobs):
        add_heading(doc, "Work Experience")
        for (t, c, s, e, desc) in jobs:
            title = d.get(t,"").strip()
            if not title: continue
            add_body(doc, title, bold=True)
            company = d.get(c,"")
            dates   = f"{d.get(s,'')} – {d.get(e,'')}" if d.get(s) or d.get(e) else ""
            add_body(doc, f"{company}  {dates}".strip(), color=GRAY)
            desc_v = d.get(desc,"").strip()
            if desc_v:
                for line in desc_v.split("\n"):
                    if line.strip():
                        add_body(doc, line.strip())
            doc.add_paragraph()

    # ── Projects ────────────────────────────────
    projects = [
        ("proj1name","proj1tech","proj1year","proj1desc"),
        ("proj2name","proj2tech","proj2year","proj2desc"),
    ]
    if any(d.get(p[0],"").strip() for p in projects):
        add_heading(doc, "Projects")
        for (n, tech, yr, desc) in projects:
            name = d.get(n,"").strip()
            if not name: continue
            add_body(doc, name, bold=True)
            meta = "  |  ".join(filter(None, [d.get(tech,"").strip(), d.get(yr,"").strip()]))
            if meta:
                add_body(doc, meta, color=GRAY)
            desc_v = d.get(desc,"").strip()
            if desc_v:
                add_body(doc, desc_v)
            doc.add_paragraph()

    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf.read()


# ─────────────────────────────────────────────
#  ROUTES
# ─────────────────────────────────────────────
@app.route("/download/pdf", methods=["POST"])
def download_pdf():
    data = get_data()
    pdf_bytes = build_pdf(data)
    name = data.get("name", "Resume").replace(" ", "_")
    return send_file(
        io.BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"{name}_Resume.pdf"
    )


@app.route("/download/docx", methods=["POST"])
def download_docx():
    data = get_data()
    docx_bytes = build_docx(data)
    name = data.get("name", "Resume").replace(" ", "_")
    return send_file(
        io.BytesIO(docx_bytes),
        mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        as_attachment=True,
        download_name=f"{name}_Resume.docx"
    )


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────
if __name__ == "__main__":
    print("✅ AutoResume backend running at http://localhost:5000")
    app.run(debug=True, port=5000)
