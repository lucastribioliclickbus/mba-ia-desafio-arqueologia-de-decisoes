---
status: Accepted
date: 2020-03-10
decision-makers: Rafael Lima (CTO)
consulted: Helena Duarte (CEO), Juliana Prado, Marcos Teixeira
depends-on: ADR-006
---

# ADR-007: Interface de canal para o envio de lembretes (`CanalLembrete`)

- **Status:** Accepted
- **Data:** 2020-03-10
- **Relações:**
  - depends on [ADR-006](ADR-006-fila-redis-com-worker-dedicado.md)

## Contexto e problema

Em 2020-03-10 o time decidiu passar a mandar os lembretes por SMS ([ADR-008](ADR-008-sms-via-twilio-para-lembretes.md)). Na mesma conversa, Helena pediu: "e um dia vai ter WhatsApp, deixa preparado" (`contexto/slack/arquitetura.md`).

O envio acontecia dentro do job `EnviarLembreteAgendamento` ([ADR-006](ADR-006-fila-redis-com-worker-dedicado.md)), que chamava o e-mail diretamente (`Mail::to(...)`). A pergunta era como acrescentar um canal agora e outros depois sem reescrever o job a cada vez.

## Fatores de decisão

- Entrada imediata do SMS.
- Pedido explícito de deixar o sistema preparado para o WhatsApp.

## Opções consideradas

1. **O job chama o provedor de SMS diretamente**, como já fazia com o e-mail.
2. **Uma interface de canal**, com uma implementação por canal, injetada no job.

**Needs Input:** as fontes não registram outras formas de abstração avaliadas além dessas duas.

## Decisão

Opção 2, nas palavras do Rafael: "o job não chama o Twilio direto. cria uma interface `CanalLembrete` com `enviar($paciente, $mensagem)`, e o e-mail vira só uma implementação dela. o SMS é outra implementação. quando vier whatsapp é só mais uma".

Implementação no mesmo dia (`850b301`): `app/Lembretes/CanalLembrete.php`, `app/Lembretes/Canais/EmailCanal.php`, job recebendo `CanalLembrete` por injeção e montando a mensagem em texto. A escolha da implementação fica no container de serviços (`app/Providers/AppServiceProvider.php`).

## Consequências

### Positivas

- Em 2023 o WhatsApp entrou "como mais uma implementação do `CanalLembrete`, com uma cadeia que tenta o whatsapp e cai pro sms. quase não mexemos no job" (Marcos). Juliana: "a interface de 2020 se pagou" (`contexto/slack/geral.md`, 2023-09-12; [ADR-016](ADR-016-whatsapp-como-canal-principal-com-fallback-sms.md)).
- A interface permitiu um canal de log para desenvolvimento, que embrulha o canal real sem enviar nada (`8e6ba6a`, `app/Lembretes/Canais/LogCanal.php`), e o teste do canal de SMS isolado (`4c4d6a8`).

### Negativas

- O contrato precisou crescer quando a regra de envio passou a depender do paciente: em 2023 a interface ganhou `aceita(Paciente)` para respeitar o opt-in de WhatsApp, e todas as implementações tiveram de ser alteradas (`16d93d2`).
- A mensagem é um texto único (`enviar($paciente, $mensagem)`). O canal de WhatsApp manda esse texto inteiro como um único parâmetro do template (`app/Lembretes/Canais/WhatsAppCloud.php`).

## Evidências

- Commits: `850b301`, `8e6ba6a`, `4c4d6a8`, `16d93d2`.
- Arquivos: `app/Lembretes/CanalLembrete.php`, `app/Lembretes/Canais/EmailCanal.php`, `app/Lembretes/Canais/LogCanal.php`, `app/Jobs/EnviarLembreteAgendamento.php`, `app/Providers/AppServiceProvider.php`.
- Rastros: `contexto/slack/arquitetura.md` (2020-03-10), `contexto/slack/geral.md` (2023-09-12).
