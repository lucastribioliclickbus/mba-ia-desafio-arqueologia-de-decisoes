---
status: Accepted
date: 2020-03-10
decision-makers: Rafael Lima (CTO), Helena Duarte (CEO)
consulted: Juliana Prado, Marcos Teixeira
depends-on: ADR-007
amended-by: ADR-016
---

# ADR-008: SMS via Twilio como canal dos lembretes

- **Status:** Accepted
- **Data:** 2020-03-10
- **Relações:**
  - depends on [ADR-007](ADR-007-interface-de-canal-para-lembretes.md)
  - amended by [ADR-016](ADR-016-whatsapp-como-canal-principal-com-fallback-sms.md)

## Contexto e problema

Em 2020-03-10 a Helena relatou que seis clínicas diziam a mesma coisa: "paciente não lê e-mail". A Odonto Vila Mariana mediu as faltas, que subiram para 22% em fevereiro. As clínicas pediam SMS, e muitas pediam WhatsApp (`contexto/slack/arquitetura.md`).

A pergunta era por qual canal mandar os lembretes para reduzir as faltas.

## Fatores de decisão

- Reduzir faltas: o lembrete por e-mail não estava sendo lido.
- Rapidez de entrega: o WhatsApp oficial era "bem burocrático"; SMS "dá pra fazer rápido" (Juliana).
- Não construir infraestrutura própria de envio: "provedor externo, não vou inventar nada" (Rafael).

## Opções consideradas

1. **Continuar só no e-mail, melhorando texto e horário** (por exemplo, 24 h e 2 h antes), proposta do Marcos. Descartada: "o paciente não abre o e-mail, não é questão de horário" (Helena), e Rafael concordou.
2. **WhatsApp.** Pedido por muitas clínicas, mas burocrático naquele momento (Juliana). Ficou para depois, com o pedido da Helena de "deixar preparado".
3. **SMS por um provedor externo, o Twilio**, que tinha "API simples e tem número brasileiro" (Rafael).

**Needs Input:** as fontes não mostram outros provedores de SMS comparados ao Twilio. O custo por SMS ficou numa planilha ("uns centavos, te mando a planilha", Marcos) que não está entre os rastros.

## Decisão

Opção 3: "vamos de SMS" (Rafael). Na mesma conversa ficou decidido que o canal seria único para todas as clínicas, configurado no `.env` ("por enquanto simples: um canal pra todo mundo"). O SMS é uma implementação da interface da [ADR-007](ADR-007-interface-de-canal-para-lembretes.md).

Implementação: `8aad430` (canal `SmsTwilio`) e `ecca671` (`LEMBRETES_CANAL=sms` como padrão). O SMS foi ao ar nas três parceiras em 2020-03-16. O plano era estender às demais na semana seguinte se não aparecesse problema, e não há registro de quando isso aconteceu.

## Consequências

### Positivas

- O canal passou a ser um que o paciente recebe no celular, atendendo o pedido das clínicas.

**Needs Input:** as fontes não registram o efeito do SMS sobre as faltas em 2020. O único número posterior é de 2023: 18% de faltas com SMS contra 11% com WhatsApp no piloto de 40 clínicas (`contexto/slack/geral.md`, 2023-09-12).

### Negativas

- Custo por mensagem: em 2023 Rafael resumiu o SMS como "caro por mensagem e paciente lê muito menos que whatsapp".
- Dependência de um provedor externo. Em 2024-03-11 o Twilio ficou instável, com timeouts seguidos, e houve jobs de lembrete presos e repetidos (Slack, 2024-03-12).
- Telefones sem DDD quebravam o envio até a normalização em formato E.164 (`13eb367`, `app/Lembretes/Telefone.php`).

## Emenda

Emendada pela [ADR-016](ADR-016-whatsapp-como-canal-principal-com-fallback-sms.md) em 2023-09-12: o WhatsApp passou a ser o canal principal e o SMS virou fallback, usado quando o paciente não tem opt-in de WhatsApp ou quando a mensagem falha. O canal único configurado no `.env` deu lugar a uma cadeia fixa em `config/lembretes.php`.

## Evidências

- Commits: `8aad430`, `ecca671`, `13eb367`.
- Arquivos: `app/Lembretes/Canais/SmsTwilio.php`, `app/Lembretes/Telefone.php`, `config/lembretes.php`.
- Rastros: `contexto/slack/arquitetura.md` (2020-03-10 a 2020-03-16 e 2024-03-12), `contexto/slack/geral.md` (2023-09-12).
