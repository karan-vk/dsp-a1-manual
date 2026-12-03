import { ExternalLink, OctagonAlert } from 'lucide-react';
import { SourceChip } from '../../ui/index.ts';
import type { RawPrice, Range } from './types.ts';
import { hostOf, isQualifiedOnly, isSnippet, priceChip, usdRange, type ChipSpec } from './model.ts';
import s from './Refurbish.module.css';

/** Any chip spec from the model → the shared SourceChip. */
export function Chip({ spec, what }: { spec: ChipSpec; what?: string }) {
  const host = spec.kind === 'external' ? hostOf(spec.url) : undefined;
  return (
    <SourceChip
      kind={spec.kind}
      url={spec.url}
      basis={spec.basis}
      confidence={spec.confidence}
      sourceTitle={spec.sourceTitle}
      quote={spec.quote}
      src={spec.src}
      what={what}
    >
      {host ? (
        <span className={s.hostChip}>
          {host}
          <ExternalLink aria-hidden="true" size={11} />
        </span>
      ) : undefined}
    </SourceChip>
  );
}

/** External price chip: retailer, access date and the usual external popover. */
export function PriceChip({ p }: { p: RawPrice }) {
  const c = priceChip(p);
  return (
    <SourceChip kind="external" url={c.url} sourceTitle={c.sourceTitle} basis={c.basis} confidence={c.confidence}>
      <span className={s.priceChipText}>
        {(p.retailer ?? 'source').replace(/\s*\(.*$/, '')} · {p.accessed ?? 'date unknown'}
        {isSnippet(p) && ' · snippet'}
      </span>
      <ExternalLink aria-hidden="true" size={11} />
    </SourceChip>
  );
}

/**
 * A cost range with where it came from. Every price is a dated snapshot; the chips say whose and when.
 * `derivedBasis` adds the dashed "derived" chip for figures that are count × a price class.
 */
export function Cost({
  range,
  priceIds,
  prices,
  derivedBasis,
  max = 2,
  approx,
  bare,
}: {
  range: Range | null;
  priceIds?: string[];
  prices?: Map<string, RawPrice>;
  derivedBasis?: string;
  max?: number;
  approx?: boolean;
  /** Chips only, no figure (the figure is shown elsewhere in the row). */
  bare?: boolean;
}) {
  if (!range) return <span className={s.dim}>not priced</span>;
  const rows = (priceIds ?? []).map((id) => prices?.get(id)).filter((p): p is RawPrice => Boolean(p));
  return (
    <span className={`${s.cost} ${bare ? s.costBare : ''}`}>
      {!bare && (
        <span className={s.costNum}>
          {approx ? '≈ ' : ''}
          {usdRange(range)}
        </span>
      )}
      {derivedBasis && <SourceChip kind="derived" basis={derivedBasis} confidence="medium" />}
      {rows.slice(0, max).map((p) => (
        <PriceChip key={p.id} p={p} />
      ))}
      {rows.length > max && <span className={s.dim}>+{rows.length - max} more</span>}
    </span>
  );
}

/** Small amber "check" marker with the reason always visible next to it (never hover-only). */
export function Check({ children, tone = 'warn' }: { children: React.ReactNode; tone?: 'warn' | 'info' }) {
  return (
    <span className={tone === 'warn' ? s.check : s.checkInfo}>
      <span className={s.checkTag}>check</span>
      <span>{children}</span>
    </span>
  );
}

/** Skill level. "Qualified person only" is a hazard: outlined, with an icon and the words, never colour alone. */
export function SkillPill({ difficulty, plain }: { difficulty: string; plain?: boolean }) {
  if (isQualifiedOnly(difficulty))
    return (
      <span className={s.skillHazard}>
        <OctagonAlert size={13} aria-hidden="true" />
        {plain ? 'Qualified person only' : 'skill: qualified person only'}
      </span>
    );
  return plain ? <strong>{difficulty}</strong> : <span className={s.metaPill}>skill: {difficulty}</span>;
}
