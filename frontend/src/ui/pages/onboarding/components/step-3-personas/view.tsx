import { useTranslation } from "react-i18next";
import { cn } from "@lib/cn";
import { buttonVariants } from "@/component-registry";
import type { useStep3Model } from "./model";
import type { IPersona } from "@services/persona/index";

const INPUT_CLASS =
  "w-full bg-surface-container-low text-on-surface placeholder:text-on-surface-variant transition-all focus-visible:outline-none border border-outline-variant/20 rounded-lg focus:ring-1 focus:ring-primary focus:border-primary py-3 px-4 text-sm";

const LABEL_CLASS = "block text-[0.6875rem] font-bold text-on-surface-variant uppercase tracking-wider mb-1 ml-1";

type Step3PersonasViewProps = ReturnType<typeof useStep3Model>;

function PersonaCard({
  persona,
  onEdit,
  onDelete,
}: {
  persona: IPersona;
  onEdit: (id: string) => void;
  onDelete: (id: string) => void;
}) {
  const { t } = useTranslation("onboarding");

  return (
    <div className="rounded-lg border border-outline-variant/20 bg-surface-container-low p-4 space-y-2">
      <div className="flex items-start justify-between">
        <div className="space-y-1">
          <h3 className="font-medium text-on-surface">{persona.name}</h3>
          {persona.is_ai_generated && (
            <span className="text-xs rounded-full bg-primary/10 text-primary px-2 py-0.5">
              {t("step3.aiGeneratedBadge")}
            </span>
          )}
        </div>
        <div className="flex gap-3 shrink-0">
          <button
            type="button"
            onClick={() => onEdit(persona.id)}
            className="text-xs text-on-surface-variant hover:text-on-surface transition-colors"
          >
            {t("step3.editPersona")}
          </button>
          <button
            type="button"
            onClick={() => onDelete(persona.id)}
            className="text-xs text-error hover:text-error/80 transition-colors"
          >
            {t("step3.deletePersona")}
          </button>
        </div>
      </div>

      {persona.description && (
        <p className="text-sm text-on-surface-variant">{persona.description}</p>
      )}

      <div className="flex flex-wrap gap-3 text-xs text-on-surface-variant">
        {persona.age_range && (
          <span>
            <span className="font-medium text-on-surface-variant">{t("step3.personaAgeRange")}: </span>
            {persona.age_range}
          </span>
        )}
        {persona.preferred_channels && persona.preferred_channels.length > 0 && (
          <span>
            <span className="font-medium text-on-surface-variant">{t("step3.personaChannels")}: </span>
            {persona.preferred_channels.join(", ")}
          </span>
        )}
      </div>

      {persona.pain_points && persona.pain_points.length > 0 && (
        <ul className="text-xs text-on-surface-variant list-disc list-inside space-y-0.5">
          {persona.pain_points.map((p, i) => (
            <li key={i}>{p}</li>
          ))}
        </ul>
      )}
    </div>
  );
}

function PersonaForm({
  form,
  onSubmit,
  onCancel,
  isSubmitting,
  editingId,
}: {
  form: ReturnType<typeof useStep3Model>["form"];
  onSubmit: (e: React.FormEvent) => void;
  onCancel: () => void;
  isSubmitting: boolean;
  editingId: string | null;
}) {
  const { t } = useTranslation("onboarding");
  const { register, formState: { errors } } = form;

  return (
    <form onSubmit={onSubmit} className="rounded-lg border border-primary/30 bg-surface-container-low p-4 space-y-4">
      <div className="space-y-1">
        <label className={LABEL_CLASS}>{t("step3.personaName")}</label>
        <input
          {...register("name")}
          className={INPUT_CLASS}
          placeholder="e.g. Marketing Manager"
        />
        {errors.name && <p className="text-xs text-error ml-1">{errors.name.message}</p>}
      </div>

      <div className="space-y-1">
        <label className={LABEL_CLASS}>{t("step3.personaDescription")}</label>
        <textarea
          {...register("description")}
          rows={2}
          className={cn(INPUT_CLASS, "resize-none")}
          placeholder={t("step3.personaDescription")}
        />
      </div>

      <div className="space-y-1">
        <label className={LABEL_CLASS}>{t("step3.personaAgeRange")}</label>
        <input
          {...register("age_range")}
          placeholder="e.g. 25-35"
          className={INPUT_CLASS}
        />
      </div>

      <div className="flex gap-2 justify-end pt-1">
        <button
          type="button"
          onClick={onCancel}
          className={cn(buttonVariants({ variant: "ghost", size: "sm" }))}
        >
          Cancel
        </button>
        <button
          type="submit"
          disabled={isSubmitting}
          className={cn(buttonVariants({ variant: "primary", size: "sm" }))}
        >
          {editingId ? "Save" : "Add"}
        </button>
      </div>
    </form>
  );
}

export function Step3PersonasView({
  personas,
  isLoading,
  showForm,
  editingId,
  form,
  onFormSubmit,
  isSubmitting,
  openAddForm,
  openEditForm,
  cancelForm,
  deletePersona,
  handleAdvance,
  isAdvancing,
  advanceError,
}: Step3PersonasViewProps) {
  const { t } = useTranslation("onboarding");

  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-16">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-on-surface">{t("step3.title")}</h2>
        <p className="text-sm text-on-surface-variant mt-1">{t("step3.description")}</p>
      </div>

      <div className="space-y-3">
        {personas.map((persona) => (
          <PersonaCard
            key={persona.id}
            persona={persona}
            onEdit={openEditForm}
            onDelete={deletePersona}
          />
        ))}

        {showForm && (
          <PersonaForm
            form={form}
            onSubmit={onFormSubmit}
            onCancel={cancelForm}
            isSubmitting={isSubmitting}
            editingId={editingId}
          />
        )}

        {!showForm && (
          <button
            type="button"
            onClick={openAddForm}
            className="w-full rounded-lg border border-dashed border-outline-variant/30 py-3 text-sm text-on-surface-variant hover:text-on-surface hover:border-primary/50 transition-colors"
          >
            {t("step3.addPersona")}
          </button>
        )}
      </div>

      {advanceError && <p className="text-sm text-error">{advanceError}</p>}

      <button
        type="button"
        onClick={handleAdvance}
        disabled={isAdvancing}
        className={cn(buttonVariants({ variant: "primary", size: "md" }), "w-full")}
      >
        {t("navigation.next")}
      </button>
    </div>
  );
}
