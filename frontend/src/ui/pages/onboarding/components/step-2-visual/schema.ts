import { z } from "zod";

const MAX_LOGO_BYTES = 5 * 1024 * 1024;
const ALLOWED_TYPES = ["image/png", "image/jpeg", "image/svg+xml"];

export function createStep2VisualSchema(t: (key: string) => string) {
  return z.object({
    logo: z
      .instanceof(File)
      .optional()
      .nullable()
      .refine((f) => !f || ALLOWED_TYPES.includes(f.type), t("step2Visual.logoTypeError"))
      .refine((f) => !f || f.size <= MAX_LOGO_BYTES, t("step2Visual.logoSizeError")),
    color_palette: z
      .array(z.string().regex(/^#[0-9A-Fa-f]{6}$/, t("step2Visual.validation.invalidHex")))
      .max(3, t("step2Visual.validation.colorPaletteMax"))
      .optional()
      .nullable(),
    visual_style: z.string().optional().nullable(),
  });
}

export type Step2VisualFormData = z.infer<ReturnType<typeof createStep2VisualSchema>>;
