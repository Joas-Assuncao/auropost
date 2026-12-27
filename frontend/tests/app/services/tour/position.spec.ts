import { describe, it, expect } from 'vitest';
import { computeTooltipPosition } from '@services/tour/position';

const VIEWPORT = { width: 1024, height: 768 };
const TOOLTIP = { width: 320, height: 180 };

describe('computeTooltipPosition', () => {
  it('places the tooltip below the target when bottom placement fits', () => {
    const target = { top: 100, left: 100, width: 50, height: 50 };

    const result = computeTooltipPosition(target, 'bottom', TOOLTIP, VIEWPORT);

    expect(result.placement).toBe('bottom');
    expect(result.top).toBe(100 + 50 + 12);
  });

  it('flips to top when bottom placement does not fit near the bottom edge', () => {
    const target = { top: 700, left: 100, width: 50, height: 50 };

    const result = computeTooltipPosition(target, 'bottom', TOOLTIP, VIEWPORT);

    expect(result.placement).toBe('top');
    expect(result.top).toBe(700 - 12 - TOOLTIP.height);
  });

  it('flips to right when left placement does not fit near the left edge', () => {
    const target = { top: 300, left: 10, width: 50, height: 50 };

    const result = computeTooltipPosition(target, 'left', TOOLTIP, VIEWPORT);

    expect(result.placement).toBe('right');
  });

  it('clamps horizontal position so the tooltip stays within the viewport', () => {
    const target = { top: 300, left: 0, width: 20, height: 20 };

    const result = computeTooltipPosition(target, 'top', TOOLTIP, VIEWPORT);

    expect(result.left).toBeGreaterThanOrEqual(8);
    expect(result.left + TOOLTIP.width).toBeLessThanOrEqual(VIEWPORT.width);
  });

  it('falls back to the preferred placement when neither side fits', () => {
    const target = { top: 0, left: 0, width: 5000, height: 5000 };

    const result = computeTooltipPosition(target, 'right', TOOLTIP, VIEWPORT);

    expect(result.placement).toBe('right');
  });
});
