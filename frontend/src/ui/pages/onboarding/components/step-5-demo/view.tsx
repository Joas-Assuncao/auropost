import { useTranslation } from "react-i18next";
import { Button } from "@components/button";
import type { useStep5Model } from "./model";
import type { IDemoContentItem } from "@services/onboarding/step-5";

type Step5DemoViewProps = ReturnType<typeof useStep5Model>;

const CONTENT_TYPE_LABEL_KEY: Record<string, string> = {
  feed: "step5.feed",
  story: "step5.story",
  copy: "step5.copy",
};

function DemoCard({
  piece,
  onApprove,
  onRegenerate,
}: {
  piece: IDemoContentItem;
  onApprove: (id: string) => void;
  onRegenerate: (id: string) => void;
}) {
  const { t } = useTranslation("onboarding");
  const labelKey = CONTENT_TYPE_LABEL_KEY[piece.content_type] ?? "step5.feed";
  const isApproved = piece.status === "approved";

  return (
    <div className="rounded-lg border border-border bg-card p-4 space-y-3">
      <div className="flex items-center justify-between">
        <span className="text-xs font-medium text-muted-foreground uppercase tracking-wide">
          {t(labelKey as never)}
        </span>
        {isApproved && (
          <span className="text-xs text-primary font-medium">{t("step5.approved")}</span>
        )}
      </div>

      <p className="text-sm text-foreground leading-relaxed">{piece.body || "…"}</p>

      <div className="flex gap-2">
        <Button
          type="button"
          size="sm"
          onClick={() => onApprove(piece.id)}
          disabled={isApproved}
          ignoreGlobalBusy
          className="flex-1"
        >
          {t("step5.approve")}
        </Button>
        <button
          type="button"
          onClick={() => onRegenerate(piece.id)}
          className="px-3 py-1.5 text-xs rounded-md border border-border text-muted-foreground hover:text-foreground hover:border-primary/50 transition-colors cursor-pointer"
        >
          {t("step5.regenerate")}
        </button>
      </div>
    </div>
  );
}

function BrandVoiceScore({ score }: { score: number }) {
  const { t } = useTranslation("onboarding");
  const pct = Math.min(score, 100);

  return (
    <div className="rounded-lg border border-border bg-card p-4 space-y-2">
      <div className="flex items-center justify-between">
        <span className="text-sm font-medium text-foreground">{t("step5.brandVoiceScore")}</span>
        <span className="text-2xl font-bold text-primary">{pct}%</span>
      </div>
      <div className="h-2 bg-muted rounded-full overflow-hidden">
        <div
          className="h-full bg-primary transition-all duration-700"
          style={{ width: `${pct}%` }}
        />
      </div>
      <p className="text-xs text-muted-foreground">{t("step5.brandVoiceScoreNote")}</p>
    </div>
  );
}

const GENERATION_STEP_ICONS = ["🔍", "✍️", "🎨", "✨"];

function GenerationLoadingScreen({ currentLoadingMessage }: { currentLoadingMessage: string }) {
  const { t } = useTranslation("onboarding");
  const messages: string[] = t("step5.loadingMessages", { returnObjects: true }) as string[];
  const activeIndex = messages.indexOf(currentLoadingMessage);
  const active = activeIndex >= 0 ? activeIndex : 0;

  return (
    <div className="flex flex-col items-center py-10 space-y-8 text-center">
      {/* Animated icon */}
      <div className="relative flex items-center justify-center">
        <div className="absolute w-20 h-20 rounded-full bg-primary/10 animate-ping" />
        <div className="relative w-16 h-16 rounded-full bg-primary/20 border border-primary/30 flex items-center justify-center text-3xl">
          {GENERATION_STEP_ICONS[active]}
        </div>
      </div>

      {/* Message */}
      <div className="space-y-1">
        <p className="text-base font-semibold text-foreground transition-all">
          {currentLoadingMessage}
        </p>
        <p className="text-xs text-muted-foreground">
          {t("step5.loadingSubtitle")}
        </p>
      </div>

      {/* Step indicators */}
      <div className="flex items-center gap-2">
        {GENERATION_STEP_ICONS.map((icon, i) => (
          <div key={i} className="flex items-center gap-2">
            <div
              className={[
                "flex items-center justify-center w-8 h-8 rounded-full border text-sm transition-all duration-500",
                i < active
                  ? "bg-primary/20 border-primary text-primary"
                  : i === active
                  ? "bg-primary border-primary text-primary-foreground scale-110"
                  : "bg-transparent border-white/10 text-muted-foreground",
              ].join(" ")}
            >
              {i < active ? "✓" : icon}
            </div>
            {i < GENERATION_STEP_ICONS.length - 1 && (
              <div
                className={[
                  "w-8 h-px transition-all duration-700",
                  i < active ? "bg-primary/60" : "bg-white/10",
                ].join(" ")}
              />
            )}
          </div>
        ))}
      </div>

      {/* Animated bar */}
      <div className="w-48 h-1 bg-white/5 rounded-full overflow-hidden">
        <div
          className="h-full bg-primary/70 rounded-full transition-all duration-700"
          style={{ width: `${((active + 1) / GENERATION_STEP_ICONS.length) * 100}%` }}
        />
      </div>
    </div>
  );
}

function GenerationErrorScreen({ onRetry }: { onRetry: () => void }) {
  const { t } = useTranslation("onboarding");
  return (
    <div className="flex flex-col items-center py-10 space-y-6 text-center">
      <div className="w-16 h-16 rounded-full bg-destructive/10 border border-destructive/30 flex items-center justify-center text-3xl">
        ⚠️
      </div>
      <div className="space-y-1">
        <p className="text-base font-semibold text-foreground">{t("step5.generateError")}</p>
      </div>
      <Button type="button" onClick={onRetry} ignoreGlobalBusy>
        {t("step5.retry")}
      </Button>
    </div>
  );
}

export function Step5DemoView({
  isGenerating,
  isTriggering,
  isLoadingPieces,
  isCompleting,
  generationError,
  pieces,
  brandVoiceScore,
  currentLoadingMessage,
  approvePiece,
  regeneratePiece,
  retryGeneration,
  handleComplete,
}: Step5DemoViewProps) {
  const { t } = useTranslation("onboarding");

  if (generationError) {
    return <GenerationErrorScreen onRetry={retryGeneration} />;
  }

  if (isGenerating || isTriggering || isLoadingPieces) {
    return <GenerationLoadingScreen currentLoadingMessage={currentLoadingMessage} />;
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-foreground">{t("step5.title")}</h2>
      </div>

      <BrandVoiceScore score={brandVoiceScore} />

      <div className="space-y-3">
        {pieces.map((piece) => (
          <DemoCard
            key={piece.id}
            piece={piece}
            onApprove={approvePiece}
            onRegenerate={regeneratePiece}
          />
        ))}
      </div>

      <Button
        type="button"
        size="lg"
        onClick={handleComplete}
        disabled={isCompleting}
        ignoreGlobalBusy
        className="w-full"
      >
        {t("step5.goToDashboard")}
      </Button>
    </div>
  );
}
