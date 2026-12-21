from argparse import ArgumentParser
import json
from pathlib import Path


from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]

def extract_questions(pdf):
    titles = [
        ('Identificação', 'Identificação e dados pessoais'),
        ('Histórico clínico', 'Histórico clínico e condições de saúde'),
        ('Saúde emocional', 'Saúde emocional e comportamento alimentar'),
        ('Hábitos alimentares', 'Hábitos alimentares e rotina'),
        ('Atividade física', 'Atividade física'),
        ('Imagem e objetivos', 'Imagem corporal, mudanças e objetivos')
    ]
    sections = [{'short': short, 'title': title, 'questions': []} for short, title in titles]
    starts = {'txt_p1_1_1': 0, 'cb_p1_1': 1, 'cb_p3_27': 2, 'cb_p4_22': 3,
              'cb_p6_4': 4, 'ans_p7_1': 5}
    options = []
    section_index = None
    for page in pdf.pages:
        for ref in page['/Annots']:
            widget = ref.get_object()
            name, label = map(str, (widget['/T'], widget['/TU']))
            if name in starts:
                assert not options
                section_index = starts[name]
            if name.startswith('cb_'):
                question, option = label.split(' | ', 1)
                options.append({'id': name, 'label': option, 'for': question})
                continue
            assert all(o['for'] == label for o in options), (name, label, options)
            for option in options:
                del option['for']
            area = list(map(float, widget['/Rect']))
            sections[section_index]['questions'].append({
                'id': name, 'label': label, 'multiline': bool(widget.get('/Ff',0) & 4096),
                'options': options, 'width': round(area[2]-area[0], 3),
                'height': round(area[3]-area[1], 3)
            })
            options = []
    assert not options
    assert sum(1 + len(q['options']) for s in sections for q in s['questions']) == len(pdf.get_fields())
    return sections


def main():
    parser = ArgumentParser(description='Sincroniza o formulário web com os campos do PDF.')
    parser.add_argument('--pdf', type=Path, default=ROOT / 'assets' / 'ficha.pdf')
    parser.add_argument('--output', type=Path, default=ROOT / 'questions.js')
    parser.add_argument('--check', action='store_true', help='Confere o mapeamento sem gravar arquivo.')
    args = parser.parse_args()
    sections = extract_questions(PdfReader(args.pdf, strict=True))
    content = 'const sections = ' + json.dumps(sections, ensure_ascii=False, indent=2) + ';\n'
    if args.check:
        if args.output.read_text(encoding='utf-8') != content:
            parser.exit(1, 'O PDF e o mapeamento do formulário divergem.\n')
        print('Mapeamento conferido.')
        return
    args.output.write_text(content, encoding='utf-8')


if __name__ == '__main__':
    main()
