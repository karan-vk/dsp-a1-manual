import { useState } from 'react';
import { Link } from 'react-router';
import { MapPin, ShoppingCart } from 'lucide-react';
import { addToBom, useBom } from '../../lib/bom.ts';
import { links } from '../../lib/links.ts';
import { useDesignator } from '../../lib/refs.ts';
import { Badge, Button, Correction, EmptyState, Explain, Ref, SourceChip, VideoChip } from '../../ui/index.ts';
import { Chip, Cost, SkillPill } from './shared.tsx';
import { chipFromSource, clean, hoursRange, type PlanModel } from './model.ts';
import type { RefurbData, UnitData, UnitFault, VideoData } from './types.ts';
import s from './Refurbish.module.css';

const CORROBORATION: Record<string, string> = {
  'multiple-independent': 'reported by several independent owners',
  'single-source': 'a single report',
  manufacturer: 'manufacturer statement',
};

/** Owner-reported faults this page's tasks respond to, and which task answers each. */
const WHY: { id: string; task: string; taskLabel: string }[] = [
  { id: 'memory-cap-leak-control-faults', task: 'c21', taskLabel: 'Replace C21 and clean around IC5' },
  { id: 'display-dry-joints', task: 'display', taskLabel: 'Re-solder the display pins' },
  { id: 'no-surround-no-digital-ribbon', task: 'clean', taskLabel: 'Clean and reseat connectors' },
  { id: 'channel-weak-or-dropping-jumpers', task: 'clean', taskLabel: 'Clean jacks and contacts' },
  { id: 'volume-pot-worn', task: 'clean', taskLabel: 'Clean the controls' },
  { id: 'channels-dead-at-switch-on', task: 'relays', taskLabel: 'Clean, then maybe replace, the speaker relays' },
];

function FaultCard({ f, taskLabel, task }: { f: UnitFault; taskLabel: string; task: string }) {
  const sources = f.sources ?? [];
  const sibling = f.model && f.model !== 'DSP-A1';
  return (
    <article className={s.fault}>
      <div className={s.faultHead}>
        <strong className={s.faultSymptom}>{f.symptom}</strong>
        <div className={s.chips}>
          <Badge tone={f.confidence === 'high' ? 'ok' : f.confidence === 'medium' ? 'accent' : 'neutral'}>{f.confidence ?? 'unrated'} confidence</Badge>
          <Badge tone="neutral">{CORROBORATION[f.corroboration ?? ''] ?? f.corroboration ?? 'corroboration not stated'}</Badge>
          {sibling && <Badge tone="warn">sibling model: {f.model}</Badge>}
        </div>
      </div>
      {f.reportedCause && (
        <p className={s.faultText}>
          <span className="label">Reported cause</span> {f.reportedCause}
        </p>
      )}
      {f.reportedFix && (
        <p className={s.faultText}>
          <span className="label">Reported fix</span> {f.reportedFix}
        </p>
      )}
      <Correction correction={f.correction} manualEvidence={f.manualEvidence} />
      {f.notes && (
        <details className={s.notesDetails}>
          <summary>Researcher’s notes</summary>
          <p className={s.small}>{clean(f.notes)}</p>
        </details>
      )}
      <div className={s.faultFoot}>
        <a className={s.moreLink} href={`#task-${task}`}>
          In the plan: {taskLabel} →
        </a>
        <div className={s.chips}>
          {sources.slice(0, 3).map((src, i) => (
            <Chip key={i} spec={chipFromSource(src, f.confidence)} />
          ))}
          {sources.length > 3 && <span className={s.dim}>+{sources.length - 3} more sources</span>}
        </div>
      </div>
    </article>
  );
}

export function WhySection({
  data,
  unit,
  unitState,
}: {
  data: RefurbData;
  unit: UnitData | undefined;
  unitState: { loading: boolean; missing: boolean };
}) {
  const faults = (unit?.faultReports ?? []) as UnitFault[];
  const rows = WHY.map((w) => ({ ...w, f: faults.find((x) => x.id === w.id) })).filter((r): r is typeof r & { f: UnitFault } => Boolean(r.f));
  const aging = (data.agingMechanisms ?? []).filter((a) => ['electrolytic-drying', 'storage-oxide-degradation', 'backup-supercap-leak', 'cracked-solder-joints', 'relay-contact-oxidation', 'dirty-controls-and-contacts'].includes(a.id));
  return (
    <div className={s.stack}>
      <p className={s.lede}>
        An amplifier this age fails in a few well-known ways. These are the faults real owners report for the DSP-A1, each next to the task in the plan that answers it. Each is a forum or video report, not a Yamaha statement.
      </p>
      {unitState.loading ? (
        <p className={s.dim}>Loading owner reports…</p>
      ) : rows.length === 0 ? (
        <EmptyState compact title="Owner fault reports are not available yet" missing={unitState.missing ? ['data/research/unit.json'] : undefined}>
          The plan below still stands on the research in refurbishment.json; only this evidence list is missing.
        </EmptyState>
      ) : (
        <div className={s.faultGrid}>
          {rows.map((r) => (
            <FaultCard key={r.id} f={r.f} task={r.task} taskLabel={r.taskLabel} />
          ))}
        </div>
      )}
      {aging.length > 0 && (
        <details className={s.details}>
          <summary>How a 28-year-old amplifier ages ({aging.length} mechanisms)</summary>
          <ul className={s.agingList}>
            {aging.map((a) => (
              <li key={a.id}>
                <div className={s.agingHead}>
                  <strong>{(a.component ?? a.id).replace(/ \(.*\)$/, '')}</strong>
                  {a.likelihood && <Badge tone="neutral">likelihood: {a.likelihood}</Badge>}
                </div>
                <p>{a.what}</p>
                {a.whereFirst && <p className={s.small}>Where first: {a.whereFirst}</p>}
                <div className={s.chips}>
                  {(a.sources ?? []).slice(0, 2).map((src, i) => (
                    <Chip key={i} spec={chipFromSource(src)} />
                  ))}
                  {(a.sources ?? []).length === 0 && <SourceChip kind={a.kind ?? 'general'} confidence="medium" basis="Bench practice; no single web source." />}
                </div>
              </li>
            ))}
          </ul>
        </details>
      )}
    </div>
  );
}

export function BestValue({ data, model, video }: { data: RefurbData; model: PlanModel; video: VideoData | undefined }) {
  const c21 = model.tasks.find((t) => t.id === 'c21');
  const line = c21?.lines.find((l) => l.key === 'c21');
  const { entry } = useDesignator('C21', 'FUNCTION');
  const page = entry?.pcb?.[0]?.pdfPage;
  const [msg, setMsg] = useState('');
  const essential = data.tiers.find((t) => t.id === 'essential');
  const repair = video?.repairs?.find((r) => r.id === 'lost-settings-backup-capacitor');
  const t = repair?.timestamps?.find((x) => x.what.includes('replacement')) ?? repair?.timestamps?.[0];
  if (!c21 || !line) return null;

  const add = () => {
    const b = line.bom[0];
    if (!b) return;
    const ex = useBom.getState().items.find((i) => i.key === b.key);
    if (ex) setMsg('C21 is already in your parts list.');
    else {
      addToBom(b);
      setMsg('Added C21 to your parts list.');
    }
  };

  return (
    <div className={s.best}>
      <div className={s.bestMain}>
        <span className={`label ${s.accentText}`}>Start here · best value</span>
        <h3 className={s.bestTitle}>Replace the memory back-up capacitor C21 and clean around IC5</h3>
        <Explain beginner={c21.plain} technician={essential?.valueNote ?? c21.tech} />
        <div className={s.btnRow}>
          <Button variant="primary" icon={<ShoppingCart />} onClick={add}>
            Add C21 to my parts list
          </Button>
          <Button to={page ? links.board(page, { ref: 'C21', board: 'FUNCTION' }) : links.part('FUNCTION', 'C21')} icon={<MapPin />}>
            Find C21 on the board
          </Button>
          <Button href="#task-c21">See it in the plan</Button>
        </div>
        <p className={s.status} aria-live="polite">
          {msg} {msg && <Link to="/parts/bom">Open the parts list</Link>}
        </p>
      </div>
      <dl className={s.bestDl}>
        <dt>Part</dt>
        <dd>
          <Cost range={line.cost} priceIds={line.priceIds} prices={model.prices} />
          <span className={s.sub}>0.047 F 5.5 V. Prices change; each is dated.</span>
        </dd>
        <dt>Cleaning</dt>
        <dd>
          <Cost range={c21.lines.find((l) => l.key === 'ipa')?.cost ?? null} priceIds={['p-ipa']} prices={model.prices} />
          <span className={s.sub}>isopropyl alcohol; shared with the cleaning task</span>
        </dd>
        <dt>Time</dt>
        <dd>
          <strong>{hoursRange(c21.hours)}</strong>
          <span className={s.sub}>plus 1–2 h to reach the board if the case is shut</span>
        </dd>
        <dt>Skill</dt>
        <dd>
          <SkillPill difficulty={c21.difficulty} plain />
        </dd>
        <dt>Seen on a DSP-A1</dt>
        <dd>
          {video?.source?.url ? <VideoChip url={video.source.url} t={t?.t} label="Bughunter" title="Bughunter repair video" /> : <span className={s.dim}>video summary not loaded</span>}
          <span className={s.sub}>
            first-hand repair, filmed {video?.source?.uploaded ?? 'date not stated'}
            {video?.figuresQuoted?.totalRepairCostUSD2014 ? `; total cost ${video.figuresQuoted.totalRepairCostUSD2014} (2014 USD)` : ''}
          </span>
        </dd>
        <dt>Protects</dt>
        <dd>
          <Ref designator="IC5" board="FUNCTION" showBoard />
          <span className={s.sub}>LC78213, the chip the leak corroded on the filmed unit. The research notes call it hard to find; the video’s owner paid about 5 USD each in 2014.</span>
        </dd>
      </dl>
    </div>
  );
}
