import { useEffect, useRef, useState } from "react";
import { useTranslation } from "react-i18next";
import { useNavigate } from "@tanstack/react-router";
import {
  useGenerationStatusQuery,
  useStep5ContentQuery,
  useApproveContent,
  useRegenerateContent,
  triggerGeneration,
  completeOnboarding,
} from "@services/onboarding/step-5";
import { useQueryClient } from "@tanstack/react-query";
import { ONBOARDING_QUERY_KEYS } from "@services/onboarding/hooks/query-keys";
import { TRIAL_STARTED_EVENT } from "@components/trial-started-modal/model";

export function useStep5Model(_onNext: () => void) {
  const { t } = useTranslation("onboarding");
  const qc = useQueryClient();
  const navigate = useNavigate();

  const { data: statusData } = useGenerationStatusQuery();
  const { data: pieces = [] } = useStep5ContentQuery();
  const { mutate: approve } = useApproveContent();
  const { mutate: regenerate } = useRegenerateContent();

  const [isTriggering, setIsTriggering] = useState(false);
  const [isCompleting, setIsCompleting] = useState(false);
  const [loadingMessageIndex, setLoadingMessageIndex] = useState(0);
  const [generationError, setGenerationError] = useState(false);
  const generationTriggeredRef = useRef(false);
  const timeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  const isGenerating =
    statusData?.generation_status === "running" ||
    statusData?.generation_status === "pending";
  const isReady = statusData?.pieces_ready ?? false;
  const isLoadingPieces = isReady && pieces.length === 0;

  function _doTrigger() {
    setIsTriggering(true);
    triggerGeneration()
      .then(() => {
        qc.invalidateQueries({ queryKey: ONBOARDING_QUERY_KEYS.step5Status });
      })
      .catch(() => {
        setGenerationError(true);
      })
      .finally(() => setIsTriggering(false));
  }

  // Trigger generation on mount if not yet started.
  // useRef guard prevents double-invocation in React StrictMode.
  useEffect(() => {
    if (generationTriggeredRef.current) return;
    if (!statusData || statusData.generation_status === "pending") {
      generationTriggeredRef.current = true;
      _doTrigger();
    }
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  // When generation finishes, force-refresh the content pieces.
  useEffect(() => {
    if (isReady) {
      qc.invalidateQueries({ queryKey: ONBOARDING_QUERY_KEYS.step5Content });
    }
  }, [isReady]); // eslint-disable-line react-hooks/exhaustive-deps

  // Start a 90s safety timeout while loading; clear it when done or on retry.
  useEffect(() => {
    if (isGenerating || isTriggering) {
      if (!timeoutRef.current) {
        timeoutRef.current = setTimeout(() => {
          setGenerationError(true);
          timeoutRef.current = null;
        }, 90_000);
      }
    } else {
      if (timeoutRef.current) {
        clearTimeout(timeoutRef.current);
        timeoutRef.current = null;
      }
    }
    return () => {
      if (timeoutRef.current) {
        clearTimeout(timeoutRef.current);
        timeoutRef.current = null;
      }
    };
  }, [isGenerating, isTriggering]);

  // Cycle loading messages
  const loadingMessages: string[] = t("step5.loadingMessages", { returnObjects: true }) as string[];
  useEffect(() => {
    if (!isGenerating) return;
    const interval = setInterval(() => {
      setLoadingMessageIndex((i) => (i + 1) % loadingMessages.length);
    }, 2500);
    return () => clearInterval(interval);
  }, [isGenerating, loadingMessages.length]);

  function retryGeneration() {
    if (timeoutRef.current) {
      clearTimeout(timeoutRef.current);
      timeoutRef.current = null;
    }
    setGenerationError(false);
    generationTriggeredRef.current = false;
    _doTrigger();
    generationTriggeredRef.current = true;
  }

  function approvePiece(id: string) {
    approve(id);
  }

  function regeneratePiece(id: string) {
    regenerate(id);
  }

  async function handleComplete() {
    setIsCompleting(true);
    try {
      const result = await completeOnboarding();
      qc.invalidateQueries({ queryKey: ONBOARDING_QUERY_KEYS.status });
      await navigate({ to: "/dashboard" });
      if (result.trial) {
        window.dispatchEvent(new CustomEvent(TRIAL_STARTED_EVENT, { detail: result.trial }));
      }
    } finally {
      setIsCompleting(false);
    }
  }

  return {
    isGenerating,
    isTriggering,
    isLoadingPieces,
    isReady,
    isCompleting,
    generationError,
    pieces,
    brandVoiceScore: statusData?.brand_voice_score ?? 0,
    currentLoadingMessage: loadingMessages[loadingMessageIndex] ?? loadingMessages[0],
    approvePiece,
    regeneratePiece,
    retryGeneration,
    handleComplete,
  };
}
