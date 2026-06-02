# Arquitetura Apex Inspect

O Apex Inspect foi estruturado como monorepo para acelerar o desenvolvimento interno e permitir evolução gradual para SaaS multiempresa.

## Backend

O backend usa FastAPI com rotas agrupadas por domínio. A camada de serviço concentra regras de negócio como cálculo de vencimentos, finalização de inspeção e geração de laudos. Repositórios encapsulam acesso ao banco.

## Banco

PostgreSQL é o banco principal. Alembic versiona a estrutura. O modelo atual usa `company_id` como base para isolamento por cliente, permitindo evoluir para tenant formal sem redesenhar o domínio.

## Frontend

O frontend Next.js consome a API via `NEXT_PUBLIC_API_URL` e aplica o prefixo versionado `/api/v1` no cliente HTTP. O MVP mantém autenticação por JWT em `localStorage` para simplicidade operacional inicial. Em produção, recomenda-se migrar para cookies httpOnly.

## PDF e arquivos

Laudos são renderizados a partir de HTML e convertidos em PDF pelo serviço de relatórios. A camada `StorageService` grava localmente agora, mas isola o contrato para futura troca por S3 ou Supabase Storage.
