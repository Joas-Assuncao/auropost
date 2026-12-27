import { cn } from "@lib/cn";

export interface MultiSelectChipsOption {
  value: string;
  label: string;
}

export function MultiSelectChips({
  options,
  value,
  onChange,
  customPlaceholder,
  disabled,
}: {
  options: MultiSelectChipsOption[];
  value: string[] | null | undefined;
  onChange: (next: string[]) => void;
  customPlaceholder: string;
  disabled?: boolean;
}) {
  const selected = value ?? [];
  const knownValues = new Set(options.map((o) => o.value));
  const customValues = selected.filter((v) => !knownValues.has(v));

  function toggleOption(optionValue: string) {
    if (disabled) return;
    if (selected.includes(optionValue)) {
      onChange(selected.filter((v) => v !== optionValue));
    } else {
      onChange([...selected, optionValue]);
    }
  }

  function addCustom(input: HTMLInputElement) {
    const custom = input.value.trim();
    if (custom && !selected.includes(custom)) {
      onChange([...selected, custom]);
      input.value = "";
    }
  }

  function removeCustom(custom: string) {
    if (!disabled) onChange(selected.filter((v) => v !== custom));
  }

  function handleKeyDown(e: React.KeyboardEvent<HTMLInputElement>) {
    if (e.key === "Enter" || e.key === ",") {
      e.preventDefault();
      addCustom(e.currentTarget);
    }
  }

  return (
    <div className="space-y-2">
      <div className="flex flex-wrap gap-2">
        {options.map((option) => {
          const isSelected = selected.includes(option.value);
          return (
            <button
              key={option.value}
              type="button"
              disabled={disabled}
              onClick={() => toggleOption(option.value)}
              className={cn(
                "rounded-full px-3 py-1.5 text-xs font-medium transition-colors border",
                isSelected
                  ? "bg-primary text-on-primary border-primary"
                  : "bg-surface-container-low text-on-surface-variant border-outline-variant/20 hover:border-primary/50",
              )}
            >
              {option.label}
            </button>
          );
        })}
      </div>

      <div className="rounded-md border border-outline-variant/20 bg-surface-container-low px-3 py-2 flex flex-wrap gap-1.5 min-h-[42px]">
        {customValues.map((custom) => (
          <span
            key={custom}
            className="inline-flex items-center gap-1 rounded-full bg-primary/10 px-2 py-0.5 text-xs text-primary"
          >
            {custom}
            {!disabled && (
              <button
                type="button"
                onClick={() => removeCustom(custom)}
                className="hover:text-destructive transition-colors"
              >
                ×
              </button>
            )}
          </span>
        ))}
        {!disabled && (
          <input
            type="text"
            placeholder={customPlaceholder}
            onKeyDown={handleKeyDown}
            onBlur={(e) => addCustom(e.currentTarget)}
            className="flex-1 min-w-[120px] bg-transparent text-sm outline-none placeholder:text-on-surface-variant"
          />
        )}
      </div>
    </div>
  );
}
