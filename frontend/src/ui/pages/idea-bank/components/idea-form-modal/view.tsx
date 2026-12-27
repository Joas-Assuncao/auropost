import { useTranslation } from 'react-i18next';
import { Modal } from '@components/modal';
import { Button } from '@components/button';
import { Input } from '@components/input';
import { Textarea } from '@components/textarea';
import { Select } from '@components/select';
import { Checkbox } from '@components/checkbox';
import { IdeaDropzone } from './components/idea-dropzone';
import type { IdeaFormModalModel } from './model';

interface IdeaFormModalViewProps {
  open: boolean;
  onClose: () => void;
  model: IdeaFormModalModel;
}

const CHANNELS = ['instagram', 'facebook', 'linkedin', 'twitter', 'tiktok'] as const;

export function IdeaFormModalView({ open, onClose, model }: IdeaFormModalViewProps) {
  const { t } = useTranslation('idea-bank');
  const {
    form,
    isEditing,
    isSubmitting,
    onSubmit,
    pendingFiles,
    uploadedFiles,
    uploadingFileNames,
    fileError,
    totalFileCount,
    handleFilesAdded,
    handleRemovePending,
    handleRemoveUploaded,
  } = model;
  const {
    register,
    watch,
    setValue,
    formState: { errors },
  } = form;

  const selectedChannels = watch('channelSuggestions') ?? [];

  const priorityOptions = [
    { value: '', label: t('form.priority.placeholder') },
    { value: 'low', label: t('priority.low') },
    { value: 'medium', label: t('priority.medium') },
    { value: 'high', label: t('priority.high') },
    { value: 'urgent', label: t('priority.urgent') },
  ];

  const handleChannelChange = (channel: (typeof CHANNELS)[number], checked: boolean) => {
    const current = selectedChannels as string[];
    if (checked) {
      setValue('channelSuggestions', [...current, channel] as typeof selectedChannels);
    } else {
      setValue(
        'channelSuggestions',
        current.filter((c) => c !== channel) as typeof selectedChannels,
      );
    }
  };

  return (
    <Modal
      open={open}
      onClose={onClose}
      title={isEditing ? t('form.editTitle') : t('form.createTitle')}
      footer={
        <div className="flex items-center gap-3 w-full justify-end">
          <Button variant="outline" type="button" onClick={onClose} ignoreGlobalBusy>
            {t('actions.cancel')}
          </Button>
          <Button
            type="submit"
            form="idea-form"
            isLoading={isSubmitting}
            disabled={isSubmitting}
          >
            {isSubmitting
              ? isEditing
                ? t('actions.saving')
                : t('actions.creating')
              : isEditing
                ? t('actions.update')
                : t('actions.create')}
          </Button>
        </div>
      }
    >
      <form id="idea-form" onSubmit={onSubmit} noValidate className="space-y-5">
        <Input
          id="idea-title"
          type="text"
          label={t('form.title.label')}
          placeholder={t('form.title.placeholder')}
          error={errors.title?.message}
          disabled={isSubmitting}
          {...register('title')}
        />

        <Textarea
          id="idea-description"
          label={t('form.description.label')}
          placeholder={t('form.description.placeholder')}
          rows={4}
          error={errors.description?.message}
          disabled={isSubmitting}
          {...register('description')}
        />

        <Select
          label={t('form.priority.label')}
          options={priorityOptions}
          error={errors.priority?.message}
          disabled={isSubmitting}
          {...register('priority')}
        />

        <div className="space-y-2">
          <p className="block text-[0.6875rem] font-bold text-on-surface-variant uppercase tracking-wider ml-1">
            {t('form.channels.label')}
          </p>
          <div className="grid grid-cols-2 gap-2 sm:grid-cols-3">
            {CHANNELS.map((channel) => (
              <Checkbox
                key={channel}
                id={`channel-${channel}`}
                label={t(`channel.${channel}`)}
                checked={selectedChannels.includes(channel)}
                onChange={(e) => handleChannelChange(channel, e.target.checked)}
                disabled={isSubmitting}
              />
            ))}
          </div>
        </div>

        <Input
          id="idea-reference-url"
          type="url"
          label={t('form.referenceUrl.label')}
          placeholder={t('form.referenceUrl.placeholder')}
          error={errors.referenceUrl?.message}
          disabled={isSubmitting}
          {...register('referenceUrl')}
        />

        <IdeaDropzone
          pendingFiles={pendingFiles}
          uploadedFiles={uploadedFiles}
          uploadingFileNames={uploadingFileNames}
          onFilesAdded={handleFilesAdded}
          onRemovePending={handleRemovePending}
          onRemoveUploaded={handleRemoveUploaded}
          totalCount={totalFileCount}
          disabled={isSubmitting}
          error={fileError}
        />
      </form>
    </Modal>
  );
}
