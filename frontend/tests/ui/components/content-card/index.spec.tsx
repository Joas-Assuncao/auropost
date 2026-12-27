import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { I18nextProvider } from 'react-i18next';
import i18n from '@app/i18n';
import { ContentCard } from '@components/content-card';

function renderCard(props: Partial<React.ComponentProps<typeof ContentCard>> = {}) {
  return render(
    <I18nextProvider i18n={i18n}>
      <ContentCard title="My post" coverClassName="h-32" {...props} />
    </I18nextProvider>,
  );
}

describe('ContentCard', () => {
  it('renders the title', () => {
    renderCard();

    expect(screen.getByText('My post')).toBeInTheDocument();
  });

  it('renders the excerpt when provided', () => {
    renderCard({ excerpt: 'A short preview of the content' });

    expect(screen.getByText('A short preview of the content')).toBeInTheDocument();
  });

  it('does not render an excerpt paragraph when excerpt is absent', () => {
    const { container } = renderCard({ excerpt: null });

    expect(container.querySelectorAll('p').length).toBe(0);
  });

  it('renders the status slot when provided', () => {
    renderCard({ status: <span>Draft</span> });

    expect(screen.getByText('Draft')).toBeInTheDocument();
  });

  it('renders the footer slot when provided', () => {
    renderCard({ footer: <span>Jan 1, 2026</span> });

    expect(screen.getByText('Jan 1, 2026')).toBeInTheDocument();
  });

  it('renders a textual cover when medium is textual', () => {
    renderCard({ medium: 'textual', contentType: 'blog_article', excerpt: 'Excerpt text' });

    expect(screen.getByText(/artigo|article|artículo/i, { selector: 'span.tracking-widest' })).toBeInTheDocument();
  });
});
