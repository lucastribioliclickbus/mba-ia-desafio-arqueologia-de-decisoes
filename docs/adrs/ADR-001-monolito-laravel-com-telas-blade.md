---
status: Accepted
date: 2019-04-01
decision-makers: Rafael Lima (CTO), Juliana Prado (desenvolvedora)
consulted: Helena Duarte (CEO)
---

# ADR-001: Monólito Laravel com telas Blade renderizadas no servidor

- **Status:** Accepted
- **Data:** 2019-04-01
- **Relações:** nenhuma

## Contexto e problema

Em abril de 2019 a Horalis precisava colocar no ar, em **três meses**, um MVP de agendamento para três clínicas parceiras. O prazo era inegociável porque a primeira mensalidade das parceiras começava a contar em julho. O escopo era agenda por profissional, cadastro de pacientes, marcação pela recepção, lembrete por e-mail e um relatório simples. App do paciente, pagamento online, prontuário e convênios ficaram fora.

O time técnico era de duas pessoas (Rafael e Juliana). A pergunta era com que stack e em que forma construir o sistema para caber no prazo.

## Fatores de decisão

- Prazo de três meses, sem espaço para curva de aprendizado.
- Domínio do time: Rafael e Juliana já tinham entregado projetos em PHP e Laravel.
- Evitar manter dois projetos (API e front-end) com duas pessoas.
- Telas do MVP são formulários e listagens, sem necessidade de interface muito dinâmica.

## Opções consideradas

1. **Monólito em PHP com Laravel, telas renderizadas no servidor em Blade, sem front-end separado.**
2. **Back-end em Node com uma SPA em React.**

## Decisão

Opção 1. A ata do kickoff registra como **decidido** um monólito em PHP com Laravel e telas em Blade, sem front-end separado. A opção 2 foi descartada porque ninguém do time tinha experiência real com a combinação e o prazo não comportava a curva de aprendizado. Rafael registrou que poderia fazer sentido rever "se houver app ou front mais rico, mas não agora".

**Sobre a data.** O commit inicial `c5c258b` ("projeto inicial (laravel 5.8)") e o `92b00f0` ("remove frontend do skeleton, vamos de blade puro") são de 2019-04-01, um dia antes da ata. A escolha já estava materializada no código quando a reunião de 2019-04-02 a formalizou e registrou os motivos. A data desta ADR é a do primeiro registro.

## Consequências

### Positivas

- O MVP entrou no ar para as três parceiras em 2019-07-01, dentro do prazo (`contexto/slack/arquitetura.md`).
- Um único projeto, sem build de JavaScript: cada tela é uma view Blade com CSS simples (`docs/ARQUITETURA.md`).
- Quando o app do paciente chegou, em 2021, a API foi criada dentro do mesmo monólito, em `routes/api.php`, em vez de um serviço novo ([ADR-009](ADR-009-api-rest-versionada-na-url.md)).
- A escolha segue vigente no HEAD: Laravel 10 (`composer.json`), painel em Blade (`resources/views/`), sem front-end separado.

### Negativas

- A limitação foi reconhecida na própria decisão. Rafael registrou que a escolha poderia precisar ser revista "se houver app ou front mais rico". Quando o app chegou, em 2021, foi preciso acrescentar uma API ao monólito ([ADR-009](ADR-009-api-rest-versionada-na-url.md)).

**Needs Input:** as fontes não registram outros custos atribuídos à escolha do monólito em Blade.

## Mais informações

O `docs/ARQUITETURA.md` de 2019 listava como próximo passo "separar a agenda num microsserviço em 2020, quando o número de clínicas justificar". Nenhum commit nem rastro registra essa decisão. O HEAD continua monolítico. O commit `e3b2252` (2025-01-21), "extrai disponibilidade da agenda para um serviço", criou a classe `App\Agenda\Disponibilidade` **dentro** do monólito (`app/Agenda/Disponibilidade.php`). É uma refatoração interna, não um microsserviço.

**Needs Input:** as fontes não dizem se o plano de microsserviço da agenda chegou a ser discutido e abandonado, nem por quê. Quem pode responder: Rafael Lima, que escreveu o documento.

## Evidências

- Commits: `c5c258b`, `92b00f0`, `5a498bb` (layout base do painel em Blade), `e3b2252`.
- Arquivos: `composer.json`, `routes/web.php`, `resources/views/layouts/painel.blade.php`, `app/Agenda/Disponibilidade.php`.
- Rastros: `contexto/atas/2019-04-02-kickoff-tecnico.md` (seções 1 e 2), `docs/ARQUITETURA.md` (Visão geral e Próximos passos), `contexto/slack/arquitetura.md` (2019-07-01 e 2021-02-17).
