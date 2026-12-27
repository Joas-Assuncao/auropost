# Research: Idea Bank

**Feature**: 002-idea-bank
**Date**: 2026-05-22

---

## Decision 1: Upload de Arquivos de Referência — S3 Presigned URL

**Decision**: Upload direto do browser para S3 via presigned URL gerada por Lambda. A Lambda não recebe nem processa o binário do arquivo.

**Rationale**: As Lambdas do projeto têm `memorySize: 128MB` e timeout padrão baixo. Fazer proxy de upload de imagens via Lambda causaria timeout para arquivos maiores e custo desnecessário. O padrão de presigned URL é o approach canônico para S3 + Lambda — a Lambda gera a URL com expiração de 5 min, o browser faz `PUT` direto para o S3 e notifica o backend com a key após sucesso.

**Alternatives considered**:
- Multipart upload via Lambda: descartado — binários não devem transitar pela Lambda no projeto.
- Armazenar no banco (base64): descartado — má prática, estoura payload do PostgreSQL, custo alto.

---

## Decision 2: Bucket S3 — Novo `IdeaReferencesBucket` vs. Reusar `ImagesBucket`

**Decision**: Novo bucket dedicado `IdeaReferencesBucket`.

**Rationale**: O `ImagesBucket` já existe para criativos gerados pela IA (assets de conteúdo publicado). Os arquivos do Idea Bank têm ciclo de vida diferente — são referências de trabalho do usuário, não assets públicos. Separar em um bucket dedicado permite: (a) política de acesso distinta (privado, acesso via presigned URL apenas); (b) lifecycle policy futura independente (ex: expirar após 1 ano de inatividade); (c) custo rastreável por funcionalidade.

**Alternatives considered**:
- Reutilizar `ImagesBucket` com prefixo: descartado — mistura responsabilidades e dificulta políticas de lifecycle independentes.

---

## Decision 3: Modelo Relacional — Tabelas Separadas vs. JSONB

**Decision**: Duas tabelas relacionais: `ideas` e `idea_reference_files`.

**Rationale**: Arquivos de referência têm atributos próprios (nome, tipo, tamanho, S3 key, URL) e precisam ser listados, deletados e atualizados individualmente. JSONB dificultaria queries de filtro e operações individuais em arquivos. Tabelas separadas seguem o padrão já estabelecido no projeto (normalização relacional).

**Alternatives considered**:
- JSONB column para arquivos: descartado — perda de queryabilidade e violação do padrão do projeto.
- Tabela única com array PostgreSQL: descartado — mesmos problemas do JSONB.

---

## Decision 4: Componente `IdeaBankSelector` — Modal vs. Drawer

**Decision**: Modal (`Modal` do component-registry) para o seletor de ideias na tela de geração.

**Rationale**: A tela de geração de conteúdo já é densa. Um Modal centralizado dá foco na tarefa de seleção sem empurrar o layout da página. O Drawer (lateral) seria mais adequado para detalhes ou formulários longos, mas o seletor é uma lista compacta + filtro. O Modal já está implementado no component-registry com comportamento de backdrop click e acessibilidade.

**Alternatives considered**:
- Drawer lateral: descartado — adequado para formulários, não para seleção de item de lista.
- Inline dropdown/combobox: descartado — ideias têm preview com descrição, canal e prioridade, que precisam de espaço visual.

---

## Decision 5: Status Transitions — Frontend-driven vs. Backend-enforced

**Decision**: Backend enforça as transições válidas de status em `idea-update-status`. Frontend envia o status desejado e o backend valida se a transição é permitida a partir do status atual.

**Rationale**: Regras de negócio de status não devem viver apenas no frontend — facilmente burladas e difíceis de manter consistentes. O backend é a fonte de verdade. Frontend apenas exibe as ações disponíveis para o status atual (UX), mas a validação real acontece no service.

**Transitions válidas**:
```
Suggested  → Approved
Suggested  → Rejected
Approved   → In Calendar   (feito pelo sistema de calendário, não pelo usuário diretamente)
Approved   → Archived
Rejected   → Suggested     (Restore)
```

---

## Decision 6: Scoping — Workspace

**Decision**: Toda ideia pertence a um `workspace_id`. A Lambda extrai o `workspace_id` do contexto do usuário autenticado (via Cognito `sub` + lookup no banco).

**Rationale**: O sistema é multi-tenant por workspace. Consistente com o padrão das outras entidades do projeto (content, schedule etc.).

---

## Decision 7: Filtros no Backend vs. Frontend

**Decision**: Filtros de status, prioridade e canal são aplicados via query params no endpoint `GET /ideas`. Busca por texto é `ILIKE` no PostgreSQL (título + descrição).

**Rationale**: O banco de dados é mais eficiente para filtrar grandes volumes. Filtrar no frontend implicaria buscar todos os registros sempre. Consistente com o padrão de `IGetAllUsersParams` já no projeto.

---

## Decision 8: IdeaBankSelector — API separada ou reusar `idea-list`?

**Decision**: Reusar o endpoint `GET /ideas?status=approved` com o filtro de status. O `IdeaBankSelector` usa o mesmo React Query hook `useIdeas({ status: 'approved' })`.

**Rationale**: Não há necessidade de endpoint específico — o filtro de status já resolve o caso de uso. Reduz duplicação de código.
