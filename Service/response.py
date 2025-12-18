from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
import re
from typing import Optional

def _extract_assistant_from_sdk_string(s: str) -> Optional[str]:
    if not isinstance(s, str):
        return None

    patterns = [
        r"content\s*=\s*'([^']*(?:\\'[^']*)*)'",
        r'content\s*=\s*"([^"]*(?:\\"[^"]*)*)"',
    ]

    for pattern in patterns:
        m = re.search(pattern, s, re.S)
        if m:
            text = m.group(1)
            text = text.replace("\\'", "'").replace('\\"', '"')
            text = text.replace('\\n', '\n').replace('\\t', '\t').replace('\\r', '\r')
            return text.strip()

    return None


def to_plain_text(res):
    if res is None:
        return ""

    if isinstance(res, str):
        if 'AssistantMessage' in res and 'content=' in res:
            extracted = _extract_assistant_from_sdk_string(res)
            if extracted:
                return extracted
        return res

    if isinstance(res, dict):
        for key in ("choices", "outputs", "result", "text", "content"):
            v = res.get(key)
            if isinstance(v, list) and v:
                first = v[0]
                if isinstance(first, dict):
                    for k in ("message", "content", "text", "output", "response"):
                        if k in first:
                            return str(first[k])
                if isinstance(first, str):
                    extracted = _extract_assistant_from_sdk_string(first)
                    return extracted if extracted else first
            if isinstance(v, str):
                extracted = _extract_assistant_from_sdk_string(v)
                return extracted if extracted else v

    return str(res)


def strip_markdown(md: str) -> str:
    if not md:
        return ""
    md = re.sub(r"```[^\n]*\n", "", md)
    md = md.replace("```", "")
    return md.strip()

# =========================================================
# PDF
# =========================================================
def text_to_pdf(text: str, filename="response.pdf", page_size=A4, margin_mm=20, line_height_pt=14):
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    import os

    # Enregistrer les polices DejaVu avec les chemins complets
    fonts_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'fonts', 'dejavu-fonts-ttf-2.37', 'ttf')

    try:
        pdfmetrics.registerFont(TTFont('DejaVu', os.path.join(fonts_dir, 'DejaVuSans.ttf')))
        pdfmetrics.registerFont(TTFont('DejaVu-Bold', os.path.join(fonts_dir, 'DejaVuSans-Bold.ttf')))
        pdfmetrics.registerFont(TTFont('DejaVu-Oblique', os.path.join(fonts_dir, 'DejaVuSans-Oblique.ttf')))
        pdfmetrics.registerFont(TTFont('DejaVuMono', os.path.join(fonts_dir, 'DejaVuSansMono.ttf')))
    except Exception as e:
        # Fallback sur Helvetica si les polices ne sont pas trouvées
        pass

    doc = SimpleDocTemplate(
        filename,
        pagesize=page_size,
        leftMargin=margin_mm * mm,
        rightMargin=margin_mm * mm,
        topMargin=margin_mm * mm,
        bottomMargin=margin_mm * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'Title',
        parent=styles['Heading1'],
        fontName='DejaVu-Bold',
        fontSize=18,
        textColor=colors.red,
        alignment=TA_CENTER,
        spaceAfter=14,
        spaceBefore=10
    )

    subtitle_style = ParagraphStyle(
        'Subtitle',
        parent=styles['Heading2'],
        fontName='DejaVu-Bold',
        fontSize=14,
        textColor=colors.HexColor('#0066cc'),
        spaceAfter=10,
        spaceBefore=8
    )

    normal_style = ParagraphStyle(
        'Normal',
        parent=styles['Normal'],
        fontName='DejaVu',
        fontSize=10,
        leading=line_height_pt,
        spaceAfter=6
    )

    code_style = ParagraphStyle(
        'Code',
        parent=styles['Code'],
        fontName='DejaVuMono',
        fontSize=9,
        textColor=colors.HexColor('#006600'),
        backColor=colors.HexColor('#f5f5f5'),
        leftIndent=20,
        spaceAfter=6
    )

    story = []
    lines = text.split('\n')
    in_code_block = False

    for line in lines:
        line = line.rstrip()

        if line.strip().startswith('```'):
            in_code_block = not in_code_block
            continue

        if in_code_block:
            story.append(Paragraph(line or ' ', code_style))
            continue

        if not line.strip():
            story.append(Spacer(1, 6))
            continue

        if line.startswith('#### '):
            story.append(Paragraph(line[5:], subtitle_style))
        elif line.startswith('### '):
            story.append(Paragraph(line[4:], subtitle_style))
        elif line.startswith('## '):
            story.append(Paragraph(line[3:], title_style))
        elif line.startswith('# '):
            story.append(Paragraph(line[2:], title_style))
        else:
            # Markdown inline
            line = re.sub(r'\[([^]]+)\]\(([^)]+)\)',
                          r'<a href="\2" color="blue"><u>\1</u></a>', line)
            line = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', line)
            line = re.sub(r'\*([^*]+)\*', r'<i>\1</i>', line)
            line = re.sub(r'`([^`]+)`', r'<font color="#006600">\1</font>', line)

            if line.startswith('- ') or line.startswith('* '):
                line = '  • ' + line[2:]

            story.append(Paragraph(line, normal_style))

    doc.build(story)