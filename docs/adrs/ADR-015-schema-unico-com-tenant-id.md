---
status: Accepted
date: 2022-05-20
decision-makers: Rafael Lima (CTO), Juliana Prado, Marcos Teixeira, Thiago Fonseca, Beatriz Nogueira
consulted: Paula Mendes (DPO), pelo e-mail de 2022-05-03
supersedes: ADR-003
depends-on: ADR-014
relates-to: ADR-010
---

# ADR-015: Schema único com coluna `tenant_id` e escopo global na aplicação

- **Status:** Accepted
- **Data:** 2022-05-20
- **Relações:**
  - supersedes [ADR-003](ADR-003-isolamento-por-schema-por-clinica.md)
  - depends on [ADR-014](ADR-014-criptografia-de-cpf-e-notas-clinicas.md)
  - relates to [ADR-010](ADR-010-autenticacao-do-app-com-sanctum.md)

## Contexto e problema

Em 2022-04-12 o deploy da release 2.14 exigiu uma coluna nova em `agendamentos` em todos os schemas de clínica ([ADR-003](ADR-003-isolamento-por-schema-por-clinica.md)). O `tenants:migrate` levou cerca de 5h30 para passar pelos 380 schemas, e durante esse tempo as clínicas ainda não migradas ficaram com erro 500 no painel e no app, e com os jobs de lembrete falhando. Uma das ações do [postmortem](../postmortems/2022-04-12-deploy-travado.md) foi "avaliar o modelo de multi-tenancy".

Na reunião de 2022-05-20 Rafael listou os dois problemas que qualquer opção precisava resolver (`contexto/atas/2022-05-20-reuniao-tenancy.md`):

1. o tempo de migration cresce com o número de clínicas (380 na época, previsão de mais de 600 até o fim de 2023);
2. durante o deploy existe um estado misto, com parte das clínicas no schema novo e parte no antigo.

## Fatores de decisão

- Tempo de migration independente do número de clínicas.
- Fim do estado misto durante o deploy.
- Isolamento entre clínicas sem a separação física: risco de vazamento mitigado por testes e por criptografia de campos.
- Conexões com o banco: o limite do RDS já preocupava.
- Domínio do time sobre a solução para operar em produção.

## Opções consideradas

1. **(a) Manter um schema por clínica e rodar as migrations em paralelo.** O protótipo da Juliana, com 8 processos, levaria de 5h30 para perto de 50 minutos. Descartada: só reduz o tempo, que continua crescendo com o número de clínicas; o estado misto continua; e o paralelismo é limitado pela carga que o banco aguenta. Thiago lembrou que criar índices em tabelas grandes em paralelo pode derrubar o desempenho para todos.
2. **(b) Um banco por clínica.** Descartada: piora a migração (380 bancos) e complica custo e gestão de conexões, num cenário em que o limite de conexões do RDS já era preocupação.
3. **(c) Schema único com Row Level Security do PostgreSQL.** Descartada por dois motivos. Primeiro, conflita com o pool de conexões: a variável de sessão com a clínica precisaria ser definida e limpa a cada requisição, com risco de uma requisição herdar a clínica da anterior, e os jobs teriam o mesmo cuidado. Segundo, ninguém do time domina RLS, e erros nas políticas são difíceis de perceber em testes. Rafael registrou que a ideia pode ser revisitada se o time ganhar experiência.
4. **(d) Schema único com coluna `tenant_id` e escopo global na aplicação** (proposta do Rafael e do Marcos).

## Decisão

Opção (d). Todas as tabelas de clínica ganham `tenant_id`. A trait `BelongsToTenant` aplica um escopo global que filtra por `tenant_id` e preenche o campo na criação. Um middleware identifica a clínica do usuário logado, ou do token na API, e guarda o tenant atual na requisição. O `tenants:migrate` deixa de existir e volta o `php artisan migrate` normal. Com isso "a migration passa a rodar uma vez só, independentemente do número de clínicas", e "ou a tabela tem a coluna nova para todo mundo, ou não tem para ninguém".

**Condição:** a unificação só começaria com a criptografia de campos pedida pela DPO em produção e os dados existentes convertidos ([ADR-014](ADR-014-criptografia-de-cpf-e-notas-clinicas.md)).

Implementação:

- `396964c`: `BelongsToTenant`, `TenantScope` e `TenantContext`;
- `e75b0d0`: middleware `IdentificarTenant`;
- `08fab1a`: migration que acrescenta `tenant_id` às tabelas da clínica no schema `public`;
- `f60eb60`: comando que copia os dados de todos os schemas para as tabelas com `tenant_id` e imprime a contagem de linhas por tabela. A verificação das contagens, prevista na ata, aparece só no Slack;
- `f61f605`: testes de isolamento entre clínicas;
- janela de migração num sábado, concluída com "contagens batendo em todas as tabelas" (Slack, 2022-06-27);
- `827b1b7`: remove o schema por clínica, o `tenants:migrate` e o `tenants:criar`;
- `9356b12`: na API, o tenant passa a ser identificado pelo dono do token, e sai o header `X-Clinica` da [ADR-010](ADR-010-autenticacao-do-app-com-sanctum.md);
- `d7a7363`: remove os comandos de migração já executados.

## Consequências

### Positivas

- Migration única para todas as clínicas e deploy sem estado misto, que eram os dois problemas a resolver.
- Efeito colateral citado pelo Thiago: com um schema só, caem o número de conexões e o volume de metadados, e "provavelmente dá para usar uma instância de RDS menor". A ata registra que isso **não foi motivo da escolha** (ver a divergência abaixo).
- A identificação do tenant na API ficou mais simples: vem do dono do token, sem header extra (`9356b12`).

### Negativas

- Uma consulta que fuja do escopo global (SQL cru, `DB::table`, `withoutGlobalScopes`) pode trazer dados de outra clínica. A mitigação combinada foi ter testes de isolamento na suíte (`tests/Feature/Tenancy/IsolamentoEntreClinicasTest.php`) e revisão obrigatória de qualquer uso de `withoutGlobalScopes` ou `DB::table`.
- A separação física deixa de existir, o que aumenta o peso dos dados sensíveis em texto claro. Foi mitigado pela condição da [ADR-014](ADR-014-criptografia-de-cpf-e-notas-clinicas.md).
- Os tokens do app não foram migrados. O próprio comando de cópia avisa: "Os tokens do app não são copiados: os pacientes vão precisar entrar de novo" (`app/Console/Commands/UnificarSchemas.php`, em `f60eb60`).
- A reescrita do `lembretes:enfileirar` na unificação trocou o filtro de horário por `now()` do Postgres, que roda em UTC, comparado com horários gravados no horário de Brasília. Os lembretes passaram a sair 3 horas adiantados, sem que ninguém percebesse até 2022-11-08 ("lembrete de 24h chegando 27h antes ninguém percebe", Juliana). Corrigido em `81c9949`, calculando o "agora" no fuso de cada clínica (`contexto/slack/geral.md`, 2022-11-08).

## Divergência entre fontes

**Sobre o motivo.** A ata de 2022-05-20 diz que o motivo foi o deploy, e registra que o Rafael pediu "para não vender a mudança internamente como economia, porque o motivo é o deploy". Em 2023-10-17, no `#geral`, a Helena escreve que "a unificação do banco foi pra economizar no RDS", e o Thiago responde "sim, a conta caiu bastante depois disso".

**Fonte adotada:** a ata, por quatro razões:

- é o registro escrito da reunião em que a decisão foi tomada, com todos os decisores técnicos presentes;
- trata a economia explicitamente, como efeito colateral e "não motivo";
- a mensagem de 2023 foi escrita 17 meses depois, de memória, por quem não estava na reunião (a Helena não consta entre os participantes), e o `contexto/LEIA-ME.md` alerta que "as pessoas falam de memória";
- a resposta do Thiago confirma que a conta caiu, que é o efeito, não o motivo.

O postmortem também sustenta a leitura da ata, porque a avaliação do modelo nasceu como ação do incidente de deploy.

**Sobre a implementação.** A ata diz que "os jobs carregam o `tenant_id` no payload". No código, `827b1b7` fez o contrário: o `EnviarLembreteAgendamento`, que antes recebia o id da clínica, passou a receber só o id do agendamento e a carregar a clínica pela relação do model, sem definir o tenant atual (`app/Jobs/EnviarLembreteAgendamento.php`). Este registro só aponta a diferença. A avaliação de risco está no [HLD](../HLD.md#riscos).

## Needs Input

- Tempo medido no ensaio da migração em cópia de produção (ação do Thiago, prazo 2022-06-17) e o plano de volta: não aparecem nas fontes.
- Se a Paula foi avisada e o RIPD atualizado, conforme a ata.

## Evidências

- Commits: `396964c`, `e75b0d0`, `08fab1a`, `f60eb60`, `f61f605`, `827b1b7`, `9356b12`, `d7a7363`, `81c9949`.
- Arquivos: `app/Tenancy/BelongsToTenant.php`, `app/Tenancy/TenantScope.php`, `app/Tenancy/TenantContext.php`, `app/Http/Middleware/IdentificarTenant.php`, `database/migrations/2022_06_09_162000_add_tenant_id_to_tabelas_da_clinica.php`, `app/Console/Commands/UnificarSchemas.php`, `tests/Feature/Tenancy/IsolamentoEntreClinicasTest.php`, `app/Jobs/EnviarLembreteAgendamento.php`.
- Rastros: `contexto/atas/2022-05-20-reuniao-tenancy.md`, `docs/postmortems/2022-04-12-deploy-travado.md`, `contexto/emails/2022-05-03-dpo-criptografia.md`, `contexto/slack/arquitetura.md` (2022-06-27), `contexto/slack/geral.md` (2022-11-08 e 2023-10-17).
