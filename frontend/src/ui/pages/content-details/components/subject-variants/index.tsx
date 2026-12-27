import { useTranslation } from 'react-i18next';
import { cn } from '@lib/cn';

interface SubjectVariantsProps {
  subject: string;
  variants: string[];
  selectedIndex: number;
  onSelect: (index: number) => void;
}

export function SubjectVariants({ subject, variants, selectedIndex, onSelect }: SubjectVariantsProps) {
  const { t } = useTranslation('content');
  const options = [subject, ...variants];

  if (variants.length === 0) {
    return (
      <div className="space-y-2">
        <p className="text-xs font-medium uppercase tracking-wider text-on-surface-variant">
          {t('details.subjectVariants.label')}
        </p>
        <p className="text-sm text-on-surface">{options[selectedIndex] ?? subject}</p>
      </div>
    );
  }

  return (
    <div className="space-y-2">
      <p className="text-xs font-medium uppercase tracking-wider text-on-surface-variant">
        {t('details.subjectVariants.label')}
      </p>
      <ul className="space-y-2">
        {options.map((option, index) => (
          <li key={index}>
            <button
              type="button"
              onClick={() => onSelect(index)}
              className={cn(
                'w-full rounded-lg border px-3 py-2 text-left text-sm transition-colors cursor-pointer',
                selectedIndex === index
                  ? 'border-primary bg-primary/10 text-on-surface'
                  : 'border-outline-variant bg-surface-container text-on-surface-variant hover:bg-surface-container-high',
              )}
            >
              {option}
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}
