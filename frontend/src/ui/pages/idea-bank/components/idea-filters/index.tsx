import { useTranslation } from 'react-i18next';
import { Input } from '@components/input';
import { Select } from '@components/select';
import type { IGetIdeasParams } from '@app/entities/idea.entity';

interface IdeaFiltersProps {
  filters: IGetIdeasParams;
  onFiltersChange: (filters: IGetIdeasParams) => void;
  workspaceId: string;
}

export function IdeaFilters({ filters, onFiltersChange, workspaceId }: IdeaFiltersProps) {
  const { t } = useTranslation('idea-bank');

  const statusOptions = [
    { value: '', label: t('filters.all') },
    { value: 'suggested', label: t('status.suggested') },
    { value: 'approved', label: t('status.approved') },
    { value: 'in_calendar', label: t('status.in_calendar') },
    { value: 'rejected', label: t('status.rejected') },
    { value: 'archived', label: t('status.archived') },
  ];

  const priorityOptions = [
    { value: '', label: t('filters.all') },
    { value: 'low', label: t('priority.low') },
    { value: 'medium', label: t('priority.medium') },
    { value: 'high', label: t('priority.high') },
    { value: 'urgent', label: t('priority.urgent') },
  ];

  const channelOptions = [
    { value: '', label: t('filters.all') },
    { value: 'instagram', label: t('channel.instagram') },
    { value: 'facebook', label: t('channel.facebook') },
    { value: 'linkedin', label: t('channel.linkedin') },
    { value: 'twitter', label: t('channel.twitter') },
    { value: 'tiktok', label: t('channel.tiktok') },
  ];

  const handleChange = (patch: Partial<IGetIdeasParams>) => {
    const updated: IGetIdeasParams = { ...filters, ...patch, workspaceId };

    // Remove undefined/empty string values for optional fields
    if (!updated.status) delete updated.status;
    if (!updated.priority) delete updated.priority;
    if (!updated.channel) delete updated.channel;
    if (!updated.search) delete updated.search;

    onFiltersChange(updated);
  };

  return (
    <div className="flex flex-col sm:flex-row gap-3 mb-6">
      <div className="flex-1">
        <Input
          id="filter-search"
          type="text"
          placeholder={t('filters.search')}
          value={filters.search ?? ''}
          onChange={(e) => handleChange({ search: e.target.value })}
        />
      </div>
      <div className="sm:w-44">
        <Select
          value={filters.status ?? ''}
          onChange={(e) =>
            handleChange({
              status: e.target.value as IGetIdeasParams['status'] || undefined,
            })
          }
          options={statusOptions}
        />
      </div>
      <div className="sm:w-40">
        <Select
          value={filters.priority ?? ''}
          onChange={(e) =>
            handleChange({
              priority: e.target.value as IGetIdeasParams['priority'] || undefined,
            })
          }
          options={priorityOptions}
        />
      </div>
      <div className="sm:w-40">
        <Select
          value={filters.channel ?? ''}
          onChange={(e) =>
            handleChange({
              channel: e.target.value as IGetIdeasParams['channel'] || undefined,
            })
          }
          options={channelOptions}
        />
      </div>
    </div>
  );
}
