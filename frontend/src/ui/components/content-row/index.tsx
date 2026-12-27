import type { ReactNode } from 'react';
import { cn } from '@/lib/utils';
import { ContentCover, type CoverSize } from '@components/content-cover';
import { CARD_SHELL_CLASS } from '@components/content-card';
import type { ContentMedium, ContentType } from '@services/content/types';

interface ContentRowProps {
  imageUrl?: string | null;
  contentType?: ContentType;
  medium?: ContentMedium;
  mediaStatus?: string;
  title: string;
  excerpt?: string | null;
  coverClassName: string;
  coverSize?: CoverSize;
  subtitle?: ReactNode;
  status?: ReactNode;
  className?: string;
}

export function ContentRow({
  imageUrl,
  contentType,
  medium,
  mediaStatus,
  title,
  excerpt,
  coverClassName,
  coverSize = 'md',
  subtitle,
  status,
  className,
}: ContentRowProps) {
  return (
    <div className={cn(CARD_SHELL_CLASS, 'flex items-center gap-4 p-4', className)}>
      <ContentCover
        imageUrl={imageUrl}
        contentType={contentType}
        medium={medium}
        status={mediaStatus}
        title={title}
        excerpt={excerpt}
        size={coverSize}
        className={cn('shrink-0', coverClassName)}
      />
      <div className="flex-1 min-w-0">
        <p className="text-sm font-bold text-on-surface line-clamp-1">{title}</p>
        {subtitle}
      </div>
      {status}
    </div>
  );
}
