# Feature Specification: Workspace Logo Fix, Field Descriptions & AI Color Palette Enforcement

**Feature Branch**: `003-workspace-logo-ai-palette`
**Created**: 2026-05-30
**Status**: Draft
**Input**: User description: "upload de logo está dando erro na pagina do workspace, colocar descrições ao lado de cada informação do onboarding/edit de workspace, trocar a logo para svg para ser melhor da IA ler, forçar a IA a manter a paleta de cores na geração de conteúdo"

---

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Fix Logo Upload on Workspace Page (Priority: P1)

A user visits the workspace details page and tries to upload a new logo by clicking the logo thumbnail. Currently the upload flow fails with an error. After this fix, the upload should complete successfully and the new logo should appear immediately.

**Why this priority**: This is a regression / broken flow. Users cannot update their workspace logo from the details page at all, making it the most urgent fix.

**Independent Test**: Can be tested by navigating to an existing workspace details page, clicking the logo area, selecting an image file, and confirming the logo updates without errors.

**Acceptance Scenarios**:

1. **Given** the workspace details page is open and the user clicks the logo area, **When** they select a valid image file (PNG, JPEG, or SVG), **Then** the file is uploaded successfully, the workspace logo is updated, and the new logo renders in place without a page reload.
2. **Given** the user attempts to upload a file that exceeds the size limit or has an unsupported format, **When** the upload is attempted, **Then** a clear, user-friendly error message is displayed and the previous logo is preserved.
3. **Given** a network error occurs during upload, **When** the upload fails, **Then** the user sees an error message and can retry without losing their current logo.

---

### User Story 2 - Add Field Descriptions in Workspace Onboarding & Edit (Priority: P2)

A user filling out the workspace onboarding flow or editing their workspace profile sees each form field accompanied by a short, contextual description that explains what information to enter and why it matters for content generation.

**Why this priority**: Without descriptions, users don't understand what to write in fields like "positioning" or "visual identity," leading to poor-quality AI outputs. This directly improves content quality.

**Independent Test**: Can be tested by opening onboarding step 1 (brand info) or the workspace edit page and verifying that each field has a visible descriptive hint below or alongside the label.

**Acceptance Scenarios**:

1. **Given** the user is on any onboarding step with text inputs, **When** they view each field, **Then** they see a short description (1–2 sentences) explaining what to fill in and how it impacts their brand's AI-generated content.
2. **Given** the user is on the workspace edit page, **When** they view onboarding fields such as "Business Description," "Competitors," "Positioning," "Visual Style," and "Visual Identity," **Then** each field has a contextual hint visible without additional interaction (no tooltip required).
3. **Given** the user is on a tag-input field (voice tones, approved vocabulary, forbidden terms), **When** they view the field, **Then** they see a hint explaining what values are appropriate.

---

### User Story 3 - Prefer SVG Format for Workspace Logo (Priority: P3)

When a user uploads a workspace logo, the system guides them to use SVG format — emphasizing that SVG files produce better results when AI reads and references the brand's visual identity. The system still accepts PNG and JPEG for backwards compatibility but visually recommends SVG.

**Why this priority**: SVG logos allow the AI to better extract brand colours, shapes, and identity cues, improving generated content quality. This is a quality improvement rather than a critical fix.

**Independent Test**: Can be tested by opening the logo upload area and confirming SVG is displayed as the recommended format, and that uploading an SVG works correctly end-to-end.

**Acceptance Scenarios**:

1. **Given** the user sees the logo upload area, **When** they view it, **Then** SVG is prominently indicated as the recommended format (e.g., label or hint text), while PNG and JPEG are listed as accepted alternatives.
2. **Given** the user uploads an SVG file, **When** the upload completes, **Then** the SVG is stored and displayed correctly, preserving vector quality.
3. **Given** the user uploads a PNG or JPEG, **When** the upload completes, **Then** the file is accepted and processed normally (no regression).

---

### User Story 4 - Enforce Color Palette in AI Content Generation (Priority: P2)

When the system generates demo content or any AI-assisted content for a workspace that has a color palette defined, the AI prompt explicitly includes the workspace's color palette so that generated content references or respects those brand colors (e.g., in captions, visual direction hints, or style cues).

**Why this priority**: Without palette enforcement, AI-generated content ignores the brand's visual identity, making outputs feel generic and misaligned with the workspace's branding.

**Independent Test**: Can be tested by creating a workspace with a defined color palette, triggering content generation, and verifying that the generated content text references or acknowledges the defined colors.

**Acceptance Scenarios**:

1. **Given** a workspace has one or more colors defined in its color palette, **When** AI content generation is triggered, **Then** the AI prompt includes the color palette values and the generated content reflects or references those colors in style guidance or captions.
2. **Given** a workspace has no color palette defined, **When** AI content generation is triggered, **Then** the generation proceeds normally without color palette constraints and no error is shown.
3. **Given** the color palette is updated by the user, **When** new content is generated after the update, **Then** the newly generated content uses the updated palette, not the previous one.

---

### Edge Cases

- What happens when the logo upload URL endpoint is unavailable (network error or API error)?
- What if an SVG file is malformed or empty — should it be accepted or rejected?
- What if a workspace has a color palette with only one color — does the AI prompt still handle it gracefully?
- What if the user quickly uploads two logos in succession — does only the second one persist?
- What if field descriptions are very long on small screens — are they properly truncated or wrapped?

---

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The logo upload flow on the workspace details page MUST complete successfully when the user selects a valid file (PNG, JPEG, or SVG).
- **FR-002**: The system MUST display a clear error message when logo upload fails, without disrupting the existing logo display.
- **FR-003**: Every text input and tag-input field in the workspace onboarding steps and workspace edit page MUST have a visible descriptive hint explaining its purpose and how it affects AI-generated content.
- **FR-004**: The logo upload component MUST visually indicate SVG as the recommended format while still accepting PNG and JPEG.
- **FR-005**: When a workspace has a defined color palette, the AI content generation service MUST include those color values in the prompt sent to the AI model.
- **FR-006**: Content generation for workspaces with no color palette MUST continue to work without errors or degradation.
- **FR-007**: Updated color palette values MUST be reflected in subsequent content generation requests without requiring a workspace re-creation.

### Key Entities

- **Workspace**: Has a name, industry, logo URL, logo status, and an associated OnboardingProfile.
- **OnboardingProfile**: Contains brand fields (business description, products/services, competitors, positioning, visual style, visual identity, voice tones, approved vocabulary, forbidden terms) and the color palette (list of hex color strings).
- **DemoContent**: AI-generated content pieces (feed, story, copy) tied to a workspace, produced by the content generation service.

---

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Logo upload on the workspace details page completes successfully for 100% of valid file uploads (PNG, JPEG, SVG under 5 MB).
- **SC-002**: All form fields in onboarding and workspace edit display a contextual description — zero fields without hints after the change.
- **SC-003**: SVG is presented as the recommended logo format across all upload surfaces, visible without any additional user interaction.
- **SC-004**: For workspaces with a color palette, 100% of AI content generation requests include the palette in the prompt.
- **SC-005**: Content generation for workspaces without a color palette continues to work with no increase in error rate.

---

## Assumptions

- The logo upload bug on the workspace details page is a frontend-side issue (likely a missing or misconfigured call to the logo upload URL endpoint), not a backend service failure.
- Field descriptions will be implemented as visible hint text directly below each field label, not as tooltips or hover states, to ensure accessibility and discoverability.
- "Forcing" the AI to use the color palette means including the hex values in the AI prompt's system or user instructions — no separate color enforcement infrastructure is required at this stage.
- The color palette is stored as a list of hex strings (e.g., `["#FF5733", "#3498DB"]`) in the OnboardingProfile and is already persisted in the database.
- SVG recommendation is a UI-only change (label/hint text); the backend already accepts SVG files.
- All four improvements will be delivered together in one feature branch as they share the same workspace onboarding/edit context.
