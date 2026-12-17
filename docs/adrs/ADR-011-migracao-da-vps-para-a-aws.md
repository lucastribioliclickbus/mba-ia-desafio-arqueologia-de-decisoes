---
status: Accepted
date: 2021-06-07
decision-makers: "Needs Input (o registro é do Rafael Lima, CTO)"
supersedes: ADR-004
relates-to: ADR-006
---

# ADR-011: Migração da produção da VPS para a AWS

- **Status:** Accepted
- **Data:** 2021-06-07
- **Relações:**
  - supersedes [ADR-004](ADR-004-hospedagem-em-vps-unica.md)
  - relates to [ADR-006](ADR-006-fila-redis-com-worker-dedicado.md)

## Contexto e problema

Desde 2019 a produção rodava numa única VPS ([ADR-004](ADR-004-hospedagem-em-vps-unica.md)). Em 2020 os rastros registram limites dessa hospedagem: Postgres "apertado na VPS de tarde", SMTP lento, disco a 85%. Em 2020, ao descartar o SQS, Rafael disse: "se um dia a gente for pra lá a gente revê" ([ADR-006](ADR-006-fila-redis-com-worker-dedicado.md)).

A decisão de migrar só aparece nas fontes **depois de executada**. Em 2021-06-07 Rafael escreve no `#arquitetura`: "pra registrar aqui: a migração da VPS pra AWS terminou na sexta. RDS, ElastiCache, aplicação e worker rodando lá. a VPS desliga dia 30".

**Needs Input:** o problema que motivou a migração. Os limites da VPS citados acima são contexto, não motivo declarado: nenhuma fonte liga um ao outro.

## Fatores de decisão

**Needs Input:** as fontes não registram os critérios (custo, escala, disponibilidade, serviços gerenciados, exigência de cliente ou outro).

## Opções consideradas

1. **AWS com serviços gerenciados** (escolhida, segundo o resultado registrado).

**Needs Input:** não há registro de outros provedores ou formatos avaliados, nem de quando e por quem a decisão foi tomada.

## Decisão

O que as fontes provam é o resultado. A produção passou a rodar na AWS, com PostgreSQL no RDS, Redis no ElastiCache, a aplicação e o worker em contêineres (Slack, 2021-06-07). Em 2022 a infraestrutura era RDS com uma instância, duas instâncias da aplicação atrás de um balanceador, um contêiner de worker, ElastiCache para fila e sessões, Sentry, e deploy feito por pipeline ([postmortem](../postmortems/2022-04-12-deploy-travado.md), seção Contexto da infraestrutura).

Commits ligados à mudança:

- `69b2887` (2021-05-11): "configuração para rodar atrás do load balancer". `TrustProxies` passa a confiar em qualquer proxy (`'*'`), e o `.env.example` troca `LOG_CHANNEL=daily` por `LOG_CHANNEL=stderr`. Essa confiança em qualquer proxy foi desfeita depois, no upgrade para Laravel 10 (`40d1dc9`), sem registro de motivo;
- `cad4e26` (2021-06-08): remove o script de deploy, o crontab e a configuração de supervisor da VPS;
- `d93c79b` (2021-06-15): scheduler em contêiner próprio (`schedule:work`), no lugar do crontab da VPS;
- `3f8c39d` (2021-06-22): rota de health check (`/health`).

A data desta ADR é a do registro no Slack, a primeira fonte que nomeia a decisão. O commit de 2021-05-11 mostra que a preparação começou antes, mas não diz para onde.

## Consequências

### Positivas

- O banco gerenciado tem criptografia de disco ativada (e-mail da DPO, `contexto/emails/2022-05-03-dpo-criptografia.md`).
- A aplicação passou a poder rodar em mais de uma instância atrás do balanceador. A primeira tentativa, em 2021-08-09, falhou por causa do estado em disco local (ver Negativas). A segunda instância só ficou estável em 2021-08-18, depois que anexos e sessões saíram do disco ([ADR-012](ADR-012-anexos-no-s3-com-url-pre-assinada.md), [ADR-013](ADR-013-sessoes-no-redis.md)).
- Recursos da AWS ficaram disponíveis para decisões seguintes: o bucket S3 com papel de acesso restrito para os anexos (Slack, 2021-08-10).

### Negativas

- O estado guardado no disco local da aplicação deixou de funcionar com mais de uma instância: anexos "sumindo" e usuários deslogados em 2021-08-10, até a segunda instância ser retirada e o problema resolvido (Slack, 2021-08-10 a 2021-08-18).
- O limite de conexões do RDS "já é uma preocupação hoje" em 2022 (ata de 2022-05-20).
- Manutenções do serviço gerenciado trazem janelas de indisponibilidade: "atualização do RDS agendada pra quinta 22h, uns 10 min de indisponibilidade" (Slack, 2024-02-07).

## Needs Input

- Motivo, critérios, alternativas, data da decisão e decisores.
- Se o SQS, que o Rafael condicionou à ida para a AWS, foi reavaliado. A fila continuou no Redis, agora no ElastiCache.
- Motivo de separar o scheduler num contêiner próprio (`d93c79b`): o commit não tem descrição e nenhum rastro o comenta.
- Onde está a definição da infraestrutura de produção: não há infraestrutura como código neste repositório.
- Se a remoção do `'*'` do `TrustProxies` em `40d1dc9` foi intencional, e como a produção trata hoje os cabeçalhos do balanceador.

Quem pode responder: Rafael Lima e Thiago Fonseca, que entrou em 2021-06-07 para cuidar de infraestrutura.

## Evidências

- Commits: `69b2887`, `cad4e26`, `d93c79b`, `3f8c39d`, `40d1dc9`.
- Arquivos: `app/Http/Middleware/TrustProxies.php`, `.env.example`, `docker-compose.yml` (serviços `worker` e `scheduler`), `routes/web.php`.
- Rastros: `contexto/slack/arquitetura.md` (2020-02-12, 2021-06-07, 2021-08-10 e 2024-02-07), `docs/postmortems/2022-04-12-deploy-travado.md`, `contexto/emails/2022-05-03-dpo-criptografia.md`, `contexto/atas/2022-05-20-reuniao-tenancy.md`.
