import type { UseFormReturn } from 'react-hook-form';
import { Link } from '@tanstack/react-router';
import { useTranslation } from 'react-i18next';
import { AuthLayout } from '@ui/layouts/auth-layout';
import { Button } from '@components/button';
import { Input } from '@components/input';
import type { LoginFormData } from './schema';

interface LoginViewProps {
  form: UseFormReturn<LoginFormData>;
  onSubmit: (e?: React.BaseSyntheticEvent) => Promise<void>;
  onGoogleSignIn: () => void;
  isLoading: boolean;
  isGoogleLoading: boolean;
  error: string | null;
}

export function LoginView({ form, onSubmit, onGoogleSignIn, isLoading, isGoogleLoading, error }: LoginViewProps) {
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
          id="email"
          type="email"
          label={t('login.email')}
          placeholder={t('login.emailPlaceholder')}
          error={errors.email?.message}
          autoComplete="email"
          {...register('email')}
        />

        <div className="space-y-1.5">
          <div className="flex items-center justify-between">
            <label htmlFor="password" className="block text-sm font-medium text-on-surface">
              {t('login.password')}
            </label>
            <a
              href="#"
              className="text-xs font-medium text-primary underline-offset-4 hover:underline hover:text-primary/80 transition-colors"
            >
              {t('login.forgotPassword')}
            </a>
          </div>
          <Input
            id="password"
            type="password"
            placeholder={t('login.passwordPlaceholder')}
            error={errors.password?.message}
            autoComplete="current-password"
            {...register('password')}
          />
        </div>

        <Button
          type="submit"
          variant="primary"
          className="w-full mt-2"
          isLoading={isLoading}
          disabled={isLoading || isGoogleLoading}
        >
          {t('login.signIn')}
        </Button>

        <div className="relative flex items-center gap-3 py-1">
          <div className="h-px flex-1 bg-outline-variant/50" />
          <span className="text-xs font-medium text-on-surface-variant">{t('login.or')}</span>
          <div className="h-px flex-1 bg-outline-variant/50" />
        </div>

        <Button
          type="button"
          variant="outline"
          className="w-full gap-2.5"
          onClick={onGoogleSignIn}
          isLoading={isGoogleLoading}
          disabled={isLoading || isGoogleLoading}
        >
          <svg width="18" height="18" viewBox="0 0 48 48" fill="none" aria-hidden="true">
            <path d="M43.611 20.083H42V20H24v8h11.303C33.654 32.657 29.332 36 24 36c-6.627 0-12-5.373-12-12s5.373-12 12-12c3.059 0 5.842 1.154 7.961 3.039l5.657-5.657C34.046 6.053 29.268 4 24 4 12.955 4 4 12.955 4 24s8.955 20 20 20 20-8.955 20-20c0-1.341-.138-2.65-.389-3.917z" fill="#FFC107"/>
            <path d="M6.306 14.691l6.571 4.819C14.655 15.108 19.001 12 24 12c3.059 0 5.842 1.154 7.961 3.039l5.657-5.657C34.046 6.053 29.268 4 24 4 16.318 4 9.656 8.337 6.306 14.691z" fill="#FF3D00"/>
            <path d="M24 44c5.166 0 9.86-1.977 13.409-5.192l-6.19-5.238A11.91 11.91 0 0 1 24 36c-5.311 0-9.821-3.317-11.463-7.971l-6.522 5.025C9.505 39.556 16.227 44 24 44z" fill="#4CAF50"/>
            <path d="M43.611 20.083H42V20H24v8h11.303a12.04 12.04 0 0 1-4.087 5.571l.003-.002 6.19 5.238C36.971 39.205 44 34 44 24c0-1.341-.138-2.65-.389-3.917z" fill="#1976D2"/>
          </svg>
          {t('login.continueWithGoogle')}
        </Button>
      </form>

      <p className="mt-6 text-center text-sm text-on-surface-variant">
        {t('login.noAccount')}{' '}
        <Link
          to="/register"
          className="font-medium text-primary underline-offset-4 hover:underline hover:text-primary/80 transition-colors"
        >
          {t('login.startForFree')}
        </Link>
      </p>
    </AuthLayout>
  );
}
