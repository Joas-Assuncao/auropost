import { useTranslation } from 'react-i18next';
import { useNavigate } from '@tanstack/react-router';
import { Modal } from '@components/modal';
import { Input } from '@components/input';
import { Select } from '@components/select';
import { Badge } from '@components/badge';
import { Button } from '@components/button';
import { Spinner } from '@components/spinner';
import type { IIdea } from '@app/entities/idea.entity';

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

interface IdeaBankSelectorViewProps {
  open: boolean;
  onClose: () => void;
  ideas: IIdea[];
  isLoading: boolean;
  searchText: string;
  onSearchChange: (text: string) => void;
  channelFilter: string;
  onChannelFilterChange: (channel: string) => void;
  onSelect: (idea: IIdea) => void;
}

export function IdeaBankSelectorView({
  open,
  onClose,
  ideas,
  isLoading,
  searchText,
  onSearchChange,
  channelFilter,
  onChannelFilterChange,
  onSelect,
}: IdeaBankSelectorViewProps) {
  const { t } = useTranslation('idea-bank');
  const navigate = useNavigate();

  const channelOptions = [
    { value: '', label: t('filters.all') },
    { value: 'instagram', label: t('channel.instagram') },
    { value: 'facebook', label: t('channel.facebook') },
    { value: 'linkedin', label: t('channel.linkedin') },
    { value: 'twitter', label: t('channel.twitter') },
    { value: 'tiktok', label: t('channel.tiktok') },
  ];

  return (
    <Modal
      open={open}
      onClose={onClose}
      title={t('selector.title')}
    >
      <div className="flex flex-col gap-4">
        <p className="text-sm text-on-surface-variant">{t('selector.subtitle')}</p>

        {/* Filters */}
        <div className="flex flex-col sm:flex-row gap-3">
          <div className="flex-1">
            <Input
              id="selector-search"
              type="text"
              placeholder={t('selector.searchPlaceholder')}
              value={searchText}
              onChange={(e) => onSearchChange(e.target.value)}
            />
          </div>
          <div className="sm:w-48">
            <Select
              value={channelFilter}
              onChange={(e) => onChannelFilterChange(e.target.value)}
              options={channelOptions}
            />
          </div>
        </div>

        {/* Content */}
        {isLoading ? (
          <div className="flex items-center justify-center py-16">
            <Spinner size="lg" color="primary" />
          </div>
        ) : ideas.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-16 text-center gap-3">
            <span
              className="material-symbols-outlined text-5xl text-on-surface-variant"
              aria-hidden="true"
            >
              lightbulb
            </span>
            <p className="text-sm text-on-surface-variant">{t('selector.empty')}</p>
            <p className="text-xs text-on-surface-variant">{t('selector.emptyHint')}</p>
            <Button
              variant="outline"
              size="sm"
              ignoreGlobalBusy
              onClick={() => {
                onClose();
                navigate({ to: '/idea-bank' });
              }}
            >
              {t('selector.emptyAction')}
            </Button>
          </div>
        ) : (
          <div className="flex flex-col gap-3 max-h-[28rem] overflow-y-auto pr-1">
            {ideas.map((idea) => (
              <div
                key={idea.id}
                className="rounded-xl border border-outline-variant bg-surface-container p-4 flex flex-col gap-2"
              >
                <div className="flex items-start justify-between gap-2">
                  <h4 className="text-sm font-semibold text-on-surface leading-snug flex-1 min-w-0">
                    {idea.title}
                  </h4>
                  <Badge variant={getPriorityBadgeVariant(idea.priority)} size="sm">
                    {t(`priority.${idea.priority}`)}
                  </Badge>
                </div>

                {idea.description && (
                  <p className="text-xs text-on-surface-variant line-clamp-2 leading-relaxed">
                    {idea.description}
                  </p>
                )}

                <div className="flex flex-wrap gap-1.5">
                  {idea.channelSuggestions.map((channel) => (
                    <Badge key={channel} variant="secondary" size="sm">
                      {t(`channel.${channel}`)}
                    </Badge>
                  ))}
                </div>

                <div className="flex justify-end pt-1">
                  <Button
                    size="sm"
                    variant="primary"
                    onClick={() => onSelect(idea)}
                    ignoreGlobalBusy
                  >
                    {t('selector.select')}
                  </Button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </Modal>
  );
}
