import { useEffect, useMemo, useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { useTranslation } from 'react-i18next';
import { useNavigate } from '@tanstack/react-router';

import { useListContents } from '@services/content/hooks/use-list-contents';
import { useContent } from '@services/content/hooks/use-content';
import { useCreateSchedule } from '@services/schedule/hooks/use-create-schedule';
import { useImageVariant, platformNeedsAdaptation } from '@services/content/hooks/use-image-variant';
import type { ImageVariant, CropBox } from '@services/content/hooks/use-image-variant';
import { SCHEDULE_PLATFORMS } from '@services/schedule/types';
import { createScheduleSchema, type CreateScheduleFormData } from './schema';

const SCHEDULABLE_STATUSES = ['draft', 'review', 'approved', 'ready'];

export function useScheduleCreatePageModel(workspaceId: string) {
  const { t } = useTranslation('schedule');
  const navigate = useNavigate();
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [variant, setVariant] = useState<ImageVariant | null>(null);
  const [cropTarget, setCropTarget] = useState<{ id: string; imageUrl: string } | null>(null);
  const [carouselVariants, setCarouselVariants] = useState<Record<string, ImageVariant>>({});
  const [carouselVariantsLoading, setCarouselVariantsLoading] = useState(false);

  const { contents, isLoading: contentsLoading } = useListContents(workspaceId);
  const { mutateAsync, isPending } = useCreateSchedule(workspaceId);
  const { mutateAsync: fetchVariant, isPending: variantLoading } = useImageVariant();

  const eligibleContents = contents.filter((c) => SCHEDULABLE_STATUSES.includes(c.status));

  const schema = useMemo(() => createScheduleSchema(t as (key: string) => string), [t]);

  const form = useForm<CreateScheduleFormData>({
    resolver: zodResolver(schema),
    defaultValues: {
      content_id: '',
      platform: 'instagram',
      scheduled_at: '',
    },
  });

  const watchedContentId = form.watch('content_id');
  const watchedPlatform = form.watch('platform');

  const { content: selectedContentFull } = useContent(watchedContentId || undefined);
  const isCarousel = selectedContentFull?.content_type === 'carousel';
  const carouselImages = isCarousel
    ? [...(selectedContentFull?.images ?? [])].sort((a, b) => a.slide_index - b.slide_index)
    : [];
  const selectedImage = selectedContentFull?.images?.find((img) => img.selected) ?? null;

  // Automatically fetch variant when content + platform change (single image only)
  useEffect(() => {
    if (!selectedImage || !watchedPlatform || isCarousel) return;
    setVariant(null);
    if (!platformNeedsAdaptation(watchedPlatform)) return;

    fetchVariant({ contentImageId: selectedImage.id, platform: watchedPlatform })
      .then(setVariant)
      .catch((err) => {
        console.error('Failed to fetch image variant', err);
      });
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedImage?.id, watchedPlatform, isCarousel]);

  // Fetch variant per slide for carousel
  const carouselImageIds = carouselImages.map((img) => img.id).join(',');
  useEffect(() => {
    if (!isCarousel || !watchedPlatform || carouselImages.length === 0) return;
    setCarouselVariants({});
    if (!platformNeedsAdaptation(watchedPlatform)) return;

    setCarouselVariantsLoading(true);
    Promise.all(
      carouselImages.map((img) =>
        fetchVariant({ contentImageId: img.id, platform: watchedPlatform }).then(
          (v) => ({ id: img.id, variant: v }),
        ).catch((err) => {
          console.error(`Failed to fetch variant for slide ${img.slide_index}`, err);
          return null;
        }),
      ),
    ).then((results) => {
      const map: Record<string, ImageVariant> = {};
      for (const r of results) {
        if (r) map[r.id] = r.variant;
      }
      setCarouselVariants(map);
    }).finally(() => {
      setCarouselVariantsLoading(false);
    });
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [carouselImageIds, watchedPlatform, isCarousel]);

  const handleAdjustCrop = (cropBox: CropBox) => {
    if (!cropTarget) return;
    const targetId = cropTarget.id;
    const targetIsCarousel = isCarousel;
    setCropTarget(null);
    fetchVariant({ contentImageId: targetId, platform: watchedPlatform, cropBox })
      .then((v) => {
        if (targetIsCarousel) {
          setCarouselVariants((prev) => ({ ...prev, [targetId]: v }));
        } else {
          setVariant(v);
        }
      })
      .catch((err) => {
        console.error('Failed to apply manual crop', err);
        setSubmitError(t('errors.generic'));
      });
  };

  const onSubmit = form.handleSubmit(async (data) => {
    setSubmitError(null);
    try {
      const isoDate = new Date(data.scheduled_at).toISOString();
      const created = await mutateAsync({
        content_id: data.content_id,
        platform: data.platform,
        scheduled_at: isoDate,
      });
      navigate({
        to: '/workspaces/$workspaceId/schedules/$scheduleId',
        params: { workspaceId, scheduleId: created.id },
      });
    } catch {
      setSubmitError(t('errors.generic'));
    }
  });

  const onCancelClick = () => {
    navigate({
      to: '/workspaces/$workspaceId/schedules',
      params: { workspaceId },
    });
  };

  return {
    form,
    onSubmit,
    isPending,
    submitError,
    onCancelClick,
    contentsLoading,
    eligibleContents,
    platforms: SCHEDULE_PLATFORMS,
    selectedImage,
    isCarousel,
    carouselImages,
    carouselVariants,
    carouselVariantsLoading,
    variant,
    variantLoading,
    cropTarget,
    cropModalOpen: cropTarget !== null,
    openCropModal: () => selectedImage && setCropTarget({ id: selectedImage.id, imageUrl: selectedImage.image_url }),
    openCarouselCrop: (img: { id: string; image_url: string }) => setCropTarget({ id: img.id, imageUrl: img.image_url }),
    closeCropModal: () => setCropTarget(null),
    handleAdjustCrop,
    watchedPlatform,
  };
}

export type ScheduleCreatePageModel = ReturnType<typeof useScheduleCreatePageModel>;
