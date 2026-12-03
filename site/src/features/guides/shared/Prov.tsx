/*
 * Provenance chips for the synth records (src may be a list), and text with board-scoped designators turned
 * into <Ref> widgets (hover card, click → component inspector with board/schematic links).
 */
import { Fragment, useEffect, useState, type ReactNode } from 'react';
import { ExternalLink } from 'lucide-react';
import { loadRefs, lookupRef } from '../../../lib/refs.ts';
import type { RefsFile } from '../../../lib/types.ts';
import { formatTimestamp, Ref, SourceChip } from '../../../ui/index.ts';
import { srcList, VIDEO_TITLE, videoBase } from './model.ts';
import type { Prov } from './types.ts';
import s from './shared.module.css';

/** All chips for one record: manual pages, derived/general basis, external link (video timestamp). */
export function Chips({ of, what, max = 3 }: { of: Prov | undefined | null; what?: string; max?: number }) {
  if (!of) return null;
  const kind = of.kind ?? 'manual';
  const srcs = dedupe(srcList(of.src));
  const pageChips = srcs.slice(0, max).map((src, i) => <SourceChip key={`m${i}`} src={src} kind="manual" what={what} />);
  const more = srcs.length > max ? <span className={s.more}>+{srcs.length - max}</span> : null;
  if (kind === 'external') {
    const isVideo = Boolean(videoBase(of.url));
    return (
      <span className={s.chips}>
        <SourceChip
          kind="external"
          url={of.url}
          basis={[of.basis, of.corroboration].filter(Boolean).join('; ') || undefined}
          confidence={of.confidence}
          sourceTitle={isVideo ? VIDEO_TITLE : undefined}
          what={what}
        >
          {isVideo && typeof of.t === 'number' ? (
            <>
              video {formatTimestamp(of.t)} <ExternalLink aria-hidden="true" size={10} />
            </>
          ) : undefined}
        </SourceChip>
        {pageChips}
        {more}
      </span>
    );
  }
  if (kind === 'derived' || kind === 'general') {
    return (
      <span className={s.chips}>
        <SourceChip kind={kind} src={srcs[0]} basis={of.basis} confidence={of.confidence} what={what} />
        {pageChips}
        {more}
      </span>
    );
  }
  if (!srcs.length) return null;
  return (
    <span className={s.chips}>
      {pageChips}
      {more}
    </span>
  );
}

function dedupe<T extends { pdfPage: number; bbox?: number[] }>(arr: T[]): T[] {
  const seen = new Set<string>();
  return arr.filter((x) => {
    const k = `${x.pdfPage}:${x.bbox?.join(',') ?? ''}`;
    if (seen.has(k)) return false;
    seen.add(k);
    return true;
  });
}

// ---------------------------------------------------------------- refs in text

let refsCache: RefsFile | null | undefined;
export function useRefsFile(): RefsFile | null | undefined {
  const [r, setR] = useState<RefsFile | null | undefined>(refsCache);
  useEffect(() => {
    if (refsCache !== undefined) return;
    let live = true;
    loadRefs().then((x) => {
      refsCache = x;
      if (live) setR(x);
    });
    return () => {
      live = false;
    };
  }, []);
  return r;
}

const BOARD = String.raw`FUNCTION|MAIN|DSP|VIDEO|TONE CON(?:TROL)?`;
const DES = String.raw`(?:IC|VR|CB|RY|SW|TH|[RCLQDFWVT])\d{1,4}[A-Z]?`;
const RE = new RegExp(String.raw`(?:\b(${BOARD})(?:\s*\((\d)\))?(?:\s*·\s*|\s+))?\b(${DES})\b`, 'g');
const BOARD_ONLY = new RegExp(String.raw`\b(${BOARD})\b`, 'g');

/**
 * Text with designators linked. "FUNCTION · C21", "FUNCTION CB9", "DSP (3) · IC901" become Refs on that board;
 * a bare "C21" is linked when the board is clear from context (the last board named in the text, else the only
 * board of the guide) and the designator exists on that board in refs.json. Everything else stays plain text.
 */
export function RefText({ text, boards }: { text: string | undefined; boards?: string[] }) {
  const refs = useRefsFile();
  if (!text) return null;
  if (!refs) return <>{text}</>;
  const single = boards && boards.length === 1 && !/^(all|none)/i.test(boards[0]!) ? boards[0] : undefined;
  const out: ReactNode[] = [];
  let last = 0;
  let ctxBoard: string | undefined = single;
  let m: RegExpExecArray | null;
  RE.lastIndex = 0;
  while ((m = RE.exec(text))) {
    const [all, board, , ref] = m;
    // track boards named in between (e.g. "on the FUNCTION board … C21")
    const between = text.slice(last, m.index);
    BOARD_ONLY.lastIndex = 0;
    let bm: RegExpExecArray | null;
    while ((bm = BOARD_ONLY.exec(between))) ctxBoard = bm[1];
    const b = board ?? ctxBoard;
    const hit = ref && b ? lookupRef(refs, ref, b) : undefined;
    if (!hit || !ref) {
      if (board) ctxBoard = board;
      continue;
    }
    out.push(text.slice(last, m.index));
    if (board) {
      const prefix = all.slice(0, all.length - ref.length);
      out.push(
        <Fragment key={m.index}>
          <span className={s.refBoard}>{prefix}</span>
          <Ref designator={ref} board={b} showBoard={false} />
        </Fragment>,
      );
      ctxBoard = board;
    } else {
      out.push(<Ref key={m.index} designator={ref} board={b} showBoard={false} />);
    }
    last = m.index + all.length;
  }
  out.push(text.slice(last));
  return <>{out}</>;
}
