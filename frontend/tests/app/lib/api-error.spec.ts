import { describe, it, expect } from 'vitest';
import { parseApiError } from '@lib/api-error';

describe('Lib: parseApiError', () => {
  describe('structured detail', () => {
    it('extracts code and message', () => {
      // Arrange
      const error = {
        response: { data: { detail: { code: 'WORKSPACE_NOT_FOUND', message: 'workspace not found' } } },
      };

      // Act
      const result = parseApiError(error);

      // Assert
      expect(result.code).toBe('WORKSPACE_NOT_FOUND');
      expect(result.message).toBe('workspace not found');
    });

    it('collects the extra fields as params', () => {
      // Arrange
      const error = {
        response: {
          data: {
            detail: {
              code: 'QUOTA_EXCEEDED',
              message: 'quota exceeded',
              remaining: 0,
              quota: 6,
              is_trial: true,
              period_start: '2026-08-01',
            },
          },
        },
      };

      // Act
      const result = parseApiError(error);

      // Assert
      expect(result.params).toEqual({
        remaining: 0,
        quota: 6,
        is_trial: true,
        period_start: '2026-08-01',
      });
    });

    it('returns a null code when the detail object has no code', () => {
      // Arrange
      const error = { response: { data: { detail: { message: 'something' } } } };

      // Act
      const result = parseApiError(error);

      // Assert
      expect(result.code).toBeNull();
      expect(result.message).toBe('something');
    });
  });

  describe('legacy string detail', () => {
    it('uses the string as the message with no code', () => {
      // Arrange
      const error = { response: { data: { detail: 'content not found' } } };

      // Act
      const result = parseApiError(error);

      // Assert
      expect(result.code).toBeNull();
      expect(result.message).toBe('content not found');
      expect(result.params).toEqual({});
    });
  });

  describe('network error', () => {
    it('falls back to the error message when there is no response', () => {
      // Arrange
      const error = { message: 'Network Error' };

      // Act
      const result = parseApiError(error);

      // Assert
      expect(result.code).toBeNull();
      expect(result.message).toBe('Network Error');
    });
  });

  describe('unknown shapes', () => {
    it('returns empty fields for a non-object error', () => {
      // Arrange & Act
      const result = parseApiError('boom');

      // Assert
      expect(result).toEqual({ code: null, message: null, params: {} });
    });

    it('returns empty fields when the response has no usable data', () => {
      // Arrange & Act
      const result = parseApiError({ response: { data: null } });

      // Assert
      expect(result).toEqual({ code: null, message: null, params: {} });
    });

    it('returns empty fields when detail is missing', () => {
      // Arrange & Act
      const result = parseApiError({ response: { data: {} } });

      // Assert
      expect(result).toEqual({ code: null, message: null, params: {} });
    });
  });
});
