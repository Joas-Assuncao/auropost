import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { TrialLimitModalView } from '@components/trial-limit-modal/view';
import type { TrialLimitModalModel } from '@components/trial-limit-modal/model';

function buildModel(overrides: Partial<TrialLimitModalModel> = {}): TrialLimitModalModel {
  return {
    isOpen: true,
    isPending: false,
    isCreatingPortal: false,
    paymentFailed: false,
    close: vi.fn(),
    confirmEndTrial: vi.fn(),
    openBillingPortal: vi.fn(),
    ...overrides,
  };
}

describe('Component: TrialLimitModalView', () => {
  it('does not render content when closed', () => {
    // Arrange & Act
    render(<TrialLimitModalView model={buildModel({ isOpen: false })} />);

    // Assert
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  });

  it('shows the trial limit explanation when open', () => {
    // Arrange & Act
    render(<TrialLimitModalView model={buildModel()} />);

    // Assert
    expect(screen.getByRole('dialog')).toBeInTheDocument();
  });

  it('calls confirmEndTrial when the confirm button is clicked', () => {
    // Arrange
    const confirmEndTrial = vi.fn();
    render(<TrialLimitModalView model={buildModel({ confirmEndTrial })} />);

    // Act
    fireEvent.click(screen.getByRole('button', { name: /end trial and continue/i }));

    // Assert
    expect(confirmEndTrial).toHaveBeenCalledTimes(1);
  });

  it('calls close when the cancel button is clicked', () => {
    // Arrange
    const close = vi.fn();
    render(<TrialLimitModalView model={buildModel({ close })} />);

    // Act
    fireEvent.click(screen.getByRole('button', { name: /not now/i }));

    // Assert
    expect(close).toHaveBeenCalledTimes(1);
  });

  it('disables the confirm button while pending', () => {
    // Arrange & Act
    render(<TrialLimitModalView model={buildModel({ isPending: true })} />);

    // Assert
    expect(screen.getByRole('button', { name: /processing/i })).toBeDisabled();
  });

  it('shows the payment failed view and lets the user open the billing portal', () => {
    // Arrange
    const openBillingPortal = vi.fn();
    render(<TrialLimitModalView model={buildModel({ paymentFailed: true, openBillingPortal })} />);

    // Act
    fireEvent.click(screen.getByRole('button', { name: /manage payment/i }));

    // Assert
    expect(openBillingPortal).toHaveBeenCalledTimes(1);
  });
});
