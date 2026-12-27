import { useEffect, useMemo, useRef, useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { useTranslation } from "react-i18next";
import { saveStep1 } from "@services/onboarding/step-1";
import { useOnboardingStatus } from "@services/onboarding/hooks/use-onboarding-status";
import { createStep1Schema, type Step1FormData } from "./schema";

const INDUSTRIES = [
  "technology",
  "retail",
  "food_beverage",
  "health_wellness",
  "education",
  "finance",
  "real_estate",
  "entertainment",
  "fashion",
  "automotive",
  "travel",
  "food",
  "health",
  "services",
  "luxury",
  "construction",
  "other",
];

export function useStep1Model(onNext: () => void) {
  const { t } = useTranslation("onboarding");
  const [submitError, setSubmitError] = useState<string | null>(null);
  const { status } = useOnboardingStatus();
  const hydrated = useRef(false);

  const schema = useMemo(() => createStep1Schema((key) => t(key as never)), [t]);

  const form = useForm<Step1FormData>({
    resolver: zodResolver(schema),
    defaultValues: {
      name: "",
      industry: "",
      timezone: "America/Sao_Paulo",
      site_url: "",
      instagram_url: "",
    },
  });

  // Re-hydrate already-saved workspace data once, so navigating back to this
  // step doesn't show a blank form when the user already filled it in before.
  useEffect(() => {
    if (hydrated.current || !status) return;
    hydrated.current = true;
    form.reset({
      name: status.workspace_name ?? "",
      industry: status.industry ?? "",
      timezone: status.timezone ?? "America/Sao_Paulo",
      site_url: status.site_url ?? "",
      instagram_url: status.instagram_url ?? "",
    });
  }, [status, form]);

  const onSubmit = form.handleSubmit(async (data) => {
    setSubmitError(null);
    try {
      await saveStep1({
        name: data.name,
        industry: data.industry,
        timezone: data.timezone,
        site_url: data.site_url ?? null,
        instagram_url: data.instagram_url ?? null,
      });
      onNext();
    } catch {
      setSubmitError(t("error.description"));
    }
  });

  return {
    form,
    onSubmit,
    industries: INDUSTRIES,
    submitError,
    isSubmitting: form.formState.isSubmitting,
  };
}
