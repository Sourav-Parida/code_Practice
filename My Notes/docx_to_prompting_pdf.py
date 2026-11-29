from pathlib import Path
from xml.sax.saxutils import escape
from docx import Document
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Preformatted, Spacer, PageBreak

src = Path('output/docx/Prompting_Study_Guide.docx')
dst = Path('output/pdf/Prompting_Study_Guide.pdf')
dst.parent.mkdir(parents=True, exist_ok=True)
docx = Document(src)
navy = colors.HexColor('#1F456E')
black = colors.black
gray = colors.black
base = getSampleStyleSheet()
styles = {
    'Title': ParagraphStyle('DocTitle', parent=base['Title'], fontName='Helvetica-Bold', fontSize=23, leading=27, alignment=TA_CENTER, textColor=black, spaceAfter=3),
    'Subtitle': ParagraphStyle('Sub', parent=base['Normal'], fontName='Helvetica', fontSize=9.5, leading=12, alignment=TA_CENTER, textColor=black, spaceAfter=8),
    'Heading 1': ParagraphStyle('H1', parent=base['Heading1'], fontName='Helvetica-Bold', fontSize=15, leading=18, textColor=navy, spaceBefore=8, spaceAfter=4, keepWithNext=True),
    'Heading 2': ParagraphStyle('H2', parent=base['Heading2'], fontName='Helvetica-Bold', fontSize=11.5, leading=14, textColor=navy, spaceBefore=6, spaceAfter=3, keepWithNext=True),
    'Heading 3': ParagraphStyle('H3', parent=base['Heading3'], fontName='Helvetica-Bold', fontSize=10, leading=12, textColor=navy, spaceBefore=5, spaceAfter=2, keepWithNext=True),
    'Normal': ParagraphStyle('Body', parent=base['BodyText'], fontName='Helvetica', fontSize=9.2, leading=12, textColor=black, spaceAfter=4),
    'Bullet': ParagraphStyle('Bullet', parent=base['BodyText'], fontName='Helvetica', fontSize=9.2, leading=12, leftIndent=13, firstLineIndent=-9, textColor=black, spaceAfter=2),
    'Code': ParagraphStyle('Code', fontName='Courier', fontSize=7.8, leading=9.5, textColor=black, leftIndent=12, rightIndent=8, spaceBefore=2, spaceAfter=5),
}

def page_footer(canvas, doc):
    canvas.saveState()
    w, _ = A4
    canvas.setFont('Helvetica', 8)
    canvas.setFillColor(gray)
    canvas.drawRightString(w - 19*mm, 10*mm, f'Prompting Study Guide  |  {doc.page}')
    canvas.restoreState()

story=[]
for p in docx.paragraphs:
    has_page_break = bool(p._p.xpath('.//w:br[@w:type="page"]'))
    text = p.text.strip('\n')
    if has_page_break:
        story.append(PageBreak())
        if not text.strip():
            continue
    if not text.strip():
        continue
    style_name = p.style.name if p.style else 'Normal'
    is_code = any((r.font.name or '').lower() == 'consolas' for r in p.runs)
    if is_code:
        story.append(Preformatted(text, styles['Code']))
    else:
        fragments=[]
        for r in p.runs:
            value = escape(r.text).replace('\n','<br/>')
            if r.bold:
                value = '<b>'+value+'</b>'
            fragments.append(value)
        rich = ''.join(fragments) or escape(text)
        if style_name.startswith('List Bullet'):
            story.append(Paragraph('- '+rich, styles['Bullet']))
        else:
            story.append(Paragraph(rich, styles.get(style_name, styles['Normal'])))
    story.append(Spacer(1, 1))

pdf=SimpleDocTemplate(str(dst), pagesize=A4, leftMargin=20*mm, rightMargin=20*mm, topMargin=16*mm, bottomMargin=18*mm, title='Prompting Study Guide', author='Study Notes')
pdf.build(story, onFirstPage=page_footer, onLaterPages=page_footer)
print(dst.resolve())
