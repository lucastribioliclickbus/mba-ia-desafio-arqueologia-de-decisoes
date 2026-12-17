# Arqueologia de Decisões: a Horalis reconstruída com IA

Reconstruí com o Claude Code as decisões da Horalis em 16 ADRs, um HLD e três diagramas C4, e cada afirmação aponta para um commit, um arquivo ou um rastro que dá para abrir e conferir. É a minha entrega do desafio do módulo **Design Docs com IA** do MBA em Engenharia de Software com IA, da Full Cycle. O enunciado original está no [README do repositório base](https://github.com/devfullcycle/mba-ia-desafio-arqueologia-de-decisoes/blob/683762ff17c93179b597bb06c703a80d82d82d06/README.md).

Conduzi o trabalho com o Claude Code como agente principal. Ele leu os 163 commits, o código e os rastros e escreveu a primeira versão de cada documento. A minha parte foi a de quem conduz: entregar a missão e as restrições, deixar o agente trabalhar dentro das regras do meu `CLAUDE.md`, que não deixam nada entrar sem prova, e conferir na fonte erros que ele cometeu. Boa parte dessas regras já existia antes do desafio começar, e conto como elas funcionaram aqui em [A condução começou antes do desafio](#a-condução-começou-antes-do-desafio). Os erros que eu mesmo conferi estão em [Onde a IA errou](#onde-a-ia-errou).

## Onde está cada coisa

| Ordem | Parte | Onde | O que tem |
|---|---|---|---|
| 1 | Índice das decisões | [`docs/adrs/README.md`](docs/adrs/README.md) | Linha do tempo das 16 ADRs, grafo Mermaid das relações e os 12 candidatos que **não** viraram ADR, cada um justificado pela regra dos 3 Es |
| 2 | Retrato de hoje | [`docs/HLD.md`](docs/HLD.md) | HLD do HEAD: objetivo técnico, arquitetura, componentes, fluxos, dados, interfaces, escalabilidade, segurança, observabilidade, 16 riscos e o que mudou desde o documento de 2019 |
| 3 | Diagramas C4 | [`docs/c4/horalis-c1.puml`](docs/c4/horalis-c1.puml), [`horalis-c2.puml`](docs/c4/horalis-c2.puml), [`horalis-c3.puml`](docs/c4/horalis-c3.puml) | Contexto, containers (com o protocolo de cada relação) e componentes da aplicação Laravel, todos do sistema de hoje |
| 4 | As decisões, uma a uma | [`docs/adrs/ADR-001-...md` a `ADR-016-...md`](docs/adrs/) | MADR em português, com status, data, relações, opções, consequências, **Needs Input** e evidências |
| — | Ferramentas | [`docs/adrs/ferramentas/`](docs/adrs/ferramentas/) | O validador das ADRs e o gerador do índice a partir dos metadados |

Minha sugestão de leitura: comece pelo índice, que conta a história em cinco parágrafos e mostra o grafo. Depois vá para o HLD e abra as ADRs quando ele apontar para elas. Se você só tem cinco minutos, leia a [ADR-015](docs/adrs/ADR-015-schema-unico-com-tenant-id.md), que é a decisão mais cara e a única com fontes discordando sobre o motivo, e a seção [Riscos](docs/HLD.md#riscos) do HLD.

Para renderizar os diagramas: `java -jar plantuml.jar -tpng docs/c4/*.puml`. Sem Graphviz instalado, acrescente `-Playout=smetana`.

## Ferramentas

| Ferramenta | Papel |
|---|---|
| **Claude Code** com o modelo Claude Opus 5.5, no terminal, com o clone completo | Agente principal. Leu os rastros e o código, rodou `git log` e `git show` nos 163 commits, montou a lista de candidatos, aplicou a regra dos 3 Es e escreveu as ADRs, o índice, o HLD, os diagramas e os scripts de verificação |
| **Subagente do Claude Code**, em contexto limpo e só leitura | Revisor do pacote pronto. Recebeu as regras do desafio e o caminho dos documentos, **sem** as conclusões de quem escreveu, e conferiu cada afirmação contra as fontes. O prompt está [mais abaixo](#3-revisor-independente) e os achados estão em [Onde a IA errou](#onde-a-ia-errou) |

Sem IA, entraram no processo o `git`, de onde saiu toda evidência (`git show <hash>`), o PlantUML 1.2026.10, baixado do release oficial, para o `-checkonly` e para renderizar, e Python nos scripts de [`docs/adrs/ferramentas/`](docs/adrs/ferramentas/).

Não usei os plugins do professor (`claude-mkt-place`). O próprio enunciado avisa que o gerador de ADRs traduz os status e a marcação Needs Input, usa outro formato de data e não cita commits, e que o gerador de C4 parte de um FDD que este repositório não tem. Gerar no formato do plugin para depois consertar seria trabalho dobrado. Por isso o formato pedido virou um template fixo (front matter MADR com status em inglês, data AAAA-MM-DD, relações com os termos do curso e seção de Evidências), com um validador que reprova qualquer desvio.

## A condução começou antes do desafio

O problema da Camila é o mesmo que eu tenho no dia a dia: cada sessão nova de um agente é um funcionário novo, que não sabe nada do projeto e preenche lacuna com o que soa razoável. Eu resolvi isso para mim com um `CLAUDE.md` global, que o Claude Code carrega em toda sessão. Quatro regras dele fizeram a maior parte do trabalho de condução aqui, e estão no [prompt 2](#2-trecho-do-meu-claudemd).

- **Ler antes de escrever.** O agente só começou a escrever depois de passar pelos rastros, pelo histórico inteiro e pelo código do HEAD.
- **Número, nome ou estado vem de algo consultado na sessão.** Por isso nenhuma ADR afirma o que um commit faz sem ter passado por `git show`.
- **Reportar o que rodou, o que passou e o que ficou de fora.** É de onde vem a seção [Validação](#validação), com a saída de cada comando, e o aviso de que a aplicação não foi executada.
- **Conclusão de subagente é hipótese até alguém conferir a fonte.** Cada achado do revisor foi aberto no código ou no git antes de virar correção.

Eu queria que este README mostrasse isso: a documentação que dá contexto para a IA vale tanto quanto a que dá contexto para gente.

## Como o trabalho foi organizado

A ordem saiu da primeira regra do meu `CLAUDE.md`, ler antes de escrever: primeiro as fontes, depois o código, e só então os documentos, cada um passando por uma verificação antes do próximo.

1. **Fork e clone completo.** O fork é público e o clone foi feito sem `--depth`: 163 commits, de 2019-04-01 a 2026-11-26. O último commit do base é o `683762f`.
2. **Rastros primeiro, na ordem do `contexto/LEIA-ME.md`.** A ordem foi a ata do kickoff (2019), o e-mail da DPO (2022), a ata de tenancy (2022), o Slack `#arquitetura` e `#geral`, o `docs/ARQUITETURA.md` (2019) e o postmortem (2022). Saiu daí uma lista de "porquês" com data e autor. O aviso da Camila no LEIA-ME, "tratem este material como **fonte**, não como verdade absoluta", virou regra de trabalho.
3. **Histórico completo.** O agente rodou `git log --reverse` com data e autor dos 163 commits e depois `git show` nos commits de cada decisão candidata, para datar, achar os arquivos e confirmar o que cada commit faz. Tirando os três reverts do Meilisearch, que trazem só a linha automática do git, nenhum commit tem corpo de mensagem. Por isso todo porquê teve de sair dos rastros.
4. **Código no HEAD.** Rotas, middlewares, tenancy, comandos, job, canais, models, migrations, configs, `docker-compose.yml`, `Dockerfile` e `entrypoint.sh`. Foi aqui que apareceram as diferenças entre o que os rastros contam e o que o sistema é hoje (estão em [Armadilhas das fontes](#armadilhas-das-fontes)).
5. **Triagem.** Uns 30 candidatos, entre commits e trechos de rastro com cara de decisão, passaram pela regra dos 3 Es. Ficaram 16 ADRs e 12 descartes documentados. Na dúvida, o candidato ia para os descartes com justificativa: o critério reprova uma ADR que registra algo que não é matéria de ADR, e um descarte bem argumentado não custa nada.
6. **ADRs em ordem cronológica**, cada uma com as seções do MADR e uma seção de Evidências. Depois de cada lote, o validador rodava os mesmos comandos do avaliador (`git cat-file -e` e `git log main -- <caminho>`).
7. **Índice**, com a tabela e o grafo gerados a partir dos metadados das ADRs. Assim o desenho não tem como divergir do que as ADRs declaram.
8. **HLD**, conferido no código e separando o que o código prova do que só os rastros contam. A topologia de produção na AWS, por exemplo, não tem IaC no repositório.
9. **C4** na ordem C1, C2 e C3, com `-checkonly` já no primeiro nível e renderização em PNG para conferir se o diagrama se lê bem.
10. **Revisão independente** por um subagente sem acesso às conclusões, seguida das correções.
11. **Este README**, com a validação final.

### As regras durante o trabalho

- **Todo porquê precisa de uma frase nas fontes.** Sem a frase, entra `Needs Input`, dizendo o que falta saber e quem poderia responder.
- **Toda afirmação sobre um commit sai do `git show`**, nunca da mensagem do commit.
- **A data da ADR é a do registro que materializa a decisão**, sempre dentro da janela dela, do primeiro registro ao último commit que a implementa. Nas ADRs 001 e 002 o código veio um dia antes do kickoff, então vale o commit. Na 011 os commits só preparam algo sem dizer o quê, e na 016 eles constroem uma capacidade que só vira decisão no anúncio, então vale o rastro que nomeia a decisão. Cada ADR explica a sua data.
- **Divergência não se resolve em silêncio.** A ADR mostra as duas fontes, diz qual adotou e por quê.
- **Opinião não entra em ADR.** Os problemas encontrados no código e nos rastros foram para os Riscos do HLD.
- **O HLD descreve o HEAD.** O que mudou desde 2019 fica numa tabela à parte, nunca no texto como se fosse atual.

## Prompts

### 1. Prompt de abertura

Comecei colando o enunciado inteiro no Claude Code com duas linhas minhas:

```text
faça esse trabalho da pós:

<enunciado completo do desafio, colado como está no README do repositório base>

lembrando que é na minha parte de projetos pessoais do github
```

A linha de "projetos pessoais" definiu o fork na minha conta pessoal do GitHub e o commit direto na `main`, que é onde a correção lê a entrega.

### 2. Trecho do meu `CLAUDE.md`

Esse prompt não foi escrito para o desafio. São instruções que o Claude Code carrega em toda sessão minha, e foram elas que deram o tom da investigação:

```text
Act as a Senior Software Engineer. Read before writing, follow the pattern that is already there, and prefer the simple solution that fits the codebase over the clever one.

- Report facts: what ran, what passed, what you skipped. Never round "not executed" up to "works".
- A number, ID, resource name or environment state in an answer comes from something queried in this session. Anything taken from memory, a saved memory file or inference is marked **não verificado** with where it came from — a saved memory is true as of when it was written, not now.

Never claim something was validated in an environment unless you actually called it and saw the response, log or trace. If something is blocked, finish everything else first, then list exactly what is left and why.

- Delegating a domain case to a subagent → the prompt tells it to load that domain skill first. Its conclusion is a hypothesis until you check the source yourself; only then does it go into an answer or a Slack draft.
```

### 3. Revisor independente

O Claude Code escreveu este prompt para o subagente revisor. O ponto central é **não** passar as conclusões, só as regras e as fontes, para a revisão não sair confirmando o que o autor já pensava:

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

### 4. O contrato de cada ADR

Isto é a checagem que cada ADR precisou passar antes de ser aceita, codificada em [`verificar_adrs.py`](docs/adrs/ferramentas/verificar_adrs.py). Não foi um prompt enviado de uma vez:

```text
- nome ADR-NNN-titulo-em-kebab-case.md, numeração contínua, datas em ordem
- front matter: status (Proposed|Accepted|Rejected|Deprecated|Superseded), date AAAA-MM-DD, relações
- corpo: Contexto e problema, Opções consideradas, Decisão, Consequências (Positivas e Negativas), Evidências
- cada hash existe (git cat-file -e) e cada caminho existe (git log main -- <caminho>)
- supersedes/amends declarados dos dois lados; Superseded só com superseded-by
- a data aparece num commit ou rastro citado
- cada relação dos metadados tem seta no Mermaid do índice, e vice-versa
```

## Onde a IA errou

A IA errou 12 vezes de um jeito que importa. Dois desses erros eu conferi pessoalmente no git, depois que o revisor independente apontou, para ter certeza de que a IA tinha errado e de que a correção estava certa.

### Os dois erros que eu conferi

**Erro 6: o HLD descrevia como atual uma configuração que já não existia.** A primeira versão do HLD dizia que o `TrustProxies` confia em qualquer proxy (`'*'`). Rodei `git show 40d1dc9 -- app/Http/Middleware/TrustProxies.php`, e o upgrade para Laravel 10 mostra o contrário:

```diff
-    protected $proxies = '*';
+    protected $proxies;
```

A IA tinha lido o diff de 2021 (`69b2887`), que coloca o `'*'`, e não conferiu o HEAD. Exatamente o tipo de erro que o enunciado avisa: tratar como vigente o que já mudou. A correção está no HLD (seção Segurança e risco R16) e na [ADR-011](docs/adrs/ADR-011-migracao-da-vps-para-a-aws.md).

**Erro 7: a ADR-009 dizia que o contrato da v1 nunca quebrou.** A IA esticou a frase da Beatriz, "não precisou de v2", até virar "o contrato se manteve". Rodei `git show 5da94bb -- app/Http/Resources/AgendamentoResource.php`, e a v1 perde dois campos que o app podia estar lendo:

```diff
-            'profissional_id' => $this->profissional_id,
-            'servico_id' => $this->servico_id,
+            'profissional' => [
```

A correção listou essa e mais três mudanças incompatíveis da v1 nas consequências negativas da [ADR-009](docs/adrs/ADR-009-api-rest-versionada-na-url.md), com um Needs Input para a Beatriz sobre o impacto nas versões instaladas do app.

### Os erros pegos pelo processo

Os outros dez foram pegos pelo processo de verificação, sem eu precisar abrir a fonte. Cinco apareceram quando o próprio agente conferiu o rascunho com `git show` ou quando o validador rodou:

| # | Erro | Quem pegou e com que evidência | Correção |
|---|---|---|---|
| 1 | O rascunho da [ADR-011](docs/adrs/ADR-011-migracao-da-vps-para-a-aws.md) dizia que "a segunda instância subiu em 2021-08-09, **depois** de anexos e sessões saírem do disco local". Foi o contrário: a segunda instância subiu primeiro e **causou** o incidente | O agente, relendo o Slack de 2021-08-10: "subi ontem no fim do dia a segunda instância" e, uma hora depois, "o anexo sumiu" e "gente sendo deslogada". A volta estável é de 2021-08-18 | O texto agora diz que a primeira tentativa falhou por causa do estado em disco e que a segunda instância só ficou estável em 2021-08-18 |
| 2 | A [ADR-009](docs/adrs/ADR-009-api-rest-versionada-na-url.md) apresentava o `4381c6b` como o commit que criou "as rotas da API" (`/api/v1`) | O agente, com `git show 4381c6b -- routes/api.php`: o commit só troca `auth:api` por `auth:sanctum` na rota padrão. O grupo `prefix('v1')` aparece em `git show e75f608 -- routes/api.php` | O `4381c6b` ficou como "instala o Sanctum", e o grupo `v1` foi atribuído ao `e75f608` |
| 3 | A [ADR-003](docs/adrs/ADR-003-isolamento-por-schema-por-clinica.md) atribuía ao `850b301` o job que chamava `GerenciadorSchemas::usar()` | O agente, lendo o diff do `850b301`: `handle(GerenciadorSchemas $schemas)` aparece como linha **removida**, então o código já existia. `git show 2fb26b9:app/Jobs/EnviarLembreteAgendamento.php` mostra que ele nasceu ali | A evidência passou a ser o `2fb26b9` |
| 4 | Pacotes e uma pasta não versionada foram citados entre crases como se fossem caminhos: `tymon/jwt-auth`, `laravel/sanctum`, `adobe/s3mock` e `storage/app/anexos` | O validador, rodando `git log main -- <caminho>` em tudo que parecia caminho. Os quatro voltaram vazios, e o avaliador reprova a ADR inteira por um caminho inexistente | Os pacotes passaram a ser citados pelo nome, sem formato de caminho, e a pasta como "pasta `anexos` dentro de `storage/app`", que existe no git |
| 5 | A remoção do canal de e-mail (`5b4aca3`, 2023-12-05) começou na lista de ADRs, como decisão com Needs Input ("por que pararam de mandar e-mail?") | O agente, com `git show 16d93d2`: três meses antes, a nova `FabricaDeCanais` já só conhecia `whatsapp` e `sms`. O `EmailCanal` estava inalcançável, e o `5b4aca3` só apagou código morto | Foi para os descartes, como "não evidente como decisão própria", e virou consequência na [ADR-016](docs/adrs/ADR-016-whatsapp-como-canal-principal-com-fallback-sms.md) |

Os erros 6 a 12 passaram por essa primeira rodada e foram pegos pelo [revisor independente](#3-revisor-independente). Ele conferiu todos os hashes, caminhos e datas citados, e tudo isso passou: os erros estavam no conteúdo. O agente abriu cada achado na fonte antes de corrigir. Os erros 6 e 7, que eu conferi, estão detalhados acima; a tabela traz os sete para a lista ficar completa:

| # | Erro | Evidência | Correção |
|---|---|---|---|
| 6 | O HLD dizia que o `TrustProxies` "confia em qualquer proxy (`'*'`)". O agente tinha lido isso no diff do `69b2887`, de 2021, sem conferir o HEAD | `git log --follow -- app/Http/Middleware/TrustProxies.php` mostra o `40d1dc9` (upgrade para Laravel 10) voltando para `protected $proxies;`, que é o que está no HEAD | HLD corrigido, novo risco R16 (como suspeita, porque a produção não é verificável) e nota com Needs Input na [ADR-011](docs/adrs/ADR-011-migracao-da-vps-para-a-aws.md) |
| 7 | A [ADR-009](docs/adrs/ADR-009-api-rest-versionada-na-url.md) afirmava que "o contrato se manteve" e que a v1 só recebeu mudanças compatíveis, generalizando a frase "não precisou de v2" | `git show 5da94bb` remove `profissional_id` e `servico_id` do `AgendamentoResource`; o `1cd87ff` troca `get()` por `paginate(20)`; o `c982411` troca 403 por 404; o `8cd4f7d` cria um 422 novo | As quatro mudanças entraram nas consequências negativas, com Needs Input sobre o impacto nas versões instaladas do app. O HLD avisa que a v1 já teve mudanças incompatíveis |
| 8 | A [ADR-015](docs/adrs/ADR-015-schema-unico-com-tenant-id.md) descrevia o `f60eb60` como "comando que copia os dados [...] com verificação de contagem", que é o **plano da ata**, não o que o commit faz | `git show f60eb60:app/Console/Commands/UnificarSchemas.php` só imprime a contagem por tabela. O mesmo arquivo avisa que os tokens do app não são copiados | Descrição corrigida e uma consequência negativa nova: todos os pacientes do app precisaram entrar de novo |
| 9 | A [ADR-009](docs/adrs/ADR-009-api-rest-versionada-na-url.md) atribuía ao Rafael a frase "não mudou nada pra fora" | Em `contexto/slack/arquitetura.md` (2023-07-05), a frase é a **pergunta** da Beatriz ("a api não mudou nada pra fora, né?"), e o Rafael responde "nada, só dependência" | Citação atribuída a quem disse, na ADR e no índice |
| 10 | A [ADR-006](docs/adrs/ADR-006-fila-redis-com-worker-dedicado.md) dizia que a trava no cache foi "sugestão da Juliana, implementada pelo Marcos". Foi o inverso | Slack de 2020-02-12, às 10:28 (a Juliana aponta a necessidade) e às 10:29 (o Marcos propõe o lock); `git show -s --format=%an 8142e75` mostra Juliana Prado | Atribuição corrigida |
| 11 | O HLD dizia que o `/health` não toca no Redis | O `/health` está em `routes/web.php`, carregado com o grupo `web`, que inclui `StartSession` com `SESSION_DRIVER=redis`. O teste não pega isso porque o `phpunit.xml` usa sessão `array` | Componente, Observabilidade e R9 corrigidos |
| 12 | Opinião do agente aparecia nas ADRs como consequência: "operação simples e concentrada" (ADR-004), custo dos upgrades do framework (ADR-001), `ilike` como acoplamento ao PostgreSQL (ADR-002), "MVP com prazo" como fator do envio síncrono (ADR-005) e "revogar é apagar o token" quando o código nunca revogou nada (ADR-010) | Nenhuma fonte trata esses pontos como consequência ou motivo da decisão | Viraram Needs Input, foram reescritos com o que a fonte diz ou foram para os riscos do HLD |

O revisor também apontou detalhes menores, que o agente corrigiu:

- citações com palavras trocadas;
- planos registrados como fatos (o desligamento da VPS e o rollout do SMS);
- a origem do `endpoint_publico`, que é o `1eec607` e não o `23ac85a`;
- o padrão de log no código, que é `stack` e não `stderr`;
- o ramo de sucesso que faltava no diagrama de sequência;
- a regra de data do índice, que não explicava as ADRs 011 e 016.

O que mais me chamou atenção foi o tipo de erro que sobrou para o revisor. Hash, caminho e data passaram no validador; o que falhou foi a leitura. O agente leu um diff de 2021 e o tratou como estado atual. Esticou uma frase de rastro além do que ela diz. Contou o plano da ata como se fosse o que o commit fez. Trocou quem disse o quê numa conversa rápida de Slack. Um validador mecânico não pega nada disso. Uma segunda leitura feita sem as conclusões da primeira pega.

## Armadilhas das fontes

Em vários pontos, confiar só no rastro ou só na mensagem do commit levaria a documentar algo falso. O agente conferiu cada um no código antes de escrever:

| Rastro ou mensagem diz | O código diz | Onde ficou registrado |
|---|---|---|
| Slack (2021-08-10): S3 local com "minio no compose de dev" | Desde o `23ac85a` (2025), o S3 local é `adobe/s3mock:4.7.0` | HLD, C2 e [ADR-012](docs/adrs/ADR-012-anexos-no-s3-com-url-pre-assinada.md) |
| `docs/ARQUITETURA.md`: lembretes por e-mail via SMTP; MailHog no compose | Não há envio de e-mail no HEAD, e o MailHog saiu no `9ca4b39` | HLD (Sistemas externos); nenhum SMTP no C1 nem no C2 |
| `docs/ARQUITETURA.md`: "separar a agenda num microsserviço em 2020"; commit `e3b2252`: "extrai disponibilidade da agenda para um serviço" | `app/Agenda/Disponibilidade.php` é uma classe dentro do monólito | Descartes do índice e [ADR-001](docs/adrs/ADR-001-monolito-laravel-com-telas-blade.md) |
| Commit `3f24942`: "avisa a lista de espera quando um agendamento é cancelado" | O listener só grava `avisado_em` e um log. Nenhuma mensagem sai para o paciente | HLD (Componentes e risco R11) |
| Ata de 2022: "os jobs carregam o `tenant_id` no payload" | Desde o `827b1b7`, o job de lembrete recebe só o id do agendamento e roda sem contexto de tenant | Divergência na [ADR-015](docs/adrs/ADR-015-schema-unico-com-tenant-id.md) e risco R1 do HLD |
| Slack `#geral` (2023-10-17): "a unificação do banco foi pra economizar no RDS" | A ata da decisão diz que o motivo foi o deploy e que a economia "não foi motivo" | Divergência na [ADR-015](docs/adrs/ADR-015-schema-unico-com-tenant-id.md), com a fonte adotada justificada |
| `docs/ARQUITETURA.md`: app consumindo "uma API GraphQL" | REST com prefixo `v1`, sem pacote GraphQL | Divergência na [ADR-009](docs/adrs/ADR-009-api-rest-versionada-na-url.md) |
| Slack (2021-02-18): o app manda o header `X-Clinica` | O header saiu no `9356b12`; o tenant vem do dono do token | [ADR-010](docs/adrs/ADR-010-autenticacao-do-app-com-sanctum.md), [ADR-015](docs/adrs/ADR-015-schema-unico-com-tenant-id.md) e HLD |
| A ata do kickoff de 2019-04-02 "decide" o Laravel e diz que o Postgres "já" estava configurado | O commit inicial `c5c258b` é de 2019-04-01 e já tem Laravel e `pgsql` | Datas da [ADR-001](docs/adrs/ADR-001-monolito-laravel-com-telas-blade.md) e da [ADR-002](docs/adrs/ADR-002-postgresql-como-banco-de-dados.md) |
| Piloto de WhatsApp em julho e agosto de 2023 | Os commits do canal começam em 2023-09-05 | Needs Input na [ADR-016](docs/adrs/ADR-016-whatsapp-como-canal-principal-com-fallback-sms.md) |

## Validação

Estes são os comandos de validação que o agente rodou no clone, com a `main` já contendo as ADRs, o índice, o HLD e o C4. Abaixo, cada comando e o resultado:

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

O agente também renderizou os três diagramas C4 em PNG (`-Playout=smetana`) para conferir a leitura, e abriu no GitHub as páginas com Mermaid para confirmar que o grafo do índice e os três diagramas do HLD renderizam.

A aplicação não foi executada com `docker compose up`. Isso não é requisito do desafio, e o comportamento descrito no HLD foi conferido lendo o código.

## O que ficou em aberto

As ADRs têm Needs Input que só quem estava lá consegue responder. Se a Horalis fosse real, o próximo passo seria uma conversa curta com três pessoas:

- **Rafael Lima** (ex-CTO, que disse no Slack estar "a um zap de distância"): por que PostgreSQL e por que VPS em 2019 ([ADR-002](docs/adrs/ADR-002-postgresql-como-banco-de-dados.md), [ADR-004](docs/adrs/ADR-004-hospedagem-em-vps-unica.md)); o que motivou a migração para a AWS e se o SQS foi reavaliado ([ADR-011](docs/adrs/ADR-011-migracao-da-vps-para-a-aws.md)).
- **Beatriz Nogueira**: se as mudanças incompatíveis da v1 quebraram versões instaladas do app e se o GraphQL de 2019 chegou a ser discutido ([ADR-009](docs/adrs/ADR-009-api-rest-versionada-na-url.md)).
- **Thiago Fonseca**: onde está a definição da infraestrutura de produção e se a remoção do `'*'` do `TrustProxies` foi intencional ([ADR-011](docs/adrs/ADR-011-migracao-da-vps-para-a-aws.md), risco R16 do [HLD](docs/HLD.md#riscos)).
