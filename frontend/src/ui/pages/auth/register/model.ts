import { useState, useMemo } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { useNavigate } from '@tanstack/react-router';
import { useTranslation } from 'react-i18next';
import { useRegisterMutation } from '@services/auth/hooks/use-register';
import { createRegisterSchema, type RegisterFormData } from './schema';

export function useRegisterModel() {
  const { t } = useTranslation('auth');
  const navigate = useNavigate();
  const { register, isPending } = useRegisterMutation();
  const [error, setError] = useState<string | null>(null);

  const schema = useMemo(() => createRegisterSchema(t as (key: string) => string), [t]);

  const form = useForm<RegisterFormData>({
    resolver: zodResolver(schema),
    defaultValues: {
      name: '',
      email: '',
      password: '',
      confirmPassword: '',
    },
  });

  const onSubmit = form.handleSubmit(async (data) => {
    setError(null);
    try {
      await register({ email: data.email, password: data.password, name: data.name });
      await navigate({ to: '/onboarding' });
    } catch (err: unknown) {
      const status = (err as { response?: { status?: number } })?.response?.status;
      if (status === 409) {
        setError(t('errors.emailAlreadyExists'));
      } else if (status === 422) {
        setError(t('errors.passwordRequirements'));
      } else {
        setError(t('errors.generic'));
      }
    }
  });

  return {
    form,
    onSubmit,
    isLoading: isPending,
    error,
  };
}
