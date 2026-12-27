import { useNavigate } from '@tanstack/react-router';
import { usePerformanceOverview } from '@services/performance/hooks/use-performance-overview';

export function useWorkspacePerformancePageModel(workspaceId: string) {
  const navigate = useNavigate();
  const { overview, isLoading } = usePerformanceOverview(workspaceId);

  const isEmpty = !isLoading && (!overview || !overview.has_data);

  const formatBreakdown = Object.entries(overview?.by_visual_format ?? {})
    .map(([format, stats]) => ({ format, ...stats }))
    .sort((a, b) => b.avg_er - a.avg_er);

  const maxAvgEr = formatBreakdown.length > 0 ? Math.max(...formatBreakdown.map((f) => f.avg_er)) : 0;

  const onBackClick = () => navigate({ to: '/workspaces/$workspaceId', params: { workspaceId } });

  return {
    workspaceId,
    isLoading,
    isEmpty,
    overview,
    formatBreakdown,
    maxAvgEr,
    onBackClick,
  };
}

export type WorkspacePerformancePageModel = ReturnType<typeof useWorkspacePerformancePageModel>;
