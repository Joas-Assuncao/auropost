import { useState } from 'react';
import { useQuery, useMutation } from '@tanstack/react-query';
import { publicHttpClient } from '@services/public-http-client';
import type { ContentMedium, ContentType } from '@services/content/types';

interface ContentPreview {
  content_title: string;
  content_caption: string;
  thumbnail_url: string | null;
  platform: string;
  scheduled_at: string | null;
  content_type?: ContentType;
  medium?: ContentMedium;
}

interface DecideRequest {
  decision: 'approve' | 'reject';
  name: string;
  email: string;
  note?: string;
}

type LinkState = 'loading' | 'valid' | 'invalid' | 'expired' | 'used' | 'decided';

export function useExternalApprovalModel(token: string) {
  const [decision, setDecision] = useState<'approve' | 'reject' | null>(null);

  const previewQuery = useQuery<ContentPreview, { response?: { status: number } }>({
    queryKey: ['external-approval', token],
    queryFn: async () => {
      const { data } = await publicHttpClient.get<ContentPreview>(
        `/external/approval/${token}`,
      );
      return data;
    },
    retry: false,
  });

  const decideMutation = useMutation({
    mutationFn: (payload: DecideRequest) =>
      publicHttpClient.post(`/external/approval/${token}/decide`, payload),
    onSuccess: (_, vars) => {
      setDecision(vars.decision);
    },
  });

  let linkState: LinkState = 'loading';
  if (previewQuery.isSuccess) linkState = 'valid';
  if (decideMutation.isSuccess) linkState = 'decided';
  if (previewQuery.isError) {
    const status = (previewQuery.error as { response?: { status: number } })?.response?.status;
    if (status === 410) {
      linkState = 'expired';
    } else if (status === 409) {
      linkState = 'used';
    } else {
      linkState = 'invalid';
    }
  }

  const onDecide = (payload: DecideRequest) => decideMutation.mutate(payload);

  return {
    linkState,
    preview: previewQuery.data ?? null,
    decision,
    isSubmitting: decideMutation.isPending,
    onDecide,
  };
}

export type ExternalApprovalPageModel = ReturnType<typeof useExternalApprovalModel>;
