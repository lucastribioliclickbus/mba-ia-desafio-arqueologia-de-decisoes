---
status: Accepted
date: 2019-04-01
decision-makers: Rafael Lima (CTO)
consulted: "Needs Input"
---

# ADR-002: PostgreSQL como banco de dados

- **Status:** Accepted
- **Data:** 2019-04-01
- **Relações:** nenhuma

## Contexto e problema

O MVP precisava de um banco relacional para agenda, pacientes e usuários. A ata do kickoff de 2019-04-02 não traz discussão sobre o banco. Ele aparece só na lista "Outros pontos de stack", já resolvido: "Banco: Postgres (o Rafael já deixou configurado)".

O commit inicial `c5c258b`, de 2019-04-01, já configura o PostgreSQL: `DB_CONNECTION=pgsql` no `.env.example` e `pgsql` como conexão padrão em `config/database.php`. A data desta ADR é a desse commit, o primeiro registro da escolha.

## Fatores de decisão

**Needs Input:** as fontes não registram o que pesou na escolha. A ata diz apenas que o Rafael já tinha deixado o banco configurado.

## Opções consideradas

1. **PostgreSQL** (escolhida).

**Needs Input:** nenhuma alternativa aparece nas fontes. Não se sabe se outros bancos foram considerados.

## Decisão

PostgreSQL como banco único da aplicação, configurado pelo Rafael antes do kickoff.

**Needs Input:** o porquê da escolha. A pasta `contexto/LEIA-ME.md` avisa que há decisões que "aparecem só depois de tomadas, sem a discussão que levou até elas", e esta é uma delas. Quem pode responder: Rafael Lima (saiu em 2024-06-28 e disse no Slack estar "a um zap de distância").

## Consequências

### Positivas

- O isolamento de 2019 foi construído com schemas e `search_path` do PostgreSQL ([ADR-003](ADR-003-isolamento-por-schema-por-clinica.md)). Em 2022, o Row Level Security do PostgreSQL entrou entre as opções de tenancy, ainda que descartado (ata de 2022-05-20).
- O motor nunca foi trocado. Só a versão subiu: 13 (`ea99585`), 15 (`3962b4f`) e 16 (`c83bd4a`). Em produção o banco passou a ser o RDS gerenciado da AWS ([postmortem de 2022](../postmortems/2022-04-12-deploy-travado.md)).

### Negativas

**Needs Input:** as fontes não registram custos ou problemas atribuídos à escolha do PostgreSQL. As limitações de banco que aparecem nos rastros, como o limite de conexões do RDS em 2022, são da instância e do modelo de tenancy, não do motor.

## Evidências

- Commits: `c5c258b`, `ea99585`, `3962b4f`, `c83bd4a`.
- Arquivos: `.env.example`, `config/database.php`, `docker-compose.yml` (serviço `postgres`).
- Rastros: `contexto/atas/2019-04-02-kickoff-tecnico.md` (seção 2, "Outros pontos de stack"), `contexto/atas/2022-05-20-reuniao-tenancy.md`, `docs/ARQUITETURA.md` (Banco de dados e clínicas).
