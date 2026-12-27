import { useCallback, useState } from 'react';
import Cropper from 'react-easy-crop';
import { useTranslation } from 'react-i18next';
import { Button } from '@components/button';
import type { CropBox } from '@services/content/hooks/use-image-variant';

interface Area {
  x: number;
  y: number;
  width: number;
  height: number;
}

interface ImageCropModalProps {
  imageUrl: string;
  aspectRatio: number;
  onSave: (cropBox: CropBox) => void;
  onClose: () => void;
  isSaving: boolean;
}

export function ImageCropModal({
  imageUrl,
  aspectRatio,
  onSave,
  onClose,
  isSaving,
}: ImageCropModalProps) {
  const { t } = useTranslation('schedule');
  const [crop, setCrop] = useState({ x: 0, y: 0 });
  const [zoom, setZoom] = useState(1);
  const [croppedAreaPixels, setCroppedAreaPixels] = useState<Area | null>(null);

  const onCropComplete = useCallback((_: Area, areaPixels: Area) => {
    setCroppedAreaPixels(areaPixels);
  }, []);

  const handleSave = () => {
    if (!croppedAreaPixels) return;
    onSave({
      x: Math.round(croppedAreaPixels.x),
      y: Math.round(croppedAreaPixels.y),
      width: Math.round(croppedAreaPixels.width),
      height: Math.round(croppedAreaPixels.height),
    });
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/70"
      role="dialog"
      aria-modal="true"
      aria-label={t('create.cropModal.title')}
    >
      <div className="flex flex-col rounded-2xl border border-outline-variant bg-surface-container-low p-6 shadow-xl w-full max-w-lg mx-4">
        <h2 className="mb-4 text-lg font-headline text-on-surface">
          {t('create.cropModal.title')}
        </h2>

        <div className="relative h-80 w-full overflow-hidden rounded-xl bg-black">
          <Cropper
            image={imageUrl}
            crop={crop}
            zoom={zoom}
            aspect={aspectRatio}
            onCropChange={setCrop}
            onZoomChange={setZoom}
            onCropComplete={onCropComplete}
          />
        </div>

        <div className="mt-4 space-y-2">
          <label className="text-xs text-on-surface-variant">
            {t('create.cropModal.zoom')}
          </label>
          <input
            type="range"
            min={1}
            max={3}
            step={0.05}
            value={zoom}
            onChange={(e) => setZoom(Number(e.target.value))}
            className="w-full accent-primary"
          />
        </div>

        <div className="mt-6 flex gap-3 justify-end">
          <Button type="button" variant="outline" onClick={onClose} disabled={isSaving}>
            {t('create.cropModal.cancel')}
          </Button>
          <Button
            type="button"
            variant="primary"
            onClick={handleSave}
            isLoading={isSaving}
            disabled={isSaving || !croppedAreaPixels}
          >
            {t('create.cropModal.save')}
          </Button>
        </div>
      </div>
    </div>
  );
}
