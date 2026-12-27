import { useTranslation } from "react-i18next";
import { cn } from "@lib/cn";
import { buttonVariants } from "@/component-registry";
import type { useStep1Model } from "./model";

const INPUT_CLASS =
  "w-full bg-surface-container-low text-on-surface placeholder:text-on-surface-variant transition-all focus-visible:outline-none border border-outline-variant/20 rounded-lg focus:ring-1 focus:ring-primary focus:border-primary py-3 px-4 text-sm";

const LABEL_CLASS = "block text-[0.6875rem] font-bold text-on-surface-variant uppercase tracking-wider mb-1 ml-1";

type Step1BrandViewProps = ReturnType<typeof useStep1Model>;

export function Step1BrandView({
  form,
  onSubmit,
  industries,
  submitError,
  isSubmitting,
}: Step1BrandViewProps) {
  const { t } = useTranslation("onboarding");
  const tDyn = t as (key: string) => string;
  const { register, formState: { errors } } = form;

  return (
    <form onSubmit={onSubmit} className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-on-surface">{t("step1.title")}</h2>
      </div>

      {/* Company Name */}
      <div className="space-y-1">
        <label className={LABEL_CLASS}>{t("step1.companyName")}</label>
        <input
          {...register("name")}
          placeholder={t("step1.companyNamePlaceholder")}
          className={INPUT_CLASS}
        />
        {errors.name && <p className="text-xs text-error ml-1">{errors.name.message}</p>}
      </div>

      {/* Industry */}
      <div className="space-y-1">
        <label className={LABEL_CLASS}>{t("step1.industry")}</label>
        <div className="relative">
          <select
            {...register("industry")}
            className={cn(INPUT_CLASS, "appearance-none cursor-pointer pr-10")}
          >
            <option value="">{t("step1.industryPlaceholder")}</option>
            {industries.map((ind) => (
              <option key={ind} value={ind}>{tDyn(`step1.industries.${ind}`)}</option>
            ))}
          </select>
          <svg className="absolute right-3 top-1/2 -translate-y-1/2 h-4 w-4 text-on-surface-variant pointer-events-none" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" /></svg>
        </div>
        {errors.industry && <p className="text-xs text-error ml-1">{errors.industry.message}</p>}
      </div>

      {/* Timezone */}
      <div className="space-y-1">
        <label className={LABEL_CLASS}>{t("step1.timezone")}</label>
        <div className="relative">
          <select
            {...register("timezone")}
            className={cn(INPUT_CLASS, "appearance-none cursor-pointer pr-10")}
          >
            <optgroup label={t("step1.timezoneBrazil")}>
              <option value="America/Sao_Paulo">São Paulo / Brasília (UTC-3)</option>
              <option value="America/Manaus">Manaus (UTC-4)</option>
              <option value="America/Noronha">Fernando de Noronha (UTC-2)</option>
            </optgroup>
            <optgroup label={t("step1.timezoneUS")}>
              <option value="America/New_York">Eastern Time — New York (UTC-5)</option>
              <option value="America/Chicago">Central Time — Chicago (UTC-6)</option>
              <option value="America/Denver">Mountain Time — Denver (UTC-7)</option>
              <option value="America/Los_Angeles">Pacific Time — Los Angeles (UTC-8)</option>
              <option value="America/Anchorage">Alaska Time — Anchorage (UTC-9)</option>
              <option value="Pacific/Honolulu">Hawaii Time — Honolulu (UTC-10)</option>
            </optgroup>
          </select>
          <svg className="absolute right-3 top-1/2 -translate-y-1/2 h-4 w-4 text-on-surface-variant pointer-events-none" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" /></svg>
        </div>
        {errors.timezone && <p className="text-xs text-error ml-1">{errors.timezone.message}</p>}
      </div>

      {/* Site URL */}
      <div className="space-y-1">
        <label className={LABEL_CLASS}>{t("step1.siteUrl")}</label>
        <input
          {...register("site_url")}
          type="url"
          placeholder={t("step1.siteUrlPlaceholder")}
          className={INPUT_CLASS}
        />
        {errors.site_url && <p className="text-xs text-error ml-1">{errors.site_url.message}</p>}
      </div>

      {/* Instagram URL */}
      <div className="space-y-1">
        <label className={LABEL_CLASS}>{t("step1.instagramUrl")}</label>
        <input
          {...register("instagram_url")}
          type="url"
          placeholder={t("step1.instagramUrlPlaceholder")}
          className={INPUT_CLASS}
        />
        {errors.instagram_url && (
          <p className="text-xs text-error ml-1">{errors.instagram_url.message}</p>
        )}
      </div>

      <p className="text-xs text-on-surface-variant">{t("step1.analysisNote")}</p>

      {submitError && <p className="text-sm text-error">{submitError}</p>}

      <button
        type="submit"
        disabled={isSubmitting}
        className={cn(buttonVariants({ variant: "primary", size: "md" }), "w-full")}
      >
        {t("navigation.next")}
      </button>
    </form>
  );
}
