# Tasks: Idea Bank (Banco de Ideias)

**Input**: Design documents from `specs/002-idea-bank/`
**Prerequisites**: plan.md ✅ · spec.md ✅ · research.md ✅ · data-model.md ✅ · contracts/ ✅

**Tests**: Not explicitly requested — test tasks omitted from implementation phases. Lint is mandatory per CLAUDE.md.

**Organization**: Tasks grouped by user story. US1 (criar ideia) + US3 (integração geração) são ambas P1 — US3 depende de US1/US2 para existir, então a ordem é US1 → US2 → US3 → US4.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Pode rodar em paralelo (arquivos diferentes, sem dependências incompletas)
- **[Story]**: User story correspondente (US1, US2, US3, US4)

---

## Phase 1: Setup (Infraestrutura Compartilhada)

**Purpose**: Provisionar o bucket S3, registrar Lambdas no Serverless e criar a estrutura de pastas do backend.

- [X] T001 Criar `backend/sls/resources/IdeaReferencesBucket.yml` com S3 bucket privado, CORS para PUT/GET e lifecycle rule conforme `contracts/s3-presigned.md`
- [X] T002 Registrar `IdeaReferencesBucket` e `IdeaReferencesBucketPolicy` em `backend/serverless.yml` (seção `resources.Resources`) e adicionar `IdeaReferencesBucketName` em `resources.Outputs`
- [X] T003 [P] Adicionar `IDEA_REFERENCES_BUCKET: !Ref IdeaReferencesBucket` em `backend/sls/config/env.yml`
- [X] T004 [P] Adicionar permissões `s3:PutObject`, `s3:DeleteObject`, `s3:GetObject` para `IdeaReferencesBucket` em `backend/sls/config/role.yml`
- [X] T005 Criar `backend/sls/functions/idea.yml` com definições das 7 Lambdas: `ideaCreate` (POST /ideas), `ideaList` (GET /ideas), `ideaGet` (GET /ideas/{id}), `ideaUpdate` (PATCH /ideas/{id}), `ideaUpdateStatus` (PATCH /ideas/{id}/status), `ideaDelete` (DELETE /ideas/{id}), `ideaPresignedUrl` (POST /ideas/{id}/reference-files/presigned-url) — todas com `authorizer: CognitoAuthorizer`
- [X] T006 Registrar `${file(./sls/functions/idea.yml)}` na seção `functions` de `backend/serverless.yml`
- [X] T007 [P] Criar pastas de funções: `backend/functions/idea-create/`, `idea-list/`, `idea-get/`, `idea-update/`, `idea-update-status/`, `idea-delete/`, `idea-presigned-url/` (criar `__init__.py` em cada uma)

---

## Phase 2: Foundational (Pré-requisitos Bloqueantes)

**Purpose**: Entidades de banco, migration e types TypeScript que TODAS as user stories precisam antes de começar.

**⚠️ CRÍTICO**: Nenhuma user story pode começar antes dessa fase estar completa.

- [X] T008 Criar `backend/shared/db/models/idea.py` com SQLAlchemy models `Idea`, `IdeaReferenceFile`, enums `IdeaStatus`/`IdeaPriority` e dict `VALID_STATUS_TRANSITIONS` conforme `data-model.md`
- [X] T009 Registrar `Idea` e `IdeaReferenceFile` no `backend/shared/db/models/__init__.py` (ou equivalente de importação do Alembic)
- [X] T010 Criar migration Alembic em `backend/alembic/versions/` para tabelas `ideas` e `idea_reference_files` com todos os índices conforme `data-model.md` — rodar `alembic revision --autogenerate -m "add idea tables"` e ajustar o arquivo gerado
- [X] T011 [P] Criar `frontend/src/app/entities/idea.entity.ts` com todas as interfaces: `IIdea`, `IIdeaReferenceFile`, `IIdeaStatus`, `IIdeaPriority`, `IIdeaChannel`, `ICreateIdeaInput`, `IUpdateIdeaInput`, `IUpdateIdeaStatusInput`, `IGetIdeasParams`, `IIdeaPresignedUrlRequest`, `IIdeaPresignedUrlResponse`, `IIdeaGenerationContext` conforme `data-model.md`
- [X] T012 [P] Criar arquivos de tradução i18n — `frontend/src/app/i18n/locales/en/idea-bank.json`, `pt/idea-bank.json`, `es/idea-bank.json` — com chaves para todos os textos da feature: títulos, labels de status/prioridade/canal, ações (aprovar, rejeitar, restaurar, arquivar, criar, editar, excluir), mensagens de erro e placeholder do seletor
- [X] T013 [P] Registrar namespace `idea-bank` na configuração do i18next em `frontend/src/app/i18n/index.ts`

**Checkpoint**: Foundation ready — user stories podem começar.

---

## Phase 3: User Story 1 — Criar Ideia Manualmente (Priority: P1) 🎯 MVP

**Goal**: Usuário consegue criar uma ideia com título, descrição, prioridade, canais sugeridos, URL de referência e até 5 arquivos de referência. Ideia aparece na listagem com status "Suggested".

**Independent Test**: Acessar `/idea-bank`, clicar em "Nova Ideia", preencher formulário e verificar que a ideia aparece na lista.

### Backend — US1

- [X] T014 [US1] Implementar `backend/functions/idea-create/schemas.py` com `CreateIdeaRequest` (title, description, priority, channel_suggestions, reference_url) e `IdeaResponse` (todos os campos + reference_files)
- [X] T015 [US1] Implementar `backend/functions/idea-create/service.py` — função `create_idea(data, workspace_id, user_id)` que insere na tabela `ideas` com status `suggested` e retorna `IdeaResponse`
- [X] T016 [US1] Implementar `backend/functions/idea-create/router.py` e `handler.py` — `POST /ideas` com `get_current_user` dependency, extraindo `workspace_id` do usuário autenticado
- [X] T017 [P] [US1] Implementar `backend/functions/idea-list/schemas.py` com `IdeaListParams` (status, priority, channel, search opcionais) e `IdeaListResponse`
- [X] T018 [US1] Implementar `backend/functions/idea-list/service.py` — função `list_ideas(workspace_id, params)` com filtros opcionais (ILIKE para search, equality para status/priority/channel) ordenado por `created_at DESC`
- [X] T019 [US1] Implementar `backend/functions/idea-list/router.py` e `handler.py` — `GET /ideas` com query params mapeados para `IdeaListParams`
- [X] T020 [P] [US1] Implementar `backend/functions/idea-get/schemas.py`, `service.py`, `router.py` e `handler.py` — `GET /ideas/{idea_id}` retornando ideia com `reference_files` ou 404
- [X] T021 [P] [US1] Implementar `backend/functions/idea-presigned-url/schemas.py` com `PresignedUrlRequest` (file_name, file_type, file_size) e `PresignedUrlResponse`
- [X] T022 [US1] Implementar `backend/functions/idea-presigned-url/service.py` — valida tipo (png/jpeg/pdf), tamanho (≤10 MB) e limite (< 5 arquivos); cria `IdeaReferenceFile` no banco; gera presigned PUT URL com `boto3` usando `IDEA_REFERENCES_BUCKET`; S3 key: `{workspace_id}/{idea_id}/{file_id}/{sanitized_filename}`
- [X] T023 [US1] Implementar `backend/functions/idea-presigned-url/router.py` e `handler.py` — `POST /ideas/{idea_id}/reference-files/presigned-url`

### Frontend — US1

- [X] T024 [US1] Criar `frontend/src/app/services/idea/create.ts`, `list.ts`, `get-by-id.ts`, `get-presigned-url.ts` — funções individuais de API usando `httpClient` com tipagem das entities
- [X] T025 [US1] Criar `frontend/src/app/services/idea/index.ts` — objeto `ideaService` que agrupa todas as funções
- [X] T026 [US1] Criar `frontend/src/app/services/idea/hooks/query-keys.ts` — `IDEA_QUERY_KEYS` com `all`, `list(filters)`, `detail(id)`
- [X] T027 [US1] Criar `frontend/src/app/services/idea/hooks/use-ideas.ts` — hooks `useIdeas(params?)` e `useIdea(id)`
- [X] T028 [US1] Criar `frontend/src/app/services/idea/hooks/use-idea-upload.ts` — hook `useIdeaFileUpload` que chama `get-presigned-url`, faz PUT direto para S3 e invalida query da ideia
- [X] T029 [US1] Criar `frontend/src/app/services/idea/hooks/use-idea-mutations.ts` — hook `useCreateIdea` com `mutationFn` e `onSuccess` invalidando `IDEA_QUERY_KEYS.all`
- [X] T030 [US1] Criar `frontend/src/ui/pages/idea-bank/components/idea-form-modal/schema.ts` — Zod schema `ideaFormSchema` com campos obrigatórios (title, description, priority) e opcionais (channelSuggestions, referenceUrl)
- [X] T031 [US1] Criar `frontend/src/ui/pages/idea-bank/components/idea-form-modal/model.ts` — hook `useIdeaFormModel` usando `react-hook-form` + `zodResolver` + `useCreateIdea` + `useIdeaFileUpload`; gerencia lista de arquivos pendentes, upload e criação da ideia
- [X] T032 [US1] Criar `frontend/src/ui/pages/idea-bank/components/idea-form-modal/view.tsx` — UI com `Modal` do component-registry; campos: `Input` (title), `Textarea` (description), `Select` (priority), multi-select de canais (checkboxes), `Input` (referenceUrl), file dropzone (até 5 arquivos com preview); todos os textos via `t()` do namespace `idea-bank`
- [X] T033 [US1] Criar `frontend/src/ui/pages/idea-bank/components/idea-form-modal/index.tsx` — ViewModel `IdeaFormModal` conectando model + view; prop `open`/`onClose`
- [X] T034 [US1] Criar `frontend/src/ui/pages/idea-bank/components/idea-card/view.tsx` — card usando `Card` + `Badge` do component-registry; exibe título, descrição truncada, prioridade, canais, data, thumbnails dos arquivos de referência; sem lógica
- [X] T035 [US1] Criar `frontend/src/ui/pages/idea-bank/components/idea-card/index.tsx` — ViewModel `IdeaCard` recebendo `IIdea` como prop
- [X] T036 [US1] Criar `frontend/src/ui/pages/idea-bank/view.tsx` — grid de `IdeaCard`s; estado vazio quando sem ideias; `Button` "Nova Ideia" abrindo modal; `Spinner` durante loading; todos os textos via `t()`
- [X] T037 [US1] Criar `frontend/src/ui/pages/idea-bank/model.ts` — hook `useIdeaBankModel` usando `useIdeas()` e estado do modal (`isFormOpen`)
- [X] T038 [US1] Criar `frontend/src/ui/pages/idea-bank/index.tsx` — ViewModel `IdeaBankPage` conectando `useIdeaBankModel` + `IdeaBankView` + `IdeaFormModal`
- [X] T039 [US1] Criar rotas TanStack Router: `frontend/src/app/routes/idea-bank.tsx` (definição + `beforeLoad` auth guard) e `frontend/src/app/routes/idea-bank.lazy.tsx` (import lazy de `IdeaBankPage`)
- [X] T040 [US1] Adicionar link `/idea-bank` na navegação lateral (sidebar) do app

**Checkpoint**: User Story 1 completa — usuário consegue criar ideias e visualizá-las em `/idea-bank`.

---

## Phase 4: User Story 2 — Gerenciar Status das Ideias (Priority: P2)

**Goal**: Usuário consegue aprovar, rejeitar, restaurar e arquivar ideias. Transições de status são validadas no backend.

**Independent Test**: Criar uma ideia, clicar "Aprovar" e verificar que o status muda para "Approved" e as ações disponíveis mudam. Verificar que transições inválidas retornam erro 400.

### Backend — US2

- [X] T041 [US2] Implementar `backend/functions/idea-update-status/schemas.py` com `UpdateStatusRequest` (status: IdeaStatus) e `IdeaResponse`
- [X] T042 [US2] Implementar `backend/functions/idea-update-status/service.py` — função `update_idea_status(idea_id, new_status, workspace_id)` que valida a transição usando `VALID_STATUS_TRANSITIONS`; retorna 400 com mensagem descritiva se inválida; retorna 404 se não encontrada ou de outro workspace
- [X] T043 [US2] Implementar `backend/functions/idea-update-status/router.py` e `handler.py` — `PATCH /ideas/{idea_id}/status`
- [X] T044 [P] [US2] Implementar `backend/functions/idea-update/schemas.py`, `service.py`, `router.py` e `handler.py` — `PATCH /ideas/{idea_id}` com campos opcionais (title, description, priority, channel_suggestions, reference_url); não altera status
- [X] T045 [P] [US2] Implementar `backend/functions/idea-delete/schemas.py`, `service.py`, `router.py` e `handler.py` — `DELETE /ideas/{idea_id}` com cascade: (1) buscar todos `IdeaReferenceFile` da ideia, (2) deletar objetos S3 usando `boto3.delete_objects`, (3) deletar ideia do banco (cascade no ORM remove os `idea_reference_files`)

### Frontend — US2

- [X] T046 [US2] Adicionar `update.ts`, `update-status.ts`, `delete.ts`, `delete-reference-file.ts` em `frontend/src/app/services/idea/` e registrar em `ideaService`
- [X] T047 [US2] Adicionar hooks `useUpdateIdeaStatus`, `useUpdateIdea`, `useDeleteIdea` em `frontend/src/app/services/idea/hooks/use-idea-mutations.ts` — cada um invalida as queries corretas via `IDEA_QUERY_KEYS`
- [X] T048 [P] [US2] Criar `frontend/src/ui/pages/idea-bank/components/idea-status-badge/index.tsx` — componente `IdeaStatusBadge` usando `Badge` do component-registry com variante de cor por status (suggested→outline, approved→success, in_calendar→info, rejected→destructive, archived→secondary); texto via `t()`
- [X] T049 [US2] Atualizar `frontend/src/ui/pages/idea-bank/components/idea-card/view.tsx` — adicionar `IdeaStatusBadge` e botões de ação contextuais por status: Suggested→(Aprovar, Rejeitar, Editar), Approved→(Arquivar), Rejected→(Restaurar); usando `Button` do component-registry com variantes apropriadas; prop `onStatusChange`, `onEdit`
- [X] T050 [US2] Atualizar `frontend/src/ui/pages/idea-bank/components/idea-card/index.tsx` — receber e passar `onStatusChange`/`onEdit` conectados às mutations do model
- [X] T051 [US2] Atualizar `frontend/src/ui/pages/idea-bank/model.ts` — adicionar `useUpdateIdeaStatus`, `useDeleteIdea`, handlers de status change e estado do modal de edição
- [X] T052 [US2] Atualizar `frontend/src/ui/pages/idea-bank/components/idea-form-modal/model.ts` — suportar modo de edição (recebe `IIdea` opcional); usar `useUpdateIdea` quando em modo edit
- [X] T053 [US2] Atualizar `frontend/src/ui/pages/idea-bank/index.tsx` — passar handlers de status e edit para `IdeaBankView`

**Checkpoint**: User Stories 1 e 2 completas — CRUD de ideias + ciclo de status funcionando.

---

## Phase 5: User Story 3 — Usar Ideia como Template na Geração (Priority: P1)

**Goal**: Na tela de geração de post/imagem para agendamento, botão "Buscar do Idea Bank" abre modal com ideias aprovadas. Ao selecionar, o contexto (título, descrição, canais, arquivos) é carregado como template para a IA.

**Independent Test**: Acessar tela de geração de conteúdo, clicar no botão, selecionar uma ideia aprovada e verificar que os campos são preenchidos com os dados da ideia selecionada.

- [X] T054 [US3] Criar `frontend/src/app/services/idea/get-presigned-download-url.ts` — função que chama endpoint para gerar presigned GET URL de um `IdeaReferenceFile` (necessário para exibir previews no seletor)
- [X] T055 [US3] Criar `frontend/src/ui/pages/idea-bank/components/idea-bank-selector/view.tsx` — UI do seletor usando `Modal` do component-registry (tamanho large); lista de ideias com status "approved" em cards compactos (título, descrição truncada, prioridade, canais); campo de busca por texto no topo; mensagem de estado vazio quando não há ideias aprovadas (com link para `/idea-bank`); `Spinner` durante loading; todos os textos via `t()`
- [X] T056 [US3] Criar `frontend/src/ui/pages/idea-bank/components/idea-bank-selector/model.ts` — hook `useIdeaBankSelectorModel` usando `useIdeas({ status: 'approved' })` + estado de busca local (filter pelo título/descrição no client-side para responsividade)
- [X] T057 [US3] Criar `frontend/src/ui/pages/idea-bank/components/idea-bank-selector/index.tsx` — ViewModel `IdeaBankSelector` com props: `open`, `onClose`, `onSelect: (context: IIdeaGenerationContext) => void`; ao selecionar uma ideia, monta o `IIdeaGenerationContext` com título, descrição, channelSuggestions e presigned URLs dos arquivos de referência
- [X] T058 [US3] Localizar a tela de geração de conteúdo/post para agendamento no codebase (verificar `frontend/src/ui/pages/content-generate/` ou equivalente)
- [X] T059 [US3] Adicionar botão "Buscar do Idea Bank" na tela de geração (próximo ao campo de prompt/contexto da IA) — usando `Button` variant `secondary` do component-registry; ao clicar abre `IdeaBankSelector`
- [X] T060 [US3] Integrar `IIdeaGenerationContext` no formulário de geração — quando o usuário seleciona uma ideia, pré-popular os campos de contexto da IA (título → campo de título/assunto, descrição → campo de prompt/brief, channelSuggestions → canal selecionado se aplicável); adicionar indicador visual "Template: [título da ideia]" com botão X para limpar

**Checkpoint**: User Story 3 completa — fluxo completo Idea Bank → Geração de conteúdo funcionando.

---

## Phase 6: User Story 4 — Filtrar e Buscar Ideias (Priority: P3)

**Goal**: Usuário filtra ideias por status, prioridade e canal. Busca por texto funciona em título e descrição. Filtros funcionam também dentro do `IdeaBankSelector`.

**Independent Test**: Criar ideias com diferentes status/prioridades, aplicar filtros e verificar que apenas as corretas aparecem.

- [X] T061 [US4] Criar `frontend/src/ui/pages/idea-bank/components/idea-filters/index.tsx` — componente `IdeaFilters` com `Select` (status), `Select` (priority), `Select` (channel), `Input` (busca por texto) usando components do registry; emite `onFiltersChange: (params: IGetIdeasParams) => void`
- [X] T062 [US4] Atualizar `frontend/src/ui/pages/idea-bank/model.ts` — adicionar estado `filters: IGetIdeasParams` e passar para `useIdeas(filters)` — a API já suporta os filtros via query params
- [X] T063 [US4] Atualizar `frontend/src/ui/pages/idea-bank/view.tsx` — integrar `IdeaFilters` acima do grid de cards; mostrar contagem de resultados; estado vazio específico quando filtros não encontram resultados vs. quando banco está vazio
- [X] T064 [US4] Atualizar `frontend/src/ui/pages/idea-bank/components/idea-bank-selector/view.tsx` — adicionar filtro de canal dentro do seletor (campo `Select` canal antes da lista); usar filter local client-side (sem nova chamada de API) para responsividade

**Checkpoint**: Todas as user stories completas.

---

## Phase 7: Polish & Cross-Cutting

**Purpose**: Lint, testes obrigatórios (por política do projeto) e verificações finais.

- [X] T065 [P] Rodar `ruff check .` em `backend/` e corrigir todos os erros antes de finalizar
- [X] T066 [P] Rodar `npm run lint` em `frontend/` e corrigir todos os warnings/erros antes de finalizar
- [X] T067 Escrever testes Pytest para `backend/functions/idea-create/` e `backend/functions/idea-update-status/` em `backend/tests/functions/idea-create/test_service.py` e `backend/tests/functions/idea-update-status/test_service.py` — cobrir: criação bem-sucedida, validação de campos obrigatórios, transições de status válidas e inválidas
- [X] T068 [P] Escrever testes Vitest para `IdeaFormModal` em `frontend/src/ui/pages/idea-bank/components/idea-form-modal/index.spec.tsx` — cobrir: render, validação do formulário, submissão
- [X] T069 Verificar que `IDEA_REFERENCES_BUCKET` está no `.env.example` (ou equivalente) para documentar a variável de ambiente necessária
- [X] T070 [P] Adicionar `idea-bank` na sidebar/nav do app com ícone apropriado e tradução en/pt/es

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: Sem dependências — pode iniciar imediatamente
- **Foundational (Phase 2)**: Depende de Phase 1 — bloqueia todas as user stories
- **US1 (Phase 3)**: Depende de Phase 2 — MVP mínimo
- **US2 (Phase 4)**: Depende de Phase 2 — pode rodar em paralelo com US1 (backend diferente)
- **US3 (Phase 5)**: Depende de US1 e US2 (precisa de ideias aprovadas para selecionar)
- **US4 (Phase 6)**: Depende de US1 — pode rodar em paralelo com US2/US3
- **Polish (Phase 7)**: Depende de todas as user stories desejadas

### User Story Dependencies

- **US1 (P1)**: Core da feature — inicia após Foundational
- **US2 (P2)**: Backend pode iniciar após Foundational; frontend depende do `IdeaCard` de US1
- **US3 (P1)**: Depende de US1 e US2 (precisa de ideias com status "approved" para existir)
- **US4 (P3)**: Depende de US1; extensão da listagem e seletor

### Within Each User Story

- ORM models → migration → service → router/handler (backend)
- entities → service functions → query hooks → mutation hooks → componentes → page → route (frontend)

### Parallel Opportunities

- T003 + T004 podem rodar juntos (arquivos diferentes dentro de `sls/config/`)
- T017, T020, T021 (backend US1) podem rodar em paralelo com T031–T033 (frontend schema/model)
- T044 + T045 (backend US2) podem rodar em paralelo
- T048 (IdeaStatusBadge) pode rodar em paralelo com T046–T047 (mutations)
- T065 (ruff) + T066 (eslint) + T067 (pytest) + T068 (vitest) podem rodar em paralelo

---

## Parallel Example: User Story 1

```bash
# Backend — rodar em paralelo após T008-T010 (foundation):
Task T014: backend/functions/idea-create/schemas.py
Task T017: backend/functions/idea-list/schemas.py
Task T020: backend/functions/idea-get/ (completo)
Task T021: backend/functions/idea-presigned-url/schemas.py

# Frontend — rodar em paralelo após T011-T013 (foundation):
Task T024-T026: service functions + index + query-keys
Task T030:      idea-form-modal/schema.ts
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (S3 bucket + serverless config)
2. Complete Phase 2: Foundational (ORM + migration + entities + i18n)
3. Complete Phase 3: User Story 1 (CRUD de ideias + listagem)
4. **STOP e VALIDE**: Criar uma ideia em `/idea-bank` e verificar que aparece na lista
5. Demo: Idea Bank básico funcional

### Incremental Delivery

1. Setup + Foundational → infraestrutura pronta
2. US1 → criar e listar ideias (MVP!)
3. US2 → ciclo de status completo
4. US3 → integração com geração de conteúdo (diferencial da feature)
5. US4 → filtros e busca (polish de UX)

### Parallel Team Strategy

Com dois desenvolvedores:
- **Dev A**: Phase 1 + Phase 2 (infra) → US1 backend → US2 backend
- **Dev B**: aguarda Phase 2 → US1 frontend → US3 frontend
- US4: qualquer dev após US1 frontend estar completo

---

## Notes

- [P] = arquivos diferentes, sem dependências incompletas
- [Story] label mapeia para user story do spec.md para rastreabilidade
- Cada user story é independentemente testável e entregável
- Sempre rodar `ruff check .` (backend) e `npm run lint` (frontend) antes de finalizar
- Fazer commit após cada checkpoint de user story
- S3 presigned URL: nunca passar binários pela Lambda — sempre PUT direto do browser para S3
- Todos os textos visíveis ao usuário DEVEM usar `t()` do namespace `idea-bank` (en/pt/es obrigatório)
- `IdeaReferencesBucket` é **privado** — diferente do `ImagesBucket` que tem acesso público
