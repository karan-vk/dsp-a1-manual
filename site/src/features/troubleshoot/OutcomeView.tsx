import { useEffect, useId, useState } from 'react';
import { Link } from 'react-router';
import { ArrowRight, ClipboardList, OctagonAlert, Printer, Wrench } from 'lucide-react';
import { logMeasurement, useCase, type Measurement } from '../../lib/case.ts';
import type { JourneyProgress } from '../../lib/journey.ts';
import { links } from '../../lib/links.ts';
import type { DiagFile, ResearchUnitFile } from '../../lib/types.ts';
import { cx } from '../../lib/utils.ts';
import { Badge, Button, Callout, Correction, Explain, Section, Segmented } from '../../ui/index.ts';
import { GuideCard } from '../guides/GuidesIndex.tsx';
import { Chips } from '../guides/shared/Prov.tsx';
import { FAULT_LINKS, safetyOf, type Guides, type Tree } from '../guides/shared/model.ts';
import type { Journey, TreeNode } from '../guides/shared/types.ts';
import { CaseSummary } from './CaseSummary.tsx';
import { DiagLink } from './QuestionView.tsx';
import { CausesCard, ManualCausesCard } from './Rail.tsx';
import { finishRun, nodeUrl } from './run.ts';
import s from './Troubleshoot.module.css';

const KIND_LABEL: Record<string, string> = {
  journey: 'Repair guide',
  info: 'Result',
  stop: 'Stop',
  measure: 'Measurement',
  technician: 'Get help',
  diag: 'DIAG step',
};

const CONF: Record<string, string> = { high: 'We are fairly sure', medium: 'Likely, not certain', low: 'A possibility worth checking' };

export function OutcomeView({
  node, tree, run, guides, diag, unit,
}: {
  node: TreeNode;
  tree: Tree;
  run: JourneyProgress;
  guides: Guides | undefined;
  diag: DiagFile | undefined;
  unit: ResearchUnitFile | undefined;
}) {
  useEffect(() => {
    finishRun(node);
  }, [node]);
  const kind = node.outcome ?? 'info';
  const guide = node.journey ? guides?.byId.get(node.journey) : undefined;
  const halt = kind === 'stop' || kind === 'technician';
  const report = run.notes?.report ? unit?.faultReports?.find((f) => f.id === run.notes?.report) : undefined;

  return (
    <div className={s.layout}>
      <div className={s.main}>
        <section className={cx(s.outcome, kind === 'stop' && s.outcomeStop, kind === 'technician' && s.outcomeHelp)} aria-labelledby="outcome-title">
          <div className={s.outcomeMeta}>
            <Badge tone={kind === 'stop' ? 'danger' : kind === 'technician' ? 'warn' : kind === 'journey' ? 'accent' : 'signal'} icon={kind === 'stop' ? <OctagonAlert /> : kind === 'journey' ? <Wrench /> : undefined}>
              {node.stop ?? KIND_LABEL[kind] ?? 'Result'}
            </Badge>
            {node.confidence && <span className={s.conf}>{CONF[node.confidence] ?? node.confidence}</span>}
            <Chips of={node} what={node.title} max={2} />
          </div>
          <h2 id="outcome-title" className={s.outcomeTitle} tabIndex={-1}>
            {node.title ?? 'Result'}
          </h2>
          <Explain beginner={node.plain} technician={node.technician} />

          {kind === 'stop' && (
            <Callout tone="danger" title="Do not switch it on again.">
              Keep it unplugged. Print the case summary below and take it, with the amplifier, to a repairer.
            </Callout>
          )}

          {node.diag && (
            <div className={s.doBox}>
              <span className="label">DIAG step</span>
              <DiagLink d={node.diag} />
            </div>
          )}

          {node.measure && <MeasureBlock node={node} />}

          {guide && <GuideLead guide={guide} />}
          {!guide && node.journey && (
            <Button to={links.guide(node.journey)} variant="primary" iconRight={<ArrowRight />}>
              Open the repair guide
            </Button>
          )}

          <div className={s.outcomeActions} data-print="hide">
            {node.ifNotFixed && <IfNotFixed id={node.ifNotFixed} tree={tree} guides={guides} halt={halt} />}
            <Button variant="secondary" icon={<Printer />} onClick={() => window.print()}>
              Print the case summary
            </Button>
            <Button variant="ghost" icon={<ClipboardList />} to={links.caseFile()}>
              Open the case file
            </Button>
          </div>
        </section>

        {(node.alsoSee ?? []).length > 0 && (
          <Section level={2} title="Also worth reading">
            <ul className={s.alsoList}>
              {node.alsoSee!.map((id) => {
                const g = guides?.byId.get(id);
                return g ? (
                  <li key={id}>
                    <GuideCard j={g} compact />
                  </li>
                ) : null;
              })}
            </ul>
          </Section>
        )}

        {report && (
          <Callout tone="info" title="You came here from an owner report.">
            “{report.symptom}”, reported cause: {report.reportedCause}{' '}
            {FAULT_LINKS[report.id]?.journeys[0] && (
              <Link className={s.inline} to={links.guide(FAULT_LINKS[report.id]!.journeys[0])}>
                Matching guide →
              </Link>
            )}
          </Callout>
        )}
        {report && <Correction correction={report.correction} manualEvidence={report.manualEvidence} />}

        <CaseSummary key={node.id} tree={tree} run={run} outcome={node} open={halt} />
      </div>
      <aside className={s.rail} aria-label="About this result" data-print="hide">
        <CausesCard tree={tree} run={run} current={node} />
        <ManualCausesCard diag={diag} symptom={run.notes?.symptom} />
      </aside>
    </div>
  );
}

function GuideLead({ guide }: { guide: Journey }) {
  const safe = safetyOf(guide.safetyLevel);
  return (
    <div className={s.guideLead}>
      {safe && guide.safetyLevel !== 'none' && (
        <Callout tone={safe.tone === 'danger' ? 'danger' : 'warn'} title={`Before you start: ${safe.label.toLowerCase()}.`}>
          {safe.plain} The guide begins with the safety steps.{' '}
          <Link className={s.inline} to={links.safety()}>
            Safety first →
          </Link>
        </Callout>
      )}
      <GuideCard j={guide} />
      <div>
        <Button to={links.guide(guide.id)} variant="primary" size="lg" iconRight={<ArrowRight />}>
          Start the repair guide
        </Button>
      </div>
    </div>
  );
}

function IfNotFixed({ id, tree, guides, halt }: { id: string; tree: Tree; guides: Guides | undefined; halt?: boolean }) {
  const n = tree.nodes.get(id);
  const g = guides?.byId.get(id);
  if (n)
    return (
      <Button to={nodeUrl(id)} variant="secondary" iconRight={<ArrowRight />}>
        {halt ? 'What to do next' : 'That did not fix it'}
      </Button>
    );
  if (g)
    return (
      <Button to={links.guide(id)} variant="secondary" iconRight={<ArrowRight />}>
        That did not fix it: {g.title}
      </Button>
    );
  return null;
}

type Verdict = 'ok' | 'low' | 'high' | 'unknown';

function MeasureBlock({ node }: { node: TreeNode }) {
  const m = node.measure!;
  const c = useCase();
  const nodeId = `wizard:${node.id}`;
  const logged = (c?.measurements ?? []).filter((x) => x.node === nodeId);
  const [value, setValue] = useState('');
  const [unit, setUnit] = useState('V');
  const [verdict, setVerdict] = useState<Verdict>('unknown');
  const [note, setNote] = useState('');
  const fid = useId();
  const live = /live|mains/i.test(m.safety ?? '');
  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!value.trim()) return;
    const num = Number(value.replace(',', '.'));
    logMeasurement({
      node: nodeId,
      label: m.what ?? node.title ?? 'Wizard measurement',
      value: Number.isFinite(num) ? num : null,
      valueText: Number.isFinite(num) ? undefined : value.trim(),
      unit,
      expected: { unit, text: m.expect },
      status: verdict,
      note: [m.where && `at ${m.where}`, note].filter(Boolean).join(', ') || undefined,
      url: nodeUrl(node.id),
    });
    setValue('');
    setNote('');
    setVerdict('unknown');
  };
  return (
    <div className={s.measure}>
      {live && (
        <Callout tone="danger" title="Live mains work.">
          This measurement is taken with the cover off and the power on. If you have not done live mains work before, stop here and use the
          printed case summary with a technician. <Link className={s.inline} to={links.safety()}>Safety first →</Link>
        </Callout>
      )}
      <dl className={s.measureFacts}>
        {m.what && (
          <div>
            <dt>What</dt>
            <dd>{m.what}</dd>
          </div>
        )}
        {m.where && (
          <div>
            <dt>Where</dt>
            <dd className="mono">{m.where}</dd>
          </div>
        )}
        {m.expect && (
          <div>
            <dt>Expected</dt>
            <dd className="mono">{m.expect}</dd>
          </div>
        )}
        {m.tool && (
          <div>
            <dt>Tool</dt>
            <dd>{m.tool}</dd>
          </div>
        )}
      </dl>
      <form className={s.logForm} onSubmit={submit} data-print="hide" aria-labelledby={`${fid}-h`}>
        <span id={`${fid}-h`} className="label">
          Log your reading to the case file
        </span>
        <div className={s.logRow}>
          <label className={s.field}>
            <span>Reading</span>
            <input value={value} onChange={(e) => setValue(e.target.value)} inputMode="decimal" placeholder="e.g. 11.2" required />
          </label>
          <label className={s.field}>
            <span>Unit</span>
            <select value={unit} onChange={(e) => setUnit(e.target.value)}>
              {['V', 'mV', 'A', 'mA', 'Ω', 'kΩ', '%'].map((u) => (
                <option key={u}>{u}</option>
              ))}
            </select>
          </label>
          <label className={cx(s.field, s.fieldWide)}>
            <span>Where / note (optional)</span>
            <input value={note} onChange={(e) => setNote(e.target.value)} placeholder="e.g. CB9 pin 2" />
          </label>
        </div>
        <Segmented<Verdict>
          label="Compared with the expected value"
          value={verdict}
          onChange={setVerdict}
          options={[
            { value: 'ok', label: 'As expected' },
            { value: 'low', label: 'Lower' },
            { value: 'high', label: 'Higher' },
            { value: 'unknown', label: 'Not sure' },
          ]}
        />
        <div>
          <Button type="submit" variant="primary">
            Log it
          </Button>
        </div>
      </form>
      {logged.length > 0 && (
        <ul className={s.logged} aria-label="Readings logged here">
          {logged.map((x: Measurement) => (
            <li key={x.id}>
              <span className="mono">
                {x.value ?? x.valueText} {x.unit}
              </span>
              <Badge tone={x.status === 'ok' ? 'ok' : x.status === 'unknown' ? 'neutral' : 'warn'}>{x.status === 'ok' ? 'as expected' : x.status === 'unknown' ? 'not judged' : x.status}</Badge>
              {x.note && <span className={s.loggedNote}>{x.note}</span>}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
