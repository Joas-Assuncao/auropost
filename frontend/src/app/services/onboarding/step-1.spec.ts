import { describe, it, expect, vi, beforeEach } from 'vitest';
import { uploadLogoToS3 } from './step-1';

describe('uploadLogoToS3', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it('throws when S3 returns a non-2xx response', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: false,
        status: 403,
      }),
    );

    const file = new File(['content'], 'logo.png', { type: 'image/png' });

    await expect(uploadLogoToS3('https://s3.example.com/upload', file)).rejects.toThrow(
      'S3 upload failed: 403',
    );
  });

  it('resolves when S3 returns a 200 response', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: true,
        status: 200,
      }),
    );

    const file = new File(['content'], 'logo.svg', { type: 'image/svg+xml' });

    await expect(uploadLogoToS3('https://s3.example.com/upload', file)).resolves.toBeUndefined();
  });

  it('calls fetch with correct method and headers', async () => {
    const fetchMock = vi.fn().mockResolvedValue({ ok: true, status: 200 });
    vi.stubGlobal('fetch', fetchMock);

    const file = new File(['svg-content'], 'logo.svg', { type: 'image/svg+xml' });
    await uploadLogoToS3('https://s3.example.com/put-url', file);

    expect(fetchMock).toHaveBeenCalledWith('https://s3.example.com/put-url', {
      method: 'PUT',
      headers: { 'Content-Type': 'image/svg+xml' },
      body: file,
    });
  });
});
