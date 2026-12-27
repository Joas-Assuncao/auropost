import { useTranslation } from 'react-i18next';
import type { VideoScriptBeat } from '@services/content/types';

function formatTimecode(seconds: number): string {
  const m = Math.floor(seconds / 60);
  const s = seconds % 60;
  return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`;
}

interface VideoTimelineProps {
  beats: VideoScriptBeat[];
}

export function VideoTimeline({ beats }: VideoTimelineProps) {
  const { t } = useTranslation('content');
  const sortedBeats = [...beats].sort((a, b) => a.index - b.index);

  return (
    <ol className="space-y-3">
      {sortedBeats.map((beat) => (
        <li
          key={beat.index}
          className="rounded-xl border border-outline-variant bg-surface-container px-4 py-3"
        >
          <div className="flex items-center gap-2 mb-2">
            <span className="text-xs font-mono font-semibold text-primary">
              {formatTimecode(beat.start_s)}–{formatTimecode(beat.end_s)}
            </span>
          </div>
          {beat.on_screen_text && (
            <p className="text-sm font-semibold text-on-surface mb-1">{beat.on_screen_text}</p>
          )}
          {beat.voiceover && (
            <p className="text-sm text-on-surface-variant mb-1">
              <span className="font-medium text-on-surface">{t('details.videoTimeline.voiceover')}:</span>{' '}
              {beat.voiceover}
            </p>
          )}
          {beat.shot_direction && (
            <p className="text-xs text-on-surface-variant">
              <span className="font-medium">{t('details.videoTimeline.shotDirection')}:</span>{' '}
              {beat.shot_direction}
            </p>
          )}
          {beat.b_roll && (
            <p className="text-xs text-on-surface-variant">
              <span className="font-medium">{t('details.videoTimeline.bRoll')}:</span> {beat.b_roll}
            </p>
          )}
        </li>
      ))}
    </ol>
  );
}
