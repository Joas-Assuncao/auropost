import { useState } from "react";
import { useTranslation } from "react-i18next";
import { cn } from "@lib/cn";
import { buttonVariants } from "@/component-registry";
import { ColorPicker } from "@components/color-picker";
import { AnchorImageUpload } from "@components/anchor-image-upload";
import { MultiSelectChips } from "@components/multi-select-chips";
import { VISUAL_STYLE_VALUES } from "../../constants/visual-styles";
import type { useStep2VisualModel } from "./model";

function parseVisualStyle(value: string | null | undefined): string[] {
  return value ? value.split(",").map((v) => v.trim()).filter(Boolean) : [];
}

const MAX_COLORS = 3;

function ColorPaletteInput({
  value,
  onChange,
}: {
  value: string[] | null | undefined;
  onChange: (colors: string[]) => void;
}) {
  const { t } = useTranslation("onboarding");
  const colors = value ?? [];
  const [autoOpenIndex, setAutoOpenIndex] = useState<number | null>(null);

  function handleColorChange(index: number, hex: string) {
    const next = [...colors];
    next[index] = hex;
    onChange(next);
  }

  function addColor() {
    if (colors.length >= MAX_COLORS) return;
    const newIndex = colors.length;
    onChange([...colors, "#ffffff"]);
    setAutoOpenIndex(newIndex);
  }

  function removeColor(index: number) {
    setAutoOpenIndex(null);
    onChange(colors.filter((_, i) => i !== index));
  }

  return (
    <div className="flex flex-wrap items-end gap-4">
      {colors.map((hex, i) => (
        <div key={i} className="relative group flex flex-col items-center gap-1">
          <ColorPicker
            value={hex}
            onChange={(h) => handleColorChange(i, h)}
            autoOpen={autoOpenIndex === i}
            onOpenChange={(open) => { if (!open && autoOpenIndex === i) setAutoOpenIndex(null); }}
          />
          <span className="text-[10px] text-muted-foreground font-mono">
            {hex.toUpperCase()}
          </span>
          <button
            type="button"
            onClick={() => removeColor(i)}
            className="absolute -top-1 -right-1 hidden group-hover:flex items-center justify-center w-4 h-4 rounded-full bg-destructive text-white text-[10px] leading-none shadow"
          >
            ×
          </button>
        </div>
      ))}

      {colors.length < MAX_COLORS && (
        <button
          type="button"
          onClick={addColor}
          className="w-9 h-9 rounded-full border-2 border-dashed border-white/20 flex items-center justify-center text-muted-foreground hover:border-primary hover:text-primary transition-colors text-lg leading-none mb-5"
          title={t("step2Visual.colorPaletteAdd")}
        >
          +
        </button>
      )}
    </div>
  );
}

function AiBadge() {
  const { t } = useTranslation("onboarding");
  return (
    <span className="text-xs rounded-full bg-primary/10 text-primary px-2 py-0.5">
      {t("step2.aiBadge")}
    </span>
  );
}

type Step2VisualViewProps = ReturnType<typeof useStep2VisualModel>;

export function Step2VisualView({
  form,
  onSubmit,
  isLoading,
  isSaving,
  isAnalyzing,
  fillManually,
  uploadProgress,
  uploadError,
  currentLogoUrl,
  workspaceId,
  anchorImageUrl,
  anchorDescription,
  anchorStatus,
  refetchAnchor,
  isAiGenerated,
}: Step2VisualViewProps) {
  const { t } = useTranslation("onboarding");
  const { watch, setValue, formState: { errors } } = form;

  const visualStyleOptions = VISUAL_STYLE_VALUES.map((value) => ({
    value,
    label: t(`step2Visual.visualStyleOptions.${value}`),
  }));

  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-16">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary" />
      </div>
    );
  }

  if (isAnalyzing) {
    return (
      <div className="flex flex-col items-center justify-center gap-4 py-16 text-center">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary" />
        <div className="space-y-1">
          <p className="text-sm font-medium text-foreground">{t("step2Visual.analyzingTitle")}</p>
          <p className="text-xs text-muted-foreground max-w-xs">{t("step2Visual.analyzingDescription")}</p>
        </div>
        <button
          type="button"
          onClick={fillManually}
          className="text-xs text-muted-foreground hover:text-foreground underline transition-colors cursor-pointer"
        >
          {t("step2Visual.fillManually")}
        </button>
      </div>
    );
  }

  return (
    <form onSubmit={onSubmit} className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-foreground">{t("step2Visual.title")}</h2>
        <p className="text-sm text-muted-foreground mt-1">{t("step2Visual.subtitle")}</p>
      </div>

      {/* Logo upload */}
      <div className="space-y-2">
        <div className="flex items-center gap-2">
          <label className="text-sm font-medium text-foreground">{t("step2Visual.logo")}</label>
          {isAiGenerated("logo_url") && <AiBadge />}
        </div>
        <p className="text-xs text-muted-foreground">{t("step2Visual.logoHint")}</p>

        {currentLogoUrl && (
          <div className="flex items-center gap-3 mb-2">
            <img
              src={currentLogoUrl}
              alt="Logo atual"
              className="w-14 h-14 rounded-full object-cover border border-outline-variant/20"
            />
            <span className="text-xs text-on-surface-variant">Logo atual — envie um novo para substituir</span>
          </div>
        )}

        <input
          type="file"
          accept="image/png,image/jpeg,image/svg+xml"
          onChange={(e) => form.setValue("logo", e.target.files?.[0] ?? null)}
          className="w-full text-sm text-muted-foreground file:mr-3 file:rounded-lg file:border-0 file:bg-primary/10 file:px-3 file:py-2 file:text-sm file:font-medium file:text-primary cursor-pointer"
        />
        {errors.logo && (
          <p className="text-xs text-destructive">{errors.logo.message as string}</p>
        )}
        {uploadProgress !== null && uploadProgress < 100 && (
          <div className="h-1.5 bg-surface-container-highest rounded-full overflow-hidden">
            <div
              className="h-full bg-primary transition-all"
              style={{ width: `${uploadProgress}%` }}
            />
          </div>
        )}
        {uploadProgress === 0 && (
          <p className="text-xs text-muted-foreground">{t("step2Visual.logoUploading")}</p>
        )}
        {uploadError && <p className="text-xs text-destructive">{uploadError}</p>}
      </div>

      {/* Anchor Image */}
      {workspaceId && (
        <div className="space-y-2">
          <AnchorImageUpload
            workspaceId={workspaceId}
            currentImageUrl={anchorImageUrl ?? null}
            currentDescription={anchorDescription ?? null}
            anchorStatus={anchorStatus ?? 'pending'}
            onStatusChange={refetchAnchor}
            disabled={isSaving}
          />
        </div>
      )}

      {/* Color Palette */}
      <div className="space-y-2">
        <div className="flex items-center gap-2">
          <label className="text-sm font-medium text-foreground">{t("step2Visual.colorPalette")}</label>
          {isAiGenerated("color_palette") && <AiBadge />}
        </div>
        <ColorPaletteInput
          value={watch("color_palette")}
          onChange={(colors) => setValue("color_palette", colors)}
        />
        {errors.color_palette && (
          <p className="text-xs text-destructive">{errors.color_palette.message}</p>
        )}
      </div>

      {/* Visual Style */}
      <div className="space-y-1">
        <label className="text-sm font-medium text-foreground">{t("step2Visual.visualStyle")}</label>
        <MultiSelectChips
          options={visualStyleOptions}
          value={parseVisualStyle(watch("visual_style"))}
          onChange={(values) => setValue("visual_style", values.join(", "))}
          customPlaceholder={t("step2Visual.visualStylePlaceholder")}
        />
      </div>

      <button
        type="submit"
        disabled={isSaving}
        className={cn(buttonVariants({ variant: "primary", size: "md" }), "w-full")}
      >
        {t("navigation.next")}
      </button>
    </form>
  );
}
