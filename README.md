# Adriana Barros Nutricionista

Site estático em português. A página inicial apresenta a identidade da Adriana e leva à página da ficha em `/ficha/`, com seis etapas e uma tela de revisão. Cada pergunta e opção corresponde a um campo do PDF aprovado. O PDF preenchido é gerado no navegador, preserva o modelo A4 de oito páginas e continua editável.

## Executar localmente

Na pasta do `index.html`, execute `python3 -m http.server 8080` e acesse `http://localhost:8080`. O site também funciona sob o caminho de um repositório de projeto e usa fontes e scripts locais.

## GitHub

Destino solicitado: conta pessoal `diegomdiniz`. Nome sugerido para o novo repositório: `abnutri`. O repositório deve conter somente o código, a marca autorizada e o PDF em branco. Para a versão local em GitHub Pages, publique a raiz da branch principal e habilite HTTPS. Confira as regras do GitHub Pages antes de ativar qualquer fluxo que transmita respostas.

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
