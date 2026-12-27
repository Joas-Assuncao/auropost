import { useTranslation } from 'react-i18next';
import { cn } from '@/lib/utils';
import { Skeleton } from '@/component-registry';
import type { ContentMedium, ContentType } from '@services/content/types';

export type CoverSize = 'sm' | 'md' | 'lg';

interface ContentCoverProps {
  imageUrl?: string | null;
  contentType?: ContentType;
  medium?: ContentMedium;
  status?: string;
  title: string;
  excerpt?: string | null;
  size?: CoverSize;
  className?: string;
  /** 'cover' recorta a imagem para preencher o box (padrão, usado em thumbnails
   * de listas/cards). 'contain' preserva a imagem inteira sem cortar — usar em
   * telas de detalhe onde o usuário precisa ver o enquadramento real do post. */
  fit?: 'cover' | 'contain';
}

const FORMAT_GLYPH: Record<ContentType, string> = {
  single: 'image',
  carousel: 'collections',
  blog_article: 'article',
  email_campaign: 'mail',
  video_script: 'movie',
};

export function ContentCover({
  imageUrl,
  contentType,
  medium,
  status,
  title,
  excerpt,
  size = 'md',
  className,
  fit = 'cover',
}: ContentCoverProps) {
  const { t } = useTranslation('common');

  if (imageUrl) {
    return (
      <div className={cn('relative overflow-hidden', fit === 'contain' && 'bg-surface-container-highest', className)}>
        <img
          src={imageUrl}
          alt={title}
          className={cn('w-full h-full', fit === 'contain' ? 'object-contain' : 'object-cover')}
          loading="lazy"
        />
      </div>
    );
  }

  if (medium === 'textual' || medium === 'hybrid') {
    const glyph = contentType ? FORMAT_GLYPH[contentType] : 'description';
    const label = contentType ? t(`cover.format.${contentType}`) : null;

    return (
      <div
        className={cn(
          'relative overflow-hidden flex flex-col justify-between',
          'bg-linear-to-br from-primary/20 via-transparent to-secondary/10',
          'bg-surface-container-high ring-1 ring-inset ring-outline-variant/20',
          size === 'sm' ? 'items-center justify-center p-2' : size === 'lg' ? 'p-4' : 'p-3',
          className,
        )}
      >
        {size === 'sm' ? (
          <span className="material-symbols-outlined text-on-surface-variant text-base" aria-label={label ?? undefined}>
            {glyph}
          </span>
        ) : (
          <>
            <div className="flex items-center gap-1.5">
              <span className={cn('material-symbols-outlined text-on-surface-variant', size === 'lg' ? 'text-xl' : 'text-base')}>
                {glyph}
              </span>
              <span className="text-[0.625rem] font-bold uppercase tracking-widest text-on-surface-variant">
                {label}
              </span>
            </div>
            {excerpt && (
              <p
                className={cn(
                  'font-headline italic text-on-surface',
                  size === 'lg' ? 'text-sm line-clamp-3' : 'text-xs line-clamp-2',
                )}
              >
                {excerpt}
              </p>
            )}
          </>
        )}
      </div>
    );
  }

  if (status === 'generating') {
    return (
      <div className={cn('relative overflow-hidden', className)} role="status" aria-label={t('cover.generatingImage')}>
        <Skeleton shape="rect" className="w-full h-full" />
      </div>
    );
  }

  if (status === 'failed') {
    return (
      <div
        className={cn(
          'relative overflow-hidden flex flex-col items-center justify-center gap-1 bg-surface-container-high',
          className,
        )}
      >
        <span className="material-symbols-outlined text-on-surface-variant text-xl">broken_image</span>
        {size !== 'sm' && (
          <span className="text-[0.625rem] text-on-surface-variant text-center px-1">{t('cover.imageUnavailable')}</span>
        )}
      </div>
    );
  }

  return <div className={cn('relative overflow-hidden bg-surface-container-highest', className)} />;
}
