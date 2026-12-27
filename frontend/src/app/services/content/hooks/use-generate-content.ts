import { useMutation } from '@tanstack/react-query';
import { contentService } from '@services/content';
import type { GenerateContentRequest, GenerateContentResponse } from '../types';

export function useGenerateContent() {
  const { mutateAsync, isPending, error } = useMutation<
    GenerateContentResponse,
    Error,
    GenerateContentRequest
  >({
    mutationFn: (params) => contentService.startGeneration(params),
  });

  return { generate: mutateAsync, isPending, error };
}
