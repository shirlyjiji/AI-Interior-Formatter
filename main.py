from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping
from PyPDF2 import PdfReader
from autogen import AssistantAgent
import pypandoc
import os
import time
import re
import traceback

# --- FastAPI setup ---
app = FastAPI(title="AI Text Formatter API")

# --- CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Static directory for output files ---
if not os.path.exists("files"):
    os.makedirs("files")
app.mount("/files", StaticFiles(directory="files"), name="files")

# --- AutoGen AI Agent ---
assistant = AssistantAgent(
    name="FormatterAgent",
    code_execution_config={"use_docker": False}
)

# --- Request / Response Models ---
class TextRequest(BaseModel):
    raw_text: str
    page_size: str = "6x9"
    font_family: str = "Times New Roman"
    export_format: str = "pdf"

class TextResponse(BaseModel):
    formatted_text: str
    docx_file: str | None = None
    pdf_file: str | None = None
    latex_file: str | None = None
    pdf_pages: int | None = None

# --- KDP Margins & Bleed ---
KDP_MARGINS = {
    "6x9": {"width": 6, "height": 9, "margin": 0.75, "bleed": 0.125},
    "8.5x11": {"width": 8.5, "height": 11, "margin": 1, "bleed": 0.125},
}

def get_page_dimensions(page_size):
    specs = KDP_MARGINS.get(page_size, KDP_MARGINS["6x9"])
    width = specs["width"] + specs["bleed"]*2
    height = specs["height"] + specs["bleed"]*2
    left_margin = specs["margin"] + specs["bleed"]
    right_margin = specs["margin"] + specs["bleed"]
    top_margin = specs["margin"] + specs["bleed"]
    bottom_margin = specs["margin"] + specs["bleed"]
    return width, height, left_margin, right_margin, top_margin, bottom_margin

# --- Helpers ---
def clean_ai_output(text: str) -> str:
    """Removes bold markers and extra whitespace from AI output."""
    return re.sub(r"\*\*.*?\*\*", "", text).strip()

# --- DOCX creation ---
def create_docx(text, file_path, page_size="6x9", font_family="Times New Roman"):
    doc = Document()
    section = doc.sections[0]
    width, height, left_margin, right_margin, top_margin, bottom_margin = get_page_dimensions(page_size)
    section.page_width = Inches(width)
    section.page_height = Inches(height)
    section.left_margin = Inches(left_margin)
    section.right_margin = Inches(right_margin)
    section.top_margin = Inches(top_margin)
    section.bottom_margin = Inches(bottom_margin)

    heading_sizes = {1: Pt(18), 2: Pt(16), 3: Pt(14)}
    normal_size = Pt(12)

    # --- Add page number to footer ---
    footer = section.footer
    paragraph = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    paragraph.alignment = 2  # Right align
    run = paragraph.add_run()
    
    # Add field for page number
    fldChar1 = OxmlElement('w:fldChar')
    fldChar1.set(qn('w:fldCharType'), 'begin')

    instrText = OxmlElement('w:instrText')
    instrText.set(qn('xml:space'), 'preserve')
    instrText.text = "PAGE"

    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'separate')

    fldChar3 = OxmlElement('w:fldChar')
    fldChar3.set(qn('w:fldCharType'), 'end')

    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)
    run.font.name = font_family
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font_family)
    run.font.size = Pt(10)

    # --- Add content ---
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue
        # Headings & chapter breaks
        if line.startswith("# "):
            if len(doc.paragraphs) > 0:
                doc.add_page_break()
            p = doc.add_heading(line[2:], level=1)
        elif line.startswith("## "):
            p = doc.add_heading(line[3:], level=2)
        elif line.startswith("### "):
            p = doc.add_heading(line[4:], level=3)
        else:
            p = doc.add_paragraph(line)

        for run in p.runs:
            run.font.name = font_family
            run._element.rPr.rFonts.set(qn("w:eastAsia"), font_family)
            run.font.size = heading_sizes.get(p.style.name.count("Heading"), normal_size)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.space_before = Pt(6)

    doc.save(file_path)

# --- PDF creation ---
def create_pdf(text, file_path, page_size="6x9", font_family="Times-Roman"):
    width, height, left_margin, right_margin, top_margin, bottom_margin = get_page_dimensions(page_size)

    # Map font names to TTF files in project folder
    font_ttf_map = {
        "Times New Roman": "fonts/TimesNewRoman.ttf",
        "Garamond": "fonts/Garamond.ttf",
        "Serif": "fonts/TimesNewRoman.ttf",
        "Sans": "fonts/arial.ttf",
    }

    pdf_font = font_family
    ttf_path = font_ttf_map.get(font_family)
    if ttf_path and os.path.exists(ttf_path):
        try:
            pdfmetrics.registerFont(TTFont(pdf_font, ttf_path))
            addMapping(pdf_font, 0, 0, pdf_font)
        except Exception as e:
            print(f"⚠️ PDF font registration failed for {pdf_font}: {e}")
            pdf_font = "Times-Roman"
    else:
        pdf_font = "Times-Roman"

    doc = SimpleDocTemplate(
        file_path,
        pagesize=(width*inch, height*inch),
        leftMargin=left_margin*inch,
        rightMargin=right_margin*inch,
        topMargin=top_margin*inch,
        bottomMargin=bottom_margin*inch,
    )

    styles = getSampleStyleSheet()
    styles["Normal"].fontName = pdf_font
    styles["Normal"].fontSize = 12
    styles["Normal"].leading = 16
    styles["Heading1"].fontName = pdf_font
    styles["Heading1"].fontSize = 18
    styles["Heading2"].fontName = pdf_font
    styles["Heading2"].fontSize = 16
    styles["Heading3"].fontName = pdf_font
    styles["Heading3"].fontSize = 14

    if "MyNormal" not in styles:
        styles.add(ParagraphStyle(name="MyNormal", parent=styles["Normal"]))
    if "Quote" not in styles:
        styles.add(ParagraphStyle(name="Quote", parent=styles["Normal"], leftIndent=18, textColor=colors.grey))

    story = []
    current_list = []

    def flush_list():
        nonlocal current_list
        if current_list:
            from reportlab.platypus import ListFlowable, ListItem
            items = [ListItem(Paragraph(i, styles["MyNormal"])) for i in current_list]
            story.append(ListFlowable(items, bulletType="bullet", leftIndent=12))
            current_list = []

    for line in text.split("\n"):
        line = line.strip()
        if not line:
            flush_list()
            story.append(Spacer(1, 12))
            continue
        if line.startswith("# "):
            flush_list()
            if story:
                story.append(PageBreak())
            story.append(Paragraph(line[2:], styles["Heading1"]))
        elif line.startswith("## "):
            flush_list()
            story.append(Paragraph(line[3:], styles["Heading2"]))
        elif line.startswith("### "):
            flush_list()
            story.append(Paragraph(line[4:], styles["Heading3"]))
        elif line.startswith("- "):
            current_list.append(line[2:])
        elif line.startswith("> "):
            flush_list()
            story.append(Paragraph(line[2:], styles["Quote"]))
        else:
            flush_list()
            # Split very long lines
            if len(line) > 1000:
                parts = [line[i:i+1000] for i in range(0, len(line), 1000)]
                for part in parts:
                    story.append(Paragraph(part, styles["Normal"]))
            else:
                story.append(Paragraph(line, styles["Normal"]))
    flush_list()

    def add_page_number(c, doc_obj):
        page_num = c.getPageNumber()
        c.setFont(pdf_font, 10)
        c.drawRightString(width*inch - 0.5*inch, 0.5*inch, str(page_num))

    doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)


# --- LaTeX creation ---
def escape_latex(text):
    return text.replace("&", "\\&").replace("%", "\\%").replace("$", "\\$") \
               .replace("#", "\\#").replace("_", "\\_").replace("{", "\\{") \
               .replace("}", "\\}").replace("~", "\\textasciitilde{}") \
               .replace("^", "\\^{}").replace("\\", "\\textbackslash{}")

def create_latex(text, file_path, font_family="Times New Roman", page_size="6x9"):
    if not text.strip():
        raise ValueError("Input text is empty")

    page_map = {
        "6x9": r"\geometry{paperwidth=6in, paperheight=9in, top=0.75in, bottom=0.75in, left=0.75in, right=0.75in}",
        "8.5x11": r"\geometry{paperwidth=8.5in, paperheight=11in, top=1in, bottom=1in, left=1in, right=1in}",
    }
    geometry = page_map.get(page_size, page_map["6x9"])

    preamble = f"""
\\documentclass[12pt]{{book}}
{geometry}
\\usepackage{{setspace}}
\\setstretch{{1.2}}
\\usepackage{{titlesec}}
\\usepackage{{fancyhdr}}
\\pagestyle{{fancy}}
\\fancyhf{{}}
\\fancyfoot[C]{{\\thepage}}
\\usepackage{{fontspec}}
\\setmainfont{{{font_family}}}
\\renewcommand{{\\chaptername}}{{Chapter}}
\\titleformat{{\\chapter}}[hang]{{\\normalfont\\LARGE\\bfseries}}{{\\thechapter.}}{{0.5em}}{{}}
\\begin{{document}}
"""
    ending = r"\end{document}"

    latex_lines = []
    in_list = False  # track if we're inside a LaTeX itemize

    for line in text.split("\n"):
        line = line.strip()
        if not line:
            if in_list:
                latex_lines.append(r"\end{itemize}")
                in_list = False
            latex_lines.append("\n")
            continue

        line_escaped = escape_latex(line)

        if line.startswith("# "):
            if in_list:
                latex_lines.append(r"\end{itemize}")
                in_list = False
            latex_lines.append(f"\\chapter{{{line_escaped[2:]}}}")
        elif line.startswith("## "):
            if in_list:
                latex_lines.append(r"\end{itemize}")
                in_list = False
            latex_lines.append(f"\\section{{{line_escaped[3:]}}}")
        elif line.startswith("### "):
            if in_list:
                latex_lines.append(r"\end{itemize}")
                in_list = False
            latex_lines.append(f"\\subsection{{{line_escaped[4:]}}}")
        elif line.startswith("- "):
            if not in_list:
                latex_lines.append(r"\begin{itemize}")
                in_list = True
            latex_lines.append(f"  \\item {line_escaped[2:]}")
        elif line.startswith("> "):
            if in_list:
                latex_lines.append(r"\end{itemize}")
                in_list = False
            latex_lines.append(f"\\begin{{quote}}{line_escaped[2:]}\\end{{quote}}")
        else:
            if in_list:
                latex_lines.append(r"\end{itemize}")
                in_list = False
            latex_lines.append(line_escaped)

    if in_list:  # close any open list at the end
        latex_lines.append(r"\end{itemize}")

    latex_content = preamble + "\n".join(latex_lines) + ending

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(latex_content)



# --- API Endpoints ---
@app.post("/format-text", response_model=TextResponse)
async def format_text(request: TextRequest):
    try:
        try:
            run_response = assistant.run(
                input=request.raw_text,
                system_prompt="""
You are a professional book formatter for Amazon KDP.
Preserve Markdown headings (#, ##, ###), quotes (>), and bullet lists (-).
Add chapter breaks, page numbering, and proper spacing for 6x9 or 8.5x11 books.
"""
            )
            formatted_text = getattr(run_response, "output_text", None) or getattr(run_response, "result", None)
        except Exception as ai_err:
            print("⚠️ AutoGen error:", ai_err)
            formatted_text = request.raw_text

        cleaned_text = clean_ai_output(formatted_text or request.raw_text)

        timestamp = int(time.time())
        base_name = f"output_{timestamp}"
        pdf_path = f"files/{base_name}.pdf"
        docx_path = f"files/{base_name}.docx"
        latex_path = f"files/{base_name}.tex"

        pdf_file = docx_file = latex_file = None
        num_pages = None

        if request.export_format == "pdf":
            create_pdf(cleaned_text, pdf_path, request.page_size, request.font_family)
            pdf_reader = PdfReader(pdf_path)
            num_pages = len(pdf_reader.pages)
            pdf_file = pdf_path
        elif request.export_format == "docx":
            create_docx(cleaned_text, docx_path, request.page_size, request.font_family)
            docx_file = docx_path
        elif request.export_format == "latex":
            create_latex(cleaned_text, latex_path, font_family=request.font_family, page_size=request.page_size)
            latex_file = latex_path
        else:
            raise HTTPException(status_code=400, detail="Invalid export format")

        return {
            "formatted_text": cleaned_text,
            "pdf_file": pdf_file,
            "docx_file": docx_file,
            "latex_file": latex_file,
            "pdf_pages": num_pages,
        }

    except Exception as e:
        print("❌ Error generating file:\n", traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/download/{filename}")
async def download_file(filename: str):
    file_path = os.path.join("files", filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(path=file_path, filename=filename)
