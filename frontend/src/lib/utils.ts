import { type ClassValue, clsx } from "clsx"
import { twMerge } from "tailwind-merge"

/**
 * Utility for merging Tailwind CSS class names with clsx and tailwind-merge.
 * Resolves class conflicts and removes duplicates.
 *
 * @example
 * cn("bg-primary text-white", isActive && "ring-2 ring-primary")
 */
export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}
