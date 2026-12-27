import { useTranslation } from 'react-i18next';
import { cn } from '@lib/cn';

interface AuthLayoutProps {
  children: React.ReactNode;
  className?: string;
  title?: string;
  subtitle?: string;
}

export function AuthLayout({ children, className, title, subtitle }: AuthLayoutProps) {
  const { t } = useTranslation('auth');
  const heading = title ?? t('layout.welcomeBack');
  const subheading = subtitle ?? t('layout.subtitle');

  return (
    <div className="min-h-screen w-full flex flex-col items-center justify-center py-12 px-4 sm:px-6 bg-background">
      <div className={cn('w-full max-w-sm', className)}>
        {/* Logo */}
        <div className="mb-8 text-center">
          <img src="/Icon.svg" alt="Auropost" className="mx-auto mb-5 h-12 w-12" />
          <h1 className="text-2xl font-medium tracking-tight text-on-surface">{heading}</h1>
          <p className="mt-1 text-sm text-on-surface-variant">{subheading}</p>
        </div>

        {/* Card */}
        <div className="rounded-2xl border border-outline-variant/60 bg-surface-container-low p-8">
          {children}
        </div>
      </div>
    </div>
  );
}
