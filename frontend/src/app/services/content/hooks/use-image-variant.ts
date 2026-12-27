import axios from 'axios';
import { useMutation } from '@tanstack/react-query';
import { httpClient } from '@services/http-client';

export interface CropBox {
  x: number;
  y: number;
  width: number;
  height: number;
}

export interface ImageVariant {
  image_url: string;
  method: 'smartcrop' | 'outpaint' | 'manual';
  crop_box: CropBox | null;
  /** Modelo de IA usado quando method === 'outpaint' (null para smartcrop/manual) */
  model: string | null;
}

const PLATFORMS_NEEDING_ADAPTATION = new Set(['instagram']);

export function platformNeedsAdaptation(platform: string): boolean {
  return PLATFORMS_NEEDING_ADAPTATION.has(platform);
}

async function createVariant(
  contentImageId: string,
  platform: string,
  cropBox?: CropBox,
): Promise<ImageVariant> {
  const { data } = await httpClient.post<ImageVariant>(
    `/content-images/${contentImageId}/variants`,
    { platform, crop_box: cropBox ?? null },
  );
  return data;
}

export function useImageVariant() {
  return useMutation({
    mutationFn: ({
      contentImageId,
      platform,
      cropBox,
    }: {
      contentImageId: string;
      platform: string;
      cropBox?: CropBox;
    }) => createVariant(contentImageId, platform, cropBox),
    retry: (count, error) => {
      if (count >= 2) return false;
      const status = axios.isAxiosError(error) ? error.response?.status : undefined;
      return status === undefined || status >= 500;
    },
    retryDelay: (attempt) => Math.min(2000 * 2 ** attempt, 8000),
  });
}
