'use strict';

const byId = (id) => document.getElementById(id);
const panels = byId('question-panels');
const review = byId('review');
const navigation = byId('step-nav');
const download = byId('download');
const share = byId('share');
const hint = byId('share-hint');
const status = byId('status');
const pdfPath = 'assets/ficha.pdf';
const pdfName = 'Ficha_Anamnese_Nutricional_Preenchida.pdf';
const questions = new Map();
let activeStep = 0;
let revision = 0;
let preparedFile;
let templateRequest;

function element(tag, properties, text) {
  const node = Object.assign(document.createElement(tag), properties);
  if (text) node.textContent = text;
  return node;
}

function describe(message = '', error = false) {
  status.textContent = message;
  status.classList.toggle('error', error);
}

function invalidate(event) {
  revision += 1;
  preparedFile = undefined;
  share.hidden = true;
  hint.hidden = true;
  event.target.removeAttribute('aria-invalid');
  const fieldStatus = byId(event.target.id + '-status');
  if (fieldStatus) fieldStatus.textContent = '';
  describe();
}

function buildQuestion(question, step) {
  const hasOptions = question.options.length > 0;
  const wrapper = element(hasOptions ? 'fieldset' : 'div', { className: 'question' });
  const { id, label, multiline } = question;
  if (step === 0 && /^(txt_p1_[135]_)/.test(id)) wrapper.classList.add('wide');
  if (hasOptions) {
    wrapper.append(element('legend', {}, label));
    const choices = element('div', { className: 'choices' });
    for (const option of question.options) {
      const item = element('label', { className: 'choice' });
      item.append(element('input', { id: option.id, type: 'checkbox' }), option.label);
      choices.append(item);
    }
    wrapper.append(choices);
  }
  wrapper.append(element('label', { htmlFor: id, className: hasOptions ? 'detail' : '' },
    hasOptions ? 'Detalhes' : label));
  const field = element(multiline ? 'textarea' : 'input', { id, autocomplete: 'off' });
  if (multiline) {
    field.rows = question.height > 100 ? 5 : 3;
  } else {
    field.type = 'text';
    field.inputMode = ({ txt_p1_2_1: 'tel', txt_p1_2_2: 'email', txt_p1_4_1: 'numeric',
      txt_p1_6_1: 'decimal', txt_p1_6_2: 'decimal' })[id] || 'text';
  }
  field.spellcheck = false;
  field.autocapitalize = 'off';
  const fieldStatus = element('p', { id: id + '-status', className: 'status error' });
  field.setAttribute('aria-describedby', fieldStatus.id);
  wrapper.append(field, fieldStatus);
  questions.set(id, { question, step, field, fieldStatus });
  return wrapper;
}

function stepButton(label, index) {
  const button = element('button', { type: 'button', className: 'step-link' });
  const number = element('span', {}, index + 1);
  number.setAttribute('aria-hidden', 'true');
  button.append(number, label);
  button.addEventListener('click', () => showStep(index, true));
  return button;
}

const headings = [];
for (const [i, section] of sections.entries()) {
  navigation.append(stepButton(section.short, i));
  const panel = element('section', { className: i === 0 ? 'question-panel identity' : 'question-panel' });
  const title = element('h2', { id: 'section-' + i, tabIndex: -1 }, section.title);
  panel.setAttribute('aria-labelledby', title.id);
  headings.push(title);
  panel.append(title);
  for (const question of section.questions) panel.append(buildQuestion(question, i));
  panels.append(panel);
  const entry = element('li', {});
  const link = element('button', { type: 'button', className: 'review-link' }, section.title);
  link.addEventListener('click', () => showStep(i, true));
  entry.append(link);
  byId('review-list').append(entry);
}
navigation.append(stepButton('Revisar e salvar', sections.length));
panels.addEventListener('input', invalidate);

function showStep(index, focus = false) {
  activeStep = index;
  for (const [i, panel] of Array.from(panels.children).entries()) panel.hidden = index !== i;
  for (const [i, button] of Array.from(navigation.children).entries()) {
    if (i === index) button.setAttribute('aria-current', 'step');
    else button.removeAttribute('aria-current');
  }
  const finalStep = index === sections.length;
  review.hidden = !finalStep;
  byId('back').hidden = index === 0;
  byId('next').hidden = finalStep;
  byId('progress-label').textContent = 'Etapa ' + (index + 1) + ' de ' + (sections.length + 1);
  byId('progress').value = index + 1;
  describe();
  if (focus) (finalStep ? byId('review-title') : headings[index]).focus();
}

function showPage() {
  const onForm = location.hash === '#anamnese';
  const form = byId('anamnese');
  const changed = form.hidden === onForm;
  form.hidden = !onForm;
  byId('home').hidden = onForm;
  for (const [id, current] of [['nav-home', !onForm], ['nav-form', onForm]]) {
    if (current) byId(id).setAttribute('aria-current', 'page');
    else byId(id).removeAttribute('aria-current');
  }
  if (changed) {
    byId('conteudo').focus({ preventScroll: true });
    window.scrollTo(0, 0);
  }
}

function fieldMessage(id, message) {
  const error = new Error(message);
  error.fieldId = id;
  return error;
}

function fitText(text, question, font) {
  // Use slightly smaller bounds than the PDF field's appearance provider.
  const bounds = { x: 0, y: 0, width: question.width - 5, height: question.height - 5 };
  const { layoutMultilineText, TextAlignment } = PDFLib;
  try {
    for (let fontSize = 10.5; fontSize >= 8; fontSize -= .5) {
      if (!question.multiline) {
        if (font.widthOfTextAtSize(text, fontSize) <= bounds.width) return fontSize;
        continue;
      }
      const layout = layoutMultilineText(text, { alignment: TextAlignment.Left, fontSize, font, bounds });
      if (layout.lines.every((line) => line.y >= 0 && line.width <= bounds.width)) return fontSize;
    }
  } catch {
    throw fieldMessage(question.id, 'Há um caractere incompatível com o PDF. Confira a resposta e remova símbolos incomuns, como emojis.');
  }
  throw fieldMessage(question.id, 'A resposta está longa para o espaço disponível no PDF. Reduza o texto e tente novamente.');
}

async function buildPdf() {
  if (!templateRequest) {
    templateRequest = fetch(pdfPath)
      .then((response) => {
        if (!response.ok) throw new Error('Modelo PDF indisponível');
        return response.arrayBuffer();
      })
      .catch((error) => {
        templateRequest = undefined;
        throw error;
      });
  }
  const template = await templateRequest;
  const document = await PDFLib.PDFDocument.load(template);
  const form = document.getForm();
  const font = await document.embedFont(PDFLib.StandardFonts.Helvetica);
  for (const { question, field } of questions.values()) {
    const value = field.value.trim() ? field.value.normalize('NFC').replace(/\t/g, ' ') : '';
    if (value) {
      const textField = form.getTextField(question.id);
      textField.setText(value);
      // The saved template encodes its appearance operators with octal escapes.
      textField.acroField.setDefaultAppearance('0.149 0.208 0.176 rg\n/Helv 10 Tf');
      textField.setFontSize(fitText(value, question, font));
      textField.updateAppearances(font);
    }
    for (const option of question.options) {
      if (byId(option.id).checked) form.getCheckBox(option.id).check();
    }
  }
  const bytes = await document.save({ useObjectStreams: false });
  return new File([bytes], pdfName, { type: 'application/pdf' });
}

function saveToDevice(file) {
  const url = URL.createObjectURL(file);
  const link = element('a', { href: url, download: file.name });
  document.body.append(link);
  link.click();
  link.remove();
  window.setTimeout(() => URL.revokeObjectURL(url), 30_000);
}

download.addEventListener('click', async () => {
  const startRevision = revision;
  download.disabled = true;
  describe('Gerando o PDF neste dispositivo…');
  try {
    const file = preparedFile ?? await buildPdf();
    if (startRevision !== revision) return;
    preparedFile = file;
    saveToDevice(file);
    share.hidden = !navigator.canShare?.({ files: [file] });
    hint.hidden = share.hidden;
    describe('PDF gerado. Confira os downloads do seu dispositivo.');
  } catch (error) {
    if (startRevision !== revision) return;
    const target = questions.get(error.fieldId);
    if (target) {
      showStep(target.step);
      target.field.setAttribute('aria-invalid', 'true');
      target.fieldStatus.textContent = error.message;
      target.field.focus();
    } else {
      describe('Não foi possível gerar o PDF. Tente novamente.', true);
    }
  } finally {
    download.disabled = false;
  }
});

share.addEventListener('click', async () => {
  if (!preparedFile) return;
  try {
    await navigator.share({ files: [preparedFile] });
    describe('Arquivo entregue ao menu de compartilhamento do dispositivo.');
  } catch (error) {
    if (error.name !== 'AbortError') describe('Não foi possível abrir o compartilhamento. Use o PDF baixado para anexar no aplicativo.', true);
  }
});

byId('back').addEventListener('click', () => showStep(activeStep - 1, true));
byId('next').addEventListener('click', () => showStep(activeStep + 1, true));
document.querySelector('.skip').addEventListener('click', (event) => {
  event.preventDefault();
  byId('conteudo').focus();
});
window.addEventListener('hashchange', showPage);
showStep(0);
showPage();
