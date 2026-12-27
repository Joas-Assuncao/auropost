import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { StatusPill } from '@components/status-pill';

describe('StatusPill', () => {
  it('renders the given label', () => {
    render(<StatusPill label="Draft" colorClass="bg-blue-500/15 text-blue-400" />);

    expect(screen.getByText('Draft')).toBeInTheDocument();
  });

  it('applies the given color classes', () => {
    render(<StatusPill label="Draft" colorClass="bg-blue-500/15 text-blue-400" />);

    expect(screen.getByText('Draft')).toHaveClass('bg-blue-500/15', 'text-blue-400');
  });
});
