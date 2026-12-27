import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { I18nextProvider } from 'react-i18next';
import i18n from '@app/i18n';
import { ContentRow } from '@components/content-row';

function renderRow(props: Partial<React.ComponentProps<typeof ContentRow>> = {}) {
  return render(
    <I18nextProvider i18n={i18n}>
      <ContentRow title="Scheduled post" coverClassName="h-16 w-16" {...props} />
    </I18nextProvider>,
  );
}

describe('ContentRow', () => {
  it('renders the title', () => {
    renderRow();

    expect(screen.getByText('Scheduled post')).toBeInTheDocument();
  });

  it('renders the subtitle slot when provided', () => {
    renderRow({ subtitle: <span>instagram · Jan 1</span> });

    expect(screen.getByText('instagram · Jan 1')).toBeInTheDocument();
  });

  it('renders the status slot when provided', () => {
    renderRow({ status: <span>Scheduled</span> });

    expect(screen.getByText('Scheduled')).toBeInTheDocument();
  });

  it('renders a textual cover when medium is textual', () => {
    renderRow({ medium: 'textual', contentType: 'email_campaign' });

    expect(screen.getByText(/e-mail|correo/i)).toBeInTheDocument();
  });
});
