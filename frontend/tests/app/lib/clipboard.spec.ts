import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { copyHtml, copyText } from '@lib/clipboard';

const HTML = '<html><body><h1>Olá</h1></body></html>';
const PLAIN = 'Olá';

describe('lib: clipboard', () => {
  const originalClipboard = navigator.clipboard;
  const originalClipboardItem = globalThis.ClipboardItem;

  afterEach(() => {
    Object.defineProperty(navigator, 'clipboard', {
      value: originalClipboard,
      configurable: true,
      writable: true,
    });
    globalThis.ClipboardItem = originalClipboardItem;
    vi.restoreAllMocks();
  });

  describe('copyText', () => {
    it('uses navigator.clipboard.writeText when available', async () => {
      // Arrange
      const writeText = vi.fn().mockResolvedValue(undefined);
      Object.defineProperty(navigator, 'clipboard', {
        value: { writeText },
        configurable: true,
        writable: true,
      });

      // Act
      await copyText('hello');

      // Assert
      expect(writeText).toHaveBeenCalledWith('hello');
    });

    it('falls back to execCommand when clipboard API is unavailable', async () => {
      // Arrange
      Object.defineProperty(navigator, 'clipboard', {
        value: undefined,
        configurable: true,
        writable: true,
      });
      const execCommand = vi.fn().mockReturnValue(true);
      document.execCommand = execCommand;

      // Act
      await copyText('hello');

      // Assert
      expect(execCommand).toHaveBeenCalledWith('copy');
    });

    it('removes the temporary node after the fallback copy', async () => {
      // Arrange
      Object.defineProperty(navigator, 'clipboard', {
        value: undefined,
        configurable: true,
        writable: true,
      });
      document.execCommand = vi.fn().mockReturnValue(true);
      const initialChildCount = document.body.childElementCount;

      // Act
      await copyText('hello');

      // Assert
      expect(document.body.childElementCount).toBe(initialChildCount);
    });
  });

  describe('copyHtml', () => {
    beforeEach(() => {
      class FakeClipboardItem {
        constructor(public readonly items: Record<string, Blob>) {}
      }
      globalThis.ClipboardItem = FakeClipboardItem as unknown as typeof ClipboardItem;
    });

    it('writes both text/html and text/plain flavors', async () => {
      // Arrange
      const write = vi.fn().mockResolvedValue(undefined);
      Object.defineProperty(navigator, 'clipboard', {
        value: { write },
        configurable: true,
        writable: true,
      });

      // Act
      await copyHtml(HTML, PLAIN);

      // Assert
      expect(write).toHaveBeenCalledTimes(1);
      const [[items]] = write.mock.calls;
      const flavors = (items[0] as unknown as { items: Record<string, Blob> }).items;
      expect(Object.keys(flavors)).toEqual(['text/html', 'text/plain']);
    });

    it('falls back to execCommand when ClipboardItem is unsupported', async () => {
      // Arrange
      globalThis.ClipboardItem = undefined as unknown as typeof ClipboardItem;
      Object.defineProperty(navigator, 'clipboard', {
        value: undefined,
        configurable: true,
        writable: true,
      });
      const execCommand = vi.fn().mockReturnValue(true);
      document.execCommand = execCommand;

      // Act
      await copyHtml(HTML, PLAIN);

      // Assert
      expect(execCommand).toHaveBeenCalledWith('copy');
    });

    it('propagates clipboard write failures', async () => {
      // Arrange
      const write = vi.fn().mockRejectedValue(new Error('denied'));
      Object.defineProperty(navigator, 'clipboard', {
        value: { write },
        configurable: true,
        writable: true,
      });

      // Act & Assert
      await expect(copyHtml(HTML, PLAIN)).rejects.toThrow('denied');
    });
  });
});
