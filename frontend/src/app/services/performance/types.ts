export interface TopPost {
  concept: string;
  visual_format: string | null;
  post_type: string | null;
  engagement_rate: number;
  reach: number;
  weekday: string | null;
}

export interface FormatBreakdown {
  n: number;
  avg_er: number;
}

export interface PerformanceOverview {
  has_data: boolean;
  sample_size: number;
  avg_engagement_rate?: number;
  avg_reach?: number;
  best_format?: string | null;
  top_posts: TopPost[];
  by_visual_format?: Record<string, FormatBreakdown>;
}
