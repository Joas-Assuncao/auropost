import { useQuery } from '@tanstack/react-query';
import { authService } from '@services/auth';
import { AUTH_QUERY_KEYS } from './query-keys';
import type { User } from '@entities/user';

export function useAuth(): {
  user: User | undefined;
  isAuthenticated: boolean;
  isLoading: boolean;
} {
  const { data: user, isLoading } = useQuery({
    queryKey: AUTH_QUERY_KEYS.me,
    queryFn: authService.getMe,
    retry: false,
    staleTime: 5 * 60 * 1000,
  });

  return {
    user,
    isAuthenticated: !!user,
    isLoading,
  };
}
