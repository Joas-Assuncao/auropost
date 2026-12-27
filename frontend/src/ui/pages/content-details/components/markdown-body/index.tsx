import { createElement, type ReactNode } from 'react';

const INLINE_PATTERN = /\*\*(.+?)\*\*|\*(.+?)\*|\[(.+?)\]\((.+?)\)/g;

function parseInline(text: string): ReactNode[] {
  const nodes: ReactNode[] = [];
  let lastIndex = 0;
  let match: RegExpExecArray | null;
  let key = 0;

  INLINE_PATTERN.lastIndex = 0;
  while ((match = INLINE_PATTERN.exec(text)) !== null) {
    if (match.index > lastIndex) {
      nodes.push(text.slice(lastIndex, match.index));
    }
    if (match[1] !== undefined) {
      nodes.push(<strong key={key++}>{match[1]}</strong>);
    } else if (match[2] !== undefined) {
      nodes.push(<em key={key++}>{match[2]}</em>);
    } else if (match[3] !== undefined) {
      nodes.push(
        <a key={key++} href={match[4]} target="_blank" rel="noreferrer" className="text-primary underline">
          {match[3]}
        </a>,
      );
    }
    lastIndex = INLINE_PATTERN.lastIndex;
  }
  if (lastIndex < text.length) {
    nodes.push(text.slice(lastIndex));
  }
  return nodes;
}

const HEADING_CLASSES: Record<number, string> = {
  1: 'text-2xl font-headline italic text-on-surface mt-6 mb-3',
  2: 'text-xl font-semibold text-on-surface mt-6 mb-3',
  3: 'text-lg font-semibold text-on-surface mt-5 mb-2',
  4: 'text-base font-semibold text-on-surface mt-4 mb-2',
  5: 'text-sm font-semibold text-on-surface mt-4 mb-2',
  6: 'text-sm font-semibold text-on-surface-variant mt-4 mb-2',
};

export function MarkdownBody({ markdown }: { markdown: string }) {
  const lines = markdown.split('\n');
  const blocks: ReactNode[] = [];
  let listBuffer: string[] = [];
  let blockKey = 0;

  const flushList = () => {
    if (listBuffer.length === 0) return;
    blocks.push(
      <ul key={blockKey++} className="list-disc pl-5 space-y-1 text-sm text-on-surface leading-relaxed">
        {listBuffer.map((item, i) => (
          <li key={i}>{parseInline(item)}</li>
        ))}
      </ul>,
    );
    listBuffer = [];
  };

  for (const rawLine of lines) {
    const line = rawLine.trim();
    if (!line) {
      flushList();
      continue;
    }

    const headingMatch = /^(#{1,6})\s+(.*)$/.exec(line);
    if (headingMatch) {
      flushList();
      const level = headingMatch[1].length;
      blocks.push(
        createElement(
          `h${level}`,
          { key: blockKey++, className: HEADING_CLASSES[level] },
          parseInline(headingMatch[2]),
        ),
      );
      continue;
    }

    const listMatch = /^[-*]\s+(.*)$/.exec(line);
    if (listMatch) {
      listBuffer.push(listMatch[1]);
      continue;
    }

    flushList();
    blocks.push(
      <p key={blockKey++} className="text-sm text-on-surface leading-relaxed">
        {parseInline(line)}
      </p>,
    );
  }
  flushList();

  return <div className="space-y-2">{blocks}</div>;
}
