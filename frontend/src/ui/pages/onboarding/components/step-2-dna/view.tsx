import { useTranslation } from "react-i18next";
import { cn } from "@lib/cn";
import { buttonVariants } from "@/component-registry";
import { MultiSelectChips } from "@components/multi-select-chips";
import { VOICE_TONE_VALUES } from "../../constants/voice-tones";
import type { useStep2Model } from "./model";

const INPUT_CLASS =
  "w-full bg-surface-container-low text-on-surface placeholder:text-on-surface-variant transition-all focus-visible:outline-none border border-outline-variant/20 rounded-lg focus:ring-1 focus:ring-primary focus:border-primary py-3 px-4 text-sm";

const TEXTAREA_CLASS = INPUT_CLASS + " resize-none";

type Step2DnaViewProps = ReturnType<typeof useStep2Model>;

function TagInput({
  value,
  onChange,
  placeholder,
}: {
  value: string[] | null | undefined;
  onChange: (tags: string[]) => void;
  placeholder: string;
}) {
  const tags = value ?? [];

  function addPending(input: HTMLInputElement) {
    const tag = input.value.trim();
    if (tag && !tags.includes(tag)) {
      onChange([...tags, tag]);
      input.value = "";
    }
  }

  function handleKeyDown(e: React.KeyboardEvent<HTMLInputElement>) {
    if (e.key === "Enter" || e.key === ",") {
      e.preventDefault();
      addPending(e.currentTarget);
    }
  }

  function handleBlur(e: React.FocusEvent<HTMLInputElement>) {
    addPending(e.currentTarget);
  }

  function removeTag(index: number) {
    onChange(tags.filter((_, i) => i !== index));
  }

  return (
    <div className="rounded-md border border-outline-variant/20 bg-surface-container-low px-3 py-2 flex flex-wrap gap-1.5 min-h-[42px]">
      {tags.map((tag, i) => (
        <span
          key={i}
          className="inline-flex items-center gap-1 rounded-full bg-primary/10 px-2 py-0.5 text-xs text-primary"
        >
          {tag}
          <button
            type="button"
            onClick={() => removeTag(i)}
            className="hover:text-destructive transition-colors"
          >
            ×
          </button>
        </span>
      ))}
      <input
        type="text"
        placeholder={tags.length === 0 ? placeholder : ""}
        onKeyDown={handleKeyDown}
        onBlur={handleBlur}
        className="flex-1 min-w-[120px] bg-transparent text-sm outline-none placeholder:text-on-surface-variant"
      />
    </div>
  );
}

function AiBadge({ isAi, isEdited }: { isAi: boolean; isEdited: boolean }) {
  const { t } = useTranslation("onboarding");
  if (isEdited)
    return (
      <span className="text-xs rounded-full bg-amber-500/10 text-amber-600 px-2 py-0.5">
        {t("step2.editedBadge")}
      </span>
    );
  if (isAi)
    return (
      <span className="text-xs rounded-full bg-primary/10 text-primary px-2 py-0.5">
        {t("step2.aiBadge")}
      </span>
    );
  return null;
}

export function Step2DnaView({
  form,
  onSubmit,
  isLoading,
  isSaving,
  markEdited,
  isAiGenerated,
  isUserEdited,
}: Step2DnaViewProps) {
  const { t } = useTranslation("onboarding");
  const { watch, setValue, formState: { errors } } = form;

  const voiceToneOptions = VOICE_TONE_VALUES.map((value) => ({
    value,
    label: t(`step2.voiceToneOptions.${value}`),
  }));

  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-16">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary" />
      </div>
    );
  }

  return (
    <form onSubmit={onSubmit} className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-foreground">{t("step2.title")}</h2>
      </div>

      {/* Voice Tones */}
      <div className="space-y-1">
        <div className="flex items-center gap-2">
          <label className="text-sm font-medium text-foreground">{t("step2.voiceTones")}</label>
          <AiBadge isAi={isAiGenerated("voice_tones")} isEdited={isUserEdited("voice_tones")} />
        </div>
        <MultiSelectChips
          options={voiceToneOptions}
          value={watch("voice_tones")}
          onChange={(tags) => {
            setValue("voice_tones", tags);
            markEdited("voice_tones");
          }}
          customPlaceholder={t("step2.voiceTonesPlaceholder")}
        />
        {errors.voice_tones && (
          <p className="text-xs text-destructive">{errors.voice_tones.message}</p>
        )}
      </div>

      {/* Approved Vocabulary */}
      <div className="space-y-1">
        <div className="flex items-center gap-2">
          <label className="text-sm font-medium text-foreground">
            {t("step2.approvedVocabulary")}
          </label>
          <AiBadge
            isAi={isAiGenerated("approved_vocabulary")}
            isEdited={isUserEdited("approved_vocabulary")}
          />
        </div>
        <TagInput
          value={watch("approved_vocabulary")}
          onChange={(tags) => {
            setValue("approved_vocabulary", tags);
            markEdited("approved_vocabulary");
          }}
          placeholder={t("step2.approvedVocabularyPlaceholder")}
        />
      </div>

      {/* Forbidden Terms */}
      <div className="space-y-1">
        <div className="flex items-center gap-2">
          <label className="text-sm font-medium text-foreground">{t("step2.forbiddenTerms")}</label>
          <AiBadge
            isAi={isAiGenerated("forbidden_terms")}
            isEdited={isUserEdited("forbidden_terms")}
          />
        </div>
        <TagInput
          value={watch("forbidden_terms")}
          onChange={(tags) => {
            setValue("forbidden_terms", tags);
            markEdited("forbidden_terms");
          }}
          placeholder={t("step2.forbiddenTermsPlaceholder")}
        />
      </div>

      {/* Business Description */}
      <div className="space-y-1">
        <div className="flex items-center gap-2">
          <label className="text-sm font-medium text-foreground">{t("step2.businessDescription")}</label>
          <AiBadge isAi={isAiGenerated("business_description")} isEdited={isUserEdited("business_description")} />
        </div>
        <textarea
          {...form.register("business_description")}
          onChange={(e) => {
            form.setValue("business_description", e.target.value);
            markEdited("business_description");
          }}
          rows={3}
          placeholder={t("step2.businessDescriptionPlaceholder")}
          className={TEXTAREA_CLASS}
        />
      </div>

      {/* Products & Services */}
      <div className="space-y-1">
        <div className="flex items-center gap-2">
          <label className="text-sm font-medium text-foreground">{t("step2.productsServices")}</label>
          <AiBadge isAi={isAiGenerated("products_services")} isEdited={isUserEdited("products_services")} />
        </div>
        <textarea
          {...form.register("products_services")}
          onChange={(e) => {
            form.setValue("products_services", e.target.value);
            markEdited("products_services");
          }}
          rows={3}
          placeholder={t("step2.productsServicesPlaceholder")}
          className={TEXTAREA_CLASS}
        />
      </div>

      {/* Positioning */}
      <div className="space-y-1">
        <div className="flex items-center gap-2">
          <label className="text-sm font-medium text-foreground">{t("step2.positioning")}</label>
          <AiBadge isAi={isAiGenerated("positioning")} isEdited={isUserEdited("positioning")} />
        </div>
        <textarea
          {...form.register("positioning")}
          onChange={(e) => {
            form.setValue("positioning", e.target.value);
            markEdited("positioning");
          }}
          rows={4}
          placeholder={t("step2.positioningPlaceholder")}
          className={TEXTAREA_CLASS}
        />
      </div>

      <button
        type="submit"
        disabled={isSaving}
        className={cn(buttonVariants({ variant: "primary", size: "md" }), "w-full")}
      >
        {t("navigation.next")}
      </button>
    </form>
  );
}
