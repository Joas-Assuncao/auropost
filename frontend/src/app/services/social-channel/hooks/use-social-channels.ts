import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { getChannels, disconnectChannel, advanceStep4, getSocialConnectUrl } from "../index";

const CHANNEL_KEYS = {
  all: ["onboarding", "step4", "channels"] as const,
};

export function useSocialChannels() {
  return useQuery({
    queryKey: CHANNEL_KEYS.all,
    queryFn: getChannels,
    select: (data) => data.channels,
    staleTime: 30 * 1000,
  });
}

export function useDisconnectChannel() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (platform: string) => disconnectChannel(platform),
    onSuccess: () => qc.invalidateQueries({ queryKey: CHANNEL_KEYS.all }),
  });
}

export function useAdvanceStep4() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: advanceStep4,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["onboarding", "status"] });
    },
  });
}

export function useConnectChannel() {
  return useMutation({
    mutationFn: async (platform: string) => {
      const { authorization_url } = await getSocialConnectUrl(platform);
      window.location.href = authorization_url;
    },
  });
}
