import { useMutation, useQueryClient } from '@tanstack/react-query';
import { authService } from '@services/auth';
import { AUTH_QUERY_KEYS } from './query-keys';

export function useLoginMutation() {
  const queryClient = useQueryClient();

  const { mutateAsync, isPending, error } = useMutation({
    mutationFn: ({ email, password }: { email: string; password: string }) =>
      authService.loginWithEmail(email, password),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: AUTH_QUERY_KEYS.me });
    },
  });

  return {
    login: mutateAsync,
    isPending,
    error,
  };
}
