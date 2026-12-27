import { z } from "zod";

export function createStep2Schema(t: (key: string) => string) {
  return z.object({
    voice_tones: z
      .array(z.string().min(1))
      .min(1, t("step2.validation.voiceTonesRequired"))
      .optional()
      .nullable(),
    approved_vocabulary: z.array(z.string().min(1)).optional().nullable(),
    forbidden_terms: z.array(z.string().min(1)).optional().nullable(),
    positioning: z.string().optional().nullable(),
    business_description: z.string().optional().nullable(),
    products_services: z.string().optional().nullable(),
  });
}

export type Step2FormData = z.infer<ReturnType<typeof createStep2Schema>>;
