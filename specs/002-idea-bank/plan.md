# Implementation Plan: Idea Bank (Banco de Ideias)

**Branch**: `002-idea-bank` | **Date**: 2026-05-22 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `specs/002-idea-bank/spec.md`

---

## Summary

O Idea Bank permite que o usuário cadastre, organize e gerencie ideias de conteúdo. O diferencial central é a integração com o pipeline de geração: na tela de geração de imagem/post para agendamento, um botão "Buscar do Idea Bank" permite que o usuário selecione uma ideia aprovada como template de contexto para a IA. A feature inclui um bucket S3 dedicado para armazenar imagens/arquivos de referência vinculados a cada ideia.

---

## Technical Context

**Language/Version**: Python 3.12 (backend) · TypeScript + React 19 (frontend)
**Primary Dependencies**: FastAPI + Mangum (backend) · TanStack Query + React Hook Form + Zod (frontend)
**Storage**: PostgreSQL (Neon Serverless) via SQLAlchemy async — tabela `ideas` + tabela `idea_reference_files` · S3 bucket dedicado para uploads de referência
**Testing**: Pytest + pytest-asyncio + TestClient (backend) · Vitest + React Testing Library (frontend)
**Target Platform**: AWS Lambda + API Gateway (backend) · S3 + CloudFront SPA (frontend)
**Project Type**: Web SaaS (monorepo fullstack — backend Serverless + frontend SPA)
**Performance Goals**: Listagem de ideias < 300ms · Upload de referências via presigned URL (sem latência de proxy Lambda)
**Constraints**: Máx. 5 arquivos por ideia · PNG/JPEG/PDF · Upload via S3 presigned URL (não transitar binários pela Lambda) · Ideias scoped por workspace
**Scale/Scope**: MVP — single workspace por usuário; sem paginação obrigatória na v1 (mas estrutura preparada)

---

## Constitution Check

*GATE: Nenhuma violação identificada.*

| Princípio                   | Status | Observação                                                                 |
| --------------------------- | ------ | -------------------------------------------------------------------------- |
| Uma Lambda por endpoint     | ✅     | Cada rota REST do Idea Bank = uma Lambda separada                          |
| Pydantic para I/O           | ✅     | Todos os schemas definidos em `schemas.py`                                 |
| SQLAlchemy + Alembic        | ✅     | Novas tabelas via migration Alembic                                        |
| MVVM no Frontend            | ✅     | Página e componentes seguem `index.tsx / model.ts / view.tsx / schema.ts`  |
| i18n obrigatório            | ✅     | Namespace `idea-bank` adicionado em `en`, `pt`, `es`                       |
| React Query para data fetch | ✅     | Nenhum fetch em `useEffect`                                                |
| S3 Presigned URLs           | ✅     | Upload de arquivos via presigned URL (não passar binários pela Lambda)     |
| component-registry.tsx      | ✅     | UI utiliza `Card`, `Badge`, `Button`, `Modal`, `Input`, `Textarea`, `Select`, `Drawer` do registry |

---

## Project Structure

### Documentation (esta feature)

```
specs/002-idea-bank/
├── plan.md              # Este arquivo
├── research.md          # Phase 0 — decisões técnicas
├── data-model.md        # Phase 1 — modelo relacional
├── contracts/
│   ├── idea-endpoints.md   # Contratos REST da API
│   └── s3-presigned.md     # Contrato de upload via S3
└── tasks.md             # Phase 2 — gerado pelo /speckit.tasks
```

### Source Code

```
backend/
├── functions/
│   ├── idea-create/
│   │   ├── handler.py
│   │   ├── router.py
│   │   ├── schemas.py
│   │   └── service.py
│   ├── idea-list/
│   │   ├── handler.py
│   │   ├── router.py
│   │   ├── schemas.py
│   │   └── service.py
│   ├── idea-get/
│   │   ├── handler.py
│   │   ├── router.py
│   │   ├── schemas.py
│   │   └── service.py
│   ├── idea-update/
│   │   ├── handler.py
│   │   ├── router.py
│   │   ├── schemas.py
│   │   └── service.py
│   ├── idea-update-status/
│   │   ├── handler.py
│   │   ├── router.py
│   │   ├── schemas.py
│   │   └── service.py
│   ├── idea-delete/
│   │   ├── handler.py
│   │   ├── router.py
│   │   ├── schemas.py
│   │   └── service.py
│   └── idea-presigned-url/
│       ├── handler.py
│       ├── router.py
│       ├── schemas.py
│       └── service.py
├── shared/
│   └── db/
│       └── models/
│           └── idea.py           # SQLAlchemy ORM — Idea + IdeaReferenceFile
├── alembic/
│   └── versions/
│       └── xxxx_add_idea_tables.py  # Migration Alembic
├── tests/
│   └── functions/
│       ├── idea-create/
│       │   └── test_service.py
│       ├── idea-list/
│       │   └── test_service.py
│       └── idea-update-status/
│           └── test_service.py
└── sls/
    ├── functions/
    │   └── idea.yml              # Definição das Lambdas do Idea Bank
    └── resources/
        └── IdeaReferencesBucket.yml  # S3 bucket para arquivos de referência

frontend/
└── src/
    ├── app/
    │   ├── entities/
    │   │   └── idea.entity.ts           # IIdea, IIdeaStatus, IIdeaPriority, IIdeaReferenceFile
    │   ├── services/
    │   │   └── idea/
    │   │       ├── index.ts             # ideaService (create, list, get, update, updateStatus, delete)
    │   │       ├── create.ts
    │   │       ├── list.ts
    │   │       ├── get-by-id.ts
    │   │       ├── update.ts
    │   │       ├── update-status.ts
    │   │       ├── delete.ts
    │   │       ├── get-presigned-url.ts
    │   │       └── hooks/
    │   │           ├── query-keys.ts    # IDEA_QUERY_KEYS
    │   │           ├── use-ideas.ts     # useIdeas, useIdea
    │   │           ├── use-idea-mutations.ts  # useCreateIdea, useUpdateIdea, useUpdateIdeaStatus, useDeleteIdea
    │   │           └── use-idea-upload.ts     # useIdeaFileUpload (presigned URL → S3)
    │   └── i18n/
    │       └── locales/
    │           ├── en/idea-bank.json
    │           ├── pt/idea-bank.json
    │           └── es/idea-bank.json
    └── ui/
        └── pages/
            └── idea-bank/
                ├── index.tsx            # IdeaBankPage (ViewModel)
                ├── view.tsx             # IdeaBankView
                ├── model.ts             # useIdeaBankModel
                └── components/
                    ├── idea-card/
                    │   ├── index.tsx    # IdeaCard
                    │   ├── view.tsx
                    │   └── model.ts
                    ├── idea-form-modal/
                    │   ├── index.tsx    # IdeaFormModal (create + edit)
                    │   ├── view.tsx
                    │   ├── model.ts
                    │   └── schema.ts
                    ├── idea-status-badge/
                    │   └── index.tsx    # IdeaStatusBadge (Badge do component-registry)
                    ├── idea-bank-selector/
                    │   ├── index.tsx    # IdeaBankSelector (modal de seleção p/ geração)
                    │   ├── view.tsx
                    │   └── model.ts
                    └── idea-filters/
                        ├── index.tsx    # IdeaFilters (status, prioridade, canal, busca)
                        └── model.ts

    # Rotas (TanStack Router)
    └── app/
        └── routes/
            ├── idea-bank.tsx         # Definição da rota + beforeLoad auth guard
            └── idea-bank.lazy.tsx    # Componente lazy
```

---

## Complexity Tracking

*Nenhuma violação de constitution identificada. Seção não aplicável.*

---

## Notes

- O bucket `IdeaReferencesBucket` segue o mesmo padrão de `LogoBucket.yml` — acesso privado, uploads via presigned URL (`PutObject`) e leitura via presigned URL ou URL direta com permissão controlada por IAM.
- A integração "Buscar do Idea Bank" na tela de geração de post será implementada como o componente `IdeaBankSelector` — um `Modal` (do component-registry) que pode ser importado por qualquer tela de geração existente ou futura.
- Toda a UI usa exclusivamente tokens do `component-registry.tsx`: `Card`, `Badge`, `Button`, `Modal`, `Drawer`, `Input`, `Textarea`, `Select`, `Spinner`, `Alert`.
