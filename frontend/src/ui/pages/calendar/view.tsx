import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Sidebar } from '@components/layout/sidebar';
import { TopBar } from '@components/layout/top-bar';
import { ContentCover } from '@components/content-cover';
import { cn } from '@lib/cn';
import type { CalendarPageModel, CalendarItem } from './model';

const WEEKDAY_KEYS = ['sun', 'mon', 'tue', 'wed', 'thu', 'fri', 'sat'] as const;
const MAX_THUMBNAILS_PER_DAY = 3;

function buildCalendarDays(year: number, month: number): (number | null)[] {
  const firstDay = new Date(year, month - 1, 1).getDay();
  const daysInMonth = new Date(year, month, 0).getDate();
  const days: (number | null)[] = Array(firstDay).fill(null);
  for (let d = 1; d <= daysInMonth; d++) days.push(d);
  while (days.length % 7 !== 0) days.push(null);
  return days;
}

function PostThumbnail({ item, onClick }: { item: CalendarItem; onClick: () => void }) {
  return (
    <div
      className="relative group/thumb cursor-pointer"
      onClick={onClick}
      role="button"
      tabIndex={0}
      onKeyDown={(e) => e.key === 'Enter' && onClick()}
      aria-label={item.title}
    >
      <ContentCover
        imageUrl={item.image_url}
        contentType={item.content_type}
        medium={item.medium}
        title={item.title}
        size="sm"
        className="w-10 h-10 rounded-lg ring-1 ring-outline-variant/30 transition-all group-hover/thumb:ring-primary/50 group-hover/thumb:scale-105"
      />
      <div className="pointer-events-none absolute bottom-full left-1/2 -translate-x-1/2 mb-2 z-20 opacity-0 group-hover/thumb:opacity-100 transition-opacity duration-150">
        <div className="bg-surface-container-highest text-on-surface text-xs rounded-xl px-3 py-1.5 whitespace-nowrap max-w-[180px] truncate shadow-lg border border-outline-variant/30">
          {item.title}
        </div>
        <div className="absolute top-full left-1/2 -translate-x-1/2 border-4 border-transparent border-t-surface-container-highest" />
      </div>
    </div>
  );
}

type DayCellProps = {
  day: number | null;
  posts: CalendarItem[];
  isToday: boolean;
  onItemClick: (publicationId: string) => void;
};

function DayCell({ day, posts, isToday, onItemClick }: DayCellProps) {
  const visible = posts.slice(0, MAX_THUMBNAILS_PER_DAY);
  const overflow = posts.length - visible.length;
  const hasPosts = posts.length > 0;

  return (
    <div
      className={cn(
        'rounded-xl border p-2 min-h-[110px] flex flex-col gap-2 transition-colors',
        day
          ? hasPosts
            ? 'bg-surface-container/60 border-outline-variant/20 hover:border-primary/30'
            : 'bg-surface-container-lowest/40 border-outline-variant/10'
          : 'bg-transparent border-transparent opacity-0',
      )}
    >
      {day && (
        <>
          <span
            className={cn(
              'text-xs font-semibold w-6 h-6 flex items-center justify-center rounded-full self-start shrink-0',
              isToday
                ? 'bg-primary text-on-primary'
                : 'text-on-surface-variant',
            )}
          >
            {day}
          </span>
          {hasPosts && (
            <div className="flex flex-wrap gap-1">
              {visible.map((item) => (
                <PostThumbnail
                  key={`${item.publication_id}`}
                  item={item}
                  onClick={() => onItemClick(item.publication_id)}
                />
              ))}
              {overflow > 0 && (
                <div className="w-10 h-10 rounded-lg bg-surface-container-high ring-1 ring-outline-variant/30 flex items-center justify-center">
                  <span className="text-[0.625rem] font-bold text-on-surface-variant">+{overflow}</span>
                </div>
              )}
            </div>
          )}
        </>
      )}
    </div>
  );
}

export function CalendarView({
  currentDate,
  year,
  month,
  itemsByDay,
  isLoading,
  items,
  goToPrevMonth,
  goToNextMonth,
  goToToday,
  onItemClick,
}: CalendarPageModel) {
  const { t } = useTranslation('calendar');
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const today = new Date();
  const isCurrentMonth = today.getFullYear() === year && today.getMonth() + 1 === month;
  const days = buildCalendarDays(year, month);
  const monthLabel = currentDate.toLocaleDateString(undefined, { month: 'long', year: 'numeric' });
  const isEmpty = !isLoading && items.length === 0;

  return (
    <div className="min-h-screen bg-surface-container-lowest">
      <Sidebar isOpen={sidebarOpen} onClose={() => setSidebarOpen(false)} />
      <TopBar hasUnreadNotifications={false} onMenuClick={() => setSidebarOpen(true)} />

      <main
        className="lg:ml-64 mt-16 p-4 sm:p-6 lg:p-8 min-h-[calc(100vh-4rem)] overflow-y-auto"
        id="main-content"
        role="main"
      >
        {/* Page header */}
        <section className="mb-6 sm:mb-8 flex items-start justify-between gap-4" aria-label="Page header">
          <div>
            <h1 className="text-2xl sm:text-3xl font-headline italic text-on-surface capitalize">
              {monthLabel}
            </h1>
            <p className="text-sm text-on-surface-variant mt-1">{t('subtitle')}</p>
          </div>
          <div className="flex items-center gap-1.5 shrink-0">
            {!isCurrentMonth && (
              <button
                onClick={goToToday}
                className="text-sm px-3 py-1.5 rounded-lg border border-outline-variant text-on-surface-variant hover:bg-surface-container-high transition-colors"
              >
                {t('today')}
              </button>
            )}
            <button
              onClick={goToPrevMonth}
              aria-label={t('prevMonth')}
              className="p-2 rounded-lg hover:bg-surface-container-high transition-colors text-on-surface-variant"
            >
              <span className="material-symbols-outlined text-xl">chevron_left</span>
            </button>
            <button
              onClick={goToNextMonth}
              aria-label={t('nextMonth')}
              className="p-2 rounded-lg hover:bg-surface-container-high transition-colors text-on-surface-variant"
            >
              <span className="material-symbols-outlined text-xl">chevron_right</span>
            </button>
          </div>
        </section>

        {/* Calendar card */}
        <div className="glass-card rounded-2xl p-4 sm:p-6">
          {/* Weekday headers */}
          <div className="grid grid-cols-7 mb-3">
            {WEEKDAY_KEYS.map((key) => (
              <div
                key={key}
                className="text-center text-xs font-bold uppercase tracking-wider text-on-surface-variant py-2"
              >
                {t(`weekdays.${key}`)}
              </div>
            ))}
          </div>

          {isLoading ? (
            <div className="flex items-center justify-center py-20">
              <div className="h-8 w-8 animate-spin rounded-full border-2 border-outline-variant border-t-primary" />
            </div>
          ) : (
            <div className="grid grid-cols-7 gap-1.5">
              {days.map((day, idx) => {
                const posts = day ? (itemsByDay.get(day) ?? []) : [];
                const isToday = isCurrentMonth && day === today.getDate();
                return <DayCell key={idx} day={day} posts={posts} isToday={isToday} onItemClick={onItemClick} />;
              })}
            </div>
          )}
        </div>

        {/* Empty state */}
        {isEmpty && (
          <div className="flex flex-col items-center justify-center gap-3 mt-12 text-on-surface-variant">
            <span className="material-symbols-outlined text-5xl opacity-30">calendar_today</span>
            <p className="text-sm">{t('empty')}</p>
          </div>
        )}
      </main>
    </div>
  );
}
