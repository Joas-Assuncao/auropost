---
description: "Task list for Onboarding & OAuth feature"
---

# Tasks: Onboarding & OAuth

**Input**: Design documents from `/specs/001-onboarding-oauth/`
**Branch**: `001-onboarding-oauth`
**Spec**: spec.md | **Plan**: plan.md

**Stack**: Python 3.12 / FastAPI / SQLAlchemy 2.0 (backend) · React 19 / TypeScript / TanStack Router+Query (frontend) · Neon PostgreSQL · AWS Cognito · S3 · SQS · SES

**Organization**: Tasks grouped by user story to enable independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no blocking deps)
- **[Story]**: Maps to spec.md user story (US1–US7)
- Exact file paths included in all task descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: DB schema extensions, shared services, and configuration needed before any story can begin.

- [X] T001 Add fields to `Workspace` model: `logo_url`, `site_url`, `instagram_url`, `timezone`, `onboarding_step` (int 0–5), `onboarding_completed_at` in `backend/shared/db/models/organization.py`
- [X] T002 Replace `OnboardingProfile` flat text fields with structured columns: `voice_tones` (JSONB), `color_palette` (JSONB, max 6 hex), `visual_style` (String), `approved_vocabulary` (JSONB), `forbidden_terms` (JSONB), `positioning` (Text), `ai_generated_fields` (JSONB — tracks which fields were AI-generated), `analysis_status` (String: pending/running/done/failed) in `backend/shared/db/models/onboarding.py` (new file, replaces inline in organization.py)
- [X] T003 [P] Create new `Persona` SQLAlchemy model with fields: `id`, `workspace_id` (FK), `name`, `description`, `age_range`, `preferred_channels` (JSONB), `pain_points` (JSONB), `is_ai_generated` (bool), `created_at`, `updated_at` in `backend/shared/db/models/onboarding.py`
- [X] T004 [P] Create new `DemoContent` SQLAlchemy model: `id`, `workspace_id` (FK), `content_type` (feed/story/copy), `body` (Text), `status` (draft/approved/regenerated), `version` (int), `created_at` in `backend/shared/db/models/onboarding.py`
- [X] T005 [P] Add `tiktok` and `x` to `SocialPlatform` enum in `backend/shared/db/models/social.py`
- [X] T006 Write Alembic migration for all schema changes (new columns + new tables) in `backend/migrations/versions/001_onboarding_schema.py`
- [X] T007 [P] Create `backend/shared/services/s3_uploader.py` — helper that generates S3 presigned PUT URL for logo uploads (bucket/key from env vars `LOGO_BUCKET`, `LOGO_KEY_PREFIX`)
- [X] T008 [P] Create `backend/shared/services/sqs_dispatcher.py` — helper that enqueues background jobs to SQS queues (`ANALYSIS_QUEUE_URL`, `DEMO_GEN_QUEUE_URL`, `EMAIL_QUEUE_URL` from env vars)
- [X] T009 [P] Create `backend/shared/services/ses_sender.py` — helper that sends SES transactional email (template: demo-ready) using `SES_FROM_ADDRESS` env var
- [X] T010 [P] Create `backend/shared/services/brand_analyzer.py` — stub SQS consumer logic that will analyze site/Instagram URL and update `OnboardingProfile.analysis_status` + populate AI fields
- [X] T011 Add `LOGO_BUCKET`, `LOGO_KEY_PREFIX`, `ANALYSIS_QUEUE_URL`, `DEMO_GEN_QUEUE_URL`, `EMAIL_QUEUE_URL`, `SES_FROM_ADDRESS` to `backend/sls/config/env.yml` and to local `.env.example`

**Checkpoint**: DB schema ready, shared services created — user story work can begin.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core onboarding state API and frontend routing shell that ALL stories depend on.

- [X] T012 Create `backend/functions/onboarding_status/` Lambda — `GET /onboarding/status` returns `{ workspace_id, onboarding_step, brand_name, analysis_status }` for the authenticated user's workspace. Files: `handler.py`, `router.py`, `schemas.py`, `service.py`
- [X] T013 Register `onboarding_status` in `backend/sls/functions/onboarding.yml` with Cognito JWT authorizer
- [X] T014 Create frontend entity `frontend/src/app/entities/onboarding.entity.ts` — export interfaces `IOnboardingStatus`, `IWorkspaceBrand`, `IOnboardingStep`
- [X] T015 [P] Create frontend entity `frontend/src/app/entities/persona.entity.ts` — export `IPersona`, `ICreatePersonaInput`
- [X] T016 [P] Create frontend entity `frontend/src/app/entities/social-channel.entity.ts` — export `ISocialChannel`, `SocialPlatform` enum
- [X] T017 Create `frontend/src/app/services/onboarding/index.ts` and `frontend/src/app/services/onboarding/hooks/use-onboarding-status.ts` (React Query hook calling `GET /onboarding/status`)
- [X] T018 Create onboarding route file `frontend/src/app/routes/onboarding.tsx` — TanStack Router file route, `beforeLoad` guard: if `onboarding_step >= 5` redirect to `/dashboard`, if not authenticated redirect to `/login`
- [X] T019 Create wizard shell page `frontend/src/ui/pages/onboarding/index.tsx` (ViewModel), `view.tsx` (layout with progress bar + step outlet), `model.ts` (step navigation, total steps = 5, estimated time per step)
- [X] T020 Add progress bar component `frontend/src/ui/pages/onboarding/components/progress-indicator/index.tsx` — displays current step number, total steps, estimated remaining time; all text via `t()` (i18n keys: `onboarding.progress.*`)
- [X] T021 Create i18n namespace files `frontend/src/app/i18n/locales/en/onboarding.json`, `pt/onboarding.json`, `es/onboarding.json` with at minimum `progress.*` keys

**Checkpoint**: `/onboarding` route accessible, wizard shell renders, progress indicator shows, status API functional.

---

## Phase 3: User Story 1 — Cadastro e início do onboarding (Priority: P1) 🎯 MVP

**Goal**: New user registers (Google or email/password), workspace is auto-provisioned, and user is redirected to onboarding Step 1.

**Independent Test**: Create a new account via Google or email/password → confirm workspace row created in DB → confirm redirect lands on `/onboarding` at step 1.

### Implementation

- [X] T022 [US1] Update `backend/functions/auth_register/service.py` — after Cognito `sign_up` + `admin_confirm_sign_up`, auto-create `Organization` + `Workspace` (name=email prefix, industry='unknown', onboarding_step=0) + add `OrganizationUser` membership with `owner` role
- [X] T023 [US1] Update `backend/functions/auth_google_callback/service.py` (or `router.py`) — after successful token exchange, upsert user in `users` table and auto-create `Organization` + `Workspace` if user's first login (check by `OrganizationUser` count)
- [X] T024 [US1] Create `backend/functions/auth_me/service.py` (extend existing) — add `onboarding_step` and `workspace_id` to the response payload so the frontend knows where to redirect
- [X] T025 [US1] Update `frontend/src/ui/pages/auth/register/` model — after successful registration, call `GET /onboarding/status`, then redirect to `/onboarding` instead of `/dashboard`
- [X] T026 [US1] Update `frontend/src/ui/pages/auth/login/` model — after login, check `onboarding_step`; if `< 5` redirect to `/onboarding`, else to `/dashboard`
- [X] T027 [US1] Add acceptance scenario 4 handling in register form: when backend returns 409 Conflict (email exists), show inline error `t('onboarding.auth.emailExists')` with a link to the login page; add translation keys to all three locale files
- [X] T028 [US1] Write Pytest tests for workspace auto-provisioning in `backend/tests/functions/auth_register/test_service.py` — AAA: given valid register request, when `register()` called, then DB has 1 Organization + 1 Workspace + 1 OrganizationUser with role=owner

**Checkpoint**: Registration flow complete end-to-end; workspace auto-provisioned; redirect to onboarding works.

---

## Phase 4: User Story 7 — Fluxo de navegação e progresso (Priority: P1)

**Goal**: User can see progress indicator at all steps, navigate back to previous steps without data loss, and resume from their last step after closing/reopening the browser.

**Independent Test**: Complete step 1, close browser, reopen → land on step 1 with all previously entered data intact. Navigate back from step 2 → step 1 data still populated.

### Implementation

- [X] T029 [US7] Extend wizard `model.ts` at `frontend/src/ui/pages/onboarding/model.ts` — implement `goToStep(n)`, `goBack()`, `currentStep` state (initialized from `onboarding_step` returned by `GET /onboarding/status`), and `estimatedMinutesRemaining` calculation per step
- [X] T030 [US7] Add step routing logic inside wizard `index.tsx` — render the correct step component based on `currentStep`, passing `onNext` and `onBack` callbacks; use `React.lazy` + `Suspense` per step component
- [X] T031 [US7] Add "Back" button to wizard `view.tsx` — hidden on step 1, visible on steps 2–5; fires `onBack()`; all button labels via `t('onboarding.navigation.*')`
- [X] T032 [US7] Each step's `onNext` handler MUST call the step's save API before advancing `currentStep`; on API error, stay on current step and show error toast; on success, update `onboarding_step` in DB (via PUT step endpoint) and advance in UI
- [X] T033 [US7] Add estimated time display to progress indicator — lookup table per step (step 1: ~3 min, step 2: ~4 min, etc.); add i18n keys `onboarding.progress.estimatedMinutes` in all three locale files
- [X] T034 [US7] Write Vitest test for `model.ts` navigation: given `currentStep=2`, when `goBack()` called, then `currentStep` becomes 1; given step 1 data loaded from API, when component mounts, then form fields are pre-populated

**Checkpoint**: Progress bar visible at all steps; back navigation preserves data; resume after refresh works correctly.

---

## Phase 5: User Story 2 — Etapa 1: Conta e Marca (Priority: P1)

**Goal**: User fills brand basic info (name, industry, timezone, logo, site URL, Instagram URL) and advances to step 2. Background analysis starts automatically on advance.

**Independent Test**: Fill all required fields + optional URLs → click Next → DB `workspaces` row updated with data → `analysis_status = 'running'` in `onboarding_profiles` → user lands on Step 2 in < 3 s.

### Implementation

- [X] T035 [US2] Create Lambda `backend/functions/onboarding_step1/` — `PUT /onboarding/step/1`: validates + saves brand info to `workspaces` (name, industry, timezone, site_url, instagram_url), sets `onboarding_step=1` if currently 0, dispatches SQS analysis job if site_url/instagram_url provided. Files: `handler.py`, `router.py`, `schemas.py`, `service.py`
- [X] T036 [US2] Create Lambda `backend/functions/logo_upload_url/` — `POST /media/logo-upload-url`: returns `{ upload_url, logo_url }` (presigned S3 PUT, 5 min TTL, max 5 MB, allowed content types: image/png, image/jpeg, image/svg+xml). Files: `handler.py`, `router.py`, `schemas.py`, `service.py`
- [X] T037 [US2] Update `backend/shared/services/sqs_dispatcher.py` to implement `dispatch_analysis_job(workspace_id, site_url, instagram_url)` — enqueues to `ANALYSIS_QUEUE_URL` with deduplication key = `workspace_id`
- [X] T038 [US2] Register `onboarding_step1` and `logo_upload_url` Lambdas in `backend/sls/functions/onboarding.yml`
- [X] T039 [US2] Create frontend service `frontend/src/app/services/onboarding/step-1.ts` — `saveStep1(data)` calls `PUT /onboarding/step/1`, `getLogoUploadUrl()` calls `POST /media/logo-upload-url`
- [X] T040 [US2] Create Step 1 wizard component — `frontend/src/ui/pages/onboarding/components/step-1-brand/schema.ts`: Zod schema validating company_name (required), industry (required), timezone (required string), logo (optional File ≤ 5 MB, png/jpeg/svg), site_url (optional URL), instagram_url (optional URL)
- [X] T041 [US2] Create `frontend/src/ui/pages/onboarding/components/step-1-brand/model.ts` — `useStep1Model()`: form with `useForm` + Zod resolver, `onSubmit` calls `saveStep1`, pre-fills timezone from `Intl.DateTimeFormat().resolvedOptions().timeZone` on mount, handles logo file selection + upload progress
- [X] T042 [US2] Create `frontend/src/ui/pages/onboarding/components/step-1-brand/view.tsx` — pure UI: text input for company name, industry dropdown (sectors list), timezone select, logo file picker with size/type validation error display, upload progress bar, site URL input, Instagram URL input; all labels via `t('onboarding.step1.*')`
- [X] T043 [US2] Create `frontend/src/ui/pages/onboarding/components/step-1-brand/index.tsx` — ViewModel wiring `useStep1Model()` into `Step1BrandView`, passes `onNext` from wizard
- [X] T044 [US2] Add logo upload flow to model: on file select → call `getLogoUploadUrl()` → PUT to presigned URL with `Content-Type` header → on success update form field `logo_url`; on failure show error `t('onboarding.step1.logoUploadError')`
- [X] T045 [US2] Add `onboarding.step1.*` translation keys to all three locale files (en/pt/es) covering: all field labels, placeholder texts, validation messages, upload progress, size limit error
- [X] T046 [US2] Write Pytest tests in `backend/tests/functions/onboarding_step1/test_service.py` — (a) required fields missing → 422; (b) valid payload → workspace updated + SQS dispatch called (mocked); (c) no URLs → SQS not called

**Checkpoint**: Step 1 form submits, logo uploads to S3, brand data saved, background analysis queued, user advances to step 2.

---

## Phase 6: User Story 3 — Etapa 2: Brand DNA (Priority: P2)

**Goal**: User sees AI-extracted brand identity (or "analyzing" state) and can edit/confirm each field; edited fields lose the AI badge.

**Independent Test**: Arrive at step 2 with analysis done → fields pre-populated with AI badge → edit one field → badge changes to "edited by you" → advance → all data persisted.

### Implementation

- [X] T047 [US3] Create Lambda `backend/functions/onboarding_step2/` — `GET /onboarding/step/2`: returns `OnboardingProfile` fields + `analysis_status`; `PUT /onboarding/step/2`: saves Brand DNA fields, marks edited fields by removing them from `ai_generated_fields` JSON, sets `onboarding_step=2`. Files: `handler.py`, `router.py`, `schemas.py`, `service.py`
- [X] T048 [US3] Register `onboarding_step2` in `backend/sls/functions/onboarding.yml`
- [X] T049 [US3] Create frontend service `frontend/src/app/services/onboarding/step-2.ts` — `getStep2()` + `saveStep2(data)` + React Query hook `useStep2Query()` with 5 s polling when `analysis_status === 'running'`
- [X] T050 [US3] Create `frontend/src/ui/pages/onboarding/components/step-2-dna/schema.ts` — Zod schema for: `voice_tones` (array of strings, min 1), `color_palette` (array of hex strings, max 6), `visual_style` (string), `approved_vocabulary` (array of strings), `forbidden_terms` (array of strings), `competitors` (array of strings), `positioning` (string)
- [X] T051 [US3] Create `frontend/src/ui/pages/onboarding/components/step-2-dna/model.ts` — `useStep2Model()`: loads data from `useStep2Query()`, initializes form, tracks `aiGeneratedFields` set, when user edits a field removes it from set, maps set to `{ fieldName: boolean }` for view
- [X] T052 [US3] Create `frontend/src/ui/pages/onboarding/components/step-2-dna/view.tsx` — pure UI: "analyzing" overlay when `analysis_status === 'running'` with option to fill manually; voice tones multi-select; color palette hex input (max 6 slots); visual style radio group; vocabulary/forbidden/competitors tag inputs; positioning textarea; AI badge on AI-generated fields; "edited by you" badge on user-edited fields; all text via `t('onboarding.step2.*')`
- [X] T053 [US3] Create `frontend/src/ui/pages/onboarding/components/step-2-dna/index.tsx` — ViewModel wiring
- [X] T054 [US3] Add `onboarding.step2.*` translation keys to en/pt/es locale files
- [X] T055 [US3] Write Pytest tests in `backend/tests/functions/onboarding_step2/test_service.py` — (a) GET with analysis running → returns `analysis_status: running`; (b) PUT with voice_tones → `ai_generated_fields` no longer contains `voice_tones`; (c) step advances to 2

**Checkpoint**: Step 2 displays AI data with badges; editing updates badge state; all fields save correctly.

---

## Phase 7: User Story 4 — Etapa 3: Público-Alvo (Priority: P2)

**Goal**: Platform suggests 1–3 AI personas; user can validate, edit, delete, or add new ones; at least 1 persona required to advance.

**Independent Test**: Arrive at step 3 → 1–3 suggested personas shown → delete one, edit another → save → advance to step 4. Also test: try to advance with 0 personas → blocked with error message.

### Implementation

- [X] T056 [US4] Create Lambda `backend/functions/onboarding_step3/` — endpoints: `GET /onboarding/step/3/personas` (list personas for workspace), `POST /onboarding/step/3/personas` (create), `PUT /onboarding/step/3/personas/{persona_id}` (update), `DELETE /onboarding/step/3/personas/{persona_id}` (delete), `PUT /onboarding/step/3` (advance step — validates ≥ 1 persona exists, sets `onboarding_step=3`). Files: `handler.py`, `router.py`, `schemas.py`, `service.py`
- [X] T057 [US4] Implement persona auto-suggestion logic in `backend/functions/onboarding_step3/service.py` — on `GET /personas`, if workspace has 0 personas AND `OnboardingProfile` data exists, call Claude API to generate 1–3 persona suggestions and persist them with `is_ai_generated=True` before returning
- [X] T058 [US4] Register `onboarding_step3` in `backend/sls/functions/onboarding.yml`
- [X] T059 [US4] Create frontend service `frontend/src/app/services/persona/index.ts` + `hooks/use-personas.ts` (useQuery), `hooks/use-create-persona.ts` (useMutation), `hooks/use-update-persona.ts` (useMutation), `hooks/use-delete-persona.ts` (useMutation) in `frontend/src/app/services/persona/`
- [X] T060 [US4] Create `frontend/src/ui/pages/onboarding/components/step-3-personas/schema.ts` — Zod schema for persona form: `name` (required), `description` (required), `age_range` (string), `preferred_channels` (array), `pain_points` (array)
- [X] T061 [US4] Create `frontend/src/ui/pages/onboarding/components/step-3-personas/model.ts` — `useStep3Model()`: loads personas, manages add-persona form, edit-in-place state per persona card, delete with optimistic update, `canAdvance = personas.length >= 1`
- [X] T062 [US4] Create `frontend/src/ui/pages/onboarding/components/step-3-personas/view.tsx` — pure UI: list of persona cards (name, description, age range, channels, pain points); edit/delete buttons per card; "Add Persona" button opens blank form; advance blocked with error message when `personas.length === 0`; all text via `t('onboarding.step3.*')`
- [X] T063 [US4] Create `frontend/src/ui/pages/onboarding/components/step-3-personas/index.tsx` — ViewModel wiring
- [X] T064 [US4] Add `onboarding.step3.*` translation keys to en/pt/es locale files
- [X] T065 [US4] Write Pytest tests in `backend/tests/functions/onboarding_step3/test_service.py` — (a) POST creates persona; (b) DELETE removes persona; (c) PUT /step/3 with 0 personas → 422; (d) PUT /step/3 with ≥1 persona → step advances to 3

**Checkpoint**: Persona CRUD works; auto-suggestions generated; advance gate enforced.

---

## Phase 8: User Story 5 — Etapa 4: Conexão de Canais (Priority: P2)

**Goal**: User connects social channels (Instagram/Facebook/LinkedIn/X/TikTok) via each platform's native OAuth. Skipping is allowed with a warning. Connected channel status persists post-onboarding.

**Independent Test**: Click Connect on Instagram → OAuth redirect happens → on return status shows "Connected". Click Skip → advance to step 5 with skip warning displayed.

### Implementation

- [X] T066 [US5] Create Lambda `backend/functions/social_connect/` — `GET /social/{platform}/connect`: returns OAuth authorization URL for the requested platform (Instagram: Meta OAuth, Facebook: Meta OAuth, LinkedIn: LinkedIn OAuth 2.0, X: Twitter OAuth 2.0, TikTok: TikTok OAuth). Platform-specific URL builders per each. Files: `handler.py`, `router.py`, `schemas.py`, `service.py`
- [X] T067 [US5] Create Lambda `backend/functions/social_callback/` — `GET /social/{platform}/callback`: exchanges OAuth code for access_token + refresh_token, encrypts tokens using `shared/auth/crypto.py` before storing, upserts `SocialAccount` record for workspace. Returns redirect to `/onboarding?step=4&connected={platform}` on success or `/onboarding?step=4&error={platform}` on failure. Files: `handler.py`, `router.py`, `schemas.py`, `service.py`
- [X] T068 [US5] Create Lambda `backend/functions/onboarding_step4/` — `GET /onboarding/step/4/channels`: returns list of `SocialAccount` records for workspace with status (connected/not_connected); `DELETE /onboarding/step/4/channels/{platform}`: soft-deletes (sets `deleted_at`); `PUT /onboarding/step/4`: advance step (no channel requirement), sets `onboarding_step=4`. Files: `handler.py`, `router.py`, `schemas.py`, `service.py`
- [X] T069 [US5] Add env vars `INSTAGRAM_CLIENT_ID`, `INSTAGRAM_CLIENT_SECRET`, `FACEBOOK_CLIENT_ID`, `FACEBOOK_CLIENT_SECRET`, `LINKEDIN_CLIENT_ID`, `LINKEDIN_CLIENT_SECRET`, `TWITTER_CLIENT_ID`, `TWITTER_CLIENT_SECRET`, `TIKTOK_CLIENT_ID`, `TIKTOK_CLIENT_SECRET`, `SOCIAL_CALLBACK_BASE_URL` to `backend/sls/config/env.yml` and `.env.example`
- [X] T070 [US5] Register `social_connect`, `social_callback`, `onboarding_step4` in `backend/sls/functions/onboarding.yml` (social_callback does NOT require JWT auth — it's the OAuth return URL)
- [X] T071 [US5] Create frontend service `frontend/src/app/services/social-channel/index.ts` + `hooks/use-social-channels.ts` (useQuery for channel list) + `connect-channel.ts` (navigates to OAuth URL)
- [X] T072 [US5] Create `frontend/src/ui/pages/onboarding/components/step-4-channels/model.ts` — `useStep4Model()`: loads channel list, `connectChannel(platform)` opens `GET /social/{platform}/connect` URL in same window, reads `?connected` and `?error` query params on mount (from OAuth return), `skipChannels()` calls `PUT /onboarding/step/4` and advances
- [X] T073 [US5] Create `frontend/src/ui/pages/onboarding/components/step-4-channels/view.tsx` — pure UI: 5 channel cards (Instagram, Facebook, LinkedIn, X, TikTok) each with platform logo, "Connect" / "Connected" / "Reconnect" state, error message + retry on failure, "Skip for now" button with warning banner; all text via `t('onboarding.step4.*')`
- [X] T074 [US5] Create `frontend/src/ui/pages/onboarding/components/step-4-channels/index.tsx` + `schema.ts` (no form validation needed)
- [X] T075 [US5] Add `onboarding.step4.*` translation keys to en/pt/es locale files
- [X] T076 [US5] Write Pytest tests in `backend/tests/functions/social_connect/test_service.py` — (a) GET /social/instagram/connect → returns URL containing `identity_provider=instagram`; (b) GET /social/unknown/connect → 404; write tests in `backend/tests/functions/social_callback/test_service.py` — (c) valid code + platform → SocialAccount created with encrypted tokens; (d) invalid code → redirect with error param

**Checkpoint**: OAuth connect flow works for at least one platform; skip path advances step; connected status persists.

---

## Phase 9: User Story 6 — Etapa 5: Primeira Entrega Demo (Priority: P3)

**Goal**: Platform generates 3 demo content pieces (feed post, story, copy). User can approve, regenerate, or edit each. Brand Voice Score shows ~35% after completion.

**Independent Test**: After completing steps 1–4 → advance to step 5 → loading screen shows progress messages → within 5 min, 3 pieces displayed → approve one piece → piece status becomes "approved" in DB.

### Implementation

- [X] T077 [US6] Create Lambda `backend/functions/onboarding_step5/` — `POST /onboarding/step/5/generate`: triggers demo content generation (dispatches SQS job to `DEMO_GEN_QUEUE_URL`), creates 3 `DemoContent` rows with `status=draft`; `GET /onboarding/step/5/status`: returns `{ generation_status, brand_voice_score, pieces_ready }` (poll this until `pieces_ready=true`); `GET /onboarding/step/5/content`: returns list of `DemoContent` rows; `PUT /onboarding/step/5/content/{id}/approve`: sets `status=approved`; `POST /onboarding/step/5/content/{id}/regenerate`: dispatches regen job, sets `status=draft` + increments `version`. Files: `handler.py`, `router.py`, `schemas.py`, `service.py`
- [X] T078 [US6] Implement Brand Voice Score calculation in `backend/functions/onboarding_step5/service.py` — score = count of non-empty profile fields / total profile fields × 100, capped at 35% for onboarding completion; returned in `/status` response
- [X] T079 [US6] Implement SQS consumer stub in `backend/shared/services/demo_generator.py` — `generate_demo_content(workspace_id)`: fetches `OnboardingProfile`, calls Claude API (model: claude-sonnet-4-6) with brand context prompt, generates 3 pieces (feed/story/copy), updates `DemoContent` rows
- [X] T080 [US6] Implement SES email in `backend/shared/services/ses_sender.py` — `send_demo_ready_email(user_email, workspace_name, dashboard_url)`: sends transactional email via SES when demo generation completes
- [X] T081 [US6] Register `onboarding_step5` in `backend/sls/functions/onboarding.yml`
- [X] T082 [US6] Create frontend service `frontend/src/app/services/onboarding/step-5.ts` — `triggerGeneration()`, `getGenerationStatus()`, `getContent()`, `approveContent(id)`, `regenerateContent(id)`; React Query hook `useGenerationStatusQuery()` with 10 s polling interval until `pieces_ready=true`
- [X] T083 [US6] Create `frontend/src/ui/pages/onboarding/components/step-5-demo/model.ts` — `useStep5Model()`: triggers generation on mount if status is idle, polls status, `isGenerating`, `isReady`, `content`, `brandVoiceScore`, `approvePiece(id)`, `regeneratePiece(id)`
- [X] T084 [US6] Create `frontend/src/ui/pages/onboarding/components/step-5-demo/view.tsx` — pure UI: loading state with cycling messages ("Estudando sua marca", "Escrevendo as primeiras peças", "Gerando criativos") from locale file; content cards for feed/story/copy with approve + regenerate buttons; Brand Voice Score gauge (35%); "Go to Dashboard" CTA; all text via `t('onboarding.step5.*')`
- [X] T085 [US6] Create `frontend/src/ui/pages/onboarding/components/step-5-demo/index.tsx` + `schema.ts` (no form)
- [X] T086 [US6] Add `onboarding.step5.*` translation keys to en/pt/es locale files — including loading messages, piece labels, score label, CTA
- [X] T087 [US6] Mark `onboarding_step=5` (completed) on `PUT /onboarding/step/5/complete` (or as part of `generate`) — set `onboarding_completed_at = now()` on Workspace
- [X] T088 [US6] Write Pytest tests in `backend/tests/functions/onboarding_step5/test_service.py` — (a) POST generate → 3 DemoContent rows created with status=draft; (b) GET status → returns brand_voice_score ~35%; (c) PUT approve → status=approved; (d) POST regenerate → version incremented

**Checkpoint**: Demo content generation triggered; loading screen shows; 3 pieces displayed; approve/regenerate works; Brand Voice Score shown.

---

## Phase 10: Polish & Cross-Cutting Concerns

**Purpose**: i18n completeness, security, observability, GDPR, mobile, and robustness.

- [X] T089 [P] Audit all onboarding frontend components for hardcoded strings — any string not wrapped in `t()` must be moved to locale files (en/pt/es). Run `grep -r '"[A-Z][a-z]' frontend/src/ui/pages/onboarding/` and fix violations
- [X] T090 [P] Implement `beforeLoad` guard in `frontend/src/app/routes/onboarding.tsx` to detect browser language via `navigator.language` and set i18next language if not already set; add manual language switcher to onboarding wizard header
- [ ] T091 Verify onboarding wizard is fully functional on 375 px viewport — test each step's layout, form inputs, and buttons on mobile breakpoint; fix any overflow or unclickable elements in `view.tsx` files
- [X] T092 [P] Create `backend/functions/user_data_export/` Lambda — `GET /user/data-export`: returns all workspace data as JSON (FR-029); register in `backend/sls/functions/user.yml`
- [X] T093 [P] Create `backend/functions/user_data_delete/` Lambda — `DELETE /user/data`: soft-deletes workspace + user account, dispatches account-deletion job (FR-029); register in `backend/sls/functions/user.yml`
- [X] T094 Add observability logging in each Lambda `service.py` for FR-030 metrics: log `{ event: "onboarding_step_complete", step, workspace_id, duration_ms }` on each step completion; log `{ event: "social_connect_result", platform, success }` in `social_callback/service.py`
- [X] T095 Add error boundary component `frontend/src/ui/pages/onboarding/components/onboarding-error-boundary/index.tsx` — catches render errors in any step, shows user-friendly error with retry button; all text via `t('onboarding.error.*')`; add keys to locale files
- [X] T096 Add `onboarding.error.*` translation keys to en/pt/es locale files
- [X] T097 [P] Run Ruff lint + type-check on all new backend files: `ruff check backend/functions/onboarding_* backend/functions/social_* backend/functions/logo_* backend/shared/services/`; fix all violations
- [X] T098 [P] Run ESLint + TypeScript compiler on all new frontend files: `npm run lint --prefix frontend` and `npm run type-check --prefix frontend`; fix all violations

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately
- **Foundational (Phase 2)**: Requires Phase 1 complete — BLOCKS all user stories
- **US1 (Phase 3)**: Requires Phase 2 complete
- **US7 (Phase 4)**: Requires Phase 2 complete — can run in parallel with US1
- **US2 (Phase 5)**: Requires Phase 2 + US1 (auth) complete
- **US3 (Phase 6)**: Requires US2 complete (needs brand data)
- **US4 (Phase 7)**: Requires US3 complete (needs brand DNA for persona generation)
- **US5 (Phase 8)**: Requires US4 complete
- **US6 (Phase 9)**: Requires US5 complete
- **Polish (Phase 10)**: Requires all user story phases complete

### User Story Dependencies

- **US1 + US7 (P1)**: Start together after Foundational phase
- **US2 (P1)**: After US1 (registration creates workspace)
- **US3–US5 (P2)**: Sequential per spec (each step uses data from previous)
- **US6 (P3)**: After US5

### Parallel Opportunities Within Each Phase

**Phase 1 (Setup):**
- T003 (Persona model), T004 (DemoContent model), T005 (SocialPlatform enum), T007 (S3 helper), T008 (SQS helper), T009 (SES helper) — all independent

**Phase 2 (Foundational):**
- T014 (entity), T015 (entity), T016 (entity) — all independent
- T017 (service) → T018 (route) → T019 (wizard shell)

**Phase 3 (US1) parallel:**
- T022 (register service) and T023 (google callback) — different files
- T025 (register frontend) and T026 (login frontend) — different files

---

## Parallel Example: Phase 1 Setup

```bash
# Launch all DB model + shared service tasks together:
Task T003: "Create Persona model in backend/shared/db/models/onboarding.py"
Task T004: "Create DemoContent model in backend/shared/db/models/onboarding.py"
Task T005: "Add TikTok + X to SocialPlatform enum in backend/shared/db/models/social.py"
Task T007: "Create S3 uploader helper in backend/shared/services/s3_uploader.py"
Task T008: "Create SQS dispatcher helper in backend/shared/services/sqs_dispatcher.py"
Task T009: "Create SES sender helper in backend/shared/services/ses_sender.py"
```

## Parallel Example: Phase 8 (US5 Social Channels)

```bash
# All Lambda files and frontend service for social channels can run together:
Task T066: "Create social_connect Lambda"
Task T071: "Create social-channel frontend service"
# Then wire them together in T072 (model) → T073 (view) → T074 (ViewModel)
```

---

## Implementation Strategy

### MVP (User Stories 1, 7, 2 only)

1. Complete Phase 1: Setup (schema + shared services)
2. Complete Phase 2: Foundational (status API + wizard shell)
3. Complete Phase 3: US1 (registration → workspace → onboarding redirect)
4. Complete Phase 4: US7 (navigation + progress persistence)
5. Complete Phase 5: US2 (Step 1 brand form)
6. **STOP and VALIDATE**: End-to-end flow from signup → step 1 → advance works

### Incremental Delivery

- Add US3 (Step 2 Brand DNA) — Step 2 screen works with or without AI data
- Add US4 (Step 3 Personas) — independently testable, requires US2 data
- Add US5 (Step 4 Channels) — independently testable, social OAuth optional
- Add US6 (Step 5 Demo) — full onboarding loop complete
- Polish phase — production readiness

### Parallel Team Strategy (if >1 developer)

Once Phase 1 + 2 complete:
- Dev A: US1 + US7 (auth + navigation)
- Dev B: Phase 1 remaining setup tasks (SQS/SES stubs)
- After US1 done: Dev A → US2 (Step 1), Dev B → US3 (Step 2) prep

---

## Notes

- `[P]` tasks touch different files — no merge conflicts
- Each step PUT endpoint should idempotently update `onboarding_step` (only advance, never regress unless user navigates back via UI)
- Social OAuth callback Lambda (`social_callback`) must NOT require JWT auth in API Gateway — it receives the OAuth code before the user's token refreshes
- All social access tokens must be encrypted at rest using `backend/shared/auth/crypto.py` before storing in DB (FR-027)
- Commit after each task or logical group; Conventional Commits format
- Stop at each phase checkpoint to validate the increment independently
