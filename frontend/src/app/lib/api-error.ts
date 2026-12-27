import { useTranslation } from 'react-i18next';

export interface ParsedApiError {
  code: string | null;
  message: string | null;
  params: Record<string, unknown>;
}

interface StructuredDetail {
  code?: unknown;
  message?: unknown;
  [key: string]: unknown;
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}

/**
 * Normaliza as 4 formas de erro que chegam ao frontend:
 * - `detail` estruturado (`{code, message, ...params}`) — o contrato novo
 * - `detail` string do legado
 * - erro de rede (sem `response`)
 * - qualquer outra coisa desconhecida
 */
export function parseApiError(error: unknown): ParsedApiError {
  const empty: ParsedApiError = { code: null, message: null, params: {} };

  if (!isRecord(error)) return empty;

  const response = error.response;
  if (!isRecord(response)) {
    // Sem response: erro de rede/timeout do axios ou Error() puro.
    const message = typeof error.message === 'string' ? error.message : null;
    return { code: null, message, params: {} };
  }

  const data = response.data;
  if (!isRecord(data)) return empty;

  const detail = data.detail;

  if (typeof detail === 'string') {
    return { code: null, message: detail, params: {} };
  }

  if (isRecord(detail)) {
    const { code, message, ...params } = detail as StructuredDetail;
    return {
      code: typeof code === 'string' ? code : null,
      message: typeof message === 'string' ? message : null,
      params,
    };
  }

  return empty;
}

/**
 * Traduz o código do erro. Códigos desconhecidos caem automaticamente na
 * mensagem que o servidor mandou via `defaultValue` do i18next — nunca
 * some informação, mesmo sem tradução cadastrada.
 */
export function useApiErrorMessage() {
  const { t } = useTranslation('apiErrors');

  return (error: unknown): string => {
    const { code, message, params } = parseApiError(error);
    const fallback = message ?? t('fallback');

    if (!code) return fallback;

    // `code` vem do servidor em runtime — não dá para tipar como chave conhecida.
    // O `defaultValue` garante o fallback quando o código não tem tradução.
    return t(code as 'fallback', { ...params, defaultValue: fallback });
  };
}
