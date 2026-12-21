# AB Nutri

Este repositório é a fonte do site de Adriana Barros Nutricionista e da ficha de anamnese. Leia o README antes de alterar o projeto.

## Estrutura e decisões

- `index.html` apresenta a identidade visual da Adriana. O botão leva à página independente `ficha/index.html`. Mantenha essa separação e o redirecionamento dos links antigos com `#anamnese`.
- `questions.js` mapeia as perguntas, as opções e os identificadores de campo do modelo público `assets/ficha.pdf`. Preserve o conteúdo e a ordem da ficha aprovada. Se o modelo mudar, regenere e confira o mapeamento com `tools/sync_questions.py`.
- A aba gera o PDF preenchido no dispositivo e oferece download e compartilhamento manual quando o navegador aceita arquivos. As respostas ficam em memória. Qualquer integração de recebimento exige aprovação do responsável pelo projeto. Mantenha credenciais, fichas respondidas e dados de pacientes fora do repositório público.
- O deploy atual usa GitHub Pages, HTTPS e a raiz da branch `main` do repositório pessoal `diegomdiniz/abnutri`. Use caminhos relativos para funcionar sob `/abnutri/`.

## Verificação

- Use o servidor local do README para conferir a página inicial, a navegação nas duas direções e a ficha em tela pequena.
- Use dados fictícios para testar texto com acentuação, resposta multilinha, caixas de seleção e exportação. Reabra o PDF para conferir os valores e as oito páginas.
- Para alterações no modelo, rode `python tools/sync_questions.py --check` e confira se os campos do PDF em branco continuam vazios.
