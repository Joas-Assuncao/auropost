import { useEffect, useState } from "react";

export const TRIAL_STARTED_EVENT = "trial-started";

export interface TrialStartedEventDetail {
  trial_end: string;
  post_quota: number;
}

export function useTrialStartedModalModel() {
  const [isOpen, setIsOpen] = useState(false);
  const [trialEnd, setTrialEnd] = useState<string | null>(null);

  useEffect(() => {
    const handleTrialStarted = (event: Event) => {
      const detail = (event as CustomEvent<TrialStartedEventDetail>).detail;
      setTrialEnd(detail.trial_end);
      setIsOpen(true);
    };
    window.addEventListener(TRIAL_STARTED_EVENT, handleTrialStarted);
    return () => window.removeEventListener(TRIAL_STARTED_EVENT, handleTrialStarted);
  }, []);

  const close = () => setIsOpen(false);

  return { isOpen, trialEnd, close };
}

export type TrialStartedModalModel = ReturnType<typeof useTrialStartedModalModel>;
