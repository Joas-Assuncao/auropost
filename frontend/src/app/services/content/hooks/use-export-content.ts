import { useMutation } from '@tanstack/react-query';
import { contentService, type ExportFormat } from '@services/content';

function triggerDownload(blob: Blob, filename: string) {
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}

export function useExportContent(contentId: string) {
  const { mutateAsync, isPending } = useMutation<void, Error, ExportFormat>({
    mutationFn: async (format) => {
      const { blob, filename } = await contentService.exportContent(contentId, format);
      triggerDownload(blob, filename);
    },
  });

  return { exportContent: mutateAsync, isExporting: isPending };
}
