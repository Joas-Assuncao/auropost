import { useState, useMemo } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { useNavigate } from '@tanstack/react-router';
import { useTranslation } from 'react-i18next';
import { authService } from '@services/auth';
import { useLoginMutation } from '@services/auth/hooks/use-login';
import { createLoginSchema, type LoginFormData } from './schema';

export function useLoginModel() {
  const { t } = useTranslation('auth');
  const navigate = useNavigate();
  const { login, isPending } = useLoginMutation();
  const [error, setError] = useState<string | null>(null);
  const [isGoogleLoading, setIsGoogleLoading] = useState(false);

  const schema = useMemo(() => createLoginSchema(t as (key: string) => string), [t]);

  const form = useForm<LoginFormData>({
    resolver: zodResolver(schema),
    defaultValues: {
      email: '',
      password: '',
    },
  });

  const onSubmit = form.handleSubmit(async (data) => {
    setError(null);
    try {
      const user = await login({ email: data.email, password: data.password });
      const onboardingStep = (user as { onboarding_step?: number }).onboarding_step ?? 0;
      if (onboardingStep < 5) {
        await navigate({ to: '/onboarding' });
      } else {
        await navigate({ to: '/dashboard' });
      }
    } catch {
      setError(t('errors.invalidCredentials'));
    }
  });

  const onGoogleSignIn = () => {
    setIsGoogleLoading(true);
    authService.loginWithGoogle();
  };

  return {
    form,
    onSubmit,
    onGoogleSignIn,
    isLoading: isPending,
    isGoogleLoading,
    error,
  };
}
