import { CarouselSlidesView } from './view';
import type { ContentImage } from '@services/content/types';

interface CarouselSlidesProps {
  images: ContentImage[];
}

export function CarouselSlides({ images }: CarouselSlidesProps) {
  return <CarouselSlidesView images={images} />;
}
