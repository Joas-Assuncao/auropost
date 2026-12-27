import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { I18nextProvider } from 'react-i18next';
import i18n from '@app/i18n';
import { ContentCover } from '@components/content-cover';

function renderCover(props: Partial<React.ComponentProps<typeof ContentCover>> = {}) {
  return render(
    <I18nextProvider i18n={i18n}>
      <ContentCover title="Test content" {...props} />
    </I18nextProvider>,
  );
}

describe('ContentCover', () => {
  it('renders the image when imageUrl is present', () => {
    renderCover({ imageUrl: 'https://example.com/img.jpg', medium: 'textual', contentType: 'blog_article' });

    const img = screen.getByRole('img');
    expect(img).toHaveAttribute('src', 'https://example.com/img.jpg');
    expect(screen.queryByText('article')).toBeNull();
  });

  it('renders the typographic cover with label and excerpt for textual content at lg size', () => {
    renderCover({
      medium: 'textual',
      contentType: 'blog_article',
      excerpt: 'How to reduce SaaS churn in five steps',
      size: 'lg',
    });

    expect(screen.getByText('How to reduce SaaS churn in five steps')).toBeInTheDocument();
    expect(screen.getAllByText('article').length).toBe(1);
    expect(screen.getByText(/artigo|article|artículo/i, { selector: 'span.tracking-widest' })).toBeInTheDocument();
  });

  it('renders only the glyph without label or excerpt at sm size', () => {
    renderCover({
      medium: 'textual',
      contentType: 'blog_article',
      excerpt: 'How to reduce SaaS churn',
      size: 'sm',
    });

    expect(screen.queryByText('How to reduce SaaS churn')).toBeNull();
    expect(screen.queryByText(/artigo|article|artículo/i, { selector: 'span.tracking-widest' })).toBeNull();
    expect(screen.getByText('article')).toBeInTheDocument();
  });

  it('renders the mail glyph for a hybrid email_campaign', () => {
    renderCover({ medium: 'hybrid', contentType: 'email_campaign', size: 'lg' });

    expect(screen.getByText('mail')).toBeInTheDocument();
  });

  it('renders the movie glyph for a hybrid video_script', () => {
    renderCover({ medium: 'hybrid', contentType: 'video_script', size: 'lg' });

    expect(screen.getByText('movie')).toBeInTheDocument();
  });

  it('renders a pulsing skeleton when visual content is generating', () => {
    renderCover({ medium: 'visual', contentType: 'single', status: 'generating' });

    expect(screen.getByRole('status')).toBeInTheDocument();
  });

  it('renders an unavailable placeholder when visual content generation failed', () => {
    renderCover({ medium: 'visual', contentType: 'single', status: 'failed', size: 'lg' });

    expect(screen.getByText(/imagem indisponível|image unavailable|imagen no disponible/i)).toBeInTheDocument();
  });

  it('renders a neutral placeholder without crashing when medium is unknown', () => {
    const { container } = renderCover({});

    expect(container.querySelector('img')).toBeNull();
    expect(screen.queryByText(/imagem indisponível|image unavailable/i)).toBeNull();
  });
});
