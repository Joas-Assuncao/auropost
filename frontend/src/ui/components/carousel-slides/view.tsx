import { useTranslation } from 'react-i18next';
import type { ContentImage } from '@services/content/types';

interface CarouselSlidesViewProps {
  images: ContentImage[];
}

export function CarouselSlidesView({ images }: CarouselSlidesViewProps) {
  const { t } = useTranslation('content');

  if (images.length === 0) {
    return (
      <p className="text-sm text-on-surface-variant text-center py-4">{t('images.none')}</p>
    );
  }

  const sortedImages = [...images].sort((a, b) => a.slide_index - b.slide_index);

  return (
    <div
      className="flex gap-3 overflow-x-auto snap-x snap-mandatory pb-2"
      style={{ scrollbarWidth: 'thin', scrollbarColor: '#334155 transparent' }}
    >
      {sortedImages.map((image, position) => (
        <div
          key={image.id}
          className="snap-start shrink-0 relative w-48 sm:w-56 rounded-xl overflow-hidden border-2 border-outline-variant"
        >
          <img
            src={image.image_url}
            alt={image.slide_text ?? ''}
            className="w-full h-auto object-contain bg-surface-container-highest"
            loading="lazy"
          />
          <div className="absolute top-2 left-2 h-6 w-6 rounded-full bg-background/80 border border-outline-variant flex items-center justify-center text-xs font-semibold text-on-surface">
            {position + 1}
          </div>
          {image.slide_text && (
            <div className="absolute bottom-0 left-0 right-0 bg-background/80 px-2 py-1.5 text-xs text-on-surface">
              {image.slide_text}
            </div>
          )}
        </div>
      ))}
    </div>
  );
}
