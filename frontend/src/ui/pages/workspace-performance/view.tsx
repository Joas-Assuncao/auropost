import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Sidebar } from '@components/layout/sidebar';
import { TopBar } from '@components/layout/top-bar';
import { BackButton } from '@components/back-button';
import type { WorkspacePerformancePageModel } from './model';

type Props = WorkspacePerformancePageModel;

function StatTile({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-5">
      <p className="text-xs text-on-surface-variant">{label}</p>
      <p className="mt-1 text-2xl font-headline text-on-surface tabular-nums">{value}</p>
    </div>
  );
}

export function WorkspacePerformanceView({ isLoading, isEmpty, overview, formatBreakdown, maxAvgEr, onBackClick }: Props) {
  const { t } = useTranslation('performance');
  const [sidebarOpen, setSidebarOpen] = useState(false);

  return (
    <div className="min-h-screen bg-surface-container-lowest">
      <Sidebar isOpen={sidebarOpen} onClose={() => setSidebarOpen(false)} />
      <TopBar hasUnreadNotifications={false} onMenuClick={() => setSidebarOpen(true)} />

      <main
        className="lg:ml-64 mt-16 p-4 sm:p-6 lg:p-8 min-h-[calc(100vh-4rem)] overflow-y-auto"
        id="main-content"
        role="main"
      >
        <section className="mb-6 sm:mb-8 flex items-center justify-between gap-4" aria-label="Page header">
          <div className="flex items-center gap-3">
            <BackButton label={t('backButton')} onClick={onBackClick} />
          </div>
        </section>

        <div className="max-w-4xl">
          <h2 className="text-2xl sm:text-3xl font-headline italic text-on-surface">{t('title')}</h2>
          <p className="mt-2 text-sm text-on-surface-variant">{t('subtitle')}</p>

          {isLoading ? (
            <div role="status" aria-live="polite" className="mt-6 flex items-center gap-3 text-sm text-on-surface-variant">
              <div className="h-4 w-4 shrink-0 animate-spin rounded-full border-2 border-outline-variant border-t-primary" />
              <span>{t('loading')}</span>
            </div>
          ) : isEmpty ? (
            <div className="mt-6 rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-8 text-center">
              <span className="material-symbols-outlined text-3xl text-on-surface-variant">query_stats</span>
              <p className="mt-3 text-sm text-on-surface-variant">{t('empty')}</p>
            </div>
          ) : (
            <>
              <div className="mt-6 grid grid-cols-2 lg:grid-cols-4 gap-4">
                <StatTile label={t('stats.reach')} value={String(Math.round(overview!.avg_reach ?? 0))} />
                <StatTile
                  label={t('stats.engagementRate')}
                  value={`${((overview!.avg_engagement_rate ?? 0) * 100).toFixed(1)}%`}
                />
                <StatTile label={t('stats.postsMeasured')} value={String(overview!.sample_size)} />
                <StatTile
                  label={t('stats.bestFormat')}
                  value={overview!.best_format ? t(`formats.${overview!.best_format}`, { defaultValue: overview!.best_format }) : '—'}
                />
              </div>

              {overview!.top_posts.length > 0 && (
                <div className="mt-8">
                  <h3 className="text-sm font-semibold text-on-surface mb-3">{t('topPosts.title')}</h3>
                  <div className="overflow-x-auto rounded-2xl border border-outline-variant">
                    <table className="w-full text-sm">
                      <thead className="bg-surface-container-low text-on-surface-variant text-xs">
                        <tr>
                          <th className="text-left px-4 py-3 font-medium">{t('topPosts.concept')}</th>
                          <th className="text-left px-4 py-3 font-medium">{t('topPosts.format')}</th>
                          <th className="text-right px-4 py-3 font-medium">{t('topPosts.reach')}</th>
                          <th className="text-right px-4 py-3 font-medium">{t('topPosts.engagementRate')}</th>
                        </tr>
                      </thead>
                      <tbody>
                        {overview!.top_posts.map((post, idx) => (
                          <tr key={idx} className="border-t border-outline-variant">
                            <td className="px-4 py-3 text-on-surface">{post.concept}</td>
                            <td className="px-4 py-3 text-on-surface-variant">
                              {post.visual_format ? t(`formats.${post.visual_format}`, { defaultValue: post.visual_format }) : '—'}
                            </td>
                            <td className="px-4 py-3 text-right text-on-surface tabular-nums">{post.reach}</td>
                            <td className="px-4 py-3 text-right text-on-surface tabular-nums">
                              {(post.engagement_rate * 100).toFixed(1)}%
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              )}

              {formatBreakdown.length > 0 && (
                <div className="mt-8">
                  <h3 className="text-sm font-semibold text-on-surface mb-3">{t('byFormat.title')}</h3>
                  <div className="flex flex-col gap-3">
                    {formatBreakdown.map((f) => (
                      <div key={f.format} className="flex items-center gap-3">
                        <span className="w-40 shrink-0 text-xs text-on-surface-variant">
                          {t(`formats.${f.format}`, { defaultValue: f.format })}
                        </span>
                        <div className="flex-1 h-2 rounded-full bg-surface-container-low overflow-hidden">
                          <div
                            className="h-full rounded-full bg-primary"
                            style={{ width: `${maxAvgEr > 0 ? (f.avg_er / maxAvgEr) * 100 : 0}%` }}
                          />
                        </div>
                        <span className="w-14 shrink-0 text-right text-xs text-on-surface tabular-nums">
                          {(f.avg_er * 100).toFixed(1)}%
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </>
          )}
        </div>
      </main>
    </div>
  );
}
