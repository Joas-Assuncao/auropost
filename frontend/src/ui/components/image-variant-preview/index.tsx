import { useTranslation } from 'react-i18next';
import type { ImageVariant } from '@services/content/hooks/use-image-variant';

interface ImageVariantPreviewProps {
  platform: string;
  imageUrl: string;
  variant: ImageVariant | null;
  isLoading: boolean;
  onAdjustCrop: () => void;
}

const PLATFORM_ASPECT: Record<string, string> = {
  instagram: '4/5',
  linkedin: '1/1',
  twitter: '1/1',
  facebook: '1/1',
  tiktok: '9/16',
};

const METHOD_BADGE_CLASS: Record<string, string> = {
  smartcrop: 'bg-blue-900/60 text-blue-300',
  outpaint: 'bg-purple-900/60 text-purple-300',
  manual: 'bg-green-900/60 text-green-300',
};

export function ImageVariantPreview({
  platform,
  imageUrl,
  variant,
  isLoading,
  onAdjustCrop,
}: ImageVariantPreviewProps) {
  const { t } = useTranslation('schedule');

  const displayUrl = variant?.image_url ?? imageUrl;
  const aspectRatio = PLATFORM_ASPECT[platform] ?? '1/1';
  const needsAdaptation = platform === 'instagram';

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <span className="text-sm font-medium text-on-surface">
          {t('create.imagePreview.title')}
        </span>
        {variant && needsAdaptation && (
          <span
            className={`text-xs px-2 py-0.5 rounded-full font-medium ${METHOD_BADGE_CLASS[variant.method] ?? 'bg-surface-variant text-on-surface-variant'}`}
            title={variant.model ?? undefined}
          >
            {t(`create.imagePreview.method.${variant.method}`)}
            {variant.model ? ` · ${variant.model}` : ''}
          </span>
        )}
      </div>

      <div
        className="relative overflow-hidden rounded-xl border border-outline-variant bg-surface-container-low"
        style={{ aspectRatio, maxWidth: '280px' }}
      >
        {isLoading ? (
          <div className="absolute inset-0 flex items-center justify-center bg-surface-container-low">
            <div className="h-6 w-6 animate-spin rounded-full border-2 border-primary border-t-transparent" />
          </div>
        ) : (
          <img
            src={displayUrl}
            alt={t('create.imagePreview.alt')}
            className="h-full w-full object-cover"
          />
        )}
      </div>

      {needsAdaptation && !isLoading && (
        <button
          type="button"
          onClick={onAdjustCrop}
          className="text-xs text-primary underline-offset-2 hover:underline"
        >
          {t('create.imagePreview.adjustCrop')}
        </button>
      )}
    </div>
  );
}
