---
status: Accepted
date: 2020-02-12
decision-makers: Rafael Lima (CTO), Marcos Teixeira, Juliana Prado
supersedes: ADR-005
---

# ADR-006: Fila no Redis com worker dedicado para o envio de lembretes

- **Status:** Accepted
- **Data:** 2020-02-12
- **Relações:**
  - supersedes [ADR-005](ADR-005-lembretes-sincronos-por-comando-agendado.md)

## Contexto e problema

Em fevereiro de 2020 a Clínica Movimento reclamou que pacientes recebiam o lembrete duas ou três vezes. O `lembretes:enviar` ([ADR-005](ADR-005-lembretes-sincronos-por-comando-agendado.md)) tinha levado 14 minutos para rodar e se sobrepunha à execução seguinte, agendada a cada 10 minutos. O envio era síncrono, com uma conexão SMTP por e-mail, e o SMTP da VPS ficava lento à tarde (`contexto/slack/arquitetura.md`, 2020-02-11).

A pergunta era como acabar com a duplicação sem atrasar os lembretes.

## Fatores de decisão

- Eliminar lembretes duplicados.
- Não atrasar os lembretes: o paliativo de só evitar a sobreposição faria a execução seguinte pular.
- Não pesar no Postgres, que "já fica apertado na VPS de tarde".
- Não depender de uma conta na AWS só para ter fila.

## Opções consideradas

1. **Só `withoutOverlapping` no agendamento.** Resolve a duplicação, mas a execução seguinte pula e os lembretes atrasam (Juliana). Entrou junto com a solução, não sozinho.
2. **Fila com driver `database`.** É a mais fácil, porque não exige subir nada novo, só a tabela `jobs` (Marcos). Descartada: o worker fica fazendo polling e lock na tabela, o que pesaria no Postgres, e havia a dúvida de em qual schema a tabela ficaria (Rafael).
3. **Fila no SQS.** Descartada: "a gente nem tá na aws" (Juliana). Rafael: "não vou abrir conta na aws só pra ter fila. se um dia a gente for pra lá a gente revê".
4. **Fila no Redis com worker em contêiner separado** (Marcos). Juliana: "redis eu topo, é leve".

## Decisão

Opção 4, fechada pelo Rafael em 2020-02-12: "redis + worker dedicado". O comando passa a se chamar `lembretes:enfileirar` e só seleciona o que tem que sair, despachando um job por lembrete. O job `EnviarLembreteAgendamento` vai para a fila `notificacoes`, separada da `default` "pq vai ter outras coisas lá". O `withoutOverlapping` entra junto. Para não despachar o mesmo lembrete duas vezes, há uma trava no cache por agendamento. Juliana apontou a necessidade, Marcos sugeriu o lock no cache, e o commit `8142e75` é da Juliana.

Implementação: `e4cf1d5` (Redis e worker no compose e na VPS), `2fb26b9` (job), `d79772d` (`lembretes:enviar` vira `lembretes:enfileirar` com `withoutOverlapping`), `6252025` (tabela `failed_jobs`) e `8142e75` (trava contra duplicado).

## Consequências

### Positivas

- Depois do deploy de 2020-02-17 o `lembretes:enfileirar` passou a rodar em 3 segundos, e no dia seguinte não havia reclamação de duplicado (Slack, 2020-02-17 e 2020-02-18).
- Os jobs ficam guardados e podem ser reprocessados. No incidente de 2022-04-12, os jobs de lembrete "ficaram no Redis e puderam ser reprocessados", e os que falharam foram reenviados com `queue:retry` ([postmortem](../postmortems/2022-04-12-deploy-travado.md)).
- O job virou o ponto onde os canais de envio passaram a ser plugados ([ADR-007](ADR-007-interface-de-canal-para-lembretes.md)).

### Negativas

- Dois componentes novos para operar: o Redis e o processo worker, que precisa ser reiniciado se cair. Em 2020 isso era feito por supervisor (`scripts/supervisor/horalis-worker.conf`; Slack, 2020-02-17). Hoje é o contêiner `worker` do compose.
- A configuração de tempo do job e do worker passou a importar. Em 2024-03-11, com o Twilio instável, o job tinha `timeout` de 120 s e 5 tentativas, e o worker tinha o timeout padrão de 60 s. O worker matava o job, ele voltava para a fila e às vezes o SMS já tinha saído, gerando repetidos. A correção foi `timeout = 30`, `tries = 3`, backoff de 30, 120 e 300 s no job e `--tries=3 --timeout=60` no worker (`83763e2`; Slack, 2024-03-12).
- A deduplicação depende do cache: `Cache::add` com validade de uma hora em `app/Console/Commands/EnfileirarLembretes.php`.

## Mais informações

Rafael deixou o SQS condicionado a uma ida à AWS. A migração aconteceu em 2021, e a fila continuou no Redis, agora no ElastiCache. As fontes não registram se o SQS foi reavaliado (ver o Needs Input da [ADR-011](ADR-011-migracao-da-vps-para-a-aws.md)).

## Evidências

- Commits: `e4cf1d5`, `2fb26b9`, `d79772d`, `6252025`, `8142e75`, `83763e2`.
- Arquivos: `app/Jobs/EnviarLembreteAgendamento.php`, `app/Console/Commands/EnfileirarLembretes.php`, `app/Console/Kernel.php`, `config/queue.php`, `docker-compose.yml` (serviço `worker`).
- Rastros: `contexto/slack/arquitetura.md` (2020-02-11 a 2020-02-18 e 2024-03-12), `docs/postmortems/2022-04-12-deploy-travado.md`.
