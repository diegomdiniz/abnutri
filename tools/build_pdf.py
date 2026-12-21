from argparse import ArgumentParser
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
import re
from xml.sax.saxutils import escape

from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject, TextStringObject
from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
QUESTIONNAIRE = Path(__file__).with_name('questionario-pdf.txt')
LOGO = ImageReader(ASSETS / 'adriana-barros.jpg')

TITLE = 'Ficha de Anamnese Nutricional'
SUBTITLE = 'Avaliação clínica, alimentar, comportamental e de estilo de vida'
FOOTER = f'{TITLE} • Uso confidencial em atendimento'
for name, path in [('DM', 'DMSans_400Regular.ttf'),
                   ('DM-Bold', 'DMSans_700Bold.ttf'),
                   ('Playfair', 'PlayfairDisplay_400Regular.ttf')]:
    pdfmetrics.registerFont(TTFont(name, str(ASSETS / path)))

INK = HexColor('#26352D')
SECONDARY = HexColor('#4B5E53')
ACCENT = HexColor('#315443')
SAGE = HexColor('#EAF1EB')
RULE = HexColor('#D4DFD6')
BORDER = HexColor('#9AAEA0')
FIELD_FILL = HexColor('#FCFDFB')
ROSE = HexColor('#F6EBE6')
W, H = A4
LEFT = 42
WIDTH = W - 2 * LEFT
GUTTER = 17
BOTTOM = 54
Q_STYLE = ParagraphStyle('question', fontName='DM-Bold', fontSize=11, leading=14.3, textColor=INK)
END_STYLE = ParagraphStyle('closing', fontName='DM', fontSize=10.5, leading=15,
                           alignment=TA_CENTER, textColor=SECONDARY)
LABELS = {}

@dataclass
class Question:
    label: str
    choices: str = ''
    lines: int = 0

    @property
    def options(self):
        return [x.strip() for x in re.split(r'\(\s*\)', self.choices)[1:]]


def parse_page(text):
    blocks = []
    question = None
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if re.match(r'^[1-6]\. ', line):
            blocks.append(('section', line))
            question = None
        elif blocks[0][1].startswith('1.') and not any(b[0] == 'question' for b in blocks) and (
                line.startswith('Nome completo:') or line.startswith(('Telefone:', 'Endereço com CEP:', 'CPF:', 'Profissão:', 'Peso atual:'))):
            blocks.append(('identity', re.split(r'\s{2,}', line)))
        elif re.fullmatch('_+', line):
            assert question
            question.lines += 1
        elif line.startswith('( )') or (question and question.choices and not question.lines):
            question.choices += ' ' + line
        elif line.startswith('Obrigada por preencher'):
            blocks.append(('closing', line))
        elif blocks[-1][0] == 'closing':
            blocks[-1] = ('closing', blocks[-1][1] + ' ' + line)
        elif question and not question.lines:
            question.label += ' ' + line
        else:
            question = Question(line)
            blocks.append(('question', question))
    return blocks


def draw_text(c, text, x, y, font='DM', size=10, color=INK):
    c.setFont(font, size)
    c.setFillColor(color)
    c.drawString(x, y, text)


def paragraph(text, style, width=WIDTH):
    p = Paragraph(escape(text), style)
    _, height = p.wrap(width, H)
    return p, height


def choices_layout(options):
    x = 0
    row = 0
    result = []
    for option in options:
        size = 9.8
        width = pdfmetrics.stringWidth(option, 'DM', size) + 31
        if x + width > WIDTH and x:
            row += 1
            x = 0
        result.append((x, row, option))
        x += width
    return result


def header(c, number):
    c.setFillColor(SAGE)
    c.rect(0, H - 5, W, 5, stroke=0, fill=1)
    if number == 1:
        logo_w = 229
        c.drawImage(LOGO, (W - logo_w) / 2, H - 96, logo_w, logo_w * 504 / 1536)
        c.setFillColor(INK)
        c.setFont('Playfair', 25)
        c.drawCentredString(W / 2, H - 133, TITLE)
        c.setFillColor(SECONDARY)
        c.setFont('DM', 10.7)
        c.drawCentredString(W / 2, H - 153, SUBTITLE)
        return H - 176
    c.drawImage(LOGO, LEFT, H - 69, 148, 148 * 504 / 1536)
    c.setFillColor(SECONDARY)
    c.setFont('DM', 10.3)
    c.drawRightString(W - LEFT, H - 54, TITLE)
    return H - 87


def footer(c, number, total):
    c.setStrokeColor(RULE)
    c.setLineWidth(0.65)
    c.line(LEFT, 43, W - LEFT, 43)
    draw_text(c, FOOTER, LEFT, 27, size=8.4, color=SECONDARY)
    c.setFont('DM-Bold', 8.8)
    c.setFillColor(ACCENT)
    c.drawRightString(W - LEFT, 27, f'{number} / {total}')


def text_field(c, name, label, x, y, w, h, multiline):
    LABELS[name] = label
    c.acroForm.textfield(name=name, x=x, y=y, width=w, height=h,
                         borderStyle='solid', borderWidth=0.7,
                         borderColor=BORDER, fillColor=FIELD_FILL, textColor=INK,
                         fontName='Helvetica', fontSize=10.5, maxlen=0,
                         fieldFlags='multiline' if multiline else '',
                         forceBorder=True)


def block_height(kind, data, extras=0):
    if kind == 'section':
        return 32
    if kind == 'identity':
        return 40
    if kind == 'closing':
        return paragraph(data, END_STYLE, WIDTH - 36)[1] + 38
    _, h = paragraph(data.label, Q_STYLE)
    option_rows = choices_layout(data.options)
    choices = 17 * (1 + option_rows[-1][1]) if option_rows else 0
    field_h = 17 + (data.lines - 1) * 10.5 + extras
    return h + 3 + choices + field_h + 7


def create_layout():
    content = QUESTIONNAIRE.read_text(encoding='utf-8')
    blocks_list = [parse_page(page) for page in content.split('\f') if page.strip()]
    layout = BytesIO()
    c = canvas.Canvas(layout, pagesize=A4, pageCompression=1)
    c.setTitle(f'{TITLE} | Adriana Barros')
    c.setAuthor('Adriana Barros | Nutricionista')
    c.setSubject(SUBTITLE)
    for number, blocks in enumerate(blocks_list, 1):
        y = header(c, number)
        question_index = checkbox_index = identity_row = 0
        base = sum(block_height(k, d) for k, d in blocks)
        line_count = sum(d.lines for k, d in blocks if k == 'question')
        per_line = min(15, (y - BOTTOM - base) / line_count)
        assert per_line > -4, (number, y, base)
        for kind, data in blocks:
            if kind == 'section':
                position, label = data.split(' ', 1)
                c.setFillColor(SAGE)
                c.roundRect(LEFT, y - 23, WIDTH, 23, 5, fill=1, stroke=0)
                draw_text(c, position, LEFT + 10, y - 15.6, 'DM-Bold', 10.1, ACCENT)
                draw_text(c, label, LEFT + 28, y - 15.6, 'DM-Bold', 10.1, ACCENT)
            elif kind == 'identity':
                identity_row += 1
                w = WIDTH if len(data) == 1 else (WIDTH - GUTTER) / 2
                for column, label in enumerate(data, 1):
                    x = LEFT + (column - 1) * (w + GUTTER)
                    draw_text(c, label, x, y - 9.8, 'DM-Bold', 10.2)
                    text_field(c, f'txt_p1_{identity_row}_{column}', label, x, y - 33, w, 19, False)
            elif kind == 'closing':
                p, h = paragraph(data, END_STYLE, WIDTH - 36)
                c.setFillColor(ROSE)
                c.roundRect(LEFT, y - 9 - h - 23, WIDTH, h + 23, 6, fill=1, stroke=0)
                p.drawOn(c, LEFT + 18, y - h - 20)
            else:
                question_index += 1
                assert data.lines >= 1
                p, h = paragraph(data.label, Q_STYLE)
                p.drawOn(c, LEFT, y - h)
                top = y - h - 3
                options = choices_layout(data.options)
                for x, row, label in options:
                    checkbox_index += 1
                    name = f'cb_p{number}_{checkbox_index}'
                    LABELS[name] = f'{data.label} | {label}'
                    box_y = top - 13 - row * 17
                    c.acroForm.checkbox(name=name, x=LEFT + x, y=box_y, size=11,
                                        buttonStyle='check', borderWidth=0.8, borderColor=BORDER,
                                        fillColor=white, textColor=ACCENT, fieldFlags='',
                                        forceBorder=True)
                    draw_text(c, label, LEFT + x + 17, box_y + 1.7, size=9.8)
                if options:
                    top -= 17 * (1 + options[-1][1])
                field_h = 17 + (data.lines - 1) * 10.5 + data.lines * per_line
                text_field(c, f'ans_p{number}_{question_index}', data.label,
                           LEFT, top - field_h, WIDTH, field_h, data.lines > 1)
            y -= block_height(kind, data, data.lines * per_line if kind == 'question' else 0)
        assert y >= BOTTOM - 0.01, (number, y)
        footer(c, number, len(blocks_list))
        c.showPage()
    c.save()
    layout.seek(0)
    return layout


def main():
    parser = ArgumentParser(description='Gera a ficha de anamnese em PDF preenchível.')
    parser.add_argument('--output', type=Path, default=ROOT / 'build' / 'ficha.pdf')
    args = parser.parse_args()

    writer = PdfWriter(clone_from=PdfReader(create_layout()))
    writer.root_object[NameObject('/Lang')] = TextStringObject('pt-BR')
    for page in writer.pages:
        for ref in page['/Annots']:
            widget = ref.get_object()
            widget[NameObject('/TU')] = TextStringObject(LABELS[widget['/T']])
            if widget['/FT'] == '/Tx':
                widget.pop(NameObject('/MaxLen'), None)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('wb') as file:
        writer.write(file)
    print(args.output)


if __name__ == '__main__':
    main()
