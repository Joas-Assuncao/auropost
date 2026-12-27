import { useImageCarouselModel } from './model';
import { ImageCarouselView } from './view';
import type { ContentImage } from '@services/content/types';

interface ImageCarouselProps {
  images: ContentImage[];
  onSaveSelection: (selectedIds: string[]) => Promise<void>;
}

export function ImageCarousel({ images, onSaveSelection }: ImageCarouselProps) {
  const model = useImageCarouselModel(images, onSaveSelection);
  return <ImageCarouselView {...model} />;
}
