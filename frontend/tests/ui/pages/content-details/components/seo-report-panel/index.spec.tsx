import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { SeoReportPanel } from '@pages/content-details/components/seo-report-panel';
import type { SeoReport } from '@services/content/types';

describe('Component: SeoReportPanel', () => {
  it('renders the score', () => {
    const seo: SeoReport = { score: 87, issues: [] };
    render(<SeoReportPanel seo={seo} />);

    expect(screen.getByText('87')).toBeInTheDocument();
  });

  it('shows the no-issues message when there are no issues', () => {
    const seo: SeoReport = { score: 100, issues: [] };
    render(<SeoReportPanel seo={seo} />);

    expect(screen.getByText('No issues found.')).toBeInTheDocument();
  });

  it('lists each issue with its severity and message', () => {
    const seo: SeoReport = {
      score: 40,
      issues: [
        { severity: 'critical', code: 'no_h2', message: 'Article has no H2 sections.' },
        { severity: 'warning', code: 'meta_too_short', message: 'Meta description is too short.' },
        { severity: 'suggestion', code: 'no_lists', message: 'Article has no bullet or numbered lists.' },
      ],
    };
    render(<SeoReportPanel seo={seo} />);

    expect(screen.getByText('Article has no H2 sections.')).toBeInTheDocument();
    expect(screen.getByText('Meta description is too short.')).toBeInTheDocument();
    expect(screen.getByText('Article has no bullet or numbered lists.')).toBeInTheDocument();
    expect(screen.getByText('Critical')).toBeInTheDocument();
    expect(screen.getByText('Warning')).toBeInTheDocument();
    expect(screen.getByText('Suggestion')).toBeInTheDocument();
  });
});
