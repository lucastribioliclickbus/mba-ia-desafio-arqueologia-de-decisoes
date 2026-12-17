---
status: Superseded
date: 2019-06-03
decision-makers: Juliana Prado, Rafael Lima (CTO)
superseded-by: ADR-006
---

# ADR-005: Envio síncrono dos lembretes por um comando agendado no cron

- **Status:** Superseded
- **Data:** 2019-06-03
- **Relações:**
  - superseded by [ADR-006](ADR-006-fila-redis-com-worker-dedicado.md)

## Contexto e problema

O escopo do MVP incluía "lembrete do atendimento para o paciente por e-mail" (ata do kickoff, seção 1). A mesma ata define o mecanismo em linhas gerais: "Lembretes: comando agendado no cron (detalhes com a Juliana)". Em junho de 2019 o sistema atendia três clínicas.

A pergunta era como disparar e enviar os lembretes.

## Fatores de decisão

- Volume pequeno: três clínicas.

## Opções consideradas

1. **Comando agendado que seleciona e envia os e-mails na mesma execução (síncrono)** (escolhida).

**Needs Input:** as fontes não registram outra forma de envio avaliada em 2019. A única justificativa escrita é a do Rafael: "por enquanto síncrono mesmo, são 3 clínicas".

## Decisão

Comando `lembretes:enviar`, agendado no `app/Console/Kernel.php` para rodar a cada 10 minutos (o cron do servidor chama o `schedule:run` a cada minuto). O comando passa por todas as clínicas, busca os agendamentos das próximas 24 horas sem lembrete, envia o e-mail na hora pelo SMTP configurado no `.env` e grava `lembrete_enviado_em` (`docs/ARQUITETURA.md`, seção Lembretes; commit `2187466`).

A data é a da mensagem em que Juliana anuncia o comando e Rafael aceita o envio síncrono (`contexto/slack/arquitetura.md`, 2019-06-03). O commit é do dia seguinte.

## Consequências

### Positivas

- Nenhuma infraestrutura além do cron. Com três clínicas o comando rodava em cerca de 20 segundos (Juliana, Slack, 2020-02-11).

### Negativas

- O tempo de execução crescia com o número de agendamentos e com a lentidão do SMTP, porque o envio era síncrono e abria "uma conexão smtp por e-mail" (Juliana, 2020-02-11).
- Em 2020-02-10 o comando levou 14 minutos. Como o cron o chama a cada 10 minutos, a execução seguinte começava antes da anterior acabar, as duas pegavam os mesmos agendamentos e pacientes receberam o lembrete duas ou três vezes (Marcos, 2020-02-11).

## Substituição

Substituída pela [ADR-006](ADR-006-fila-redis-com-worker-dedicado.md), em 2020-02-12: o comando passou a só enfileirar, e o envio foi para um worker. O `lembretes:enviar` foi removido em `d79772d`.

## Evidências

- Commits: `2187466`, `4115d91`, `d79772d`.
- Arquivos: `app/Console/Commands/EnviarLembretes.php`, `app/Mail/LembreteConsulta.php`, `app/Console/Kernel.php`.
- Rastros: `contexto/atas/2019-04-02-kickoff-tecnico.md` (seções 1 e 2), `contexto/slack/arquitetura.md` (2019-06-03 e 2020-02-11), `docs/ARQUITETURA.md` (Lembretes).
