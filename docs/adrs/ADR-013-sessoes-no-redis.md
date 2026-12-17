---
status: Accepted
date: 2021-08-10
decision-makers: Rafael Lima (CTO)
consulted: Thiago Fonseca, Juliana Prado
depends-on: ADR-006, ADR-011
relates-to: ADR-012
---

# ADR-013: Sessões do painel no Redis

- **Status:** Accepted
- **Data:** 2021-08-10
- **Relações:**
  - depends on [ADR-006](ADR-006-fila-redis-com-worker-dedicado.md)
  - depends on [ADR-011](ADR-011-migracao-da-vps-para-a-aws.md)
  - relates to [ADR-012](ADR-012-anexos-no-s3-com-url-pre-assinada.md)

## Contexto e problema

No mesmo incidente dos anexos ([ADR-012](ADR-012-anexos-no-s3-com-url-pre-assinada.md)), com a segunda instância da aplicação atrás do balanceador, havia "gente sendo deslogada do nada" (Thiago). Juliana explicou: "sessão também tá em arquivo, storage/framework/sessions. trocou de instância, perdeu a sessão" (`contexto/slack/arquitetura.md`, 2021-08-10). Era a configuração descrita no `docs/ARQUITETURA.md` de 2019: "a sessão é a padrão do Laravel, em arquivo".

A pergunta era onde guardar as sessões para que qualquer instância as reconhecesse.

## Fatores de decisão

- Rodar mais de uma instância sem deslogar os usuários.
- Reaproveitar a infraestrutura existente: o Redis já usado pela fila ([ADR-006](ADR-006-fila-redis-com-worker-dedicado.md)), gerenciado no ElastiCache desde a migração para a AWS ([ADR-011](ADR-011-migracao-da-vps-para-a-aws.md)).

## Opções consideradas

1. **Manter a sessão em arquivo local.** Incompatível com mais de uma instância: é a causa do problema.
2. **Sessão no Redis que já existe.**

**Needs Input:** não há registro de outras alternativas avaliadas para guardar as sessões.

## Decisão

Opção 2. Rafael: "no mesmo movimento a sessão vai pro Redis, que a gente já tem no ElastiCache" e "sessão é só SESSION_DRIVER=redis, usa a conexão que já existe".

Implementação: `4e96d46` (2021-08-17) muda `SESSION_DRIVER` para `redis`. O mesmo commit muda `CACHE_DRIVER` de `file` para `redis`, o que a conversa não menciona.

**Needs Input:** por que o cache foi para o Redis no mesmo commit e se isso foi decidido junto.

## Consequências

### Positivas

- Login preservado ao alternar entre instâncias: duas instâncias de volta no balanceador e testes alternando instância sem problema em 2021-08-18 (Slack).
- Nenhum componente novo: a mudança é de configuração, sobre uma conexão que já existia.

### Negativas

**Needs Input:** as fontes não registram efeitos negativos observados. O efeito estrutural verificável no código é que sessão, cache e fila passam a depender do mesmo Redis (`config/session.php`, `config/cache.php`, `config/queue.php`). O README do projeto em 2025 descreve o serviço como "redis: filas, cache e sessão" (commit `dafd64b`).

## Evidências

- Commits: `4e96d46`, `dafd64b`.
- Arquivos: `config/session.php`, `config/cache.php`, `config/queue.php`, `.env.example`.
- Rastros: `contexto/slack/arquitetura.md` (2021-08-10 a 2021-08-18), `docs/ARQUITETURA.md` (Autenticação, estado anterior).
