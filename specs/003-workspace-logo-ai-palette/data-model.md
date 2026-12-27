# Data Model Reference: Workspace Logo Fix, Field Descriptions & AI Color Palette

**Feature**: `003-workspace-logo-ai-palette`
**Date**: 2026-05-30

> No DB schema changes in this feature. This file documents the existing entities touched by the implementation.

---

## Entities

### Workspace (`workspaces` table)

| Field | Type | Notes |
|-------|------|-------|
| `id` | UUID | PK |
| `name` | string | |
| `industry` | string | |
| `logo_url` | text \| null | Written by `workspace_update` service; read via `onboarding.logo_url` in API response |

### OnboardingProfile (`onboarding_profiles` table)

| Field | Type | Notes |
|-------|------|-------|
| `workspace_id` | UUID | FK → workspaces.id |
| `business_description` | text | Onboarding field |
| `products_services` | text | Onboarding field |
| `competitors` | text | Onboarding field |
| `visual_identity` | text | Onboarding field |
| `voice_tones` | JSONB (list[str]) | Tag input field |
| `color_palette` | JSONB (list[str] hex) | e.g. `["#FF5733", "#3498DB"]` — wired into generation in Phase D |
| `visual_style` | text \| null | Onboarding field |
| `approved_vocabulary` | JSONB (list[str]) | Tag input field |
| `forbidden_terms` | JSONB (list[str]) | Tag input field |
| `positioning` | text \| null | Onboarding field |
| `logo_status` | string | `"pending"` \| `"processing"` \| `"done"` \| `"failed"` |
| `logo_description` | text \| null | Set by logo-describe worker |

### DemoContent (`demo_content` table)

| Field | Type | Notes |
|-------|------|-------|
| `workspace_id` | UUID | FK → workspaces.id |
| `content_type` | string | `"feed"` \| `"story"` \| `"copy"` |
| `body` | text | Generated content — will include palette hint after Phase D |
| `status` | string | `"draft"` \| `"approved"` |
| `version` | int | Incremented on regeneration |

---

## Key Relationships

```
Workspace ──< OnboardingProfile (1:1)
Workspace ──< DemoContent (1:many)
```

---

## State Transitions

### Logo Upload Flow

```
User selects file
  → GET /media/logo-upload-url → presigned S3 URL
  → PUT (file to S3)  ← Phase A adds response.ok check here
  → PATCH /workspaces/{id} { logo_url }
  → workspace.logo_url = new_url
  → profile.logo_status = "processing"
  → dispatch_logo_describe (async Lambda invoke)
  → profile.logo_description set by worker
  → profile.logo_status = "done"
```

### Demo Content Generation Flow

```
POST /onboarding/step/5/generate
  → select OnboardingProfile (includes color_palette)
  → _build_stub_content(workspace.name, profile)  ← Phase D adds palette_hint
  → INSERT DemoContent × 3 (feed, story, copy)
  → dispatch_demo_generation_job(workspace_id, color_palette)  ← Phase D adds palette
  → SQS worker generates with palette constraint
```
