import { useState, type ReactNode } from 'react';
import { Link } from 'react-router';
import { Pause, Play } from 'lucide-react';
import { links } from '../../lib/links.ts';
import type { Provenanced } from '../../lib/types.ts';
import { cx, useReducedMotion } from '../../lib/utils.ts';
import { Button, SourceChip } from '../../ui/index.ts';
import { useLevel } from '../../lib/settings.ts';
import s from './SignalOverview.module.css';

interface Stage {
  id: string;
  label: string;
  caption: string;
  chapter: string;
  flow?: string;
  beginner: string;
  technician: string;
  glyph: ReactNode;
}

const G = { fill: 'none', stroke: 'currentColor', strokeWidth: 1.6, strokeLinecap: 'round', strokeLinejoin: 'round' } as const;

const STAGES: Stage[] = [
  {
    id: 'inputs', label: 'Inputs', caption: 'Jacks and the source switch', chapter: 'analog-inputs', flow: 'inputs',
    beginner: 'You pick a source. Turntable, tape, CD and TV sound arrives on the rear jacks as a smoothly wobbling electrical signal, and the selector lets one of them through.',
    technician: 'Selected stereo analog can feed the main L/R bypass or enter the AK5391 A/D converter.',
    glyph: <svg viewBox="0 0 56 28" aria-hidden="true"><path {...G} d="M2 14 C8 -2 14 -2 20 14 S32 30 38 14 S50 -2 54 14" /></svg>,
  },
  {
    id: 'digital', label: 'Digital in', caption: 'Optical, coax, LaserDisc RF', chapter: 'digital-inputs', flow: 'dir',
    beginner: 'Digital sources arrive as pulses of light or electricity, and LaserDisc surround sound arrives on a radio-frequency carrier. A receiver turns them back into a plain stream of numbers.',
    technician: 'Digital sockets and selection, the RF demodulator and the DIR receiver live on DSP (1).',
    glyph: <svg viewBox="0 0 56 28" aria-hidden="true"><path {...G} d="M2 22H10V6H18V22H26V6H34V22H42V6H54" /></svg>,
  },
  {
    id: 'decode', label: 'Decode', caption: 'Dolby Digital, Pro Logic, DTS', chapter: 'decoders', flow: 'decoders',
    beginner: 'Surround formats squeeze several channels into one stream. The decoder unpacks that stream back into separate front, centre and rear channels.',
    technician: 'The Dolby decoder sits on DSP (1); the DTS decoder is the daughterboard DSP (2).',
    glyph: <svg viewBox="0 0 56 28" aria-hidden="true"><path {...G} d="M4 5H52M4 11H40M4 17H52M4 23H34" /></svg>,
  },
  {
    id: 'soundfield', label: 'Sound field', caption: 'Delay, echo and room', chapter: 'sound-field', flow: 'sound-fields',
    beginner: 'The sound-field chip remembers sound for a fraction of a second and plays copies back, a little later and quieter, to imitate a hall, a club or a theatre.',
    technician: 'The CDSP works with local SRAM delay memory on DSP (1).',
    glyph: <svg viewBox="0 0 56 28" aria-hidden="true"><path {...G} d="M4 14V4M4 14V24M14 14V8M14 14V20M24 14V10M24 14V18M34 14V11.5M34 14V16.5M44 14V12.5M44 14V15.5" /></svg>,
  },
  {
    id: 'convert', label: 'Converters', caption: 'Numbers to voltage and back', chapter: 'converters', flow: 'dac',
    beginner: 'Computers think in numbers, speakers need a smooth voltage. A converter chip turns the numbers back into a smooth signal. The reverse, analog to numbers, is done at the input.',
    technician: 'AK5391 for A/D; AK4324 converters for D/A, in channel pairs.',
    glyph: <svg viewBox="0 0 56 28" aria-hidden="true"><path {...G} d="M2 20H8V12H14V6H20V4H26V8H32V16H38V22H44V24H50V18H54" /></svg>,
  },
  {
    id: 'volume', label: 'Volume & tone', caption: 'Level, bass and treble', chapter: 'volume-tone',
    beginner: 'The volume control and the tone controls are ordinary analog circuits that make the smooth signal louder or quieter and shape the bass and treble.',
    technician: 'Motor-driven master volume (FUNCTION VR101) and tone circuits on TONE CON, followed by the line outputs.',
    glyph: <svg viewBox="0 0 56 28" aria-hidden="true"><path {...G} d="M2 14C8 6 14 6 20 14S32 22 38 14S50 6 54 14" /><path {...G} d="M2 26H54" /></svg>,
  },
  {
    id: 'power', label: 'Power amps', caption: 'Seven of them', chapter: 'power-amplifiers', flow: 'power-amp',
    beginner: 'Seven separate power amplifiers each take the small signal and make it strong enough to move a speaker: main left and right, centre, front effects left and right, and rear left and right.',
    technician: 'MAIN L/R, CENTER, FRONT effect L/R and REAR L/R; SW L, SW M and SW R are line-level outputs, not powered.',
    glyph: <svg viewBox="0 0 56 28" aria-hidden="true"><path {...G} d="M2 14C8 -6 14 -6 20 14S32 34 38 14S50 -6 54 14" /></svg>,
  },
  {
    id: 'speakers', label: 'Speakers', caption: 'Through the protection relays', chapter: 'protection', flow: 'power-amp',
    beginner: 'A relay sits between each amplifier and its speaker. If something goes wrong the amplifier opens the relays and switches off, so a fault cannot damage the speakers.',
    technician: 'MAIN (1) speaker relays and the I PROTECTION / PS PRT / DC PRT / TMP PRT detectors, read by the main CPU.',
    glyph: <svg viewBox="0 0 56 28" aria-hidden="true"><path {...G} d="M18 10H26L38 3V25L26 18H18ZM44 9C47 12 47 16 44 19M48 5C53 10 53 18 48 23" /></svg>,
  },
];

export interface SignalOverviewProps {
  source?: Provenanced;
  /** Scroll the page to a chapter. */
  onChapter: (id: string) => void;
}

/** The animated signal journey: a wave of light travels input → speaker. Pure CSS; off under reduced motion. */
export function SignalOverview({ source, onChapter }: SignalOverviewProps) {
  const level = useLevel();
  const reduced = useReducedMotion();
  const [paused, setPaused] = useState(false);
  const [sel, setSel] = useState<string | null>(null);
  const stage = STAGES.find((x) => x.id === sel) ?? null;
  return (
    <div className={s.root}>
      <div className={s.bar}>
        <span className="label">The signal's journey</span>
        {!reduced && (
          <Button size="sm" variant="ghost" icon={paused ? <Play /> : <Pause />} onClick={() => setPaused(!paused)} aria-pressed={paused} data-print="hide">
            {paused ? 'Play animation' : 'Pause animation'}
          </Button>
        )}
      </div>
      <ol className={s.chain} data-paused={paused || undefined} aria-label="Signal path from input to speaker">
        {STAGES.map((st, i) => (
          <li key={st.id} className={s.item} style={{ ['--i' as string]: i }}>
            <button
              type="button"
              className={cx(s.stage, sel === st.id && s.sel)}
              aria-pressed={sel === st.id}
              onClick={() => setSel(sel === st.id ? null : st.id)}
            >
              <span className={s.glyph}>{st.glyph}</span>
              <span className={s.name}>{st.label}</span>
              <span className={s.cap}>{st.caption}</span>
            </button>
            {i < STAGES.length - 1 && (
              <span className={s.wire} aria-hidden="true">
                <span className={s.pulse} />
              </span>
            )}
          </li>
        ))}
      </ol>
      <div className={s.detail} aria-live="polite">
        {stage ? (
          <>
            <p className={s.detailText}>{level === 'beginner' ? stage.beginner : stage.technician}</p>
            <div className={s.detailActions}>
              <Button size="sm" variant="secondary" onClick={() => onChapter(stage.chapter)}>Read the chapter</Button>
              {stage.flow && <Link className={s.flowLink} to={links.signalFlow({ stage: stage.flow })}>Open in signal flow</Link>}
              {source && <SourceChip of={source} />}
            </div>
          </>
        ) : (
          <p className={s.hint}>Select a stage to see what happens there. The pulse travelling along the line is only an illustration of the order, not a measurement.</p>
        )}
      </div>
    </div>
  );
}
