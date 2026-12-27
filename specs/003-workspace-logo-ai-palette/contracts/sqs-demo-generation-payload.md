# Contract: SQS Demo Generation Job Payload

**Feature**: `003-workspace-logo-ai-palette` — Phase D
**File**: `backend/shared/services/sqs_dispatcher.py` → `dispatch_demo_generation_job`

---

## Current Payload (before this feature)

```json
{
  "workspace_id": "<uuid string>"
}
```

## Updated Payload (after Phase D)

```json
{
  "workspace_id": "<uuid string>",
  "color_palette": ["#FF5733", "#3498DB", "#2ECC71"]
}
```

## Field Definitions

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `workspace_id` | string (UUID) | Yes | Workspace to generate content for |
| `color_palette` | array of hex strings \| null | No | Brand color palette. `null` or absent = no palette constraint. Each entry is a CSS hex color (e.g. `"#FF5733"`). Max 3 items (enforced by onboarding UI). |

## Backwards Compatibility

The `color_palette` field is **optional** (nullable). Existing SQS workers that do not read `color_palette` will continue to operate correctly — they ignore unknown fields.

New worker implementations SHOULD read `color_palette` from the payload and include it in the AI prompt as an explicit constraint.

## Caller

`backend/functions/onboarding_step5/service.py` → `generate_demo()` and `regenerate_content()`

## Consumer

`backend/functions/logo_describe_worker/handler.py` (existing) — does not consume this message; separate Lambda.

SQS demo generation worker — reads `color_palette` from message body and includes in AI system prompt.
