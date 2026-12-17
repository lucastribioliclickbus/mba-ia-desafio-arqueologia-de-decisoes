---
status: Superseded
date: 2019-04-02
decision-makers: Rafael Lima (CTO)
consulted: "Needs Input"
superseded-by: ADR-011
---

# ADR-004: Produção hospedada em uma única VPS

- **Status:** Superseded
- **Data:** 2019-04-02
- **Relações:**
  - superseded by [ADR-011](ADR-011-migracao-da-vps-para-a-aws.md)

## Contexto e problema

O MVP precisava de um ambiente de produção para julho de 2019. A ata do kickoff registra o ponto sem discussão, entre os "Outros pontos de stack": "Hospedagem: uma VPS contratada pelo Rafael; ele cuida do servidor e dos backups". Na mesma lista: "Envio de e-mail: SMTP do provedor da VPS por enquanto".

## Fatores de decisão

**Needs Input:** as fontes não registram o que pesou na escolha (custo, prazo, familiaridade ou outro motivo).

## Opções consideradas

1. **Uma VPS contratada e operada pelo Rafael** (escolhida).

**Needs Input:** nenhuma alternativa de hospedagem aparece nas fontes.

## Decisão

Toda a produção numa única VPS: nginx, PHP-FPM, PostgreSQL e o cron no mesmo servidor, com backup diário do banco feito pelo provedor (`docs/ARQUITETURA.md`, seção Infraestrutura). O deploy era feito por SSH com `scripts/deploy.sh` (`48fa4b5`). Quando a fila entrou, em 2020, o worker passou a rodar na mesma VPS sob supervisor (`scripts/supervisor/horalis-worker.conf`, em `e4cf1d5`).

**Needs Input:** o porquê da escolha. Quem pode responder: Rafael Lima.

## Consequências

### Positivas

**Needs Input:** as fontes descrevem o arranjo (um servidor, um script de deploy em `scripts/deploy.sh` e uma pessoa responsável pelo servidor e pelos backups), mas não registram os benefícios observados.

### Negativas

- Em fevereiro de 2020 o Postgres "já fica apertado na VPS de tarde", e o SMTP do provedor da VPS "fica lento de tarde" (`contexto/slack/arquitetura.md`, 2020-02-11 e 2020-02-12). As fontes não registram a causa.
- A operação dependia de uma pessoa: em 2020-05-06 o disco chegou a 85% com dumps antigos, até o Rafael limpar.
- Serviços gerenciados de nuvem ficaram fora de alcance: a fila em SQS foi descartada porque "a gente nem tá na aws" ([ADR-006](ADR-006-fila-redis-com-worker-dedicado.md)).

## Substituição

Substituída pela [ADR-011](ADR-011-migracao-da-vps-para-a-aws.md). A migração para a AWS terminou em 2021-06-04, com desligamento da VPS previsto para o dia 30 daquele mês (Slack, 2021-06-07). Os scripts de deploy da VPS foram removidos em `cad4e26`.

## Evidências

- Commits: `48fa4b5`, `e4cf1d5`, `cad4e26`.
- Arquivos: `scripts/deploy.sh`, `scripts/crontab`, `scripts/supervisor/horalis-worker.conf`.
- Rastros: `contexto/atas/2019-04-02-kickoff-tecnico.md` (seção 2), `docs/ARQUITETURA.md` (Infraestrutura), `contexto/slack/arquitetura.md` (2020-02-11, 2020-02-12, 2020-05-06 e 2021-06-07).
