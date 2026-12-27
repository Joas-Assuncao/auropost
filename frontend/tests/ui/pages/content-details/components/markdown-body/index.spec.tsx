import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { MarkdownBody } from '@pages/content-details/components/markdown-body';

describe('Component: MarkdownBody', () => {
  it('renders headings at the correct level', () => {
    render(<MarkdownBody markdown={'## Section title'} />);

    expect(screen.getByRole('heading', { level: 2, name: 'Section title' })).toBeInTheDocument();
  });

  it('renders paragraphs as text', () => {
    render(<MarkdownBody markdown={'Just a plain paragraph.'} />);

    expect(screen.getByText('Just a plain paragraph.')).toBeInTheDocument();
  });

  it('renders bold and italic inline markup', () => {
    render(<MarkdownBody markdown={'Some **bold** and *italic* text.'} />);

    expect(screen.getByText('bold', { selector: 'strong' })).toBeInTheDocument();
    expect(screen.getByText('italic', { selector: 'em' })).toBeInTheDocument();
  });

  it('renders links with href', () => {
    render(<MarkdownBody markdown={'Check [this link](https://example.com).'} />);

    const link = screen.getByRole('link', { name: 'this link' });
    expect(link).toHaveAttribute('href', 'https://example.com');
  });

  it('groups consecutive list items into a single list', () => {
    render(<MarkdownBody markdown={'- item one\n- item two\n- item three'} />);

    const list = screen.getByRole('list');
    expect(list.querySelectorAll('li')).toHaveLength(3);
  });

  it('does not interpret raw HTML in the markdown as markup', () => {
    render(<MarkdownBody markdown={'<script>alert(1)</script>'} />);

    expect(screen.getByText('<script>alert(1)</script>')).toBeInTheDocument();
    expect(document.querySelector('script')).not.toBeInTheDocument();
  });
});
