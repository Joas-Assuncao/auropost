export const VOICE_TONE_VALUES = [
  "professional",
  "friendly",
  "inspirational",
  "humorous",
  "bold",
  "authoritative",
  "casual",
  "empathetic",
] as const;

export type VoiceToneValue = (typeof VOICE_TONE_VALUES)[number];
