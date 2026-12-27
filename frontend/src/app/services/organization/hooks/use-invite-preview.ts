import { useQuery } from '@tanstack/react-query';
import { organizationService } from '../index';
import { ORGANIZATION_QUERY_KEYS } from '../query-keys';
import type { InvitePreview } from '../types';

export function useInvitePreview(token: string | undefined): {
  preview: InvitePreview | undefined;
  isLoading: boolean;
  error: Error | null;
} {
  const { data, isLoading, error } = useQuery<InvitePreview>({
    queryKey: ORGANIZATION_QUERY_KEYS.invitePreview(token ?? ''),
    queryFn: () => organizationService.previewInvite(token!),
    enabled: !!token,
    retry: false,
  });

  return { preview: data, isLoading, error: error as Error | null };
}
