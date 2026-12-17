---
status: Accepted
date: 2022-05-04
decision-makers: Rafael Lima (CTO)
consulted: Paula Mendes (DPO, consultoria externa), Helena Duarte (CEO)
informed: Juliana Prado, Marcos Teixeira, Thiago Fonseca, Beatriz Nogueira
---

# ADR-014: Criptografia em nível de campo para CPF e notas clínicas, com hash para busca por CPF

- **Status:** Accepted
- **Data:** 2022-05-04
- **Relações:** nenhuma

## Contexto e problema

Depois do incidente de deploy de 2022-04-12, o time avaliava deixar de separar cada clínica num schema próprio e guardar todas juntas, identificadas por uma coluna. Rafael e Helena consultaram a DPO, Paula Mendes. Na resposta de 2022-05-03 ela explicou que unificar não é proibido pela LGPD, mas "muda o nível de proteção que hoje vem 'de graça' pela separação" (`contexto/emails/2022-05-03-dpo-criptografia.md`).

A pergunta era que proteção adicional os dados sensíveis precisariam para que a unificação fosse aceitável.

## Fatores de decisão

- A DPO apontou dois campos: notas clínicas, que são dado de saúde (sensível), e o CPF dos pacientes.
- Com todas as clínicas na mesma tabela, uma consulta mal escrita ou um acesso direto ao banco não pode expor esses dados em texto claro.
- A recepção busca paciente por CPF "o tempo todo", e a busca precisa continuar funcionando.

## Opções consideradas

1. **Contar só com a criptografia em repouso do banco gerenciado**, que já estava ativa na AWS. A DPO a considerou insuficiente: protege contra o roubo de um disco ou backup, mas "não protege contra acesso pela aplicação nem contra consultas".
2. **Criptografia em nível de campo pela aplicação** para notas clínicas e CPF, com uma "impressão digital" do CPF (hash com chave secreta, guardada fora do banco) para a busca.
3. **Unificar primeiro e "criptografar depois"**, ou fazer as duas coisas ao mesmo tempo. A DPO recomendou não fazer assim.

## Decisão

Opção 2, feita **antes** de qualquer unificação. Rafael respondeu em 2022-05-04: "Vamos fazer a criptografia de CPF e notas clínicas antes de qualquer unificação, com o hash para a busca por CPF do jeito que você descreveu". A data é a dessa resposta.

Implementação:

- `1be1d22` (2022-05-10): cast `encrypted` do Laravel em `cpf` (`Paciente`) e `notas_clinicas` (`Agendamento`), e a coluna `cpf` muda para `text`;
- `98ff77d` (2022-05-12): coluna `cpf_hash` com HMAC-SHA256 e chave própria (`CPF_HASH_KEY`), e busca de paciente por CPF pelo hash (`app/Criptografia/HashCpf.php`);
- `1896d92` (2022-05-17): comando `pacientes:criptografar`, que converte os dados existentes;
- `0b019de` (2022-05-24): testes de criptografia e de busca por CPF.

A ata de 2022-05-20 registra os casts e o `cpf_hash` em produção desde 17/05 e põe a criptografia como condição para a unificação ([ADR-015](ADR-015-schema-unico-com-tenant-id.md)).

## Consequências

### Positivas

- Quem consulta a tabela diretamente vê texto cifrado em `cpf` e `notas_clinicas`, e só a aplicação, com a chave, lê o conteúdo.
- A busca por CPF continua, comparando o hash (`PacienteController::busca`). A checagem de CPF duplicado no cadastro usa o mesmo hash.
- Cumpre a condição que permitiu a unificação de 2022.

### Negativas

- O CPF deixa de ser pesquisável pelo banco: só há busca exata pelo CPF completo, via hash.
- Os dados já gravados tiveram de ser convertidos em todos os schemas (`pacientes:criptografar`), e a ata deixou essa confirmação como ação pendente.
- Há duas chaves a guardar fora do banco: a da aplicação, usada pelo cast `encrypted`, e a `CPF_HASH_KEY`. A DPO pediu que a chave do hash ficasse "separada do banco, como a chave de criptografia".

## Needs Input

- Gestão e rotação das chaves (a da aplicação e a `CPF_HASH_KEY`): o tema não aparece nas fontes.
- Confirmação de que a conversão rodou em todos os schemas sem pendência. Era ação da Juliana com prazo em 2022-05-27, e não há registro do resultado.
- Se as demais recomendações da DPO foram feitas: atualizar o RIPD e restringir e registrar o acesso direto ao banco de produção.

## Evidências

- Commits: `1be1d22`, `98ff77d`, `1896d92`, `0b019de`.
- Arquivos: `app/Models/Paciente.php`, `app/Models/Agendamento.php`, `app/Criptografia/HashCpf.php`, `app/Console/Commands/CriptografarDadosPacientes.php`, `database/migrations/2022_05_12_110000_add_cpf_hash_to_pacientes_table.php`, `config/app.php`.
- Rastros: `contexto/emails/2022-05-03-dpo-criptografia.md`, `contexto/atas/2022-05-20-reuniao-tenancy.md` (Condição para a migração).
