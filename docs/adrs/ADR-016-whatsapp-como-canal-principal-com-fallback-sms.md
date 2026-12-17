---
status: Accepted
date: 2023-09-12
decision-makers: Rafael Lima (CTO), Marcos Teixeira, Juliana Prado
consulted: Helena Duarte (CEO), Beatriz Nogueira
amends: ADR-008
depends-on: ADR-007
---

# ADR-016: WhatsApp pela Cloud API da Meta como canal principal dos lembretes, com fallback para SMS

- **Status:** Accepted
- **Data:** 2023-09-12
- **Relações:**
  - amends [ADR-008](ADR-008-sms-via-twilio-para-lembretes.md)
  - depends on [ADR-007](ADR-007-interface-de-canal-para-lembretes.md)

## Contexto e problema

Desde 2020 os lembretes saíam por SMS ([ADR-008](ADR-008-sms-via-twilio-para-lembretes.md)), e as clínicas pediam WhatsApp. Helena: "eu peço isso desde 2020". Num piloto com 40 clínicas em julho e agosto de 2023, as faltas caíram de 18% para 11% (`contexto/slack/geral.md`, 2023-09-12).

A pergunta era se o WhatsApp viraria o canal de todas as clínicas, como integrar e o que fazer com quem não pode receber por ele.

## Fatores de decisão

- Faltas: 18% com SMS contra 11% com WhatsApp no piloto.
- Custo e leitura: SMS "é caro por mensagem e paciente lê muito menos que whatsapp" (Rafael).
- Não pôr mais um intermediário guardando dado de paciente.
- Consentimento: só enviar WhatsApp a quem aceitou.

## Opções consideradas

1. **Continuar só no SMS.** Thiago perguntou por que não, "já que funcionava". Rafael: "o SMS é o 18% do piloto".
2. **WhatsApp por um BSP** (provedor intermediário), que Thiago achava "o caminho mais comum". Juliana: "olhamos dois BSPs. cobram por mensagem em cima do que a meta já cobra, e seria mais um intermediário guardando dado de paciente".
3. **WhatsApp direto pela Cloud API da Meta.** Rafael: "ficou simples: template aprovado no gerenciador da Meta e uma chamada HTTP por lembrete".

## Decisão

Opção 3, anunciada pelo Rafael em 2023-09-12: "a partir de hoje o WhatsApp é o canal principal dos lembretes em todas as clínicas. SMS fica de fallback". O WhatsApp só vai para paciente com `aceita_whatsapp` marcado. Sem aceite, ou se a mensagem falhar, sai SMS como antes.

Implementação:

- `174d1ba`: canal `WhatsAppCloud`, que chama a Graph API com um template;
- `e1dc55f`: opt-in de WhatsApp no cadastro do paciente, no painel;
- `16d93d2`: `CanalComFallback` e `FabricaDeCanais`, com a cadeia fixa `['whatsapp', 'sms']` em `config/lembretes.php` no lugar do canal único do `.env`, e `aceita()` acrescentado à interface;
- `0e38e8f`: testes do fallback.

Entrou "como mais uma implementação do `CanalLembrete` [...] quase não mexemos no job" (Marcos), aproveitando a [ADR-007](ADR-007-interface-de-canal-para-lembretes.md).

**Sobre a data.** Os commits do canal (`174d1ba`, 2023-09-05) e do opt-in (`e1dc55f`, 2023-09-06) vieram antes, mas só constroem a capacidade de enviar por WhatsApp. A decisão registrada aqui, de tornar o WhatsApp o canal principal de todas as clínicas com o SMS como fallback, é a do anúncio de 2023-09-12, que coincide com o commit que liga a cadeia (`16d93d2`).

## Consequências

### Positivas

- Faltas menores no piloto (18% para 11%). Rafael autorizou divulgar os números desde que como resultado "nas clínicas do piloto". No dia seguinte, a Helena disse que o post no LinkedIn já tinha trazido três clínicas pedindo demonstração (2023-09-13).
- Nenhum intermediário extra com dados de paciente, e sem a cobrança adicional dos BSPs.
- O SMS segue como rede de segurança para quem não aceitou WhatsApp e para falhas de envio (`app/Lembretes/CanalComFallback.php`).

### Negativas

- Dependência da Meta: o envio usa template aprovado no gerenciador da Meta (`WHATSAPP_TEMPLATE` e versão da Graph API em `config/lembretes.php`).
- Dois provedores para manter, com credenciais próprias: Meta e Twilio.
- O opt-in passou a existir só no cadastro do painel. No app ele entraria "na próxima versão" (Beatriz).
- A cadeia de canais virou configuração fixa em código, igual para todas as clínicas.
- Com a fábrica de canais, o canal de e-mail deixou de ser alcançável: a fábrica só conhece `whatsapp` e `sms`. A classe ficou sem uso até ser removida em `5b4aca3` (2023-12-05).

## Needs Input

- Como o piloto de julho e agosto foi executado: os commits do canal de WhatsApp começam em 2023-09-05, depois do piloto, e o histórico não mostra o código usado nele.
- Custo por mensagem da Meta comparado ao do Twilio, e quais BSPs foram avaliados.
- Se o opt-in pelo app chegou a ser entregue. Não há endpoint para isso em `routes/api.php` no HEAD.

## Evidências

- Commits: `174d1ba`, `e1dc55f`, `16d93d2`, `0e38e8f`, `5b4aca3`.
- Arquivos: `app/Lembretes/Canais/WhatsAppCloud.php`, `app/Lembretes/CanalComFallback.php`, `app/Lembretes/FabricaDeCanais.php`, `config/lembretes.php`, `database/migrations/2023_09_06_104000_add_aceita_whatsapp_to_pacientes_table.php`, `routes/api.php`.
- Rastros: `contexto/slack/geral.md` (2023-09-12 e 2023-09-13), `contexto/slack/arquitetura.md` (2020-03-10).
