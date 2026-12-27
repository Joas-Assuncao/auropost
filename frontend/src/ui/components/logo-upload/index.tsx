import { useRef, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { getLogoUploadUrl, uploadLogoToS3 } from '@services/onboarding/step-1';
import { useUpdateWorkspace } from '@services/workspace/hooks/use-update-workspace';

interface LogoUploadProps {
  workspaceId: string;
  currentLogoUrl: string | null;
  logoStatus: string;
  onStatusChange?: () => void;
  disabled?: boolean;
}

export function LogoUpload({
  workspaceId,
  currentLogoUrl,
  logoStatus,
  onStatusChange,
  disabled,
}: LogoUploadProps) {
  const { t } = useTranslation('workspaces');
  const { t: tOnboarding } = useTranslation('onboarding');
  const inputRef = useRef<HTMLInputElement>(null);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const { update } = useUpdateWorkspace(workspaceId);

  const isProcessing = logoStatus === 'processing';

  async function handleFileChange(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;

    if (!['image/png', 'image/jpeg', 'image/svg+xml'].includes(file.type)) {
      setError(tOnboarding('step2Visual.logoTypeError'));
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      setError(tOnboarding('step2Visual.logoSizeError'));
      return;
    }

    setError(null);
    setUploading(true);

    try {
      const { upload_url, logo_url } = await getLogoUploadUrl({
        content_type: file.type,
        workspace_id: workspaceId,
      });
      await uploadLogoToS3(upload_url, file);
      await update({ logo_url });
      onStatusChange?.();
    } catch {
      setError(tOnboarding('step2Visual.logoUploadError'));
    } finally {
      setUploading(false);
      if (inputRef.current) inputRef.current.value = '';
    }
  }

  return (
    <div className="relative group inline-block">
      <button
        type="button"
        onClick={() => !uploading && !disabled && inputRef.current?.click()}
        disabled={uploading || disabled}
        aria-label={t('details.logo.editLogo')}
        className="relative block w-16 h-16 rounded-xl overflow-hidden border-2 border-outline-variant focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary cursor-pointer disabled:cursor-not-allowed"
      >
        {currentLogoUrl ? (
          <img
            src={currentLogoUrl}
            alt={t('details.logo.preview')}
            className="w-full h-full object-cover"
          />
        ) : (
          <div className="w-full h-full bg-surface-container-high flex items-center justify-center">
            <svg
              xmlns="http://www.w3.org/2000/svg"
              className="w-6 h-6 text-on-surface-variant"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
              strokeWidth={1.5}
            >
              <path strokeLinecap="round" strokeLinejoin="round" d="M2.25 15.75l5.159-5.159a2.25 2.25 0 013.182 0l5.159 5.159m-1.5-1.5l1.409-1.409a2.25 2.25 0 013.182 0l2.909 2.909M3 9.75h18M3 12.75h18M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
        )}

        <div className="absolute inset-0 bg-black/50 opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-center">
          {uploading ? (
            <span className="h-4 w-4 rounded-full border-2 border-white border-t-transparent animate-spin" />
          ) : (
            <svg
              xmlns="http://www.w3.org/2000/svg"
              className="w-5 h-5 text-white"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
              strokeWidth={2}
            >
              <path strokeLinecap="round" strokeLinejoin="round" d="M3 9a2 2 0 012-2h.93a2 2 0 001.664-.89l.812-1.22A2 2 0 0110.07 4h3.86a2 2 0 011.664.89l.812 1.22A2 2 0 0018.07 7H19a2 2 0 012 2v9a2 2 0 01-2 2H5a2 2 0 01-2-2V9z" />
              <path strokeLinecap="round" strokeLinejoin="round" d="M15 13a3 3 0 11-6 0 3 3 0 016 0z" />
            </svg>
          )}
        </div>

        {isProcessing && (
          <div className="absolute inset-0 bg-black/60 flex items-center justify-center">
            <span className="h-4 w-4 rounded-full border-2 border-white border-t-transparent animate-spin" />
          </div>
        )}
      </button>

      <input
        ref={inputRef}
        type="file"
        accept="image/png,image/jpeg,image/svg+xml"
        className="sr-only"
        onChange={handleFileChange}
        disabled={uploading || disabled}
      />

      {error && (
        <p className="absolute top-full mt-1 left-0 text-xs text-red-400 whitespace-nowrap" role="alert">
          {error}
        </p>
      )}
      {!error && (
        <p className="absolute top-full mt-1 left-0 text-xs text-on-surface-variant whitespace-nowrap">
          {t('details.logo.hint')}
        </p>
      )}
    </div>
  );
}
