export type TourPlacement = 'top' | 'bottom' | 'left' | 'right'

export interface TourStep {
  id: string
  targetId: string
  titleKey: string
  descriptionKey: string
  placement: TourPlacement
  openSidebarOnMobile?: boolean
}
