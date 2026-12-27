# Data Model: Idea Bank

**Feature**: 002-idea-bank
**Date**: 2026-05-22

---

## Entidades

### 1. `ideas` (tabela PostgreSQL)

| Coluna             | Tipo           | Constraints                          | Descrição                                      |
| ------------------ | -------------- | ------------------------------------ | ---------------------------------------------- |
| `id`               | UUID           | PK, default gen_random_uuid()        | Identificador único                            |
| `workspace_id`     | UUID           | NOT NULL, FK → workspaces.id         | Workspace ao qual a ideia pertence             |
| `title`            | VARCHAR(255)   | NOT NULL                             | Título da ideia                                |
| `description`      | TEXT           | NOT NULL                             | Descrição detalhada                            |
| `status`           | VARCHAR(50)    | NOT NULL, default 'suggested'        | Status (stored as string — ver enum abaixo)    |
| `priority`         | VARCHAR(20)    | NOT NULL, default 'medium'           | Prioridade (stored as string — ver enum abaixo)|
| `channel_suggestions` | TEXT[]      | NULLABLE                             | Array de canais sugeridos                      |
| `reference_url`    | VARCHAR(2048)  | NULLABLE                             | URL de referência externa                      |
| `created_by`       | UUID           | NOT NULL, FK → users.id              | Usuário que criou                              |
| `created_at`       | TIMESTAMP      | NOT NULL, default NOW()              | Data de criação                                |
| `updated_at`       | TIMESTAMP      | NOT NULL, default NOW(), on update   | Data de atualização                            |

**Enums (armazenados como string — padrão do projeto):**

```python
class IdeaStatus(str, enum.Enum):
    SUGGESTED   = "suggested"
    APPROVED    = "approved"
    IN_CALENDAR = "in_calendar"
    REJECTED    = "rejected"
    ARCHIVED    = "archived"

class IdeaPriority(str, enum.Enum):
    LOW    = "low"
    MEDIUM = "medium"
    HIGH   = "high"
    URGENT = "urgent"
```

**Índices:**

```sql
CREATE INDEX idx_ideas_workspace_id   ON ideas (workspace_id);
CREATE INDEX idx_ideas_status         ON ideas (workspace_id, status);
CREATE INDEX idx_ideas_priority       ON ideas (workspace_id, priority);
CREATE INDEX idx_ideas_created_at     ON ideas (workspace_id, created_at DESC);
```

**Full-text search (busca por título + descrição):**

```sql
-- Gerado na migration via GIN index para tsvector
CREATE INDEX idx_ideas_search ON ideas USING GIN (
    to_tsvector('portuguese', coalesce(title, '') || ' ' || coalesce(description, ''))
);
```

> **Nota**: A busca por texto usa `ILIKE` para simplicidade no MVP. O índice GIN está documentado para v2 se o volume de ideias crescer.

---

### 2. `idea_reference_files` (tabela PostgreSQL)

| Coluna       | Tipo          | Constraints                   | Descrição                                   |
| ------------ | ------------- | ----------------------------- | ------------------------------------------- |
| `id`         | UUID          | PK, default gen_random_uuid() | Identificador único                         |
| `idea_id`    | UUID          | NOT NULL, FK → ideas.id CASCADE DELETE | Ideia à qual o arquivo pertence    |
| `file_name`  | VARCHAR(255)  | NOT NULL                      | Nome original do arquivo                    |
| `file_type`  | VARCHAR(50)   | NOT NULL                      | MIME type (image/png, image/jpeg, application/pdf) |
| `file_size`  | INTEGER       | NOT NULL                      | Tamanho em bytes                            |
| `s3_key`     | VARCHAR(1024) | NOT NULL, UNIQUE              | Chave do objeto no S3                       |
| `s3_bucket`  | VARCHAR(255)  | NOT NULL                      | Nome do bucket S3                           |
| `created_at` | TIMESTAMP     | NOT NULL, default NOW()       | Data de upload                              |

**Constraints de negócio (enforçadas no service.py):**

- Máximo 5 arquivos por ideia
- Tipos permitidos: `image/png`, `image/jpeg`, `application/pdf`
- Tamanho máximo: 10 MB por arquivo

**Índice:**

```sql
CREATE INDEX idx_idea_reference_files_idea_id ON idea_reference_files (idea_id);
```

---

## ORM Models (SQLAlchemy)

```python
# backend/shared/db/models/idea.py

import enum
import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import ARRAY, UUID
from sqlalchemy.orm import relationship

from shared.db.models.base import Base


class IdeaStatus(str, enum.Enum):
    SUGGESTED   = "suggested"
    APPROVED    = "approved"
    IN_CALENDAR = "in_calendar"
    REJECTED    = "rejected"
    ARCHIVED    = "archived"


class IdeaPriority(str, enum.Enum):
    LOW    = "low"
    MEDIUM = "medium"
    HIGH   = "high"
    URGENT = "urgent"


VALID_STATUS_TRANSITIONS: dict[IdeaStatus, list[IdeaStatus]] = {
    IdeaStatus.SUGGESTED:   [IdeaStatus.APPROVED, IdeaStatus.REJECTED],
    IdeaStatus.APPROVED:    [IdeaStatus.IN_CALENDAR, IdeaStatus.ARCHIVED],
    IdeaStatus.REJECTED:    [IdeaStatus.SUGGESTED],
    IdeaStatus.IN_CALENDAR: [],
    IdeaStatus.ARCHIVED:    [],
}


class Idea(Base):
    __tablename__ = "ideas"

    id               = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id     = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    created_by       = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    title            = Column(String(255), nullable=False)
    description      = Column(Text, nullable=False)
    status           = Column(String(50), nullable=False, default=IdeaStatus.SUGGESTED)
    priority         = Column(String(20), nullable=False, default=IdeaPriority.MEDIUM)
    channel_suggestions = Column(ARRAY(String), nullable=True)
    reference_url    = Column(String(2048), nullable=True)
    created_at       = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at       = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    reference_files  = relationship("IdeaReferenceFile", back_populates="idea", cascade="all, delete-orphan")


class IdeaReferenceFile(Base):
    __tablename__ = "idea_reference_files"

    id         = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    idea_id    = Column(UUID(as_uuid=True), ForeignKey("ideas.id", ondelete="CASCADE"), nullable=False)
    file_name  = Column(String(255), nullable=False)
    file_type  = Column(String(50), nullable=False)
    file_size  = Column(Integer, nullable=False)
    s3_key     = Column(String(1024), nullable=False, unique=True)
    s3_bucket  = Column(String(255), nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    idea = relationship("Idea", back_populates="reference_files")
```

---

## TypeScript Entities

```typescript
// frontend/src/app/entities/idea.entity.ts

export type IdeaStatus   = "suggested" | "approved" | "in_calendar" | "rejected" | "archived"
export type IdeaPriority = "low" | "medium" | "high" | "urgent"
export type IdeaChannel  = "instagram" | "facebook" | "linkedin" | "twitter" | "tiktok"

export interface IIdeaReferenceFile {
  id:        string
  ideaId:    string
  fileName:  string
  fileType:  string
  fileSize:  number
  s3Key:     string
  s3Bucket:  string
  signedUrl?: string   // presigned GET URL (gerada on-demand pelo backend)
  createdAt: string
}

export interface IIdea {
  id:                 string
  workspaceId:        string
  createdBy:          string
  title:              string
  description:        string
  status:             IdeaStatus
  priority:           IdeaPriority
  channelSuggestions: IdeaChannel[]
  referenceUrl:       string | null
  referenceFiles:     IIdeaReferenceFile[]
  createdAt:          string
  updatedAt:          string
}

export interface ICreateIdeaInput {
  title:              string
  description:        string
  priority:           IdeaPriority
  channelSuggestions?: IdeaChannel[]
  referenceUrl?:      string
}

export interface IUpdateIdeaInput extends Partial<ICreateIdeaInput> {
  id: string
}

export interface IUpdateIdeaStatusInput {
  id:     string
  status: IdeaStatus
}

export interface IGetIdeasParams {
  status?:   IdeaStatus
  priority?: IdeaPriority
  channel?:  IdeaChannel
  search?:   string
}

export interface IIdeaPresignedUrlRequest {
  ideaId:   string
  fileName: string
  fileType: string
  fileSize: number
}

export interface IIdeaPresignedUrlResponse {
  uploadUrl: string   // PUT presigned URL para S3
  s3Key:     string
  s3Bucket:  string
  fileId:    string   // ID do IdeaReferenceFile criado (pending)
}

/** Contexto carregado na tela de geração quando usuário seleciona uma ideia como template */
export interface IIdeaGenerationContext {
  ideaId:             string
  title:              string
  description:        string
  channelSuggestions: IdeaChannel[]
  referenceFileUrls:  string[]    // presigned GET URLs para a IA usar como referência visual
}
```

---

## S3 Bucket: `IdeaReferencesBucket`

```
Naming: auropost-{stage}-idea-references-{accountId}
Access: Privado (sem política pública)
Upload: Via presigned PUT URL (expiração: 5 min)
Read:   Via presigned GET URL (expiração: 1 hora)
Structure:
  {workspace_id}/{idea_id}/{file_id}/{original_filename}
```

---

## Alembic Migration

```python
# backend/alembic/versions/xxxx_add_idea_tables.py

"""add idea tables

Revision ID: xxxx
Revises: <previous_revision>
Create Date: 2026-05-22
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

def upgrade() -> None:
    op.create_table(
        "ideas",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("workspace_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("workspaces.id"), nullable=False),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("description", sa.Text, nullable=False),
        sa.Column("status", sa.String(50), nullable=False, server_default="suggested"),
        sa.Column("priority", sa.String(20), nullable=False, server_default="medium"),
        sa.Column("channel_suggestions", postgresql.ARRAY(sa.String), nullable=True),
        sa.Column("reference_url", sa.String(2048), nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
    )
    op.create_index("idx_ideas_workspace_id", "ideas", ["workspace_id"])
    op.create_index("idx_ideas_status", "ideas", ["workspace_id", "status"])
    op.create_index("idx_ideas_priority", "ideas", ["workspace_id", "priority"])
    op.create_index("idx_ideas_created_at", "ideas", ["workspace_id", sa.text("created_at DESC")])

    op.create_table(
        "idea_reference_files",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("idea_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("ideas.id", ondelete="CASCADE"), nullable=False),
        sa.Column("file_name", sa.String(255), nullable=False),
        sa.Column("file_type", sa.String(50), nullable=False),
        sa.Column("file_size", sa.Integer, nullable=False),
        sa.Column("s3_key", sa.String(1024), nullable=False, unique=True),
        sa.Column("s3_bucket", sa.String(255), nullable=False),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
    )
    op.create_index("idx_idea_reference_files_idea_id", "idea_reference_files", ["idea_id"])


def downgrade() -> None:
    op.drop_table("idea_reference_files")
    op.drop_table("ideas")
```
