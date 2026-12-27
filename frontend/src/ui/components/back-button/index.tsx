import { cn } from '@lib/cn';

interface BackButtonProps {
  label: string;
  onClick: () => void;
  className?: string;
}

export function BackButton({ label, onClick, className }: BackButtonProps) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-label={label}
      className={cn(
        'inline-flex items-center gap-1 text-on-surface-variant hover:text-on-surface transition-colors text-sm cursor-pointer',
        className,
      )}
    >
      <span className="material-symbols-outlined text-base" aria-hidden="true">
        arrow_back
      </span>
      <span>{label}</span>
    </button>
  );
}
