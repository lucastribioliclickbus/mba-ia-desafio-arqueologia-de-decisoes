---
status: Superseded
date: 2019-04-02
decision-makers: Rafael Lima (CTO), Juliana Prado, Helena Duarte (CEO)
consulted: advogado da empresa (Dr. Otávio), por meio da Helena
depends-on: ADR-002
superseded-by: ADR-015
---

# ADR-003: Isolamento dos dados por um schema por clínica

- **Status:** Superseded
- **Data:** 2019-04-02
- **Relações:**
  - depends on [ADR-002](ADR-002-postgresql-como-banco-de-dados.md)
  - superseded by [ADR-015](ADR-015-schema-unico-com-tenant-id.md)

## Contexto e problema

O sistema guarda dados de saúde de pacientes, que a LGPD trata como dados sensíveis. O advogado da empresa recomendou que os dados de cada clínica ficassem isolados "da forma mais forte que for viável, para que um erro de programação não exponha pacientes de uma clínica para outra" (ata do kickoff, seção 3).

A pergunta era como separar os dados das clínicas no mesmo sistema.

## Fatores de decisão

- Orientação jurídica: isolamento o mais forte possível por causa da LGPD.
- Um erro de programação (uma consulta sem filtro) não pode mostrar dados de outra clínica.

## Opções consideradas

1. **Um schema por clínica** no mesmo banco (`clinica_<slug>`), com as mesmas tabelas em cada um.
2. **Banco único com coluna `clinica_id`** em cada tabela, filtrando nas consultas.

## Decisão

Opção 1. A opção 2 foi descartada "pelo risco de vazamento de dados entre clínicas: basta uma consulta sem o filtro para mostrar dados de outra clínica" (ata do kickoff).

Implementação:

- `3b304c1` cria a tabela `tenants` com o nome do schema de cada clínica e o `GerenciadorSchemas`;
- `7a4da6a` move as migrations da clínica para `database/migrations/tenant` e cria o middleware `DefinirSchemaTenant`, que troca o `search_path` para `clinica_<slug>, public`;
- `797ec44` cria o `tenants:migrate`, que roda as migrations da clínica em cada schema;
- `47031f4` cria o `tenants:criar`, que cria a clínica, o schema e o usuário admin.

No schema `public` ficavam só `tenants` e `users` (`docs/ARQUITETURA.md`).

## Consequências

### Positivas

- Uma consulta esquecida não enxergava outra clínica, que era o objetivo. A DPO descreveu em 2022 essa proteção como algo que "hoje vem 'de graça' pela separação" (`contexto/emails/2022-05-03-dpo-criptografia.md`).

### Negativas

- Rafael já previa no kickoff a necessidade de rodar as migrations em todos os schemas e de criar um schema por clínica nova.
- Toda migration de tabela da clínica precisava ir para `database/migrations/tenant`. Se fosse para a pasta normal, "a tabela é criada só no `public` e a tela quebra" (`docs/ARQUITETURA.md`).
- Código fora da requisição precisava trocar de schema: o job de lembrete recebia o id da clínica e chamava `GerenciadorSchemas::usar()` antes de ler o agendamento (`2fb26b9`). Na API, como a tabela de tokens ficava no schema da clínica, o app passou a mandar o slug no login e no header `X-Clinica` (Slack, 2021-02-18).
- O tempo de migration cresceu com o número de clínicas. Com cerca de 60 clínicas em 2020, uma migration parecida levava uns 10 minutos. Em 2022-04-12, com 380 schemas, o `tenants:migrate` levou cerca de 5h30, e as clínicas ainda não migradas ficaram com erro 500 no painel, no app e nos lembretes ([postmortem](../postmortems/2022-04-12-deploy-travado.md)).

## Substituição

Substituída pela [ADR-015](ADR-015-schema-unico-com-tenant-id.md), decidida na reunião de 2022-05-20. O schema por clínica foi removido do código em `827b1b7` (2022-06-28).

## Evidências

- Commits: `3b304c1`, `7a4da6a`, `797ec44`, `47031f4`, `2fb26b9`, `827b1b7`.
- Arquivos: `app/Tenancy/GerenciadorSchemas.php`, `app/Http/Middleware/DefinirSchemaTenant.php`, `app/Console/Commands/TenantsMigrate.php`, `app/Console/Commands/CriarTenant.php`, `database/migrations/2019_05_06_140000_create_tenants_table.php`.
- Rastros: `contexto/atas/2019-04-02-kickoff-tecnico.md` (seção 3), `docs/ARQUITETURA.md` (Banco de dados e clínicas), `contexto/slack/arquitetura.md` (2019-05-14 e 2021-02-18), `docs/postmortems/2022-04-12-deploy-travado.md`.
