import { describe, it, expect, beforeEach } from 'vitest';
import { getTourState, setTourCompleted, clearTourState } from '@services/tour/storage';

describe('tour storage', () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it('returns null when no tour state has been stored', () => {
    expect(getTourState()).toBeNull();
  });

  it('persists completed state after setTourCompleted', () => {
    setTourCompleted();

    const state = getTourState();

    expect(state?.completed).toBe(true);
  });

  it('removes the stored state after clearTourState', () => {
    setTourCompleted();
    clearTourState();

    expect(getTourState()).toBeNull();
  });
});
