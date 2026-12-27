import { z } from "zod";

export function createPersonaSchema(t: (key: string) => string) {
  return z.object({
    name: z.string().min(1, t("step3.validation.nameRequired")),
    description: z.string().optional(),
    age_range: z.string().optional(),
    preferred_channels: z.array(z.string()).optional(),
    pain_points: z.array(z.string()).optional(),
  });
}

export type PersonaFormData = z.infer<ReturnType<typeof createPersonaSchema>>;
