import { useMemo, useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { useTranslation } from "react-i18next";
import { useQueryClient } from "@tanstack/react-query";
import { useOnboardingStatus } from "@services/onboarding/hooks/use-onboarding-status";
import { getLogoUploadUrl, uploadLogoToS3 } from "@services/onboarding/step-1";
import { useStep2Query, useSaveStep2 } from "@services/onboarding/step-2";
import { ONBOARDING_QUERY_KEYS } from "@services/onboarding/hooks/query-keys";
import { createStep2VisualSchema, type Step2VisualFormData } from "./schema";

export function useStep2VisualModel(onNext: () => void) {
  const { t } = useTranslation("onboarding");
  const queryClient = useQueryClient();
  const { status } = useOnboardingStatus();
  const { data: step2Data, isLoading } = useStep2Query();
  const { mutateAsync: save, isPending: isSaving } = useSaveStep2();

  const [uploadProgress, setUploadProgress] = useState<number | null>(null);
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [manualOverride, setManualOverride] = useState(false);

  const schema = useMemo(() => createStep2VisualSchema((key) => t(key as never)), [t]);

  const form = useForm<Step2VisualFormData>({
    resolver: zodResolver(schema),
    values: {
      logo: null,
      color_palette: step2Data?.color_palette ?? null,
      visual_style: step2Data?.visual_style ?? null,
    },
  });

  const onSubmit = form.handleSubmit(async (data) => {
    setUploadError(null);

    let logo_url: string | null = null;

    if (data.logo && status?.workspace_id) {
      try {
        setUploadProgress(0);
        const { upload_url, logo_url: s3Url } = await getLogoUploadUrl({
          content_type: data.logo.type,
          workspace_id: status.workspace_id,
        });
        await uploadLogoToS3(upload_url, data.logo);
        logo_url = s3Url;
        setUploadProgress(100);
      } catch {
        setUploadError(t("step2Visual.logoUploadError"));
        return;
      }
    }

    await save({
      color_palette: data.color_palette ?? undefined,
      visual_style: data.visual_style ?? undefined,
      ...(logo_url ? { logo_url } : {}),
      advance_to: 2,
    });

    onNext();
  });

  function isAiGenerated(field: string): boolean {
    return step2Data?.ai_generated_fields?.[field] === true;
  }

  const analysisStatus = step2Data?.analysis_status ?? "pending";
  const isAnalyzing =
    !manualOverride && (analysisStatus === "pending" || analysisStatus === "running");

  return {
    form,
    onSubmit,
    isLoading,
    isSaving,
    isAnalyzing,
    fillManually: () => setManualOverride(true),
    uploadProgress,
    uploadError,
    currentLogoUrl: step2Data?.logo_url ?? null,
    workspaceId: status?.workspace_id ?? null,
    anchorImageUrl: step2Data?.anchor_image_url ?? null,
    anchorDescription: step2Data?.anchor_description ?? null,
    anchorStatus: (step2Data?.anchor_status ?? 'pending') as 'pending' | 'processing' | 'done' | 'failed',
    refetchAnchor: () => queryClient.invalidateQueries({ queryKey: ONBOARDING_QUERY_KEYS.step2 }),
    isAiGenerated,
  };
}
