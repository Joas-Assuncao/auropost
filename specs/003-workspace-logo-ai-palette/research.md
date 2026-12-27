# Research: Workspace Logo Fix, Field Descriptions & AI Color Palette Enforcement

**Feature**: `003-workspace-logo-ai-palette`
**Date**: 2026-05-30

---

## Finding 1 — Logo Upload Error Root Cause

**Decision**: The `uploadLogoToS3` function in `frontend/src/ui/components/logo-upload/index.tsx` uses `fetch()` with a PUT to a presigned S3 URL but never checks the response status. `fetch()` only throws on network errors (e.g., CORS failures) — it does NOT throw on non-2xx HTTP responses from S3. This means a silent failure scenario exists: if the S3 PUT returns 403 (malformed signature, wrong region) or 400, the error is swallowed, `update({ logo_url })` still runs with a URL that points to nothing, and the workspace gets a broken logo URL.

**Rationale**: Added response validation that checks `response.ok` and throws if the upload failed.

**Alternatives considered**:
- Infrastructure fix (correct CORS/bucket config) — valid but does not prevent data corruption when S3 returns non-2xx responses; code fix is required regardless.
- Wrapping in try/catch only — not enough; need explicit status check because fetch doesn't throw on HTTP errors.

---

## Finding 2 — Field Descriptions: Component Registry Pattern

**Decision**: Field descriptions (hints) must use `helperTextClass` from `frontend/src/component-registry.tsx` (`"mt-1 text-xs text-on-surface-variant ml-1"`). The workspace-edit page uses raw `<textarea>` elements (not the registry `Textarea` component). Hint text should be rendered as a `<p className={helperTextClass}>` directly below each `<textarea>` and `<TagInput>`. For consistency, labels should keep their existing classes.

**Rationale**: The user instruction explicitly requires following the component registry pattern for all frontend attributes. The `Input` component already has a `helper` prop that uses this class — extending the same pattern to textareas and tag inputs maintains visual consistency.

**Alternatives considered**:
- Refactor all `<textarea>` to use the registry `Textarea` component — too broad a change for this feature; risks visual regressions.
- Tooltip-only hints — less discoverable; spec requires visible inline hints.

---

## Finding 3 — SVG Recommendation: UI-Only Change

**Decision**: The backend already accepts SVG (`image/svg+xml` is in `ALLOWED_CONTENT_TYPES` in `shared/services/s3_uploader.py`). The change is purely in the frontend: update the hint text displayed near the logo upload to promote SVG as the recommended format while still accepting PNG and JPEG.

**Rationale**: SVG logos enable better AI visual analysis (vector paths, embedded color tokens, text) compared to rasterized PNG/JPEG. No backend changes required.

**Alternatives considered**:
- Accept SVG-only — breaks existing workspaces that already have PNG/JPEG logos; not backwards compatible.
- Convert PNG/JPEG to SVG server-side — complex and out of scope.

---

## Finding 4 — Color Palette in AI Content Generation

**Decision**: The `_build_stub_content` function in `backend/functions/onboarding_step5/service.py` reads `voice_tones`, `visual_style`, and `approved_vocabulary` from `OnboardingProfile` but completely ignores `color_palette`. The fix is to include the palette in the stub content (for local/dev mode) and ensure the same data is passed when the real SQS generation job is dispatched.

The SQS dispatcher (`dispatch_demo_generation_job` in `shared/services/sqs_dispatcher.py`) should pass the color palette in the job payload so the real worker has it available.

**Rationale**: The palette is already stored as `list[str]` hex codes on `OnboardingProfile.color_palette`. It simply needs to be wired into the generation path.

**Alternatives considered**:
- Fetch palette inside the worker — possible but requires a DB call in the worker; passing it in the payload is simpler and avoids an extra round-trip.
- CSS variables / style sheet enforcement — out of scope for text-based content generation; palette is referenced as a textual instruction to the AI.

---

## Finding 5 — Onboarding Field Descriptions: i18n Keys Required

**Decision**: New i18n keys for field descriptions will be added to:
- `frontend/src/app/i18n/locales/en/workspaces.json` — for workspace-edit page
- `frontend/src/app/i18n/locales/pt/workspaces.json` — Portuguese
- `frontend/src/app/i18n/locales/es/workspaces.json` — Spanish

The descriptions cover all onboarding fields: `business_description`, `products_services`, `competitors`, `positioning`, `visual_style`, `visual_identity`, `voice_tones`, `approved_vocabulary`, `forbidden_terms`.

**Rationale**: The existing i18n setup handles all strings — no new infrastructure needed. The workspace-edit page already has translation keys for field labels via `t('edit.fields.*')`.

---

## Technical Stack Confirmed

| Layer | Technology | Notes |
|-------|-----------|-------|
| Frontend | React 19 + TypeScript + Vite | MVVM pattern: model.ts / view.tsx |
| Styling | Tailwind v4 + component-registry.tsx | Use `helperTextClass`, `labelClass` from registry |
| State | TanStack Query v5 | `useUpdateWorkspace`, `useWorkspace` hooks |
| Forms | React Hook Form + Zod | workspace-edit/schema.ts |
| i18n | react-i18next | en/pt/es locales in `frontend/src/app/i18n/locales/` |
| Backend | Python 3.12 + FastAPI + Mangum | Sync ORM (SQLAlchemy) for workspace update |
| DB | PostgreSQL (Neon) via SQLAlchemy | `OnboardingProfile.color_palette` is `JSONB list[str]` |
| Storage | AWS S3 (presigned URLs) | `shared/services/s3_uploader.py` |

---

## Scope Boundaries

- **In scope**: Logo upload response validation, field hint text, SVG label update, color palette in stub content and SQS payload.
- **Out of scope**: Real AI integration (Claude API calls), S3 CORS configuration, infrastructure setup, changing the Workspace DB model.
