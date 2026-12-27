import { useTranslation } from 'react-i18next';
import {
  Avatar,
  Badge,
  Card,
  Spinner,
  cardVariants,
  badgeVariants,
} from '@/component-registry';
import { cn } from '@lib/cn';
import type { useBrandProfileModel } from './model';
import type { IStep2Data } from '@services/onboarding/step-2';
import type { IDemoContentItem } from '@services/onboarding/step-5';

type BrandProfileViewProps = ReturnType<typeof useBrandProfileModel>;

// ─── helpers ──────────────────────────────────────────────────────────────────

function SectionTitle({ children }: { children: React.ReactNode }) {
  return (
    <p className="text-[0.6875rem] uppercase tracking-widest font-bold text-on-surface-variant mb-4">
      {children}
    </p>
  );
}

function TagList({ tags }: { tags: string[] | null | undefined }) {
  if (!tags?.length) return <span className="text-xs text-on-surface-variant italic">—</span>;
  return (
    <div className="flex flex-wrap gap-2">
      {tags.map((tag) => (
        <Badge key={tag} variant="outline" size="sm">
          {tag}
        </Badge>
      ))}
    </div>
  );
}

function ColorSwatch({ hex }: { hex: string }) {
  return (
    <div className="flex flex-col items-center gap-1">
      <div
        className="w-10 h-10 rounded-full border-2 border-white/10"
        style={{ backgroundColor: hex }}
        title={hex}
      />
      <span className="text-[10px] font-mono text-on-surface-variant">{hex.toUpperCase()}</span>
    </div>
  );
}

const CONTENT_TYPE_LABEL: Record<string, string> = {
  feed: 'Feed',
  story: 'Story',
  copy: 'Copy',
};

function DemoContentCard({ piece }: { piece: IDemoContentItem }) {
  const isApproved = piece.status === 'approved';
  return (
    <div className={cn(cardVariants({ variant: 'elevated', padding: 'sm' }), 'space-y-3')}>
      <div className="flex items-center justify-between">
        <Badge variant={isApproved ? 'success' : 'outline'} size="sm">
          {CONTENT_TYPE_LABEL[piece.content_type] ?? piece.content_type}
        </Badge>
        {isApproved && (
          <span className="text-[10px] font-bold uppercase tracking-wider text-secondary">
            ✓ Aprovado
          </span>
        )}
      </div>
      <p className="text-sm text-on-surface leading-relaxed whitespace-pre-wrap">
        {piece.body || '…'}
      </p>
    </div>
  );
}

// ─── DNA section ──────────────────────────────────────────────────────────────

function DnaSection({ dna }: { dna: IStep2Data }) {
  const { t } = useTranslation('onboarding');

  const rows: { label: string; content: React.ReactNode }[] = [
    ...(dna.business_description ? [{
      label: t('step2.businessDescription'),
      content: <p className="text-sm text-on-surface leading-relaxed whitespace-pre-wrap">{dna.business_description}</p>,
    }] : []),
    ...(dna.products_services ? [{
      label: t('step2.productsServices'),
      content: <p className="text-sm text-on-surface leading-relaxed whitespace-pre-wrap">{dna.products_services}</p>,
    }] : []),
    {
      label: t('step2.voiceTones'),
      content: <TagList tags={dna.voice_tones} />,
    },
    {
      label: t('step2.colorPalette'),
      content: dna.color_palette?.length ? (
        <div className="flex gap-3 flex-wrap">
          {dna.color_palette.map((hex) => (
            <ColorSwatch key={hex} hex={hex} />
          ))}
        </div>
      ) : (
        <span className="text-xs text-on-surface-variant italic">—</span>
      ),
    },
    {
      label: t('step2.visualStyle'),
      content: (
        <span className="text-sm text-on-surface">
          {dna.visual_style || <span className="italic text-on-surface-variant">—</span>}
        </span>
      ),
    },
    {
      label: t('step2.approvedVocabulary'),
      content: <TagList tags={dna.approved_vocabulary} />,
    },
    {
      label: t('step2.forbiddenTerms'),
      content: <TagList tags={dna.forbidden_terms} />,
    },
    {
      label: t('step2.positioning'),
      content: (
        <p className="text-sm text-on-surface leading-relaxed">
          {dna.positioning || <span className="italic text-on-surface-variant">—</span>}
        </p>
      ),
    },
  ];

  return (
    <Card variant="default" padding="md">
      <SectionTitle>Brand DNA</SectionTitle>
      <div className="space-y-5">
        {rows.map(({ label, content }) => (
          <div key={label} className="grid gap-1.5">
            <span className="text-[0.6875rem] font-bold text-on-surface-variant uppercase tracking-wider">
              {label}
            </span>
            {content}
          </div>
        ))}
      </div>
    </Card>
  );
}

// ─── main view ────────────────────────────────────────────────────────────────

export function BrandProfileView({ isLoading, brand, dna, pieces }: BrandProfileViewProps) {
  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-24">
        <Spinner size="lg" color="primary" />
      </div>
    );
  }

  return (
    <div className="space-y-8 pb-12">
      {/* Brand hero */}
      <Card variant="default" padding="lg">
        <div className="flex items-center gap-5">
          <Avatar
            src={brand?.logoUrl ?? undefined}
            fallback={brand?.name?.[0]?.toUpperCase() ?? '?'}
            size="xl"
          />
          <div className="min-w-0 space-y-2">
            <h1 className="text-2xl font-bold text-on-surface truncate">
              {brand?.name ?? '—'}
            </h1>
            <div className="flex flex-wrap items-center gap-2">
              {brand?.siteUrl && (
                <a
                  href={brand.siteUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className={cn(badgeVariants({ variant: 'info', size: 'sm' }), 'cursor-pointer hover:opacity-80')}
                >
                  🌐 Site
                </a>
              )}
              {brand?.instagramUrl && (
                <a
                  href={brand.instagramUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className={cn(badgeVariants({ variant: 'secondary', size: 'sm' }), 'cursor-pointer hover:opacity-80')}
                >
                  📸 Instagram
                </a>
              )}
            </div>
          </div>
        </div>
      </Card>

      {/* Brand DNA */}
      {dna && <DnaSection dna={dna} />}

      {/* Demo content */}
      {pieces.length > 0 && (
        <div>
          <Card variant="default" padding="md">
            <SectionTitle>Conteúdo Demo Gerado</SectionTitle>
            <div className="space-y-4">
              {pieces.map((piece) => (
                <DemoContentCard key={piece.id} piece={piece} />
              ))}
            </div>
          </Card>
        </div>
      )}
    </div>
  );
}
