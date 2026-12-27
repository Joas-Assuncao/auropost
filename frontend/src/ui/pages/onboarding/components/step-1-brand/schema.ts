import { z } from "zod";

export function createStep1Schema(t: (key: string) => string) {
  return z.object({
    name: z.string().min(1, t("step1.validationRequired")),
    industry: z.string().min(1, t("step1.validationRequired")),
    timezone: z.string().min(1, t("step1.validationRequired")),
    site_url: z
      .string()
      .url(t("step1.validationUrl"))
      .optional()
      .or(z.literal(""))
      .transform((v) => v || null),
    instagram_url: z
      .string()
      .url(t("step1.validationUrl"))
      .optional()
      .or(z.literal(""))
      .transform((v) => v || null),
  });
}

export type Step1FormData = z.infer<ReturnType<typeof createStep1Schema>>;
