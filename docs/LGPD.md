# Conformidade com a LGPD — Apex Inspect

Este documento descreve como o Apex Inspect trata dados pessoais em conformidade com a
**Lei nº 13.709/2018 (LGPD)** e serve como base para o **Registro das Operações de Tratamento**
(Art. 37) e o atendimento aos **direitos do titular** (Art. 18).

## 1. Papéis

- **Controlador:** Apex Engenharia.
- **Encarregado (DPO):** configurável em `DPO_NAME` / `DPO_EMAIL` (padrão `privacidade@apexengenharia.com.br`).

## 2. Registro das Operações de Tratamento (ROPA — Art. 37)

| Categoria de dados | Titulares | Finalidade | Base legal (Art. 7) | Retenção |
|---|---|---|---|---|
| Nome, e-mail, perfil, senha (hash) | Usuários do sistema | Autenticação e controle de acesso | Execução de contrato (V) | Enquanto ativo + `DATA_RETENTION_MONTHS` |
| Nome do responsável, e-mail, telefone | Responsáveis de empresas cliente | Contato técnico e emissão de laudos | Execução de contrato (V) / Legítimo interesse (IX) | Vigência do contrato |
| Inspetor, engenheiro, assinatura, fotos | Profissionais técnicos | Emissão de laudos de conformidade | Obrigação legal/regulatória (II) | Guarda legal do laudo |
| Logs de auditoria (IP, ação, ator) | Usuários do sistema | Segurança e rastreabilidade | Obrigação legal (II) / Legítimo interesse (IX) | `DATA_RETENTION_MONTHS` |

## 3. Direitos do titular (Art. 18)

| Direito | Como é atendido |
|---|---|
| Confirmação e acesso | `GET /api/v1/privacy/me/export` · tela **Meus Dados** |
| Portabilidade | Exportação em JSON legível (mesma rota) |
| Correção | Edição de cadastro (`PATCH /users/{id}`) ou via DPO |
| Anonimização/eliminação | `POST /api/v1/privacy/users/{id}/anonymize` (admin) ou solicitação ao DPO |
| Revogação de consentimento | Contato com o DPO; consentimento registrado em `POST /privacy/consent` |
| Informação de tratamento | `GET /api/v1/privacy/info` · Política de Privacidade (`/privacidade`) |

Laudos técnicos possuem **guarda legal própria**; ao anonimizar um titular, os registros de
laudos/inspeções são preservados sem dados identificáveis (Art. 16, I).

## 4. Medidas de segurança (Art. 46)

- Senhas com hash **bcrypt**; autenticação via **JWT**.
- `SECRET_KEY` **validado** em produção (mínimo 32 caracteres, proíbe valor padrão).
- **Cabeçalhos de segurança** HTTP e HSTS em produção (`app/main.py`).
- **CORS** restrito a origens configuradas (`CORS_ORIGINS`).
- **Controle de acesso por perfil** (`require_roles`) e escopo por empresa (`ensure_company_scope`).
- **Log de auditoria** (`audit_logs`) das operações sensíveis: login, download de laudo,
  exportação, consentimento e anonimização.

## 5. Configuração (variáveis de ambiente)

Ver `backend/.env.example`. Em produção, defina obrigatoriamente:
`ENVIRONMENT=production`, `SECRET_KEY` forte, `CORS_ORIGINS`, `DPO_EMAIL`.

## 6. Pendências recomendadas (fora do escopo de código)

- Servir a aplicação **somente via HTTPS/TLS**.
- Definir **contrato/aditivo de tratamento** com operadores (hospedagem, e-mail).
- Plano de **resposta a incidentes** e comunicação à ANPD (Art. 48).
- Avaliar mover o token do `localStorage` para **cookie httpOnly** (mitiga XSS).
