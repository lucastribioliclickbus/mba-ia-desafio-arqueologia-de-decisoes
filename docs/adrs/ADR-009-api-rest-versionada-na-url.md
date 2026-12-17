---
status: Accepted
date: 2021-02-17
decision-makers: Rafael Lima (CTO), Beatriz Nogueira
consulted: Marcos Teixeira, Juliana Prado
depends-on: ADR-001
---

# ADR-009: API REST versionada na URL (`/api/v1`), dentro do monólito, para o app do paciente

- **Status:** Accepted
- **Data:** 2021-02-17
- **Relações:**
  - depends on [ADR-001](ADR-001-monolito-laravel-com-telas-blade.md)

## Contexto e problema

Em fevereiro de 2021 Rafael e Beatriz fecharam o escopo da primeira versão do app do paciente: ver horários livres, marcar, ver os agendamentos e cancelar. Até então tudo era Blade ([ADR-001](ADR-001-monolito-laravel-com-telas-blade.md)), e o app precisaria de uma API.

O app é distribuído pelas lojas, e não dá para forçar a atualização: "tem paciente que vai ficar meses com a versão velha instalada" (Beatriz, `contexto/slack/arquitetura.md`, 2021-02-17).

A pergunta era onde a API moraria, em que estilo e como evoluir o contrato sem quebrar versões antigas do app.

## Fatores de decisão

- Versões antigas do app ficam em uso por meses: o contrato não pode quebrar.
- Facilidade de enxergar a versão no log e de rotear.
- Simplicidade no app: trocar de versão é trocar a URL base.

## Opções consideradas

1. **REST com a versão na URL (`/api/v1/...`)**, no mesmo monólito, em `routes/api.php` (proposta da Beatriz; local definido pelo Rafael).
2. **REST com a versão no header**, que Marcos considerou "mais correto". Beatriz respondeu que "na URL é mais fácil de enxergar no log e de rotear".
3. **GraphQL**, previsto em 2019 no `docs/ARQUITETURA.md` ("App do paciente em React Native, consumindo uma API GraphQL"). Não aparece na discussão de 2021. Ver a divergência abaixo.

## Decisão

Opção 1. Rafael: "vai de URL. simples". A API mora no mesmo monólito, em `routes/api.php`. A regra de evolução é a da Beatriz: não quebrar contrato; "se mudar muito, vira /api/v2 e a v1 continua viva até o pessoal atualizar". A v1 foi para produção em 2021-03-24.

Implementação: `4381c6b` (instala o Sanctum, [ADR-010](ADR-010-autenticacao-do-app-com-sanctum.md)), `e75f608` (grupo `v1` em `routes/api.php` e login do paciente), `c1f87bc` (horários livres), `5d1b376` (agendamentos do paciente), `b267361` (cancelamento) e `4f09b9c` (testes da v1).

## Consequências

### Positivas

- Nunca foi preciso abrir uma v2: "o app 3.0 continua usando /api/v1, não precisou de v2" (Beatriz, 2023-08-01). No upgrade para Laravel 10, à pergunta da Beatriz ("a api não mudou nada pra fora, né?"), Rafael respondeu "nada, só dependência" (2023-07-05).
- Parte da evolução da v1 entrou como campo opcional: `convenio` (`bc6e413`) e `reagendar_de`, para reagendamento pelo app (`09c6423`).
- Por morar no monólito, a API reaproveita models e regras do painel, como o serviço de disponibilidade usado pelos horários livres (`8cd4f7d`).

### Negativas

- A v1 fica presa às versões instaladas do app: toda mudança precisa ser compatível, ou exige manter uma v2 em paralelo. Beatriz assumiu esse custo explicitamente na proposta.
- A regra "não quebrar contrato" não foi seguida em todas as mudanças da v1, segundo os diffs:
  - `1cd87ff` (2021-07-13): `GET /api/v1/agendamentos` passa de lista completa para paginação de 20 itens, o que muda o formato da resposta;
  - `5da94bb` (2021-10-05): o `AgendamentoResource` deixa de ter `profissional_id` e `servico_id` e passa a ter os objetos `profissional` e `servico`;
  - `c982411` (2024-10-08): cancelar agendamento de outro paciente passa de 403 para 404;
  - `8cd4f7d` (2025-02-18): a criação passa a responder 422 quando o horário está fora da agenda do profissional.

**Needs Input:** se as versões do app instaladas na época foram afetadas por essas mudanças, e por que elas entraram na v1 em vez de numa v2. Quem pode responder: Beatriz Nogueira.
- O contrato da v1 foi documentado fora do repositório, num workspace do Postman, e o link no README chegou a apontar para um workspace antigo (Slack, 2021-02-22 e 2022-01-19).

## Divergência entre fontes

O `docs/ARQUITETURA.md` (julho de 2019, seção Próximos passos) previa o app "consumindo uma API GraphQL". A discussão de 2021 decidiu por REST sem mencionar GraphQL, e o código confirma REST: prefixo `v1` em `routes/api.php`, nenhum pacote de GraphQL no `composer.json`.

**Fonte adotada:** a conversa de 2021-02-17 no `#arquitetura`, porque registra a decisão de fato, com quem decidiu, e bate com o código. O documento de 2019 era uma lista de próximos passos que nunca foi atualizada depois.

**Needs Input:** se o GraphQL chegou a ser discutido e descartado, e por quê. Quem pode responder: Rafael Lima ou Beatriz Nogueira.

## Evidências

- Commits: `4381c6b`, `e75f608`, `c1f87bc`, `5d1b376`, `b267361`, `4f09b9c`, `1cd87ff`, `5da94bb`, `bc6e413`, `09c6423`, `c982411`, `8cd4f7d`.
- Arquivos: `routes/api.php`, `app/Http/Controllers/Api/V1/AgendamentoController.php`, `app/Http/Controllers/Api/V1/HorarioController.php`, `app/Http/Resources/AgendamentoResource.php`, `composer.json`.
- Rastros: `contexto/slack/arquitetura.md` (2021-02-17, 2021-02-22, 2021-03-24, 2022-01-19, 2023-07-05 e 2023-08-01), `docs/ARQUITETURA.md` (Próximos passos).
