# API Contracts: Idea Bank Endpoints

**Feature**: 002-idea-bank
**Base path**: `/ideas`
**Auth**: Todos os endpoints requerem `Authorization: Bearer {idToken}` (Cognito JWT)

---

## POST /ideas
**Lambda**: `idea-create`
**Descrição**: Cria uma nova ideia com status `suggested`.

**Request Body**:
```json
{
  "title": "string (required, max 255)",
  "description": "string (required)",
  "priority": "low | medium | high | urgent",
  "channel_suggestions": ["instagram", "facebook", "linkedin", "twitter", "tiktok"],
  "reference_url": "string | null"
}
```

**Response 201**:
```json
{
  "id": "uuid",
  "workspace_id": "uuid",
  "created_by": "uuid",
  "title": "string",
  "description": "string",
  "status": "suggested",
  "priority": "medium",
  "channel_suggestions": [],
  "reference_url": null,
  "reference_files": [],
  "created_at": "ISO8601",
  "updated_at": "ISO8601"
}
```

**Errors**: `422` (validação), `401` (não autenticado), `403` (sem workspace)

---

## GET /ideas
**Lambda**: `idea-list`
**Descrição**: Lista ideias do workspace do usuário autenticado. Suporta filtros via query params.

**Query Params**:
```
status?:   suggested | approved | in_calendar | rejected | archived
priority?: low | medium | high | urgent
channel?:  instagram | facebook | linkedin | twitter | tiktok
search?:   string (busca ILIKE em title + description)
```

**Response 200**:
```json
{
  "ideas": [
    {
      "id": "uuid",
      "workspace_id": "uuid",
      "title": "string",
      "description": "string",
      "status": "suggested",
      "priority": "medium",
      "channel_suggestions": [],
      "reference_url": null,
      "reference_files": [
        {
          "id": "uuid",
          "idea_id": "uuid",
          "file_name": "moodboard.png",
          "file_type": "image/png",
          "file_size": 204800,
          "s3_key": "workspace_id/idea_id/file_id/moodboard.png",
          "s3_bucket": "auropost-dev-idea-references-123456789",
          "created_at": "ISO8601"
        }
      ],
      "created_at": "ISO8601",
      "updated_at": "ISO8601"
    }
  ],
  "total": 5
}
```

---

## GET /ideas/{idea_id}
**Lambda**: `idea-get`
**Descrição**: Retorna uma ideia específica com seus arquivos de referência.

**Response 200**: Mesmo shape de um item de `GET /ideas`

**Errors**: `404` (não encontrada), `403` (ideia de outro workspace)

---

## PATCH /ideas/{idea_id}
**Lambda**: `idea-update`
**Descrição**: Atualiza título, descrição, prioridade, canais ou URL de referência. Não altera status (use endpoint específico).

**Request Body** (todos opcionais):
```json
{
  "title": "string",
  "description": "string",
  "priority": "low | medium | high | urgent",
  "channel_suggestions": ["instagram"],
  "reference_url": "string | null"
}
```

**Response 200**: Ideia atualizada completa.

**Errors**: `404`, `403`, `422`

---

## PATCH /ideas/{idea_id}/status
**Lambda**: `idea-update-status`
**Descrição**: Altera o status de uma ideia. O backend valida se a transição é permitida.

**Request Body**:
```json
{
  "status": "approved | rejected | suggested | archived"
}
```

**Transições válidas**:
```
suggested   → approved | rejected
approved    → archived
rejected    → suggested   (restore)
in_calendar → (nenhuma via usuário)
archived    → (nenhuma via usuário)
```

**Response 200**: Ideia com status atualizado.

**Errors**: `400` (transição inválida com mensagem clara), `404`, `403`

---

## DELETE /ideas/{idea_id}
**Lambda**: `idea-delete`
**Descrição**: Remove permanentemente a ideia e seus arquivos de referência (cascata no banco + delete no S3).

**Response 204**: No content.

**Errors**: `404`, `403`

---

## POST /ideas/{idea_id}/reference-files/presigned-url
**Lambda**: `idea-presigned-url`
**Descrição**: Gera uma presigned URL para upload de arquivo de referência diretamente no S3. Cria o registro `IdeaReferenceFile` com status pending antes de retornar.

**Request Body**:
```json
{
  "file_name": "moodboard.png",
  "file_type": "image/png",
  "file_size": 204800
}
```

**Validações**:
- `file_type` deve ser `image/png`, `image/jpeg` ou `application/pdf`
- `file_size` deve ser ≤ 10.485.760 bytes (10 MB)
- A ideia já deve ter < 5 arquivos

**Response 201**:
```json
{
  "upload_url": "https://s3.amazonaws.com/...?X-Amz-Signature=...",
  "s3_key": "workspace_id/idea_id/file_id/moodboard.png",
  "s3_bucket": "auropost-dev-idea-references-123456789",
  "file_id": "uuid",
  "expires_in": 300
}
```

**Errors**: `400` (tipo inválido, tamanho excedido, limite de 5 arquivos atingido), `404`, `403`

---

## DELETE /ideas/{idea_id}/reference-files/{file_id}
**Lambda**: `idea-delete-file` *(pode ser implementado dentro de `idea-update` como sub-rota)*
**Descrição**: Remove um arquivo de referência específico (banco + S3).

**Response 204**: No content.

**Errors**: `404`, `403`
