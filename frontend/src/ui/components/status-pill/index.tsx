import { cn } from '@/lib/utils';

interface StatusPillProps {
  label: string;
  colorClass: string;
  className?: string;
}

export function StatusPill({ label, colorClass, className }: StatusPillProps) {
  return (
    <span
      className={cn(
        'shrink-0 text-[0.625rem] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full',
        colorClass,
        className,
      )}
    >
      {label}
    </span>
  );
}
