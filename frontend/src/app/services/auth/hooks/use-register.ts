import { useMutation, useQueryClient } from '@tanstack/react-query';
import { authService } from '@services/auth';
import { AUTH_QUERY_KEYS } from './query-keys';

export function useRegisterMutation() {
  const queryClient = useQueryClient();

  const { mutateAsync, isPending } = useMutation({
    mutationFn: ({ email, password, name }: { email: string; password: string; name: string }) =>
      authService.register(email, password, name),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: AUTH_QUERY_KEYS.me });
    },
  });

  return { register: mutateAsync, isPending };
}
