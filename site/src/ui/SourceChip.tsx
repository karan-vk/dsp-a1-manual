import type { ReactNode } from 'react';
import { ExternalLink } from 'lucide-react';
import { manualLabel, useManifest, getPage } from '../lib/pages.ts';
import { normSrcList, openSource, type NormSrc, type SrcLike } from '../lib/provenance.ts';
import type { Confidence, Provenanced, SrcKind } from '../lib/types.ts';
import { cx, useMediaQuery } from '../lib/utils.ts';
import { Popover } from './Popover.tsx';
import { ReportProblem } from './ReportProblem.tsx';
import s from './SourceChip.module.css';

export interface SourceChipProps {
  /** A fact-bearing object; its src / kind / url / basis / confidence are used. */
  of?: (Omit<Provenanced, 'src'> & { src?: SrcLike }) | null;
  /** One source or several (each page gets its own chip: "manual p.9 · p.11"). */
  src?: SrcLike | null;
  kind?: SrcKind;
  url?: string;
  basis?: string;
  confidence?: Confidence;
  /** External quote (≤ 25 words) and source title, shown in the popover. */
  quote?: string;
  sourceTitle?: string;
  /** Override the chip text. */
  children?: ReactNode;
  /** What the source is for (used in the drawer title and aria label). */
  what?: string;
  className?: string;
}

/**
 * Provenance marker. Looks:
 *   manual:   solid outline "manual p.8"      → opens the source drawer at the bbox
 *   derived:  dashed cyan "derived"           → popover: basis + confidence (+ view page)
 *   general:  dashed grey "general practice"  → popover: confidence
 *   external: dotted "external ↗"             → popover with quote/confidence + link (opens a new tab)
 */
export function SourceChip(props: SourceChipProps) {
  const o = props.of ?? undefined;
  const kind: SrcKind = props.kind ?? o?.kind ?? 'manual';
  const all = normSrcList(props.src ?? o?.src);
  if (kind === 'manual' && all.length > 1 && !props.children) {
    return (
      <span className={s.group}>
        {all.map((one, i) => <SourceChipOne key={i} {...props} kind="manual" of={undefined} src={one} first={i === 0} />)}
      </span>
    );
  }
  return <SourceChipOne {...props} kind={kind} src={all[0] ?? null} extra={all.slice(1)} />;
}

function SourceChipOne(props: SourceChipProps & { src: NormSrc | null; kind: SrcKind; first?: boolean; extra?: NormSrc[] }) {
  const o = props.of ?? undefined;
  const kind = props.kind;
  const src = props.src;
  const url = props.url ?? o?.url;
  const basis = props.basis ?? o?.basis;
  const confidence = props.confidence ?? o?.confidence;
  const manifest = useManifest();
  const coarse = useMediaQuery('(pointer: coarse)');
  const entry = src ? getPage(manifest, src.pdfPage) : undefined;
  const mp = src?.manualPage ?? entry?.manualPage ?? null;
  const pageText = src ? manualLabel(mp, src.pdfPage) : '';

  if (kind === 'manual') {
    if (!src) return null;
    const label = props.children ?? (props.first === false ? pageText : `manual ${pageText}`);
    return (
      <button
        type="button"
        className={cx(s.chip, s.manual, props.className)}
        onClick={() => openSource(src, props.what)}
        aria-label={`Source: service manual ${pageText}${props.what ? ` (${props.what})` : ''}. Open the original page.`}
        title={entry ? `${entry.title} · pdf p.${src.pdfPage}` : undefined}
      >
        {label}
      </button>
    );
  }

  const label =
    props.children ??
    (kind === 'derived' ? 'derived' : kind === 'general' ? 'general practice' : (
      <>
        external <ExternalLink aria-hidden="true" className={s.ext} />
      </>
    ));
  const panel = (close: () => void) => (
    <div className={s.panel}>
      <span className="label">{kind === 'derived' ? 'Derived: our reading of the manual' : kind === 'general' ? 'General electronics practice' : 'External source'}</span>
      {props.sourceTitle && <strong className={s.title}>{props.sourceTitle}</strong>}
      {props.quote && <blockquote className={s.quote}>“{props.quote}”</blockquote>}
      {basis && <p className={s.basis}>{basis}</p>}
      {confidence && (
        <p className={s.meta}>
          Confidence: <span className={cx(s.conf, s[confidence])}>{confidence}</span>
        </p>
      )}
      <div className={s.actions}>
        {url && (
          <a className={s.link} href={url} target="_blank" rel="noreferrer noopener">
            Open source <ExternalLink aria-hidden="true" />
          </a>
        )}
        {src && (
          <button
            type="button"
            className={s.link}
            onClick={() => {
              close();
              openSource(src, props.what);
            }}
          >
            View manual {pageText}
          </button>
        )}
        {props.extra?.map((x, i) => (
          <button key={i} type="button" className={s.link} onClick={() => { close(); openSource(x, props.what); }}>
            View manual {manualLabel(x.manualPage ?? getPage(manifest, x.pdfPage)?.manualPage ?? null, x.pdfPage)}
          </button>
        ))}
      </div>
      <ReportProblem label={props.what ?? props.sourceTitle ?? entry?.title} pdfPage={src?.pdfPage} className={s.reportLink} />
    </div>
  );
  return (
    <Popover
      openOn="hover"
      placement="bottom-start"
      label="Source details"
      width={320}
      trigger={(p) =>
        kind === 'external' && url && !coarse ? (
          <a
            {...p}
            ref={p.ref as React.Ref<HTMLAnchorElement>}
            onClick={undefined}
            href={url}
            target="_blank"
            rel="noreferrer noopener"
            className={cx(s.chip, s.external, props.className)}
            aria-label={`External source${props.sourceTitle ? `: ${props.sourceTitle}` : ''} (opens in a new tab)`}
          >
            {label}
          </a>
        ) : (
          <button {...p} ref={p.ref as React.Ref<HTMLButtonElement>} type="button" className={cx(s.chip, s[kind], props.className)} aria-label={`${kind} information, details`}>
            {label}
          </button>
        )
      }
    >
      {panel}
    </Popover>
  );
}
