import { useCallback, useEffect, useRef, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { cn } from '@lib/cn';
import type { IIdeaReferenceFile } from '@app/entities/idea.entity';

interface IdeaDropzoneProps {
  pendingFiles: File[];
  uploadedFiles: IIdeaReferenceFile[];
  uploadingFileNames: Set<string>;
  onFilesAdded: (files: File[]) => void;
  onRemovePending: (index: number) => void;
  onRemoveUploaded: (fileId: string) => void;
  totalCount: number;
  disabled?: boolean;
  error?: string | null;
}

function FileIcon() {
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      width="20"
      height="20"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      className="text-on-surface-variant shrink-0"
    >
      <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
      <polyline points="14 2 14 8 20 8" />
    </svg>
  );
}

function UploadIcon() {
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      width="28"
      height="28"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.5"
      strokeLinecap="round"
      strokeLinejoin="round"
      className="text-on-surface-variant"
    >
      <polyline points="16 16 12 12 8 16" />
      <line x1="12" y1="12" x2="12" y2="21" />
      <path d="M20.39 18.39A5 5 0 0 0 18 9h-1.26A8 8 0 1 0 3 16.3" />
    </svg>
  );
}

function RemoveIcon() {
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      width="14"
      height="14"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <line x1="18" y1="6" x2="6" y2="18" />
      <line x1="6" y1="6" x2="18" y2="18" />
    </svg>
  );
}

function Spinner() {
  return (
    <svg
      className="animate-spin text-primary shrink-0"
      xmlns="http://www.w3.org/2000/svg"
      width="16"
      height="16"
      fill="none"
      viewBox="0 0 24 24"
    >
      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
      <path
        className="opacity-75"
        fill="currentColor"
        d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"
      />
    </svg>
  );
}

function formatFileSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export function IdeaDropzone({
  pendingFiles,
  uploadedFiles,
  uploadingFileNames,
  onFilesAdded,
  onRemovePending,
  onRemoveUploaded,
  totalCount,
  disabled,
  error,
}: IdeaDropzoneProps) {
  const { t } = useTranslation('idea-bank');
  const inputRef = useRef<HTMLInputElement>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [previews, setPreviews] = useState<string[]>([]);

  const maxReached = totalCount >= 5;
  const canAdd = !maxReached && !disabled;

  // Build object URL previews for local pending files
  useEffect(() => {
    const urls = pendingFiles.map((f) =>
      f.type.startsWith('image/') ? URL.createObjectURL(f) : '',
    );
    setPreviews(urls);
    return () => {
      urls.forEach((url) => {
        if (url) URL.revokeObjectURL(url);
      });
    };
  }, [pendingFiles]);

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setIsDragging(false);
      if (!canAdd) return;
      const dropped = Array.from(e.dataTransfer.files);
      onFilesAdded(dropped);
    },
    [canAdd, onFilesAdded],
  );

  const handleDragOver = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      if (canAdd) setIsDragging(true);
    },
    [canAdd],
  );

  const handleDragLeave = useCallback(() => setIsDragging(false), []);

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selected = Array.from(e.target.files ?? []);
    onFilesAdded(selected);
    e.target.value = '';
  };

  const hasFiles = pendingFiles.length > 0 || uploadedFiles.length > 0;

  return (
    <div className="space-y-2">
      <p className="block text-[0.6875rem] font-bold text-on-surface-variant uppercase tracking-wider ml-1">
        {t('form.files.label')}
      </p>

      {/* Drop zone */}
      {canAdd && (
        <div
          role="button"
          tabIndex={0}
          onDrop={handleDrop}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onClick={() => inputRef.current?.click()}
          onKeyDown={(e) => {
            if (e.key === 'Enter' || e.key === ' ') inputRef.current?.click();
          }}
          className={cn(
            'flex flex-col items-center justify-center gap-2 rounded-lg border-2 border-dashed px-4 py-6 cursor-pointer select-none transition-colors',
            isDragging
              ? 'border-primary bg-primary/5'
              : 'border-outline-variant hover:border-primary/40',
          )}
        >
          <UploadIcon />
          <p className="text-sm text-on-surface-variant text-center">
            {isDragging ? t('form.files.dropActive') : t('form.files.dropHere')}
          </p>
          <p className="text-[0.75rem] text-on-surface-variant/60 text-center">
            {t('form.files.hint')}
          </p>
        </div>
      )}

      <input
        ref={inputRef}
        type="file"
        accept="image/png,image/jpeg,application/pdf"
        multiple
        className="hidden"
        onChange={handleInputChange}
        disabled={!canAdd}
      />

      {/* File list */}
      {hasFiles && (
        <ul className="space-y-2 mt-2">
          {/* Already uploaded files */}
          {uploadedFiles.map((f) => {
            const isUploading = uploadingFileNames.has(f.fileName);
            return (
              <li
                key={f.id}
                className="flex items-center gap-3 rounded-lg border border-outline-variant bg-surface-container-low px-3 py-2"
              >
                {f.fileType.startsWith('image/') && f.signedUrl ? (
                  <img
                    src={f.signedUrl}
                    alt={f.fileName}
                    className="h-10 w-10 rounded object-cover shrink-0"
                  />
                ) : (
                  <FileIcon />
                )}
                <div className="flex-1 min-w-0">
                  <p className="text-sm text-on-surface truncate">{f.fileName}</p>
                  <p className="text-xs text-on-surface-variant">
                    {formatFileSize(f.fileSize)}
                  </p>
                </div>
                {isUploading ? (
                  <Spinner />
                ) : (
                  <button
                    type="button"
                    onClick={() => onRemoveUploaded(f.id)}
                    disabled={disabled}
                    aria-label={t('form.files.remove')}
                    className="text-on-surface-variant hover:text-red-400 transition-colors disabled:opacity-40 shrink-0"
                  >
                    <RemoveIcon />
                  </button>
                )}
              </li>
            );
          })}

          {/* Pending (local, not yet uploaded) files */}
          {pendingFiles.map((f, i) => {
            const preview = previews[i];
            const isUploading = uploadingFileNames.has(f.name);
            return (
              <li
                key={`${f.name}-${i}`}
                className="flex items-center gap-3 rounded-lg border border-outline-variant bg-surface-container-low px-3 py-2"
              >
                {preview ? (
                  <img
                    src={preview}
                    alt={f.name}
                    className="h-10 w-10 rounded object-cover shrink-0"
                  />
                ) : (
                  <FileIcon />
                )}
                <div className="flex-1 min-w-0">
                  <p className="text-sm text-on-surface truncate">{f.name}</p>
                  <p className="text-xs text-on-surface-variant">
                    {formatFileSize(f.size)}
                    {isUploading && (
                      <span className="ml-2 text-primary">{t('form.files.uploading')}</span>
                    )}
                  </p>
                </div>
                {isUploading ? (
                  <Spinner />
                ) : (
                  <button
                    type="button"
                    onClick={() => onRemovePending(i)}
                    disabled={disabled}
                    aria-label={t('form.files.remove')}
                    className="text-on-surface-variant hover:text-red-400 transition-colors disabled:opacity-40 shrink-0"
                  >
                    <RemoveIcon />
                  </button>
                )}
              </li>
            );
          })}
        </ul>
      )}

      {maxReached && (
        <p className="text-xs text-on-surface-variant">{t('form.files.limitReached')}</p>
      )}

      {error && (
        <p className="text-xs text-red-400" role="alert">
          {error}
        </p>
      )}
    </div>
  );
}
