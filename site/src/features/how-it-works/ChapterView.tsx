import { useMemo, useState, type ReactNode } from 'react';
import { Link } from 'react-router';
import { ArrowRight, ScanSearch } from 'lucide-react';
import { links } from '../../lib/links.ts';
import { useLevel } from '../../lib/settings.ts';
import type { GlossaryEntry } from '../../ui/index.ts';
import { Badge, Button, Callout, Explain, FLDisplay, Figure, Ref, Section, SourceChip } from '../../ui/index.ts';
import type { Bbox } from '../../lib/types.ts';
import { useLinkifier } from './linkify.tsx';
import type { HiwChapter, HiwFigure, HiwKeyPart } from './types.ts';
import s from './ChapterView.module.css';

/** Chapters that touch mains or the power-amplifier rails get the safety callout before anything else. */
const SAFETY: Record<string, string> = {
  power: 'The power section carries mains voltage. The plug does not have to be in the wall for the big capacitors to stay charged. Read the safety page before you open the case.',
  'power-amplifiers': 'The power amplifiers run from rails of roughly ±48 V and ±27 V and the reservoir capacitors can stay charged after unplugging. Read the safety page before you open the case.',
  protection: 'Protection messages tell you where to look; they are not an invitation to probe a live amplifier. Discharge, then measure. Read the safety page first.',
};

/** Open doubts carried over from the extraction notes (data/notes/SYNTH-howitworks.md). Shown, never hidden. */
const DOUBTS: Record<string, string[]> = {
  microcomputers: ['The RF receiver, Dolby decoder and DIR share reset-related wiring, but the source tables disagree on several signal names and leave some polarities unspecified. This chapter does not assign a polarity to those lines.'],
  'power-amplifiers': ['The VP regulator base voltage on the MAIN schematic looks transposed in the scan. The approximately −32 V output is cited and the base voltage is left to the schematic. All voltages on the sheets are reference readings.'],
  video: ['The VIDEO (8) inset is labelled R MODEL, while the matching component rows specify R/T. Your unit’s market and fitted wiring decide which path applies.'],
  memory: ['C21 explains how settings survive unplugging. Real retention varies with leakage and conditions, so no pass/fail time or single-part diagnosis is given.'],
  cooling: ['The THM voltage on the FUNCTION schematic may read 1.3 V or 1.5 V; the DIAG 9 ranges are used instead.', 'The temperature sensor is mounted differently by market, and the scans do not give a complete market-to-sensor table or the fan’s temperature-to-speed schedule. A slow or stopped fan under one load is inconclusive.'],
};

function figureLink(f: { pdfPage: number; bbox: Bbox }): { to: string; label: string } {
  if (f.pdfPage >= 54 && f.pdfPage <= 61) return { to: links.schematic(f.pdfPage, { focus: f.bbox }), label: 'See on schematic' };
  if (f.pdfPage >= 42 && f.pdfPage <= 53) return { to: links.board(f.pdfPage, { focus: f.bbox }), label: 'See on the board drawing' };
  return { to: links.original(f.pdfPage, f.bbox), label: 'Open the original page' };
}

function FigureBlock({ f }: { f: HiwFigure }) {
  const link = figureLink(f);
  return (
    <div className={s.fig}>
      <Figure page={f.pdfPage} bbox={f.bbox} alt={`${f.label}: crop of the original service manual page`} caption={f.label} maxHeight={440} />
      <Link to={link.to} className={s.seeLink}>
        <ScanSearch aria-hidden="true" />
        {link.label}
        <ArrowRight aria-hidden="true" className={s.arrow} />
      </Link>
    </div>
  );
}

function KeyPartCard({ k }: { k: HiwKeyPart }) {
  const sch = k.src?.pdfPage;
  return (
    <li className={s.part}>
      <div className={s.partHead}>
        <Ref designator={k.ref} board={k.board} showBoard />
        {k.pcbBoard && <span className={s.pcb} title="Physical circuit board">on {k.pcbBoard}</span>}
      </div>
      {k.role && <p className={s.partRole}>{k.role}</p>}
      <div className={s.partLinks}>
        {sch != null && sch >= 54 && sch <= 61 && (
          <Link to={links.schematic(sch, { ref: k.ref, board: k.board })} className={s.mini}>Schematic</Link>
        )}
        <Link to={links.part(k.board, k.ref)} className={s.mini}>Parts list</Link>
        <SourceChip of={k} />
      </div>
    </li>
  );
}

export interface ChapterViewProps {
  chapter: HiwChapter;
  index: number;
  glossary: GlossaryEntry[];
  /** Rendered between the prose/figures and the key parts (protection messages, board map). */
  extra?: ReactNode;
}

export function ChapterView({ chapter: c, index, glossary, extra }: ChapterViewProps) {
  const level = useLevel();
  const [peek, setPeek] = useState(false);
  const linkify = useLinkifier(glossary);
  const claims = c.claims ?? [];
  const other = level === 'beginner' ? 'technician' : 'beginner';
  const texts = useMemo(
    () => linkify(claims.map((cl) => (level === 'beginner' ? cl.beginner ?? cl.technician : cl.technician ?? cl.beginner) ?? '')),
    [linkify, claims, level],
  );
  const hasOther = claims.some((cl) => cl.beginner && cl.technician);
  const doubts = DOUBTS[c.id];
  const num = String(index + 1).padStart(2, '0');

  return (
    <article className={s.chapter} id={c.id} data-chapter={c.id} aria-labelledby={`${c.id}-h`}>
      <header className={s.head}>
        <span className={s.num} aria-hidden="true">{num}</span>
        <h2 id={`${c.id}-h`} className={s.title}>{c.title}</h2>
      </header>

      {SAFETY[c.id] && (
        <Callout tone="warn" title="Mains and high-energy rails." actions={<Button size="sm" variant="secondary" to={links.safety()}>Safety first</Button>}>
          {SAFETY[c.id]}
        </Callout>
      )}

      <div className={s.prose}>
        {claims.map((cl, i) => (
          <div key={i} className={s.claim}>
            <p className={s.p}>
              {texts[i]}{' '}
              <span className={s.chips}>
                <SourceChip of={cl} />
                {cl.sources?.slice(0, 3).map((src, j) => <SourceChip key={j} src={src} kind="manual" />)}
              </span>
            </p>
            {peek && (level === 'beginner' ? cl.technician : cl.beginner) && (
              <div className={s.peek}>
                <span className="label">{other}</span>
                <p>{level === 'beginner' ? cl.technician : cl.beginner}</p>
              </div>
            )}
          </div>
        ))}
        {hasOther && (
          <Button size="sm" variant="ghost" onClick={() => setPeek(!peek)} aria-expanded={peek} data-print="hide" className={s.peekBtn}>
            {peek ? `Hide ${other} version` : `Show ${other} version`}
          </Button>
        )}
      </div>

      {(c.figures?.length ?? 0) > 0 && (
        <div className={s.figs} data-n={c.figures!.length}>
          {c.figures!.map((f, i) => <FigureBlock key={i} f={f} />)}
        </div>
      )}

      {extra}

      {(c.keyParts?.length ?? 0) > 0 && (
        <Section level={3} title="Key parts" aside="Select a part for its details" className={s.sub}>
          <ul className={s.parts}>
            {c.keyParts!.map((k) => <KeyPartCard key={`${k.board}:${k.ref}:${k.pcbBoard ?? ''}`} k={k} />)}
          </ul>
        </Section>
      )}

      {doubts && (
        <div className={s.doubts}>
          {doubts.map((d, i) => (
            <p key={i} className={s.doubt}>
              <Badge tone="warn" mono>check</Badge> {d}
            </p>
          ))}
        </div>
      )}

      {(c.whatGoesWrong?.length ?? 0) > 0 && (
        <Section level={3} title="What goes wrong here" aside="Each link opens the troubleshooter" className={s.sub}>
          <ul className={s.wrong}>
            {c.whatGoesWrong!.map((w, i) => (
              <li key={i} className={s.wrongItem}>
                <Link to={w.href || links.symptom(w.symptomId)} className={s.wrongTitle}>
                  {w.label}
                  <ArrowRight aria-hidden="true" />
                </Link>
                <Explain beginner={w.beginner} technician={w.technician} source={w} reading={false} />
                <div className={s.wrongMeta}>
                  {w.diagHref && <Link to={w.diagHref} className={s.mini}>DIAG menu {w.diagMenu ?? ''}</Link>}
                </div>
              </li>
            ))}
          </ul>
        </Section>
      )}
    </article>
  );
}

/** Protection messages with the exact display string, printed wording and both explanations. */
export function ProtectionMessages({ chapter }: { chapter: HiwChapter }) {
  const msgs = chapter.messages ?? [];
  if (msgs.length === 0) return null;
  return (
    <Section level={3} title="The four messages" aside="Exact strings as shown on the display" className={s.sub}>
      <ul className={s.msgs}>
        {msgs.map((m) => (
          <li key={m.label} className={s.msg}>
            <FLDisplay lines={[m.label]} cols={16} rows={1} label={`Display shows ${m.label}`} />
            <Explain beginner={m.beginner} technician={m.technician} text={m.text} source={m} reading={false} />
            <div className={s.partLinks}>
              {m.href && <Link to={m.href} className={s.mini}>Protection decoder</Link>}
              {m.sources?.slice(0, 3).map((src, j) => <SourceChip key={j} src={src} kind="manual" />)}
            </div>
          </li>
        ))}
      </ul>
    </Section>
  );
}
