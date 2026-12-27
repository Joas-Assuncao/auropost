import type { TourPlacement } from './types'

export interface Rect {
  top: number
  left: number
  width: number
  height: number
}

export interface Viewport {
  width: number
  height: number
}

export interface TooltipSize {
  width: number
  height: number
}

export interface TooltipPosition {
  top: number
  left: number
  placement: TourPlacement
}

const GAP = 12
const MARGIN = 8

const OPPOSITE: Record<TourPlacement, TourPlacement> = {
  top: 'bottom',
  bottom: 'top',
  left: 'right',
  right: 'left',
}

function fits(placement: TourPlacement, target: Rect, tooltip: TooltipSize, viewport: Viewport): boolean {
  switch (placement) {
    case 'top':
      return target.top - GAP - tooltip.height >= 0
    case 'bottom':
      return target.top + target.height + GAP + tooltip.height <= viewport.height
    case 'left':
      return target.left - GAP - tooltip.width >= 0
    case 'right':
      return target.left + target.width + GAP + tooltip.width <= viewport.width
  }
}

function place(placement: TourPlacement, target: Rect, tooltip: TooltipSize): { top: number; left: number } {
  switch (placement) {
    case 'top':
      return {
        top: target.top - GAP - tooltip.height,
        left: target.left + target.width / 2 - tooltip.width / 2,
      }
    case 'bottom':
      return {
        top: target.top + target.height + GAP,
        left: target.left + target.width / 2 - tooltip.width / 2,
      }
    case 'left':
      return {
        top: target.top + target.height / 2 - tooltip.height / 2,
        left: target.left - GAP - tooltip.width,
      }
    case 'right':
      return {
        top: target.top + target.height / 2 - tooltip.height / 2,
        left: target.left + target.width + GAP,
      }
  }
}

export function computeTooltipPosition(
  target: Rect,
  preferredPlacement: TourPlacement,
  tooltip: TooltipSize,
  viewport: Viewport,
): TooltipPosition {
  const placement = fits(preferredPlacement, target, tooltip, viewport)
    ? preferredPlacement
    : fits(OPPOSITE[preferredPlacement], target, tooltip, viewport)
      ? OPPOSITE[preferredPlacement]
      : preferredPlacement

  const { top, left } = place(placement, target, tooltip)

  return {
    top: clamp(top, MARGIN, viewport.height - tooltip.height - MARGIN),
    left: clamp(left, MARGIN, viewport.width - tooltip.width - MARGIN),
    placement,
  }
}

function clamp(value: number, min: number, max: number): number {
  if (max < min) return min
  return Math.min(Math.max(value, min), max)
}
