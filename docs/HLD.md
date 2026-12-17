# HLD: Horalis, estado atual

Retrato da Horalis no HEAD do repositório. O código retratado é o do commit `683762f`, cuja última mudança de código é `989d7cc` (2025-11-18). Cada afirmação foi conferida no código. Quando a informação só existe nos rastros, como a topologia de produção, que não tem infraestrutura como código neste repositório, o texto diz isso.

As escolhas que têm ADR vigente apontam para ela. O histórico das decisões, incluindo as substituídas, está no [índice de ADRs](adrs/README.md). Os diagramas estão em [`docs/c4/`](c4/).

> **Aviso para quem chega agora, pessoa ou agente:** o `docs/ARQUITETURA.md` é de julho de 2019 e está desatualizado em quase tudo. A seção [O que mudou desde 2019](#o-que-mudou-desde-o-documento-de-2019) lista as diferenças.

## Objetivo técnico

A Horalis é um SaaS de agendamento para clínicas, com cerca de 900 clínicas ativas em fevereiro de 2025 (`contexto/slack/geral.md`, 2025-02-03). O sistema precisa:

- oferecer à equipe da clínica (recepção, profissionais e admin) um painel web para agenda, pacientes, anexos e lista de espera;
- oferecer ao app do paciente uma API para ver horários livres, marcar, reagendar, listar e cancelar consultas, sem quebrar versões antigas do app instaladas ([ADR-009](adrs/ADR-009-api-rest-versionada-na-url.md));
- enviar lembretes de consulta automaticamente, por WhatsApp com fallback para SMS ([ADR-016](adrs/ADR-016-whatsapp-como-canal-principal-com-fallback-sms.md));
- manter os dados de cada clínica isolados das demais ([ADR-015](adrs/ADR-015-schema-unico-com-tenant-id.md)) e os dados sensíveis cifrados no banco ([ADR-014](adrs/ADR-014-criptografia-de-cpf-e-notas-clinicas.md)), por causa da LGPD, conforme a orientação do advogado em 2019 e da DPO em 2022;
- fazer deploy com uma migration única para todas as clínicas, sem estado misto entre elas ([ADR-015](adrs/ADR-015-schema-unico-com-tenant-id.md)).

## Arquitetura geral

Monólito em **PHP 8.2 com Laravel 10** ([ADR-001](adrs/ADR-001-monolito-laravel-com-telas-blade.md)): telas do painel renderizadas no servidor em Blade e API JSON `/api/v1` no mesmo código. Uma única imagem (`docker/Dockerfile`) roda em três papéis: aplicação web (PHP-FPM), worker de filas e scheduler. O estado fica fora da aplicação:

- **PostgreSQL** guarda todos os dados, num schema único com `tenant_id` ([ADR-002](adrs/ADR-002-postgresql-como-banco-de-dados.md), [ADR-015](adrs/ADR-015-schema-unico-com-tenant-id.md));
- **Redis** guarda a fila, o cache e as sessões ([ADR-006](adrs/ADR-006-fila-redis-com-worker-dedicado.md), [ADR-013](adrs/ADR-013-sessoes-no-redis.md));
- **S3** guarda os anexos ([ADR-012](adrs/ADR-012-anexos-no-s3-com-url-pre-assinada.md)).

```mermaid
flowchart LR
    equipe(["Equipe da clínica"]) -->|"HTTPS, navegador"| nginx
    paciente([Paciente]) --> app_mobile[App do paciente]
    app_mobile -->|"HTTPS/JSON, Bearer"| nginx
    nginx[nginx] -->|FastCGI| web["Aplicação Laravel<br/>PHP-FPM"]
    web --> pg[(PostgreSQL)]
    web --> redis[(Redis)]
    web --> s3[("S3: anexos")]
    equipe -. download por URL pré-assinada .-> s3
    scheduler["Scheduler<br/>schedule:work"] -->|"lembretes:enfileirar"| redis
    scheduler --> pg
    worker["Worker<br/>queue:work"] -->|"consome notificacoes"| redis
    worker --> pg
    worker -->|HTTPS| whatsapp[WhatsApp Cloud API]
    worker -->|HTTPS| twilio[Twilio SMS]
    web -. exceções .-> sentry[Sentry]
    worker -. exceções .-> sentry
```

### Containers

| Container | Tecnologia (HEAD) | Papel | ADR |
|---|---|---|---|
| Servidor web | nginx 1.27.5 (`docker/nginx/default.conf`) | Serve `public/` e encaminha PHP por FastCGI para `app:9000`, com gzip | [ADR-001](adrs/ADR-001-monolito-laravel-com-telas-blade.md) |
| Aplicação | PHP 8.2 FPM, Laravel 10 | Painel Blade e API `/api/v1`. Ao subir, espera o Postgres e roda `migrate --force` e o seed (`docker/entrypoint.sh`). O seed se ignora se já houver clínicas (`database/seeders/DatabaseSeeder.php`) | [ADR-001](adrs/ADR-001-monolito-laravel-com-telas-blade.md), [ADR-009](adrs/ADR-009-api-rest-versionada-na-url.md) |
| Worker | mesma imagem: `php artisan queue:work redis --queue=notificacoes,default --tries=3 --timeout=60` | Envia os lembretes | [ADR-006](adrs/ADR-006-fila-redis-com-worker-dedicado.md) |
| Scheduler | mesma imagem: `php artisan schedule:work` | Dispara `lembretes:enfileirar` a cada 10 minutos | [ADR-006](adrs/ADR-006-fila-redis-com-worker-dedicado.md), [ADR-011](adrs/ADR-011-migracao-da-vps-para-a-aws.md) |
| Banco | PostgreSQL 16 (`postgres:16.15-alpine` no compose; RDS em produção, segundo os rastros) | Dados de todas as clínicas | [ADR-002](adrs/ADR-002-postgresql-como-banco-de-dados.md), [ADR-015](adrs/ADR-015-schema-unico-com-tenant-id.md) |
| Redis | Redis 7.2 (`redis:7.2.16-alpine`; ElastiCache em produção, segundo os rastros), cliente predis | Fila `notificacoes`/`default`, cache, travas de deduplicação e sessões | [ADR-006](adrs/ADR-006-fila-redis-com-worker-dedicado.md), [ADR-013](adrs/ADR-013-sessoes-no-redis.md) |
| Armazenamento de objetos | Amazon S3 em produção; `adobe/s3mock:4.7.0` no compose, com o bucket `horalis-anexos` criado na subida | Anexos dos agendamentos | [ADR-012](adrs/ADR-012-anexos-no-s3-com-url-pre-assinada.md) |
| App do paciente | aplicativo móvel; o código **não está neste repositório** | Cliente da API `/api/v1` | [ADR-009](adrs/ADR-009-api-rest-versionada-na-url.md), [ADR-010](adrs/ADR-010-autenticacao-do-app-com-sanctum.md) |

### Topologia de produção (segundo os rastros)

Produção roda na AWS desde junho de 2021 ([ADR-011](adrs/ADR-011-migracao-da-vps-para-a-aws.md)). Pelo [postmortem de 2022](postmortems/2022-04-12-deploy-travado.md) e pelo Slack, a topologia tem RDS PostgreSQL com uma instância, ElastiCache Redis, duas instâncias da aplicação atrás de um balanceador, um contêiner de worker, um bucket S3 privado com papel de acesso restrito, Sentry, um ambiente de staging e deploy por pipeline.

Nada disso tem definição neste repositório: não há infraestrutura como código nem configuração da pipeline. As versões em produção não são verificáveis aqui.

### Sistemas externos

| Sistema | Uso | Onde no código |
|---|---|---|
| WhatsApp Cloud API (Meta) | Canal principal dos lembretes: template na Graph API, versão `v18.0` por padrão | `app/Lembretes/Canais/WhatsAppCloud.php`, `config/lembretes.php` |
| Twilio | SMS de fallback dos lembretes, pela REST API `Messages.json` | `app/Lembretes/Canais/SmsTwilio.php` |
| Sentry | Exceções não tratadas da aplicação e do worker | `app/Exceptions/Handler.php`, `config/sentry.php` |

Não há envio de e-mail no HEAD. O canal de e-mail dos lembretes saiu em 2023 (`16d93d2`, `5b4aca3`), e o `.env.example` usa `MAIL_MAILER=log`.

## Componentes

Componentes do container de aplicação. Worker e scheduler executam o mesmo código e usam os componentes de lembrete. O diagrama está em [`docs/c4/horalis-c3.puml`](c4/horalis-c3.puml).

| Componente | Onde | Responsabilidade |
|---|---|---|
| Painel web | `routes/web.php`; `AgendaController`, `AgendamentoController`, `PacienteController`, `ProfissionalController`, `ListaEsperaController`, `AnexoController`, `Auth\LoginController`; views em `resources/views/` | Login por sessão; agenda do dia por profissional, com resumo por status; criação de agendamento; mudança de status; cadastro, listagem, busca por nome e por CPF e ficha do paciente; profissionais e lista de espera (somente leitura); upload e download de anexos |
| API v1 | `routes/api.php`; `Api\V1\AuthController`, `HorarioController`, `AgendamentoController`; `AgendamentoResource` | Emissão de token do paciente, horários livres, listagem paginada, criação, reagendamento e cancelamento ([ADR-009](adrs/ADR-009-api-rest-versionada-na-url.md), [ADR-010](adrs/ADR-010-autenticacao-do-app-com-sanctum.md)) |
| Tenancy | `app/Http/Middleware/IdentificarTenant.php`, `app/Tenancy/TenantContext.php`, `TenantScope.php`, `BelongsToTenant.php` | Identifica a clínica do usuário autenticado (equipe ou paciente), guarda a clínica da requisição num singleton, filtra os models por `tenant_id` e preenche o campo na criação ([ADR-015](adrs/ADR-015-schema-unico-com-tenant-id.md)) |
| Disponibilidade | `app/Agenda/Disponibilidade.php` | Horários livres por profissional, serviço e dia, considerando disponibilidades, agendamentos não cancelados, bloqueios e feriados de `config/feriados.php`; detecção de conflito; dia bloqueado. Usado pelo painel e pela API |
| Anexos | `app/Anexos/ArmazenamentoAnexos.php` | Grava no S3 em `tenants/{tenant}/agendamentos/{id}/{uuid}.{ext}` e gera URL pré-assinada de 10 minutos ([ADR-012](adrs/ADR-012-anexos-no-s3-com-url-pre-assinada.md)) |
| Criptografia de campos | casts `encrypted` em `Paciente::cpf` e `Agendamento::notas_clinicas`; `app/Criptografia/HashCpf.php` | Cifra CPF e notas clínicas com a chave da aplicação; gera `cpf_hash` (HMAC-SHA256 com `CPF_HASH_KEY`) para busca e unicidade ([ADR-014](adrs/ADR-014-criptografia-de-cpf-e-notas-clinicas.md)) |
| Enfileiramento de lembretes | `app/Console/Commands/EnfileirarLembretes.php` (`lembretes:enfileirar`), agendado em `app/Console/Kernel.php` com `withoutOverlapping` | A cada 10 minutos, clínica por clínica, calcula o "agora" no fuso da clínica, seleciona agendamentos `agendado` ou `confirmado` sem lembrete nas próximas 24 h e despacha um job por agendamento, com trava `Cache::add` de 1 h ([ADR-006](adrs/ADR-006-fila-redis-com-worker-dedicado.md)) |
| Envio de lembretes | `app/Jobs/EnviarLembreteAgendamento.php` (fila `notificacoes`, 3 tentativas, timeout de 30 s, backoff de 30/120/300 s) | Recarrega o agendamento, ignora inativo ou já lembrado, monta a mensagem (com o link da teleconsulta, se houver), envia pelo canal e grava `lembrete_enviado_em` |
| Canais de lembrete | `app/Lembretes/`: `CanalLembrete`, `FabricaDeCanais`, `CanalComFallback`, `Canais/WhatsAppCloud`, `Canais/SmsTwilio`, `Canais/LogCanal`, `Telefone` | Cadeia fixa `whatsapp → sms`: o WhatsApp exige `aceita_whatsapp` e telefone; se não aceitar ou falhar, vai SMS. Com driver `log`, o canal só registra no log. Telefones são normalizados para E.164 ([ADR-007](adrs/ADR-007-interface-de-canal-para-lembretes.md), [ADR-008](adrs/ADR-008-sms-via-twilio-para-lembretes.md), [ADR-016](adrs/ADR-016-whatsapp-como-canal-principal-com-fallback-sms.md)) |
| Eventos de agendamento | `app/Events/AgendamentoStatusAlterado.php`; listeners `RegistrarMudancaDeStatus` e `AvisarListaEspera` | A cada mudança de status, de forma síncrona, registra no log quem mudou, de qual status para qual. No cancelamento, marca `avisado_em` nas entradas da lista de espera do mesmo dia e profissional e registra no log. **Não envia mensagem ao paciente da lista** |
| Comandos operacionais | `relatorios:faltas {clinica} --mes=AAAA-MM`, `pacientes:criptografar` | Taxa de faltas por profissional no mês; conversão idempotente de CPF e notas ainda em texto claro |
| Health check | `GET /health` em `routes/web.php` | Responde `{"status":"ok"}` sem consultar o banco. Por estar no grupo `web`, passa pelo `StartSession`, que lê e grava a sessão no Redis |

## Fluxo de requisição

### Painel (equipe da clínica)

1. O navegador chama o nginx, que entrega arquivos de `public/` e encaminha o resto ao PHP-FPM.
2. Grupo `web`: cookies cifrados, sessão no Redis e verificação de CSRF.
3. Middleware `auth` (sessão) e depois `tenant`: o `IdentificarTenant` carrega a clínica do usuário (`users.tenant_id`) e a guarda no `TenantContext`. Sem usuário, 401; sem clínica, 403.
4. O controller consulta os models. O `TenantScope` acrescenta `where tenant_id = ?` a toda consulta Eloquent de model com `BelongsToTenant`.
5. A resposta é uma view Blade. Exemplo, criar agendamento (`POST /agendamentos`): valida que paciente, profissional e serviço pertencem à clínica; calcula o fim pela duração do serviço; recusa dia bloqueado ou conflito; grava com status `agendado`.

### API do app (paciente)

1. `POST /api/v1/auth/token` com e-mail, senha, slug da clínica e nome do dispositivo. A clínica é achada pelo slug, o paciente é buscado dentro dela e um token Sanctum é emitido por dispositivo.
2. Demais rotas: grupo `api` (limite de 60 requisições por minuto por usuário ou IP), `auth:sanctum` (token opaco consultado em `personal_access_tokens`) e `tenant`, com a clínica tirada do paciente dono do token.
3. Exemplo, `POST /api/v1/agendamentos`: valida os campos; abre uma transação com `lockForUpdate` no profissional; responde **409** se o horário acabou de ser ocupado e **422** se estiver fora da agenda; cria o agendamento; se veio `reagendar_de`, cancela o anterior (o que dispara o evento de status); responde **201** com o `AgendamentoResource`.

### Lembretes

```mermaid
sequenceDiagram
    participant S as Scheduler
    participant DB as PostgreSQL
    participant R as Redis
    participant W as Worker
    participant WA as WhatsApp Cloud API
    participant SMS as Twilio
    S->>DB: a cada 10 min, por clínica: agendamentos ativos sem lembrete nas próximas 24h (fuso da clínica)
    S->>R: trava por agendamento (Cache add, 1h) e dispatch na fila notificacoes
    W->>R: consome o job
    W->>DB: recarrega o agendamento (ativo e sem lembrete?)
    alt paciente aceita WhatsApp e tem telefone
        W->>WA: template com a mensagem
        alt envio aceito
            WA-->>W: sucesso
        else falha
            W->>SMS: fallback por SMS
        end
    else sem aceite
        W->>SMS: SMS
    end
    W->>DB: grava lembrete_enviado_em
```

Se nenhum canal conseguir, o job lança `FalhaNoEnvioDoLembrete` e volta para a fila conforme `tries` e `backoff`. Esgotadas as tentativas, vai para `failed_jobs`.

### Anexos

Upload: `POST /agendamentos/{id}/anexos` aceita PDF, JPG, PNG ou TXT de até 10 MB, grava no S3 com o content-type correto e cria a linha em `anexos`. Download: `GET /anexos/{id}` encontra o anexo filtrado pela clínica e redireciona para uma URL pré-assinada que expira em 10 minutos. Com `AWS_PUBLIC_ENDPOINT` configurado, a URL é gerada com o endpoint público, que é o que o navegador alcança no ambiente local.

## Modelo de dados

Um banco PostgreSQL, schema `public`, com todas as clínicas nas mesmas tabelas ([ADR-015](adrs/ADR-015-schema-unico-com-tenant-id.md)).

```mermaid
erDiagram
    tenants ||--o{ users : "equipe"
    tenants ||--o{ pacientes : "clínica"
    tenants ||--o{ profissionais : "clínica"
    tenants ||--o{ servicos : "clínica"
    profissionais ||--o{ disponibilidades : "faixas semanais"
    profissionais |o--o{ bloqueios : "nulo = clínica toda"
    pacientes ||--o{ agendamentos : "marca"
    profissionais ||--o{ agendamentos : "atende"
    servicos ||--o{ agendamentos : "define duração"
    agendamentos ||--o{ anexos : "tem"
    pacientes ||--o{ lista_espera : "aguarda"
    pacientes ||--o{ personal_access_tokens : "tokens do app"
```

| Tabela | Campos principais | Observações |
|---|---|---|
| `tenants` | `nome`, `slug`, `timezone` | Uma linha por clínica. O `timezone` (padrão `America/Sao_Paulo`) define o "agora" da clínica |
| `users` | `tenant_id`, `name`, `email` (único global), `password`, `papel` (`admin`, `recepcao`, `profissional`) | Equipe da clínica. O `tenant_id` não tem chave estrangeira |
| `profissionais`, `servicos`, `disponibilidades`, `bloqueios` | `ativo`; `duracao_minutos`; `dia_semana`, `hora_inicio`, `hora_fim`; `data`, `data_fim`, `motivo` | Base da agenda |
| `pacientes` | `nome`, `cpf` (cifrado, `text`), `cpf_hash`, `telefone`, `email` (único por clínica), `senha` (hash, para o app), `aceita_whatsapp` | Dados pessoais. `cpf` e `cpf_hash` ficam ocultos na serialização |
| `agendamentos` | `paciente_id`, `profissional_id`, `servico_id`, `inicio`, `fim`, `status` (`agendado`, `confirmado`, `cancelado`, `faltou`, `realizado`), `notas_clinicas` (cifrado), `link_teleconsulta`, `convenio`, `lembrete_enviado_em` | Índice em `(profissional_id, inicio)`. Não há restrição no banco contra sobreposição |
| `anexos` | `agendamento_id`, `caminho` (chave no S3), `nome_original`, `tipo`, `tamanho` | O arquivo fica no S3 |
| `lista_espera` | `paciente_id`, `profissional_id` (opcional), `servico_id` (opcional), `data_desejada`, `observacao`, `avisado_em` | Índice em `(tenant_id, data_desejada)` |
| `personal_access_tokens` | token opaco (hash), `tokenable` (paciente), `name` (dispositivo), `last_used_at`, `expires_at` | Sanctum ([ADR-010](adrs/ADR-010-autenticacao-do-app-com-sanctum.md)) |
| `failed_jobs` | `uuid`, payload e exceção | Jobs que esgotaram as tentativas |

`profissionais`, `servicos`, `disponibilidades`, `bloqueios`, `pacientes`, `agendamentos` e `anexos` têm `tenant_id` com chave estrangeira e índice, mas a coluna é **anulável** (`database/migrations/2022_06_09_162000_add_tenant_id_to_tabelas_da_clinica.php`). Em `lista_espera` ela é obrigatória.

Os horários (`inicio`, `fim`) são gravados sem fuso, no horário local da clínica. O "agora" é calculado em PHP no fuso da clínica (`Tenant::agora()`).

## Interfaces públicas

### API do app, v1 (JSON)

A regra é contrato estável: mudança incompatível vira `/api/v2`, com a v1 mantida ([ADR-009](adrs/ADR-009-api-rest-versionada-na-url.md)). Na prática a v1 já teve mudanças incompatíveis (paginação, troca de campos por objetos aninhados, novos códigos de resposta), listadas naquela ADR. A tabela abaixo é o contrato no HEAD.

| Método e rota | Autenticação | Entrada | Saída |
|---|---|---|---|
| `POST /api/v1/auth/token` | — | `email`, `senha`, `clinica` (slug), `dispositivo` (opcional) | 201 com `token`, `tipo: Bearer`, `paciente {id, nome}`; 422 se as credenciais forem inválidas |
| `GET /api/v1/horarios` | Bearer | `profissional_id`, `servico_id`, `data` (AAAA-MM-DD, não pode ser passada) | `data`, `profissional_id`, `servico_id`, `horarios: ["HH:MM", ...]` |
| `GET /api/v1/agendamentos` | Bearer | `page` | Lista paginada (20) de agendamentos do paciente, com profissional e serviço |
| `POST /api/v1/agendamentos` | Bearer | `profissional_id`, `servico_id`, `inicio` ("AAAA-MM-DD HH:MM"), `convenio?`, `reagendar_de?` | 201 com o agendamento; 409 se o horário foi ocupado; 422 se estiver fora da agenda |
| `DELETE /api/v1/agendamentos/{id}` | Bearer | — | 204; 404 se o agendamento não for do paciente |

O contrato da v1 também foi mantido num workspace do Postman, fora do repositório (`contexto/slack/arquitetura.md`, 2021-02-22). O repositório não tem especificação OpenAPI.

### Painel web (HTML, sessão)

`GET/POST /login`, `POST /logout`, `GET /agenda`, `GET /agendamentos/novo`, `POST /agendamentos`, `PATCH /agendamentos/{id}/status`, `POST /agendamentos/{id}/anexos`, `GET /anexos/{id}`, `GET /pacientes`, `GET /pacientes/busca` (por CPF), `GET /pacientes/{id}`, `POST /pacientes`, `GET /profissionais`, `GET /lista-espera`, `GET /health`.

### Linha de comando (operação)

`php artisan lembretes:enfileirar`, `php artisan relatorios:faltas {clinica} --mes=AAAA-MM`, `php artisan pacientes:criptografar`.

### Integrações de saída

WhatsApp Cloud API (`POST https://graph.facebook.com/{versão}/{phone_number_id}/messages`, Bearer, template `lembrete_consulta`), Twilio (`POST /2010-04-01/Accounts/{sid}/Messages.json`, basic auth), S3 (put e URL pré-assinada) e Sentry. As chamadas HTTP aos provedores de mensagem têm timeout de 10 s.

## Escalabilidade

- **Aplicação web sem estado local:** sessões no Redis e anexos no S3 permitem várias instâncias atrás do balanceador, que foi o motivo das [ADR-012](adrs/ADR-012-anexos-no-s3-com-url-pre-assinada.md) e [ADR-013](adrs/ADR-013-sessoes-no-redis.md).
- **Worker:** escala com mais processos ou contêineres de `queue:work`. A fila `notificacoes` tem prioridade sobre a `default`. O `retry_after` da conexão Redis (90 s) fica acima do timeout do worker (60 s), que fica acima do timeout do job (30 s). O `retry_after` já era 90 s, e o `83763e2`, depois do incidente de 2024, ajustou o job e o worker.
- **Scheduler:** deve rodar em **uma** instância. O agendamento usa `withoutOverlapping`, mas não `onOneServer`. A trava `Cache::add` por agendamento evita despacho duplicado por uma hora.
- **Banco:** migration única para todas as clínicas, sem estado misto ([ADR-015](adrs/ADR-015-schema-unico-com-tenant-id.md)). Consultas da clínica usam o índice em `tenant_id`. A agenda usa `(profissional_id, inicio)`. Em 2022 havia uma instância RDS só (postmortem).
- **Custo por ciclo de lembretes:** o `lembretes:enfileirar` faz uma consulta por clínica a cada 10 minutos. Com cerca de 900 clínicas, são cerca de 900 consultas por ciclo, mais um job por lembrete.
- **Busca de pacientes por nome:** `ilike '%termo%'` dentro da clínica. A alternativa de buscador dedicado foi testada e revertida em 2023 porque não compensou no volume da época (ver o [índice de ADRs](adrs/README.md#candidatos-avaliados-que-não-viraram-adr)).

## Segurança

- **Isolamento entre clínicas:** escopo global por `tenant_id` aplicado aos models com `BelongsToTenant`, com a clínica definida pelo middleware `tenant` a partir do usuário autenticado ([ADR-015](adrs/ADR-015-schema-unico-com-tenant-id.md)). Há testes de isolamento em `tests/Feature/Tenancy/`. As validações do painel também restringem `exists` à clínica.
- **Autenticação:** no painel, sessão com cookie `http_only`, `same_site=lax` e CSRF. Na API, token opaco do Sanctum por dispositivo, revogável apagando a linha ([ADR-010](adrs/ADR-010-autenticacao-do-app-com-sanctum.md)). Senhas com hash (casts `hashed`). A API tem limite de 60 requisições por minuto.
- **Dados sensíveis:** CPF e notas clínicas cifrados pela aplicação (AES-256-CBC, chave da aplicação). Busca e unicidade por CPF via HMAC-SHA256 com chave própria ([ADR-014](adrs/ADR-014-criptografia-de-cpf-e-notas-clinicas.md)). A criptografia de disco do banco gerenciado continua ativa, segundo o e-mail da DPO de 2022.
- **Anexos:** bucket sem acesso público, segundo os rastros. Download só por URL pré-assinada de 10 minutos, gerada após login e filtro por clínica. Upload restrito a tipos e tamanho ([ADR-012](adrs/ADR-012-anexos-no-s3-com-url-pre-assinada.md)).
- **Autorização da API:** o paciente só vê e cancela os próprios agendamentos (`$request->user()->agendamentos()`), e o cancelamento de agendamento alheio responde 404 (`c982411`).
- **Infraestrutura:** no HEAD, `TrustProxies` não confia em nenhum proxy (`protected $proxies;`). A configuração `'*'` de 2021, feita para rodar atrás do balanceador (`69b2887`), foi desfeita no upgrade para Laravel 10 (`40d1dc9`), sem registro de motivo (ver risco R16). Arquivos ocultos são bloqueados no nginx.
- **Segredos:** chaves da aplicação, do hash de CPF, da Meta, do Twilio e da AWS vêm de variáveis de ambiente. O `.env.example` traz valores fixos **de desenvolvimento** para `APP_KEY` e `CPF_HASH_KEY`.

## Observabilidade

- **Logs:** o `.env.example` usa `LOG_CHANNEL=stderr` desde `69b2887`, para a coleta pelo ambiente de contêiner. O padrão do código, sem a variável, continua `stack`, que grava em arquivo (`config/logging.php`). As mensagens levam contexto estruturado (`Log::info(mensagem, [...])`): mudança de status do agendamento (quem, de qual status, para qual), aviso da lista de espera, falha de canal no fallback.
- **Erros:** Sentry captura exceções não tratadas (`app/Exceptions/Handler.php`). `send_default_pii` desligado por padrão. Tracing com `SENTRY_TRACES_SAMPLE_RATE=0` no `.env.example`. O alerta por volume de erros, ação do postmortem de 2022, seria configurado no próprio Sentry, e não há registro de que tenha sido feito.
- **Fila:** jobs que esgotam as tentativas ficam em `failed_jobs` e podem ser reprocessados com `queue:retry`, como no incidente de 2022.
- **Saúde:** `GET /health` responde estático e não consulta o banco. Como passa pela sessão no Redis, tende a falhar sem Redis, mas continua respondendo `ok` com o banco fora.
- **Métricas:** não há instrumentação de métricas de aplicação no código (contadores, latência, tamanho de fila).

## Riscos

Riscos que enxerguei no código e nos rastros. As ADRs registram o que foi decidido; esta seção registra o que preocupa hoje.

| # | Risco | Evidência | Efeito possível |
|---|---|---|---|
| R1 | **O escopo de tenant não filtra nada quando não há clínica definida.** O `TenantScope` só aplica o filtro se o `TenantContext` estiver ativo. Jobs, comandos e rotas sem o middleware `tenant` consultam todas as clínicas. O job de lembrete roda sem contexto de tenant, diferente do que a ata de 2022 previa ("os jobs carregam o `tenant_id` no payload"). E a coluna `tenant_id` é anulável | `app/Tenancy/TenantScope.php`, `app/Jobs/EnviarLembreteAgendamento.php`, `827b1b7`, migration `2022_06_09_162000` | Um job, comando ou rota nova que esqueça o contexto lê ou grava dados de outra clínica. É exatamente o risco que a LGPD motivou evitar ([ADR-003](adrs/ADR-003-isolamento-por-schema-por-clinica.md), [ADR-015](adrs/ADR-015-schema-unico-com-tenant-id.md)) |
| R2 | **Papéis sem autorização.** `users.papel` distingue admin, recepção e profissional, mas não há policy, gate nem middleware que os use | `app/Providers/AuthServiceProvider.php` vazio; `routes/web.php` | Qualquer usuário da clínica vê e altera tudo da clínica, inclusive notas clínicas |
| R3 | **Tokens do app não expiram e não há rota para revogá-los.** `expiration => null` | `config/sanctum.php`, `routes/api.php` | Um celular perdido mantém acesso até alguém apagar o token direto no banco |
| R4 | **Login do painel sem limite de tentativas** (a API tem 60/min) | `app/Http/Controllers/Auth/LoginController.php` | Força bruta contra contas da equipe |
| R5 | **Lembretes com driver `log` por padrão.** Se `LEMBRETES_WHATSAPP_DRIVER` ou `LEMBRETES_SMS_DRIVER` faltarem no ambiente, o envio vira um registro de log e o agendamento é marcado como lembrado. O `LogCanal` grava telefone e mensagem (com nome do paciente) no log | `config/lembretes.php`, `app/Lembretes/Canais/LogCanal.php` | Lembretes deixam de sair sem erro visível, e dados pessoais vão para o log |
| R6 | **Feriados móveis só até 2020.** `config/feriados.php` lista os móveis de 2019 e 2020, e os fixos são nacionais e iguais para todas as clínicas | `config/feriados.php`, `app/Agenda/Disponibilidade.php` | Desde 2021, Carnaval, Sexta-feira Santa e Corpus Christi não bloqueiam a agenda automaticamente, e feriados municipais nunca bloquearam. O painel não tem tela para cadastrar bloqueios (`routes/web.php`) |
| R7 | **Agendamento duplo pelo painel.** A API trava o profissional (`lockForUpdate`) antes de checar conflito; o painel checa sem transação nem trava, e o banco não tem restrição contra sobreposição | `app/Http/Controllers/AgendamentoController.php`, `app/Http/Controllers/Api/V1/AgendamentoController.php` | Dois agendamentos no mesmo horário em requisições simultâneas, painel contra painel ou painel contra app |
| R8 | **Um Redis para fila, cache, travas e sessões** | `config/queue.php`, `config/cache.php`, `config/session.php` | Uma falha do Redis desloga a equipe, para os lembretes e perde as travas de deduplicação ao mesmo tempo |
| R9 | **Health check não verifica o banco** | `routes/web.php`, `app/Http/Kernel.php` | O balanceador continua mandando tráfego para uma instância sem acesso ao banco. A dependência de Redis só é exercida por acaso, via sessão |
| R10 | **Envio "pelo menos uma vez".** O job envia e só depois grava `lembrete_enviado_em`. Uma falha entre os dois passos faz a nova tentativa reenviar, como em 2024 | `app/Jobs/EnviarLembreteAgendamento.php`; Slack de 2024-03-12 | Lembrete duplicado em instabilidade de provedor |
| R11 | **Lista de espera não avisa ninguém.** Apesar do commit "avisa a lista de espera" (`3f24942`), o listener só grava `avisado_em` e um log | `app/Listeners/AvisarListaEspera.php` | A clínica pode supor que o paciente foi avisado. Um agente pode "documentar" um envio que não existe |
| R12 | **Chaves de criptografia sem gestão registrada.** CPF e notas dependem da chave da aplicação; trocá-la sem recifrar torna os dados ilegíveis. O `.env.example` versiona chaves de desenvolvimento | `config/app.php`, `.env.example`; Needs Input na [ADR-014](adrs/ADR-014-criptografia-de-cpf-e-notas-clinicas.md) | Perda de acesso aos dados ou uso de chave conhecida, se a de desenvolvimento for parar em outro ambiente |
| R13 | **Busca por nome com `ilike '%termo%'`**, sem índice que a sustente | `app/Http/Controllers/PacienteController.php` | Lentidão nas clínicas grandes conforme a base cresce. O teste de 2023 só valeu para o volume da época |
| R14 | **Infraestrutura e contrato fora do repositório.** Não há IaC, pipeline nem especificação da API aqui; produção e contrato da v1 são conhecidos por rastros (Slack, postmortem, Postman) | estrutura do repositório; `docker/entrypoint.sh` | Quem chega, pessoa ou agente, não consegue verificar produção nem o contrato completo da API. Também não se sabe se a imagem de `docker/Dockerfile`, que roda migrations ao subir, é a usada em produção; se for, instâncias subindo juntas rodam `migrate` ao mesmo tempo |
| R15 | **Eventos síncronos no request.** Os listeners de mudança de status rodam na mesma requisição, depois de o novo status já ter sido gravado (`Agendamento::alterarStatus`) | `app/Providers/EventServiceProvider.php`, `app/Models/Agendamento.php` | Uma falha num listener devolve erro ao usuário com o status já alterado. No reagendamento pela API, que roda em transação, a falha desfaz a operação inteira |
| R16 | **Suspeita: proxies não confiáveis atrás do balanceador.** Desde `40d1dc9` o `TrustProxies` não confia em nenhum proxy. Se a produção ainda roda atrás de um balanceador e não há outra configuração fora do repositório, `$request->ip()` é o IP do balanceador | `app/Http/Middleware/TrustProxies.php`, `app/Providers/RouteServiceProvider.php`; `69b2887` → `40d1dc9` | O limite de 60 req/min por IP passa a valer para todos os clientes não autenticados juntos, inclusive no `POST /api/v1/auth/token`, e a detecção de HTTPS pode falhar. Não verificável sem acesso à produção |

## O que mudou desde o documento de 2019

O `docs/ARQUITETURA.md` descreve o sistema de julho de 2019. Hoje:

| Em 2019 (`docs/ARQUITETURA.md`) | No HEAD | ADR |
|---|---|---|
| Laravel 5.8 | Laravel 10, PHP 8.2 | [ADR-001](adrs/ADR-001-monolito-laravel-com-telas-blade.md) |
| Um schema por clínica, `search_path`, `tenants:migrate`, `tenants:criar` | Schema único com `tenant_id` e escopo global; `php artisan migrate` normal. Os comandos de tenant não existem mais | [ADR-015](adrs/ADR-015-schema-unico-com-tenant-id.md) |
| Pacientes não acessam o sistema | App do paciente pela API `/api/v1`, com tokens Sanctum | [ADR-009](adrs/ADR-009-api-rest-versionada-na-url.md), [ADR-010](adrs/ADR-010-autenticacao-do-app-com-sanctum.md) |
| `lembretes:enviar` síncrono, por e-mail e SMTP | `lembretes:enfileirar` + job na fila Redis; WhatsApp com fallback para SMS; sem e-mail | [ADR-006](adrs/ADR-006-fila-redis-com-worker-dedicado.md), [ADR-016](adrs/ADR-016-whatsapp-como-canal-principal-com-fallback-sms.md) |
| Anexos no disco local, download pelo Laravel | Anexos no S3, download por URL pré-assinada | [ADR-012](adrs/ADR-012-anexos-no-s3-com-url-pre-assinada.md) |
| Sessão em arquivo | Sessão (e cache) no Redis | [ADR-013](adrs/ADR-013-sessoes-no-redis.md) |
| CPF em texto | CPF e notas clínicas cifrados, busca por hash | [ADR-014](adrs/ADR-014-criptografia-de-cpf-e-notas-clinicas.md) |
| Uma VPS, cron do servidor, `scripts/deploy.sh` | AWS (segundo os rastros); scheduler em contêiner; o script de deploy não existe mais | [ADR-011](adrs/ADR-011-migracao-da-vps-para-a-aws.md) |
| Compose com app, nginx, postgres e mailhog | Compose com nginx, app, worker, scheduler, postgres, redis e s3 (s3mock) | — |
| Próximos passos: app com API GraphQL; agenda como microsserviço | Nenhum dos dois aconteceu: a API é REST, e a agenda continua no monólito (`app/Agenda/Disponibilidade.php` é uma classe, não um serviço) | [ADR-009](adrs/ADR-009-api-rest-versionada-na-url.md) |
