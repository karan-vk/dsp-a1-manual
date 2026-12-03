import { useState } from 'react';
import { Link } from 'react-router';
import { ArrowRight, History, Search, TriangleAlert } from 'lucide-react';
import { useData, useDataFiles } from '../../lib/data.ts';
import { useJourneys, type JourneyProgress } from '../../lib/journey.ts';
import { links } from '../../lib/links.ts';
import { useLevel } from '../../lib/settings.ts';
import { HOME_SYMPTOMS, OTHER_SYMPTOM } from '../../lib/symptoms.ts';
import type { ProtectionDisplay, Src } from '../../lib/types.ts';
import { cx, useDocumentTitle } from '../../lib/utils.ts';
import { Button, FLDisplay, Kbd, Skeleton, SourceChip } from '../../ui/index.ts';
import { HeroUnit } from './hero3d/HeroUnit.tsx';
import { SIGNAL_STAGES } from './stages.ts';
import s from './Home.module.css';

/** Short plain labels for the four protection messages (Bench decoder rows). */
const PLAIN: Record<string, string> = {
  'I PROTECTION': 'Too much current in a power amp',
  'PS PRT': 'A supply voltage is wrong',
  'DC PRT': 'DC on a speaker output',
  'TMP PRT': 'Heat sink too hot',
};

/** Shown until data/manual/diag.json exists. Same strings as the manual (pdf p.11). */
const FALLBACK_DISPLAYS: ProtectionDisplay[] = [
  { id: 'I PROTECTION', flLines: ['DSP-A1 SUM:FD80 ', '  I PROTECTION  '] },
  { id: 'PS PRT', flLines: ['DSP-A1 SUM:FD80 ', '  PS PRT :   2% '] },
  { id: 'DC PRT', flLines: ['DSP-A1 SUM:FD80 ', '  DC PRT :   0% '] },
  { id: 'TMP PRT', flLines: ['DSP-A1 SUM:FD80 ', ' TMP PRT :   5% '] },
];
const DECODER_SRC: Src = { pdfPage: 11, manualPage: 9, bbox: [205, 1530, 2010, 1450] };
const LEGEND_SRC: Src = { pdfPage: 10, manualPage: 8, bbox: [262, 535, 1850, 600] };

export function Component() {
  useDocumentTitle('Bench');
  const level = useLevel();
  const diag = useData('manual/diag');
  const adj = useData('manual/adjustments');
  const { files } = useDataFiles(/^manual\/ics/);
  // ICs with pin tables = sum of counts.ics over manual/ics-*.json in the data index
  const icCount = files.reduce((a, f) => a + (f.counts?.['ics'] ?? 0), 0) || null;

  const displays = diag.data?.protection?.displays?.length ? diag.data.protection.displays : FALLBACK_DISPLAYS;
  const [sel, setSel] = useState(0);
  const current = displays[Math.min(sel, displays.length - 1)]!;
  const menus = diag.data?.menuTable?.length;
  const idleRows = adj.data?.idlingCurrent?.rows ?? [];
  const idle = idleRows[0]?.rating?.replace('~', '–').replace(/mV–/, '–').replace(/(\d)mV/g, '$1 mV');

  return (
    <div className={s.page}>
      <section className={s.top} aria-labelledby="home-title">
        <div className={s.topHead}>
          <span className={s.eyebrow}>DSP-A1 · 1997 DSP/AV amplifier · service manual</span>
          <h1 id="home-title" className={s.h1}>Repair the DSP-A1 with its factory manual</h1>
          <p className={s.lede}>
            Turn the amplifier, open its door, look inside. Every control and board leads to its page in the service manual.
          </p>
        </div>
        <div className={s.topStage}>
          <HeroUnit />
        </div>
        <ul className={s.starts} aria-label="Where to start">
          <li>
            <Link to="/troubleshoot" className={s.start}>
              <strong className={s.startTitle}>Diagnose a fault</strong>
              <span className={s.startText}>Answer plain questions and get the checks in order.</span>
              <ArrowRight size={18} aria-hidden="true" className={s.arrow} />
            </Link>
          </li>
          <li>
            <Link to={links.guide()} className={s.start}>
              <strong className={s.startTitle}>Follow a guide</strong>
              <span className={s.startText}>Step-by-step repairs, every step cited to the manual.</span>
              <ArrowRight size={18} aria-hidden="true" className={s.arrow} />
            </Link>
          </li>
          <li>
            <Link to={links.safety()} className={cx(s.start, s.startSafety)}>
              <strong className={s.startTitle}><TriangleAlert size={16} aria-hidden="true" className={s.urgentIcon} /> Safety first</strong>
              <span className={s.startText}>Mains voltage and stored charge: read this before the cover comes off.</span>
              <ArrowRight size={18} aria-hidden="true" className={s.arrow} />
            </Link>
          </li>
        </ul>
        <button type="button" className={s.search} data-print="hide"
          onClick={() => window.dispatchEvent(new CustomEvent('dsp:search', { detail: '' }))}>
          <Search size={18} aria-hidden="true" className={s.searchIcon} />
          <span className={s.searchText}>Search parts, references, symptoms and pages</span>
          <Kbd>/</Kbd>
        </button>
      </section>

      <section className={s.hero} aria-labelledby="symptom-title">
        <div className={s.heroMain}>
          <h2 id="symptom-title" className={s.h2}>What is your amplifier doing?</h2>
          <p className={s.lede}>
            {level === 'technician'
              ? 'Pick the symptom. Checks in order, test points on the board, part numbers, each step cited to its page in the factory manual.'
              : 'Pick the closest symptom. You get the checks in order, the test points on the real board, and the exact parts, each step traced to the page of the factory manual it came from.'}
          </p>
          <ul className={s.symptoms} aria-label="Symptoms">
            {HOME_SYMPTOMS.map((sy) => (
              <li key={sy.id} className={cx(sy.urgent && s.wide)}>
                <Link to={links.symptom(sy.id)} className={cx(s.symptom, sy.urgent && s.symptomUrgent)}>
                  {sy.urgent && <TriangleAlert size={16} aria-hidden="true" className={s.urgentIcon} />}
                  <span>{sy.label}{sy.urgent && <span className={s.urgentHint}>: unplug it first</span>}</span>
                  <ArrowRight size={16} aria-hidden="true" className={s.arrow} />
                </Link>
              </li>
            ))}
            <li>
              <Link to={links.symptom(OTHER_SYMPTOM.id)} className={cx(s.symptom, s.symptomOther)}>
                <span>{OTHER_SYMPTOM.label}</span>
                <ArrowRight size={16} aria-hidden="true" />
              </Link>
            </li>
          </ul>
          <p className={s.moreSymptoms}><Link to="/troubleshoot">See every symptom the wizard knows</Link></p>
        </div>

        <div className={s.decoder}>
          <div className={s.decoderHead}>
            <h2 className={s.cardTitle}>Read the front display</h2>
            <SourceChip src={current.src ?? DECODER_SRC} what="Protection messages" />
          </div>
          <FLDisplay lines={current.flLines} dot={3.2} className={s.fl} label={`Front display reading ${current.flLines.map((l) => l.trim()).join(', ')}`} />
          <p className={s.small}>
            Start DIAG mode and the display shows why the amp last protected itself. Choose what yours says:
          </p>
          <ul className={s.decodeList} aria-label="Protection messages">
            {displays.map((d, i) => (
              <li key={d.id}>
                <Link
                  to={links.protection(d.id)}
                  className={cx(s.decodeRow, i === sel && s.decodeSel)}
                  onMouseEnter={() => setSel(i)}
                  onFocus={() => setSel(i)}
                  aria-describedby={i === sel ? 'decoder-meaning' : undefined}
                >
                  <span className={s.decodeId}>{d.id}</span>
                  <span className={s.decodeText}>{PLAIN[d.id] ?? d.meaning ?? d.cause}</span>
                </Link>
              </li>
            ))}
          </ul>
          {diag.loading && <Skeleton lines={1} />}
          {current.meaning && level === 'technician' && (
            <p id="decoder-meaning" className={s.meaning}>{current.meaning}</p>
          )}
        </div>
      </section>

      <ResumeJourneys />

      <section className={s.safety} aria-label="Safety">
        <TriangleAlert size={22} aria-hidden="true" className={s.safetyIcon} />
        <p className={s.safetyText}>
          <strong>Before the cover comes off.</strong> This amplifier holds mains voltage and stored charge that can
          injure you after it is unplugged. Read the safety page first: it takes three minutes.
        </p>
        <Button to={links.safety()} variant="primary">Safety first</Button>
      </section>

      <section className={s.section} aria-labelledby="signal-title">
        <div className={s.sectionHead}>
          <h2 id="signal-title" className={s.h2}>Follow the signal</h2>
          <span className={s.sectionAside}>Select a stage to see its circuit, its board and what happens when it fails.</span>
        </div>
        <ol className={s.chain}>
          {SIGNAL_STAGES.map((st, i) => (
            <li key={st.id} className={s.stageItem}>
              {i > 0 && <ArrowRight size={16} aria-hidden="true" className={s.connector} />}
              <Link to={links.signalFlow({ stage: st.id })} className={s.stage}>
                <span className={s.stageNo}>{String(i + 1).padStart(2, '0')}</span>
                <strong className={s.stageTitle}>{st.title}</strong>
                <span className={s.stageDetail}>{st.detail}</span>
              </Link>
            </li>
          ))}
        </ol>
      </section>

      <section className={s.section} aria-labelledby="ref-title">
        <h2 id="ref-title" className={s.h2}>Reference</h2>
        <div className={s.refGrid}>
          <RefTile to="/schematics" figure="8" title="Schematic sheets" text="Zoom, find any part, read each stage explained." />
          <RefTile to="/boards" figure="12" title="Circuit board pages" text="Locate a part on the real board and its connectors." />
          <RefTile to="/ics" figure={icCount ? String(icCount) : 'ICs'} title={icCount ? 'ICs with full pin tables' : 'IC pin tables'} text="Both microcomputers, decoders, DIR, OSD." />
          <RefTile to="/parts" figure="Parts" title="Electrical and mechanical" text="Every reference, Yamaha number and market variant." />
          <RefTile to="/diag" figure={menus ? String(menus) : 'DIAG'} title="DIAG menus, simulated" text="Practise the built-in self-test before you touch the amp." />
          <RefTile to="/adjustments" figure={idle ?? 'Idle'} title="Idling current" text={idleRows.length ? `${spell(idleRows.length)} channels, ${spell(idleRows.length).toLowerCase()} trimmers, shown on the board.` : 'Channels, trimmers and test points, shown on the board.'} />
        </div>
      </section>

      <section className={s.legend} aria-label="Where facts come from">
        <p className={s.legendText}>
          <strong>Nothing here is unsourced.</strong> Every value carries a marker showing where it came from. Select
          one to open the original page beside what you are reading.
        </p>
        <div className={s.legendChips}>
          <SourceChip src={LEGEND_SRC} what="Idling current adjustment" />
          <SourceChip kind="derived" basis="Read from the schematic drawings and the block diagram, not printed as a sentence in the manual." confidence="high">derived from schematic</SourceChip>
          <SourceChip kind="external" sourceTitle="Bughunter, “Servicing a Yamaha DSP-A1 Integrated Amplifier” (video, 2014)" quote="A tutorial on fixing the flickering display, lost user settings, and a failed L/R channel." confidence="medium" url="https://www.youtube.com/watch?v=i4gIRO4OwXs">external source ↗</SourceChip>
        </div>
      </section>
    </div>
  );
}

const WORDS = ['Zero', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten'];
const spell = (n: number) => WORDS[n] ?? String(n);

function RefTile({ to, figure, title, text }: { to: string; figure: string; title: string; text: string }) {
  return (
    <Link to={to} className={s.refTile}>
      <span className={s.refFigure}>{figure}</span>
      <strong className={s.refTitle}>{title}</strong>
      <span className={s.refText}>{text}</span>
    </Link>
  );
}

const KIND_LABEL: Record<string, string> = { guide: 'Repair guide', wizard: 'Diagnosis wizard', procedure: 'Procedure', tracer: 'Tracer' };

function ago(iso: string): string {
  const m = Math.round((Date.now() - Date.parse(iso)) / 60000);
  if (!Number.isFinite(m) || m < 1) return 'just now';
  if (m < 60) return `${m} min ago`;
  const h = Math.round(m / 60);
  if (h < 24) return `${h} h ago`;
  const d = Math.round(h / 24);
  return d === 1 ? 'yesterday' : `${d} days ago`;
}

function progressText(j: JourneyProgress): string {
  const done = Object.keys(j.done).length;
  if (j.total) return `${done} of ${j.total} steps done`;
  if (j.answers.length) return `${j.answers.length} answer${j.answers.length === 1 ? '' : 's'} so far`;
  return done ? `${done} step${done === 1 ? '' : 's'} done` : 'Started';
}

/** "Pick up where you left off": unfinished journeys of the open case file (lib/journey). Hidden when there are none. */
function ResumeJourneys() {
  const list = useJourneys({ unfinished: true }).filter((j) => j.url).slice(0, 3);
  if (!list.length) return null;
  return (
    <section className={s.resume} aria-labelledby="resume-title">
      <h2 id="resume-title" className={s.resumeTitle}>
        <History size={16} aria-hidden="true" /> Pick up where you left off
      </h2>
      <ul className={s.resumeList}>
        {list.map((j) => (
          <li key={j.id}>
            <Link to={j.url!} className={s.resumeItem}>
              <span className={s.resumeKind}>{KIND_LABEL[j.kind] ?? 'Journey'}</span>
              <strong className={s.resumeName}>{j.title ?? j.id}</strong>
              <span className={s.resumeMeta}>
                {progressText(j)} · {ago(j.updated)}
              </span>
              <ArrowRight size={16} aria-hidden="true" className={s.arrow} />
            </Link>
          </li>
        ))}
      </ul>
    </section>
  );
}
