# Arqueologia de Decisões: a Horalis reconstruída com IA

Entrega do desafio do módulo **Design Docs com IA** do MBA em Engenharia de Software com IA (Full Cycle). O enunciado original está no [README do repositório base](https://github.com/devfullcycle/mba-ia-desafio-arqueologia-de-decisoes/blob/683762ff17c93179b597bb06c703a80d82d82d06/README.md).

A missão: reconstruir, a partir do código, do histórico do git e de rastros incompletos, as decisões arquiteturais da Horalis (2019–2025) e o retrato da arquitetura de hoje, sem inventar nada. Este README conta como a IA foi conduzida nesse trabalho.

## Onde está cada parte e ordem de leitura

| Ordem | Parte | Onde | O que tem |
|---|---|---|---|
| 1 | Índice das decisões | [`docs/adrs/README.md`](docs/adrs/README.md) | Linha do tempo das 16 ADRs, grafo Mermaid das relações e os 12 candidatos que **não** viraram ADR, com a justificativa pela regra dos 3 Es |
| 2 | Retrato de hoje | [`docs/HLD.md`](docs/HLD.md) | HLD do HEAD: objetivo técnico, arquitetura, componentes, fluxos, dados, interfaces, escalabilidade, segurança, observabilidade, 16 riscos e o que mudou desde o documento de 2019 |
| 3 | Diagramas C4 | [`docs/c4/horalis-c1.puml`](docs/c4/horalis-c1.puml), [`horalis-c2.puml`](docs/c4/horalis-c2.puml), [`horalis-c3.puml`](docs/c4/horalis-c3.puml) | Contexto, containers (com o protocolo de cada relação) e componentes da aplicação Laravel, todos do sistema de hoje |
| 4 | As decisões, uma a uma | [`docs/adrs/ADR-001-...md` a `ADR-016-...md`](docs/adrs/) | MADR em português, com status, data, relações, opções, consequências, **Needs Input** e evidências (commits, arquivos e rastros) |
| — | Ferramentas | [`docs/adrs/ferramentas/`](docs/adrs/ferramentas/) | Validador das ADRs e gerador do índice a partir dos metadados |

Sugestão: comece pelo índice (a história em cinco parágrafos e o grafo), passe ao HLD e abra as ADRs quando o HLD apontar para elas. Para quem só tem cinco minutos: [ADR-015](docs/adrs/ADR-015-schema-unico-com-tenant-id.md) (a decisão mais cara, com divergência entre fontes) e a seção [Riscos](docs/HLD.md#riscos) do HLD.

Para renderizar os diagramas: `java -jar plantuml.jar -tpng docs/c4/*.puml`. Sem Graphviz instalado, acrescente `-Playout=smetana`.

## Ferramentas de IA e o papel de cada uma

| Ferramenta | Papel |
|---|---|
| **Claude Code** (modelo Claude Opus 5.5), no terminal, com o clone completo | Agente principal. Leu os rastros e o código, rodou `git log` e `git show` nos 163 commits, montou a lista de candidatos, aplicou a regra dos 3 Es, escreveu as ADRs, o índice, o HLD, os diagramas e este README. Também escreveu os scripts de verificação |
| **Subagente do Claude Code** (contexto limpo, só leitura) | Revisor cético. Recebeu as regras do desafio e o caminho dos documentos, **mas não as conclusões**, e conferiu cada afirmação contra as fontes. Ver [o prompt](#2-revisor-independente-subagente) e [os achados](#erros-da-ia-que-foram-pegos) |

Ferramentas sem IA que fizeram parte do processo: `git` (toda evidência saiu de `git show <hash>`), PlantUML 1.2026.10, baixado do release oficial, para o `-checkonly` e a renderização, e Python para os scripts de [`docs/adrs/ferramentas/`](docs/adrs/ferramentas/).

**Plugins do professor (`claude-mkt-place`) não foram usados.** O próprio enunciado avisa que o gerador de ADRs traduz os status e a marcação Needs Input, usa outro formato de data e não cita commits, e que o gerador de C4 parte de um FDD que este repositório não tem. Em vez de gerar no formato do plugin e corrigir depois, o formato pedido virou um template fixo (front matter MADR com status em inglês, data AAAA-MM-DD, relações com os termos do curso e seção de Evidências), e um validador passou a reprovar qualquer desvio.

## Como o trabalho foi organizado

1. **Fork e clone completo.** O fork é público, e o clone foi feito sem `--depth`: 163 commits, de 2019-04-01 a 2026-11-26. O último commit do base é o `683762f`.
2. **Rastros primeiro, na ordem do `contexto/LEIA-ME.md`.** Ata do kickoff (2019) → e-mail da DPO (2022) → ata de tenancy (2022) → Slack `#arquitetura` e `#geral` → `docs/ARQUITETURA.md` (2019) → postmortem (2022). O resultado foi uma lista de "porquês" com data e autor. O aviso do LEIA-ME ("tratem este material como fonte, não como verdade absoluta") virou regra de trabalho.
3. **Histórico completo.** `git log --reverse` com data e autor dos 163 commits, depois `git show --stat` e `git show` nos commits de cada decisão candidata, para datar, achar os arquivos e confirmar o que cada commit faz. Os commits não têm corpo de mensagem, então todo porquê teve de vir dos rastros.
4. **Código no HEAD.** Rotas, middlewares, tenancy, comandos, job, canais, models, migrations, configs, `docker-compose.yml`, `Dockerfile` e `entrypoint.sh`. Foi aqui que apareceram as diferenças entre o que os rastros dizem e o que o sistema é hoje (ver [Armadilhas](#armadilhas-das-fontes-conferidas-no-código)).
5. **Triagem.** Cerca de 30 candidatos, entre commits e trechos de rastro com cara de decisão, passaram pela regra dos 3 Es (estrutural, evidente, estável). Ficaram 16 ADRs e 12 descartes documentados. Na dúvida entre ADR e descarte, a escolha foi o descarte justificado: uma ADR que registra algo que não é matéria de ADR é um erro, e um descarte bem argumentado não é.
6. **ADRs em ordem cronológica**, cada uma com as seções do MADR e Evidências. Depois de cada lote, o validador rodou com os mesmos comandos do avaliador (`git cat-file -e`, `git log main -- <caminho>`).
7. **Índice** com a tabela e o grafo gerados a partir dos metadados, para o diagrama não divergir das ADRs.
8. **HLD**, conferido linha a linha no código, separando o que o código prova do que só os rastros dizem (a topologia de produção na AWS não tem IaC no repositório).
9. **C4**: C1, depois C2, depois C3, com `-checkonly` logo no primeiro nível e renderização em PNG para conferir a leitura.
10. **Revisão independente** por um subagente sem acesso às conclusões, seguida das correções.
11. **Este README**, com a validação final.

### Regras impostas à IA durante o trabalho

- **Todo "porquê" precisa de uma frase nas fontes.** Sem frase, é `Needs Input`, com o que falta saber e quem poderia responder.
- **Toda afirmação sobre um commit sai de `git show`**, não da mensagem do commit.
- **A data da ADR é a do registro que materializa a decisão e precisa cair dentro da janela dela** (do primeiro registro ao último commit que a implementa). Quando o commit veio antes da reunião (ADR-001 e 002, commitadas um dia antes do kickoff), vale o commit. Quando os commits anteriores só preparam algo sem dizer o quê (ADR-011) ou constroem uma capacidade que só depois vira decisão (ADR-016), vale o rastro que a nomeia. Cada ADR explica a sua data.
- **Divergência não se resolve em silêncio:** a ADR mostra as duas fontes, diz qual adotou e por quê.
- **Opinião não entra em ADR.** O que eu enxerguei de problema foi para os Riscos do HLD.
- **O HLD descreve o HEAD.** O que mudou desde 2019 vai numa tabela à parte, nunca no texto como se fosse atual.

## Prompts

### 1. Prompt de abertura

O trabalho começou com o enunciado completo colado no Claude Code e duas linhas de instrução:

```text
faça esse trabalho da pós:

<enunciado completo do desafio, colado como está no README do repositório base>

lembrando que é na minha parte de projetos pessoais do github
```

A partir daí o agente seguiu as regras acima. O ponto de "projetos pessoais" definiu o fork na conta pessoal do GitHub e o fluxo de commit direto na `main`, que é onde a entrega é lida.

### 2. Revisor independente (subagente)

Prompt escrito pelo agente principal para o revisor. A instrução central é **não** passar as conclusões, só as regras e as fontes, para que a revisão não confirme o que o autor já pensava:

```text
Você é um revisor cético. Sua tarefa é auditar documentação de arquitetura contra as fontes primárias e apontar toda afirmação que não se sustenta. Não edite nenhum arquivo: é só leitura.

Repositório: <caminho do clone> (git completo, branch main). É um monólito Laravel fictício ("Horalis"). Fontes primárias:
- o código no HEAD (app/, config/, routes/, database/, docker/, docker-compose.yml, .env.example, composer.json, tests/);
- o histórico do git (use `git log`, `git show <hash>`, `git show <hash>:<caminho>`);
- os rastros: contexto/ (atas, e-mail, Slack), docs/ARQUITETURA.md (2019) e docs/postmortems/.

Documentos a auditar (escritos por outra pessoa com ajuda de IA): docs/adrs/ADR-*.md (16 arquivos), docs/adrs/README.md e docs/HLD.md.

Regras do desafio que valem como critério:
1. Motivos, alternativas e consequências das ADRs precisam vir das fontes. O que as fontes não respondem deve estar marcado como "Needs Input", nunca preenchido com algo que só soa plausível.
2. Cada hash citado precisa existir e o commit precisa fazer o que a ADR diz que ele faz. Cada caminho citado precisa existir no HEAD ou em algum commit da main.
3. A data de cada ADR precisa coincidir com um commit ou rastro citado e cair entre o primeiro registro da decisão nas fontes e o último commit que a implementa.
4. O HLD precisa retratar o HEAD: nada que deixou de existir pode aparecer como atual, e nenhum container atual pode faltar.
5. ADR não registra opinião do autor; riscos e opiniões vão para a seção de riscos do HLD.
6. Citações entre aspas precisam bater com o texto das fontes (pequenas diferenças de pontuação são aceitáveis).

Como trabalhar: para cada ADR e para o HLD, leia o texto e confira cada afirmação factual (quem disse, quando, qual commit, qual número, qual comportamento do código) abrindo a fonte. Priorize: citações atribuídas a pessoas, números (minutos, percentuais, quantidades), descrições do que cada commit faz, comportamento do código descrito no HLD, relações entre ADRs (supersedes/amends/depends on) e se o motivo atribuído a cada decisão está de fato nas fontes. Desconfie especialmente de afirmações que parecem razoáveis mas que você não encontra escritas em lugar nenhum.

Entregue um relatório com: uma lista de achados (arquivo e trecho, o problema, a evidência aberta e a correção sugerida), separando "erros factuais", "afirmações sem fonte que deveriam ser Needs Input" e "detalhes menores"; e, no fim, o que foi conferido e achado correto, uma linha por documento.
```

### 3. Contrato de cada ADR

Não é um prompt enviado de uma vez, mas a checagem que cada ADR precisou passar antes de ser aceita. Ela está codificada em [`verificar_adrs.py`](docs/adrs/ferramentas/verificar_adrs.py):

```text
- nome ADR-NNN-titulo-em-kebab-case.md, numeração contínua, datas em ordem
- front matter: status (Proposed|Accepted|Rejected|Deprecated|Superseded), date AAAA-MM-DD, relações
- corpo: Contexto e problema, Opções consideradas, Decisão, Consequências (Positivas e Negativas), Evidências
- cada hash existe (git cat-file -e) e cada caminho existe (git log main -- <caminho>)
- supersedes/amends declarados dos dois lados; Superseded só com superseded-by
- a data aparece num commit ou rastro citado
- cada relação dos metadados tem seta no Mermaid do índice, e vice-versa
```

## Erros da IA que foram pegos

Erros que a própria IA cometeu ao escrever, com a evidência que os denunciou e a correção:

| # | Erro | Como foi pego | Correção |
|---|---|---|---|
| 1 | Na [ADR-011](docs/adrs/ADR-011-migracao-da-vps-para-a-aws.md), o rascunho dizia que "a segunda instância subiu em 2021-08-09, **depois** de anexos e sessões saírem do disco local". A ordem é a inversa: a segunda instância subiu primeiro e **causou** o incidente | Releitura do Slack de 2021-08-10: "subi ontem no fim do dia a segunda instância" e, uma hora depois, "o anexo sumiu" e "gente sendo deslogada". A volta estável é de 2021-08-18 | O texto agora diz que a primeira tentativa falhou por causa do estado em disco e que a segunda instância só ficou estável em 2021-08-18 |
| 2 | Na [ADR-009](docs/adrs/ADR-009-api-rest-versionada-na-url.md), o commit `4381c6b` aparecia como o que criou "as rotas da API" (`/api/v1`) | `git show 4381c6b -- routes/api.php` só troca `auth:api` por `auth:sanctum` na rota padrão. O grupo `prefix('v1')` aparece em `git show e75f608 -- routes/api.php` | `4381c6b` ficou como "instala o Sanctum", e o grupo `v1` foi atribuído a `e75f608` |
| 3 | Na [ADR-003](docs/adrs/ADR-003-isolamento-por-schema-por-clinica.md), o job que chamava `GerenciadorSchemas::usar()` foi atribuído ao `850b301` | O diff do `850b301` mostra `handle(GerenciadorSchemas $schemas)` como linha **removida**, ou seja, o código já existia. `git show 2fb26b9:app/Jobs/EnviarLembreteAgendamento.php` mostra que ele nasceu ali | Evidência trocada para `2fb26b9` |
| 4 | Pacotes e uma pasta não versionada foram citados entre crases como se fossem caminhos: `tymon/jwt-auth`, `laravel/sanctum`, `adobe/s3mock` e `storage/app/anexos` | O validador rodou `git log main -- <caminho>` em tudo que parecia caminho, e os quatro voltaram vazios. O avaliador reprova a ADR inteira por um caminho inexistente | Os pacotes passaram a ser citados por nome, sem formato de caminho, e a pasta como "pasta `anexos` dentro de `storage/app`", que existe no git |
| 5 | A remoção do canal de e-mail (`5b4aca3`, 2023-12-05) começou na lista de ADRs, como decisão com Needs Input ("por que pararam de mandar e-mail?") | `git show 16d93d2` mostra que, três meses antes, a nova `FabricaDeCanais` já só conhecia `whatsapp` e `sms`: o `EmailCanal` estava inalcançável, e o `5b4aca3` só apagou código morto | Foi para a lista de descartes, como "não evidente como decisão própria", e virou consequência na [ADR-016](docs/adrs/ADR-016-whatsapp-como-canal-principal-com-fallback-sms.md) |

O [revisor independente](#2-revisor-independente-subagente) conferiu todos os hashes, caminhos e datas citados, e tudo passou. Mesmo assim pegou erros de conteúdo que a primeira rodada da IA tinha deixado passar. Cada achado foi conferido na fonte antes de ser aceito:

| # | Erro | Evidência | Correção |
|---|---|---|---|
| 6 | O HLD dizia que `TrustProxies` "confia em qualquer proxy (`'*'`)". Isso deixou de existir: era o retrato de 2021, tirado do diff do `69b2887` sem conferir o HEAD | `git log --follow -- app/Http/Middleware/TrustProxies.php` mostra o `40d1dc9` (upgrade para Laravel 10) voltando para `protected $proxies;`, que é o que está no HEAD | HLD corrigido, novo risco R16 (como suspeita, porque a produção não é verificável) e nota com Needs Input na [ADR-011](docs/adrs/ADR-011-migracao-da-vps-para-a-aws.md) |
| 7 | A [ADR-009](docs/adrs/ADR-009-api-rest-versionada-na-url.md) afirmava que "o contrato se manteve" e que a v1 evoluiu de forma compatível, porque generalizou a frase "não precisou de v2" | `git show 5da94bb` remove `profissional_id` e `servico_id` do `AgendamentoResource`; `1cd87ff` troca `get()` por `paginate(20)`; `c982411` troca 403 por 404; `8cd4f7d` cria um 422 novo | As quatro mudanças entraram nas consequências negativas, com Needs Input sobre o impacto nas versões instaladas do app. O HLD avisa que a v1 já teve mudanças incompatíveis |
| 8 | A [ADR-015](docs/adrs/ADR-015-schema-unico-com-tenant-id.md) descrevia o `f60eb60` como "comando que copia os dados [...] com verificação de contagem", que é o **plano da ata**, não o commit | `git show f60eb60:app/Console/Commands/UnificarSchemas.php` só imprime a contagem por tabela. O mesmo arquivo avisa que os tokens do app não são copiados | Descrição corrigida e nova consequência negativa: todos os pacientes do app precisaram entrar de novo |
| 9 | A [ADR-009](docs/adrs/ADR-009-api-rest-versionada-na-url.md) atribuía ao Rafael a frase "não mudou nada pra fora" | Em `contexto/slack/arquitetura.md` (2023-07-05) a frase é a **pergunta** da Beatriz ("a api não mudou nada pra fora, né?"), e o Rafael responde "nada, só dependência" | Citação atribuída corretamente, na ADR e no índice |
| 10 | A [ADR-006](docs/adrs/ADR-006-fila-redis-com-worker-dedicado.md) dizia que a trava no cache foi "sugestão da Juliana, implementada pelo Marcos". É o inverso | Slack de 2020-02-12, 10:28 (Juliana aponta a necessidade) e 10:29 (Marcos propõe o lock); `git show -s --format=%an 8142e75` mostra Juliana Prado | Atribuição corrigida |
| 11 | O HLD dizia que o `/health` não toca no Redis | `/health` está em `routes/web.php`, carregado com o grupo `web`, que inclui `StartSession` com `SESSION_DRIVER=redis`. O teste não pega isso porque o `phpunit.xml` usa sessão `array` | Componente, Observabilidade e R9 corrigidos |
| 12 | Opinião do autor nas ADRs, apresentada como consequência: "operação simples e concentrada" (ADR-004), custo dos upgrades do framework (ADR-001), `ilike` como acoplamento ao PostgreSQL (ADR-002), "MVP com prazo" como fator do envio síncrono (ADR-005) e "revogar é apagar o token" quando o código nunca revogou nada (ADR-010) | Nenhuma fonte trata esses pontos como consequência ou motivo da decisão | Viraram Needs Input, foram reescritos com o que a fonte diz ou foram para os riscos do HLD |

Também foram corrigidos detalhes menores apontados pelo revisor: citações com palavras trocadas, planos registrados como fatos (desligamento da VPS, rollout do SMS), a origem do `endpoint_publico` (`1eec607`, não `23ac85a`), o padrão de log no código (`stack`, não `stderr`), o ramo de sucesso que faltava no diagrama de sequência e a regra de data do índice, que não explicava as ADRs 011 e 016.

O que a revisão ensinou: os erros que sobraram não eram de existência (hash, caminho e data passaram no validador), e sim de **leitura**. A IA leu um diff antigo e o tratou como estado atual. Generalizou uma frase de um rastro para além do que ela diz. Descreveu o que a ata planejava como se fosse o que o commit fez. Trocou quem disse o quê numa conversa rápida. São exatamente os erros que um validador mecânico não pega e que uma segunda leitura, sem as conclusões da primeira, pega.

## Armadilhas das fontes, conferidas no código

Pontos em que confiar só nos rastros, ou só na mensagem do commit, levaria a documentar algo falso. Todos foram conferidos antes de escrever:

| Rastro ou mensagem diz | O código diz | Onde ficou registrado |
|---|---|---|
| Slack (2021-08-10): S3 local com "minio no compose de dev" | Desde `23ac85a` (2025) o S3 local é `adobe/s3mock:4.7.0` | HLD, C2 e [ADR-012](docs/adrs/ADR-012-anexos-no-s3-com-url-pre-assinada.md) |
| `docs/ARQUITETURA.md`: lembretes por e-mail via SMTP; MailHog no compose | Não há envio de e-mail no HEAD, e o MailHog saiu em `9ca4b39` | HLD (Sistemas externos); nenhum SMTP no C1 nem no C2 |
| `docs/ARQUITETURA.md`: "separar a agenda num microsserviço em 2020"; commit `e3b2252`: "extrai disponibilidade da agenda para um serviço" | `app/Agenda/Disponibilidade.php` é uma classe dentro do monólito | Descartes do índice e [ADR-001](docs/adrs/ADR-001-monolito-laravel-com-telas-blade.md) |
| Commit `3f24942`: "avisa a lista de espera quando um agendamento é cancelado" | O listener só grava `avisado_em` e um log. Nenhuma mensagem é enviada | HLD (Componentes e risco R11) |
| Ata de 2022: "os jobs carregam o `tenant_id` no payload" | Desde `827b1b7` o job de lembrete recebe só o id do agendamento e roda sem contexto de tenant | Divergência na [ADR-015](docs/adrs/ADR-015-schema-unico-com-tenant-id.md) e risco R1 do HLD |
| Slack `#geral` (2023-10-17): "a unificação do banco foi pra economizar no RDS" | A ata da decisão diz que o motivo foi o deploy e que economia "não foi motivo" | Divergência na [ADR-015](docs/adrs/ADR-015-schema-unico-com-tenant-id.md), com a fonte adotada justificada |
| `docs/ARQUITETURA.md`: app consumindo "uma API GraphQL" | REST com prefixo `v1`, sem pacote GraphQL | Divergência na [ADR-009](docs/adrs/ADR-009-api-rest-versionada-na-url.md) |
| Slack (2021-02-18): app manda header `X-Clinica` | Header removido em `9356b12`; o tenant vem do dono do token | [ADR-010](docs/adrs/ADR-010-autenticacao-do-app-com-sanctum.md), [ADR-015](docs/adrs/ADR-015-schema-unico-com-tenant-id.md) e HLD |
| Kickoff de 2019-04-02 "decide" Laravel e diz que o Postgres "já" estava configurado | O commit inicial `c5c258b` é de 2019-04-01 e já tem Laravel e `pgsql` | Datas da [ADR-001](docs/adrs/ADR-001-monolito-laravel-com-telas-blade.md) e da [ADR-002](docs/adrs/ADR-002-postgresql-como-banco-de-dados.md) |
| Piloto de WhatsApp em julho e agosto de 2023 | Os commits do canal começam em 2023-09-05 | Needs Input na [ADR-016](docs/adrs/ADR-016-whatsapp-como-canal-principal-com-fallback-sms.md) |

## Validação

Comandos rodados no clone, com a `main` já contendo as ADRs, o índice, o HLD e o C4, e o resultado de cada um:

```text
$ python3 docs/adrs/ferramentas/verificar_adrs.py .
16 ADRs, 22 relações declaradas, 18 pares, 18 setas
OK

$ java -jar plantuml.jar -checkonly "docs/c4/*.puml"     # PlantUML 1.2026.10
exit=0

$ git merge-base --is-ancestor 683762ff17c93179b597bb06c703a80d82d82d06 main
exit=0

$ git diff --stat 683762ff17c93179b597bb06c703a80d82d82d06 main -- . ':!docs/adrs' ':!docs/HLD.md' ':!docs/c4' ':!README.md'
(nenhuma saída)

$ grep -ohE '`[0-9a-f]{7,40}`' docs/adrs/ADR-*.md | tr -d '`' | sort -u | xargs -n1 git cat-file -e
(nenhum erro; 69 hashes distintos)
```

Além disso, os três diagramas foram renderizados em PNG (`-Playout=smetana`) para conferir a leitura. Os blocos Mermaid usam só a sintaxe que o GitHub renderiza: `flowchart`, `sequenceDiagram` e `erDiagram`.

O que **não** foi feito: a aplicação não foi executada com `docker compose up`, que não é requisito. O comportamento descrito no HLD foi conferido lendo o código, não rodando.
