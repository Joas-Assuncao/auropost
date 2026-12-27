import { useTranslation } from "react-i18next";
import { Button } from "@components/button";
import { ComingSoonBadge } from "@components/coming-soon-badge";
import type { useStep4Model } from "./model";
import type { ISocialChannelStatus } from "@services/social-channel/index";

type Step4ChannelsViewProps = ReturnType<typeof useStep4Model>;

const PLATFORM_LABELS: Record<string, string> = {
  instagram: "Instagram",
  facebook: "Facebook",
  linkedin: "LinkedIn",
  x: "X (Twitter)",
  tiktok: "TikTok",
};

const COMING_SOON_PLATFORMS = new Set(["facebook", "tiktok", "x"]);

function ChannelCard({
  channel,
  onConnect,
  onDisconnect,
  isConnecting,
}: {
  channel: ISocialChannelStatus;
  onConnect: (platform: string) => void;
  onDisconnect: (platform: string) => void;
  isConnecting: boolean;
}) {
  const { t } = useTranslation("onboarding");
  const label = PLATFORM_LABELS[channel.platform] ?? channel.platform;
  const isComingSoon = COMING_SOON_PLATFORMS.has(channel.platform);

  return (
    <div className={`flex items-center justify-between rounded-lg border p-4 ${isComingSoon ? "border-border/50 bg-card/50 opacity-60" : "border-border bg-card"}`}>
      <div>
        <p className="font-medium text-foreground">{label}</p>
        {channel.connected && channel.username && (
          <p className="text-xs text-muted-foreground">@{channel.username}</p>
        )}
      </div>
      <div className="flex gap-2 items-center">
        {isComingSoon ? (
          <ComingSoonBadge />
        ) : channel.connected ? (
          <>
            <button
              type="button"
              onClick={() => onConnect(channel.platform)}
              disabled={isConnecting}
              className="text-xs text-muted-foreground hover:text-foreground transition-colors cursor-pointer disabled:opacity-50"
            >
              {t("step4.reconnect")}
            </button>
            <button
              type="button"
              onClick={() => onDisconnect(channel.platform)}
              className="text-xs text-destructive hover:text-destructive/80 transition-colors cursor-pointer"
            >
              {t("step4.disconnect")}
            </button>
            <span className="text-xs text-primary font-medium">{t("step4.connected")}</span>
          </>
        ) : (
          <Button
            type="button"
            size="sm"
            onClick={() => onConnect(channel.platform)}
            disabled={isConnecting}
            ignoreGlobalBusy
          >
            {t("step4.connect")}
          </Button>
        )}
      </div>
    </div>
  );
}

export function Step4ChannelsView({
  channels,
  isLoading,
  isConnecting,
  isAdvancing,
  oauthFeedback,
  connectChannel,
  disconnectChannel,
  skipChannels,
}: Step4ChannelsViewProps) {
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
        <h2 className="text-2xl font-bold text-foreground">{t("step4.title")}</h2>
        <p className="text-sm text-muted-foreground mt-1">{t("step4.description")}</p>
      </div>

      {oauthFeedback?.type === "error" && (
        <div className="rounded-lg bg-destructive/10 border border-destructive/20 p-3">
          <p className="text-sm text-destructive">{t("step4.connectError")}</p>
        </div>
      )}

      <div className="space-y-3">
        {channels.map((channel) => (
          <ChannelCard
            key={channel.platform}
            channel={channel}
            onConnect={connectChannel}
            onDisconnect={disconnectChannel}
            isConnecting={isConnecting}
          />
        ))}
      </div>

      <div className="space-y-3">
        <Button
          type="button"
          size="lg"
          onClick={skipChannels}
          disabled={isAdvancing}
          ignoreGlobalBusy
          className="w-full"
        >
          {t("navigation.next")}
        </Button>
        <p className="text-xs text-center text-muted-foreground">{t("step4.skipWarning")}</p>
      </div>
    </div>
  );
}
