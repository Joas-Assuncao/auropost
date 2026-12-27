import type { UseFormReturn } from 'react-hook-form';
import { Link } from '@tanstack/react-router';
import { useTranslation } from 'react-i18next';
import { AuthLayout } from '@ui/layouts/auth-layout';
import { Button } from '@components/button';
import { Input } from '@components/input';
import type { RegisterFormData } from './schema';

interface RegisterViewProps {
  form: UseFormReturn<RegisterFormData>;
  onSubmit: (e?: React.BaseSyntheticEvent) => Promise<void>;
  isLoading: boolean;
  error: string | null;
}

export function RegisterView({ form, onSubmit, isLoading, error }: RegisterViewProps) {
  const { t } = useTranslation('auth');
  const {
    register,
    formState: { errors },
  } = form;

  return (
    <AuthLayout>
      <form onSubmit={onSubmit} noValidate className="space-y-5">
        {error && (
          <div
            role="alert"
            className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700"
          >
            {error}
          </div>
        )}

        <Input
          id="name"
          type="text"
          label={t('register.name')}
          placeholder={t('register.namePlaceholder')}
          error={errors.name?.message}
          autoComplete="name"
          {...register('name')}
        />

        <Input
          id="email"
          type="email"
          label={t('register.email')}
          placeholder={t('register.emailPlaceholder')}
          error={errors.email?.message}
          autoComplete="email"
          {...register('email')}
        />

        <Input
          id="password"
          type="password"
          label={t('register.password')}
          placeholder={t('register.passwordPlaceholder')}
          error={errors.password?.message}
          autoComplete="new-password"
          {...register('password')}
        />

        <Input
          id="confirmPassword"
          type="password"
          label={t('register.confirmPassword')}
          placeholder={t('register.passwordPlaceholder')}
          error={errors.confirmPassword?.message}
          autoComplete="new-password"
          {...register('confirmPassword')}
        />

        <Button
          type="submit"
          variant="primary"
          className="w-full mt-2"
          isLoading={isLoading}
          disabled={isLoading}
        >
          {t('register.createAccount')}
        </Button>
      </form>

      <p className="mt-6 text-center text-sm text-on-surface-variant">
        {t('register.hasAccount')}{' '}
        <Link
          to="/login"
          className="font-medium text-primary underline-offset-4 hover:underline hover:text-primary/80 transition-colors"
        >
          {t('register.signIn')}
        </Link>
      </p>
    </AuthLayout>
  );
}
