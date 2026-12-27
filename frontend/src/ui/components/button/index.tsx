import { cva, type VariantProps } from 'class-variance-authority';
import { useTranslation } from 'react-i18next';
import { useIsFetching, useIsMutating } from '@tanstack/react-query';
import { cn } from '@lib/cn';

const buttonVariants = cva(
  'inline-flex items-center justify-center rounded-lg text-sm font-medium transition-all cursor-pointer disabled:cursor-not-allowed disabled:opacity-50 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2',
  {
    variants: {
      variant: {
        primary:
          'bg-primary-container text-on-primary-container hover:bg-primary-container/90 active:scale-[0.98]',
        outline:
          'border border-outline-variant bg-surface text-on-surface hover:bg-surface-container-low',
        ghost: 'text-on-surface-variant hover:bg-surface-container hover:text-on-surface',
        destructive: 'bg-error text-on-error hover:bg-error/90',
      },
      size: {
        default: 'h-10 px-4 py-2',
        sm: 'h-8 px-3 text-xs',
        lg: 'h-11 px-6',
        icon: 'h-10 w-10',
      },
    },
    defaultVariants: {
      variant: 'primary',
      size: 'default',
    },
  },
);

export interface ButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> {
  isLoading?: boolean;
  ignoreGlobalBusy?: boolean;
}

export function Button({
  className,
  variant,
  size,
  isLoading = false,
  ignoreGlobalBusy = false,
  disabled,
  children,
  ...props
}: ButtonProps) {
  const { t } = useTranslation();
  const isMutating = useIsMutating();
  const isFetching = useIsFetching();
  const globalBusy = !ignoreGlobalBusy && isMutating + isFetching > 0;
  const finalDisabled = disabled || isLoading || globalBusy;

  return (
    <button
      className={cn(buttonVariants({ variant, size, className }))}
      disabled={finalDisabled}
      {...props}
    >
      {isLoading ? (
        <span className="flex items-center gap-2">
          <svg
            className="h-4 w-4 animate-spin"
            xmlns="http://www.w3.org/2000/svg"
            fill="none"
            viewBox="0 0 24 24"
          >
            <circle
              className="opacity-25"
              cx="12"
              cy="12"
              r="10"
              stroke="currentColor"
              strokeWidth="4"
            />
            <path
              className="opacity-75"
              fill="currentColor"
              d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"
            />
          </svg>
          {t('loading')}
        </span>
      ) : (
        children
      )}
    </button>
  );
}
