# Tasks: Workspace Logo Fix, Field Descriptions & AI Color Palette Enforcement

**Input**: Design documents from `specs/003-workspace-logo-ai-palette/`
**Prerequisites**: plan.md ✓ · spec.md ✓ · research.md ✓ · data-model.md ✓ · contracts/ ✓

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1–US4)
- Exact file paths included in every task description

---

## Phase 1: Setup

**Purpose**: No new project structure or dependencies required — all changes are modifications to existing files.

- [X] T001 Confirm `specs/003-workspace-logo-ai-palette/` artifacts are complete (plan.md, research.md, data-model.md, contracts/) before starting implementation

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: No shared blocking prerequisites — all four user stories can be implemented independently. No migrations, no new routes, no new packages.

**Checkpoint**: All stories can begin immediately after Phase 1.

---

## Phase 3: User Story 1 — Fix Logo Upload on Workspace Page (Priority: P1) 🎯 MVP

**Goal**: Logo upload on the workspace details page completes successfully for all valid files; non-2xx S3 responses throw an error instead of silently saving a broken URL.

**Independent Test**: Navigate to a workspace details page → click the logo area → select any valid image → upload should complete without error and new logo should render. Selecting an invalid file should show a clear error message.

### Tests for User Story 1

- [X] T002 [P] [US1] Add test `test_upload_logo_to_s3_throws_on_non_2xx` in `frontend/src/app/services/onboarding/step-1.spec.ts` — mock `fetch` returning status 403, assert function throws
- [X] T003 [P] [US1] Add test `test_upload_logo_to_s3_resolves_on_200` in `frontend/src/app/services/onboarding/step-1.spec.ts` — mock `fetch` returning status 200, assert function resolves

### Implementation for User Story 1

- [X] T004 [US1] Add `response.ok` check to `uploadLogoToS3` in `frontend/src/app/services/onboarding/step-1.ts` — throw `Error('S3 upload failed: ${response.status}')` when `!response.ok`

**Checkpoint**: Upload flow validated. Logo upload error on workspace details page is fixed. US1 is independently functional.

---

## Phase 4: User Story 2 — Field Descriptions in Workspace Onboarding & Edit (Priority: P2)

**Goal**: Every onboarding text field and tag-input in workspace-edit view has a visible descriptive hint below the label, using `helperTextClass` from the component registry.

**Independent Test**: Open the workspace edit page (`/workspaces/{id}/edit`) → each field (Business Description, Products & Services, Competitors, Positioning, Visual Style, Visual Identity, Voice Tones, Approved Vocabulary, Forbidden Terms) should display a short explanatory hint below the label, visible without any interaction.

### Implementation for User Story 2

- [X] T005 [P] [US2] Add `edit.fieldDescriptions` object with 9 keys to `frontend/src/app/i18n/locales/en/workspaces.json` — keys: businessDescription, productsServices, competitors, positioning, visualStyle, visualIdentity, voiceTones, approvedVocabulary, forbiddenTerms
- [X] T006 [P] [US2] Add translated `edit.fieldDescriptions` object to `frontend/src/app/i18n/locales/pt/workspaces.json` — same 9 keys, Portuguese text
- [X] T007 [P] [US2] Add translated `edit.fieldDescriptions` object to `frontend/src/app/i18n/locales/es/workspaces.json` — same 9 keys, Spanish text
- [X] T008 [US2] Render description hints for textarea fields in `frontend/src/ui/pages/workspace-edit/view.tsx` — add `<p className="mt-0 mb-1.5 text-xs text-on-surface-variant">{t('edit.fieldDescriptions.${labelKey}' as never)}</p>` above each `<textarea>` inside the onboarding fields loop (depends on T005, T006, T007)
- [X] T009 [US2] Render description hints for TagInput fields in `frontend/src/ui/pages/workspace-edit/view.tsx` — add same hint `<p>` element above each `<TagInput>` (voice_tones, approved_vocabulary, forbidden_terms) (depends on T005, T006, T007)

**Checkpoint**: All 9 onboarding fields in the workspace-edit page show contextual descriptions. US2 is independently functional and visible.

---

## Phase 5: User Story 4 — Enforce Color Palette in AI Content Generation (Priority: P2)

**Goal**: When a workspace has a color palette defined, the stub content generator includes the palette in the generated text; the SQS dispatch payload carries the palette so the real AI worker can enforce it.

**Independent Test**: Create/update a workspace with `color_palette: ["#FF5733", "#3498DB"]` → trigger demo generation → confirm generated content body contains the hex codes or a palette reference. Create a workspace with no palette → confirm generation still works without errors.

### Tests for User Story 4

- [X] T010 [P] [US4] Add test `test_stub_content_includes_color_palette` in `backend/tests/functions/onboarding_step5/test_service.py` — build profile with `color_palette=["#FF5733"]`, call `_build_stub_content`, assert hex code appears in at least one content piece
- [X] T011 [P] [US4] Add test `test_stub_content_no_palette_no_error` in `backend/tests/functions/onboarding_step5/test_service.py` — build profile with `color_palette=None`, call `_build_stub_content`, assert content generated without error
- [X] T012 [P] [US4] Add test `test_stub_content_empty_palette_no_hint` in `backend/tests/functions/onboarding_step5/test_service.py` — build profile with `color_palette=[]`, assert no palette hint appears in output

### Implementation for User Story 4

- [X] T013 [US4] Update `_build_stub_content` in `backend/functions/onboarding_step5/service.py` — extract `color_palette` from profile, build `palette_hint = f"Paleta de cores: {', '.join(color_palette)}. " if color_palette else ""`, include in feed/story/copy strings
- [X] T014 [US4] Update `dispatch_demo_generation_job` signature in `backend/shared/services/sqs_dispatcher.py` — add `color_palette: list[str] | None = None` param, include it in the SQS message JSON body
- [X] T015 [US4] Update `generate_demo` in `backend/functions/onboarding_step5/service.py` — fetch `OnboardingProfile` before the SQS dispatch block and pass `color_palette=profile.color_palette if profile else None` to `dispatch_demo_generation_job` (depends on T013, T014)
- [X] T016 [US4] Update `regenerate_content` in `backend/functions/onboarding_step5/service.py` — same profile-fetch + palette-pass pattern for the regenerate dispatch call (depends on T014)

**Checkpoint**: Color palette is wired into both stub and SQS paths. US4 is independently functional.

---

## Phase 6: User Story 3 — Prefer SVG Format for Workspace Logo (Priority: P3)

**Goal**: SVG is prominently indicated as the recommended logo format in all upload surfaces (workspace details page and onboarding step 2). PNG and JPEG remain accepted.

**Independent Test**: Open the workspace details page and the onboarding step 2 — both logo upload areas should display hint text indicating SVG is recommended. Uploading an SVG file should work correctly (no regression).

### Implementation for User Story 3

- [X] T017 [P] [US3] Add i18n key `details.logo.hint` with value `"SVG recommended · PNG and JPEG also accepted · max 5 MB"` to `frontend/src/app/i18n/locales/en/workspaces.json`
- [X] T018 [P] [US3] Add translated `details.logo.hint` to `frontend/src/app/i18n/locales/pt/workspaces.json`
- [X] T019 [P] [US3] Add translated `details.logo.hint` to `frontend/src/app/i18n/locales/es/workspaces.json`
- [X] T020 [P] [US3] Update `step2Visual.logoHint` value in `frontend/src/app/i18n/locales/en/onboarding.json` (+ pt/es) — from `"PNG, JPEG or SVG — max 5 MB"` to `"SVG recommended · PNG and JPEG also accepted · max 5 MB"`
- [X] T021 [US3] Add hint paragraph to `frontend/src/ui/components/logo-upload/index.tsx` — below the `<input type="file" />` element, render `<p className="mt-1 text-xs text-on-surface-variant ml-1">{t('details.logo.hint')}</p>` using the `helperTextClass` string from component registry (depends on T017, T018, T019)

**Checkpoint**: Both logo upload surfaces show SVG as recommended format. US3 is independently functional.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Lint, build validation, and final verification across all stories.

- [X] T022 [P] Run backend lint `cd backend && ruff check .` — fix any errors introduced
- [X] T023 [P] Run frontend lint `cd frontend && npm run lint` — fix any errors introduced
- [X] T024 Run frontend build `cd frontend && npm run build` — confirm zero build errors
- [ ] T025 Manual smoke test: workspace details logo upload → verify no error, new logo visible
- [ ] T026 Manual smoke test: workspace edit page → verify all 9 field descriptions visible
- [ ] T027 Manual smoke test: onboarding step 2 → verify SVG hint text visible

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies — start immediately
- **Phase 2 (Foundational)**: No blocking prerequisites for this feature
- **Phase 3 (US1)**: Independent — can start after Phase 1
- **Phase 4 (US2)**: Independent — can start after Phase 1; no dependency on US1
- **Phase 5 (US4)**: Independent — can start after Phase 1; no dependency on US1 or US2
- **Phase 6 (US3)**: Independent — can start after Phase 1; shares i18n files with US2 (sequence T005→T017 if editing same files in same session)
- **Phase 7 (Polish)**: Depends on all desired stories being complete

### User Story Dependencies

- **US1 (P1)**: Fully independent — only touches `step-1.ts` and its spec file
- **US2 (P2)**: Fully independent — touches i18n locale files and `workspace-edit/view.tsx`
- **US4 (P2)**: Fully independent — touches backend `onboarding_step5/service.py` and `sqs_dispatcher.py`
- **US3 (P3)**: Partially shares i18n locale files with US2 — coordinate if working in parallel on the same files

### Within Each User Story

- i18n keys (T005–T007, T017–T020) before view rendering tasks (T008–T009, T021)
- Backend function signature changes (T014) before callers that use the new signature (T015, T016)
- Tests (T002–T003, T010–T012) should be written and confirmed failing before implementation tasks

---

## Parallel Opportunities

### All Stories Can Run in Parallel

With four developers, all four user stories can be worked simultaneously after Phase 1:

```
Dev A → Phase 3 (US1): T002, T003 → T004
Dev B → Phase 4 (US2): T005, T006, T007 → T008, T009
Dev C → Phase 5 (US4): T010, T011, T012 → T013, T014 → T015, T016
Dev D → Phase 6 (US3): T017, T018, T019, T020 → T021
```

### Within Phase 4 (US2) — Parallel i18n Updates

```
T005 (en/workspaces.json) ─┐
T006 (pt/workspaces.json) ─┼→ T008, T009 (view.tsx)
T007 (es/workspaces.json) ─┘
```

### Within Phase 5 (US4) — Parallel Tests

```
T010 (test with palette)    ─┐
T011 (test no palette)      ─┼→ T013 (_build_stub_content)
T012 (test empty palette)   ─┘
                               T014 (sqs_dispatcher) → T015, T016
```

---

## Implementation Strategy

### MVP (User Story 1 Only — P1 Bug Fix)

1. Complete Phase 1 (T001)
2. Complete Phase 3: US1 (T002 → T003 → T004)
3. **STOP and VALIDATE**: Test logo upload on workspace details page
4. Run Phase 7 lint/build (T022–T024)
5. Ship P1 fix independently if needed

### Incremental Delivery

1. T001 → Phase 3 (US1) → validate → ship bug fix
2. Phase 4 (US2) → validate → field descriptions visible
3. Phase 5 (US4) → validate → palette in generation
4. Phase 6 (US3) → validate → SVG recommendation
5. Phase 7 polish → ship full feature

---

## Notes

- `[P]` tasks operate on different files — safe to run in parallel within a story
- `helperTextClass` from `frontend/src/component-registry.tsx` = `"mt-1 text-xs text-on-surface-variant ml-1"` — must be used for all hint/description text (per user instruction)
- No Alembic migration required — `OnboardingProfile.color_palette` column already exists
- All three locale files (en/pt/es) must be updated in the same commit for any i18n key addition
- Tests (T002–T003, T010–T012) follow Vitest and Pytest AAA pattern per `internal-docs/tests-policy/`
