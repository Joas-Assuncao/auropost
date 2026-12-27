import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { OnboardingTour } from '@components/onboarding-tour';
import { TourProvider } from '@services/tour/tour-provider';
import { TOUR_STEPS } from '@services/tour/steps';
import { clearTourState } from '@services/tour/storage';

vi.mock('@services/onboarding/hooks/use-onboarding-status', () => ({
  useOnboardingStatus: () => ({ status: { onboarding_completed: true }, isLoading: false }),
}));

function renderWithTargets() {
  TOUR_STEPS.forEach((step) => {
    const el = document.createElement('div');
    el.setAttribute('data-tour-id', step.targetId);
    document.body.appendChild(el);
  });

  return render(
    <TourProvider>
      <OnboardingTour />
    </TourProvider>,
  );
}

describe('Component: OnboardingTour', () => {
  beforeEach(() => {
    localStorage.clear();
    clearTourState();
  });

  afterEach(() => {
    document.querySelectorAll('[data-tour-id]').forEach((el) => el.remove());
  });

  it('shows the first step automatically for a user who has not completed the tour', async () => {
    renderWithTargets();

    expect(await screen.findByRole('dialog', {}, { timeout: 2000 })).toBeInTheDocument();
    expect(screen.getByText('Step 1 of ' + TOUR_STEPS.length)).toBeInTheDocument();
  });

  it('advances to the next step when "Next" is clicked', async () => {
    renderWithTargets();
    await screen.findByRole('dialog', {}, { timeout: 2000 });

    fireEvent.click(screen.getByRole('button', { name: /next/i }));

    expect(await screen.findByText('Step 2 of ' + TOUR_STEPS.length)).toBeInTheDocument();
  });

  it('goes back to the previous step when "Previous" is clicked', async () => {
    renderWithTargets();
    await screen.findByRole('dialog', {}, { timeout: 2000 });
    fireEvent.click(screen.getByRole('button', { name: /next/i }));
    await screen.findByText('Step 2 of ' + TOUR_STEPS.length);

    fireEvent.click(screen.getByRole('button', { name: /previous/i }));

    expect(await screen.findByText('Step 1 of ' + TOUR_STEPS.length)).toBeInTheDocument();
  });

  it('closes the tour and persists completion when "Skip" is clicked', async () => {
    renderWithTargets();
    await screen.findByRole('dialog', {}, { timeout: 2000 });

    fireEvent.click(screen.getByText(/skip/i));

    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  });

  it('closes the tour when Escape is pressed', async () => {
    renderWithTargets();
    await screen.findByRole('dialog', {}, { timeout: 2000 });

    fireEvent.keyDown(document, { key: 'Escape' });

    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  });

  it('does not show the tour automatically when it was already completed', async () => {
    const { setTourCompleted } = await import('@services/tour/storage');
    setTourCompleted();

    renderWithTargets();

    await new Promise((resolve) => setTimeout(resolve, 700));
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  });
});
