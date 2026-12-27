import { useState } from "react";
import { useSearch } from "@tanstack/react-router";
import { useEffect } from "react";
import { useSocialChannels, useDisconnectChannel, useAdvanceStep4 } from "@services/social-channel/hooks/use-social-channels";
import { useOnboardingStatus } from "@services/onboarding/hooks/use-onboarding-status";
import { integrationsService } from "@services/integrations";
import type { SocialPlatform } from "@services/integrations/types";

export function useStep4Model(onNext: () => void) {
  const { data: channels = [], isLoading, refetch } = useSocialChannels();
  const { mutate: disconnect } = useDisconnectChannel();
  const { mutateAsync: advance, isPending: isAdvancing } = useAdvanceStep4();
  const { status } = useOnboardingStatus();

  const [isConnecting, setIsConnecting] = useState(false);
  const [oauthFeedback, setOauthFeedback] = useState<{
    type: "success" | "error";
    platform: string;
  } | null>(null);

  // Read OAuth return query params
  const search = useSearch({ strict: false }) as Record<string, string>;
  useEffect(() => {
    if (search.connected) {
      setOauthFeedback({ type: "success", platform: search.connected });
      refetch();
      if (window.opener) {
        window.opener.postMessage({ type: "social-channel-connected", platform: search.connected }, window.location.origin);
        window.close();
      }
    } else if (search.error) {
      setOauthFeedback({ type: "error", platform: search.error });
      if (window.opener) {
        window.opener.postMessage({ type: "social-channel-error", platform: search.error }, window.location.origin);
      }
    }
  }, [search.connected, search.error, refetch]);

  // If the OAuth tab notifies us before closing, or the user simply switches
  // back to this tab after connecting elsewhere, refresh the channel list.
  useEffect(() => {
    function handleMessage(event: MessageEvent) {
      if (event.origin !== window.location.origin) return;
      if (event.data?.type === "social-channel-connected" || event.data?.type === "social-channel-error") {
        refetch();
      }
    }
    function handleVisibility() {
      if (document.visibilityState === "visible") refetch();
    }
    window.addEventListener("message", handleMessage);
    document.addEventListener("visibilitychange", handleVisibility);
    return () => {
      window.removeEventListener("message", handleMessage);
      document.removeEventListener("visibilitychange", handleVisibility);
    };
  }, [refetch]);

  async function connectChannel(platform: string) {
    if (!status?.workspace_id) return;
    setIsConnecting(true);
    try {
      const url = await integrationsService.fetchConnectUrl(
        status.workspace_id,
        platform as SocialPlatform,
        "/onboarding?step=4",
      );
      window.open(url, "_blank");
    } finally {
      setIsConnecting(false);
    }
  }

  function disconnectChannel(platform: string) {
    disconnect(platform);
  }

  async function skipChannels() {
    await advance();
    onNext();
  }

  return {
    channels,
    isLoading,
    isConnecting,
    isAdvancing,
    oauthFeedback,
    connectChannel,
    disconnectChannel,
    skipChannels,
  };
}
