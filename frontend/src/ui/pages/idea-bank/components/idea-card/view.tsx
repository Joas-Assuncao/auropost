import { useTranslation } from 'react-i18next';
import { Badge } from '@components/badge';
import { Button } from '@components/button';
import type { IIdea, IdeaStatus } from '@app/entities/idea.entity';

interface IdeaCardViewProps {
  idea: IIdea;
  onStatusChange: (status: IdeaStatus) => void;
  onEdit: () => void;
  onDelete: () => void;
}

function getStatusBadgeVariant(status: IdeaStatus) {
  switch (status) {
    case 'approved':
      return 'success' as const;
    case 'rejected':
      return 'destructive' as const;
    case 'archived':
      return 'outline' as const;
    case 'in_calendar':
      return 'secondary' as const;
    default:
      return 'info' as const;
  }
}

function getPriorityBadgeVariant(priority: IIdea['priority']) {
  switch (priority) {
    case 'urgent':
      return 'destructive' as const;
    case 'high':
      return 'warning' as const;
    case 'medium':
      return 'default' as const;
    default:
      return 'outline' as const;
  }
}

export function IdeaCardView({ idea, onStatusChange, onEdit, onDelete }: IdeaCardViewProps) {
  const { t, i18n } = useTranslation('idea-bank');

  const formattedDate = new Date(idea.createdAt).toLocaleDateString(i18n.language, {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  });

  return (
    <div className="rounded-xl bg-surface-container backdrop-blur-xl p-5 flex flex-col gap-4 border border-outline-variant/10">
      {/* Header */}
      <div className="flex items-start justify-between gap-2">
        <h3 className="text-sm font-semibold text-on-surface leading-snug flex-1 min-w-0 truncate">
          {idea.title}
        </h3>
        <div className="flex items-center gap-1.5 shrink-0">
          <Badge variant={getStatusBadgeVariant(idea.status)} size="sm">
            {t(`status.${idea.status}`)}
          </Badge>
        </div>
      </div>

      {/* Priority + channels */}
      <div className="flex flex-wrap gap-1.5">
        <Badge variant={getPriorityBadgeVariant(idea.priority)} size="sm">
          {t(`priority.${idea.priority}`)}
        </Badge>
        {idea.channelSuggestions.map((channel) => (
          <Badge key={channel} variant="secondary" size="sm">
            {t(`channel.${channel}`)}
          </Badge>
        ))}
        {idea.channelSuggestions.length === 0 && (
          <span className="text-xs text-on-surface-variant">{t('card.noChannels')}</span>
        )}
      </div>

      {/* Description */}
      <p className="text-xs text-on-surface-variant line-clamp-3 leading-relaxed">
        {idea.description || t('card.noDescription')}
      </p>

      {/* Date */}
      <p className="text-[0.625rem] text-on-surface-variant font-medium">{formattedDate}</p>

      {/* Actions */}
      <div className="flex flex-wrap gap-2 pt-1 border-t border-outline-variant/10">
        {idea.status === 'suggested' && (
          <>
            <Button
              size="sm"
              variant="ghost"
              onClick={() => onStatusChange('approved')}
              ignoreGlobalBusy
            >
              {t('actions.approve')}
            </Button>
            <Button
              size="sm"
              variant="ghost"
              onClick={() => onStatusChange('rejected')}
              ignoreGlobalBusy
            >
              {t('actions.reject')}
            </Button>
            <Button size="sm" variant="ghost" onClick={onEdit} ignoreGlobalBusy>
              {t('actions.edit')}
            </Button>
          </>
        )}

        {idea.status === 'approved' && (
          <Button
            size="sm"
            variant="ghost"
            onClick={() => onStatusChange('archived')}
            ignoreGlobalBusy
          >
            {t('actions.archive')}
          </Button>
        )}

        {idea.status === 'rejected' && (
          <Button
            size="sm"
            variant="ghost"
            onClick={() => onStatusChange('suggested')}
            ignoreGlobalBusy
          >
            {t('actions.restore')}
          </Button>
        )}

        <Button
          size="sm"
          variant="destructive"
          onClick={onDelete}
          ignoreGlobalBusy
          className="ml-auto"
        >
          {t('actions.delete')}
        </Button>
      </div>
    </div>
  );
}
