export function TagInput({
  value,
  onChange,
  placeholder,
  disabled,
}: {
  value: string[] | null | undefined;
  onChange: (tags: string[]) => void;
  placeholder: string;
  disabled?: boolean;
}) {
  const tags = value ?? [];

  function addPending(input: HTMLInputElement) {
    const tag = input.value.trim();
    if (tag && !tags.includes(tag)) {
      onChange([...tags, tag]);
      input.value = "";
    }
  }

  function handleKeyDown(e: React.KeyboardEvent<HTMLInputElement>) {
    if (e.key === "Enter" || e.key === ",") {
      e.preventDefault();
      addPending(e.currentTarget);
    }
  }

  function handleBlur(e: React.FocusEvent<HTMLInputElement>) {
    addPending(e.currentTarget);
  }

  function removeTag(index: number) {
    if (!disabled) onChange(tags.filter((_, i) => i !== index));
  }

  return (
    <div className="rounded-md border border-outline-variant/20 bg-surface-container-low px-3 py-2 flex flex-wrap gap-1.5 min-h-[42px]">
      {tags.map((tag, i) => (
        <span
          key={i}
          className="inline-flex items-center gap-1 rounded-full bg-primary/10 px-2 py-0.5 text-xs text-primary"
        >
          {tag}
          {!disabled && (
            <button
              type="button"
              onClick={() => removeTag(i)}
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
          placeholder={tags.length === 0 ? placeholder : ""}
          onKeyDown={handleKeyDown}
          onBlur={handleBlur}
          className="flex-1 min-w-[120px] bg-transparent text-sm outline-none placeholder:text-on-surface-variant"
        />
      )}
    </div>
  );
}
