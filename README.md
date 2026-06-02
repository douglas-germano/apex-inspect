# Apex Inspect

Plataforma SaaS-enabled para gestão de inspeções técnicas, equipamentos, laudos e conformidade normativa da Apex Engenharia.

## Stack

- Backend: FastAPI, SQLAlchemy, Alembic, JWT
- Banco: PostgreSQL
- Frontend: Next.js
- PDF: HTML + WeasyPrint, com arquitetura isolada em serviço
- Uploads: armazenamento local inicial, preparado por interface para S3/Supabase Storage

## Rodando com Docker

```bash
docker compose up --build
```

Serviços:

- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- Swagger: http://localhost:8000/docs
- API v1: http://localhost:8000/api/v1

Credenciais iniciais:

- E-mail: `admin@apexengenharia.com.br`
- Senha: `admin123`

## Desenvolvimento local

Backend:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
python -m app.db.seed
uvicorn app.main:app --reload
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

## Módulos

- Autenticação e usuários com perfis `admin`, `engenheiro`, `tecnico` e `cliente`
- Empresas clientes
- Equipamentos e cálculo automático de vencimento
- Inspeções e checklist flexível por template
- Laudos versionáveis com geração e download de PDF
- Dashboard operacional
- Portal do cliente somente leitura

## Estrutura

```text
backend/app
  api/          Rotas REST
  core/         Config, segurança, erros
  db/           Sessão, base e seed
  models/       Modelos SQLAlchemy
  repositories/ Acesso a dados
  schemas/      Schemas Pydantic
  services/     Regras de negócio
  templates/    Templates HTML dos laudos

frontend
  app/          Rotas Next.js
  components/   Componentes reutilizáveis
  lib/          Cliente API e tipos
```
