# Pipeline CI/CD

> Documentação dos workflows GitHub Actions do projeto Auropost.

---

## Arquivos

| Arquivo | Escopo |
|---|---|
| `.github/workflows/backend.yml` | Lambda Python + Alembic + Serverless Framework |
| `.github/workflows/frontend.yml` | SPA Vite + S3 + CloudFront |

---

## Gatilhos

Ambos os workflows disparam nas mesmas condições:

| Evento | Branches | Condição adicional |
|---|---|---|
| `push` | `main`, `develop` | Arquivos alterados no escopo do workflow |
| `pull_request` | `main`, `develop` | Arquivos alterados no escopo do workflow |

- **Backend**: dispara quando `backend/**` ou `.github/workflows/backend.yml` muda.
- **Frontend**: dispara quando `frontend/**` ou `.github/workflows/frontend.yml` muda.

---

## Backend (`backend.yml`)

### Fluxo

```
push/PR
  └── test (Lint & Test)          ← sempre roda
        ├── deploy-dev            ← só em push para develop
        └── deploy-prod           ← só em push para main
```

### Job: `test`

| Step | Comando | Observação |
|---|---|---|
| Setup Python 3.12 | `actions/setup-python@v5` | Cache de pip via `requirements*.txt` |
| Install dependencies | `pip install -r requirements.txt -r requirements-dev.txt` | Inclui deps de dev para testes |
| Lint | `ruff check .` | Zero tolerância a erros |
| Tests | `pytest -v --tb=short` | Roda com variáveis de ambiente fake (sem banco real) |

### Jobs: `deploy-dev` / `deploy-prod`

Ambos seguem a mesma sequência. A diferença é o `environment` (`dev` / `prod`) e o branch que dispara.

| Step | Comando | Observação |
|---|---|---|
| Setup Python 3.12 | `actions/setup-python@v5` | Apenas `requirements.txt` (sem dev) |
| Install dependencies | `pip install -r requirements.txt` | — |
| **Verificar única head do Alembic** | `alembic heads \| grep -c "(head)"` | Falha se houver mais de 1 head — ver seção abaixo |
| Run Alembic migrations | `alembic upgrade head` | Usa `DATABASE_URL` do environment |
| Setup Node.js | `actions/setup-node@v4` | Node 20, necessário para o Serverless CLI |
| Install Serverless | `npm install -g serverless@3` | — |
| Deploy | `serverless deploy --stage dev\|prod` | Publica Lambdas no AWS |

#### Variáveis / Secrets necessários (backend)

| Nome | Tipo | Usado em |
|---|---|---|
| `DATABASE_URL` | `vars` | Alembic migrations |
| `AWS_ACCESS_KEY_ID` | `secrets` | Deploy Serverless |
| `AWS_SECRET_ACCESS_KEY` | `secrets` | Deploy Serverless |
| `COGNITO_CLIENT_SECRET` | `secrets` | Deploy Serverless |
| `ALLOWED_ORIGINS` | `vars` | Deploy Serverless |
| `FRONTEND_URL` | `vars` | Deploy Serverless |
| `FRONTEND_URLS` | `vars` | Deploy Serverless (apenas dev) |
| `COOKIE_SECURE` | hardcoded `"true"` | Deploy Serverless |

---

## Frontend (`frontend.yml`)

### Fluxo

```
push/PR
  └── test (Lint & Test)          ← sempre roda
        ├── deploy-dev            ← só em push para develop
        └── deploy-prod           ← só em push para main
```

### Job: `test`

| Step | Comando |
|---|---|
| Setup Node.js 20 | `actions/setup-node@v4` com cache npm |
| Install dependencies | `npm ci` |
| Lint | `npm run lint` |
| Tests | `npm run test -- --run` |

### Jobs: `deploy-dev` / `deploy-prod`

| Step | O que faz |
|---|---|
| Setup Node.js 20 | — |
| Configure AWS credentials | `aws-actions/configure-aws-credentials@v4` |
| Get stack outputs | Busca `WebBucketName` e `WebDistributionId` do CloudFormation (`auropost-web-dev\|prod`) |
| Install frontend dependencies | `npm ci` |
| Build | `npm run build` com `VITE_API_URL` injetado |
| Deploy assets to S3 | `aws s3 sync dist/` — assets com cache longo (`max-age=31536000`), `index.html` sem cache |
| Invalidate CloudFront | `aws cloudfront create-invalidation --paths "/*"` |

#### Variáveis / Secrets necessários (frontend)

| Nome | Tipo | Usado em |
|---|---|---|
| `AWS_ACCESS_KEY_ID` | `secrets` | Credenciais AWS |
| `AWS_SECRET_ACCESS_KEY` | `secrets` | Credenciais AWS |
| `VITE_API_URL` | `vars` | Build do frontend |

---

## Guard: múltiplas heads do Alembic

> Adicionado em 2026-05-15 após incidente de pipeline quebrada por heads conflitantes.

### O que é

Quando dois branches criam migrações em paralelo com o mesmo número de revisão (ou sem encadear corretamente), o Alembic fica com múltiplos "heads" e `alembic upgrade head` falha com:

```
FAILED: Multiple head revisions are present for given argument 'head'
```

### Guard no CI

O step **"Verificar única head do Alembic"** roda antes do `alembic upgrade head` nos dois jobs de deploy. Ele conta quantas linhas com `(head)` existem na saída de `alembic heads` e falha o job se for mais de 1, exibindo o `alembic heads -v` para diagnóstico rápido.

### Como corrigir se o guard falhar

1. Rode localmente para identificar os heads conflitantes:
   ```bash
   cd backend
   alembic heads -v
   alembic current
   ```

2. **Se o banco NÃO aplicou a migration órfã** (caso mais comum): renomeie o arquivo órfão para o próximo número de revisão disponível e ajuste `revision` / `down_revision` dentro do arquivo para encadear depois do head atual.

3. **Se o banco JÁ aplicou ambos os heads**: crie uma merge migration:
   ```bash
   cd backend
   alembic merge -m "merge heads" heads
   ```
   Isso cria uma nova revisão com `down_revision` apontando para os dois heads, resolvendo o conflito sem reescrever histórico.

4. Verifique que voltou a um único head:
   ```bash
   alembic heads        # deve retornar 1 linha
   alembic upgrade head # deve passar sem erro
   ```

---

## Ambientes configurados no GitHub

| Environment | Branch de origem | Infra AWS |
|---|---|---|
| `dev` | `develop` | Stack `auropost-web-dev` |
| `prod` | `main` | Stack `auropost-web-prod` |
