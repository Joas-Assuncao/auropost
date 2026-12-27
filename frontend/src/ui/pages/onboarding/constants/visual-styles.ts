export const VISUAL_STYLE_VALUES = [
  "minimalist",
  "bold",
  "artisanal",
  "modern",
  "elegant",
  "playful",
  "vintage",
  "luxury",
] as const;

export type VisualStyleValue = (typeof VISUAL_STYLE_VALUES)[number];
