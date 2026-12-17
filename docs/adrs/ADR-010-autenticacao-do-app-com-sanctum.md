---
status: Accepted
date: 2021-02-17
decision-makers: Rafael Lima (CTO), Beatriz Nogueira
consulted: Juliana Prado
depends-on: ADR-009
relates-to: ADR-003
---

# ADR-010: Autenticação do app do paciente com tokens opacos do Laravel Sanctum

- **Status:** Accepted
- **Data:** 2021-02-17
- **Relações:**
  - depends on [ADR-009](ADR-009-api-rest-versionada-na-url.md)
  - relates to [ADR-003](ADR-003-isolamento-por-schema-por-clinica.md)

## Contexto e problema

A API do app do paciente ([ADR-009](ADR-009-api-rest-versionada-na-url.md)) precisava autenticar pacientes, que até então não tinham acesso ao sistema. Juliana levantou o requisito de revogação: "paciente perde o celular, clínica bloqueia o paciente, como derruba o token?" (`contexto/slack/arquitetura.md`, 2021-02-17).

## Fatores de decisão

- Revogar o acesso de um dispositivo ou de um paciente de forma simples.
- Não reinventar controle de sessão.
- Preferir componentes oficiais do Laravel a dependências de terceiros.

## Opções consideradas

1. **JWT com o pacote jwt-auth, do tymon**, que a Beatriz usava no emprego anterior. Problema apontado pela Juliana: "jwt stateless é chato de revogar". As saídas citadas pela Beatriz, "blacklist no cache, ou token curto com refresh", foram descritas pelo Rafael como "aí a gente reinventa sessão em cima de jwt".
2. **Laravel Sanctum**, com token opaco guardado no banco: "revogar é apagar a linha" (Rafael).

## Decisão

Opção 2. Beatriz: "é oficial do laravel, menos uma dependência de terceiro. topo Sanctum". Rafael fechou: "REST, /api/v1, Sanctum com um token por dispositivo".

Implementação: `4381c6b` instala o Sanctum e cria a tabela `personal_access_tokens`. `e75f608` cria o login do paciente (`POST /api/v1/auth/token`, com e-mail, senha e slug da clínica), que emite um token nomeado pelo dispositivo (`app/Http/Controllers/Api/V1/AuthController.php`). O model `Paciente` usa `HasApiTokens` (`app/Models/Paciente.php`).

## Consequências

### Positivas

- O modelo atende o requisito da Juliana: um token opaco por dispositivo, que pode ser revogado apagando a linha. O código, porém, nunca ofereceu rota, tela ou rotina para revogar tokens (ver o risco R3 do [HLD](../HLD.md#riscos)).
- Uma dependência oficial do framework em vez de uma biblioteca de terceiros; ela acompanhou os upgrades (hoje Sanctum ^3.3 no `composer.json`).

### Negativas

- Com o isolamento por schema da época ([ADR-003](ADR-003-isolamento-por-schema-por-clinica.md)), a tabela de tokens ficou no schema de cada clínica. Como o paciente loga antes de o sistema saber a clínica, o app passou a mandar o slug no login e no header `X-Clinica`, e o middleware de schema foi ajustado para ler esse header (Slack, 2021-02-18; `e75f608`). Esse acoplamento só foi desfeito em 2022, quando o tenant passou a ser identificado pelo dono do token (`9356b12`, [ADR-015](ADR-015-schema-unico-com-tenant-id.md)).

## Needs Input

- Política de expiração e rotação de tokens: o tema não aparece nas fontes. No HEAD, `config/sanctum.php` mantém `'expiration' => null`. Não se sabe se isso foi decidido ou só herdado do padrão.

## Evidências

- Commits: `4381c6b`, `e75f608`, `9356b12`.
- Arquivos: `config/sanctum.php`, `app/Http/Controllers/Api/V1/AuthController.php`, `app/Models/Paciente.php`, `database/migrations/2019_12_14_000001_create_personal_access_tokens_table.php`, `routes/api.php`.
- Rastros: `contexto/slack/arquitetura.md` (2021-02-17 e 2021-02-18).
