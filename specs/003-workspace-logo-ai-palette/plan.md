# Implementation Plan: Workspace Logo Fix, Field Descriptions & AI Color Palette Enforcement

**Branch**: `minor-fixes` | **Date**: 2026-05-30 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `specs/003-workspace-logo-ai-palette/spec.md`

---

## Summary

Fix the silent logo upload failure caused by unvalidated S3 `fetch()` responses; add contextual field description hints to workspace-edit and onboarding forms following the component-registry `helperTextClass` pattern; update logo upload UI to recommend SVG format; wire the workspace color palette into the demo content generation stub and SQS dispatch payload.

---

## Technical Context

**Language/Version**: Python 3.12 (backend) · TypeScript + React 19 (frontend)
**Primary Dependencies**: FastAPI + Mangum (backend) · TanStack Query v5 + React Hook Form + Zod + react-i18next (frontend)
**Storage**: PostgreSQL (Neon Serverless) via SQLAlchemy · AWS S3 (presigned PUT URLs)
**Testing**: Pytest + pytest-asyncio (backend) · Vitest + React Testing Library (frontend)
**Target Platform**: AWS Lambda (backend) · Vite SPA (frontend)
**Project Type**: Web application (monorepo)
**Performance Goals**: No new performance requirements — changes are UI and prompt-level
**Constraints**: Must not break existing logo uploads in onboarding; must not change DB schema
**Scale/Scope**: Affects workspace-edit page, workspace-details page, onboarding step-2-visual, onboarding step-5 content generation

---

## Constitution Check

No constitution file configured for this project. Standard quality gates apply:

- [ ] No lint errors (`ruff check .` backend · `npm run lint` frontend)
- [ ] No build errors (`npm run build` frontend)
- [ ] Tests pass for changed modules
- [ ] No implementation details in spec (already validated)

---

## Project Structure

### Documentation (this feature)

```text
specs/003-workspace-logo-ai-palette/
├── plan.md              ← this file
├── research.md          ← Phase 0 output
├── data-model.md        ← Phase 1 output (no DB changes; entity reference only)
├── contracts/           ← Phase 1 output (SQS payload contract update)
└── tasks.md             ← Phase 2 output (/speckit.tasks command)
```

### Source Code (files touched by this feature)

```text
frontend/
├── src/
│   ├── ui/
│   │   ├── components/
│   │   │   └── logo-upload/
│   │   │       └── index.tsx               ← [FIX] validate S3 response + SVG hint
│   │   └── pages/
│   │       ├── workspace-edit/
│   │       │   └── view.tsx                ← [ADD] helperText for every onboarding field
│   │       └── onboarding/
│   │           └── components/
│   │               └── step-2-visual/
│   │                   └── view.tsx        ← [UPDATE] SVG recommendation label
│   └── app/
│       ├── services/
│       │   └── onboarding/
│       │       └── step-1.ts               ← [FIX] uploadLogoToS3 response check
│       └── i18n/locales/
│           ├── en/workspaces.json          ← [ADD] fieldDescriptions keys
│           ├── pt/workspaces.json          ← [ADD] fieldDescriptions keys
│           └── es/workspaces.json          ← [ADD] fieldDescriptions keys

backend/
├── functions/
│   └── onboarding_step5/
│       └── service.py                      ← [FIX] color_palette in _build_stub_content + dispatch
└── shared/
    └── services/
        └── sqs_dispatcher.py               ← [UPDATE] color_palette in dispatch payload
```

**Structure Decision**: Web application — monorepo with `backend/` and `frontend/`. No new files created beyond plan artifacts and tests.

---

## Implementation Phases

### Phase A — Bug Fix: Logo Upload S3 Response Validation

**Root cause**: `uploadLogoToS3` in `frontend/src/app/services/onboarding/step-1.ts` (line 43–49) uses `fetch()` which does NOT throw on non-2xx HTTP responses from S3. A 403 or 400 from S3 is silently ignored — `update({ logo_url })` still runs and saves a broken URL to the workspace.

**Fix in `step-1.ts`**:

```ts
export async function uploadLogoToS3(uploadUrl: string, file: File): Promise<void> {
  const response = await fetch(uploadUrl, {
    method: "PUT",
    headers: { "Content-Type": file.type },
    body: file,
  });
  if (!response.ok) {
    throw new Error(`S3 upload failed with status ${response.status}`);
  }
}
```

**Tests**: `frontend/src/app/services/onboarding/step-1.spec.ts` — mock `fetch` returning status 403, verify `uploadLogoToS3` throws. Mock returning 200, verify resolves.

---

### Phase B — SVG Format Recommendation

**Files**:
- `frontend/src/ui/components/logo-upload/index.tsx` — add hint paragraph below upload button
- `frontend/src/ui/pages/onboarding/components/step-2-visual/view.tsx` — update existing hint string
- i18n locales (en/pt/es): `workspaces.json` → `details.logo.hint`, onboarding locales → update `step2Visual.logoHint`

**Pattern** — using `helperTextClass` from component registry:

```tsx
// In logo-upload/index.tsx, below the <input type="file" /> element:
import { helperTextClass } from '@/component-registry';
...
<p className={helperTextClass}>
  {t('details.logo.hint')}
</p>
```

**New i18n key** `details.logo.hint` (en):
`"SVG recommended · PNG and JPEG also accepted · max 5 MB"`

**Updated key** `step2Visual.logoHint` (en):
`"SVG recommended · PNG and JPEG also accepted · max 5 MB"`

---

### Phase C — Field Descriptions in Workspace Edit

**Files**:
- `frontend/src/ui/pages/workspace-edit/view.tsx`
- `frontend/src/app/i18n/locales/{en,pt,es}/workspaces.json`

**New i18n keys** under `edit.fieldDescriptions`:

| Key | English value |
|-----|---------------|
| `businessDescription` | Foundation for all AI content — describe what your company does, who it serves, and what sets it apart. |
| `productsServices` | List your main products or services. The more specific you are, the better the AI can reference them. |
| `competitors` | Name your key competitors. Helps position your brand and keep generated content clearly differentiated. |
| `positioning` | Your unique market position in one or two sentences. Guides the overarching message of every piece. |
| `visualStyle` | The aesthetic feeling of your brand (e.g. minimalist, bold, handcrafted). Shapes the tone of generated visuals and copy. |
| `visualIdentity` | Your visual guidelines — colors, typography, imagery style — for coherent AI-generated creative. |
| `voiceTones` | How your brand communicates (e.g. professional, playful). Each tag directly shapes the AI's writing style. |
| `approvedVocabulary` | Words and phrases the AI should actively use in your content. |
| `forbiddenTerms` | Words and phrases the AI must never use for your brand. |

**Rendering pattern in `view.tsx`** (textarea loop):

```tsx
<div key={field} className="space-y-1.5">
  <label htmlFor={field} className="block text-sm font-medium text-on-surface">
    {t(`edit.fields.${labelKey}` as never)}
  </label>
  <p className="mt-0 mb-1 text-xs text-on-surface-variant ml-0">
    {t(`edit.fieldDescriptions.${labelKey}` as never)}
  </p>
  <textarea ... />
</div>
```

Use class string `"mt-0 mb-1 text-xs text-on-surface-variant"` (matching `helperTextClass` pattern from component registry, positioned above the textarea for better scanability).

Same pattern applied to `<TagInput>` fields (voice_tones, approved_vocabulary, forbidden_terms).

---

### Phase D — Color Palette in AI Content Generation

**File**: `backend/functions/onboarding_step5/service.py`

**Change 1 — `_build_stub_content`**:

```python
def _build_stub_content(brand_name: str, profile: "OnboardingProfile | None") -> dict[str, str]:
    ...
    color_palette = profile.color_palette or [] if profile else []
    palette_hint = (
        f"Paleta de cores: {', '.join(color_palette)}. "
        if color_palette else ""
    )

    feed = (
        f"✨ {brand_name}\n\n"
        f"{palette_hint}"
        f"{short_pos}\n\n"
        f"{vocab_tags}"
    )
    story = (
        f"👋 Olá! Somos {brand_name}.\n\n"
        f"{tone_hint}{style_hint}{palette_hint}"
        f"{short_pos[:80]}{'...' if len(short_pos) > 80 else ''}"
    )
    copy = (
        f"{short_pos} "
        f"{'Com um tom ' + voice_tones[0] + ', ' if voice_tones else ''}"
        f"{palette_hint}"
        f"cada peça de conteúdo reflete quem somos. "
        f"Conheça {brand_name}."
    )
    return {"feed": feed, "story": story, "copy": copy}
```

**Change 2 — SQS dispatch in `generate_demo()`**:

```python
# Fetch profile before dispatch
profile_result = await db.execute(
    select(OnboardingProfile).where(OnboardingProfile.workspace_id == workspace.id)
)
profile = profile_result.scalar_one_or_none()

if _QUEUE_CONFIGURED:
    dispatch_demo_generation_job(
        workspace_id=str(workspace.id),
        color_palette=profile.color_palette if profile else None,
    )
```

**File**: `backend/shared/services/sqs_dispatcher.py` — add `color_palette: list[str] | None = None` param to `dispatch_demo_generation_job` and include it in the SQS message JSON body.

**Tests** in `backend/tests/functions/onboarding_step5/test_service.py`:
- `test_stub_content_includes_color_palette` — profile with palette → content contains hex codes
- `test_stub_content_no_palette` — profile with `color_palette=None` → no error, content still generated
- `test_stub_content_empty_palette` — profile with `color_palette=[]` → no palette hint in output

---

## Key Implementation Rules

### Component Registry Compliance (mandatory)

All frontend hint/description text MUST use the `helperTextClass` string pattern from `frontend/src/component-registry.tsx`:

```
"mt-1 text-xs text-on-surface-variant ml-1"
```

Import and use as:
```ts
import { helperTextClass } from '@/component-registry';
```

Or inline the exact class string. No custom classes for hint text.

### i18n Completeness

All locale files (`en`, `pt`, `es`) must receive the same keys in the same commit. Missing keys in any locale break runtime translation fallback.

### No DB Schema Changes

`OnboardingProfile.color_palette` already exists as `JSONB`. No Alembic migration needed.

### Backwards Compatibility

- `uploadLogoToS3` fix: only new uploads get response-validated; no effect on existing stored logo URLs.
- `_build_stub_content`: palette_hint is empty string when `color_palette` is None or []; function signature unchanged.
- `dispatch_demo_generation_job`: new param is optional with default `None`; no callers break.

---

## Complexity Tracking

No constitution violations to justify.
