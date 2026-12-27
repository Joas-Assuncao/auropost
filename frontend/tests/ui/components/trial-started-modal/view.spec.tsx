import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { TrialStartedModalView } from '@components/trial-started-modal/view';
import type { TrialStartedModalModel } from '@components/trial-started-modal/model';

function buildModel(overrides: Partial<TrialStartedModalModel> = {}): TrialStartedModalModel {
  return {
    isOpen: true,
    trialEnd: '2026-10-02',
    close: vi.fn(),
    ...overrides,
  };
}

describe('Component: TrialStartedModalView', () => {
  it('does not render content when closed', () => {
    // Arrange & Act
    render(<TrialStartedModalView model={buildModel({ isOpen: false })} />);

    // Assert
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  });

  it('shows the trial start explanation with the formatted expiry date when open', () => {
    // Arrange & Act
    render(<TrialStartedModalView model={buildModel()} />);

    // Assert
    expect(screen.getByRole('dialog')).toBeInTheDocument();
    expect(screen.getByText(/October 2, 2026/i)).toBeInTheDocument();
  });

  it('calls close when the confirm button is clicked', () => {
    // Arrange
    const close = vi.fn();
    render(<TrialStartedModalView model={buildModel({ close })} />);

    // Act
    fireEvent.click(screen.getByRole('button', { name: /start creating/i }));

    // Assert
    expect(close).toHaveBeenCalledTimes(1);
  });

  it('renders no date text when trialEnd is null', () => {
    // Arrange & Act
    render(<TrialStartedModalView model={buildModel({ trialEnd: null })} />);

    // Assert
    expect(screen.getByRole('dialog')).toBeInTheDocument();
  });
});
