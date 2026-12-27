import { useMutation } from '@tanstack/react-query';

import { approvalService } from '@services/approval';
import type { CreateExternalLinkRequest } from '../types';

export function useCreateExternalLink(scheduleId: string) {
  return useMutation({
    mutationFn: (payload: CreateExternalLinkRequest) =>
      approvalService.createExternalLink(scheduleId, payload),
  });
}
