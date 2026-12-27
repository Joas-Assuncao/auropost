import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import { I18nextProvider } from 'react-i18next';
import i18n from '@app/i18n';
import { ExternalApprovalView } from '@pages/external-approval/view';
import type { ExternalApprovalPageModel } from '@pages/external-approval/model';

function renderView(overrides: Partial<ExternalApprovalPageModel> = {}) {
  const props: ExternalApprovalPageModel = {
    linkState: 'valid',
    preview: {
      content_title: 'Summer Campaign',
      content_caption: 'Discover our summer collection',
      thumbnail_url: 'https://example.com/img.jpg',
      platform: 'instagram',
      scheduled_at: '2026-05-10T15:00:00+00:00',
    },
    decision: null,
    isSubmitting: false,
    onDecide: vi.fn(),
    ...overrides,
  };

  return render(
    <I18nextProvider i18n={i18n}>
      <ExternalApprovalView {...props} />
    </I18nextProvider>,
  );
}

describe('Component: ExternalApprovalView', () => {
  it('renders the preview image when the content has a thumbnail', () => {
    renderView();

    expect(screen.getByRole('img')).toHaveAttribute('src', 'https://example.com/img.jpg');
  });

  it('renders a typographic cover with the format label for textual content', () => {
    renderView({
      preview: {
        content_title: 'Newsletter Draft',
        content_caption: 'This week in product updates',
        thumbnail_url: null,
        content_type: 'email_campaign',
        medium: 'hybrid',
        platform: 'instagram',
        scheduled_at: '2026-05-10T15:00:00+00:00',
      },
    });

    expect(screen.queryByRole('img')).not.toBeInTheDocument();
    expect(screen.getByText(/e-mail|correo/i, { selector: 'span.tracking-widest' })).toBeInTheDocument();
  });
});
