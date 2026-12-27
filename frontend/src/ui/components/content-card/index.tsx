import type { ReactNode } from 'react';
import { cn } from '@/lib/utils';
import { ContentCover, type CoverSize } from '@components/content-cover';
import type { ContentMedium, ContentType } from '@services/content/types';

export const CARD_SHELL_CLASS =
  'rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl overflow-hidden transition-colors';

interface ContentCardProps {
  imageUrl?: string | null;
  contentType?: ContentType;
  medium?: ContentMedium;
  mediaStatus?: string;
  title: string;
  excerpt?: string | null;
  coverClassName: string;
  coverSize?: CoverSize;
  status?: ReactNode;
  footer?: ReactNode;
  className?: string;
}

export function ContentCard({
  imageUrl,
  contentType,
  medium,
  mediaStatus,
  title,
  excerpt,
  coverClassName,
  coverSize = 'lg',
  status,
  footer,
  className,
}: ContentCardProps) {
  return (
    <div className={cn(CARD_SHELL_CLASS, className)}>
      <ContentCover
        imageUrl={imageUrl}
        contentType={contentType}
        medium={medium}
        status={mediaStatus}
        title={title}
        excerpt={excerpt}
        size={coverSize}
        className={coverClassName}
      />
      <div className="p-4 space-y-2">
        <div className="flex items-start justify-between gap-2">
          <h4 className="text-sm font-bold text-on-surface line-clamp-1">{title}</h4>
          {status}
        </div>
        {excerpt && <p className="text-xs text-on-surface-variant line-clamp-2">{excerpt}</p>}
        {footer}
      </div>
    </div>
  );
}
