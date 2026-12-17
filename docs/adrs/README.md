# Decisões arquiteturais da Horalis (2019–2025)

Porta de entrada das ADRs reconstruídas a partir do código, do histórico do git e dos rastros (`contexto/`, `docs/ARQUITETURA.md`, `docs/postmortems/`). Cada ADR segue o formato MADR, cita os commits e arquivos em que se apoia e marca como **Needs Input** o que as fontes não respondem.

Para o retrato do sistema hoje, leia o [HLD](../HLD.md) e os [diagramas C4](../c4/).

## Como ler

- **Status** usa os termos do curso: `Accepted` é vigente; `Superseded` foi substituída por outra ADR.
- **Data** é a da decisão, sustentada por um commit ou rastro citado na própria ADR, e sempre cai entre o primeiro registro da decisão e o último commit que a implementa. Quando o código já materializava a escolha antes da conversa, vale o commit (ADR-001 e 002). Quando os commits anteriores só preparam algo sem dizer o quê, vale o rastro que nomeia a decisão (ADR-011 e 016). Cada ADR explica a sua data.
- **Relações** usam `supersedes` / `superseded by`, `amends` / `amended by`, `depends on` e `relates to`, sempre com link. Substituição e emenda aparecem nas duas ADRs do par.
- **Needs Input** marca uma pergunta que as fontes não respondem, com quem poderia respondê-la.
- **Divergência entre fontes** aparece quando dois rastros discordam. A ADR diz qual fonte adotou e por quê. Isso acontece na [ADR-009](ADR-009-api-rest-versionada-na-url.md) (GraphQL planejado em 2019 e REST decidido em 2021) e na [ADR-015](ADR-015-schema-unico-com-tenant-id.md) (o motivo da unificação: deploy ou economia de RDS).

## Linha do tempo

| # | ADR | Status | Data |
|---|---|---|---|
| 001 | [Monólito Laravel com telas Blade renderizadas no servidor](ADR-001-monolito-laravel-com-telas-blade.md) | Accepted | 2019-04-01 |
| 002 | [PostgreSQL como banco de dados](ADR-002-postgresql-como-banco-de-dados.md) | Accepted | 2019-04-01 |
| 003 | [Isolamento dos dados por um schema por clínica](ADR-003-isolamento-por-schema-por-clinica.md) | Superseded | 2019-04-02 |
| 004 | [Produção hospedada em uma única VPS](ADR-004-hospedagem-em-vps-unica.md) | Superseded | 2019-04-02 |
| 005 | [Envio síncrono dos lembretes por um comando agendado no cron](ADR-005-lembretes-sincronos-por-comando-agendado.md) | Superseded | 2019-06-03 |
| 006 | [Fila no Redis com worker dedicado para o envio de lembretes](ADR-006-fila-redis-com-worker-dedicado.md) | Accepted | 2020-02-12 |
| 007 | [Interface de canal para o envio de lembretes (`CanalLembrete`)](ADR-007-interface-de-canal-para-lembretes.md) | Accepted | 2020-03-10 |
| 008 | [SMS via Twilio como canal dos lembretes](ADR-008-sms-via-twilio-para-lembretes.md) | Accepted | 2020-03-10 |
| 009 | [API REST versionada na URL (`/api/v1`), dentro do monólito, para o app do paciente](ADR-009-api-rest-versionada-na-url.md) | Accepted | 2021-02-17 |
| 010 | [Autenticação do app do paciente com tokens opacos do Laravel Sanctum](ADR-010-autenticacao-do-app-com-sanctum.md) | Accepted | 2021-02-17 |
| 011 | [Migração da produção da VPS para a AWS](ADR-011-migracao-da-vps-para-a-aws.md) | Accepted | 2021-06-07 |
| 012 | [Anexos no S3 com download por URL pré-assinada](ADR-012-anexos-no-s3-com-url-pre-assinada.md) | Accepted | 2021-08-10 |
| 013 | [Sessões do painel no Redis](ADR-013-sessoes-no-redis.md) | Accepted | 2021-08-10 |
| 014 | [Criptografia em nível de campo para CPF e notas clínicas, com hash para busca por CPF](ADR-014-criptografia-de-cpf-e-notas-clinicas.md) | Accepted | 2022-05-04 |
| 015 | [Schema único com coluna `tenant_id` e escopo global na aplicação](ADR-015-schema-unico-com-tenant-id.md) | Accepted | 2022-05-20 |
| 016 | [WhatsApp pela Cloud API da Meta como canal principal dos lembretes, com fallback para SMS](ADR-016-whatsapp-como-canal-principal-com-fallback-sms.md) | Accepted | 2023-09-12 |

### O que mudou ao longo do tempo

- **2019, MVP.** Monólito Laravel/Blade sobre PostgreSQL, uma VPS, isolamento por schema por clínica e lembrete por e-mail enviado de forma síncrona pelo cron (ADR-001 a 005).
- **2020, lembretes em escala.** Lembretes duplicados levaram à fila no Redis (006). As faltas levaram ao SMS, plugado por uma interface de canal (007 e 008).
- **2021, app e nuvem.** API REST `/api/v1` com Sanctum para o app do paciente (009 e 010), migração para a AWS (011) e, para rodar duas instâncias, anexos no S3 e sessões no Redis (012 e 013).
- **2022, tenancy.** O deploy de 5h30 levou ao schema único com `tenant_id` (015), condicionado à criptografia de campos pedida pela DPO (014).
- **2023, WhatsApp.** WhatsApp pela Cloud API como canal principal, com o SMS como fallback (016).
- **2024–2025.** Nenhuma decisão arquitetural nova nas fontes. Houve manutenção, correções e refatorações, avaliadas na lista de descartes abaixo.

## Grafo de relações

As setas saem da ADR que declara a relação. Linha cheia indica `supersedes`, `amends` ou `depends on`; linha tracejada indica `relates to`. ADRs `Superseded` aparecem em cinza.

```mermaid
flowchart LR
    A001["ADR-001<br/>Monólito Laravel + Blade"]
    A002["ADR-002<br/>PostgreSQL"]
    A003["ADR-003<br/>Schema por clínica"]
    A004["ADR-004<br/>VPS única"]
    A005["ADR-005<br/>Lembrete síncrono no cron"]
    A006["ADR-006<br/>Fila Redis + worker"]
    A007["ADR-007<br/>Interface CanalLembrete"]
    A008["ADR-008<br/>SMS via Twilio"]
    A009["ADR-009<br/>API REST /api/v1"]
    A010["ADR-010<br/>Sanctum no app"]
    A011["ADR-011<br/>Migração para AWS"]
    A012["ADR-012<br/>Anexos no S3"]
    A013["ADR-013<br/>Sessões no Redis"]
    A014["ADR-014<br/>Criptografia de campos"]
    A015["ADR-015<br/>Schema único + tenant_id"]
    A016["ADR-016<br/>WhatsApp + fallback SMS"]
    A003 -->|depends on| A002
    A006 -->|supersedes| A005
    A007 -->|depends on| A006
    A008 -->|depends on| A007
    A009 -->|depends on| A001
    A010 -->|depends on| A009
    A010 -.->|relates to| A003
    A011 -->|supersedes| A004
    A011 -.->|relates to| A006
    A012 -->|depends on| A011
    A013 -->|depends on| A006
    A013 -->|depends on| A011
    A013 -.->|relates to| A012
    A015 -->|supersedes| A003
    A015 -->|depends on| A014
    A015 -.->|relates to| A010
    A016 -->|amends| A008
    A016 -->|depends on| A007
    classDef superseded fill:#eeeeee,stroke:#999999,color:#666666,stroke-dasharray: 4 3
    classDef accepted fill:#e8f4ea,stroke:#2e7d32,color:#1b3d1f
    class A001,A002,A006,A007,A008,A009,A010,A011,A012,A013,A014,A015,A016 accepted
    class A003,A004,A005 superseded
```

São 18 pares, um por relação declarada nos metadados. Cada par de substituição ou emenda aparece uma vez, embora esteja declarado nas duas ADRs.

## Candidatos avaliados que não viraram ADR

Critério: a regra dos 3 Es. Para virar ADR, a decisão precisa ser **estrutural** (molda componentes, dados, contratos ou infraestrutura e é cara de reverter), **evidente** (há registro de que foi uma escolha, não só um estado) e **estável** (ficou no sistema, não foi um teste). Basta falhar em um para ficar de fora.

| Candidato | Evidência | Por que não é ADR |
|---|---|---|
| Troca do php-cs-fixer pelo Pint | `d179407`, `97ab0bf`; `contexto/slack/geral.md` (2023-01-10) | **Não estrutural.** Formatador de código: não altera componente, dado, contrato nem comportamento em produção, e trocar de novo custa um commit de formatação. É convenção de estilo, assunto de guideline, não de ADR. |
| Upgrades de Laravel e PHP (5.8 → 6 → 8 → 9 → 10) | `5f57d55`, `2069974`, `9cae2ef`, `40d1dc9`; `contexto/slack/arquitetura.md` (2023-07-05: Rafael responde que a API não mudou "nada, só dependência") | **Não estrutural.** É manutenção de versão dentro da escolha já registrada na [ADR-001](ADR-001-monolito-laravel-com-telas-blade.md). Não houve alternativa avaliada nem mudança de contrato. O mesmo vale para os upgrades de PostgreSQL e Redis (`ea99585`, `3962b4f`, `c83bd4a`). |
| POC de busca de pacientes com Scout + Meilisearch, revertida | `a08461f`, `0494bd3`, `8629f57`, revertidos em `a9de541`, `307e564`, `c99efbb`; `contexto/slack/geral.md` (2023-05-09 a 2023-06-07) | **Não estável.** Foi um experimento com prazo ("é teste. duas semanas e a gente decide"), e o sistema voltou exatamente ao estado anterior: busca no banco (`ilike`). Também não é estrutural, porque nada permaneceu. O aprendizado fica registrado aqui e nos riscos do [HLD](../HLD.md#riscos): era mais um serviço para manter, com pouco ganho no volume da época (a maior clínica tinha "uns 30 mil pacientes"). |
| Ajuste de timeout, tentativas e backoff dos jobs | `83763e2`; `contexto/slack/arquitetura.md` (2024-03-12) | **Não estrutural.** Calibra parâmetros dentro da decisão da [ADR-006](ADR-006-fila-redis-com-worker-dedicado.md) e se reverte trocando números. Aparece como consequência naquela ADR. |
| Correção dos lembretes 3 horas adiantados (fuso de cada clínica) | `81c9949`; `contexto/slack/geral.md` (2022-11-08) | **Não é decisão, é correção de bug.** A regra (calcular o "agora" no fuso da clínica) restaura o comportamento esperado. O bug aparece como consequência na [ADR-015](ADR-015-schema-unico-com-tenant-id.md). |
| Extração do serviço de disponibilidade | `e3b2252`, `a09664a`, `8cd4f7d` | **Não estrutural.** O `e3b2252` é refatoração interna: move regras dos controllers do painel para `app/Agenda/Disponibilidade.php`, dentro do mesmo monólito. O `8cd4f7d` leva a API a usar o mesmo serviço e, junto, acrescenta uma resposta 422 para horário fora da agenda, mudança registrada na [ADR-009](ADR-009-api-rest-versionada-na-url.md). Nada disso cria componente, dado ou infraestrutura. Não é o "microsserviço da agenda" previsto no `docs/ARQUITETURA.md`, que nunca existiu. |
| Remoção do canal de e-mail dos lembretes | `5b4aca3` (2023-12-05) | **Não evidente como decisão própria.** O commit apaga código que já estava inalcançável desde `16d93d2`, quando a fábrica de canais passou a conhecer só WhatsApp e SMS. A escolha está na [ADR-016](ADR-016-whatsapp-como-canal-principal-com-fallback-sms.md). A remoção do MailHog do compose (`9ca4b39`) é limpeza da mesma linha. |
| Sentry para rastrear erros | `2bc64ae` (2019-09-10), `4e03756`; `docs/postmortems/2022-04-12-deploy-travado.md` | **Não estrutural.** Ferramenta de observabilidade plugada no tratador de exceções (`app/Exceptions/Handler.php`), sem efeito sobre componentes, dados ou contratos e trocável sem mexer na arquitetura. Também não há registro de escolha: o commit diz apenas "sentry". Aparece na seção de observabilidade do HLD. |
| Evento de mudança de status do agendamento, com listeners | `8aad4ed`, `9c5c3ab`, `3f24942` | **Não estrutural.** Uso local do mecanismo de eventos do framework, síncrono e no mesmo processo, para gravar log e marcar a lista de espera. Não cria infraestrutura nem contrato externo, e nenhum rastro o discute. |
| Planos de 2019: app consumindo API GraphQL e agenda como microsserviço | `docs/ARQUITETURA.md` (Próximos passos, commit `fd9a487`) | **Nem evidente nem estável.** São intenções listadas como próximos passos, sem registro de decisão e nunca implementadas. Registrar como ADR, mesmo com status `Proposed` ou `Rejected`, inventaria uma decisão. O GraphQL aparece como divergência na [ADR-009](ADR-009-api-rest-versionada-na-url.md). |
| Regras de deploy: nada na sexta, congelamento de fim de ano, janela fora do horário comercial | `contexto/slack/arquitetura.md` (2020-02-14, 2020-11-27, 2022-12-15), `contexto/slack/geral.md` (2024-12-13), `docs/postmortems/2022-04-12-deploy-travado.md` (Ações) | **Não estrutural.** São regras de processo do time, não escolhas sobre a estrutura do sistema. |
| Ambiente de desenvolvimento: S3 local de MinIO para s3mock, entrypoint que roda migrations, imagens com tag fixa | `23ac85a`, `eff7ee9`, `989d7cc`, `5bedfc9` | **Não estrutural.** Afeta só o ambiente local e os testes, não a arquitetura de produção. Esses commits servem de evidência do estado atual no [HLD](../HLD.md). |

## Ferramentas de verificação

Em [`ferramentas/`](ferramentas/) estão os dois scripts usados para manter o conjunto coerente. Eles não fazem parte das ADRs.

- `verificar_adrs.py`: confere nome, numeração, ordem das datas, status, seções, hashes (`git cat-file -e`), caminhos citados (`git log main -- <caminho>`), reciprocidade de `supersedes`/`amends` e se cada relação dos metadados tem uma seta no grafo acima, e vice-versa. Uso: `python3 docs/adrs/ferramentas/verificar_adrs.py .`
- `gerar_indice.py`: gera a tabela da linha do tempo e o bloco Mermaid a partir dos metadados das ADRs, para que o grafo não seja desenhado à mão. Uso: `python3 docs/adrs/ferramentas/gerar_indice.py .`

O mapeamento de candidatos foi feito na investigação descrita no [README da raiz](../../README.md#como-o-trabalho-foi-organizado), e o resultado é esta página.
