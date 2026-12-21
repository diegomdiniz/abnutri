# Adriana Barros Nutricionista

Site estático em português. A página inicial apresenta a identidade da Adriana e leva à página da ficha em `/ficha/`, com seis etapas e uma tela de revisão. Cada pergunta e opção corresponde a um campo do PDF aprovado. O PDF preenchido é gerado no navegador, preserva o modelo A4 de oito páginas e continua editável.

- [Site publicado](https://diegomdiniz.github.io/abnutri/)
- [Ficha de Anamnese Nutricional](https://diegomdiniz.github.io/abnutri/ficha/)

## Continuar em outra conta do ChatGPT

1. Na outra conta, conecte o GitHub e autorize o acesso ao repositório `diegomdiniz/abnutri`. Para editar ou publicar, use o Codex com uma identidade GitHub autorizada a escrever no repositório.
2. Abra a branch `main` no Codex. Peça que leia `AGENTS.md` e este README antes de continuar.
3. Para retomar, use este pedido: “Continue o projeto AB Nutri do repositório diegomdiniz/abnutri. Leia AGENTS.md e README.md e use a branch main como ponto de partida.”

O repositório reúne o código, o modelo PDF em branco, os recursos visuais, as instruções de publicação e o estado das integrações. O histórico da conversa e as autorizações da conta anterior precisam ser tratados separadamente.

## Estrutura

| Caminho | Função |
| --- | --- |
| `index.html`, `home.js` | Página inicial e redirecionamento do link antigo da ficha |
| `ficha/index.html`, `app.js`, `questions.js` | Formulário no navegador e preenchimento do PDF |
| `styles.css`, `assets/` | Identidade visual, fontes, marca, PDF em branco e biblioteca local |
| `tools/` | Texto-base da ficha, geração do PDF e sincronização do formulário |

## Executar localmente

Na raiz do repositório, execute `python3 -m http.server 8080` e acesse `http://localhost:8080/`. O site não precisa de uma etapa de compilação para publicar.

## Manter o PDF em branco

Crie um ambiente virtual Python e instale as dependências com `python -m pip install -r tools/requirements.txt`. Com o ambiente ativo, rode os comandos abaixo na raiz.

```sh
python tools/build_pdf.py
python tools/sync_questions.py --pdf build/ficha.pdf --check
```

O primeiro comando gera uma cópia em `build/ficha.pdf`. O segundo verifica o mapeamento web contra essa cópia. Use `tools/questionario-pdf.txt` para editar o texto-base, que usa uma quebra de página ASCII (form feed) entre páginas. Revise o PDF gerado antes de substituir `assets/ficha.pdf`. Se a estrutura do PDF mudar, revise os pontos de início de cada seção em `tools/sync_questions.py`, regenere `questions.js` com `python tools/sync_questions.py` e teste a exportação com dados fictícios.

## Publicação

O GitHub Pages está configurado para publicar a raiz de `main` em HTTPS. Após alterações, confira o resultado em **Actions** e abra os dois endereços publicados. O repositório é público.

## Fluxo de dados

Os campos ficam em memória da página. O site não usa analytics, armazenamento local ou API de coleta. O botão de download gera o PDF localmente. Em navegadores que aceitam arquivos pelo menu de compartilhamento, o botão Compartilhar PDF entrega o arquivo somente após ação do usuário. A escolha do aplicativo e do destinatário acontece nesse menu. Em dispositivos sem esse recurso, o usuário pode anexar o PDF baixado ao aplicativo escolhido.

## Análise de envio direto

| Canal | Implementação possível | Dependências |
| --- | --- | --- |
| E-mail com PDF anexado | Aplicação em HTTPS envia o PDF para um serviço privado, que valida a solicitação e envia o anexo ou uma notificação. | Caixa de destino aprovada, provedor autorizado, credenciais no servidor, proteção contra abuso, definição de acesso e retenção. |
| WhatsApp com confirmação do paciente | Menu de compartilhamento do dispositivo ou envio manual do PDF baixado para o contato verificado da Adriana. | Aplicativo compatível e número autorizado para receber a ficha. |
| WhatsApp automático | Servidor com integração oficial à WhatsApp Business Platform, usando upload de mídia e envio pelo ID do documento. | Conta Business, remetente, número destinatário, permissões e regras de mensagens aplicáveis. |

A configuração atual não inclui envio automático. Como o questionário contém CPF e dados de saúde, antes de qualquer integração, valide com a responsável pelo atendimento o canal, finalidade, aviso de privacidade, acesso e retenção. Mantenha fichas preenchidas, credenciais e registros de pacientes fora do repositório e dos logs do site. Para automatizar o recebimento, a recomendação é guardar a ficha em um ambiente privado e enviar ao destinatário uma notificação sem dados clínicos; avaliar o anexo após a validação do canal.

- [Limites do GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)
- [Perguntas frequentes sobre a LGPD, ANPD](https://www.gov.br/anpd/pt-br/acesso-a-informacao/perguntas-frequentes)
- [API de envio do Gmail](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/send)
- [Envio de documento pelo WhatsApp Cloud API](https://www.postman.com/meta/whatsapp-business-platform/request/zjtbdpz/send-document-message-by-id)
- [Web Share API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Share_API)

As licenças do PDF-Lib, DM Sans e Playfair Display estão em `docs/`.
