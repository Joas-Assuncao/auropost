import { useMutation, useQueryClient } from '@tanstack/react-query';
import { authService } from '@services/auth';

export function useLogoutMutation() {
  const queryClient = useQueryClient();

  const { mutateAsync, isPending } = useMutation({
    mutationFn: authService.logout,
    onSettled: () => {
      queryClient.clear();
    },
  });

  return {
    logout: mutateAsync,
    isPending,
  };
}
