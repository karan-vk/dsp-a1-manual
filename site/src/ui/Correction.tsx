import { Callout } from './Callout.tsx';
import { SourceChip } from './SourceChip.tsx';
import type { Confidence, SrcKind } from '../lib/types.ts';
import s from './Correction.module.css';

/** One piece of evidence behind a correction: a manual page (pdfPage + bbox) or an outside document (url). */
export interface EvidenceItem {
  pdfPage?: number;
  manualPage?: number | string;
  bbox?: [number, number, number, number];
  what?: string;
  kind?: SrcKind;
  url?: string;
  page?: string;
  title?: string;
}
export interface CorrectionData {
  text: string;
  kind?: SrcKind;
  confidence?: Confidence;
  evidence?: EvidenceItem[];
}

function Evidence({ items }: { items: EvidenceItem[] }) {
  return (
    <ul className={s.list}>
      {items.map((e, i) => (
        <li key={i} className={s.item}>
          {e.pdfPage != null ? (
            <SourceChip kind="manual" src={{ pdfPage: e.pdfPage, manualPage: e.manualPage, bbox: e.bbox }} what={e.what} />
          ) : (
            <SourceChip kind={e.kind ?? 'external'} url={e.url} sourceTitle={e.title ?? e.page} what={e.what} />
          )}
          {(e.what ?? e.page) && <span className={s.what}>{e.what ?? e.page}</span>}
        </li>
      ))}
    </ul>
  );
}

/**
 * The reviewed correction of a forum or video claim (research/unit.json `correction`), with the evidence behind it,
 * and the manual pages that back a fact (`manualEvidence`). Evidence rows are real source chips.
 */
export function Correction({ correction, manualEvidence }: { correction?: CorrectionData | null; manualEvidence?: EvidenceItem[] | null }) {
  const ev = correction?.evidence ?? [];
  const me = manualEvidence ?? [];
  if (!correction?.text && me.length === 0) return null;
  return (
    <div className={s.wrap}>
      {correction?.text && (
        <Callout tone="warn" title="Correction.">
          {correction.text}
          {correction.confidence && <span className={s.conf}> Confidence: {correction.confidence}.</span>}
        </Callout>
      )}
      {ev.length > 0 && (
        <details className={s.details}>
          <summary>Evidence for the correction ({ev.length})</summary>
          <Evidence items={ev} />
        </details>
      )}
      {me.length > 0 && (
        <details className={s.details}>
          <summary>What the manual shows ({me.length})</summary>
          <Evidence items={me} />
        </details>
      )}
    </div>
  );
}
