import { useRef, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { anchorImageService } from '@services/anchor-image';

interface AnchorImageUploadProps {
  workspaceId: string;
  currentImageUrl: string | null;
  currentDescription: string | null;
  anchorStatus: 'pending' | 'processing' | 'done' | 'failed';
  onStatusChange?: () => void;
  disabled?: boolean;
}

export function AnchorImageUpload({
  workspaceId,
  currentImageUrl,
  currentDescription,
  anchorStatus,
  onStatusChange,
  disabled,
}: AnchorImageUploadProps) {
  const { t } = useTranslation('workspaces');
  const inputRef = useRef<HTMLInputElement>(null);
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [descriptionOpen, setDescriptionOpen] = useState(false);

  async function handleFileChange(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;

    if (!['image/png', 'image/jpeg'].includes(file.type)) {
      setError(t('edit.anchorImage.errorType'));
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      setError(t('edit.anchorImage.errorSize'));
      return;
    }

    setError(null);
    setUploading(true);
    setUploadProgress(0);

    try {
      const { upload_url, anchor_url } = await anchorImageService.getUploadUrl(workspaceId, file.type);

      await uploadToS3(upload_url, file, (pct) => setUploadProgress(pct));

      await anchorImageService.confirmUpload(workspaceId, anchor_url);
      onStatusChange?.();
    } catch {
      setError(t('edit.anchorImage.errorUpload'));
    } finally {
      setUploading(false);
      setUploadProgress(null);
      if (inputRef.current) inputRef.current.value = '';
    }
  }

  async function handleDelete() {
    setError(null);
    try {
      await anchorImageService.deleteAnchor(workspaceId);
      onStatusChange?.();
    } catch {
      setError(t('edit.anchorImage.errorDelete'));
    }
  }

  const isProcessing = anchorStatus === 'processing';
  const isDone = anchorStatus === 'done';
  const isFailed = anchorStatus === 'failed';
  const hasAnchor = !!currentImageUrl;

  return (
    <div className="space-y-3">
      <div>
        <p className="text-sm font-medium text-on-surface">{t('edit.anchorImage.title')}</p>
        <p className="text-xs text-on-surface-variant mt-0.5">{t('edit.anchorImage.hint')}</p>
      </div>

      {hasAnchor && (
        <div className="flex items-start gap-3">
          <img
            src={currentImageUrl!}
            alt={t('edit.anchorImage.previewAlt')}
            className="w-16 h-16 rounded-lg object-cover border border-outline-variant/30 shrink-0"
          />
          <div className="flex-1 min-w-0">
            {isProcessing && (
              <div className="flex items-center gap-2 text-xs text-on-surface-variant" aria-live="polite">
                <span className="h-3 w-3 rounded-full border-2 border-primary border-t-transparent animate-spin shrink-0" />
                {t('edit.anchorImage.analyzing')}
              </div>
            )}
            {isDone && currentDescription && (
              <div>
                <button
                  type="button"
                  onClick={() => setDescriptionOpen((o) => !o)}
                  className="text-xs text-primary hover:underline"
                >
                  {descriptionOpen ? t('edit.anchorImage.hideDescription') : t('edit.anchorImage.showDescription')}
                </button>
                {descriptionOpen && (
                  <p className="mt-1 text-xs text-on-surface-variant bg-surface-container-low rounded-lg px-3 py-2 leading-relaxed">
                    {currentDescription}
                  </p>
                )}
              </div>
            )}
            {isFailed && (
              <p className="text-xs text-red-400" aria-live="polite">{t('edit.anchorImage.failed')}</p>
            )}
          </div>
        </div>
      )}

      {error && (
        <p className="text-xs text-red-400" role="alert">{error}</p>
      )}

      {uploadProgress !== null && uploadProgress < 100 && (
        <div className="h-1.5 bg-surface-container-highest rounded-full overflow-hidden">
          <div className="h-full bg-primary transition-all" style={{ width: `${uploadProgress}%` }} />
        </div>
      )}

      <div className="flex gap-2">
        <label
          className={[
            'inline-flex items-center gap-1.5 cursor-pointer rounded-lg border px-3 py-1.5 text-xs font-medium transition-colors',
            uploading || disabled
              ? 'opacity-50 cursor-not-allowed border-outline-variant text-on-surface-variant'
              : 'border-outline-variant text-on-surface hover:border-primary hover:text-primary',
          ].join(' ')}
        >
          <input
            ref={inputRef}
            type="file"
            accept="image/png,image/jpeg"
            className="sr-only"
            onChange={handleFileChange}
            disabled={uploading || disabled}
          />
          {uploading ? t('edit.anchorImage.uploading') : hasAnchor ? t('edit.anchorImage.replace') : t('edit.anchorImage.upload')}
        </label>

        {hasAnchor && !uploading && (
          <button
            type="button"
            onClick={handleDelete}
            disabled={disabled}
            className="rounded-lg border border-outline-variant px-3 py-1.5 text-xs font-medium text-red-400 hover:border-red-400 transition-colors disabled:opacity-50"
          >
            {t('edit.anchorImage.remove')}
          </button>
        )}
      </div>
    </div>
  );
}

async function uploadToS3(
  url: string,
  file: File,
  onProgress: (pct: number) => void,
): Promise<void> {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest();
    xhr.open('PUT', url);
    xhr.setRequestHeader('Content-Type', file.type);
    xhr.upload.onprogress = (e) => {
      if (e.lengthComputable) onProgress(Math.round((e.loaded / e.total) * 100));
    };
    xhr.onload = () => (xhr.status < 300 ? resolve() : reject(new Error(`S3 upload failed: ${xhr.status}`)));
    xhr.onerror = () => reject(new Error('S3 upload network error'));
    xhr.send(file);
  });
}
