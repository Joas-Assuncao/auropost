import { useEffect, useRef, useState } from 'react';
import { cn } from '@lib/cn';

const PRESETS = [
  '#b4c5ff', '#0061ff', '#99cdf1', '#6366f1',
  '#f472b6', '#fb923c', '#a3e635', '#34d399',
  '#f87171', '#fbbf24', '#e879f9', '#c2c6d9',
];

function isValidHex(hex: string): boolean {
  return /^#[0-9a-fA-F]{6}$/.test(hex);
}

interface ColorPickerProps {
  value: string;
  onChange: (hex: string) => void;
  className?: string;
  autoOpen?: boolean;
  onOpenChange?: (open: boolean) => void;
}

export function ColorPicker({ value, onChange, className, autoOpen, onOpenChange }: ColorPickerProps) {
  const [open, setOpen] = useState(false);
  const [hex, setHex] = useState(value);
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    setHex(value);
  }, [value]);

  useEffect(() => {
    if (autoOpen) setOpen(true);
  }, [autoOpen]);

  function handleSetOpen(next: boolean) {
    setOpen(next);
    onOpenChange?.(next);
  }

  useEffect(() => {
    if (!open) return;
    function handleOutside(e: MouseEvent) {
      if (containerRef.current && !containerRef.current.contains(e.target as Node)) {
        setOpen(false);
        onOpenChange?.(false);
      }
    }
    document.addEventListener('mousedown', handleOutside);
    return () => document.removeEventListener('mousedown', handleOutside);
  }, [open, onOpenChange]);

  function handleHexInput(raw: string) {
    const normalized = raw.startsWith('#') ? raw : `#${raw}`;
    setHex(normalized);
    if (isValidHex(normalized)) onChange(normalized);
  }

  function handlePreset(color: string) {
    setHex(color);
    onChange(color);
    handleSetOpen(false);
  }

  const displayColor = isValidHex(value) ? value : '#6366f1';

  return (
    <div ref={containerRef} className={cn('relative inline-block', className)}>
      <button
        type="button"
        onClick={() => handleSetOpen(!open)}
        className="w-9 h-9 rounded-full border-2 border-white/20 ring-2 ring-transparent hover:ring-primary focus:outline-none focus:ring-primary transition-all"
        style={{ backgroundColor: displayColor }}
        title={value}
      />

      {open && (
        <div className="absolute left-0 top-11 z-50 w-56 rounded-xl border border-white/10 bg-surface-container backdrop-blur-xl p-3 space-y-3">
          {/* Preview + hex input */}
          <div className="flex items-center gap-2 overflow-hidden">
            <div
              className="w-8 h-8 rounded-full border border-white/20 shrink-0"
              style={{ backgroundColor: isValidHex(hex) ? hex : displayColor }}
            />
            <input
              type="text"
              value={hex}
              onChange={(e) => handleHexInput(e.target.value)}
              maxLength={7}
              spellCheck={false}
              className="min-w-0 flex-1 bg-white/5 text-on-surface text-sm font-mono border border-white/10 rounded-lg px-2.5 py-1.5 focus:outline-none focus:ring-1 focus:ring-primary focus:border-primary placeholder:text-on-surface-variant"
              placeholder="#000000"
            />
          </div>

          {/* Presets */}
          <div className="grid grid-cols-6 gap-2">
            {PRESETS.map((color) => (
              <button
                key={color}
                type="button"
                onClick={() => handlePreset(color)}
                className={cn(
                  'w-7 h-7 rounded-full border transition-all hover:scale-110 focus:outline-none focus:ring-2 focus:ring-primary',
                  value === color
                    ? 'border-primary ring-1 ring-primary scale-110'
                    : 'border-white/10 hover:border-white/30',
                )}
                style={{ backgroundColor: color }}
                title={color}
              />
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
