import { useMemo, useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { useTranslation } from "react-i18next";
import { useStep2Query, useSaveStep2 } from "@services/onboarding/step-2";
import { createStep2Schema, type Step2FormData } from "./schema";

export function useStep2Model(onNext: () => void) {
  const { t } = useTranslation("onboarding");
  const { data: step2Data, isLoading, isRefetching } = useStep2Query();
  const { mutateAsync: save, isPending: isSaving } = useSaveStep2();
  const [editedFields, setEditedFields] = useState<Set<string>>(new Set());

  const schema = useMemo(() => createStep2Schema((key) => t(key as never)), [t]);

  const form = useForm<Step2FormData>({
    resolver: zodResolver(schema),
    values: {
      voice_tones: step2Data?.voice_tones ?? null,
      approved_vocabulary: step2Data?.approved_vocabulary ?? null,
      forbidden_terms: step2Data?.forbidden_terms ?? null,
      positioning: step2Data?.positioning ?? null,
      business_description: step2Data?.business_description ?? null,
      products_services: step2Data?.products_services ?? null,
    },
  });

  function markEdited(field: string) {
    setEditedFields((prev) => new Set(prev).add(field));
  }

  const onSubmit = form.handleSubmit(async (data) => {
    await save({
      voice_tones: data.voice_tones ?? undefined,
      approved_vocabulary: data.approved_vocabulary ?? undefined,
      forbidden_terms: data.forbidden_terms ?? undefined,
      positioning: data.positioning ?? undefined,
      business_description: data.business_description ?? undefined,
      products_services: data.products_services ?? undefined,
      advance_to: 3,
      edited_fields: Array.from(editedFields),
    });
    onNext();
  });

  function isAiGenerated(field: string): boolean {
    return step2Data?.ai_generated_fields?.[field] === true;
  }

  function isUserEdited(field: string): boolean {
    return editedFields.has(field) || step2Data?.ai_generated_fields?.[field] === false;
  }

  return {
    form,
    onSubmit,
    isLoading,
    isSaving,
    isRefetching,
    analysisStatus: step2Data?.analysis_status ?? "pending",
    markEdited,
    isAiGenerated,
    isUserEdited,
  };
}
