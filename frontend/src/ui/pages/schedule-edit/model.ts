import { useEffect, useMemo, useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { useTranslation } from 'react-i18next';
import { useNavigate } from '@tanstack/react-router';

import { useSchedule } from '@services/schedule/hooks/use-schedule';
import { useUpdateSchedule } from '@services/schedule/hooks/use-update-schedule';
import { SCHEDULE_PLATFORMS } from '@services/schedule/types';
import { editScheduleSchema, type EditScheduleFormData } from './schema';

function toLocalInputValue(iso: string | null): string {
  if (!iso) return '';
  const d = new Date(iso);
  const pad = (n: number) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
}

export function useScheduleEditPageModel(workspaceId: string, scheduleId: string) {
  const { t } = useTranslation('schedule');
  const navigate = useNavigate();
  const [submitError, setSubmitError] = useState<string | null>(null);

  const { schedule, isLoading } = useSchedule(scheduleId);
  const { mutateAsync, isPending } = useUpdateSchedule(workspaceId);

  const schema = useMemo(() => editScheduleSchema(t as (key: string) => string), [t]);

  const form = useForm<EditScheduleFormData>({
    resolver: zodResolver(schema),
    defaultValues: {
      platform: 'instagram',
      scheduled_at: '',
    },
  });

  useEffect(() => {
    if (schedule) {
      form.reset({
        platform: (SCHEDULE_PLATFORMS as readonly string[]).includes(schedule.platform)
          ? (schedule.platform as EditScheduleFormData['platform'])
          : 'instagram',
        scheduled_at: toLocalInputValue(schedule.scheduled_at),
      });
    }
  }, [schedule, form]);

  const onSubmit = form.handleSubmit(async (data) => {
    setSubmitError(null);
    try {
      await mutateAsync({
        scheduleId,
        payload: {
          platform: data.platform,
          scheduled_at: new Date(data.scheduled_at).toISOString(),
        },
      });
      navigate({
        to: '/workspaces/$workspaceId/schedules/$scheduleId',
        params: { workspaceId, scheduleId },
      });
    } catch {
      setSubmitError(t('errors.generic'));
    }
  });

  const onCancelClick = () => {
    navigate({
      to: '/workspaces/$workspaceId/schedules/$scheduleId',
      params: { workspaceId, scheduleId },
    });
  };

  return {
    form,
    onSubmit,
    isLoading,
    isPending,
    submitError,
    onCancelClick,
    platforms: SCHEDULE_PLATFORMS,
  };
}

export type ScheduleEditPageModel = ReturnType<typeof useScheduleEditPageModel>;
