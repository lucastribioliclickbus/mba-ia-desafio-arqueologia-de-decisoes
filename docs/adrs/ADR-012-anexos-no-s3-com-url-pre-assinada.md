---
status: Accepted
date: 2021-08-10
decision-makers: Rafael Lima (CTO)
consulted: Thiago Fonseca (infraestrutura), Juliana Prado
depends-on: ADR-011
---

# ADR-012: Anexos no S3 com download por URL pré-assinada

- **Status:** Accepted
- **Data:** 2021-08-10
- **Relações:**
  - depends on [ADR-011](ADR-011-migracao-da-vps-para-a-aws.md)

## Contexto e problema

Em 2021-08-09 o Thiago subiu a segunda instância da aplicação atrás do balanceador. No dia seguinte a Clínica Movimento disse que "o anexo sumiu": o exame que a recepção tinha enviado de manhã dava 404, uma vez sim, uma vez não. Juliana explicou: os anexos iam para o disco local do servidor (pasta `anexos` dentro de `storage/app`), e o upload caía numa instância e o download na outra (`contexto/slack/arquitetura.md`, 2021-08-10). No mesmo incidente as sessões se perdiam pelo mesmo motivo ([ADR-013](ADR-013-sessoes-no-redis.md)).

Rafael mandou tirar a segunda instância até resolver. A pergunta era onde guardar os anexos para que qualquer instância os servisse.

## Fatores de decisão

- Rodar mais de uma instância da aplicação.
- Exames e documentos de saúde nunca podem ficar públicos.

## Opções consideradas

1. **Manter os anexos no disco local e voltar a uma instância.** Foi o paliativo imediato, não a solução.
2. **S3, com download por URL pré-assinada que expira em poucos minutos.**

**Needs Input:** não há registro de outras alternativas de armazenamento compartilhado avaliadas.

## Decisão

Opção 2. Rafael: "anexos vão pro S3. download por URL pré-assinada (`temporaryUrl`), expirando em poucos minutos. o arquivo nunca fica público".

- Infraestrutura (Thiago): bucket com bloqueio de acesso público e criptografia, e um papel para a aplicação só com put e get nele (pronto em 2021-08-12).
- Desenvolvimento: disco `s3` e um serviço S3 local no compose (`72295a3`).
- Código (Juliana): `app/Anexos/ArmazenamentoAnexos.php` grava no S3 e gera a URL temporária, e o `AnexoController` redireciona para ela (`1eec607`). No HEAD a validade é de 10 minutos.
- Migração: comando `anexos:migrar-para-s3`, que copia arquivo por arquivo e atualiza o caminho no banco (`220dd2e`). Foram cerca de 41 mil arquivos. Os arquivos locais foram apagados em 2021-08-19, depois de conferidas as contagens, e o comando foi removido em `d7a7363`.

## Consequências

### Positivas

- As duas instâncias voltaram ao balanceador em 2021-08-18, e o upload e o download funcionaram alternando instância (Marcos).
- O arquivo nunca fica público. O acesso exige login no painel (rota `GET /anexos/{id}`) e a URL gerada expira.

### Negativas

- Uma migração de dados com janela e conferência manual: 41 mil arquivos copiados e as contagens checadas antes de apagar o disco local.
- O envio passou a depender de metadados corretos no objeto: o content-type dos anexos precisou de correção logo depois (`6ac7756`).
- O ambiente local passou a precisar de um serviço compatível com S3: primeiro MinIO (`72295a3`), trocado em 2025 pelo s3mock (imagem da Adobe), que já cria o bucket na subida (`23ac85a`). Desde `1eec607`, como o navegador precisa alcançar a URL assinada, a configuração tem um endpoint público separado (`AWS_PUBLIC_ENDPOINT` no `.env.example`, `endpoint_publico` em `config/filesystems.php`).

## Evidências

- Commits: `72295a3`, `1eec607`, `220dd2e`, `6ac7756`, `e1f518b`, `d7a7363`, `23ac85a`.
- Arquivos: `app/Anexos/ArmazenamentoAnexos.php`, `app/Http/Controllers/AnexoController.php`, `config/filesystems.php`, `app/Console/Commands/MigrarAnexosParaS3.php`, `docker-compose.yml` (serviço `s3`).
- Rastros: `contexto/slack/arquitetura.md` (2021-08-10 a 2021-08-19), `docs/ARQUITETURA.md` (seção Anexos, estado anterior).
