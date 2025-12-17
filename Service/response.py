from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
import re
from typing import Optional

def _extract_assistant_from_sdk_string(s: str) -> Optional[str]:
    """Extrait le contenu de AssistantMessage(content='...') dans une chaîne de réponse SDK.
    Gère les guillemets simples et doubles et les échappements.
    Retourne None si aucun contenu n'est trouvé.
    """
    if not isinstance(s, str):
        return None

    # Recherche plus robuste qui capture jusqu'à la fin ou le prochain champ
    # Pattern qui capture tout entre content=' et ' suivi de , ou ) ou fin
    patterns = [
        r"content\s*=\s*'([^']*(?:\\'[^']*)*)'",  # guillemets simples avec échappements
        r'content\s*=\s*"([^"]*(?:\\"[^"]*)*)"',  # guillemets doubles avec échappements
    ]

    for pattern in patterns:
        mm = re.search(pattern, s, re.S)
        if mm:
            inner = mm.group(1)
            # Décodage robuste des échappements
            inner = inner.replace("\\'", "'").replace('\\"', '"')
            inner = inner.replace('\\n', '\n').replace('\\t', '\t')
            inner = inner.replace('\\r', '\r')
            # Correction des ' n ' isolés qui représentent des retours à la ligne perdus
            inner = re.sub(r'(?<=\S)\s+n\s+(?=\S)', '\n\n', inner)
            # Nettoyer les caractères Unicode problématiques
            inner = _clean_unicode_chars(inner)
            return inner.strip()

    return None

def _clean_unicode_chars(text: str) -> str:
    """Remplace les caractères Unicode problématiques par des équivalents ASCII."""
    if not text:
        return text

    # Remplacements de caractères Unicode communs
    replacements = {
        '\u2022': '-',  # bullet point -> tiret
        '\u2023': '-',  # triangular bullet
        '\u25E6': '-',  # white bullet
        '\u2043': '-',  # hyphen bullet
        '\u2013': '-',  # en dash
        '\u2014': '--', # em dash
        '\u2018': "'",  # left single quote
        '\u2019': "'",  # right single quote
        '\u201C': '"',  # left double quote
        '\u201D': '"',  # right double quote
        '\u2026': '...', # ellipsis
        '\u00A0': ' ',  # non-breaking space
        '\u2500': '-',  # box drawing horizontal
        '\u2502': '|',  # box drawing vertical
        '\u251C': '|',  # box drawing light vertical and right
        '\u2514': '|',  # box drawing light up and right
        '\u2212': '-',  # minus sign
    }

    for unicode_char, ascii_char in replacements.items():
        text = text.replace(unicode_char, ascii_char)

    # Supprimer les autres caractères de contrôle et caractères non-ASCII non mappés
    # qui pourraient causer des carrés noirs
    text = ''.join(char if ord(char) < 128 or char in '\n\t\r' else
                   ('?' if ord(char) > 127 else char)
                   for char in text)

    return text


def to_plain_text(res):
    """Convertit une réponse SDK/dict/str en texte brut simple."""
    if res is None:
        return ""
    if isinstance(res, str):
        # si la chaîne semble être une représentation SDK riche, tenter d'extraire
        if 'AssistantMessage' in res and 'content=' in res:
            extracted = _extract_assistant_from_sdk_string(res)
            if extracted:
                return extracted
        # Nettoyer même si ce n'est pas une chaîne SDK
        return _clean_unicode_chars(res)
    if isinstance(res, dict):
        # tentatives courtes pour extraire le texte
        for key in ("choices", "outputs", "result", "text", "content"):
            v = res.get(key)
            if isinstance(v, list) and v:
                first = v[0]
                if isinstance(first, dict):
                    for k in ("message", "content", "text", "output", "response"):
                        candidate = first.get(k)
                        if candidate:
                            text = candidate if isinstance(candidate, str) else str(candidate)
                            return _clean_unicode_chars(text)
                if isinstance(first, str):
                    # peut être une chaîne SDK
                    extracted = _extract_assistant_from_sdk_string(first)
                    if extracted:
                        return extracted
                    return _clean_unicode_chars(first)
            if isinstance(v, str):
                extracted = _extract_assistant_from_sdk_string(v)
                if extracted:
                    return extracted
                return _clean_unicode_chars(v)
        text = str(res)
        return _clean_unicode_chars(text)
    # SDK objets — fallback to str()
    try:
        text = str(res)
        return _clean_unicode_chars(text)
    except Exception:
        return ""


def strip_markdown(md):
    """Nettoyage léger du Markdown pour garder la structure mais enlever les fences.
    Conserve les # pour les titres car text_to_pdf les gère."""
    if not md:
        return ""
    # Ne pas supprimer complètement les fences, juste les markers
    s = re.sub(r"```[^\n]*\n", "", md)  # enlever les markers de début
    s = s.replace("```", "")  # enlever les markers de fin
    # Conserver les autres éléments Markdown (##, **, *, etc.) car text_to_pdf les gère
    return s.strip()


def text_to_pdf(text, filename="response.pdf", page_size=A4, margin_mm=20, line_height_pt=14):
    """Écrit le texte en plusieurs pages avec mise en forme améliorée (reportlab Platypus).
    - Titres en rouge (# et ##)
    - Sous-titres en italique
    - Liens en bleu
    - Meilleure gestion des paragraphes
    """

    # Utilise Platypus pour une mise en forme plus riche
    doc = SimpleDocTemplate(
        filename,
        pagesize=page_size,
        leftMargin=margin_mm * mm,
        rightMargin=margin_mm * mm,
        topMargin=margin_mm * mm,
        bottomMargin=margin_mm * mm
    )

    # Styles
    styles = getSampleStyleSheet()

    # Style pour titre principal (rouge)
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=colors.red,
        spaceAfter=12,
        spaceBefore=6,
        fontName='Helvetica-Bold'
    )

    # Style pour sous-titre (italique)
    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#333333'),
        spaceAfter=10,
        spaceBefore=6,
        fontName='Helvetica-Oblique'
    )

    # Style pour texte normal
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.black,
        spaceAfter=6,
        leading=line_height_pt,
        fontName='Helvetica'
    )

    # Style pour code/exemples
    code_style = ParagraphStyle(
        'CustomCode',
        parent=styles['Code'],
        fontSize=9,
        textColor=colors.HexColor('#0066cc'),
        spaceAfter=6,
        leftIndent=20,
        fontName='Courier'
    )

    story = []

    # Traiter le texte ligne par ligne
    lines = text.split('\n')
    in_code_block = False

    for line in lines:
        line = line.strip()

        # Détection bloc de code
        if line.startswith('```'):
            in_code_block = not in_code_block
            continue

        if in_code_block:
            story.append(Paragraph(line or ' ', code_style))
            continue

        if not line:
            story.append(Spacer(1, 6))
            continue

        # Détection titres
        if line.startswith('### '):
            content = line[4:].strip()
            story.append(Paragraph(content, subtitle_style))
        elif line.startswith('## '):
            content = line[3:].strip()
            story.append(Paragraph(content, subtitle_style))
        elif line.startswith('# '):
            content = line[2:].strip()
            story.append(Paragraph(content, title_style))
        else:
            # Liens Markdown [text](url) -> <a href="url">text</a>
            line = re.sub(r'\[([^]]+)\]\(([^)]+)\)',
                         r'<a href="\2" color="blue"><u>\1</u></a>',
                         line)

            # Gras **text** -> <b>text</b>
            line = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', line)

            # Italique *text* -> <i>text</i>
            line = re.sub(r'\*([^*]+)\*', r'<i>\1</i>', line)

            # Code inline `text` -> <font color="blue">text</font>
            line = re.sub(r'`([^`]+)`', r'<font color="#0066cc">\1</font>', line)

            # Puces - utiliser un tiret simple au lieu de • pour éviter les carrés noirs
            if line.startswith('- ') or line.startswith('* '):
                line = '  - ' + line[2:]  # indentation + tiret simple

            # Nettoyer les caractères Unicode problématiques avant d'ajouter au PDF
            line = _clean_unicode_chars(line)

            story.append(Paragraph(line, normal_style))

    # Construire le PDF
    doc.build(story)

